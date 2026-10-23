"""CLI tests: `evalh.cli.main` called in-process, every command run inside a temporary copy of
the repo's inputs so the real `results/`, `labels/` and `.cache/` are never touched.

No network and no model: hosted and local providers are replaced by recording stand-ins.
"""

from __future__ import annotations

import dataclasses
import json
import re
import shutil
from pathlib import Path

import pytest

from evalh import cli, judges
from evalh.cases import CaseCountError
from evalh.judges import HOSTED_JUDGE_MODEL, JUDGE_SPECS, DraftRubricError
from evalh.models import read_cases, read_jsonl, read_verdicts, write_cases
from evalh.providers import LLMResponse, ProviderError

REPO = Path(__file__).resolve().parents[1]
GATE_FIXTURES = REPO / "tests" / "fixtures" / "gate"

OLLAMA_A = "A-v1-qwen7b"  # a local, free judge for suite A (rubric A_v1 is still a draft)
HOSTED_A = "A-v1-haiku"  # the hosted judge for suite A (price is null in the committed file)
PASS_REPLY = '{"verdict": "pass", "reason": "ok"}'


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A scratch cwd holding copies of the files the CLI reads relative to the cwd."""
    work = tmp_path / "work"
    work.mkdir()
    shutil.copytree(REPO / "data", work / "data")
    (work / "labels").mkdir()
    shutil.copy(REPO / "labels" / "README.md", work / "labels" / "README.md")
    shutil.copy(REPO / "pricing.json", work / "pricing.json")
    monkeypatch.chdir(work)
    return work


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


def use_provider(monkeypatch: pytest.MonkeyPatch, provider: RecordingProvider) -> list[str]:
    """Make `build_judge` use `provider`; the returned list records the specs it was asked for."""
    asked: list[str] = []

    def factory(spec):
        asked.append(spec.judge_id)
        return provider

    monkeypatch.setattr(judges, "make_provider", factory)
    return asked


def set_hosted_price(work: Path, input_usd: float, output_usd: float) -> None:
    """TEST-ONLY price for the hosted judge. The committed `pricing.json` has no pinned price."""
    path = work / "pricing.json"
    pricing = json.loads(path.read_text(encoding="utf-8"))
    entry = pricing[f"anthropic:{HOSTED_JUDGE_MODEL}"]
    entry["input_usd_per_mtok"] = input_usd
    entry["output_usd_per_mtok"] = output_usd
    entry["source"] = "TEST ONLY: not a real price"
    path.write_text(json.dumps(pricing), encoding="utf-8")


def hosted_args(*extra: str) -> list[str]:
    return ["judge", "run", "--suite", "A", "--judge", HOSTED_A, "--allow-draft", *extra]


# ---------------------------------------------------------------------------
# 1. cases build --check
# ---------------------------------------------------------------------------
def test_cases_build_check_passes_on_the_committed_files(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(REPO)  # read-only: --check writes nothing
    assert cli.main(["cases", "build", "--check"]) == 0
    assert "A=76 B=63" in capsys.readouterr().out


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


def test_agree_suite_b_has_no_labels_yet(workdir: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        cli.main(["agree", "--suite", "B", "--judge", "fake-perfect", "--n-boot", "500"])
    assert "no human labels yet" in str(exc.value)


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
    meta = json.loads(path.with_name("fake-random.meta.json").read_text(encoding="utf-8"))
    assert meta["n_done"] == 76 and meta["stopped"] is None
    capsys.readouterr()

    assert cli.main(["agree", "--suite", "A", "--judge", "fake-random", "--n-boot", "200"]) == 0
    assert "fake-random" in capsys.readouterr().out
    assert cli.main(["cost", "--suite", "A", "--judge", "fake-random"]) == 0
    assert "fake-random" in capsys.readouterr().out


def test_judge_run_limit_runs_only_the_first_cases(workdir: Path) -> None:
    assert cli.main(["judge", "run", "--suite", "A", "--judge", "fake-random", "--limit", "5"]) == 0
    path = workdir / "results" / "verdicts" / "A" / "fake-random.jsonl"
    assert len(list(read_jsonl(path))) == 5


def test_judge_run_rejects_a_judge_of_the_other_suite(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="suite A judge, not suite B"):
        cli.main(["judge", "run", "--suite", "B", "--judge", OLLAMA_A])


def test_judge_run_rejects_an_unknown_judge(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="unknown judge"):
        cli.main(["judge", "run", "--suite", "A", "--judge", "no-such-judge"])


def test_llm_judge_verdicts_are_read_back_by_agree_and_cost(
    workdir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A local LLM judge (free price) through the whole file pipeline, with a stand-in model."""
    provider = RecordingProvider(prompt_tokens=100, completion_tokens=20)
    use_provider(monkeypatch, provider)

    code = cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--allow-draft"])
    assert code == 0
    # Two suite A cases render to the same prompt, so the cache answers the second one:
    # every prompt reaches the model once, and every case still gets a verdict.
    assert len(set(provider.calls)) == len(provider.calls) >= 70
    n_calls = len(provider.calls)
    path = workdir / "results" / "verdicts" / "A" / f"{OLLAMA_A}.jsonl"
    verdicts = read_verdicts(path)
    assert len(verdicts) == 76 and all(v.label is True for v in verdicts)
    capsys.readouterr()

    assert cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A, "--n-boot", "200"]) == 0
    assert OLLAMA_A in capsys.readouterr().out
    assert cli.main(["cost", "--suite", "A", "--judge", OLLAMA_A]) == 0
    assert OLLAMA_A in capsys.readouterr().out

    # A second identical run is answered from the cache: no new provider call.
    assert cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--allow-draft"]) == 0
    assert len(provider.calls) == n_calls


def test_agree_without_recorded_verdicts_names_the_missing_file(workdir: Path) -> None:
    with pytest.raises(SystemExit, match="no verdicts at"):
        cli.main(["agree", "--suite", "A", "--judge", OLLAMA_A])


# ---------------------------------------------------------------------------
# 5. replay with an empty cache
# ---------------------------------------------------------------------------
def test_replay_with_an_empty_cache_fails_loudly_and_writes_nothing(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    # The cache miss is a ProviderError raised out of `main` (not turned into a verdict, and
    # not wrapped in SystemExit): the run stops before any verdict file is written.
    with pytest.raises(ProviderError, match="replay mode"):
        cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A, "--replay"])

    assert provider.calls == []
    # `run_judge` creates the suite directory before judging; no verdict or meta file follows.
    assert list((workdir / "results").rglob("*.jsonl")) == []
    assert list((workdir / "results").rglob("*.json")) == []


# ---------------------------------------------------------------------------
# 6. spend guard through the CLI
# ---------------------------------------------------------------------------
def test_hosted_judge_without_a_pinned_price_is_refused(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)
    # pricing.json is the committed one: the hosted price is null.
    with pytest.raises(SystemExit, match="Pin the price"):
        cli.main(hosted_args("--max-usd", "1", "--approve-usd", "1"))
    assert provider.calls == []


def test_hosted_judge_needs_max_usd(workdir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    provider = RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL)
    use_provider(monkeypatch, provider)
    with pytest.raises(SystemExit, match="--max-usd"):
        cli.main(hosted_args("--approve-usd", "10"))
    assert provider.calls == []


def test_hosted_judge_needs_an_approval_and_prints_the_estimate(
    workdir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    provider = RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL)
    use_provider(monkeypatch, provider)
    with pytest.raises(SystemExit) as exc:
        cli.main(hosted_args("--max-usd", "1"))
    assert re.search(r"worst-case estimate is \$\d+\.\d\d", str(exc.value))
    assert "worst-case cost for 76 cases" in capsys.readouterr().out
    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_hosted_judge_refuses_an_approval_below_the_estimate(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    provider = RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL)
    use_provider(monkeypatch, provider)
    with pytest.raises(SystemExit, match="below the worst-case estimate"):
        cli.main(hosted_args("--max-usd", "1", "--approve-usd", "0.01"))
    assert provider.calls == []
    assert not (workdir / "results").exists()


def test_hosted_judge_stops_at_a_tiny_cap_with_no_call(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    provider = RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL)
    use_provider(monkeypatch, provider)

    code = cli.main(hosted_args("--max-usd", "0.0001", "--approve-usd", "10"))

    assert code == 1
    assert provider.calls == []
    meta_path = workdir / "results" / "verdicts" / "A" / f"{HOSTED_A}.meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["stopped"] == "budget"
    assert meta["n_done"] == 0
    assert meta["stopped_at_case"]


def test_hosted_judge_stops_partway_and_never_spends_past_the_cap(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    # Each reply reports 1000 input + 256 output tokens: $0.00228 at the test price.
    provider = RecordingProvider(
        name="anthropic", model=HOSTED_JUDGE_MODEL, prompt_tokens=1000, completion_tokens=256
    )
    use_provider(monkeypatch, provider)
    cap = 0.02

    code = cli.main(hosted_args("--max-usd", str(cap), "--approve-usd", "10"))

    assert code == 1
    assert 0 < len(provider.calls) < 76
    assert len(provider.calls) * 0.00228 <= cap
    meta_path = workdir / "results" / "verdicts" / "A" / f"{HOSTED_A}.meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["stopped"] == "budget"
    assert meta["n_done"] == len(provider.calls)
    assert meta["max_usd"] == cap
    # The partial run is labelled partial, and no other judge produced any of its rows.
    verdicts = read_verdicts(meta_path.with_name(f"{HOSTED_A}.jsonl"))
    assert len(verdicts) == len(provider.calls)
    assert {v.judge_id for v in verdicts} == {HOSTED_A}


def test_hosted_judge_completes_when_cap_and_approval_cover_the_run(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_hosted_price(workdir, 1.0, 5.0)  # test-only price
    provider = RecordingProvider(name="anthropic", model=HOSTED_JUDGE_MODEL)
    use_provider(monkeypatch, provider)

    assert cli.main(hosted_args("--max-usd", "5", "--approve-usd", "5")) == 0

    assert len(provider.calls) >= 70  # identical prompts are answered by the cache
    meta_path = workdir / "results" / "verdicts" / "A" / f"{HOSTED_A}.meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["stopped"] is None and meta["n_done"] == 76


# ---------------------------------------------------------------------------
# 7. draft-rubric guard
# ---------------------------------------------------------------------------
def test_live_run_on_a_draft_rubric_is_refused_before_any_call(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = RecordingProvider()
    use_provider(monkeypatch, provider)

    # The guard raises DraftRubricError out of `main` (a traceback, not a clean SystemExit).
    with pytest.raises(DraftRubricError, match="is a draft"):
        cli.main(["judge", "run", "--suite", "A", "--judge", OLLAMA_A])

    assert provider.calls == []
    assert not (workdir / "results").exists()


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


# ---------------------------------------------------------------------------
# 9. worksheet
# ---------------------------------------------------------------------------
def test_worksheet_write_then_import_round_trip(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sheet = workdir / "labels" / "answer_sheet.md"
    labels = workdir / "labels" / "answer_labels.jsonl"

    assert cli.main(["worksheet"]) == 0
    assert sheet.exists()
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
    with pytest.raises(FileExistsError, match="already contains labels"):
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
