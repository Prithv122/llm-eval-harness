"""A CI regression gate on a suite's judged pass rate.

The gate compares a candidate run (a changed prompt or model, judged) against a stored
baseline run, and fails when the pass rate has fallen by more than chance explains. It is only
meaningful once the judge has shown, in `evalh.stats`, that it agrees with humans; the gate does
not check that itself.

Paired mode (the default, ``mode="paired"``). The candidate is judged on the SAME cases as the
baseline, so each case gives a pair of verdicts and only the DISCORDANT pairs carry information:
`b` cases that passed in the baseline and not in the candidate, `c` the reverse (a ``None``
verdict counts as not passing). Under "nothing changed", a discordant pair is equally likely to
go either way, so `b` is Binomial(b + c, 1/2). The gate fails when the one-sided exact McNemar
p-value, P(X >= b), is below ``alpha`` AND the pass rate dropped. In plain words: it fails only
when regressions outnumber improvements by more than a fair coin would. It is exact (a binomial
tail from `math.comb`), needs no resampling, and a candidate that only improves can never trip it.

Band mode (``mode="band"``, the older rule). Resample the baseline's cases with replacement, take
the ``alpha`` quantile of the resampled pass rates, and fail when the candidate falls below the
baseline pass rate minus that band. That models drawing NEW cases, which is not what happens when
both runs use the same cases, so it is kept for comparison and for runs that are genuinely
unpaired. For a 0/1 outcome, resampling n cases is a Binomial(n, p) draw divided by n.

What the gate cannot see. With few cases the test has little power: `min_detectable_drop` says
how large a real drop has to be before the gate catches it. A small, perfect baseline is also
brittle in band mode (no spread, so one failure trips it).

Comparability. Runs are keyed by case id by default. A suite-B case id embeds the model arm, so
two models' answers to the same question have different ids; `rekey` re-labels a run by a shared
key (for example the question id) so the two runs line up. A run may also carry the rubric hash
and model that judged it; `check` refuses to compare runs judged differently, because a judge
change is not a regression in the system under test, unless ``allow_judge_change`` is set.

Exit codes of `main`: 0 pass, 1 regression, 2 invalid input. A ``None`` verdict (unparseable
or failed) counts as not passing and is reported for both runs.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from .models import SUITES, Verdict
from .stats import Label, pass_rate

EXIT_PASS = 0
EXIT_REGRESSION = 1
EXIT_INVALID = 2

MODES = ("paired", "band")

_EPS = 1e-12  # float slack so a pass rate equal to the threshold is not a failure
_MAX_LISTED_IDS = 8


class InvalidGateInput(ValueError):
    """The two runs cannot be compared, or a run file is malformed (exit code 2)."""


@dataclass(frozen=True)
class GateRun:
    """One judged run of one suite: the judge, where it came from, and a label per case.

    `key` names what the verdicts are keyed by: ``None`` means the case id as written,
    anything else (for example ``"qid"``) means `rekey` re-labelled them. `rubric_sha256` and
    `model` identify the judge setup when known; `check` refuses to compare runs whose values
    differ.
    """

    suite: str
    judge_id: str
    source: str
    labels: dict[str, Label]
    key: str | None = None
    rubric_sha256: str | None = None
    model: str | None = None

    @property
    def n(self) -> int:
        return len(self.labels)

    @property
    def n_unparseable(self) -> int:
        return sum(1 for x in self.labels.values() if x is None)

    @property
    def pass_rate(self) -> float:
        return pass_rate(list(self.labels.values()))


def _optional_str(value: Any, name: str) -> str | None:
    if value is not None and not isinstance(value, str):
        raise InvalidGateInput(f"{name} must be a string or null, got {value!r}")
    return value


def run_from_verdicts(
    suite: str,
    judge_id: str,
    source: str,
    verdicts: Iterable[Verdict | Mapping[str, Any]],
    *,
    key: str | None = None,
    rubric_sha256: str | None = None,
    model: str | None = None,
) -> GateRun:
    """Build a run from `Verdict` objects or ``{"case_id", "label"}`` mappings."""
    if suite not in SUITES:
        raise InvalidGateInput(f"suite must be one of {SUITES}, got {suite!r}")
    labels: dict[str, Label] = {}
    for v in verdicts:
        case_id, label = (
            (v.case_id, v.label) if isinstance(v, Verdict) else (v["case_id"], v["label"])
        )
        if not isinstance(case_id, str):
            raise InvalidGateInput(f"case_id must be a string, got {case_id!r}")
        if label is not None and not isinstance(label, bool):
            raise InvalidGateInput(f"label for {case_id!r} must be true, false or null")
        if case_id in labels:
            raise InvalidGateInput(f"duplicate case_id {case_id!r}")
        labels[case_id] = label
    if not labels:
        raise InvalidGateInput("a run needs at least one verdict")
    return GateRun(
        suite=suite,
        judge_id=judge_id,
        source=source,
        labels=labels,
        key=_optional_str(key, "key"),
        rubric_sha256=_optional_str(rubric_sha256, "rubric_sha256"),
        model=_optional_str(model, "model"),
    )


def rekey(run: GateRun, mapping: Mapping[str, str], *, key: str = "qid") -> GateRun:
    """Re-label a run's verdicts by `mapping` (case id -> shared key), recording `key`.

    Use it when two runs answer the same underlying items under different case ids, such as
    suite-B answers from two models to the same questions (``B-<qid>-<arm>``): key both by qid
    and the runs line up. Every case id must be in `mapping` and the new keys must be unique,
    otherwise two verdicts would collapse into one.
    """
    labels: dict[str, Label] = {}
    for case_id, label in run.labels.items():
        if case_id not in mapping:
            raise InvalidGateInput(f"no {key} for case id {case_id!r}")
        new = mapping[case_id]
        if new in labels:
            raise InvalidGateInput(f"two cases map to the same {key} {new!r}")
        labels[new] = label
    return replace(run, labels=labels, key=key)


def save_run(path: Path, run: GateRun) -> None:
    payload: dict[str, Any] = {
        "suite": run.suite,
        "judge_id": run.judge_id,
        "source": run.source,
    }
    for name in ("key", "rubric_sha256", "model"):
        if getattr(run, name) is not None:
            payload[name] = getattr(run, name)
    payload["verdicts"] = [{"case_id": k, "label": v} for k, v in run.labels.items()]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_run(path: Path) -> GateRun:
    """Read a run file; the optional `key`, `rubric_sha256` and `model` fields may be absent."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidGateInput(f"cannot read gate run {path}: {exc}") from exc
    try:
        return run_from_verdicts(
            data["suite"],
            data["judge_id"],
            data["source"],
            data["verdicts"],
            key=data.get("key"),
            rubric_sha256=data.get("rubric_sha256"),
            model=data.get("model"),
        )
    except (KeyError, TypeError) as exc:
        raise InvalidGateInput(f"{path}: missing or malformed field ({exc!r})") from exc


# ---------------------------------------------------------------------------
# The two decision rules
# ---------------------------------------------------------------------------
def band(
    baseline_labels: Sequence[Label], *, n_boot: int = 10_000, seed: int = 0, alpha: float = 0.05
) -> float:
    """Largest pass-rate drop that is still within resampling noise of the baseline.

    Baseline pass rate minus the ``alpha`` quantile of its bootstrap distribution, never
    negative. Deterministic for a given seed.
    """
    n = len(baseline_labels)
    if n == 0:
        raise InvalidGateInput("cannot build a band from zero baseline cases")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be in (0, 1)")
    if n_boot < 1:
        raise ValueError("n_boot must be >= 1")
    rate = pass_rate(baseline_labels)
    rng = np.random.default_rng(seed)
    draws = rng.binomial(n, rate, size=n_boot) / n
    return max(0.0, float(rate - np.quantile(draws, alpha)))


def mcnemar_p(n_regressed: int, n_improved: int) -> float:
    """One-sided exact McNemar p-value: P(X >= n_regressed) for X ~ Binomial(b + c, 1/2).

    `n_regressed` (b) is the number of cases that passed in the baseline and not in the
    candidate; `n_improved` (c) the reverse. Small means regressions outnumber improvements by
    more than a fair coin would. With no discordant pairs there is no evidence either way: 1.0.
    """
    if n_regressed < 0 or n_improved < 0:
        raise ValueError("discordant counts must be >= 0")
    n_d = n_regressed + n_improved
    if n_d == 0:
        return 1.0
    tail = sum(math.comb(n_d, k) for k in range(n_regressed, n_d + 1))
    return tail / 2**n_d


def _reject_table(k_pass: int, n_fail: int, alpha: float) -> np.ndarray:
    """reject[b, c]: the paired gate fires for b regressions and c improvements."""
    table = np.zeros((k_pass + 1, n_fail + 1), dtype=bool)
    for b in range(k_pass + 1):
        for c in range(n_fail + 1):
            table[b, c] = b > c and mcnemar_p(b, c) < alpha
    return table


def detection_power(
    n: int,
    baseline_pass_rate: float,
    drop: float,
    *,
    alpha: float = 0.05,
    n_sim: int = 4000,
    seed: int = 0,
    improve_rate: float = 0.0,
) -> float:
    """Simulated probability that the paired gate fires when the true pass rate falls by `drop`.

    Assumptions, all deliberately favourable to the gate, so the true power is no higher:
    the baseline has exactly ``round(n * baseline_pass_rate)`` passes; each baseline pass fails
    in the candidate independently with the probability that gives an expected net drop of
    `drop`; each baseline failure passes in the candidate with probability `improve_rate`
    (default 0: the change breaks things and fixes nothing, and the judge is noiseless). Real
    runs have judge noise and a candidate that fixes some cases, so raise `improve_rate` to see
    how fast power falls.
    """
    k_pass, n_fail = _split(n, baseline_pass_rate)
    if not 0.0 <= improve_rate <= 1.0:
        raise ValueError("improve_rate must be in [0, 1]")
    if k_pass == 0:
        return 0.0
    r = (drop * n + n_fail * improve_rate) / k_pass
    if r < 0 or r > 1 + _EPS:
        raise ValueError("drop is not reachable from this baseline")
    rng = np.random.default_rng(seed)
    b = rng.binomial(k_pass, min(r, 1.0), size=n_sim)
    c = rng.binomial(n_fail, improve_rate, size=n_sim)
    return float(_reject_table(k_pass, n_fail, alpha)[b, c].mean())


def _split(n: int, baseline_pass_rate: float) -> tuple[int, int]:
    if n < 1:
        raise ValueError("n must be >= 1")
    if not 0.0 <= baseline_pass_rate <= 1.0:
        raise ValueError("baseline_pass_rate must be in [0, 1]")
    k_pass = round(n * baseline_pass_rate)
    return k_pass, n - k_pass


def min_detectable_drop(
    n: int,
    baseline_pass_rate: float,
    *,
    alpha: float = 0.05,
    power: float = 0.8,
    n_sim: int = 4000,
    seed: int = 0,
    improve_rate: float = 0.0,
) -> float:
    """Smallest pass-rate drop (a whole number of cases over `n`) the paired gate catches.

    Searches drops of 1, 2, ... cases and returns the first whose simulated `detection_power`
    reaches `power`, as a fraction of `n`; ``nan`` when even losing every baseline pass is not
    enough (a baseline with too few passes to ever reach p < alpha). The same assumptions and
    caveats as `detection_power` apply: this is the best case for the gate, so a real drop
    smaller than this is not reliably seen, and a real drop of this size may still be missed
    when the judge is noisy. Common random numbers across drops keep the search monotone.
    """
    if not 0.0 < power < 1.0:
        raise ValueError("power must be in (0, 1)")
    k_pass, n_fail = _split(n, baseline_pass_rate)
    for k in range(1, k_pass + 1):
        needed = (k + n_fail * improve_rate) / k_pass
        if needed > 1 + _EPS:
            break
        p = detection_power(
            n,
            baseline_pass_rate,
            k / n,
            alpha=alpha,
            n_sim=n_sim,
            seed=seed,
            improve_rate=improve_rate,
        )
        if p >= power:
            return k / n
    return math.nan


# ---------------------------------------------------------------------------
# Check
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class GateResult:
    """Outcome of one comparison. `band` and `threshold` are set only in band mode,
    `p_value` only in paired mode; `n_regressed` / `n_improved` are the discordant pairs
    (pass -> not-pass, not-pass -> pass) in both."""

    suite: str
    judge_id: str
    n: int
    baseline_pass_rate: float
    candidate_pass_rate: float
    band: float | None
    threshold: float | None
    passed: bool
    reason: str
    baseline_unparseable: int
    candidate_unparseable: int
    mode: str = "paired"
    n_regressed: int = 0
    n_improved: int = 0
    p_value: float | None = None
    alpha: float = 0.05
    judge_changed: bool = False

    @property
    def exit_code(self) -> int:
        return EXIT_PASS if self.passed else EXIT_REGRESSION


def _listed(ids: Iterable[str]) -> str:
    ordered = sorted(ids)
    shown = ", ".join(ordered[:_MAX_LISTED_IDS])
    extra = len(ordered) - _MAX_LISTED_IDS
    return shown + (f", ... and {extra} more" if extra > 0 else "")


def _judge_differences(baseline: GateRun, candidate: GateRun) -> list[str]:
    return [
        f"{name} baseline {getattr(baseline, name)!r}, candidate {getattr(candidate, name)!r}"
        for name in ("judge_id", "rubric_sha256", "model")
        if getattr(baseline, name) != getattr(candidate, name)
    ]


def _validate(baseline: GateRun, candidate: GateRun, allow_judge_change: bool) -> bool:
    """Raise unless the runs are comparable; return True when the judge setup differs."""
    if baseline.suite != candidate.suite:
        raise InvalidGateInput(
            f"suites differ: baseline is {baseline.suite}, candidate is {candidate.suite}"
        )
    if baseline.key != candidate.key:
        raise InvalidGateInput(
            f"runs are keyed differently: baseline by {baseline.key or 'case id'}, "
            f"candidate by {candidate.key or 'case id'}; rekey both the same way"
        )
    differences = _judge_differences(baseline, candidate)
    if differences and not allow_judge_change:
        raise InvalidGateInput(
            "judge setup differs: " + "; ".join(differences) + "; a changed judge is not a "
            "changed system under test (pass allow_judge_change to compare anyway)"
        )
    noun = baseline.key or "case id"
    only_base = baseline.labels.keys() - candidate.labels.keys()
    only_cand = candidate.labels.keys() - baseline.labels.keys()
    if only_base or only_cand:
        parts = []
        if only_base:
            parts.append(f"in baseline only ({len(only_base)}): {_listed(only_base)}")
        if only_cand:
            parts.append(f"in candidate only ({len(only_cand)}): {_listed(only_cand)}")
        raise InvalidGateInput(f"{noun}s differ; " + "; ".join(parts))
    return bool(differences)


def _discordant(baseline: GateRun, candidate: GateRun) -> tuple[int, int]:
    regressed = improved = 0
    for k, base in baseline.labels.items():
        was, now = base is True, candidate.labels[k] is True
        regressed += was and not now
        improved += now and not was
    return regressed, improved


def check(
    baseline: GateRun,
    candidate: GateRun,
    *,
    mode: str = "paired",
    band: float | None = None,
    n_boot: int = 10_000,
    seed: int = 0,
    alpha: float = 0.05,
    allow_judge_change: bool = False,
) -> GateResult:
    """Compare a candidate run with its baseline and decide pass or regression.

    ``mode="paired"`` (default): fail when the one-sided exact McNemar p-value on the discordant
    pairs is below `alpha` and the pass rate dropped. ``mode="band"``: fail when the candidate
    pass rate is below the baseline rate minus the bootstrap band (`band` overrides it with a
    fixed drop; `n_boot` and `seed` apply here only). Raises `InvalidGateInput` when the runs
    are not comparable, including when the rubric hash, model or judge id differ and
    `allow_judge_change` is False.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
    if mode == "paired" and band is not None:
        raise ValueError("a fixed band applies only to mode='band'")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be in (0, 1)")
    judge_changed = _validate(baseline, candidate, allow_judge_change)
    base_rate = baseline.pass_rate
    cand_rate = candidate.pass_rate
    drop = base_rate - cand_rate
    n_regressed, n_improved = _discordant(baseline, candidate)
    common: dict[str, Any] = {
        "suite": baseline.suite,
        "judge_id": baseline.judge_id,
        "n": baseline.n,
        "baseline_pass_rate": base_rate,
        "candidate_pass_rate": cand_rate,
        "baseline_unparseable": baseline.n_unparseable,
        "candidate_unparseable": candidate.n_unparseable,
        "mode": mode,
        "n_regressed": n_regressed,
        "n_improved": n_improved,
        "alpha": alpha,
        "judge_changed": judge_changed,
    }
    if mode == "paired":
        p_value = mcnemar_p(n_regressed, n_improved)
        passed = not (p_value < alpha and drop > _EPS)
        counts = f"{n_regressed} regressed, {n_improved} improved"
        if passed:
            reason = (
                f"{counts}; pass rate {base_rate:.3f} -> {cand_rate:.3f}; one-sided exact "
                f"McNemar p={p_value:.4g} is not below alpha {alpha:g} (or the rate did not drop)"
            )
        else:
            reason = (
                f"{counts}; pass rate fell {drop:.3f} ({base_rate:.3f} -> {cand_rate:.3f}); "
                f"one-sided exact McNemar p={p_value:.4g} < alpha {alpha:g}"
            )
        return GateResult(
            band=None, threshold=None, passed=passed, reason=reason, p_value=p_value, **common
        )

    width = _band_of(baseline, n_boot, seed, alpha) if band is None else float(band)
    if width < 0:
        raise ValueError("band must be >= 0")
    threshold = base_rate - width
    passed = cand_rate >= threshold - _EPS
    if passed:
        reason = (
            f"pass rate {cand_rate:.3f} is within the band of the baseline "
            f"{base_rate:.3f} (drop {drop:+.3f}, allowed {width:.3f})"
        )
    else:
        reason = (
            f"pass rate fell {drop:.3f}, more than the allowed {width:.3f}: "
            f"{cand_rate:.3f} < threshold {threshold:.3f}"
        )
    return GateResult(
        band=width, threshold=threshold, passed=passed, reason=reason, p_value=None, **common
    )


def _band_of(run: GateRun, n_boot: int, seed: int, alpha: float) -> float:
    return band(list(run.labels.values()), n_boot=n_boot, seed=seed, alpha=alpha)


def format_result(result: GateResult) -> str:
    verdict = "PASS" if result.passed else "FAIL (regression)"
    lines = [
        f"gate {verdict}: suite {result.suite}, judge {result.judge_id}, n={result.n}, "
        f"mode {result.mode}",
        f"  baseline pass rate  {result.baseline_pass_rate:.3f} "
        f"({result.baseline_unparseable} unparseable counted as not-pass)",
        f"  candidate pass rate {result.candidate_pass_rate:.3f} "
        f"({result.candidate_unparseable} unparseable counted as not-pass)",
    ]
    if result.mode == "paired" and result.p_value is not None:
        lines.append(
            f"  discordant pairs: {result.n_regressed} regressed, {result.n_improved} improved; "
            f"p={result.p_value:.4g}, alpha {result.alpha:g}"
        )
    elif result.band is not None and result.threshold is not None:
        lines.append(f"  band {result.band:.3f}, threshold {result.threshold:.3f}")
    if result.judge_changed:
        lines.append("  WARNING: judge setup differs between the runs (allowed explicitly)")
    lines.append(f"  {result.reason}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry: 0 pass, 1 regression, 2 invalid input."""
    parser = argparse.ArgumentParser(
        prog="evalh gate",
        description="Fail when a judged pass rate drops by more than chance explains.",
    )
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument(
        "--mode",
        choices=MODES,
        default="paired",
        help="paired: exact McNemar test on the same cases (default); band: bootstrap band",
    )
    parser.add_argument("--n-boot", type=int, default=10_000, help="band mode only")
    parser.add_argument("--seed", type=int, default=0, help="band mode only")
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument(
        "--band",
        type=float,
        default=None,
        help="band mode only: override the bootstrap band with a fixed drop",
    )
    parser.add_argument(
        "--allow-judge-change",
        action="store_true",
        help="compare runs even when rubric hash, model or judge id differ",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_INVALID if exc.code not in (0, None) else EXIT_PASS
    try:
        result = check(
            load_run(args.baseline),
            load_run(args.candidate),
            mode=args.mode,
            band=args.band,
            n_boot=args.n_boot,
            seed=args.seed,
            alpha=args.alpha,
            allow_judge_change=args.allow_judge_change,
        )
    except (InvalidGateInput, ValueError) as exc:
        print(f"gate INVALID: {exc}", file=sys.stderr)
        return EXIT_INVALID
    print(format_result(result))
    return result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
