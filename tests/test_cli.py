"""CLI tests: `evalh.cli.main` called in-process, every command run inside a temporary copy of
the repo's inputs so the real `results/`, `labels/` and `.cache/` are never touched.

No network and no model: hosted and local providers are replaced by recording stand-ins, and a
live run uses approved copies of the rubrics in the temporary directory (the committed ones are
drafts).
"""

from __future__ import annotations

import dataclasses
import json
import re
import shutil
from pathlib import Path

import pytest

from evalh import cli, gate, judges, ledger, runner
from evalh.cases import CaseCountError
from evalh.judges import HOSTED_JUDGE_MODEL, JUDGE_SPECS
from evalh.models import (
    Verdict,
    read_cases,
    read_jsonl,
    read_verdicts,
    write_cases,
    write_jsonl,
    write_verdicts,
)
from evalh.providers import LLMResponse, ProviderError

REPO = Path(__file__).resolve().parents[1]
GATE_FIXTURES = REPO / "tests" / "fixtures" / "gate"

OLLAMA_A = "A-v1-qwen7b"  # a local, free judge for suite A
OLLAMA_B = "B-v1-qwen7b"  # a local, free judge for suite B
HOSTED_A = "A-v1-haiku"  # the hosted judge for suite A (price is null in the committed file)
HOSTED_A2 = "A-v2-haiku"  # same model, other rubric: other prompts, so the cache cannot answer
PASS_REPLY = '{"verdict": "pass", "reason": "ok"}'
ARM = "ollama-qwen"  # a suite-B arm with refusal rows (2 of its 21 answers)


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A scratch cwd holding copies of the files the CLI reads relative to the cwd."""
    work = tmp_path / "work"
    work.mkdir()
    shutil.copytree(REPO / "data", work / "data")
    # The workdir has no labels file, so its suite B is unlabelled: the case file must match.
    b_path = work / "data" / "cases" / "B.jsonl"
    write_cases(b_path, [dataclasses.replace(c, human_label=None) for c in read_cases(b_path)])
    (work / "labels").mkdir()
    shutil.copy(REPO / "labels" / "README.md", work / "labels" / "README.md")
    shutil.copy(REPO / "pricing.json", work / "pricing.json")
    shutil.copy(REPO / "experiment.json", work / "experiment.json")
    monkeypatch.chdir(work)
    return work


@pytest.fixture
def approved_rubrics(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Approved copies of the rubrics, so a live run is allowed whatever the committed status."""
    return _rubric_copies(tmp_path, monkeypatch, "approved")


@pytest.fixture
def draft_rubrics(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Draft copies of the rubrics, for the draft-run guard (the committed ones are approved)."""
    return _rubric_copies(tmp_path, monkeypatch, "draft")


def _rubric_copies(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, status: str) -> Path:
    target = tmp_path / "rubrics"
    target.mkdir()
    for path in (REPO / "rubrics").glob("*.md"):
        _, _, rest = path.read_text(encoding="utf-8").partition("\n")
        (target / path.name).write_text(f"status: {status}\n{rest}", encoding="utf-8")
    monkeypatch.setattr(judges, "RUBRICS_DIR", target)
    return target


class RecordingProvider:
    """A provider stand-in: records every call, never touches the network."""

    def __init__(
        self,
        *,
        name: str = "fake-provider",
        model: str = "fake-model",
        reply: str = PASS_REPLY,
        prompt_tokens: int = 10,
        completion_tokens: int = 5,
    ) -> None:
        self._name = name
        self._model = model
        self.reply = reply
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.calls: list[str] = []

    @property
    def name(self) -> str:
        return self._name

    @property
    def model(self) -> str:
        return self._model

    def complete(
        self,
        prompt: str,
        *,
        system: str = "",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        json_object: bool = False,
    ) -> LLMResponse:
        self.calls.append(prompt)
        return LLMResponse(
            text=self.reply,
            model=self._model,
            provider=self._name,
            latency_s=0.01,
            prompt_tokens=self.prompt_tokens,
            completion_tokens=self.completion_tokens,
        )


class FailingProvider(RecordingProvider):
    """A model that cannot be reached."""

    def complete(self, prompt: str, **kwargs) -> LLMResponse:
        self.calls.append(prompt)
        raise ProviderError("ollama is not reachable")


def use_provider(monkeypatch: pytest.MonkeyPatch, provider: RecordingProvider) -> list[str]:
    """Make `build_judge` use `provider`; the returned list records the specs it was asked for."""
    asked: list[str] = []

    def factory(spec):
        asked.append(spec.judge_id)
        return provider

    monkeypatch.setattr(judges, "make_provider", factory)
    return asked


def hosted_provider(**kwargs) -> RecordingProvider:
    return RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL, **kwargs)


def set_hosted_price(work: Path, input_usd: float | None, output_usd: float | None) -> None:
    """TEST-ONLY price for the hosted judge (`None` unpins it), whatever `pricing.json` holds."""
    path = work / "pricing.json"
    pricing = json.loads(path.read_text(encoding="utf-8"))
    entry = pricing[f"anthropic:{HOSTED_JUDGE_MODEL}"]
    entry["input_usd_per_mtok"] = input_usd
    entry["output_usd_per_mtok"] = output_usd
    entry["source"] = "TEST ONLY: not a real price"
    path.write_text(json.dumps(pricing), encoding="utf-8")


def set_cap(work: Path, cap: float | None) -> None:
    """TEST-ONLY experiment cap (`None` = not set), whatever `experiment.json` holds."""
    (work / "experiment.json").write_text(json.dumps({"max_usd_total": cap}), encoding="utf-8")


def hosted_args(*extra: str, judge: str = HOSTED_A) -> list[str]:
    return ["judge", "run", "--suite", "A", "--judge", judge, *extra]


def printed_estimate(*extra: str, judge: str = HOSTED_A) -> float:
    """The worst-case estimate the CLI prints, read from the refusal of an unapproved run."""
    with pytest.raises(SystemExit) as exc:
        cli.main(hosted_args(*extra, judge=judge))
    match = re.search(r"worst-case estimate is \$(\d+\.\d\d)", str(exc.value))
    assert match, str(exc.value)
    return float(match.group(1))


def run_hosted(*extra: str, judge: str = HOSTED_A) -> int:
    """Run a hosted judge with the exact approval the CLI asks for."""
    estimate = printed_estimate(*extra, judge=judge)
    return cli.main(hosted_args("--approve-usd", f"{estimate:.2f}", *extra, judge=judge))


def meta_of(
    work: Path,
    judge_id: str,
    *,
    suite: str = "A",
    tag: str | None = None,
    out_dir: str = "verdicts",
) -> dict:
    _, meta_path = runner.run_paths(work / "results" / out_dir, suite, judge_id, tag)
    return json.loads(meta_path.read_text(encoding="utf-8"))


def verdict_for(case, judge_id: str, label: bool | None, *, rubric: str = "r1", model: str = "m1"):
    return Verdict(
        case_id=case.case_id, judge_id=judge_id, label=label, rubric_sha256=rubric, model=model
    )


def write_run(
    work: Path,
    suite: str,
    judge_id: str,
    verdicts: list[Verdict],
    *,
    tag: str | None = None,
    complete: bool = True,
) -> Path:
    """Write a verdict file and its meta by hand, as `evalh judge run` would."""
    path, meta_path = runner.run_paths(work / "results" / "verdicts", suite, judge_id, tag)
    write_verdicts(path, verdicts)
    meta = {
        "judge_id": judge_id,
        "suite": suite,
        "tag": tag or "",
        "n_done": len(verdicts),
        "n_cases": len(verdicts),
        "complete": complete,
        "stopped": None if complete else "budget",
    }
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    return path


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def table_cells(out: str, row_key: str) -> list[str]:
    return _cells(next(line for line in out.splitlines() if row_key in line))


def label_b_with_cited_gold(work: Path, n_qids: int) -> None:
    """Label the answers of the first `n_qids` questions through the worksheet's item map."""
    assert cli.main(["worksheet"]) == 0
    mapping = json.loads((work / "labels" / "item_map.json").read_text(encoding="utf-8"))
    cases = {c.case_id: c for c in read_cases(work / "data" / "cases" / "B.jsonl")}
    qids = sorted({c.meta["qid"] for c in cases.values()})[:n_qids]
    labels_path = work / "labels" / "answer_labels.jsonl"
    rows = list(read_jsonl(labels_path))
    for row in rows:
        case = cases[mapping[row["item"]]]
        if case.meta["qid"] in qids:
            row["label"] = bool(case.meta["cited_gold"])
    write_jsonl(labels_path, rows)
    assert cli.main(["cases", "build"]) == 0


# ---------------------------------------------------------------------------
# 1. cases build --check
# ---------------------------------------------------------------------------
def test_cases_build_check_passes_on_the_committed_files(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(REPO)  # read-only: --check writes nothing
    assert cli.main(["cases", "build", "--check"]) == 0
    out = capsys.readouterr().out
    assert "A=76 B=63 B_swap=56" in out
    assert "A_labelled=76/76" in out and "B_swap_labelled=56/56" in out


def test_cases_build_writes_all_three_files(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in ("A", "B", "B_swap"):
        (workdir / "data" / "cases" / f"{name}.jsonl").unlink()
    assert cli.main(["cases", "build"]) == 0
    assert "A=76 B=63 B_swap=56" in capsys.readouterr().out
    assert len(read_cases(workdir / "data" / "cases" / "B_swap.jsonl")) == 56
    assert cli.main(["cases", "build", "--check"]) == 0


def test_cases_build_check_fails_after_a_case_file_is_corrupted(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["cases", "build", "--check"]) == 0
    capsys.readouterr()

    path = workdir / "data" / "cases" / "A.jsonl"
    cases = read_cases(path)
    cases[0] = dataclasses.replace(cases[0], human_label=not cases[0].human_label)
    write_cases(path, cases)

    assert cli.main(["cases", "build", "--check"]) == 1
    assert "differs from a fresh build" in capsys.readouterr().out


def test_cases_build_check_covers_the_swapped_set(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = workdir / "data" / "cases" / "B_swap.jsonl"
    cases = read_cases(path)
    write_cases(path, cases[:-1])
    assert cli.main(["cases", "build", "--check"]) == 1
    assert "B_swap.jsonl differs" in capsys.readouterr().out

    path.unlink()
    assert cli.main(["cases", "build", "--check"]) == 1


def test_cases_build_check_fails_when_the_case_file_is_missing(workdir: Path) -> None:
    (workdir / "data" / "cases" / "A.jsonl").unlink()
    assert cli.main(["cases", "build", "--check"]) == 1


def test_cases_build_check_rejects_the_wrong_case_count(workdir: Path) -> None:
    """The count check runs before the comparison: dropping a source row is an error."""
    labels = workdir / "data" / "suite_a" / "recall_labels.jsonl"
    rows = labels.read_text(encoding="utf-8").splitlines()
    labels.write_text("\n".join(rows[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(CaseCountError):
        cli.main(["cases", "build", "--check"])


# ---------------------------------------------------------------------------
# 2. agree
# ---------------------------------------------------------------------------
def test_agree_suite_a_perfect_judge_has_kappa_one(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(
        ["agree", "--suite", "A", "--judge", "fake-perfect", "--judge", "rule-a", "--n-boot", "500"]
    )
    out = capsys.readouterr().out
    assert code == 0
    perfect = next(line for line in out.splitlines() if "fake-perfect" in line)
    assert "1.000 [1.000, 1.000]" in perfect
    assert any("rule-a" in line for line in out.splitlines())


def test_agree_uses_the_cluster_bootstrap_unless_told_not_to(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["agree", "--suite", "A", "--judge", "rule-a", "--n-boot", "200"]
    assert cli.main(args) == 0
    assert "cluster (45)" in capsys.readouterr().out  # 45 sections
    assert cli.main([*args, "--no-cluster"]) == 0
    out = capsys.readouterr().out
    assert "cluster" not in out and "case (76)" in out


def test_agree_suite_b_has_no_labels_yet(workdir: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        cli.main(["agree", "--suite", "B", "--judge", "fake-perfect", "--n-boot", "500"])
    assert "no human labels yet" in str(exc.value)


def test_agree_subset_drops_the_negatives_whose_name_is_not_in_the_section(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(
        [
            "agree",
            "--suite",
            "A",
            "--judge",
            "majority-pass",
            "--n-boot",
            "100",
            "--subset",
            "A-name-in-section",
        ]
    )
    assert code == 0
    cells = table_cells(capsys.readouterr().out, "majority-pass")
    assert cells[0] == "A (subset A-name-in-section)"
    assert cells[2] == "72"


def test_subset_of_the_other_suite_is_refused(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="defined for suite A only"):
        cli.main(
            ["cost", "--suite", "B", "--judge", "majority-pass", "--subset", "A-name-in-section"]
        )


def test_agree_on_the_swapped_set_scores_an_always_pass_judge_at_zero(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Every swapped answer is unsupported by construction, so saying "pass" is always wrong."""
    code = cli.main(
        ["agree", "--suite", "B", "--judge", "fake-always-pass", "--set", "swap", "--n-boot", "100"]
    )
    assert code == 0
    out = capsys.readouterr().out
    cells = table_cells(out, "fake-always-pass")
    assert cells[0] == "B (swap)"
    assert cells[2] == "56"  # n
    assert cells[4] == "0.000"  # raw agreement: no case where the judge matched the human
    assert cells[9] == "cluster (20)"  # resampled by question: 20 questions have a swap


def test_swap_set_is_for_suite_b_only(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="suite B only"):
        cli.main(["agree", "--suite", "A", "--judge", "rule-a", "--set", "swap"])


def test_agree_vs_prints_the_kappa_difference_table(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(
        [
            "agree",
            "--suite",
            "A",
            "--judge",
            "fake-perfect",
            "--judge",
            "majority-pass",
            "--vs",
            "rule-a",
            "--n-boot",
            "200",
        ]
    )
    out = capsys.readouterr().out
    assert code == 0
    assert "A beats B (strict)" in out
    perfect = table_cells(out, "fake-perfect vs rule-a")
    assert perfect[-1] == "yes"  # kappa 1 against the rule's 0.089, on the same resamples
    assert any("majority-pass vs rule-a" in line for line in out.splitlines())


def test_agree_refuses_a_partial_run_unless_allowed(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cases = read_cases(workdir / "data" / "cases" / "A.jsonl")
    write_run(
        workdir, "A", OLLAMA_A, [verdict_for(c, OLLAMA_A, True) for c in cases[:10]], complete=False
    )

    with pytest.raises(SystemExit, match="not a complete run") as exc:
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A, "--n-boot", "100"])
    assert "--allow-partial" in str(exc.value)

    code = cli.main(
        ["agree", "--suite", "A", "--judge", OLLAMA_A, "--n-boot", "100", "--allow-partial"]
    )
    assert code == 0
    err = capsys.readouterr().err
    assert "not a complete run" in err and "no verdict for 66 cases" in err


def test_agree_refuses_a_verdict_file_without_a_meta_file(workdir: Path) -> None:
    cases = read_cases(workdir / "data" / "cases" / "A.jsonl")
    path = write_run(workdir, "A", OLLAMA_A, [verdict_for(c, OLLAMA_A, True) for c in cases])
    path.with_name(f"{OLLAMA_A}.meta.json").unlink()
    with pytest.raises(SystemExit, match="no meta file"):
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A, "--n-boot", "100"])


def test_smoke_partial_and_draft_files_are_never_read_as_results(workdir: Path) -> None:
    cases = read_cases(workdir / "data" / "cases" / "A.jsonl")
    verdicts = [verdict_for(c, OLLAMA_A, True) for c in cases]
    write_run(workdir, "A", OLLAMA_A, verdicts[:5], tag="smoke")
    partial = workdir / "results" / "verdicts" / "A" / f"{OLLAMA_A}.partial.jsonl"
    write_verdicts(partial, verdicts[:5])
    write_run_dir = workdir / "results" / "drafts" / "A"
    write_run_dir.mkdir(parents=True)
    write_verdicts(write_run_dir / f"{OLLAMA_A}.jsonl", verdicts)

    with pytest.raises(SystemExit, match="no verdicts at") as exc:
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A])
    assert "draft-rubric dry run" in str(exc.value)
    with pytest.raises(SystemExit, match="no verdicts at"):
        cli.main(["cost", "--suite", "A", "--judge", OLLAMA_A, "--allow-partial"])


# ---------------------------------------------------------------------------
# 3. gate
# ---------------------------------------------------------------------------
def test_gate_trips_on_the_regressed_fixture(capsys: pytest.CaptureFixture[str]) -> None:
    code = cli.main(
        [
            "gate",
            "--baseline",
            str(GATE_FIXTURES / "baseline.json"),
            "--candidate",
            str(GATE_FIXTURES / "regressed.json"),
        ]
    )
    assert code == 1
    assert "FAIL" in capsys.readouterr().out


def test_gate_passes_an_identical_rerun(capsys: pytest.CaptureFixture[str]) -> None:
    baseline = str(GATE_FIXTURES / "baseline.json")
    assert cli.main(["gate", "--baseline", baseline, "--candidate", baseline]) == 0
    assert "PASS" in capsys.readouterr().out


def test_gate_missing_file_is_invalid_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(
        [
            "gate",
            "--baseline",
            str(GATE_FIXTURES / "baseline.json"),
            "--candidate",
            str(tmp_path / "nope.json"),
        ]
    )
    assert code == 2
    assert "INVALID" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# 3b. gate-input and the swapped-answer mechanism test
# ---------------------------------------------------------------------------
def _arm_cases(work: Path, *, swap: bool, exclude_refusals: bool) -> list:
    name = "B_swap" if swap else "B"
    cases = [
        c for c in read_cases(work / "data" / "cases" / f"{name}.jsonl") if c.meta["arm"] == ARM
    ]
    if exclude_refusals:
        cases = [c for c in cases if not (c.meta["refused"] or c.meta["pipeline_substituted"])]
    return cases


def _gate_inputs(work: Path, judge_id: str) -> tuple[Path, Path]:
    base, cand = work / "base.json", work / "cand.json"
    common = ["gate-input", "--suite", "B", "--judge", judge_id, "--arm", ARM]
    assert cli.main([*common, "--exclude-refusals", "--out", str(base)]) == 0
    assert cli.main([*common, "--set", "swap", "--out", str(cand)]) == 0
    return base, cand


def test_the_swapped_answer_set_trips_the_gate_and_an_identical_pair_passes(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The pre-registered mechanism test, from verdict files: main run passes, swap run fails."""
    main_cases = read_cases(workdir / "data" / "cases" / "B.jsonl")
    swap_cases = read_cases(workdir / "data" / "cases" / "B_swap.jsonl")
    write_run(workdir, "B", OLLAMA_B, [verdict_for(c, OLLAMA_B, True) for c in main_cases])
    write_run(
        workdir, "B", OLLAMA_B, [verdict_for(c, OLLAMA_B, False) for c in swap_cases], tag="swap"
    )

    base, cand = _gate_inputs(workdir, OLLAMA_B)
    run = gate.load_run(base)
    assert run.key == "qid" and run.rubric_sha256 == "r1" and run.model == "m1"
    assert run.n == len(_arm_cases(workdir, swap=False, exclude_refusals=True)) == 19
    assert set(run.labels) == set(gate.load_run(cand).labels)
    capsys.readouterr()

    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(cand)]) == 1
    assert "FAIL" in capsys.readouterr().out
    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(base)]) == 0
    assert "PASS" in capsys.readouterr().out


def test_pair_key_gates_the_swap_set_against_all_three_arms(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The pre-registered form: 56 main answers vs their 56 swapped slots, across the arms."""
    main_cases = read_cases(workdir / "data" / "cases" / "B.jsonl")
    swap_cases = read_cases(workdir / "data" / "cases" / "B_swap.jsonl")
    write_run(workdir, "B", OLLAMA_B, [verdict_for(c, OLLAMA_B, True) for c in main_cases])
    write_run(
        workdir, "B", OLLAMA_B, [verdict_for(c, OLLAMA_B, False) for c in swap_cases], tag="swap"
    )
    base, cand = workdir / "base.json", workdir / "cand.json"
    common = ["gate-input", "--suite", "B", "--judge", OLLAMA_B, "--key", "pair"]
    assert cli.main([*common, "--exclude-refusals", "--out", str(base)]) == 0
    assert cli.main([*common, "--set", "swap", "--out", str(cand)]) == 0
    baseline, candidate = gate.load_run(base), gate.load_run(cand)
    assert baseline.n == candidate.n == 56
    assert set(baseline.labels) == set(candidate.labels)
    capsys.readouterr()
    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(cand)]) == 1
    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(base)]) == 0


def test_the_mechanism_test_runs_offline_with_the_rule_judge(workdir: Path) -> None:
    """rule-b-cited-gold reads `cited_gold`, which a swapped answer does not have: it must trip."""
    base, cand = _gate_inputs(workdir, "rule-b-cited-gold")
    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(cand)]) == 1
    assert cli.main(["gate", "--baseline", str(base), "--candidate", str(base)]) == 0


def test_the_main_run_must_exclude_refusals_to_line_up_with_the_swap_set(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = workdir / "full.json"
    cli.main(
        [
            "gate-input",
            "--suite",
            "B",
            "--judge",
            "rule-b-cited-gold",
            "--arm",
            ARM,
            "--out",
            str(out),
        ]
    )
    cand = workdir / "cand.json"
    cli.main(
        [
            "gate-input",
            "--suite",
            "B",
            "--judge",
            "rule-b-cited-gold",
            "--arm",
            ARM,
            "--set",
            "swap",
            "--out",
            str(cand),
        ]
    )
    capsys.readouterr()
    assert cli.main(["gate", "--baseline", str(out), "--candidate", str(cand)]) == 2
    assert "differ" in capsys.readouterr().err


def test_gate_input_from_an_inline_judge_on_suite_a(workdir: Path) -> None:
    out = workdir / "a.json"
    assert (
        cli.main(["gate-input", "--suite", "A", "--judge", "fake-perfect", "--out", str(out)]) == 0
    )
    run = gate.load_run(out)
    assert (run.suite, run.judge_id, run.n, run.key) == ("A", "fake-perfect", 76, None)
    assert run.rubric_sha256 is None and run.model is None


def test_gate_input_refuses_verdicts_from_two_rubrics(workdir: Path) -> None:
    cases = read_cases(workdir / "data" / "cases" / "A.jsonl")
    verdicts = [
        verdict_for(c, OLLAMA_A, True, rubric="r1" if i % 2 else "r2") for i, c in enumerate(cases)
    ]
    write_run(workdir, "A", OLLAMA_A, verdicts)
    with pytest.raises(SystemExit, match="different rubric_sha256"):
        cli.main(["gate-input", "--suite", "A", "--judge", OLLAMA_A, "--out", "x.json"])
    assert not (workdir / "x.json").exists()


def test_gate_input_refuses_an_incomplete_run_and_an_unknown_arm(workdir: Path) -> None:
    cases = read_cases(workdir / "data" / "cases" / "A.jsonl")
    write_run(
        workdir, "A", OLLAMA_A, [verdict_for(c, OLLAMA_A, True) for c in cases[:9]], complete=False
    )
    with pytest.raises(SystemExit, match="not a complete run"):
        cli.main(["gate-input", "--suite", "A", "--judge", OLLAMA_A, "--out", "x.json"])
    with pytest.raises(SystemExit, match="unknown arm"):
        cli.main(
            [
                "gate-input",
                "--suite",
                "B",
                "--judge",
                "majority-pass",
                "--arm",
                "nope",
                "--out",
                "x.json",
            ]
        )
    with pytest.raises(SystemExit, match="suite B only"):
        cli.main(
            [
                "gate-input",
                "--suite",
                "A",
                "--judge",
                "majority-pass",
                "--arm",
                ARM,
                "--out",
                "x.json",
            ]
        )


def test_gate_input_keyed_by_question_needs_one_arm(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="same qid"):
        cli.main(
            [
                "gate-input",
                "--suite",
                "B",
                "--judge",
                "majority-pass",
                "--key",
                "qid",
                "--out",
                "x.json",
            ]
        )


# ---------------------------------------------------------------------------
# 4. judge run -> agree / cost
# ---------------------------------------------------------------------------
def test_judge_run_fake_random_writes_a_verdict_per_case(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["judge", "run", "--suite", "A", "--judge", "fake-random"]) == 0
    path = workdir / "results" / "verdicts" / "A" / "fake-random.jsonl"
    rows = list(read_jsonl(path))
    assert len(rows) == 76
    assert {r["judge_id"] for r in rows} == {"fake-random"}
    meta = meta_of(workdir, "fake-random")
    assert meta["n_done"] == 76 and meta["stopped"] is None
    assert meta["complete"] is True and meta["n_cases_expected"] == 76
    capsys.readouterr()

    assert cli.main(["agree", "--suite", "A", "--judge", "fake-random", "--n-boot", "200"]) == 0
    assert "fake-random" in capsys.readouterr().out
    assert cli.main(["cost", "--suite", "A", "--judge", "fake-random"]) == 0
    assert "fake-random" in capsys.readouterr().out


def test_judge_run_limit_writes_a_smoke_file_and_leaves_the_full_run_alone(workdir: Path) -> None:
    assert cli.main(["judge", "run", "--suite", "A", "--judge", "fake-random"]) == 0
    full = workdir / "results" / "verdicts" / "A" / "fake-random.jsonl"
    before = (full.read_bytes(), meta_of(workdir, "fake-random"))

    assert cli.main(["judge", "run", "--suite", "A", "--judge", "fake-random", "--limit", "5"]) == 0

    smoke = workdir / "results" / "verdicts" / "A" / "fake-random.smoke.jsonl"
    assert len(list(read_jsonl(smoke))) == 5
    smoke_meta = meta_of(workdir, "fake-random", tag="smoke")
    assert smoke_meta["complete"] is False and smoke_meta["n_cases_expected"] == 76
    assert (full.read_bytes(), meta_of(workdir, "fake-random")) == before
    assert not list(full.parent.glob("*.partial.*"))


def test_judge_run_on_the_swapped_set_is_tagged_and_complete(workdir: Path) -> None:
    code = cli.main(
        ["judge", "run", "--suite", "B", "--judge", "fake-always-pass", "--set", "swap"]
    )
    assert code == 0
    path = workdir / "results" / "verdicts" / "B" / "fake-always-pass.swap.jsonl"
    assert len(list(read_jsonl(path))) == 56
    meta = meta_of(workdir, "fake-always-pass", suite="B", tag="swap")
    assert meta["complete"] is True and meta["n_cases_expected"] == 56
    assert not (path.parent / "fake-always-pass.jsonl").exists()


def test_judge_run_rejects_a_judge_of_the_other_suite(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="suite A judge, not suite B"):
        cli.main(["judge", "run", "--suite", "B", "--judge", OLLAMA_A])
    with pytest.raises(SystemExit, match="suite A rule, not suite B"):
        cli.main(["judge", "run", "--suite", "B", "--judge", "rule-a"])


def test_judge_run_rejects_an_unknown_judge(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="unknown judge"):
        cli.main(["judge", "run", "--suite", "A", "--judge", "no-such-judge"])


def test_llm_judge_verdicts_are_read_back_by_agree_and_cost(
    workdir: Path,
    approved_rubrics: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A local LLM judge (free price) through the whole file pipeline, with a stand-in model."""
    provider = RecordingProvider(prompt_tokens=100, completion_tokens=20)
    use_provider(monkeypatch, provider)

    assert cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A]) == 0
    # Two suite A cases render to the same prompt, so the cache answers the second one:
    # every prompt reaches the model once, and every case still gets a verdict.
    assert len(set(provider.calls)) == len(provider.calls) >= 70
    n_calls = len(provider.calls)
    path = workdir / "results" / "verdicts" / "A" / f"{OLLAMA_A}.jsonl"
    verdicts = read_verdicts(path)
    assert len(verdicts) == 76 and all(v.label is True for v in verdicts)
    assert meta_of(workdir, OLLAMA_A)["complete"] is True
    capsys.readouterr()

    assert cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A, "--n-boot", "200"]) == 0
    assert OLLAMA_A in capsys.readouterr().out
    assert cli.main(["cost", "--suite", "A", "--judge", OLLAMA_A]) == 0
    assert OLLAMA_A in capsys.readouterr().out

    # A second identical run is answered from the cache: no new provider call.
    assert cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A]) == 0
    assert len(provider.calls) == n_calls


def test_agree_without_recorded_verdicts_names_the_missing_file(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="no verdicts at"):
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A])


def test_a_provider_error_ends_the_run_with_exit_one_and_is_recorded(
    workdir: Path,
    approved_rubrics: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An outage is not the judge disagreeing with a human: no verdict, and the meta says why."""
    provider = FailingProvider()
    use_provider(monkeypatch, provider)

    code = cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A])

    assert code == 1
    assert len(provider.calls) == 1  # it stopped at the first failure, no retry elsewhere
    meta = meta_of(workdir, OLLAMA_A)
    assert meta["stopped"] == "provider_error" and meta["complete"] is False
    assert meta["n_done"] == 0 and "not reachable" in meta["stop_message"]
    captured = capsys.readouterr()
    assert "STOPPED (provider_error)" in captured.out
    assert "ollama is not reachable" in captured.err
    with pytest.raises(SystemExit, match="not a complete run"):
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A])


# ---------------------------------------------------------------------------
# 5. replay with an empty cache
# ---------------------------------------------------------------------------
def test_replay_with_an_empty_cache_fails_loudly_and_writes_nothing(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    # The cache miss ends the run with its message (not a traceback, not a verdict): the run
    # stops before any verdict file is written.
    with pytest.raises(SystemExit, match="replay mode"):
        cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--replay"])

    assert provider.calls == []
    assert list((workdir / "results").rglob("*.jsonl")) == []
    assert list((workdir / "results").rglob("*.json")) == []


# ---------------------------------------------------------------------------
# 6. spend guard through the CLI
# ---------------------------------------------------------------------------
def test_hosted_judge_without_a_pinned_price_is_refused(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)
    set_cap(workdir, 5.0)
    set_hosted_price(workdir, None, None)
    with pytest.raises(SystemExit, match="Pin the price"):
        cli.main(hosted_args("--max-usd", "1", "--approve-usd", "1"))
    assert provider.calls == []


def test_hosted_judge_needs_an_experiment_cap(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)
    set_cap(workdir, None)
    provider = hosted_provider()
    use_provider(monkeypatch, provider)
    with pytest.raises(SystemExit, match="max_usd_total"):
        cli.main(hosted_args("--max-usd", "1", "--approve-usd", "10"))
    assert provider.calls == []
    assert not (workdir / "results").exists()

    (workdir / "experiment.json").unlink()
    with pytest.raises(SystemExit, match=r"experiment\.json is missing"):
        cli.main(hosted_args("--approve-usd", "10"))


def test_hosted_judge_needs_an_approval_and_prints_the_budget(
    workdir: Path,
    approved_rubrics: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    provider = hosted_provider()
    use_provider(monkeypatch, provider)
    with pytest.raises(SystemExit) as exc:
        cli.main(hosted_args("--max-usd", "1"))
    assert re.search(r"worst-case estimate is \$\d+\.\d\d", str(exc.value))
    out = capsys.readouterr().out
    assert re.search(r"worst-case cost for 76 cases: \$\d+\.\d\d", out)
    assert "experiment cap $5.00" in out
    assert "spent so far $0.0000" in out and "remaining $5.0000" in out
    assert "this run's cap (--max-usd): $1.00" in out
    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_hosted_judge_refuses_an_approval_that_is_not_the_printed_estimate(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    provider = hosted_provider()
    use_provider(monkeypatch, provider)
    estimate = printed_estimate()

    with pytest.raises(SystemExit, match="below the worst-case estimate"):
        cli.main(hosted_args("--approve-usd", f"{estimate - 0.01:.2f}"))
    with pytest.raises(SystemExit, match="above the worst-case estimate"):
        cli.main(hosted_args("--approve-usd", f"{estimate + 0.01:.2f}"))
    with pytest.raises(SystemExit, match="approve exactly the printed estimate"):
        cli.main(hosted_args("--approve-usd", "999"))  # a blank cheque is not an approval
    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_hosted_judge_stops_at_a_tiny_run_cap_with_no_call(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    provider = hosted_provider()
    use_provider(monkeypatch, provider)

    code = run_hosted("--max-usd", "0.0001")

    assert code == 1
    assert provider.calls == []
    meta = meta_of(workdir, HOSTED_A)
    assert meta["stopped"] == "budget"
    assert meta["n_done"] == 0
    assert meta["stopped_at_case"]
    assert not (workdir / "results" / "spend.jsonl").exists()


def test_hosted_judge_stops_partway_and_never_spends_past_the_run_cap(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    # Each reply reports 1000 input + 256 output tokens: $0.00228 at the test price.
    provider = hosted_provider(prompt_tokens=1000, completion_tokens=256)
    use_provider(monkeypatch, provider)
    cap = 0.02

    code = run_hosted("--max-usd", str(cap))

    assert code == 1
    assert 0 < len(provider.calls) < 76
    assert len(provider.calls) * 0.00228 <= cap
    meta = meta_of(workdir, HOSTED_A)
    assert meta["stopped"] == "budget"
    assert meta["n_done"] == len(provider.calls)
    assert meta["max_usd"] == cap
    assert ledger.total_spent(workdir / "results" / "spend.jsonl") <= cap
    # The partial run is labelled partial, and no other judge produced any of its rows.
    verdicts = read_verdicts(workdir / "results" / "verdicts" / "A" / f"{HOSTED_A}.jsonl")
    assert len(verdicts) == len(provider.calls)
    assert {v.judge_id for v in verdicts} == {HOSTED_A}


def test_the_experiment_cap_stops_a_run_that_has_no_run_cap(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 0.01)
    provider = hosted_provider(prompt_tokens=1000, completion_tokens=256)
    use_provider(monkeypatch, provider)

    assert run_hosted() == 1  # no --max-usd: the experiment cap alone decides

    meta = meta_of(workdir, HOSTED_A)
    assert meta["stopped"] == "budget" and meta["max_usd"] == pytest.approx(0.01)
    assert 0 < len(provider.calls) <= 4  # 4 calls at $0.00228 is $0.00912
    assert ledger.total_spent(workdir / "results" / "spend.jsonl") <= 0.01


def test_hosted_judge_completes_when_cap_and_approval_cover_the_run(
    workdir: Path, approved_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    provider = hosted_provider()
    use_provider(monkeypatch, provider)

    assert run_hosted("--max-usd", "5") == 0

    assert len(provider.calls) >= 70  # identical prompts are answered by the cache
    meta = meta_of(workdir, HOSTED_A)
    assert meta["stopped"] is None and meta["n_done"] == 76 and meta["complete"] is True
    rows = list(read_jsonl(workdir / "results" / "spend.jsonl"))
    assert len(rows) == len(provider.calls)
    assert {r["judge_id"] for r in rows} == {HOSTED_A} and {r["suite"] for r in rows} == {"A"}


def test_spend_accumulates_across_runs_and_the_next_allowance_shrinks(
    workdir: Path,
    approved_rubrics: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    set_cap(workdir, 5.0)
    provider = hosted_provider(prompt_tokens=1000, completion_tokens=256)
    use_provider(monkeypatch, provider)
    log = workdir / "results" / "spend.jsonl"

    assert run_hosted() == 0
    first = ledger.total_spent(log)
    assert 0.1 < first < 0.2
    capsys.readouterr()

    assert run_hosted(judge=HOSTED_A2) == 0
    out = capsys.readouterr().out
    second = ledger.total_spent(log)
    assert second == pytest.approx(2 * first, rel=0.1)
    # The second run was shown what the first one had already used, and its allowance was the rest.
    assert f"spent so far ${first:.4f}" in out
    assert f"remaining ${5.0 - first:.4f}" in out
    assert meta_of(workdir, HOSTED_A2)["max_usd"] == pytest.approx(5.0 - first)
    assert {r["judge_id"] for r in read_jsonl(log)} == {HOSTED_A, HOSTED_A2}


# ---------------------------------------------------------------------------
# 7. draft-rubric guard
# ---------------------------------------------------------------------------
def test_live_run_on_a_draft_rubric_is_refused_before_any_call(
    workdir: Path, draft_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    with pytest.raises(SystemExit, match="is a draft"):
        cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A])

    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_a_draft_rubric_dry_run_is_written_apart_and_never_read_as_a_result(
    workdir: Path,
    draft_rubrics: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    assert cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--allow-draft"]) == 0

    out = capsys.readouterr().out
    assert "is a draft: verdicts go to results/drafts/" in out
    drafts = workdir / "results" / "drafts" / "A"
    assert len(read_verdicts(drafts / f"{OLLAMA_A}.jsonl")) == 76
    assert meta_of(workdir, OLLAMA_A, out_dir="drafts")["complete"] is True
    assert not (workdir / "results" / "verdicts").exists()
    assert (workdir / ".cache" / "llm-draft").exists()  # and its own cache, not .cache/llm
    with pytest.raises(SystemExit, match="draft-rubric dry run"):
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A])


# ---------------------------------------------------------------------------
# 8. context-fit check
# ---------------------------------------------------------------------------
def test_a_context_window_too_small_for_the_prompts_is_refused(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tiny = dataclasses.replace(JUDGE_SPECS[OLLAMA_A], num_ctx=100)
    monkeypatch.setitem(JUDGE_SPECS, OLLAMA_A, tiny)
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    with pytest.raises(SystemExit, match="num_ctx 100 may truncate it"):
        cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--allow-draft"])

    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_the_longest_suite_b_prompt_fits_the_default_context_window(
    workdir: Path, draft_rubrics: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fit check must not refuse the real suite-B runs on the default 8192-token window."""
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)
    assert cli.main(["judge", "run", "--suite", "B", "--judge", OLLAMA_B, "--allow-draft"]) == 0
    assert len(read_verdicts(workdir / "results" / "drafts" / "B" / f"{OLLAMA_B}.jsonl")) == 63
    assert meta_of(workdir, OLLAMA_B, suite="B", out_dir="drafts")["stopped"] is None


# ---------------------------------------------------------------------------
# 9. worksheet
# ---------------------------------------------------------------------------
def test_worksheet_write_then_import_round_trip(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sheet = workdir / "labels" / "answer_sheet.md"
    labels = workdir / "labels" / "answer_labels.jsonl"
    item_map = workdir / "labels" / "item_map.json"

    assert cli.main(["worksheet"]) == 0
    assert sheet.exists()
    assert len(json.loads(item_map.read_text(encoding="utf-8"))) == 63
    rows = list(read_jsonl(labels))
    assert len(rows) == 63
    assert all(r["label"] is None for r in rows)
    capsys.readouterr()

    # No label is set yet, so writing again is allowed.
    assert cli.main(["worksheet"]) == 0

    text = sheet.read_text(encoding="utf-8")
    text = re.sub(r"^LABEL: *$", "LABEL: true", text, count=1, flags=re.MULTILINE)
    text = re.sub(r"^LABEL: *$", "LABEL: false", text, count=1, flags=re.MULTILINE)
    sheet.write_text(text, encoding="utf-8")

    assert cli.main(["worksheet", "import"]) == 0
    assert "2 labelled rows" in capsys.readouterr().out
    rows = list(read_jsonl(labels))
    assert [r["label"] for r in rows if r["label"] is not None] == [True, False]
    assert [r["label"] for r in rows[:2]] == [True, False]

    # Once a label exists the sheet is the owner's work and is never overwritten.
    with pytest.raises(SystemExit, match="already contains labels"):
        cli.main(["worksheet"])
    assert [r["label"] for r in list(read_jsonl(labels))[:2]] == [True, False]


def test_labels_flow_into_the_case_file_after_a_rebuild(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sheet = workdir / "labels" / "answer_sheet.md"
    assert cli.main(["worksheet"]) == 0
    text = re.sub(
        r"^LABEL: *$", "LABEL: true", sheet.read_text(encoding="utf-8"), count=2, flags=re.M
    )
    sheet.write_text(text, encoding="utf-8")
    assert cli.main(["worksheet", "import"]) == 0
    capsys.readouterr()

    assert cli.main(["cases", "build"]) == 0
    assert "B_labelled=2/63" in capsys.readouterr().out
    assert sum(c.human_label is True for c in read_cases(workdir / "data/cases/B.jsonl")) == 2
    # The swapped set does not depend on the labels, and the rebuilt files all agree.
    assert cli.main(["cases", "build", "--check"]) == 0


# ---------------------------------------------------------------------------
# 10. rank
# ---------------------------------------------------------------------------
def test_rank_compares_the_arm_orders_on_the_labelled_cases(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    label_b_with_cited_gold(workdir, n_qids=2)  # 6 labelled cases: 2 per arm
    capsys.readouterr()

    assert cli.main(["rank", "--judge", "rule-b-cited-gold", "--judge", "majority-pass"]) == 0

    out = capsys.readouterr().out
    assert "on the same 6 labelled cases" in out
    assert "only the exact match and the sign of tau mean anything" in out
    rows = [_cells(line) for line in out.splitlines() if line.startswith("| ")]
    rate_rows = [r for r in rows if len(r) == 5 and r[0] == "rule-b-cited-gold"]
    assert len(rate_rows) == 3
    assert {r[2] for r in rate_rows} == {"2"}  # n per arm
    assert all(r[3] == r[4] for r in rate_rows)  # the rule gives the human pass rate exactly
    orders = {r[0]: r for r in rows if len(r) == 6 and r[0] != "Judge"}
    # The human labels were copied from `cited_gold`, so that rule orders the arms exactly alike.
    assert orders["rule-b-cited-gold"][1] == orders["rule-b-cited-gold"][2]
    assert orders["rule-b-cited-gold"][5] == "yes"
    # A constant judge ties every arm, so its tau is undefined, not zero.
    assert orders["majority-pass"][3] == "n/a" and "undefined" in orders["majority-pass"][4]


def test_rank_on_the_swapped_set_has_all_ties(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["rank", "--judge", "fake-always-pass", "--set", "swap"]) == 0
    out = capsys.readouterr().out
    assert "B (swap)" in out and "on the same 56 labelled cases" in out
    assert "n/a" in out  # every arm has the same pass rate in both rankings


def test_rank_without_labels_is_refused(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="no human labels yet"):
        cli.main(["rank", "--judge", "rule-b-cited-gold"])
