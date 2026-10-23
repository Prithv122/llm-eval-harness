"""Markdown tables: formatting only, with missing values shown as an em dash."""

from evalh.report import (
    MISSING,
    agreement_table,
    confusion_table,
    cost_table,
    difference_table,
)
from evalh.stats import agreement, kappa_difference

HUMAN = [True, True, False, False, True, False, True, False]
JUDGE = [True, True, False, False, None, None, True, True]


def _agreement():
    return agreement(HUMAN, JUDGE, n_boot=500)


def test_agreement_table_has_one_row_per_input_and_three_decimals():
    a = _agreement()
    table = agreement_table([("A", "fake-judge", a), ("B", "rule", a)])
    lines = table.strip().splitlines()
    assert len(lines) == 4  # header, separator, two rows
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


def test_strict_kappa_is_the_first_kappa_column_and_secondary_metrics_follow():
    a = _agreement()
    lines = agreement_table([("A", "j", a)]).strip().splitlines()
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    assert header[5].startswith("Strict kappa (primary)")
    assert header[6].startswith("Kappa, parsed")
    assert header[7:10] == ["PABAK", "Gwet AC1", "CI resampling"]
    cells = [c.strip() for c in lines[2].strip("|").split("|")]
    strict = f"{a.kappa_strict:.3f} [{a.kappa_strict_ci[0]:.3f}, {a.kappa_strict_ci[1]:.3f}]"
    assert cells[5] == strict
    assert cells[7] == f"{a.pabak:.3f}"
    assert cells[8] == f"{a.ac1:.3f}"


def test_ci_method_is_shown_per_row():
    groups = ["s1", "s1", "s2", "s2", "s3", "s3", "s4", "s4"]
    case = agreement(HUMAN, JUDGE, n_boot=200)
    cluster = agreement(HUMAN, JUDGE, groups=groups, n_boot=200)
    lines = agreement_table([("A", "j", case), ("A", "j", cluster)]).strip().splitlines()
    assert "| case (8) |" in lines[2]
    assert "| cluster (4) |" in lines[3]


def test_difference_table_rows():
    groups = ["s1", "s1", "s2", "s2", "s3", "s3", "s4", "s4"]
    d = kappa_difference(HUMAN, HUMAN, JUDGE, groups=groups, n_boot=200)
    lines = difference_table([("A", "judge vs rule", d)]).strip().splitlines()
    assert len(lines) == 3
    assert "Strict diff [95% CI]" in lines[0]
    assert lines[2].startswith("| A | judge vs rule | 8 | cluster (4) |")
    assert f"{d.diff_strict:.3f} [" in lines[2]
    assert lines[2].endswith("| yes |") or lines[2].endswith("| no |")
    assert len(difference_table([]).splitlines()) == 2  # header and separator only
