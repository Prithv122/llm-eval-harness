"""Pricing, cost arithmetic and the hosted-judge spend guard.

A hosted judge costs real money, so these things hold before and during any such run:

1. **A pinned price.** Prices live in the owner-maintained `pricing.json`; a missing entry or a
   ``null`` price raises `UnpricedModel`, so a hosted run cannot start on a guessed number.
2. **One experiment-wide cap.** `experiment.json` carries ``max_usd_total``: the hard dollar cap
   for every hosted call in the whole experiment, all runs together. ``null`` means the owner has
   not chosen one yet, and a hosted run refuses to start (`CapNotSet`).
3. **A persistent spend log.** Every live priced call is appended to ``results/spend.jsonl``
   the moment it is charged, and `total_spent` sums it. A run's allowance is the cap minus what
   the log already holds, so a second run, a retry or a smoke run cannot spend the same dollars
   twice.
4. **A printed worst case and an exact approval.** `worst_case_usd` is an upper bound that needs no
   tokenizer; `approve` refuses to proceed unless the owner passed an approval equal to that
   estimate, to the cent. An approval above it is refused too: it would be approving a number
   nobody was shown.
5. **A hard stop.** `BudgetedProvider` refuses, before sending anything, a call whose worst case
   would push the experiment's spend past the cap. It never retries elsewhere: there is no fallback
   model, so verdicts are never attributed to a judge that did not produce them. A call that fails
   after it may have been billed is charged its worst case, because the failure does not prove
   nothing was spent.

`BudgetExceeded` deliberately derives from `RuntimeError` and not from `ProviderError`, so the two
stops stay distinguishable: the runner records ``stopped: "budget"`` for one and
``"provider_error"`` for the other, and neither is ever turned into a scored verdict.

Stack order (cache outermost, so a cache hit costs nothing and never reaches the guard)::

    CachedProvider(BudgetedProvider(OpenRouterProvider(...), price, max_usd, max_tokens))
"""

from __future__ import annotations

import json
import os
import threading
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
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
    """A paid run was started without an approval equal to its worst-case estimate."""


class BudgetExceeded(RuntimeError):
    """The next call could push spend past the cap. Not a `ProviderError`, on purpose."""


class CapNotSet(RuntimeError):
    """`experiment.json` has no ``max_usd_total`` yet, so no hosted call may be made."""


class SpendLogError(RuntimeError):
    """The spend log could not be read. Spend is unknown, so a paid run must not start."""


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


#: Tokens added to every call's input bound for what is not in the strings: the role markers and
#: special tokens a chat template wraps around system and user text. Real overhead is a handful of
#: tokens; 64 is a deliberately generous fixed margin.
INPUT_OVERHEAD_TOKENS = 64


def input_token_bound(system: str, prompt: str) -> int:
    """An upper bound on the input tokens of one call, with no tokenizer.

    Byte-level BPE tokenizers (the ones in use here) give every token at least one byte, so the
    token count never exceeds the UTF-8 byte length of the text. Characters are not enough: a
    non-ASCII character is several bytes and can be several tokens. The fixed
    `INPUT_OVERHEAD_TOKENS` covers the chat-template wrapper.
    """
    return len(system.encode("utf-8")) + len(prompt.encode("utf-8")) + INPUT_OVERHEAD_TOKENS


def call_worst_case_usd(system: str, prompt: str, max_tokens: int, price: Price) -> float:
    """Upper bound for one call; see `worst_case_usd` for why it is an upper bound."""
    return cost_usd(input_token_bound(system, prompt), max_tokens, price)


def worst_case_usd(pairs: Iterable[tuple[str, str]], max_tokens: int, price: Price) -> float:
    """An upper bound on the cost of sending every ``(system, prompt)`` pair once.

    No tokenizer is needed. Input tokens per call are bounded by `input_token_bound` (UTF-8 bytes
    of system + prompt, plus a fixed overhead). Real prompts run about 3-4 bytes per token, so
    this overstates the input cost by roughly 3-4x, which is the safe direction for a spend cap.
    Output tokens are bounded by `max_tokens` per call, the most the provider is asked to generate.
    """
    return sum(call_worst_case_usd(system, prompt, max_tokens, price) for system, prompt in pairs)


def round_up_to_cent(amount_usd: float) -> float:
    """The estimate as printed: rounded up, so approving the printed figure always covers it."""
    cents = (Decimal(repr(amount_usd)) * 100).to_integral_value(rounding=ROUND_CEILING)
    return float(cents / 100)


def approve(estimate_usd: float, approved_usd: float | None) -> float:
    """Refuse a paid run unless the owner approved exactly the printed estimate.

    The approval must equal the estimate rounded up to the cent, as printed. Lower is refused
    because it does not cover the worst case; higher is refused because the owner would be
    approving a number the harness never showed (``--approve-usd 999`` is a blank cheque, not an
    approval of this run). Returns the printed estimate. A free run (estimate 0.0) needs none.
    """
    if estimate_usd <= 0.0:
        return 0.0
    printed = round_up_to_cent(estimate_usd)
    if approved_usd is None:
        raise ApprovalRequired(
            f"worst-case estimate is ${printed:.2f}; pass an approval of exactly that "
            "amount to start the run"
        )
    if round(approved_usd * 100) != round(printed * 100):
        relation = "below" if round(approved_usd * 100) < round(printed * 100) else "above"
        raise ApprovalRequired(
            f"approval ${approved_usd:.2f} is {relation} the worst-case estimate ${printed:.2f}; "
            "approve exactly the printed estimate to start the run"
        )
    return printed


# ---------------------------------------------------------------------------
# Experiment config and the persistent spend log
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Experiment:
    """The experiment-wide settings in ``experiment.json``."""

    max_usd_total: float | None
    note: str = ""


def load_experiment(path: Path) -> Experiment:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    cap = raw.get("max_usd_total")
    if cap is not None and (isinstance(cap, bool) or not isinstance(cap, int | float) or cap < 0):
        raise ValueError(f"{path}: max_usd_total must be null or a number >= 0, got {cap!r}")
    return Experiment(max_usd_total=None if cap is None else float(cap), note=raw.get("note", ""))


def experiment_cap(experiment: Experiment) -> float:
    """The hard dollar cap, or `CapNotSet` while the owner has not chosen one."""
    if experiment.max_usd_total is None:
        raise CapNotSet(
            "experiment.json has no max_usd_total yet; the owner sets the hard dollar cap for "
            "every hosted call in this experiment before any hosted run"
        )
    return experiment.max_usd_total


def total_spent(log_path: Path) -> float:
    """Dollars charged so far, summed over the whole log. A missing log means nothing was spent.

    A line that cannot be read raises `SpendLogError` rather than being skipped: skipping would
    under-count the spend, and the cap would then be enforced against a number that is too low.
    """
    path = Path(log_path)
    if not path.exists():
        return 0.0
    total = 0.0
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                total += float(json.loads(line)["cost_usd"])
            except (ValueError, KeyError, TypeError) as exc:
                raise SpendLogError(
                    f"{path} line {number} is not a spend row ({exc!r}); fix or remove it by "
                    "hand, because spend so far is unknown"
                ) from exc
    return total


def remaining_usd(cap_usd: float, log_path: Path) -> float:
    """What the cap still allows: the cap minus everything already in the log, never negative."""
    return max(0.0, cap_usd - total_spent(log_path))


class SpendLog:
    """Append-only JSONL of every live priced call: ``results/spend.jsonl``.

    One row per call, written the moment the call is charged (so an interrupted run has already
    logged what it spent). ``cost_usd`` is what was charged against the cap; ``worst_case_usd`` is
    that call's bound; ``basis`` says where ``cost_usd`` came from: ``usage`` (the provider's token
    counts), ``worst_case_no_usage`` (a reply with no usage figures) or ``worst_case_error`` (the
    call failed after it may have been billed).
    """

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()

    def append(
        self,
        *,
        judge_id: str,
        suite: str,
        tag: str | None,
        model: str,
        n_calls: int,
        cost_usd: float,
        worst_case_usd: float,
        basis: str,
    ) -> None:
        row = {
            "judge_id": judge_id,
            "suite": suite,
            "tag": tag or "",
            "model": model,
            "n_calls": n_calls,
            "cost_usd": cost_usd,
            "worst_case_usd": worst_case_usd,
            "basis": basis,
            "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        }
        line = json.dumps(row, sort_keys=True) + "\n"
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(line)
                handle.flush()
                os.fsync(handle.fileno())

    def total(self) -> float:
        return total_spent(self.path)


# ---------------------------------------------------------------------------
# Spend guard
# ---------------------------------------------------------------------------
class SpendGuard:
    """Running spend against a hard cap. `check` before a call, `record` after it.

    ``max_usd`` is the experiment-wide cap and ``already_spent_usd`` what earlier runs already
    charged (from `total_spent`), so this run's allowance is the difference. ``run_max_usd`` is an
    optional tighter cap on this run alone. ``spent_usd`` counts everything, earlier runs
    included; ``run_spent_usd`` only this guard's own calls.
    """

    def __init__(
        self,
        price: Price,
        max_usd: float,
        max_tokens_per_call: int,
        *,
        already_spent_usd: float = 0.0,
        run_max_usd: float | None = None,
        log: SpendLog | None = None,
        judge_id: str = "",
        suite: str = "",
        tag: str | None = None,
        model: str = "",
    ) -> None:
        _pinned(price)
        self.price = price
        self.max_usd = max_usd
        self.max_tokens_per_call = max_tokens_per_call
        self.already_spent_usd = already_spent_usd
        self.run_max_usd = run_max_usd
        self.spent_usd = already_spent_usd
        self.n_calls = 0
        self.log = log
        self._context = {"judge_id": judge_id, "suite": suite, "tag": tag, "model": model}
        self._lock = threading.Lock()

    @property
    def run_spent_usd(self) -> float:
        return self.spent_usd - self.already_spent_usd

    @property
    def allowance_usd(self) -> float:
        """What this run may still spend: the tighter of the experiment cap and the run cap."""
        left = self.max_usd - self.spent_usd
        if self.run_max_usd is not None:
            left = min(left, self.run_max_usd - self.run_spent_usd)
        return max(0.0, left)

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
                    f"spent ${self.spent_usd:.6f} (all runs) + worst case ${worst:.6f} of the next "
                    f"call would exceed the experiment cap ${self.max_usd:.6f}; run stopped"
                )
            if self.run_max_usd is not None and self.run_spent_usd + worst > self.run_max_usd:
                raise BudgetExceeded(
                    f"this run spent ${self.run_spent_usd:.6f} + worst case ${worst:.6f} of the "
                    f"next call would exceed the run cap ${self.run_max_usd:.6f}; run stopped"
                )
        return worst

    def _charge(self, amount: float, worst_case: float, basis: str) -> float:
        with self._lock:
            self.spent_usd += amount
            self.n_calls += 1
            if self.log is not None:
                self.log.append(
                    n_calls=1,
                    cost_usd=amount,
                    worst_case_usd=worst_case,
                    basis=basis,
                    **self._context,
                )
        return amount

    def record(self, response: LLMResponse, worst_case: float) -> float:
        """Add the actual cost. A reply with no usage figures is charged its worst case."""
        if response.prompt_tokens == 0 and response.completion_tokens == 0:
            return self._charge(worst_case, worst_case, "worst_case_no_usage")
        actual = cost_usd(response.prompt_tokens, response.completion_tokens, self.price)
        return self._charge(actual, worst_case, "usage")

    def record_failure(self, worst_case: float) -> float:
        """Charge the worst case for a call that raised after it may have been billed."""
        return self._charge(worst_case, worst_case, "worst_case_error")


class BudgetedProvider:
    """An `LLMProvider` that enforces a `SpendGuard` around another provider.

    Never retries on another model and never falls back: when the guard refuses, nothing is sent.
    If the inner provider raises, the request may already have been billed (a timeout after the
    server finished, a reply lost on the way back), so the call's worst case is charged before the
    exception is re-raised. Only a refusal by the guard itself, which sends nothing, is free.
    """

    def __init__(
        self,
        inner: LLMProvider,
        price: Price,
        max_usd: float,
        max_tokens_per_call: int,
        *,
        already_spent_usd: float = 0.0,
        run_max_usd: float | None = None,
        spend_log: SpendLog | None = None,
        judge_id: str = "",
        suite: str = "",
        tag: str | None = None,
    ) -> None:
        self.inner = inner
        self.guard = SpendGuard(
            price,
            max_usd,
            max_tokens_per_call,
            already_spent_usd=already_spent_usd,
            run_max_usd=run_max_usd,
            log=spend_log,
            judge_id=judge_id,
            suite=suite,
            tag=tag,
            model=inner.model,
        )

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
        try:
            response = self.inner.complete(
                prompt,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens,
                json_object=json_object,
            )
        except BaseException:
            self.guard.record_failure(worst)
            raise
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
