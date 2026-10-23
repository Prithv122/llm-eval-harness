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
    gwet_ac1,
    kappa_difference,
    kendall_tau,
    pabak,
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


# ---------------------------------------------------------------------------
# Secondary metrics
# ---------------------------------------------------------------------------
def _textbook_pairs() -> tuple[list[bool], list[bool]]:
    # Both good 20, human good/judge bad 5, human bad/judge good 10, both bad 15; n = 50.
    human = [True] * 20 + [True] * 5 + [False] * 10 + [False] * 15
    judge = [True] * 20 + [False] * 5 + [True] * 10 + [False] * 15
    return human, judge


def test_pabak_is_twice_observed_agreement_minus_one():
    human, judge = _textbook_pairs()
    # po = 35 / 50 = 0.70, so PABAK = 2 * 0.70 - 1 = 0.40.
    assert pabak(human, judge) == pytest.approx(0.4)
    assert pabak(human, human) == 1.0
    assert math.isnan(pabak([], []))
    assert agreement(human, judge, n_boot=200).pabak == pytest.approx(0.4)


def test_gwet_ac1_hand_computed():
    human, judge = _textbook_pairs()
    # po = 0.70. Human good 25/50, judge good 30/50, so pi = (0.5 + 0.6) / 2 = 0.55 and
    # pe = 2 * 0.55 * 0.45 = 0.495; AC1 = (0.70 - 0.495) / (1 - 0.495) = 41 / 101.
    assert gwet_ac1(human, judge) == pytest.approx(41 / 101)
    assert agreement(human, judge, n_boot=200).ac1 == pytest.approx(41 / 101)


def test_ac1_stays_high_where_kappa_collapses_on_a_dominant_class():
    # 90 good / 10 bad by humans; the judge misses 5 of the 10 bad cases and flags 5 good ones.
    # po = 0.90, but kappa is below 0.5 because chance agreement is high; AC1 stays near po.
    human = [True] * 90 + [False] * 10
    judge = [True] * 85 + [False] * 5 + [True] * 5 + [False] * 5
    assert cohen_kappa(human, judge) < 0.5
    assert gwet_ac1(human, judge) > 0.85
    assert pabak(human, judge) == pytest.approx(0.8)


def test_ac1_is_defined_when_both_raters_use_one_class():
    # Where kappa is 0/0, chance agreement under AC1 is 2 * 1 * 0 = 0, so AC1 = po = 1.
    assert math.isnan(cohen_kappa([True, True], [True, True]))
    assert gwet_ac1([True, True], [True, True]) == 1.0
    assert math.isnan(gwet_ac1([], []))


def test_secondary_metrics_use_parsed_pairs_only():
    human = [True, True, False, False]
    judge = [True, None, False, True]
    # Parsed pairs: (T,T) (F,F) (F,T) so po = 2/3 and PABAK = 1/3.
    assert pabak(human, judge) == pytest.approx(1 / 3)


# ---------------------------------------------------------------------------
# Cluster bootstrap
# ---------------------------------------------------------------------------
def _clustered(n_groups: int = 30, per_group: int = 3) -> tuple[list[bool], list[bool], list[str]]:
    """Cases within a group share one human label and the judge is right or wrong per group."""
    human, judge, groups = [], [], []
    for g in range(n_groups):
        label = g % 3 != 0
        right = g % 4 != 0
        for _ in range(per_group):
            human.append(label)
            judge.append(label if right else not label)
            groups.append(f"g{g:02d}")
    return human, judge, groups


def test_groups_default_to_case_resampling_and_are_recorded():
    human, judge, groups = _clustered()
    base = agreement(human, judge, n_boot=N_BOOT)
    assert (base.ci_method, base.n_groups) == ("case", 90)
    clustered = agreement(human, judge, groups=groups, n_boot=N_BOOT)
    assert (clustered.ci_method, clustered.n_groups) == ("cluster", 30)
    # Point estimates do not depend on how the interval is resampled.
    assert clustered.kappa == base.kappa
    assert clustered.kappa_strict == base.kappa_strict


def test_cluster_ci_is_wider_than_case_ci_when_cases_share_a_group():
    human, judge, groups = _clustered()
    case = agreement(human, judge, n_boot=N_BOOT, seed=2)
    cluster = agreement(human, judge, groups=groups, n_boot=N_BOOT, seed=2)
    case_width = case.kappa_strict_ci[1] - case.kappa_strict_ci[0]
    cluster_width = cluster.kappa_strict_ci[1] - cluster.kappa_strict_ci[0]
    assert cluster_width > 1.3 * case_width


def test_cluster_bootstrap_is_seed_deterministic():
    human, judge, groups = _clustered()
    a = agreement(human, judge, groups=groups, n_boot=N_BOOT, seed=9)
    assert agreement(human, judge, groups=groups, n_boot=N_BOOT, seed=9) == a
    assert agreement(human, judge, groups=groups, n_boot=N_BOOT, seed=10).kappa_ci != a.kappa_ci


def test_all_cases_in_one_group_has_a_point_interval():
    human = [True, False, True, False, True, True]
    judge = [True, False, False, False, True, True]
    a = agreement(human, judge, groups=["s"] * 6, n_boot=200)
    assert a.n_groups == 1
    assert a.kappa_ci == (a.kappa, a.kappa)


def test_groups_of_unlabelled_cases_are_dropped_and_length_is_checked():
    human = [True, False, None, True, False]
    judge = [True, False, True, True, False]
    a = agreement(human, judge, groups=["a", "b", "z", "a", "b"], n_boot=200)
    assert (a.n, a.n_groups) == (4, 2)
    with pytest.raises(ValueError, match="groups"):
        agreement(human, judge, groups=["a"], n_boot=200)


# ---------------------------------------------------------------------------
# Paired difference
# ---------------------------------------------------------------------------
def test_difference_hand_checked_example():
    # Balanced human labels, judge A always right, judge B always wrong: on the full sample
    # kappa is 1 and -1, so the difference is 2. A resample with unbalanced classes pulls B's
    # kappa above -1, so the interval tops out at exactly 2 and stays well above 0.
    human = [True, False] * 20
    judge_a = list(human)
    judge_b = [not x for x in human]
    d = kappa_difference(human, judge_a, judge_b, n_boot=N_BOOT)
    assert (d.kappa_strict_a, d.kappa_strict_b, d.diff_strict) == (1.0, -1.0, 2.0)
    assert d.diff_strict_ci[1] == 2.0
    assert d.diff_strict_ci[0] > 1.5
    assert d.a_beats_b_strict is True
    assert (d.n, d.n_groups, d.ci_method) == (40, 40, "case")


def test_difference_point_estimates_are_the_two_kappas_minus_each_other():
    human = [True, True, True, True, False, False, False, False]
    judge_a = list(human)  # kappa 1
    judge_b = [True, True, True, False, False, False, False, True]  # po 0.75, pe 0.5, kappa 0.5
    d = kappa_difference(human, judge_a, judge_b, n_boot=N_BOOT)
    assert d.diff_strict == pytest.approx(0.5)
    assert d.diff == pytest.approx(0.5)


def test_difference_of_a_judge_with_itself_is_exactly_zero():
    human, judge, groups = _clustered()
    for g in (None, groups):
        d = kappa_difference(human, judge, judge, groups=g, n_boot=N_BOOT)
        assert d.diff_strict == 0.0 and d.diff == 0.0
        assert d.diff_strict_ci == (0.0, 0.0) and d.diff_ci == (0.0, 0.0)
        assert d.a_beats_b_strict is False


def test_difference_counts_degenerate_draws():
    human = [True] * 9 + [False]
    d = kappa_difference(human, list(human), list(human), n_boot=N_BOOT, seed=1)
    # A resample without the single bad case makes both kappas 0/0 (probability about 35%).
    assert 0.25 * N_BOOT < d.n_boot_degenerate_strict < 0.45 * N_BOOT
    assert d.diff_strict_ci == (0.0, 0.0)


def test_difference_uses_the_same_resamples_for_both_judges():
    # With independent draws the interval for a judge against a near copy of itself would be
    # wide; shared draws keep it tight.
    human, judge, groups = _clustered()
    near = list(judge)
    near[0] = not near[0]
    d = kappa_difference(human, judge, near, groups=groups, n_boot=N_BOOT)
    assert d.diff_strict_ci[1] - d.diff_strict_ci[0] < 0.3
    assert d.ci_method == "cluster"


def test_difference_strict_counts_a_missing_verdict_against_the_judge():
    human = [True, False] * 10
    judge_a = list(human)
    judge_a[0] = None
    judge_b = list(human)
    d = kappa_difference(human, judge_a, judge_b, n_boot=N_BOOT)
    assert d.kappa_a == 1.0  # parsed pairs all agree
    assert d.kappa_strict_a < 1.0
    assert d.diff_strict < 0


def test_difference_input_errors():
    with pytest.raises(ValueError, match="length"):
        kappa_difference([True, False], [True], [True, False])
    with pytest.raises(ValueError, match="no human-labelled"):
        kappa_difference([None], [True], [True])
