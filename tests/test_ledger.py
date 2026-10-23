"""Pricing, cost arithmetic, approval, the spend guard and the ledger summary. Offline only."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.cache import JsonCache
from evalh.ledger import (
    ApprovalRequired,
    BudgetedProvider,
    BudgetExceeded,
    Price,
    UnpricedModel,
    approve,
    cost_usd,
    load_pricing,
    price_for,
    round_up_to_cent,
    summarise,
    worst_case_usd,
)
from evalh.models import Verdict
from evalh.providers import CachedProvider, LLMResponse, ProviderError

PRICING_JSON = Path(__file__).resolve().parents[1] / "pricing.json"

# Round numbers so every expected value below can be checked by hand.
PRICE = Price(
    input_usd_per_mtok=10.0, output_usd_per_mtok=30.0, source="test fixture", pinned_on=None
)


@dataclass
class FakeInner:
    """A provider that always reports the same usage and counts how often it is called."""

    prompt_tokens: int = 20
    completion_tokens: int = 10
    calls: list[str] = field(default_factory=list)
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
        return LLMResponse(
            text="ok",
            model=self.model,
            provider=self.name,
            latency_s=0.1,
            prompt_tokens=self.prompt_tokens,
            completion_tokens=self.completion_tokens,
        )


# ---------------------------------------------------------------------------
# Pricing
# ---------------------------------------------------------------------------
def test_repo_pricing_file_pins_nothing_it_was_not_given() -> None:
    pricing = load_pricing(PRICING_JSON)
    local = price_for("ollama", "qwen2.5:7b-instruct-q3_K_M", pricing)
    assert local.is_free
    assert price_for("ollama", "llama3.2:3b", pricing).is_free
    hosted = pricing["anthropic:claude-haiku-4-5"]
    assert hosted.input_usd_per_mtok is None and hosted.output_usd_per_mtok is None
    assert hosted.pinned_on is None
    assert hosted.source.startswith("TODO-OWNER")


def test_null_price_is_unpriced() -> None:
    pricing = load_pricing(PRICING_JSON)
    with pytest.raises(UnpricedModel, match="no pinned price"):
        price_for("anthropic", "claude-haiku-4-5", pricing)


def test_missing_entry_is_unpriced() -> None:
    with pytest.raises(UnpricedModel, match="no entry"):
        price_for("openrouter", "some/model", {})


def test_half_pinned_price_is_unpriced() -> None:
    half = {"p:m": Price(input_usd_per_mtok=1.0, output_usd_per_mtok=None)}
    with pytest.raises(UnpricedModel):
        price_for("p", "m", half)


def test_cost_with_unpinned_price_raises() -> None:
    with pytest.raises(UnpricedModel):
        cost_usd(10, 10, Price(None, None))


# ---------------------------------------------------------------------------
# Estimate arithmetic
# ---------------------------------------------------------------------------
def test_cost_usd_hand_computed() -> None:
    # 1,000 in at $10/Mtok = $0.01; 500 out at $30/Mtok = $0.015.
    assert cost_usd(1_000, 500, PRICE) == pytest.approx(0.025)
    assert cost_usd(0, 0, PRICE) == 0.0


def test_worst_case_hand_computed() -> None:
    # Pair 1: 2 + 3 = 5 chars; pair 2: 1 + 0 = 1 char. 6 input tokens bound in total.
    # Input 6 x $10/Mtok = 6e-5; output 2 calls x 100 max_tokens x $30/Mtok = 6e-3.
    pairs = [("ab", "cde"), ("x", "")]
    assert worst_case_usd(pairs, 100, PRICE) == pytest.approx(6e-5 + 6e-3)


def test_worst_case_bounds_a_realistic_call() -> None:
    prompt = "word " * 200  # 1,000 characters, roughly 250 tokens
    realistic = cost_usd(250, 40, PRICE)
    assert worst_case_usd([("", prompt)], 40, PRICE) >= realistic


def test_worst_case_of_a_free_model_is_zero() -> None:
    assert worst_case_usd([("s", "p")] * 10, 512, Price(0.0, 0.0, "local")) == 0.0


def test_round_up_to_cent() -> None:
    assert round_up_to_cent(0.0123) == 0.02
    assert round_up_to_cent(0.01) == 0.01
    assert round_up_to_cent(1.001) == 1.01


# ---------------------------------------------------------------------------
# Approval
# ---------------------------------------------------------------------------
def test_refuses_without_approval_and_names_the_estimate() -> None:
    with pytest.raises(ApprovalRequired, match=r"\$0\.02"):
        approve(0.0123, None)


def test_refuses_a_too_low_approval() -> None:
    with pytest.raises(ApprovalRequired, match=r"\$0\.01 is below.*\$0\.02"):
        approve(0.0123, 0.01)


def test_accepts_the_printed_estimate_and_anything_above() -> None:
    assert approve(0.0123, 0.02) == 0.02
    assert approve(0.0123, 0.05) == 0.02


def test_free_models_need_no_approval() -> None:
    assert approve(0.0, None) == 0.0
    free = Price(0.0, 0.0, "local")
    assert approve(worst_case_usd([("s", "p")], 512, free), None) == 0.0


# ---------------------------------------------------------------------------
# Spend guard
# ---------------------------------------------------------------------------
# One call: prompt of 100 chars, max_tokens 50 -> worst case (100*10 + 50*30)/1e6 = 0.0025.
# Fixed usage 20 in / 10 out -> actual (20*10 + 10*30)/1e6 = 0.0005 per call.
PROMPT = "a" * 100


def test_guard_charges_actual_usage_not_the_worst_case() -> None:
    inner = FakeInner()
    provider = BudgetedProvider(inner, PRICE, max_usd=1.0, max_tokens_per_call=50)
    provider.complete(PROMPT, max_tokens=50)
    assert provider.spent_usd == pytest.approx(0.0005)


def test_guard_stops_before_the_call_that_would_cross_the_cap() -> None:
    inner = FakeInner()
    # Call k is allowed while 0.0005*k + 0.0025 <= 0.0059, i.e. k <= 6: seven calls, then stop.
    provider = BudgetedProvider(inner, PRICE, max_usd=0.0059, max_tokens_per_call=50)
    for i in range(7):
        provider.complete(f"{PROMPT}{i}"[:100], max_tokens=50)
    assert len(inner.calls) == 7
    with pytest.raises(BudgetExceeded, match="cap"):
        provider.complete(PROMPT, max_tokens=50)
    assert len(inner.calls) == 7  # the refused call never reached the provider
    assert provider.spent_usd == pytest.approx(7 * 0.0005)
    assert provider.spent_usd <= 0.0059


def test_budget_exceeded_is_not_a_provider_error() -> None:
    assert issubclass(BudgetExceeded, RuntimeError)
    assert not issubclass(BudgetExceeded, ProviderError)


def test_guard_refuses_a_call_above_the_per_call_ceiling() -> None:
    inner = FakeInner()
    provider = BudgetedProvider(inner, PRICE, max_usd=1.0, max_tokens_per_call=50)
    with pytest.raises(BudgetExceeded, match="ceiling"):
        provider.complete(PROMPT, max_tokens=51)
    assert inner.calls == []


def test_reply_without_usage_is_charged_its_worst_case() -> None:
    inner = FakeInner(prompt_tokens=0, completion_tokens=0)
    provider = BudgetedProvider(inner, PRICE, max_usd=1.0, max_tokens_per_call=50)
    provider.complete(PROMPT, max_tokens=50)
    assert provider.spent_usd == pytest.approx(0.0025)


def test_guard_needs_a_pinned_price() -> None:
    with pytest.raises(UnpricedModel):
        BudgetedProvider(FakeInner(), Price(None, None), max_usd=1.0, max_tokens_per_call=50)


def test_no_fallback_after_the_cap() -> None:
    primary, other = FakeInner(), FakeInner(name="other", model="other-model")
    provider = BudgetedProvider(primary, PRICE, max_usd=0.0029, max_tokens_per_call=50)
    provider.complete(PROMPT, max_tokens=50)  # 0 + 0.0025 <= 0.0029, spends 0.0005
    with pytest.raises(BudgetExceeded):
        provider.complete(PROMPT, max_tokens=50)  # 0.0005 + 0.0025 > 0.0029
    assert len(primary.calls) == 1
    assert other.calls == []
    assert provider.model == "fake-model"  # still the same model, never swapped


def test_cache_hit_costs_nothing_and_never_reaches_the_guard(tmp_path: Path) -> None:
    inner = FakeInner()
    guard = BudgetedProvider(inner, PRICE, max_usd=0.0029, max_tokens_per_call=50)
    stack = CachedProvider(guard, JsonCache(tmp_path / "cache"))

    first = stack.complete(PROMPT, max_tokens=50)
    assert not first.cached
    spent_after_first = guard.spent_usd
    assert spent_after_first == pytest.approx(0.0005)

    # The guard would now refuse any new call (0.0005 + 0.0025 > 0.0029), but a repeat is a hit.
    again = stack.complete(PROMPT, max_tokens=50)
    assert again.cached
    assert guard.spent_usd == spent_after_first
    assert len(inner.calls) == 1

    with pytest.raises(BudgetExceeded):
        stack.complete("b" * 100, max_tokens=50)
    assert len(inner.calls) == 1


# ---------------------------------------------------------------------------
# Ledger summary
# ---------------------------------------------------------------------------
def _verdicts() -> list[Verdict]:
    return [
        Verdict("c1", "j", True, prompt_tokens=100, completion_tokens=20, latency_s=1.0),
        Verdict("c2", "j", False, prompt_tokens=200, completion_tokens=40, latency_s=3.0),
        Verdict(
            "c3", "j", True, prompt_tokens=100, completion_tokens=20, latency_s=0.5, cached=True
        ),
        Verdict("c4", "j", None, latency_s=2.0, error="provider down"),
    ]


def test_summary_numbers_on_a_hand_made_list() -> None:
    s = summarise(_verdicts(), PRICE)
    assert s["n_calls"] == 4
    assert s["n_cached"] == 1
    assert s["prompt_tokens"] == 400
    assert s["completion_tokens"] == 80
    # Latency covers the three non-cached verdicts only: [1.0, 3.0, 2.0].
    assert s["latency_n"] == 3
    assert s["latency_s"]["total"] == pytest.approx(6.0)
    assert s["latency_s"]["mean"] == pytest.approx(2.0)
    assert s["latency_s"]["p50"] == pytest.approx(2.0)
    assert s["latency_s"]["p95"] == pytest.approx(2.9)  # linear interpolation between 2.0 and 3.0
    # (400 x 10 + 80 x 30) / 1e6 = 0.0064 for all tokens, over 4 verdicts -> 0.16 per 100.
    assert s["cost_usd"] == pytest.approx(0.0064)
    assert s["cost_per_100_cases"] == pytest.approx(0.16)
    # Non-cached only: (300 x 10 + 60 x 30) / 1e6 = 0.0048.
    assert s["cost_usd_new_calls"] == pytest.approx(0.0048)


def test_summary_without_a_price_has_no_cost() -> None:
    s = summarise(_verdicts(), None)
    assert s["cost_usd"] is None and s["cost_per_100_cases"] is None
    assert s["prompt_tokens"] == 400


def test_summary_of_a_free_model_costs_zero() -> None:
    s = summarise(_verdicts(), Price(0.0, 0.0, "local"))
    assert s["cost_usd"] == 0.0 and s["cost_per_100_cases"] == 0.0


def test_summary_of_nothing() -> None:
    s = summarise([], PRICE)
    assert s["n_calls"] == 0
    assert s["latency_s"] == {"total": 0.0, "mean": None, "p50": None, "p95": None}
    assert s["cost_per_100_cases"] is None
