"""The regression gate, on the synthetic fixtures and on small hand-built runs."""

import math
from pathlib import Path

import pytest

from evalh.gate import (
    InvalidGateInput,
    band,
    check,
    detection_power,
    format_result,
    load_run,
    main,
    mcnemar_p,
    min_detectable_drop,
    rekey,
    run_from_verdicts,
    save_run,
)
from evalh.models import Verdict

FIXTURES = Path(__file__).parent / "fixtures" / "gate"
BASELINE = FIXTURES / "baseline.json"
REGRESSED = FIXTURES / "regressed.json"
N_BOOT = 2000


def _run(labels, *, suite="B", judge="j", source="synthetic test run", prefix="c"):
    verdicts = [{"case_id": f"{prefix}{i:03d}", "label": x} for i, x in enumerate(labels)]
    return run_from_verdicts(suite, judge, source, verdicts)


def _args(base: Path, cand: Path, *extra: str) -> list[str]:
    return ["--baseline", str(base), "--candidate", str(cand), "--n-boot", str(N_BOOT), *extra]


def test_fixtures_are_marked_synthetic():
    assert load_run(BASELINE).source.startswith("synthetic fixture")
    assert load_run(REGRESSED).source.startswith("synthetic fixture")
    assert load_run(BASELINE).pass_rate == pytest.approx(50 / 63)
    assert load_run(REGRESSED).pass_rate == pytest.approx(35 / 63)


@pytest.mark.parametrize("mode", ["paired", "band"])
def test_identical_rerun_passes(capsys, mode):
    assert main(_args(BASELINE, BASELINE, "--mode", mode)) == 0
    assert "PASS" in capsys.readouterr().out


@pytest.mark.parametrize("mode", ["paired", "band"])
def test_regressed_fixture_trips_the_gate(capsys, mode):
    assert main(_args(BASELINE, REGRESSED, "--mode", mode)) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out
    assert "0.794" in out
    assert "0.556" in out


def test_paired_is_the_default_mode_and_reports_the_discordant_pairs(capsys):
    assert main(_args(BASELINE, REGRESSED)) == 1
    out = capsys.readouterr().out
    assert "mode paired" in out
    assert "15 regressed, 0 improved" in out
    result = check(load_run(BASELINE), load_run(REGRESSED))
    assert result.mode == "paired"
    assert result.p_value == pytest.approx(2**-15)
    assert result.band is None and result.threshold is None


def test_tiny_drop_inside_the_band_passes():
    baseline = load_run(BASELINE)
    labels = list(baseline.labels.values())
    for i in [i for i, x in enumerate(labels) if x][:2]:
        labels[i] = False
    candidate = run_from_verdicts(
        "B",
        baseline.judge_id,
        "synthetic test run",
        [{"case_id": k, "label": v} for k, v in zip(baseline.labels, labels, strict=True)],
    )
    result = check(baseline, candidate, mode="band", n_boot=N_BOOT)
    assert result.band > 2 / 63
    assert result.passed
    assert result.candidate_pass_rate == pytest.approx(48 / 63)
    paired = check(baseline, candidate)  # 2 regressed, 0 improved: p = 1/4
    assert paired.passed
    assert paired.p_value == pytest.approx(0.25)


def test_drop_outside_the_band_fails_and_reports_the_threshold():
    result = check(load_run(BASELINE), load_run(REGRESSED), mode="band", n_boot=N_BOOT)
    assert not result.passed
    assert result.exit_code == 1
    assert result.candidate_pass_rate < result.threshold
    assert result.threshold == pytest.approx(result.baseline_pass_rate - result.band)


def test_explicit_band_overrides_the_bootstrap():
    baseline = load_run(BASELINE)
    assert check(baseline, load_run(REGRESSED), mode="band", band=0.5).passed
    assert not check(baseline, load_run(REGRESSED), mode="band", band=0.0).passed
    with pytest.raises(ValueError, match="band"):
        check(baseline, load_run(REGRESSED), band=0.5)  # paired mode has no band
    assert main(_args(BASELINE, REGRESSED, "--band", "0.5")) == 2


def test_none_verdicts_count_as_not_pass_and_are_reported():
    baseline = _run([True] * 8 + [False] * 2)
    candidate = _run([True] * 6 + [None, None, False, False])
    result = check(baseline, candidate, mode="band", band=0.1)
    assert result.candidate_pass_rate == pytest.approx(0.6)
    assert (result.baseline_unparseable, result.candidate_unparseable) == (0, 2)
    assert not result.passed


def test_mismatched_case_sets_are_invalid(tmp_path, capsys):
    base = _run([True, False, True, True], prefix="a")
    other = _run([True, False, True, True], prefix="b")
    save_run(tmp_path / "base.json", base)
    save_run(tmp_path / "other.json", other)
    assert main(_args(tmp_path / "base.json", tmp_path / "other.json")) == 2
    err = capsys.readouterr().err
    assert "a000" in err
    assert "b000" in err
    with pytest.raises(InvalidGateInput, match="case ids differ"):
        check(base, other)


def test_mismatched_suites_or_judges_are_invalid(tmp_path):
    save_run(tmp_path / "base.json", _run([True, False, True]))
    save_run(tmp_path / "suite.json", _run([True, False, True], suite="A"))
    save_run(tmp_path / "judge.json", _run([True, False, True], judge="other"))
    assert main(_args(tmp_path / "base.json", tmp_path / "suite.json")) == 2
    assert main(_args(tmp_path / "base.json", tmp_path / "judge.json")) == 2


def test_unreadable_or_malformed_files_are_invalid(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"suite": "B"}', encoding="utf-8")
    assert main(_args(BASELINE, bad)) == 2
    assert main(_args(BASELINE, tmp_path / "missing.json")) == 2
    assert main(["--baseline", str(BASELINE)]) == 2  # argparse error maps to invalid


def test_band_is_deterministic_for_a_seed():
    labels = list(load_run(BASELINE).labels.values())
    assert band(labels, n_boot=N_BOOT, seed=4) == band(labels, n_boot=N_BOOT, seed=4)
    assert band(labels, n_boot=N_BOOT, seed=4) != band(labels, n_boot=N_BOOT, seed=5)


def test_band_shrinks_as_n_grows():
    small = [True] * 8 + [False] * 2
    large = [True] * 800 + [False] * 200
    assert band(small, n_boot=N_BOOT) > band(large, n_boot=N_BOOT) > 0


def test_all_pass_baseline_has_zero_band_and_any_fail_trips_in_band_mode():
    baseline = _run([True] * 20)
    assert band([True] * 20, n_boot=N_BOOT) == 0.0
    assert check(baseline, _run([True] * 20), mode="band").passed
    assert not check(baseline, _run([True] * 19 + [False]), mode="band").passed
    # Paired mode needs 5 clean regressions before p < 0.05; one failure is not evidence.
    assert check(baseline, _run([True] * 19 + [False])).passed
    assert not check(baseline, _run([True] * 15 + [False] * 5)).passed


def test_run_round_trip_and_validation(tmp_path):
    verdicts = [
        Verdict(case_id="x1", judge_id="j", label=True),
        Verdict(case_id="x2", judge_id="j", label=None),
    ]
    run = run_from_verdicts("A", "j", "synthetic", verdicts)
    save_run(tmp_path / "r.json", run)
    assert load_run(tmp_path / "r.json") == run
    with pytest.raises(InvalidGateInput, match="duplicate"):
        run_from_verdicts("A", "j", "s", [verdicts[0], verdicts[0]])
    with pytest.raises(InvalidGateInput, match="suite"):
        run_from_verdicts("C", "j", "s", verdicts)
    with pytest.raises(InvalidGateInput, match="true, false or null"):
        run_from_verdicts("A", "j", "s", [{"case_id": "x", "label": "yes"}])
    with pytest.raises(InvalidGateInput, match="at least one"):
        run_from_verdicts("A", "j", "s", [])


# ---------------------------------------------------------------------------
# Paired mode
# ---------------------------------------------------------------------------
def test_mcnemar_p_hand_computed():
    assert mcnemar_p(5, 0) == pytest.approx(1 / 32)  # P(X >= 5), X ~ Binomial(5, 1/2)
    assert mcnemar_p(4, 0) == pytest.approx(1 / 16)
    # 7 regressed, 2 improved: P(X >= 7) for Binomial(9, 1/2) = (36 + 9 + 1) / 512.
    assert mcnemar_p(7, 2) == pytest.approx(46 / 512)
    assert mcnemar_p(0, 5) == 1.0  # only improvements: no evidence of a regression
    assert mcnemar_p(0, 0) == 1.0
    assert mcnemar_p(3, 3) == pytest.approx(42 / 64)  # (20 + 15 + 6 + 1) / 64
    with pytest.raises(ValueError):
        mcnemar_p(-1, 0)


def test_paired_gate_uses_only_discordant_pairs():
    baseline = _run([True] * 15 + [False] * 5)
    five_down = _run([False] * 5 + [True] * 10 + [False] * 5)  # 5 regressed, 0 improved
    result = check(baseline, five_down)
    assert (result.n_regressed, result.n_improved) == (5, 0)
    assert result.p_value == pytest.approx(1 / 32)
    assert not result.passed and result.exit_code == 1
    four_down = _run([False] * 4 + [True] * 11 + [False] * 5)  # p = 1/16, not below 0.05
    assert check(baseline, four_down).passed
    assert not check(baseline, four_down, alpha=0.1).passed


def test_paired_gate_is_not_fooled_by_offsetting_changes():
    baseline = _run([True] * 10 + [False] * 10)
    # Five broken and four fixed: a net drop of one case, p = P(X >= 5 | 9 pairs) = 0.5.
    candidate = _run([False] * 5 + [True] * 5 + [True] * 4 + [False] * 6)
    result = check(baseline, candidate)
    assert (result.n_regressed, result.n_improved) == (5, 4)
    assert result.passed


@pytest.mark.parametrize("mode", ["paired", "band"])
def test_a_candidate_with_only_improvements_never_trips(mode):
    baseline = _run([True] * 8 + [False] * 12)
    better = _run([True] * 15 + [False] * 5)
    result = check(baseline, better, mode=mode, n_boot=N_BOOT)
    assert result.passed and result.n_regressed == 0 and result.n_improved == 7
    assert check(baseline, baseline, mode=mode, n_boot=N_BOOT).passed


def test_none_counts_as_not_pass_in_the_discordant_pairs():
    baseline = _run([True] * 10)
    candidate = _run([None] * 5 + [True] * 5)
    result = check(baseline, candidate)
    assert (result.n_regressed, result.candidate_unparseable) == (5, 5)
    assert not result.passed


def test_unknown_mode_and_bad_alpha_are_rejected(tmp_path):
    base = _run([True, False, True])
    with pytest.raises(ValueError, match="mode"):
        check(base, base, mode="nope")
    with pytest.raises(ValueError, match="alpha"):
        check(base, base, alpha=0.0)
    save_run(tmp_path / "b.json", base)
    assert main(_args(tmp_path / "b.json", tmp_path / "b.json", "--mode", "nope")) == 2


# ---------------------------------------------------------------------------
# Keys and provenance
# ---------------------------------------------------------------------------
def _arm_run(arm: str, labels, **kw):
    verdicts = [{"case_id": f"B-q{i:02d}-{arm}", "label": x} for i, x in enumerate(labels)]
    return run_from_verdicts("B", "j", "synthetic", verdicts, **kw)


def test_runs_over_different_model_arms_line_up_after_rekeying():
    x = _arm_run("model-x", [True] * 8 + [False] * 2)
    y = _arm_run("model-y", [True] * 3 + [False] * 7)
    with pytest.raises(InvalidGateInput, match="case ids differ"):
        check(x, y)
    to_qid = {f"B-q{i:02d}-{arm}": f"q{i:02d}" for i in range(10) for arm in ("model-x", "model-y")}
    kx, ky = rekey(x, to_qid), rekey(y, to_qid)
    assert kx.key == ky.key == "qid"
    assert set(kx.labels) == {f"q{i:02d}" for i in range(10)}
    result = check(kx, ky)
    assert (result.n_regressed, result.n_improved) == (5, 0)
    assert not result.passed


def test_keyed_and_unkeyed_runs_cannot_be_compared():
    x = _arm_run("a", [True, False])
    keyed = rekey(x, {"B-q00-a": "q00", "B-q01-a": "q01"})
    with pytest.raises(InvalidGateInput, match="keyed differently"):
        check(x, keyed)


def test_keys_that_do_not_match_are_named_in_the_error():
    x = rekey(_arm_run("a", [True, False]), {"B-q00-a": "q00", "B-q01-a": "q01"})
    y = rekey(_arm_run("a", [True, False]), {"B-q00-a": "q00", "B-q01-a": "q09"})
    with pytest.raises(InvalidGateInput, match=r"qids differ.*q01.*q09"):
        check(x, y)


def test_rekey_rejects_missing_and_colliding_keys():
    x = _arm_run("a", [True, False])
    with pytest.raises(InvalidGateInput, match="no qid"):
        rekey(x, {"B-q00-a": "q00"})
    with pytest.raises(InvalidGateInput, match="same qid"):
        rekey(x, {"B-q00-a": "q", "B-q01-a": "q"})


def test_rubric_or_model_change_is_refused_unless_allowed(tmp_path, capsys):
    base = _arm_run("a", [True] * 6, rubric_sha256="aaa", model="m1")
    new_rubric = _arm_run("a", [True] * 6, rubric_sha256="bbb", model="m1")
    new_model = _arm_run("a", [True] * 6, rubric_sha256="aaa", model="m2")
    for other in (new_rubric, new_model):
        with pytest.raises(InvalidGateInput, match="judge setup differs"):
            check(base, other)
        allowed = check(base, other, allow_judge_change=True)
        assert allowed.passed and allowed.judge_changed
        assert "WARNING" in format_result(allowed)
    save_run(tmp_path / "base.json", base)
    save_run(tmp_path / "rubric.json", new_rubric)
    assert main(_args(tmp_path / "base.json", tmp_path / "rubric.json")) == 2
    assert "rubric_sha256" in capsys.readouterr().err
    assert (
        main(_args(tmp_path / "base.json", tmp_path / "rubric.json", "--allow-judge-change")) == 0
    )


def test_provenance_known_on_one_side_only_is_refused():
    known = _arm_run("a", [True, False], model="m1")
    unknown = _arm_run("a", [True, False])
    with pytest.raises(InvalidGateInput, match="model"):
        check(known, unknown)


def test_new_fields_round_trip_and_old_files_still_load(tmp_path):
    run = _arm_run("a", [True, None], rubric_sha256="abc", model="m1")
    keyed = rekey(run, {"B-q00-a": "q00", "B-q01-a": "q01"})
    save_run(tmp_path / "r.json", keyed)
    assert load_run(tmp_path / "r.json") == keyed
    old = load_run(BASELINE)
    assert (old.key, old.rubric_sha256, old.model) == (None, None, None)
    save_run(tmp_path / "old.json", old)
    assert "rubric_sha256" not in (tmp_path / "old.json").read_text(encoding="utf-8")
    bad = tmp_path / "bad.json"
    bad.write_text(
        '{"suite": "B", "judge_id": "j", "source": "s", "model": 3, "verdicts": '
        '[{"case_id": "x", "label": true}]}',
        encoding="utf-8",
    )
    with pytest.raises(InvalidGateInput, match="model"):
        load_run(bad)


# ---------------------------------------------------------------------------
# What the gate can see
# ---------------------------------------------------------------------------
def test_min_detectable_drop_is_deterministic_and_matches_the_exact_threshold():
    # With nothing improving, the gate needs at least 5 regressions among the baseline passes.
    # At n = 63 with 50 passes, losing 7 cases fires about 83% of the time and losing 6 about 74%.
    a = min_detectable_drop(63, 50 / 63, n_sim=2000, seed=1)
    assert a == min_detectable_drop(63, 50 / 63, n_sim=2000, seed=1)
    assert a == pytest.approx(7 / 63)
    assert detection_power(63, 50 / 63, 7 / 63, n_sim=4000) > 0.8
    assert detection_power(63, 50 / 63, 6 / 63, n_sim=4000) < 0.8


def test_small_suites_need_a_large_drop_and_improvements_raise_it():
    small = min_detectable_drop(21, 9 / 21, n_sim=2000)
    large = min_detectable_drop(63, 9 / 21, n_sim=2000)
    assert small > large
    assert small >= 5 / 21  # fewer than 5 regressions can never reach p < 0.05
    noisy = min_detectable_drop(63, 9 / 21, improve_rate=0.1, n_sim=2000)
    assert noisy > large


def test_a_baseline_with_too_few_passes_can_never_trip():
    assert math.isnan(min_detectable_drop(21, 4 / 21, n_sim=500))
    assert detection_power(21, 4 / 21, 4 / 21, n_sim=500) == 0.0
