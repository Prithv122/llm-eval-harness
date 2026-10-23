"""`evalh`: build the cases, label them, run a judge, measure agreement, cost it, gate on it.

Every subcommand reads and writes files in the repo, so each step can be inspected and re-run on
its own. Live judge calls happen only in `evalh judge run` without `--replay`; everything else,
including every number in the README, works offline from the committed replay bundle.

Which verdict file counts as a result. A full run of an approved rubric lives at
``results/verdicts/<suite>/<judge>.jsonl`` (``<judge>.swap.jsonl`` for the swapped-answer set). A
smoke run (``--limit``) carries a ``.smoke`` tag, a draft-rubric dry run goes to
``results/drafts/``, and an incomplete run that would overwrite a complete one is written as
``.partial``. `agree`, `cost`, `rank` and `gate-input` read only the first kind, and only when its
meta file says the run is complete (`--allow-partial` overrides that for inspection).
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from . import cases as cases_mod
from . import gate, ledger, runner
from .baselines import BASELINE_SUITES, BASELINES
from .cache import JsonCache
from .cases import EXPECTED, EXPECTED_B_SWAP, CaseCountError, build_cases, check_counts
from .judges import (
    FAKE_JUDGES,
    JUDGE_SPECS,
    DraftRubricError,
    RubricJudge,
    build_judge,
)
from .ledger import (
    ApprovalRequired,
    BudgetedProvider,
    CapNotSet,
    SpendLog,
    SpendLogError,
    UnpricedModel,
    approve,
    load_pricing,
    price_for,
    round_up_to_cent,
    summarise,
    worst_case_usd,
)
from .models import SUITES, Case, Judge, Verdict, read_cases, read_verdicts, write_cases
from .providers import ReplayMiss
from .report import agreement_table, confusion_table, cost_table, difference_table
from .runner import run_judge
from .stats import agreement, align_report, kappa_difference, kendall_tau, pass_rate_by
from .worksheet import import_marked_worksheet, write_worksheet

DATA = Path("data")
CASES_DIR = DATA / "cases"
LABELS = Path("labels/answer_labels.jsonl")
ITEM_MAP = cases_mod.DEFAULT_ITEM_MAP_PATH
WORKSHEET = Path("labels/answer_sheet.md")
VERDICTS = Path("results/verdicts")
DRAFT_VERDICTS = Path("results/drafts")
SPEND_LOG = Path("results/spend.jsonl")
EXPERIMENT = Path("experiment.json")
CACHE_DIR = Path(".cache/llm")
BUNDLE = Path("results/cache/llm.jsonl")
PRICING = Path("pricing.json")

#: Case files: the two suites and the derived swapped-answer set of suite B.
CASE_FILES = ("A", "B", "B_swap")
SETS = ("main", "swap")

#: Real prompts run about 3 UTF-8 bytes per token; the hard upper bound the spend guard uses
#: (`ledger.input_token_bound`, one token per byte) is 3-4x too pessimistic to decide whether a
#: prompt fits a context window, so the fit check scales the bound back by this typical ratio.
TYPICAL_BYTES_PER_TOKEN = 3

#: Errors a user can cause or fix: they end as a one-line message, not a traceback.
_CLEAN_ERRORS = (
    ReplayMiss,
    DraftRubricError,
    FileExistsError,
    ApprovalRequired,
    UnpricedModel,
    CapNotSet,
    SpendLogError,
)


# ---------------------------------------------------------------------------
# Case sets: which cases a command works on
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class CaseSet:
    """The cases of one suite, one set (main or swap) and one named subset.

    `full` is the whole set before the subset filter. A verdict file always covers the full set,
    so the subset is applied to the cases and to the verdicts together, never to one alone.
    """

    suite: str
    set_name: str
    subset: str
    full: list[Case]
    cases: list[Case]

    @property
    def label(self) -> str:
        """The suite column of a table: ``B``, ``B (swap)``, ``A (subset A-name-in-section)``."""
        extras = []
        if self.set_name != "main":
            extras.append(self.set_name)
        if self.subset != "all":
            extras.append(f"subset {self.subset}")
        return f"{self.suite} ({', '.join(extras)})" if extras else self.suite

    @property
    def read_tag(self) -> str | None:
        """The run tag of the verdict file that covers this set."""
        return "swap" if self.set_name == "swap" else None


def _case_set(suite: str, set_name: str = "main", subset: str = "all") -> CaseSet:
    if set_name == "swap" and suite != "B":
        raise SystemExit("--set swap is defined for suite B only (the swapped-answer set)")
    path = CASES_DIR / f"{'B_swap' if set_name == 'swap' else suite}.jsonl"
    if not path.exists():
        raise SystemExit(f"{path} is missing; run `evalh cases build` first")
    full = read_cases(path)
    try:
        chosen = cases_mod.subset(full, subset)
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    if not chosen:
        raise SystemExit(f"subset {subset!r} of suite {suite} ({set_name}) has no cases")
    return CaseSet(suite, set_name, subset, full, chosen)


def _groups(case_set: CaseSet) -> list[str]:
    """The resampling cluster of each case: the source section (A) or the question (B)."""
    key = "doc_id" if case_set.suite == "A" else "qid"
    return [str(c.meta[key]) for c in case_set.cases]


def _run_tag(case_set: CaseSet, *, smoke: bool) -> str | None:
    """``swap`` for the swapped set, ``smoke`` for --limit, the subset name for a subset run."""
    parts = []
    if case_set.set_name == "swap":
        parts.append("swap")
    if smoke:
        parts.append("smoke")
    if case_set.subset != "all":
        parts.append(case_set.subset)
    return "-".join(parts) or None


# ---------------------------------------------------------------------------
# Verdicts: which files are results
# ---------------------------------------------------------------------------
def _free_judge(judge_id: str, suite: str | None = None) -> Judge | None:
    """A fake or rule judge by id (cheap, run inline), or None for an LLM judge."""
    if judge_id in FAKE_JUDGES:
        return FAKE_JUDGES[judge_id]
    if judge_id in BASELINES:
        wanted = BASELINE_SUITES.get(judge_id)
        if suite is not None and wanted is not None and wanted != suite:
            raise SystemExit(f"{judge_id} is a suite {wanted} rule, not suite {suite}")
        return BASELINES[judge_id]()
    return None


def _describe_incomplete(meta: dict | None) -> str:
    if not meta:
        return "no meta file next to it"
    parts = [f"{meta.get('n_done')}/{meta.get('n_cases_expected') or meta.get('n_cases')} judged"]
    if meta.get("stopped"):
        parts.append(f"stopped: {meta['stopped']}")
    if meta.get("tag"):
        parts.append(f"tag {meta['tag']!r}")
    return ", ".join(parts)


def _verdicts(case_set: CaseSet, judge_id: str, *, allow_partial: bool = False) -> list[Verdict]:
    """Verdicts for `case_set.cases`: recorded for an LLM judge, computed inline for a free one.

    An LLM judge's verdict file must belong to a complete run. Smoke, partial and draft files are
    never looked at: they have their own names or directory, so no path built here can reach them.
    """
    free = _free_judge(judge_id, case_set.suite)
    if free is not None:
        return [free.judge(case) for case in case_set.cases]

    path, meta_path = runner.run_paths(VERDICTS, case_set.suite, judge_id, case_set.read_tag)
    if not path.exists():
        hint = ""
        draft_path, _ = runner.run_paths(
            DRAFT_VERDICTS, case_set.suite, judge_id, case_set.read_tag
        )
        if draft_path.exists():
            hint = f" ({draft_path} is a draft-rubric dry run and is never a result)"
        set_flag = " --set swap" if case_set.set_name == "swap" else ""
        raise SystemExit(
            f"no verdicts at {path}{hint}; run "
            f"`evalh judge run --suite {case_set.suite} --judge {judge_id}{set_flag}` first"
        )
    meta = runner.load_run_meta(meta_path)
    if not runner.is_complete(meta):
        detail = _describe_incomplete(meta)
        if not allow_partial:
            raise SystemExit(
                f"{path} is not a complete run ({detail}); only complete runs are results. "
                "Pass --allow-partial to read it anyway, for inspection."
            )
        print(f"warning: {path} is not a complete run ({detail})", file=sys.stderr)

    verdicts = read_verdicts(path)
    known = {c.case_id for c in case_set.full}
    unknown = sorted({v.case_id for v in verdicts} - known)
    if unknown:
        raise SystemExit(
            f"{path} has verdicts for {len(unknown)} unknown cases (first: {unknown[0]!r}); "
            "it was written for a different case file"
        )
    wanted = {c.case_id for c in case_set.cases}
    return [v for v in verdicts if v.case_id in wanted]


def _add_set_args(parser: argparse.ArgumentParser, *, partial: bool = True) -> None:
    parser.add_argument(
        "--set",
        dest="case_set",
        choices=SETS,
        default="main",
        help="main: the suite's cases (default); swap: B_swap, every answer moved to another "
        "question (suite B only)",
    )
    parser.add_argument(
        "--subset",
        choices=cases_mod.SUBSET_NAMES,
        default="all",
        help="named sensitivity subset, applied to cases and verdicts together",
    )
    if partial:
        parser.add_argument(
            "--allow-partial",
            action="store_true",
            help="also read a verdict file whose run did not complete (inspection only)",
        )


# ---------------------------------------------------------------------------
# cases / worksheet
# ---------------------------------------------------------------------------
def _n_labelled(cases: list[Case]) -> int:
    return sum(c.human_label is not None for c in cases)


def cmd_cases_build(args: argparse.Namespace) -> int:
    built = build_cases(DATA, labels_path=LABELS, item_map_path=ITEM_MAP)
    check_counts(built)
    swapped = cases_mod.build_swapped_b(built["B"])
    if len(swapped) != EXPECTED_B_SWAP:
        raise CaseCountError(f"B_swap: {len(swapped)} cases, expected {EXPECTED_B_SWAP}")
    files = {"A": built["A"], "B": built["B"], "B_swap": swapped}
    for name in CASE_FILES:
        path = CASES_DIR / f"{name}.jsonl"
        if args.check:
            committed = read_cases(path) if path.exists() else []
            if committed != files[name]:
                print(f"{path} differs from a fresh build; run `evalh cases build`")
                return 1
        else:
            write_cases(path, files[name])
    print(" ".join(f"{name}={len(files[name])}" for name in CASE_FILES))
    expected = {**EXPECTED, "B_swap": EXPECTED_B_SWAP}
    print(
        " ".join(
            f"{name}_labelled={_n_labelled(files[name])}/{expected[name]}" for name in CASE_FILES
        )
    )
    return 0


def cmd_worksheet(args: argparse.Namespace) -> int:
    if args.action == "import":
        n = import_marked_worksheet(args.out_md, args.out_jsonl)
        print(f"{n} labelled rows written to {args.out_jsonl}; now run `evalh cases build`")
        return 0
    cases_b = _case_set("B").cases
    write_worksheet(cases_b, args.out_md, args.out_jsonl, seed=args.seed, out_map=args.out_map)
    print(
        f"wrote {args.out_md}, {args.out_jsonl} and {args.out_map} "
        f"({len(cases_b)} cases, blind order)"
    )
    return 0


# ---------------------------------------------------------------------------
# judge run
# ---------------------------------------------------------------------------
def _check_fit(judge: RubricJudge, pairs: Sequence[tuple[str, str]]) -> None:
    """Refuse a local run whose longest prompt may not fit the model's context window.

    Ollama cuts an over-long prompt at its start without an error, which would drop the passages
    a suite-B judge is meant to read. The size comes from `ledger.input_token_bound`, scaled back
    from its one-token-per-byte ceiling to a typical ratio (see `TYPICAL_BYTES_PER_TOKEN`);
    `RubricJudge` also checks the prompt size Ollama reports after each call.
    """
    spec = judge.spec
    if spec.provider != "ollama" or spec.num_ctx is None:
        return
    longest_bound = max(ledger.input_token_bound(s, p) for s, p in pairs)
    overhead = ledger.INPUT_OVERHEAD_TOKENS
    typical = (longest_bound - overhead) // TYPICAL_BYTES_PER_TOKEN + overhead
    need = typical + spec.max_tokens
    if need > spec.num_ctx:
        raise SystemExit(
            f"the longest prompt is about {typical} tokens ({longest_bound} at one token per "
            f"byte), ~{need} with the reply; num_ctx {spec.num_ctx} may truncate it. "
            f"Raise num_ctx for {spec.judge_id}."
        )


def _money(x: float) -> str:
    return f"${x:.4f}"


def cmd_judge_run(args: argparse.Namespace) -> int:
    case_set = _case_set(args.suite, args.case_set, args.subset)
    cases = case_set.cases[: args.limit] if args.limit else case_set.cases
    tag = _run_tag(case_set, smoke=bool(args.limit))
    expected_n = len(case_set.full)

    free = _free_judge(args.judge, args.suite)
    if free is not None:
        result = run_judge(
            free, cases, out_dir=VERDICTS, suite=args.suite, tag=tag, expected_n=expected_n
        )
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
    draft = not planner.rubric.approved
    if draft and not (args.replay or args.allow_draft):
        raise DraftRubricError(
            f"rubric {spec.rubric} is a draft; the owner approves it (first line "
            "`status: approved`) before any live judge call, or pass --allow-draft for a dry run"
        )
    pairs = [planner.render(c) for c in cases]
    _check_fit(planner, pairs)

    wrap = None
    run_max_usd: float | None = args.max_usd
    if not args.replay and not price.is_free:
        run_max_usd, wrap = _hosted_guard(args, spec, price, pairs, len(cases), tag)

    out_dir = DRAFT_VERDICTS if draft else VERDICTS
    if draft:
        print(
            f"rubric {spec.rubric} is a draft: verdicts go to {out_dir.as_posix()}/, "
            f"not {VERDICTS.as_posix()}/; a dry run is never reported and never read by agree"
        )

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
        out_dir=out_dir,
        suite=args.suite,
        max_usd=run_max_usd,
        price=price,
        on_progress=progress,
        tag=tag,
        expected_n=expected_n,
    )
    unparsed = sum(v.label is None for v in result.verdicts)
    print(
        f"{args.judge}: {len(result.verdicts)}/{len(cases)} verdicts, {unparsed} unparseable"
        + (f", STOPPED ({result.stopped})" if result.stopped else "")
        + f" -> {result.verdicts_path}"
    )
    if result.stopped:
        print(f"stopped: {result.stop_message}", file=sys.stderr)
        return 1
    if not result.complete:
        print(f"note: not a complete run ({tag or 'partial'}); agree will not read it as a result")
    return 0


def _hosted_guard(args, spec, price, pairs, n_cases, tag):
    """Print the budget, require the exact approval, and return (run allowance, provider wrap)."""
    try:
        cap = ledger.experiment_cap(ledger.load_experiment(EXPERIMENT))
    except FileNotFoundError:
        raise SystemExit(
            f"{EXPERIMENT} is missing; it holds the experiment-wide spend cap"
        ) from None
    except CapNotSet as exc:
        raise SystemExit(str(exc)) from None
    spent = ledger.total_spent(SPEND_LOG)
    remaining = max(0.0, cap - spent)
    allowance = remaining if args.max_usd is None else min(remaining, args.max_usd)

    estimate = worst_case_usd(pairs, spec.max_tokens, price)
    print(f"worst-case cost for {n_cases} cases: ${round_up_to_cent(estimate):.2f}")
    print(
        f"experiment cap ${cap:.2f}; spent so far {_money(spent)} ({SPEND_LOG}); "
        f"remaining {_money(remaining)}"
    )
    if args.max_usd is not None:
        print(f"this run's cap (--max-usd): ${args.max_usd:.2f}")
    if estimate > allowance:
        print(
            f"note: the worst case is above this run's allowance of {_money(allowance)}, so the "
            "run may stop at the cap (a stopped run is recorded, never switched to another model)"
        )
    approve(estimate, args.approve_usd)

    def wrap(inner):
        return BudgetedProvider(
            inner,
            price,
            cap,
            spec.max_tokens,
            already_spent_usd=spent,
            run_max_usd=args.max_usd,
            spend_log=SpendLog(SPEND_LOG),
            judge_id=spec.judge_id,
            suite=args.suite,
            tag=tag,
        )

    return allowance, wrap


# ---------------------------------------------------------------------------
# agree / cost / rank
# ---------------------------------------------------------------------------
def _aligned(case_set: CaseSet, judge_id: str, *, allow_partial: bool):
    alignment = align_report(
        case_set.cases, _verdicts(case_set, judge_id, allow_partial=allow_partial)
    )
    if alignment.n_missing:
        print(
            f"warning: {judge_id} has no verdict for {alignment.n_missing} cases",
            file=sys.stderr,
        )
    return alignment


def _require_labels(case_set: CaseSet) -> None:
    if not any(c.human_label is not None for c in case_set.cases):
        raise SystemExit(f"suite {case_set.suite} has no human labels yet (run `evalh worksheet`)")


def cmd_agree(args: argparse.Namespace) -> int:
    case_set = _case_set(args.suite, args.case_set, args.subset)
    _require_labels(case_set)
    groups = None if args.no_cluster else _groups(case_set)
    rows = []
    aligned = {}
    for judge_id in args.judge:
        alignment = aligned[judge_id] = _aligned(
            case_set, judge_id, allow_partial=args.allow_partial
        )
        result = agreement(
            alignment.human, alignment.judge, groups=groups, n_boot=args.n_boot, seed=args.seed
        )
        rows.append((case_set.label, judge_id, result))
    print(agreement_table(rows))
    print()
    print(confusion_table(rows))

    if args.vs:
        diffs = []
        others = {
            vs_id: _aligned(case_set, vs_id, allow_partial=args.allow_partial)
            for vs_id in dict.fromkeys(args.vs)
        }
        for judge_id in args.judge:
            mine = aligned[judge_id]
            for vs_id, theirs in others.items():
                if vs_id == judge_id:
                    continue
                diff = kappa_difference(
                    mine.human,
                    mine.judge,
                    theirs.judge,
                    groups=groups,
                    n_boot=args.n_boot,
                    seed=args.seed,
                )
                diffs.append((case_set.label, f"{judge_id} vs {vs_id}", diff))
        if diffs:
            print()
            print(difference_table(diffs))
    return 0


def cmd_cost(args: argparse.Namespace) -> int:
    pricing = load_pricing(PRICING)
    case_set = _case_set(args.suite, args.case_set, args.subset)
    rows = []
    for judge_id in args.judge:
        spec = JUDGE_SPECS.get(judge_id)
        price = None
        if spec is not None:
            try:
                price = price_for(spec.provider, spec.model, pricing)
            except UnpricedModel:
                price = None
        verdicts = _verdicts(case_set, judge_id, allow_partial=args.allow_partial)
        rows.append((case_set.label, judge_id, summarise(verdicts, price)))
    print(cost_table(rows))
    return 0


def _md_table(header: Sequence[str], body: Sequence[Sequence[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(row) + " |" for row in body]
    return "\n".join(lines)


def _order(rates: dict[str, float]) -> str:
    """Arms best first; arms with the same pass rate are joined with ``=``."""
    tiers: list[list[str]] = []
    last: float | None = None
    for arm, rate in sorted(rates.items(), key=lambda kv: (-kv[1], kv[0])):
        if last is not None and math.isclose(rate, last, abs_tol=1e-12):
            tiers[-1].append(arm)
        else:
            tiers.append([arm])
        last = rate
    return " > ".join(" = ".join(tier) for tier in tiers)


def _sign(tau: float) -> str:
    if math.isnan(tau):
        return "undefined (one ranking is all ties)"
    return "positive" if tau > 0 else "negative" if tau < 0 else "zero"


def cmd_rank(args: argparse.Namespace) -> int:
    case_set = _case_set("B", args.case_set, args.subset)
    _require_labels(case_set)
    labelled = [i for i, c in enumerate(case_set.cases) if c.human_label is not None]
    arms = [str(case_set.cases[i].meta["arm"]) for i in labelled]
    if len(set(arms)) < 2:
        raise SystemExit("rank needs at least two arms among the human-labelled cases")
    human_rates = pass_rate_by(arms, [case_set.cases[i].human_label for i in labelled])
    n_by_arm = {arm: arms.count(arm) for arm in human_rates}

    rate_rows, order_rows = [], []
    for judge_id in args.judge:
        alignment = _aligned(case_set, judge_id, allow_partial=args.allow_partial)
        judge_rates = pass_rate_by(arms, [alignment.judge[i] for i in labelled])
        for arm in human_rates:
            rate_rows.append(
                [
                    judge_id,
                    arm,
                    str(n_by_arm[arm]),
                    f"{human_rates[arm]:.3f}",
                    f"{judge_rates[arm]:.3f}",
                ]
            )
        tau = kendall_tau(human_rates, judge_rates)
        exact = _order(human_rates) == _order(judge_rates)
        order_rows.append(
            [
                judge_id,
                _order(human_rates),
                _order(judge_rates),
                "n/a" if math.isnan(tau) else f"{tau:.3f}",
                _sign(tau),
                "yes" if exact else "no",
            ]
        )
    print(
        f"Rank agreement on {case_set.label}: pass rate per production-rag arm, by the judge and "
        f"by the human labels, on the same {len(labelled)} labelled cases "
        "(an unparseable verdict counts as not passing).\n"
    )
    print(_md_table(["Judge", "Arm", "n", "Human pass rate", "Judge pass rate"], rate_rows))
    print()
    print(
        _md_table(
            ["Judge", "Human order", "Judge order", "Kendall tau-b", "Sign", "Exact match"],
            order_rows,
        )
    )
    print(
        f"\nNote: with {len(human_rates)} items only the exact match and the sign of tau mean "
        "anything; a tau of 0.333 or 1.000 is not a measured correlation. Exploratory: no "
        "verdict rests on it."
    )
    return 0


# ---------------------------------------------------------------------------
# gate-input / gate / cache
# ---------------------------------------------------------------------------
def _consistent(values: Sequence[str], what: str, judge_id: str) -> str | None:
    distinct = set(values)
    if len(distinct) > 1:
        shown = ", ".join(repr(v[:12] + "..." if len(v) > 12 else v) for v in sorted(distinct))
        raise SystemExit(
            f"the verdicts of {judge_id} carry {len(distinct)} different {what} values ({shown}); "
            "a gate input needs one judge setup, so this run cannot be gated"
        )
    value = next(iter(distinct), "")
    return value or None


def cmd_gate_input(args: argparse.Namespace) -> int:
    case_set = _case_set(args.suite, args.case_set, "all")
    cases = case_set.cases
    if (args.arm or args.exclude_refusals) and args.suite != "B":
        raise SystemExit("--arm and --exclude-refusals are defined for suite B only")
    if args.arm:
        arms = sorted({str(c.meta["arm"]) for c in cases})
        if args.arm not in arms:
            raise SystemExit(f"unknown arm {args.arm!r}; arms: {', '.join(arms)}")
        cases = [c for c in cases if c.meta["arm"] == args.arm]
    if args.exclude_refusals:
        cases = [c for c in cases if not (c.meta["refused"] or c.meta.get("pipeline_substituted"))]
    if not cases:
        raise SystemExit("no cases left after --arm / --exclude-refusals")

    narrowed = CaseSet(case_set.suite, case_set.set_name, "all", case_set.full, cases)
    verdicts = _verdicts(narrowed, args.judge)
    if len(verdicts) != len(cases):
        raise SystemExit(
            f"{args.judge} has verdicts for {len(verdicts)} of the {len(cases)} cases selected"
        )
    rubric = _consistent([v.rubric_sha256 for v in verdicts], "rubric_sha256", args.judge)
    model = _consistent([v.model for v in verdicts], "model", args.judge)

    key = args.key or ("qid" if args.arm else None)
    parts = [f"suite {args.suite}", f"set {case_set.set_name}", f"judge {args.judge}"]
    if args.arm:
        parts.append(f"arm {args.arm}")
    if args.exclude_refusals:
        parts.append("refusals excluded")
    try:
        run = gate.run_from_verdicts(
            args.suite,
            args.judge,
            "evalh gate-input: " + ", ".join(parts),
            verdicts,
            rubric_sha256=rubric,
            model=model,
        )
        if key == "pair":
            # A swapped case is keyed by the answer slot it replaced, so main and swap line up
            # case for case across all three arms.
            mapping = {c.case_id: str(c.meta.get("swap_of", c.case_id)) for c in cases}
            run = gate.rekey(run, mapping, key=key)
        elif key:
            run = gate.rekey(run, {c.case_id: str(c.meta[key]) for c in cases}, key=key)
    except gate.InvalidGateInput as exc:
        raise SystemExit(f"cannot build a gate input: {exc}") from None
    gate.save_run(args.out, run)
    print(
        f"wrote {args.out}: {', '.join(parts)}, n={run.n}"
        + (f", keyed by {key}" if key else "")
        + f", pass rate {run.pass_rate:.3f} ({run.n_unparseable} unparseable)"
    )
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


GATE_INPUT_HELP = """\
Write a gate input (see `evalh gate`) from one judge's recorded verdicts, or from a fake or rule
judge run inline. The rubric hash and model are taken from the verdicts (they must agree across
them). --arm keeps one production-rag arm's cases and keys them by question id, so two arms can be
gated against each other. The pre-registered mechanism test is the swapped-answer set against the
main run of the same arm, both keyed by question id and both from the same judge:
  evalh gate-input --suite B --judge J --arm A --exclude-refusals --out base.json
  evalh gate-input --suite B --judge J --arm A --set swap --out cand.json
  evalh gate --baseline base.json --candidate cand.json
It must trip (exit 1); the same file against itself must pass (exit 0). The swap set leaves out
the refusal rows, so the main run needs --exclude-refusals for the two to cover the same
questions.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="evalh", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    cases = sub.add_parser("cases", help="build the suite A, suite B and B_swap case files")
    cases_sub = cases.add_subparsers(dest="action", required=True)
    build = cases_sub.add_parser("build")
    build.add_argument("--check", action="store_true", help="verify all three files, write none")
    build.set_defaults(func=cmd_cases_build)

    sheet = sub.add_parser("worksheet", help="blind labelling sheet for suite B")
    sheet.add_argument("action", nargs="?", choices=("write", "import"), default="write")
    sheet.add_argument("--out-md", type=Path, default=WORKSHEET)
    sheet.add_argument("--out-jsonl", type=Path, default=LABELS)
    sheet.add_argument("--out-map", type=Path, default=ITEM_MAP, help="item id -> case id map")
    sheet.add_argument("--seed", type=int, default=42)
    sheet.set_defaults(func=cmd_worksheet)

    judge = sub.add_parser("judge", help="run a judge over a suite")
    judge_sub = judge.add_subparsers(dest="action", required=True)
    run = judge_sub.add_parser("run")
    run.add_argument("--suite", choices=SUITES, required=True)
    run.add_argument("--judge", required=True)
    _add_set_args(run, partial=False)
    run.add_argument("--replay", action="store_true", help="cache only; a miss stops the run")
    run.add_argument(
        "--max-usd",
        type=float,
        help="optional cap for this run alone; the experiment cap always applies",
    )
    run.add_argument(
        "--approve-usd",
        type=float,
        help="approve exactly the printed worst-case estimate (any other amount is refused)",
    )
    run.add_argument(
        "--allow-draft",
        action="store_true",
        help="dry run on a draft rubric; verdicts go to results/drafts/",
    )
    run.add_argument(
        "--limit",
        type=int,
        default=0,
        help="first N cases only: a smoke run, written under a .smoke tag, never a result",
    )
    run.set_defaults(func=cmd_judge_run)

    for name, func, help_text in (
        ("agree", cmd_agree, "agreement with the human labels"),
        ("cost", cmd_cost, "token, latency and cost ledger"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--suite", choices=SUITES, required=True)
        p.add_argument("--judge", action="append", required=True, help="repeatable")
        _add_set_args(p)
        if name == "agree":
            p.add_argument("--n-boot", type=int, default=10_000)
            p.add_argument("--seed", type=int, default=42)
            p.add_argument(
                "--no-cluster",
                action="store_true",
                help="resample single cases instead of whole sections (A) or questions (B)",
            )
            p.add_argument(
                "--vs",
                action="append",
                default=[],
                metavar="JUDGE",
                help="also test each --judge against JUDGE: paired bootstrap of the kappa "
                "difference (repeatable)",
            )
        p.set_defaults(func=func)

    rank = sub.add_parser("rank", help="suite B: do judge and humans order the 3 arms alike?")
    rank.add_argument("--suite", choices=("B",), default="B")
    rank.add_argument("--judge", action="append", required=True, help="repeatable")
    _add_set_args(rank)
    rank.set_defaults(func=cmd_rank)

    gate_input = sub.add_parser(
        "gate-input",
        help="gate input from a judge's verdicts",
        description=GATE_INPUT_HELP,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    gate_input.add_argument("--suite", choices=SUITES, required=True)
    gate_input.add_argument("--judge", required=True)
    gate_input.add_argument(
        "--set",
        dest="case_set",
        choices=SETS,
        default="main",
        help="main (default) or swap (the swapped-answer set, suite B)",
    )
    gate_input.add_argument("--arm", help="keep one production-rag arm; implies --key qid")
    gate_input.add_argument(
        "--key",
        choices=("qid", "pair"),
        help="key by question id, or by answer slot ('pair': a swapped case takes the id of "
        "the case it replaced, so the swap set gates against the main set across all arms)",
    )
    gate_input.add_argument(
        "--exclude-refusals",
        action="store_true",
        help="drop refusal and pipeline-substituted rows, as the swap set does",
    )
    gate_input.add_argument("--out", type=Path, required=True)
    gate_input.set_defaults(func=cmd_gate_input)

    sub.add_parser(
        "gate", help="regression gate: --mode paired|band (see `evalh gate --help`)", add_help=False
    )

    cache = sub.add_parser("cache", help="export or import the committed replay bundle")
    cache.add_argument("action", choices=("export", "import"))
    cache.set_defaults(func=cmd_cache)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["gate"]:
        return cmd_gate(argv[1:])
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except _CLEAN_ERRORS as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    raise SystemExit(main())
