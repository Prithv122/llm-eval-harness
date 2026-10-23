"""Pricing, cost arithmetic, approval, the spend guard and the ledger summary. Offline only."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.cache import JsonCache
from evalh.ledger import (
    INPUT_OVERHEAD_TOKENS,
    ApprovalRequired,
    BudgetedProvider,
    BudgetExceeded,
    CapNotSet,
    Experiment,
    Price,
    SpendGuard,
    SpendLog,
    SpendLogError,
    UnpricedModel,
    approve,
    call_worst_case_usd,
    cost_usd,
    experiment_cap,
    input_token_bound,
    load_experiment,
    load_pricing,
    price_for,
    remaining_usd,
    round_up_to_cent,
    summarise,
    total_spent,
    worst_case_usd,
)
from evalh.models import Verdict
from evalh.providers import CachedProvider, LLMResponse, ProviderError

PRICING_JSON = Path(__file__).resolve().parents[1] / "pricing.json"
EXPERIMENT_JSON = Path(__file__).resolve().parents[1] / "experiment.json"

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
    # Pair 1: 2 + 3 = 5 bytes; pair 2: 1 + 0 = 1 byte; each call adds the fixed 64-token overhead.
    # Input (6 + 2 x 64) = 134 tokens x $10/Mtok = 1.34e-3; output 2 x 100 x $30/Mtok = 6e-3.
    assert INPUT_OVERHEAD_TOKENS == 64
    pairs = [("ab", "cde"), ("x", "")]
    assert worst_case_usd(pairs, 100, PRICE) == pytest.approx(1.34e-3 + 6e-3)


def test_input_bound_counts_utf8_bytes_not_characters() -> None:
    # An accented letter is one character but two bytes (and may be several tokens).
    assert input_token_bound("", "\u00e9" * 100) == 200 + INPUT_OVERHEAD_TOKENS
    assert input_token_bound("", "e" * 100) == 100 + INPUT_OVERHEAD_TOKENS
    # CJK is three bytes per character; the old "tokens <= characters" bound was too low here.
    text = "\u6f22" * 50
    assert len(text) == 50 and input_token_bound("", text) == 150 + INPUT_OVERHEAD_TOKENS
    assert call_worst_case_usd("", text, 0, PRICE) == pytest.approx(214 * 10 / 1e6)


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


def test_accepts_exactly_the_printed_estimate() -> None:
    assert approve(0.0123, 0.02) == 0.02
    assert approve(0.02, 0.02) == 0.02


def test_refuses_an_approval_above_the_printed_estimate() -> None:
    # A blank cheque is not an approval of this run.
    with pytest.raises(ApprovalRequired, match=r"\$0\.05 is above.*\$0\.02"):
        approve(0.0123, 0.05)
    with pytest.raises(ApprovalRequired, match="above"):
        approve(0.0123, 999)
    with pytest.raises(ApprovalRequired, match="above"):
        approve(0.0123, 0.03)


def test_free_models_need_no_approval() -> None:
    assert approve(0.0, None) == 0.0
    free = Price(0.0, 0.0, "local")
    assert approve(worst_case_usd([("s", "p")], 512, free), None) == 0.0


# ---------------------------------------------------------------------------
# Spend guard
# ---------------------------------------------------------------------------
# One call: input bound 100 tokens, max_tokens 50 -> worst case (100*10 + 50*30)/1e6 = 0.0025.
# Fixed usage 20 in / 10 out -> actual (20*10 + 10*30)/1e6 = 0.0005 per call.
# The prompt is 36 bytes, so with the 64-token overhead the input bound is exactly 100 tokens.
PROMPT = "a" * 36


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
        provider.complete(f"{i}" + PROMPT[1:], max_tokens=50)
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
        stack.complete("b" * 36, max_tokens=50)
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


# ---------------------------------------------------------------------------
# Experiment-wide cap: the spend log and already-spent
# ---------------------------------------------------------------------------
WORST = 0.0025  # one PROMPT call at max_tokens=50
ACTUAL = 0.0005  # FakeInner's reported usage, 20 in / 10 out


def read_log(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_every_live_call_is_logged_as_it_is_charged(tmp_path: Path) -> None:
    log = SpendLog(tmp_path / "results" / "spend.jsonl")  # the directory does not exist yet
    provider = BudgetedProvider(
        FakeInner(),
        PRICE,
        1.0,
        50,
        spend_log=log,
        judge_id="A-v1-haiku",
        suite="A",
        tag="smoke",
    )
    provider.complete(PROMPT, max_tokens=50)
    provider.complete(PROMPT + "x", max_tokens=50)

    rows = read_log(log.path)
    assert len(rows) == 2
    row = rows[0]
    assert (row["judge_id"], row["suite"], row["tag"], row["model"]) == (
        "A-v1-haiku",
        "A",
        "smoke",
        "fake-model",
    )
    assert row["n_calls"] == 1
    assert row["cost_usd"] == pytest.approx(ACTUAL)
    assert row["worst_case_usd"] == pytest.approx(WORST)
    assert row["basis"] == "usage"
    assert row["timestamp"].endswith("+00:00")
    assert log.total() == total_spent(log.path) == pytest.approx(2 * ACTUAL)


def test_cached_replays_write_no_spend_rows(tmp_path: Path) -> None:
    log = SpendLog(tmp_path / "spend.jsonl")
    guard = BudgetedProvider(FakeInner(), PRICE, 1.0, 50, spend_log=log)
    stack = CachedProvider(guard, JsonCache(tmp_path / "cache"))
    stack.complete(PROMPT, max_tokens=50)
    stack.complete(PROMPT, max_tokens=50)  # a hit
    assert len(read_log(log.path)) == 1


def test_a_refused_call_is_free_and_not_logged(tmp_path: Path) -> None:
    log = SpendLog(tmp_path / "spend.jsonl")
    provider = BudgetedProvider(FakeInner(), PRICE, 0.001, 50, spend_log=log)
    with pytest.raises(BudgetExceeded):
        provider.complete(PROMPT, max_tokens=50)
    assert not log.path.exists() and provider.spent_usd == 0.0


def test_the_cap_is_experiment_wide_across_runs(tmp_path: Path) -> None:
    log = SpendLog(tmp_path / "spend.jsonl")
    cap = 0.0059  # room for seven calls in total: the k-th needs ACTUAL * (k - 1) + WORST <= cap

    first = BudgetedProvider(FakeInner(), PRICE, cap, 50, spend_log=log, judge_id="run-1")
    for i in range(4):
        first.complete(f"{i}" + PROMPT[1:], max_tokens=50)
    assert total_spent(log.path) == pytest.approx(4 * ACTUAL)

    # A second run starts from what the log already holds: only three more calls fit.
    inner = FakeInner()
    second = BudgetedProvider(
        inner,
        PRICE,
        cap,
        50,
        already_spent_usd=total_spent(log.path),
        spend_log=log,
        judge_id="run-2",
    )
    assert second.guard.allowance_usd == pytest.approx(cap - 4 * ACTUAL)
    second.complete("p" + PROMPT[1:], max_tokens=50)
    second.complete("q" + PROMPT[1:], max_tokens=50)
    second.complete("s" + PROMPT[1:], max_tokens=50)
    with pytest.raises(BudgetExceeded, match="experiment cap"):
        second.complete("r" + PROMPT[1:], max_tokens=50)
    assert len(inner.calls) == 3
    assert total_spent(log.path) == pytest.approx(7 * ACTUAL)
    assert second.spent_usd == pytest.approx(7 * ACTUAL)
    assert second.guard.run_spent_usd == pytest.approx(3 * ACTUAL)
    assert remaining_usd(cap, log.path) == pytest.approx(cap - 7 * ACTUAL)


def test_an_exhausted_experiment_allows_no_call() -> None:
    inner = FakeInner()
    provider = BudgetedProvider(inner, PRICE, 0.01, 50, already_spent_usd=0.0099)
    with pytest.raises(BudgetExceeded):
        provider.complete(PROMPT, max_tokens=50)
    assert inner.calls == []
    assert provider.guard.allowance_usd == pytest.approx(0.0001)


def test_a_tighter_run_cap_applies_inside_the_experiment_cap() -> None:
    inner = FakeInner()
    guard = SpendGuard(PRICE, 1.0, 50, already_spent_usd=0.5, run_max_usd=0.0059)
    provider = BudgetedProvider(inner, PRICE, 1.0, 50, already_spent_usd=0.5, run_max_usd=0.0059)
    assert guard.allowance_usd == pytest.approx(0.0059)
    for i in range(7):
        provider.complete(f"{i}" + PROMPT[1:], max_tokens=50)
    with pytest.raises(BudgetExceeded, match="run cap"):
        provider.complete("z" + PROMPT[1:], max_tokens=50)


class FailingInner(FakeInner):
    def __init__(self, error: BaseException) -> None:
        super().__init__()
        self.error = error

    def complete(self, prompt: str, **kwargs) -> LLMResponse:  # type: ignore[override]
        self.calls.append(prompt)
        raise self.error


@pytest.mark.parametrize(
    "error", [ProviderError("timeout after billing"), RuntimeError("boom"), KeyboardInterrupt()]
)
def test_a_call_that_fails_after_sending_is_charged_its_worst_case(
    tmp_path: Path, error: BaseException
) -> None:
    log = SpendLog(tmp_path / "spend.jsonl")
    provider = BudgetedProvider(FailingInner(error), PRICE, 1.0, 50, spend_log=log)
    with pytest.raises(type(error)):
        provider.complete(PROMPT, max_tokens=50)
    # The failure does not prove nothing was billed, so the worst case is charged.
    assert provider.spent_usd == pytest.approx(WORST)
    (row,) = read_log(log.path)
    assert row["basis"] == "worst_case_error"
    assert row["cost_usd"] == pytest.approx(WORST)


def test_failed_calls_use_up_the_cap() -> None:
    provider = BudgetedProvider(FailingInner(ProviderError("x")), PRICE, 0.0059, 50)
    for i in range(2):  # 2 x 0.0025 = 0.005
        with pytest.raises(ProviderError):
            provider.complete(f"{i}" + PROMPT[1:], max_tokens=50)
    with pytest.raises(BudgetExceeded):  # 0.005 + 0.0025 > 0.0059
        provider.complete("z" + PROMPT[1:], max_tokens=50)


def test_total_spent_of_a_missing_log_is_zero(tmp_path: Path) -> None:
    assert total_spent(tmp_path / "nope.jsonl") == 0.0
    assert remaining_usd(5.0, tmp_path / "nope.jsonl") == 5.0


def test_remaining_is_never_negative(tmp_path: Path) -> None:
    path = tmp_path / "spend.jsonl"
    path.write_text(json.dumps({"cost_usd": 2.0}) + "\n", encoding="utf-8")
    assert remaining_usd(1.0, path) == 0.0


@pytest.mark.parametrize(
    "bad", ["not json\n", '{"cost": 1}\n', '{"cost_usd": "x"}\n', '{"cost_usd": 1']
)
def test_an_unreadable_spend_log_fails_closed(tmp_path: Path, bad: str) -> None:
    path = tmp_path / "spend.jsonl"
    path.write_text(json.dumps({"cost_usd": 0.5}) + "\n" + bad, encoding="utf-8")
    with pytest.raises(SpendLogError, match="line 2"):
        total_spent(path)


def test_experiment_config_ships_with_no_cap_set() -> None:
    experiment = load_experiment(EXPERIMENT_JSON)
    assert experiment.max_usd_total is None
    assert experiment.note.startswith("TODO-OWNER")
    with pytest.raises(CapNotSet, match="max_usd_total"):
        experiment_cap(experiment)


def test_experiment_cap_is_read_and_validated(tmp_path: Path) -> None:
    path = tmp_path / "experiment.json"
    path.write_text('{"max_usd_total": 2.5, "note": "n"}', encoding="utf-8")
    assert experiment_cap(load_experiment(path)) == 2.5
    assert load_experiment(path) == Experiment(2.5, "n")
    for bad in ('{"max_usd_total": -1}', '{"max_usd_total": "5"}', '{"max_usd_total": true}'):
        path.write_text(bad, encoding="utf-8")
        with pytest.raises(ValueError, match="max_usd_total"):
            load_experiment(path)
