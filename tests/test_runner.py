"""The runner: files written, budget stop recorded, no fallback. Offline only."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.cache import JsonCache
from evalh.ledger import BudgetedProvider, Price
from evalh.models import Case, Verdict, read_verdicts
from evalh.providers import CachedProvider, LLMProvider, LLMResponse, ProviderError
from evalh.runner import run_judge, safe_name

PRICE = Price(10.0, 30.0, "test fixture")
PROMPT = "a" * 100  # worst case per call at max_tokens=50: 0.0025; actual (20 in, 10 out): 0.0005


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

    A `ProviderError` becomes a ``label=None`` verdict; anything else (including the budget
    stop) is not caught.
    """

    provider: LLMProvider
    judge_id: str = "fake:judge"

    def judge(self, case: Case) -> Verdict:
        prompt = case.input["text"]
        try:
            reply = self.provider.complete(prompt, max_tokens=50)
        except ProviderError as exc:
            return Verdict(case.case_id, self.judge_id, None, error=str(exc))
        return Verdict(
            case.case_id,
            self.judge_id,
            reply.text == "yes",
            raw=reply.text,
            prompt_tokens=reply.prompt_tokens,
            completion_tokens=reply.completion_tokens,
            latency_s=reply.latency_s,
            cached=reply.cached,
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


def test_provider_error_is_a_verdict_not_a_stop(tmp_path: Path) -> None:
    cases = _cases(3)
    inner = FakeInner(fail_on={cases[1].input["text"]})
    judge = ProviderJudge(BudgetedProvider(inner, PRICE, 1.0, 50))

    result = run_judge(judge, cases, out_dir=tmp_path, suite="A")

    assert result.stopped is None and len(result.verdicts) == 3
    assert result.verdicts[1].label is None and "boom" in result.verdicts[1].error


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
