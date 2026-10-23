"""Agreement statistics on small examples worked out by hand."""

import math

import numpy as np
import pytest

from evalh.models import Case, Verdict
from evalh.stats import (
    agreement,
    align,
    align_report,
    cohen_kappa,
    confusion,
    kendall_tau,
    pass_rate,
    pass_rate_by,
)

N_BOOT = 2000


def _suite_a_like() -> list[bool]:
    """76 human labels with suite A's shape: 54 good, 22 bad."""
    return [True] * 54 + [False] * 22


def test_kappa_perfect_agreement_is_one():
    labels = [True, False, True, True, False, False, True]
    assert cohen_kappa(labels, labels) == 1.0


def test_kappa_perfect_inversion_of_balanced_set_is_minus_one():
    human = [True, False] * 5
    judge = [not x for x in human]
    assert cohen_kappa(human, judge) == -1.0


def test_kappa_textbook_two_by_two():
    # Both good 20, human good/judge bad 5, human bad/judge good 10, both bad 15; n = 50.
    # po = (20 + 15) / 50 = 0.70. Human good 25/50, judge good 30/50, so
    # pe = 0.5 * 0.6 + 0.5 * 0.4 = 0.50 and kappa = (0.70 - 0.50) / (1 - 0.50) = 0.40.
    human = [True] * 20 + [True] * 5 + [False] * 10 + [False] * 15
    judge = [True] * 20 + [False] * 5 + [True] * 10 + [False] * 15
    assert cohen_kappa(human, judge) == pytest.approx(0.4)
    a = agreement(human, judge, n_boot=N_BOOT)
    assert a.kappa == pytest.approx(0.4)
    assert a.raw_agreement == pytest.approx(0.7)
    assert a.majority_accuracy == pytest.approx(0.5)


def test_kappa_is_nan_when_expected_agreement_is_one():
    assert math.isnan(cohen_kappa([True, True, True], [True, True, True]))
    assert math.isnan(cohen_kappa([], []))


def test_kappa_skips_pairs_with_a_missing_label():
    human = [True, False, None, True, False]
    judge = [True, False, True, None, False]
    assert cohen_kappa(human, judge) == 1.0


def test_confusion_counts_bad_class_as_positive_and_drops_unlabelled_humans():
    human = [False, False, False, True, True, True, None]
    judge = [False, False, True, False, True, None, True]
    c = confusion(human, judge)
    assert (c.tp, c.fn, c.fp, c.tn, c.n_unparseable) == (2, 1, 1, 1, 1)


def test_agreement_hand_computed_fields():
    human = [False, False, False, True, True, True, None]
    judge = [False, False, True, False, True, None, True]
    a = agreement(human, judge, n_boot=N_BOOT)
    assert (a.n, a.n_scored, a.n_unparseable) == (6, 5, 1)
    assert a.unparseable_rate == pytest.approx(1 / 6)
    assert a.raw_agreement == pytest.approx(3 / 5)
    assert a.bad_precision == pytest.approx(2 / 3)
    assert a.bad_recall == pytest.approx(2 / 3)
    assert a.balanced_accuracy == pytest.approx((2 / 3 + 1 / 2) / 2)
    assert a.majority_accuracy == pytest.approx(0.5)


def test_human_none_cases_are_dropped_everywhere():
    human = _suite_a_like()
    judge = [bool(i % 3) for i in range(76)]
    base = agreement(human, judge, n_boot=N_BOOT)
    padded = agreement([None, *human, None], [True, *judge, False], n_boot=N_BOOT)
    assert padded == base
    assert padded.n == 76


def test_perfect_judge_ci_collapses_to_one():
    human = _suite_a_like()
    a = agreement(human, list(human), n_boot=N_BOOT)
    assert a.kappa == 1.0
    assert a.kappa_ci == (1.0, 1.0)
    assert a.kappa_ci[0] > 0.6
    assert a.n_boot_degenerate == 0
    assert a.balanced_accuracy == 1.0


def test_seeded_random_judge_ci_contains_zero():
    human = _suite_a_like()
    judge = [bool(x) for x in np.random.default_rng(7).integers(0, 2, size=76)]
    a = agreement(human, judge, n_boot=N_BOOT, seed=3)
    lo, hi = a.kappa_ci
    assert lo < 0 < hi
    assert lo < a.kappa < hi


def test_strict_kappa_differs_from_parsed_kappa_with_unparseables():
    human = [True, True, False, False, True, False, True, False]
    judge = [True, True, False, False, None, None, True, False]
    a = agreement(human, judge, n_boot=N_BOOT)
    assert a.n_unparseable == 2
    assert a.kappa == 1.0  # the six parsed pairs all agree
    # Strict: the two Nones become wrong answers, so 6 of 8 agree. Human good 4/8, judge good
    # 3/8 after flipping; po = 0.75, pe = 0.5*0.375 + 0.5*0.625 = 0.5, kappa = 0.5.
    assert a.kappa_strict == pytest.approx(0.5)
    assert a.kappa_strict < a.kappa
    assert a.kappa_strict_ci[1] <= 1.0


def test_degenerate_resamples_are_counted_and_excluded():
    human = [True] * 9 + [False]
    a = agreement(human, list(human), n_boot=N_BOOT, seed=1)
    # A resample that misses the single bad case is all-good for both raters: kappa is 0/0.
    # That happens with probability 0.9 ** 10 (about 35%).
    assert 0.25 * N_BOOT < a.n_boot_degenerate < 0.45 * N_BOOT
    assert a.kappa_ci == (1.0, 1.0)
    assert not any(math.isnan(x) for x in a.kappa_ci)


def test_same_seed_same_result_different_seed_moves_the_ci():
    human = _suite_a_like()
    judge = [bool(i % 4) for i in range(76)]
    a = agreement(human, judge, n_boot=N_BOOT, seed=5)
    assert agreement(human, judge, n_boot=N_BOOT, seed=5) == a
    other = agreement(human, judge, n_boot=N_BOOT, seed=6)
    assert other.kappa == a.kappa
    assert other.kappa_ci != a.kappa_ci


def test_agreement_input_errors():
    with pytest.raises(ValueError, match="length"):
        agreement([True], [True, False])
    with pytest.raises(ValueError, match="no human-labelled"):
        agreement([None], [True])


def test_pass_rate_counts_none_as_not_pass():
    assert pass_rate([True, True, False, None]) == 0.5
    assert math.isnan(pass_rate([]))
    rates = pass_rate_by(["m2", "m1", "m1", "m2"], [True, False, None, True])
    assert rates == {"m1": 0.0, "m2": 1.0}


def test_kendall_tau_identical_reversed_and_one_swap():
    assert kendall_tau(["a", "b", "c"], ["a", "b", "c"]) == 1.0
    assert kendall_tau(["a", "b", "c"], ["c", "b", "a"]) == -1.0
    # a>b>c vs b>a>c: 2 concordant pairs, 1 discordant, tau = 1/3.
    assert kendall_tau(["a", "b", "c"], ["b", "a", "c"]) == pytest.approx(1 / 3)


def test_kendall_tau_b_handles_ties():
    # First ranking ties x and y; second orders x > y > z. Pairs: (x,y) tied in the first
    # only, (x,z) and (y,z) concordant. tau-b = 2 / sqrt((3 - 1) * (3 - 0)).
    tau = kendall_tau({"x": 1, "y": 1, "z": 0}, {"x": 3, "y": 2, "z": 1})
    assert tau == pytest.approx(2 / math.sqrt(6))
    assert math.isnan(kendall_tau({"x": 1, "y": 1}, {"x": 2, "y": 1}))
    with pytest.raises(ValueError, match="same items"):
        kendall_tau(["a", "b"], ["a", "c"])


def _case(case_id: str, label: bool | None) -> Case:
    return Case(case_id=case_id, suite="A", input={}, human_label=label)


def _verdict(case_id: str, label: bool | None) -> Verdict:
    return Verdict(case_id=case_id, judge_id="j", label=label)


def test_align_matches_by_id_and_reports_missing():
    cases = [_case("c1", True), _case("c2", False), _case("c3", None)]
    verdicts = [_verdict("c3", True), _verdict("c1", False)]
    human, judge, ids = align(cases, verdicts)
    assert ids == ["c1", "c2", "c3"]
    assert human == [True, False, None]
    assert judge == [False, None, True]
    report = align_report(cases, verdicts)
    assert report.n_missing == 1
    assert report.missing_ids == ["c2"]


def test_align_rejects_unknown_and_duplicate_verdicts():
    cases = [_case("c1", True)]
    with pytest.raises(ValueError, match="unknown"):
        align(cases, [_verdict("zzz", True)])
    with pytest.raises(ValueError, match="duplicate"):
        align(cases, [_verdict("c1", True), _verdict("c1", False)])
