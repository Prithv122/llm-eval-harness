"""Markdown tables: formatting only, with missing values shown as an em dash."""

from evalh.report import MISSING, agreement_table, confusion_table, cost_table
from evalh.stats import agreement

HUMAN = [True, True, False, False, True, False, True, False]
JUDGE = [True, True, False, False, None, None, True, True]


def _agreement():
    return agreement(HUMAN, JUDGE, n_boot=500)


def test_agreement_table_has_one_row_per_input_and_three_decimals():
    a = _agreement()
    table = agreement_table([("A", "fake-judge", a), ("B", "rule", a)])
    lines = table.strip().splitlines()
    assert len(lines) == 4  # header, separator, two rows
    assert "Kappa [95% CI]" in lines[0]
    row = lines[2]
    assert row.startswith("| A | fake-judge | 8 | 2 (0.250) |")
    assert f"{a.kappa:.3f} [{a.kappa_ci[0]:.3f}, {a.kappa_ci[1]:.3f}]" in row
    assert f"{a.majority_accuracy:.3f}" in row


def test_nan_values_print_as_em_dash():
    # A judge that never says "bad" has no bad precision (0/0).
    a = agreement([True, False, True, False], [True, True, True, True], n_boot=200)
    row = agreement_table([("A", "always-good", a)]).strip().splitlines()[2]
    assert MISSING in row
    assert "nan" not in row.lower()


def test_confusion_table_counts():
    a = _agreement()
    row = confusion_table([("A", "j", a)]).strip().splitlines()[2]
    c = a.confusion
    assert row == f"| A | j | {c.tp} | {c.fp} | {c.fn} | {c.tn} | {c.n_unparseable} |"


def test_cost_table_never_invents_values():
    full = {
        "n_calls": 76,
        "n_cached": 10,
        "prompt_tokens": 1000,
        "completion_tokens": 200,
        "latency_mean_s": 1.23456,
        "latency_p95_s": 2.5,
        "cost_usd": 0.0123,
        "cost_per_100_cases": 0.0162,
    }
    lines = cost_table([("A", "hosted", full), ("B", "local", {"n_calls": 63})]).splitlines()
    assert lines[2] == "| A | hosted | 76 | 10 | 1000 | 200 | 1.235 | 2.500 | 0.0123 | 0.0162 |"
    dashes = " | ".join([MISSING] * 7)
    assert lines[3] == f"| B | local | 63 | {dashes} |"


def test_cost_table_reads_the_ledger_summary_shape() -> None:
    from evalh.ledger import Price, summarise
    from evalh.models import Verdict

    verdicts = [
        Verdict("c1", "j", True, prompt_tokens=100, completion_tokens=10, latency_s=1.0),
        Verdict("c2", "j", False, prompt_tokens=100, completion_tokens=10, latency_s=3.0),
    ]
    summary = summarise(verdicts, Price(1.0, 2.0))
    row = cost_table([("A", "j", summary)]).splitlines()[-1]
    assert "| 2.000 |" in row  # mean latency comes through, not an em dash
