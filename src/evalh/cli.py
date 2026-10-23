"""`evalh`: build the cases, label them, run a judge, measure agreement, cost it, gate on it.

Every subcommand reads and writes files in the repo, so each step can be inspected and re-run on
its own. Live judge calls happen only in `evalh judge run` without `--replay`; everything else,
including every number in the README, works offline from the committed replay bundle.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import gate
from .baselines import BASELINES
from .cache import JsonCache
from .cases import EXPECTED, build_cases, check_counts
from .judges import FAKE_JUDGES, JUDGE_SPECS, RubricJudge, build_judge
from .ledger import (
    ApprovalRequired,
    BudgetedProvider,
    UnpricedModel,
    approve,
    load_pricing,
    price_for,
    summarise,
    worst_case_usd,
)
from .models import SUITES, Case, Judge, Verdict, read_cases, read_verdicts, write_cases
from .report import agreement_table, confusion_table, cost_table
from .runner import run_judge, safe_name
from .stats import agreement, align_report
from .worksheet import import_marked_worksheet, write_worksheet

DATA = Path("data")
CASES_DIR = DATA / "cases"
LABELS = Path("labels/answer_labels.jsonl")
WORKSHEET = Path("labels/answer_sheet.md")
VERDICTS = Path("results/verdicts")
CACHE_DIR = Path(".cache/llm")
BUNDLE = Path("results/cache/llm.jsonl")
PRICING = Path("pricing.json")

#: A character is at most one token for these tokenizers, and English prose averages 3-4
#: characters per token. Dividing by 3 is the cautious side of that range for the fit check.
CHARS_PER_TOKEN_FLOOR = 3


def _cases(suite: str) -> list[Case]:
    path = CASES_DIR / f"{suite}.jsonl"
    if not path.exists():
        raise SystemExit(f"{path} is missing; run `evalh cases build` first")
    return read_cases(path)


def _free_judge(judge_id: str) -> Judge | None:
    if judge_id in FAKE_JUDGES:
        return FAKE_JUDGES[judge_id]
    if judge_id in BASELINES:
        return BASELINES[judge_id]()
    return None


def _verdicts(suite: str, judge_id: str, cases: list[Case]) -> list[Verdict]:
    """Recorded verdicts for an LLM judge; fake and rule judges are cheap, so they run inline."""
    free = _free_judge(judge_id)
    if free is not None:
        return [free.judge(case) for case in cases]
    path = VERDICTS / suite / f"{safe_name(judge_id)}.jsonl"
    if not path.exists():
        raise SystemExit(f"no verdicts at {path}; run `evalh judge run --suite {suite} ...` first")
    return read_verdicts(path)


# ---------------------------------------------------------------------------
# cases / worksheet
# ---------------------------------------------------------------------------
def cmd_cases_build(args: argparse.Namespace) -> int:
    built = build_cases(DATA, labels_path=LABELS)
    check_counts(built)
    for suite in SUITES:
        path = CASES_DIR / f"{suite}.jsonl"
        if args.check:
            committed = read_cases(path) if path.exists() else []
            if committed != built[suite]:
                print(f"{path} differs from a fresh build; run `evalh cases build`")
                return 1
        else:
            write_cases(path, built[suite])
    labelled = {s: sum(c.human_label is not None for c in built[s]) for s in SUITES}
    print(" ".join(f"{s}={len(built[s])}" for s in SUITES))
    print(" ".join(f"{s}_labelled={labelled[s]}/{EXPECTED[s]}" for s in SUITES))
    return 0


def cmd_worksheet(args: argparse.Namespace) -> int:
    if args.action == "import":
        n = import_marked_worksheet(args.out_md, args.out_jsonl)
        print(f"{n} labelled rows written to {args.out_jsonl}; now run `evalh cases build`")
        return 0
    cases_b = _cases("B")
    write_worksheet(cases_b, args.out_md, args.out_jsonl, seed=args.seed)
    print(f"wrote {args.out_md} and {args.out_jsonl} ({len(cases_b)} cases, blind order)")
    return 0


# ---------------------------------------------------------------------------
# judge run
# ---------------------------------------------------------------------------
def _check_fit(judge: RubricJudge, cases: list[Case]) -> None:
    spec = judge.spec
    if spec.provider != "ollama" or spec.num_ctx is None:
        return
    longest = max(len(s) + len(p) for s, p in (judge.render(c) for c in cases))
    need = longest // CHARS_PER_TOKEN_FLOOR + spec.max_tokens
    if need > spec.num_ctx:
        raise SystemExit(
            f"the longest prompt is {longest} characters (~{need} tokens with the reply); "
            f"num_ctx {spec.num_ctx} may truncate it. Raise num_ctx for {spec.judge_id}."
        )


def cmd_judge_run(args: argparse.Namespace) -> int:
    cases = _cases(args.suite)
    if args.limit:
        cases = cases[: args.limit]

    free = _free_judge(args.judge)
    if free is not None:
        result = run_judge(free, cases, out_dir=VERDICTS, suite=args.suite)
        print(f"{args.judge}: {len(result.verdicts)} verdicts -> {result.verdicts_path}")
        return 0

    spec = JUDGE_SPECS.get(args.judge)
    if spec is None:
        known = sorted([*JUDGE_SPECS, *FAKE_JUDGES, *BASELINES])
        raise SystemExit(f"unknown judge {args.judge!r}; known: {', '.join(known)}")
    if spec.suite != args.suite:
        raise SystemExit(f"{args.judge} is a suite {spec.suite} judge, not suite {args.suite}")

    try:
        price = price_for(spec.provider, spec.model, load_pricing(PRICING))
    except UnpricedModel as exc:
        raise SystemExit(f"{exc}. Pin the price in {PRICING} before a run.") from None

    # Render every prompt before anything is called: the estimate and the fit check need them.
    planner = build_judge(args.judge, cache_dir=CACHE_DIR, offline=True)
    _check_fit(planner, cases)
    estimate = worst_case_usd((planner.render(c) for c in cases), spec.max_tokens, price)

    wrap = None
    if not args.replay and not price.is_free:
        if args.max_usd is None:
            raise SystemExit("a priced judge needs --max-usd (a hard cap for this run)")
        print(f"worst-case cost for {len(cases)} cases: ${estimate:.2f} (cap ${args.max_usd:.2f})")
        try:
            approve(estimate, args.approve_usd)
        except ApprovalRequired as exc:
            raise SystemExit(str(exc)) from None

        def wrap(inner):
            return BudgetedProvider(inner, price, args.max_usd, spec.max_tokens)

    judge = build_judge(
        args.judge,
        cache_dir=CACHE_DIR,
        offline=args.replay,
        wrap=wrap,
        allow_draft=args.allow_draft,
    )

    def progress(done: int, total: int, verdict: Verdict) -> None:
        if done % 10 == 0 or done == total:
            print(f"  {done}/{total}", file=sys.stderr)

    result = run_judge(
        judge,
        cases,
        out_dir=VERDICTS,
        suite=args.suite,
        max_usd=args.max_usd,
        price=price,
        on_progress=progress,
    )
    unparsed = sum(v.label is None for v in result.verdicts)
    print(
        f"{args.judge}: {len(result.verdicts)}/{len(cases)} verdicts, {unparsed} unparseable"
        + (f", STOPPED ({result.stopped})" if result.stopped else "")
        + f" -> {result.verdicts_path}"
    )
    return 1 if result.stopped else 0


# ---------------------------------------------------------------------------
# agree / cost / gate / cache
# ---------------------------------------------------------------------------
def cmd_agree(args: argparse.Namespace) -> int:
    cases = _cases(args.suite)
    if not any(c.human_label is not None for c in cases):
        raise SystemExit(f"suite {args.suite} has no human labels yet (run `evalh worksheet`)")
    rows = []
    for judge_id in args.judge:
        alignment = align_report(cases, _verdicts(args.suite, judge_id, cases))
        if alignment.n_missing:
            print(
                f"warning: {judge_id} has no verdict for {alignment.n_missing} cases",
                file=sys.stderr,
            )
        result = agreement(alignment.human, alignment.judge, n_boot=args.n_boot, seed=args.seed)
        rows.append((args.suite, judge_id, result))
    print(agreement_table(rows))
    print()
    print(confusion_table(rows))
    return 0


def cmd_cost(args: argparse.Namespace) -> int:
    pricing = load_pricing(PRICING)
    rows = []
    for judge_id in args.judge:
        spec = JUDGE_SPECS.get(judge_id)
        price = None
        if spec is not None:
            try:
                price = price_for(spec.provider, spec.model, pricing)
            except UnpricedModel:
                price = None
        verdicts = _verdicts(args.suite, judge_id, _cases(args.suite))
        rows.append((args.suite, judge_id, summarise(verdicts, price)))
    print(cost_table(rows))
    return 0


def cmd_gate(argv: Sequence[str]) -> int:
    return gate.main(argv)


def cmd_cache(args: argparse.Namespace) -> int:
    cache = JsonCache(CACHE_DIR)
    if args.action == "export":
        print(f"exported {cache.export_jsonl(BUNDLE)} entries to {BUNDLE}")
    else:
        if not BUNDLE.exists():
            raise SystemExit(f"{BUNDLE} does not exist yet")
        print(f"imported {cache.import_jsonl(BUNDLE)} new entries into {CACHE_DIR}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="evalh", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    cases = sub.add_parser("cases", help="build the suite A and B case files")
    cases_sub = cases.add_subparsers(dest="action", required=True)
    build = cases_sub.add_parser("build")
    build.add_argument("--check", action="store_true", help="verify, do not write")
    build.set_defaults(func=cmd_cases_build)

    sheet = sub.add_parser("worksheet", help="blind labelling sheet for suite B")
    sheet.add_argument("action", nargs="?", choices=("write", "import"), default="write")
    sheet.add_argument("--out-md", type=Path, default=WORKSHEET)
    sheet.add_argument("--out-jsonl", type=Path, default=LABELS)
    sheet.add_argument("--seed", type=int, default=42)
    sheet.set_defaults(func=cmd_worksheet)

    judge = sub.add_parser("judge", help="run a judge over a suite")
    judge_sub = judge.add_subparsers(dest="action", required=True)
    run = judge_sub.add_parser("run")
    run.add_argument("--suite", choices=SUITES, required=True)
    run.add_argument("--judge", required=True)
    run.add_argument("--replay", action="store_true", help="cache only; a miss stops the run")
    run.add_argument("--max-usd", type=float, help="hard spend cap for a priced judge")
    run.add_argument("--approve-usd", type=float, help="approve the printed worst-case estimate")
    run.add_argument("--allow-draft", action="store_true", help="dry runs on a draft rubric")
    run.add_argument("--limit", type=int, default=0, help="first N cases only (smoke runs)")
    run.set_defaults(func=cmd_judge_run)

    for name, func, help_text in (
        ("agree", cmd_agree, "agreement with the human labels"),
        ("cost", cmd_cost, "token, latency and cost ledger"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--suite", choices=SUITES, required=True)
        p.add_argument("--judge", action="append", required=True, help="repeatable")
        if name == "agree":
            p.add_argument("--n-boot", type=int, default=10_000)
            p.add_argument("--seed", type=int, default=42)
        p.set_defaults(func=func)

    sub.add_parser("gate", help="regression gate (see `evalh gate --help`)", add_help=False)

    cache = sub.add_parser("cache", help="export or import the committed replay bundle")
    cache.add_argument("action", choices=("export", "import"))
    cache.set_defaults(func=cmd_cache)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["gate"]:
        return cmd_gate(argv[1:])
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
