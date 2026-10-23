"""Agreement statistics between a judge and human labels, with an honest treatment of failure.

Everything here is a pure function over aligned label lists (``True`` = good class, ``False``
= bad class, ``None`` = no label; see `evalh.models`). Three decisions shape the numbers:

* A human label of ``None`` means the case was never labelled. Such cases are dropped before
  anything is counted, so they cannot inflate or deflate any rate.
* A judge verdict of ``None`` (unparseable, errored, or missing) is never coerced into a class.
  The headline kappa is computed on the parsed pairs only, and the unparseable rate is reported
  beside it. Because that flatters a judge that fails on hard cases, `Agreement.kappa_strict`
  repeats the calculation with every ``None`` verdict counted as a disagreement.
* The kappa confidence interval is a percentile bootstrap over CASES: the n human-labelled
  cases are resampled with replacement, and each resample is re-scored on its own parsed pairs.
  With n near 76 this interval is wide (roughly +/-0.2 around a good kappa); that width is the
  finding, not noise to hide.

Degenerate kappa: when chance agreement is exactly 1 (both raters use a single, identical
class) the formula is 0/0. `cohen_kappa` returns ``nan`` there rather than a made-up 0 or 1.
A bootstrap resample can hit this (for example a resample with no bad cases at all); those
draws are counted in `Agreement.n_boot_degenerate` and excluded from the interval.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from .models import Case, Verdict

Label = bool | None

_CHUNK_CELLS = 2_000_000  # resample-matrix cells per chunk, to bound memory for large n


# ---------------------------------------------------------------------------
# Alignment
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Alignment:
    """Cases and verdicts matched by `case_id`, in case order."""

    human: list[Label]
    judge: list[Label]
    case_ids: list[str]
    missing_ids: list[str]

    @property
    def n_missing(self) -> int:
        return len(self.missing_ids)


def align_report(cases: Sequence[Case], verdicts: Sequence[Verdict]) -> Alignment:
    """Match verdicts to cases by id.

    Raises `ValueError` when a verdict's case_id is not in `cases` or appears twice. A case
    with no verdict gets a ``None`` judge label and is listed in `missing_ids`, so a short
    verdict file shows up as unparseable instead of silently shrinking n.
    """
    known = {c.case_id for c in cases}
    if len(known) != len(cases):
        raise ValueError("duplicate case_id in cases")
    by_id: dict[str, Verdict] = {}
    for v in verdicts:
        if v.case_id not in known:
            raise ValueError(f"verdict for unknown case_id {v.case_id!r}")
        if v.case_id in by_id:
            raise ValueError(f"duplicate verdict for case_id {v.case_id!r}")
        by_id[v.case_id] = v
    human: list[Label] = []
    judge: list[Label] = []
    ids: list[str] = []
    missing: list[str] = []
    for c in cases:
        v = by_id.get(c.case_id)
        if v is None:
            missing.append(c.case_id)
        human.append(c.human_label)
        judge.append(v.label if v is not None else None)
        ids.append(c.case_id)
    return Alignment(human, judge, ids, missing)


def align(
    cases: Sequence[Case], verdicts: Sequence[Verdict]
) -> tuple[list[Label], list[Label], list[str]]:
    """`(human, judge, case_ids)` for `cases`; see `align_report` for the missing-verdict count."""
    a = align_report(cases, verdicts)
    return a.human, a.judge, a.case_ids


# ---------------------------------------------------------------------------
# Counting
# ---------------------------------------------------------------------------
def _check_lengths(human: Sequence[Label], judge: Sequence[Label]) -> None:
    if len(human) != len(judge):
        raise ValueError(f"length mismatch: {len(human)} human labels, {len(judge)} judge labels")


def _encode(human: Sequence[Label], judge: Sequence[Label]) -> tuple[np.ndarray, np.ndarray]:
    """Human-labelled pairs only: H as bool, J as int8 (1 good, 0 bad, -1 no verdict)."""
    _check_lengths(human, judge)
    h = [bool(x) for x, _ in zip(human, judge, strict=True) if x is not None]
    j = [
        -1 if y is None else int(bool(y))
        for x, y in zip(human, judge, strict=True)
        if x is not None
    ]
    return np.array(h, dtype=bool), np.array(j, dtype=np.int8)


def _kappa_arrays(a: Any, b: Any, c: Any, d: Any) -> np.ndarray:
    """Kappa from 2x2 counts, exactly, in integers.

    a = both good, b = human good / judge bad, c = human bad / judge good, d = both bad.
    kappa = (po - pe) / (1 - pe) = (n*(a+d) - S) / (n*n - S) with S = n^2 * pe an integer, so
    "chance agreement is exactly 1" is the exact test ``n*n == S`` and not a float tolerance.
    """
    a, b, c, d = (np.asarray(x, dtype=np.int64) for x in (a, b, c, d))
    n = a + b + c + d
    s = (a + b) * (a + c) + (c + d) * (b + d)
    den = n * n - s
    num = n * (a + d) - s
    out = np.full(den.shape, np.nan)
    ok = den != 0
    out[ok] = num[ok] / den[ok]
    return out


def _counts(h: np.ndarray, j: np.ndarray) -> tuple[np.ndarray, ...]:
    """2x2 counts over the parsed pairs, along the last axis of 2-D inputs or overall for 1-D."""
    parsed = j >= 0
    jb = j == 1
    a = (h & jb & parsed).sum(axis=-1)
    b = (h & ~jb & parsed).sum(axis=-1)
    c = (~h & jb & parsed).sum(axis=-1)
    d = (~h & ~jb & parsed).sum(axis=-1)
    return a, b, c, d


def cohen_kappa(human: Sequence[Label], judge: Sequence[Label]) -> float:
    """Cohen's kappa for binary labels over the pairs where both labels exist.

    Returns ``nan`` when there are no such pairs or when expected agreement is exactly 1
    (both raters constant and identical), where kappa is 0/0.
    """
    h, j = _encode(human, judge)
    a, b, c, d = _counts(h, j)
    return float(_kappa_arrays(a, b, c, d))


@dataclass(frozen=True)
class Confusion:
    """Counts with the BAD class (``False``) as the positive class.

    tp: human bad, judge bad. fp: human good, judge bad. fn: human bad, judge good.
    tn: human good, judge good. `n_unparseable`: human-labelled pairs with no judge label;
    these are in none of the four cells.
    """

    tp: int
    fp: int
    fn: int
    tn: int
    n_unparseable: int

    def as_dict(self) -> dict[str, int]:
        return asdict(self)


def confusion(human: Sequence[Label], judge: Sequence[Label]) -> Confusion:
    h, j = _encode(human, judge)
    a, b, c, d = (int(x) for x in _counts(h, j))
    return Confusion(tp=d, fp=b, fn=c, tn=a, n_unparseable=int((j < 0).sum()))


def _ratio(num: float, den: float) -> float:
    return num / den if den else math.nan


# ---------------------------------------------------------------------------
# Agreement
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Agreement:
    """One judge on one suite. Every rate is ``nan`` when its denominator is zero.

    `n` counts human-labelled cases; `n_scored` those that also have a judge label.
    `raw_agreement`, `kappa`, `balanced_accuracy` and bad-class precision/recall use the
    scored pairs; `kappa_strict` uses all n with a missing verdict counted as wrong;
    `majority_accuracy` is the accuracy of always answering the human majority class over n.
    """

    n: int
    n_scored: int
    n_unparseable: int
    unparseable_rate: float
    raw_agreement: float
    kappa: float
    kappa_ci: tuple[float, float]
    kappa_strict: float
    kappa_strict_ci: tuple[float, float]
    balanced_accuracy: float
    bad_precision: float
    bad_recall: float
    majority_accuracy: float
    confusion: Confusion
    ci_level: float
    n_boot: int
    n_boot_degenerate: int
    n_boot_degenerate_strict: int

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _percentile_ci(draws: np.ndarray, ci: float) -> tuple[tuple[float, float], int]:
    valid = draws[~np.isnan(draws)]
    n_bad = int(draws.size - valid.size)
    if valid.size == 0:
        return (math.nan, math.nan), n_bad
    tail = (1.0 - ci) / 2.0
    lo, hi = np.quantile(valid, [tail, 1.0 - tail])
    return (float(lo), float(hi)), n_bad


def _bootstrap_kappas(
    h: np.ndarray, j: np.ndarray, n_boot: int, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """Parsed and strict kappa for `n_boot` case-resamples, from one shared set of draws."""
    n = h.size
    j_strict = np.where(j < 0, (~h).astype(np.int8), j)
    rng = np.random.default_rng(seed)
    kappa = np.empty(n_boot)
    strict = np.empty(n_boot)
    step = max(1, _CHUNK_CELLS // n)
    for start in range(0, n_boot, step):
        stop = min(n_boot, start + step)
        idx = rng.integers(0, n, size=(stop - start, n))
        hb = h[idx]
        kappa[start:stop] = _kappa_arrays(*_counts(hb, j[idx]))
        strict[start:stop] = _kappa_arrays(*_counts(hb, j_strict[idx]))
    return kappa, strict


def agreement(
    human: Sequence[Label],
    judge: Sequence[Label],
    *,
    n_boot: int = 10_000,
    seed: int = 0,
    ci: float = 0.95,
) -> Agreement:
    """Agreement of `judge` with `human`; cases with ``human is None`` are dropped everywhere."""
    if not 0.0 < ci < 1.0:
        raise ValueError("ci must be in (0, 1)")
    if n_boot < 1:
        raise ValueError("n_boot must be >= 1")
    h, j = _encode(human, judge)
    n = int(h.size)
    if n == 0:
        raise ValueError("no human-labelled cases")

    scored = j >= 0
    n_scored = int(scored.sum())
    n_unparseable = n - n_scored
    conf = confusion(human, judge)
    raw = _ratio(conf.tp + conf.tn, n_scored)
    recall_bad = _ratio(conf.tp, conf.tp + conf.fn)
    recall_good = _ratio(conf.tn, conf.tn + conf.fp)
    balanced = (recall_bad + recall_good) / 2 if n_scored else math.nan  # nan if a class is absent

    j_strict = np.where(j < 0, (~h).astype(np.int8), j)
    kappa = float(_kappa_arrays(*_counts(h, j)))
    kappa_strict = float(_kappa_arrays(*_counts(h, j_strict)))

    boot, boot_strict = _bootstrap_kappas(h, j, n_boot, seed)
    kappa_ci, n_deg = _percentile_ci(boot, ci)
    strict_ci, n_deg_strict = _percentile_ci(boot_strict, ci)

    n_good = int(h.sum())
    return Agreement(
        n=n,
        n_scored=n_scored,
        n_unparseable=n_unparseable,
        unparseable_rate=n_unparseable / n,
        raw_agreement=raw,
        kappa=kappa,
        kappa_ci=kappa_ci,
        kappa_strict=kappa_strict,
        kappa_strict_ci=strict_ci,
        balanced_accuracy=balanced,
        bad_precision=_ratio(conf.tp, conf.tp + conf.fp),
        bad_recall=recall_bad,
        majority_accuracy=max(n_good, n - n_good) / n,
        confusion=conf,
        ci_level=ci,
        n_boot=n_boot,
        n_boot_degenerate=n_deg,
        n_boot_degenerate_strict=n_deg_strict,
    )


# ---------------------------------------------------------------------------
# Pass rates and rank agreement
# ---------------------------------------------------------------------------
def pass_rate(labels: Sequence[Label]) -> float:
    """passes / n, where a ``None`` label counts as not passing. ``nan`` for an empty list."""
    return _ratio(sum(1 for x in labels if x is True), len(labels))


def pass_rate_by(groups: Sequence[str], labels: Sequence[Label]) -> dict[str, float]:
    """`pass_rate` per group (for example per source model), keys in sorted order."""
    if len(groups) != len(labels):
        raise ValueError(f"length mismatch: {len(groups)} groups, {len(labels)} labels")
    members: dict[str, list[Label]] = {}
    for g, x in zip(groups, labels, strict=True):
        members.setdefault(g, []).append(x)
    return {g: pass_rate(members[g]) for g in sorted(members)}


def _scores(order: Sequence[str] | Mapping[str, float]) -> dict[str, float]:
    """Higher is better. A sequence is read best first, so position p scores -p."""
    if isinstance(order, Mapping):
        return {k: float(v) for k, v in order.items()}
    scores = {item: -float(pos) for pos, item in enumerate(order)}
    if len(scores) != len(order):
        raise ValueError("duplicate item in ranking")
    return scores


def kendall_tau(
    order_a: Sequence[str] | Mapping[str, float], order_b: Sequence[str] | Mapping[str, float]
) -> float:
    """Kendall's tau-b between two rankings of the same items (for a handful of items).

    Each ranking is either a sequence of items from best to worst, or a mapping of item to a
    score where higher is better; a mapping may contain ties. The result is tau-b, which
    divides by the number of untied pairs in each ranking: 1 for identical order, -1 for
    reversed, and ``nan`` when either ranking ties every pair (no order to compare).
    """
    sa, sb = _scores(order_a), _scores(order_b)
    if sa.keys() != sb.keys():
        raise ValueError("rankings must cover the same items")
    items = sorted(sa)
    if len(items) < 2:
        raise ValueError("need at least two items to rank")
    conc = disc = ties_a = ties_b = 0
    for i in range(len(items)):
        for k in range(i + 1, len(items)):
            da = sa[items[i]] - sa[items[k]]
            db = sb[items[i]] - sb[items[k]]
            ties_a += da == 0
            ties_b += db == 0
            if da == 0 or db == 0:
                continue
            if (da > 0) == (db > 0):
                conc += 1
            else:
                disc += 1
    n0 = len(items) * (len(items) - 1) // 2
    den = math.sqrt((n0 - ties_a) * (n0 - ties_b))
    return (conc - disc) / den if den else math.nan
