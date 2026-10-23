"""The runner: files written, budget stop recorded, no fallback. Offline only."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.cache import JsonCache
from evalh.judges import JUDGE_SPECS, RubricJudge
from evalh.ledger import BudgetedProvider, Price
from evalh.models import Case, Verdict, read_verdicts
from evalh.providers import CachedProvider, LLMProvider, LLMResponse, ProviderError
from evalh.runner import (
    git_state,
    is_complete,
    load_run_meta,
    run_judge,
    run_paths,
    safe_name,
)

PRICE = Price(10.0, 30.0, "test fixture")
# 36 bytes + the 64-token overhead = a 100-token input bound, so the worst case per call at
# max_tokens=50 is 0.0025; the reported usage (20 in, 10 out) costs 0.0005.
PROMPT = "a" * 36


@dataclass
class FakeInner:
    calls: list[str] = field(default_factory=list)
    fail_on: set[str] = field(default_factory=set)
    name: str = "fake"
    model: str = "fake-model"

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
        if prompt in self.fail_on:
            raise ProviderError("boom")
        return LLMResponse(
            text="yes",
            model=self.model,
            provider=self.name,
            latency_s=0.1,
            prompt_tokens=20,
            completion_tokens=10,
        )


@dataclass
class ProviderJudge:
    """Asks its provider one question per case, as the real rubric judge does.

    Like the real rubric judge it catches nothing: a `ProviderError` or the budget stop ends the
    run, and is never scored as a verdict.
    """

    provider: LLMProvider
    judge_id: str = "fake:judge"

    def judge(self, case: Case) -> Verdict:
        prompt = case.input["text"]
        reply = self.provider.complete(prompt, max_tokens=50)
        return Verdict(
            case.case_id,
            self.judge_id,
            reply.text == "yes",
            raw=reply.text,
            prompt_tokens=reply.prompt_tokens,
            completion_tokens=reply.completion_tokens,
            latency_s=reply.latency_s,
            cached=reply.cached,
            model=reply.model,
        )


def _cases(n: int, suite: str = "A") -> list[Case]:
    # Distinct prompts of equal length, so every call has the same worst case.
    return [
        Case(f"c{i:02d}", suite, {"text": f"{i:02d}" + PROMPT[2:]}, human_label=True)
        for i in range(n)
    ]


def test_full_run_writes_verdicts_and_meta(tmp_path: Path) -> None:
    inner = FakeInner()
    judge = ProviderJudge(BudgetedProvider(inner, PRICE, 1.0, 50))
    progress: list[tuple[int, int]] = []

    result = run_judge(
        judge,
        _cases(5),
        out_dir=tmp_path,
        suite="A",
        max_usd=1.0,
        price=PRICE,
        on_progress=lambda done, total, _v: progress.append((done, total)),
    )

    assert result.stopped is None and result.stopped_at_case is None
    assert progress == [(i, 5) for i in range(1, 6)]
    assert result.verdicts_path == tmp_path / "A" / "fake_judge.jsonl"
    assert [v.case_id for v in read_verdicts(result.verdicts_path)] == [
        f"c{i:02d}" for i in range(5)
    ]

    meta = json.loads(result.meta_path.read_text(encoding="utf-8"))
    assert meta["judge_id"] == "fake:judge"
    assert meta["suite"] == "A"
    assert meta["n_cases"] == 5 and meta["n_done"] == 5
    assert meta["stopped"] is None and meta["stopped_at_case"] is None
    assert meta["max_usd"] == 1.0
    assert meta["ledger"]["n_calls"] == 5
    assert meta["ledger"]["cost_usd"] == pytest.approx(5 * 0.0005)
    assert meta["started"].endswith("+00:00") and meta["finished"].endswith("+00:00")
    assert not list((tmp_path / "A").glob("*.tmp"))
    assert meta["complete"] is True and meta["tag"] == ""
    assert meta["stop_message"] == "" and meta["models"] == ["fake-model"]
    assert is_complete(meta)


def test_budget_stop_keeps_partial_verdicts_and_records_it(tmp_path: Path) -> None:
    inner = FakeInner()
    # Seven calls fit under this cap (see test_ledger); the eighth would cross it.
    judge = ProviderJudge(BudgetedProvider(inner, PRICE, 0.0059, 50))

    result = run_judge(judge, _cases(10), out_dir=tmp_path, suite="A", max_usd=0.0059, price=PRICE)

    assert result.stopped == "budget"
    assert result.stopped_at_case == "c07"
    assert len(result.verdicts) == 7
    assert len(inner.calls) == 7  # the refused call was never sent

    on_disk = read_verdicts(result.verdicts_path)
    assert [v.case_id for v in on_disk] == [f"c{i:02d}" for i in range(7)]
    meta = json.loads(result.meta_path.read_text(encoding="utf-8"))
    assert meta["stopped"] == "budget"
    assert meta["stopped_at_case"] == "c07"
    assert meta["n_cases"] == 10 and meta["n_done"] == 7
    assert meta["ledger"]["cost_usd"] <= 0.0059


def test_budget_stop_does_not_fall_back_to_another_judge(tmp_path: Path) -> None:
    primary, other = FakeInner(), FakeInner(name="other", model="other-model")
    judge = ProviderJudge(BudgetedProvider(primary, PRICE, 0.0029, 50))
    spare = ProviderJudge(BudgetedProvider(other, PRICE, 1.0, 50), judge_id="fake:spare")

    result = run_judge(judge, _cases(4), out_dir=tmp_path, suite="A", max_usd=0.0029)

    assert result.stopped == "budget" and len(result.verdicts) == 1
    assert other.calls == []  # nothing else was asked
    assert {p.name for p in (tmp_path / "A").iterdir()} == {
        "fake_judge.jsonl",
        "fake_judge.meta.json",
    }
    assert spare.judge_id not in {v.judge_id for v in result.verdicts}


def test_provider_error_stops_the_run_and_is_never_a_verdict(tmp_path: Path) -> None:
    cases = _cases(4)
    inner = FakeInner(fail_on={cases[2].input["text"]})
    judge = ProviderJudge(BudgetedProvider(inner, PRICE, 1.0, 50))

    result = run_judge(judge, cases, out_dir=tmp_path, suite="A")

    assert result.stopped == "provider_error" and result.stopped_at_case == "c02"
    assert "boom" in result.stop_message and result.complete is False
    assert [v.case_id for v in result.verdicts] == ["c00", "c01"]
    assert all(v.label is not None for v in result.verdicts)  # no scored outage
    assert len(inner.calls) == 3  # c03 was never asked: the run ended

    on_disk = read_verdicts(result.verdicts_path)
    assert [v.case_id for v in on_disk] == ["c00", "c01"]
    meta = json.loads(result.meta_path.read_text(encoding="utf-8"))
    assert meta["stopped"] == "provider_error" and "boom" in meta["stop_message"]
    assert meta["complete"] is False and meta["n_done"] == 2 and meta["n_cases"] == 4
    assert not is_complete(meta)


def test_a_replay_miss_propagates_and_writes_nothing(tmp_path: Path) -> None:
    cache = JsonCache(tmp_path / "cache", offline=True)
    judge = ProviderJudge(CachedProvider(FakeInner(), cache, offline=True))
    with pytest.raises(ProviderError, match="replay mode"):
        run_judge(judge, _cases(2), out_dir=tmp_path / "out", suite="A")
    assert list((tmp_path / "out").rglob("*")) == []


def test_runner_backstop_stops_on_reported_usage(tmp_path: Path) -> None:
    # No guard in the stack: the runner alone must stop once reported usage passes the cap.
    judge = ProviderJudge(FakeInner())
    result = run_judge(judge, _cases(10), out_dir=tmp_path, suite="A", max_usd=0.0012, price=PRICE)
    assert result.stopped == "budget"
    assert len(result.verdicts) == 3  # 3 x 0.0005 = 0.0015 first exceeds 0.0012
    assert result.stopped_at_case == "c03"


def test_cached_rerun_costs_nothing_and_is_not_stopped(tmp_path: Path) -> None:
    cache = JsonCache(tmp_path / "cache")
    inner = FakeInner()

    def make() -> ProviderJudge:
        guard = BudgetedProvider(inner, PRICE, 0.0059, 50)
        return ProviderJudge(CachedProvider(guard, cache))

    first = run_judge(make(), _cases(7), out_dir=tmp_path / "r1", suite="A", price=PRICE)
    assert first.summary["n_cached"] == 0 and len(inner.calls) == 7

    # A fresh guard with the same cap: every call is a cache hit, so none is ever checked.
    second = run_judge(make(), _cases(7), out_dir=tmp_path / "r2", suite="A", price=PRICE)
    assert second.stopped is None
    assert second.summary["n_cached"] == 7
    assert len(inner.calls) == 7
    assert second.summary["cost_usd_new_calls"] == 0.0
    assert second.summary["cost_usd"] == pytest.approx(first.summary["cost_usd"])


def test_cases_from_another_suite_are_rejected(tmp_path: Path) -> None:
    judge = ProviderJudge(FakeInner())
    with pytest.raises(ValueError, match="suite"):
        run_judge(judge, _cases(2, suite="B"), out_dir=tmp_path, suite="A")
    assert not list(tmp_path.rglob("*.jsonl"))


def test_safe_name_is_valid_on_windows() -> None:
    assert safe_name("ollama:qwen2.5:7b-instruct-q3_K_M") == "ollama_qwen2.5_7b-instruct-q3_K_M"
    assert safe_name(":::") == "judge"


# ---------------------------------------------------------------------------
# Tags, completeness and not overwriting a full run
# ---------------------------------------------------------------------------
def test_a_tagged_run_goes_to_its_own_files(tmp_path: Path) -> None:
    full = run_judge(ProviderJudge(FakeInner()), _cases(4), out_dir=tmp_path, suite="A")
    smoke = run_judge(
        ProviderJudge(FakeInner()), _cases(2), out_dir=tmp_path, suite="A", tag="smoke"
    )

    assert smoke.verdicts_path == tmp_path / "A" / "fake_judge.smoke.jsonl"
    assert smoke.meta_path == tmp_path / "A" / "fake_judge.smoke.meta.json"
    assert full.verdicts_path == tmp_path / "A" / "fake_judge.jsonl"
    assert len(read_verdicts(full.verdicts_path)) == 4  # untouched
    assert load_run_meta(full.meta_path)["n_done"] == 4
    assert load_run_meta(smoke.verdicts_path)["tag"] == "smoke"  # via the verdicts path too
    assert run_paths(tmp_path, "A", "fake:judge", "smoke") == (
        smoke.verdicts_path,
        smoke.meta_path,
    )


@pytest.mark.parametrize("bad", ["a.b", "a/b", "", "a b", "..", "x:y"])
def test_bad_tags_are_rejected(tmp_path: Path, bad: str) -> None:
    with pytest.raises(ValueError, match="tag"):
        run_paths(tmp_path, "A", "j", bad)


def test_complete_means_every_case_of_the_full_suite(tmp_path: Path) -> None:
    whole = run_judge(
        ProviderJudge(FakeInner()), _cases(4), out_dir=tmp_path / "a", suite="A", expected_n=4
    )
    assert whole.complete and whole.meta["n_cases_expected"] == 4

    # A --limit run that forgot its tag is still not "complete": it did not cover the suite.
    limited = run_judge(
        ProviderJudge(FakeInner()), _cases(2), out_dir=tmp_path / "b", suite="A", expected_n=4
    )
    assert limited.complete is False and not is_complete(limited.meta)
    assert limited.meta["stopped"] is None and limited.meta["n_done"] == limited.meta["n_cases"]


def test_is_complete_and_load_run_meta_helpers(tmp_path: Path) -> None:
    assert load_run_meta(tmp_path / "missing.meta.json") is None
    assert load_run_meta(tmp_path / "missing.jsonl") is None
    assert is_complete(None) is False and is_complete({}) is False
    assert is_complete({"complete": True}) and not is_complete({"complete": False})
    # A meta file written before the flag existed.
    assert is_complete({"n_cases": 3, "n_done": 3, "stopped": None})
    assert not is_complete({"n_cases": 3, "n_done": 3, "stopped": "budget"})
    assert not is_complete({"n_cases": 3, "n_done": 2, "stopped": None})


def test_an_incomplete_run_never_replaces_a_complete_one(tmp_path: Path) -> None:
    cases = _cases(4)
    full = run_judge(ProviderJudge(FakeInner()), cases, out_dir=tmp_path, suite="A")
    before = full.verdicts_path.read_text(encoding="utf-8")
    meta_before = full.meta_path.read_text(encoding="utf-8")

    broken = ProviderJudge(FakeInner(fail_on={cases[1].input["text"]}))
    result = run_judge(broken, cases, out_dir=tmp_path, suite="A")

    assert result.stopped == "provider_error"
    assert result.verdicts_path == tmp_path / "A" / "fake_judge.partial.jsonl"
    assert result.meta["written_beside_complete_run"] is True
    assert full.verdicts_path.read_text(encoding="utf-8") == before  # the full run survives
    assert full.meta_path.read_text(encoding="utf-8") == meta_before
    assert len(read_verdicts(result.verdicts_path)) == 1


def test_a_complete_rerun_does_replace_a_complete_run_and_a_partial_one(tmp_path: Path) -> None:
    cases = _cases(3)
    broken = ProviderJudge(FakeInner(fail_on={cases[1].input["text"]}))
    partial = run_judge(broken, cases, out_dir=tmp_path, suite="A")
    assert partial.verdicts_path.name == "fake_judge.jsonl"  # nothing complete to protect

    first = run_judge(ProviderJudge(FakeInner()), cases, out_dir=tmp_path, suite="A")
    second = run_judge(ProviderJudge(FakeInner()), cases, out_dir=tmp_path, suite="A")
    assert first.verdicts_path == second.verdicts_path
    assert len(read_verdicts(second.verdicts_path)) == 3
    assert load_run_meta(second.meta_path)["written_beside_complete_run"] is False


# ---------------------------------------------------------------------------
# Provenance in the meta file
# ---------------------------------------------------------------------------
def test_meta_records_rubric_hash_and_answering_models(tmp_path: Path) -> None:
    spec = JUDGE_SPECS["A-v1-qwen7b"]
    provider = _ScriptedReply()
    judge = RubricJudge(spec, provider)
    case = Case(
        "a1",
        "A",
        {"section": "s", "setting": "threads", "heading_path": "H"},
        human_label=True,
    )
    result = run_judge(judge, [case], out_dir=tmp_path, suite="A")
    meta = result.meta
    assert meta["rubric_sha256"] == judge.rubric.sha256
    assert meta["models"] == ["qwen2.5:7b-instruct-q3_K_M-dated"]  # what answered
    assert meta["configured_model"] == "qwen2.5:7b-instruct-q3_K_M"
    verdict = result.verdicts[0]
    assert verdict.rubric_sha256 == judge.rubric.sha256
    assert verdict.model == meta["models"][0]


@dataclass
class _ScriptedReply:
    name: str = "ollama"
    model: str = "qwen2.5:7b-instruct-q3_K_M"

    def complete(self, prompt: str, **kwargs) -> LLMResponse:
        return LLMResponse(
            text='{"verdict": "pass", "reason": "ok"}',
            model="qwen2.5:7b-instruct-q3_K_M-dated",
            provider="ollama",
            prompt_tokens=100,
            completion_tokens=10,
        )


def test_meta_records_git_commit_and_dirty_flag(tmp_path: Path) -> None:
    result = run_judge(ProviderJudge(FakeInner()), _cases(1), out_dir=tmp_path, suite="A")
    assert "git_commit" in result.meta and "git_dirty" in result.meta


def test_git_state_without_git_is_unknown_not_clean(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", "")
    assert git_state(tmp_path) == ("", None)


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_git_state_in_a_scratch_repository(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=repo,
            check=True,
            capture_output=True,
        )

    git("init", "-q")
    (repo / "a.txt").write_text("one\n", encoding="utf-8")
    git("add", "a.txt")
    git("commit", "-q", "-m", "first")
    sha, dirty = git_state(repo)
    assert len(sha) == 40 and dirty is False

    (repo / "results").mkdir()
    (repo / "results" / "out.jsonl").write_text("{}\n", encoding="utf-8")
    assert git_state(repo) == (sha, False)  # run outputs do not make the tree dirty

    (repo / "a.txt").write_text("two\n", encoding="utf-8")
    assert git_state(repo) == (sha, True)

    result = run_judge(
        ProviderJudge(FakeInner()), _cases(1), out_dir=tmp_path / "o", suite="A", repo_dir=repo
    )
    assert result.meta["git_commit"] == sha and result.meta["git_dirty"] is True
