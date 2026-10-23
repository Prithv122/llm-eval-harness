"""A CI regression gate on a suite's judged pass rate.

The gate compares a candidate run (a changed prompt or model, judged) against a stored
baseline run of the SAME cases by the SAME judge, and fails when the pass rate falls by more
than the baseline's own resampling noise. It is only meaningful once the judge has shown, in
`evalh.stats`, that it agrees with humans; the gate does not check that itself.

The band. Take the baseline's cases, resample them with replacement many times, and look at
the pass rate of each resample. The band is the baseline pass rate minus the ``alpha`` quantile
(default 5%, one-sided) of those resampled rates. In plain words: a drop smaller than the band
is within resampling noise of the baseline itself, so it is not evidence of a regression. For a
0/1 outcome, resampling n cases is exactly a Binomial(n, p) draw divided by n, so the band is
computed that way: same distribution, no n-by-n_boot matrix. More cases give a tighter band.

Edge case: a baseline where every case passes has no spread, so the band is 0 and a single
failing candidate case trips the gate. That is intended (any failure is a regression from a
perfect baseline) but it is also why a small, perfect baseline makes a brittle gate.

Exit codes of `main`: 0 pass, 1 regression, 2 invalid input. A ``None`` verdict (unparseable
or failed) counts as not passing and is reported for both runs.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .models import SUITES, Verdict
from .stats import Label, pass_rate

EXIT_PASS = 0
EXIT_REGRESSION = 1
EXIT_INVALID = 2

_EPS = 1e-12  # float slack so a pass rate equal to the threshold is not a failure
_MAX_LISTED_IDS = 8


class InvalidGateInput(ValueError):
    """The two runs cannot be compared, or a run file is malformed (exit code 2)."""


@dataclass(frozen=True)
class GateRun:
    """One judged run of one suite: the judge, where it came from, and a label per case."""

    suite: str
    judge_id: str
    source: str
    labels: dict[str, Label]

    @property
    def n(self) -> int:
        return len(self.labels)

    @property
    def n_unparseable(self) -> int:
        return sum(1 for x in self.labels.values() if x is None)

    @property
    def pass_rate(self) -> float:
        return pass_rate(list(self.labels.values()))


def run_from_verdicts(
    suite: str, judge_id: str, source: str, verdicts: Iterable[Verdict | Mapping[str, Any]]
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
    return GateRun(suite=suite, judge_id=judge_id, source=source, labels=labels)


def save_run(path: Path, run: GateRun) -> None:
    payload = {
        "suite": run.suite,
        "judge_id": run.judge_id,
        "source": run.source,
        "verdicts": [{"case_id": k, "label": v} for k, v in run.labels.items()],
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_run(path: Path) -> GateRun:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidGateInput(f"cannot read gate run {path}: {exc}") from exc
    try:
        return run_from_verdicts(data["suite"], data["judge_id"], data["source"], data["verdicts"])
    except (KeyError, TypeError) as exc:
        raise InvalidGateInput(f"{path}: missing or malformed field ({exc!r})") from exc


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


@dataclass(frozen=True)
class GateResult:
    suite: str
    judge_id: str
    n: int
    baseline_pass_rate: float
    candidate_pass_rate: float
    band: float
    threshold: float
    passed: bool
    reason: str
    baseline_unparseable: int
    candidate_unparseable: int

    @property
    def exit_code(self) -> int:
        return EXIT_PASS if self.passed else EXIT_REGRESSION


def _listed(ids: Iterable[str]) -> str:
    ordered = sorted(ids)
    shown = ", ".join(ordered[:_MAX_LISTED_IDS])
    extra = len(ordered) - _MAX_LISTED_IDS
    return shown + (f", ... and {extra} more" if extra > 0 else "")


def _validate(baseline: GateRun, candidate: GateRun) -> None:
    if baseline.suite != candidate.suite:
        raise InvalidGateInput(
            f"suites differ: baseline is {baseline.suite}, candidate is {candidate.suite}"
        )
    if baseline.judge_id != candidate.judge_id:
        raise InvalidGateInput(
            f"judge ids differ: baseline {baseline.judge_id!r}, candidate {candidate.judge_id!r}; "
            "a changed judge is not a changed system under test"
        )
    only_base = baseline.labels.keys() - candidate.labels.keys()
    only_cand = candidate.labels.keys() - baseline.labels.keys()
    if only_base or only_cand:
        parts = []
        if only_base:
            parts.append(f"in baseline only ({len(only_base)}): {_listed(only_base)}")
        if only_cand:
            parts.append(f"in candidate only ({len(only_cand)}): {_listed(only_cand)}")
        raise InvalidGateInput("case ids differ; " + "; ".join(parts))


def check(
    baseline: GateRun,
    candidate: GateRun,
    *,
    band: float | None = None,
    n_boot: int = 10_000,
    seed: int = 0,
    alpha: float = 0.05,
) -> GateResult:
    """Fail when the candidate pass rate is below ``baseline pass rate - band``.

    `band` defaults to the bootstrap band of the baseline; pass a number to override it.
    Raises `InvalidGateInput` when the runs are not comparable.
    """
    _validate(baseline, candidate)
    base_rate = baseline.pass_rate
    cand_rate = candidate.pass_rate
    width = _band_of(baseline, n_boot, seed, alpha) if band is None else float(band)
    if width < 0:
        raise ValueError("band must be >= 0")
    threshold = base_rate - width
    passed = cand_rate >= threshold - _EPS
    drop = base_rate - cand_rate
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
        suite=baseline.suite,
        judge_id=baseline.judge_id,
        n=baseline.n,
        baseline_pass_rate=base_rate,
        candidate_pass_rate=cand_rate,
        band=width,
        threshold=threshold,
        passed=passed,
        reason=reason,
        baseline_unparseable=baseline.n_unparseable,
        candidate_unparseable=candidate.n_unparseable,
    )


def _band_of(run: GateRun, n_boot: int, seed: int, alpha: float) -> float:
    return band(list(run.labels.values()), n_boot=n_boot, seed=seed, alpha=alpha)


def format_result(result: GateResult) -> str:
    verdict = "PASS" if result.passed else "FAIL (regression)"
    return "\n".join(
        [
            f"gate {verdict}: suite {result.suite}, judge {result.judge_id}, n={result.n}",
            f"  baseline pass rate  {result.baseline_pass_rate:.3f} "
            f"({result.baseline_unparseable} unparseable counted as not-pass)",
            f"  candidate pass rate {result.candidate_pass_rate:.3f} "
            f"({result.candidate_unparseable} unparseable counted as not-pass)",
            f"  band {result.band:.3f}, threshold {result.threshold:.3f}",
            f"  {result.reason}",
        ]
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry: 0 pass, 1 regression, 2 invalid input."""
    parser = argparse.ArgumentParser(
        prog="evalh gate", description="Fail when a judged pass rate drops below baseline - band."
    )
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--n-boot", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument(
        "--band", type=float, default=None, help="override the bootstrap band with a fixed drop"
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_INVALID if exc.code not in (0, None) else EXIT_PASS
    try:
        result = check(
            load_run(args.baseline),
            load_run(args.candidate),
            band=args.band,
            n_boot=args.n_boot,
            seed=args.seed,
            alpha=args.alpha,
        )
    except (InvalidGateInput, ValueError) as exc:
        print(f"gate INVALID: {exc}", file=sys.stderr)
        return EXIT_INVALID
    print(format_result(result))
    return result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
