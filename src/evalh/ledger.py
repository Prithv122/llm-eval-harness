"""Pricing, cost arithmetic and the hosted-judge spend guard.

A hosted judge costs real money, so three things hold before and during any such run:

1. **A pinned price.** Prices live in the owner-maintained `pricing.json`; a missing entry or a
   ``null`` price raises `UnpricedModel`, so a hosted run cannot start on a guessed number.
2. **A printed worst case and an explicit approval.** `worst_case_usd` is an upper bound that
   needs no tokenizer; `approve` refuses to proceed unless the owner passed an approval at least
   equal to that estimate (rounded up to the cent).
3. **A hard stop.** `BudgetedProvider` refuses, before sending anything, a call whose worst case
   would push the running spend past ``max_usd``. It never retries elsewhere: there is no
   fallback model, so verdicts are never attributed to a judge that did not produce them.

`BudgetExceeded` deliberately derives from `RuntimeError` and not from `ProviderError`. A judge
turns a `ProviderError` into a ``label=None`` verdict and carries on; the budget stop must
propagate through it and end the run.

Stack order (cache outermost, so a cache hit costs nothing and never reaches the guard)::

    CachedProvider(BudgetedProvider(OpenRouterProvider(...), price, max_usd, max_tokens))
"""

from __future__ import annotations

import json
import threading
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal
from pathlib import Path
from typing import Any

import numpy as np

from .models import Verdict
from .providers import LLMProvider, LLMResponse

_MTOK = 1_000_000


class UnpricedModel(LookupError):
    """No pinned price for this model. A hosted run must not start."""


class ApprovalRequired(RuntimeError):
    """A paid run was started without an approval covering its worst-case estimate."""


class BudgetExceeded(RuntimeError):
    """The next call could push spend past the cap. Not a `ProviderError`, on purpose."""


# ---------------------------------------------------------------------------
# Pricing
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Price:
    """USD per million tokens, with where the number came from. ``None`` means not pinned."""

    input_usd_per_mtok: float | None
    output_usd_per_mtok: float | None
    source: str = ""
    pinned_on: str | None = None

    @property
    def is_pinned(self) -> bool:
        return self.input_usd_per_mtok is not None and self.output_usd_per_mtok is not None

    @property
    def is_free(self) -> bool:
        return self.is_pinned and self.input_usd_per_mtok == 0.0 and self.output_usd_per_mtok == 0.0


def load_pricing(path: Path) -> dict[str, Price]:
    """Read ``{"<provider>:<model>": {...}}``. Null prices load fine; `price_for` rejects them."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return {
        key: Price(
            input_usd_per_mtok=entry.get("input_usd_per_mtok"),
            output_usd_per_mtok=entry.get("output_usd_per_mtok"),
            source=entry.get("source", ""),
            pinned_on=entry.get("pinned_on"),
        )
        for key, entry in raw.items()
    }


def price_for(provider: str, model: str, pricing: dict[str, Price]) -> Price:
    key = f"{provider}:{model}"
    price = pricing.get(key)
    if price is None:
        raise UnpricedModel(f"no entry for {key!r} in pricing.json; add it before running")
    if not price.is_pinned:
        raise UnpricedModel(
            f"{key!r} has no pinned price in pricing.json ({price.source or 'no source'}); "
            "the owner must pin it from the provider's pricing page before a run"
        )
    return price


# ---------------------------------------------------------------------------
# Cost arithmetic
# ---------------------------------------------------------------------------
def _pinned(price: Price) -> tuple[float, float]:
    if price.input_usd_per_mtok is None or price.output_usd_per_mtok is None:
        raise UnpricedModel("price is not pinned (null per-token price)")
    return price.input_usd_per_mtok, price.output_usd_per_mtok


def cost_usd(prompt_tokens: int, completion_tokens: int, price: Price) -> float:
    in_rate, out_rate = _pinned(price)
    return (prompt_tokens * in_rate + completion_tokens * out_rate) / _MTOK


def call_worst_case_usd(system: str, prompt: str, max_tokens: int, price: Price) -> float:
    """Upper bound for one call; see `worst_case_usd` for why it is an upper bound."""
    return cost_usd(len(system) + len(prompt), max_tokens, price)


def worst_case_usd(pairs: Iterable[tuple[str, str]], max_tokens: int, price: Price) -> float:
    """An upper bound on the cost of sending every ``(system, prompt)`` pair once.

    No tokenizer is needed. Input tokens are bounded by the character count of system + prompt:
    with the BPE tokenizers in use here a token is at least one character, so tokens <= chars.
    Real prompts run about 3-4 characters per token, so this overstates the input cost by roughly
    3-4x, which is the safe direction for a spend cap. Output tokens are bounded by `max_tokens`
    per call, the most the provider is asked to generate.
    """
    return sum(call_worst_case_usd(system, prompt, max_tokens, price) for system, prompt in pairs)


def round_up_to_cent(amount_usd: float) -> float:
    """The estimate as printed: rounded up, so approving the printed figure always covers it."""
    cents = (Decimal(repr(amount_usd)) * 100).to_integral_value(rounding=ROUND_CEILING)
    return float(cents / 100)


def approve(estimate_usd: float, approved_usd: float | None) -> float:
    """Refuse a paid run unless the owner approved at least the printed estimate.

    Returns the printed estimate (rounded up to the cent). A free run (estimate 0.0) needs no
    approval.
    """
    if estimate_usd <= 0.0:
        return 0.0
    printed = round_up_to_cent(estimate_usd)
    if approved_usd is None:
        raise ApprovalRequired(
            f"worst-case estimate is ${printed:.2f}; pass an approval of at least that "
            "amount to start the run"
        )
    if round(approved_usd * 100) < round(printed * 100):
        raise ApprovalRequired(
            f"approval ${approved_usd:.2f} is below the worst-case estimate ${printed:.2f}; "
            "approve the printed estimate to start the run"
        )
    return printed


# ---------------------------------------------------------------------------
# Spend guard
# ---------------------------------------------------------------------------
class SpendGuard:
    """Running spend against a hard cap. `check` before a call, `record` after it."""

    def __init__(self, price: Price, max_usd: float, max_tokens_per_call: int) -> None:
        _pinned(price)
        self.price = price
        self.max_usd = max_usd
        self.max_tokens_per_call = max_tokens_per_call
        self.spent_usd = 0.0
        self.n_calls = 0
        self._lock = threading.Lock()

    def check(self, system: str, prompt: str, max_tokens: int) -> float:
        """Return this call's worst case, or raise `BudgetExceeded` without any call made."""
        if max_tokens > self.max_tokens_per_call:
            raise BudgetExceeded(
                f"call asks for max_tokens={max_tokens}, above the per-call ceiling "
                f"{self.max_tokens_per_call} the estimate was built on"
            )
        worst = call_worst_case_usd(system, prompt, max_tokens, self.price)
        with self._lock:
            if self.spent_usd + worst > self.max_usd:
                raise BudgetExceeded(
                    f"spent ${self.spent_usd:.6f} + worst case ${worst:.6f} of the next call "
                    f"would exceed the cap ${self.max_usd:.6f}; run stopped"
                )
        return worst

    def record(self, response: LLMResponse, worst_case: float) -> float:
        """Add the actual cost. A reply with no usage figures is charged its worst case."""
        if response.prompt_tokens == 0 and response.completion_tokens == 0:
            actual = worst_case
        else:
            actual = cost_usd(response.prompt_tokens, response.completion_tokens, self.price)
        with self._lock:
            self.spent_usd += actual
            self.n_calls += 1
        return actual


class BudgetedProvider:
    """An `LLMProvider` that enforces a `SpendGuard` around another provider.

    Never retries on another model and never falls back: when the guard refuses, nothing is sent.
    """

    def __init__(
        self,
        inner: LLMProvider,
        price: Price,
        max_usd: float,
        max_tokens_per_call: int,
    ) -> None:
        self.inner = inner
        self.guard = SpendGuard(price, max_usd, max_tokens_per_call)

    @property
    def name(self) -> str:
        return self.inner.name

    @property
    def model(self) -> str:
        return self.inner.model

    @property
    def spent_usd(self) -> float:
        return self.guard.spent_usd

    def complete(
        self,
        prompt: str,
        *,
        system: str = "",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        json_object: bool = False,
    ) -> LLMResponse:
        worst = self.guard.check(system, prompt, max_tokens)
        response = self.inner.complete(
            prompt,
            system=system,
            temperature=temperature,
            max_tokens=max_tokens,
            json_object=json_object,
        )
        self.guard.record(response, worst)
        return response


# ---------------------------------------------------------------------------
# Ledger summary
# ---------------------------------------------------------------------------
def _latency_stats(values: Sequence[float]) -> dict[str, float | None]:
    if not values:
        return {"total": 0.0, "mean": None, "p50": None, "p95": None}
    arr = np.asarray(values, dtype=float)
    return {
        "total": float(arr.sum()),
        "mean": float(arr.mean()),
        "p50": float(np.percentile(arr, 50)),
        "p95": float(np.percentile(arr, 95)),
    }


def summarise(verdicts: Sequence[Verdict], price: Price | None = None) -> dict[str, Any]:
    """One judge run's token, latency and cost ledger.

    - ``n_calls``: verdicts in the run; ``n_cached``: those served from the cache.
    - Tokens are summed over all verdicts. A cached verdict keeps the usage recorded when the
      response was first produced, which is what makes a replayed run report the true cost.
    - ``cost_usd`` prices all those tokens (what producing the verdicts cost at the pinned price);
      ``cost_usd_new_calls`` prices only non-cached verdicts (what this run actually spent).
      With no price (or an unpinned one) both are ``None``.
    - ``latency_s`` is computed from non-cached verdicts only: a cache hit's latency is a disk
      read, not the model. ``latency_n`` says how many verdicts it covers.
    """
    n_calls = len(verdicts)
    live = [v for v in verdicts if not v.cached]
    prompt_tokens = sum(v.prompt_tokens for v in verdicts)
    completion_tokens = sum(v.completion_tokens for v in verdicts)

    total: float | None = None
    new_calls: float | None = None
    if price is not None and price.is_pinned:
        total = cost_usd(prompt_tokens, completion_tokens, price)
        new_calls = cost_usd(
            sum(v.prompt_tokens for v in live), sum(v.completion_tokens for v in live), price
        )
    return {
        "n_calls": n_calls,
        "n_cached": n_calls - len(live),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "latency_n": len(live),
        "latency_s": _latency_stats([v.latency_s for v in live]),
        "cost_usd": total,
        "cost_usd_new_calls": new_calls,
        "cost_per_100_cases": (total / n_calls * 100) if total is not None and n_calls else None,
    }
