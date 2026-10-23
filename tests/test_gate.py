"""The regression gate, on the synthetic fixtures and on small hand-built runs."""

from pathlib import Path

import pytest

from evalh.gate import (
    InvalidGateInput,
    band,
    check,
    load_run,
    main,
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


def _args(base: Path, cand: Path) -> list[str]:
    return ["--baseline", str(base), "--candidate", str(cand), "--n-boot", str(N_BOOT)]


def test_fixtures_are_marked_synthetic():
    assert load_run(BASELINE).source.startswith("synthetic fixture")
    assert load_run(REGRESSED).source.startswith("synthetic fixture")
    assert load_run(BASELINE).pass_rate == pytest.approx(50 / 63)
    assert load_run(REGRESSED).pass_rate == pytest.approx(35 / 63)


def test_identical_rerun_passes(capsys):
    assert main(_args(BASELINE, BASELINE)) == 0
    assert "PASS" in capsys.readouterr().out


def test_regressed_fixture_trips_the_gate(capsys):
    assert main(_args(BASELINE, REGRESSED)) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out
    assert "0.794" in out
    assert "0.556" in out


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
    result = check(baseline, candidate, n_boot=N_BOOT)
    assert result.band > 2 / 63
    assert result.passed
    assert result.candidate_pass_rate == pytest.approx(48 / 63)


def test_drop_outside_the_band_fails_and_reports_the_threshold():
    result = check(load_run(BASELINE), load_run(REGRESSED), n_boot=N_BOOT)
    assert not result.passed
    assert result.exit_code == 1
    assert result.candidate_pass_rate < result.threshold
    assert result.threshold == pytest.approx(result.baseline_pass_rate - result.band)


def test_explicit_band_overrides_the_bootstrap():
    baseline = load_run(BASELINE)
    assert check(baseline, load_run(REGRESSED), band=0.5).passed
    assert not check(baseline, load_run(REGRESSED), band=0.0).passed


def test_none_verdicts_count_as_not_pass_and_are_reported():
    baseline = _run([True] * 8 + [False] * 2)
    candidate = _run([True] * 6 + [None, None, False, False])
    result = check(baseline, candidate, band=0.1)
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


def test_all_pass_baseline_has_zero_band_and_any_fail_trips():
    baseline = _run([True] * 20)
    assert band([True] * 20, n_boot=N_BOOT) == 0.0
    assert check(baseline, _run([True] * 20)).passed
    assert not check(baseline, _run([True] * 19 + [False])).passed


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
