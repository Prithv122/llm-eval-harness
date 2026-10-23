"""Markdown tables for the results the harness publishes.

Pure formatting: every number comes from an `Agreement` or a ledger summary, and a value that
is missing, ``None`` or ``nan`` prints as an em dash. Nothing here computes a statistic or
fills a gap, so a table can only show what was measured.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from .stats import Agreement, KappaDifference

MISSING = "—"

AgreementRow = tuple[str, str, Agreement]
DifferenceRow = tuple[str, str, KappaDifference]
CostRow = tuple[str, str, Mapping[str, Any]]


def _num(x: Any, digits: int = 3) -> str:
    if x is None or isinstance(x, bool):
        return MISSING
    try:
        value = float(x)
    except (TypeError, ValueError):
        return MISSING
    return MISSING if math.isnan(value) else f"{value:.{digits}f}"


def _int(x: Any) -> str:
    if x is None or isinstance(x, bool):
        return MISSING
    try:
        value = float(x)
    except (TypeError, ValueError):
        return MISSING
    return MISSING if math.isnan(value) else str(int(value))


def _interval(ci: Sequence[float] | None) -> str:
    if ci is None or len(ci) != 2:
        return MISSING
    lo, hi = _num(ci[0]), _num(ci[1])
    return MISSING if MISSING in (lo, hi) else f"[{lo}, {hi}]"


def _with_ci(value: float, ci: Sequence[float] | None) -> str:
    v = _num(value)
    return v if v == MISSING else f"{v} {_interval(ci)}"


def _table(header: Sequence[str], body: Sequence[Sequence[str]]) -> str:
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    return "\n".join(lines) + "\n"


def _level(rows: Sequence[AgreementRow]) -> str:
    levels = {a.ci_level for _, _, a in rows}
    return f"{next(iter(levels)):.0%} CI" if len(levels) == 1 else "CI"


def _method(a: Agreement | KappaDifference) -> str:
    return f"{a.ci_method} ({_int(a.n_groups)})" if a.n_groups else a.ci_method


def agreement_table(rows: Sequence[AgreementRow]) -> str:
    """One line per (suite, judge), primary metric first.

    Strict kappa is the primary metric: a missing verdict counts as a disagreement (it is set to
    the OPPOSITE of the human label, which also shifts the judge's marginals and so the chance
    term, so it is not parsed kappa minus a penalty). Parsed kappa, PABAK and Gwet's AC1 use the
    parsed pairs only and sit beside it, never instead of it: PABAK and AC1 are the checks for a
    dominant class, where kappa can read low next to high raw agreement. "CI resampling" is the
    bootstrap unit, ``case`` or ``cluster`` with its unit count; a cluster interval is the
    honest one when cases share a section or a question. The last column is the accuracy of
    always predicting the human majority class, the floor a judge has to clear."""
    level = _level(rows)
    header = [
        "Suite",
        "Judge",
        "n",
        "Unparseable",
        "Raw agreement",
        f"Strict kappa (primary) [{level}]",
        f"Kappa, parsed [{level}]",
        "PABAK",
        "Gwet AC1",
        "CI resampling",
        "Balanced acc.",
        "Bad precision",
        "Bad recall",
        "Majority baseline",
    ]
    body = [
        [
            suite,
            judge,
            _int(a.n),
            f"{_int(a.n_unparseable)} ({_num(a.unparseable_rate)})",
            _num(a.raw_agreement),
            _with_ci(a.kappa_strict, a.kappa_strict_ci),
            _with_ci(a.kappa, a.kappa_ci),
            _num(a.pabak),
            _num(a.ac1),
            _method(a),
            _num(a.balanced_accuracy),
            _num(a.bad_precision),
            _num(a.bad_recall),
            _num(a.majority_accuracy),
        ]
        for suite, judge, a in rows
    ]
    return _table(header, body)


def difference_table(rows: Sequence[DifferenceRow]) -> str:
    """One line per paired comparison (judge A minus judge B, same human labels).

    The interval is a paired bootstrap on shared resamples. "A beats B" is yes only when the
    strict-kappa difference interval lies wholly above 0; the parsed-pairs difference is shown
    beside it for reference."""
    level = f"{rows[0][2].ci_level:.0%} CI" if rows else "CI"
    header = [
        "Suite",
        "A vs B",
        "n",
        "CI resampling",
        "Strict kappa A",
        "Strict kappa B",
        f"Strict diff [{level}]",
        f"Parsed diff [{level}]",
        "A beats B (strict)",
    ]
    body = [
        [
            suite,
            label,
            _int(d.n),
            _method(d),
            _num(d.kappa_strict_a),
            _num(d.kappa_strict_b),
            _with_ci(d.diff_strict, d.diff_strict_ci),
            _with_ci(d.diff, d.diff_ci),
            "yes" if d.a_beats_b_strict else "no",
        ]
        for suite, label, d in rows
    ]
    return _table(header, body)


def confusion_table(rows: Sequence[AgreementRow]) -> str:
    """Counts with the bad class as positive; unparseable verdicts sit outside the four cells."""
    header = [
        "Suite",
        "Judge",
        "TP (bad caught)",
        "FP (good flagged)",
        "FN (bad missed)",
        "TN",
        "Unparseable",
    ]
    body = [
        [
            suite,
            judge,
            _int(a.confusion.tp),
            _int(a.confusion.fp),
            _int(a.confusion.fn),
            _int(a.confusion.tn),
            _int(a.confusion.n_unparseable),
        ]
        for suite, judge, a in rows
    ]
    return _table(header, body)


def _latency(summary: Mapping[str, Any], stat: str) -> Any:
    """Latency `stat` from the ledger's nested ``latency_s`` dict, else ``latency_<stat>_s``."""
    nested = summary.get("latency_s")
    if isinstance(nested, Mapping) and nested.get(stat) is not None:
        return nested[stat]
    return summary.get(f"latency_{stat}_s")


def cost_table(rows: Sequence[CostRow]) -> str:
    """Token, latency and dollar cost per (suite, judge) from ledger summary dicts.

    Reads ``n_calls``, ``n_cached``, ``prompt_tokens``, ``completion_tokens``, latency mean and
    p95 (the ledger's ``latency_s`` dict, which covers live calls only), ``cost_usd`` and
    ``cost_per_100_cases``. A key that is absent prints as an em dash, never as zero.
    """
    header = [
        "Suite",
        "Judge",
        "Calls",
        "Cached",
        "Prompt tokens",
        "Completion tokens",
        "Latency mean (s)",
        "Latency p95 (s)",
        "Cost (USD)",
        "Cost / 100 cases (USD)",
    ]
    body = [
        [
            suite,
            judge,
            _int(s.get("n_calls")),
            _int(s.get("n_cached")),
            _int(s.get("prompt_tokens")),
            _int(s.get("completion_tokens")),
            _num(_latency(s, "mean")),
            _num(_latency(s, "p95")),
            _num(s.get("cost_usd"), 4),
            _num(s.get("cost_per_100_cases"), 4),
        ]
        for suite, judge, s in rows
    ]
    return _table(header, body)
