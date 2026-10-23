# LLM Eval Harness — 42 / G4

**Tier:** 3 · **Category:** AI engineering (G4) · **Wave:** 4 · Python 3.12

## What this is

Teams gate prompt and model changes on an LLM judge nobody has checked against a human. This
harness treats the judge as a model under test: measure its agreement with human labels first
(Cohen's kappa with a bootstrap CI), then use it as a CI regression gate only if it earns that,
with a token, latency and cost ledger. Two human-labelled suites, never pooled:
**A** = 76 (section, setting) cases from `structured-extract`; **B** = 63 answers from
`production-rag` (21 verified questions x 3 local models).

## Stack

`uv`, stdlib `urllib` providers vendored from `production-rag` (Ollama, OpenRouter, plus a
hosted judge), content-addressed JSON cache with replay, numpy for the bootstrap, pytest, ruff.

## Layout and contracts

- `models.py`: `Case`, `Verdict`, `Judge` protocol, JSONL helpers. Label `True` = good class,
  `False` = bad class, `None` = unlabelled or unparseable (never coerced).
- `cases.py` loaders + `baselines.py` deterministic rule judges · `judges.py` rubric and fake
  judges · `ledger.py` pricing, cost, spend guard · `stats.py` agreement · `gate.py` regression
  gate · `report.py` markdown tables · `cli.py` (`evalh`).
- Data: `data/suite_a/`, `data/suite_b/` (vendored, with attribution), `data/cases/{A,B}.jsonl`,
  human labels for B in `labels/answer_labels.jsonl`, verdicts in `results/verdicts/`.

## Acceptance criteria

- [ ] `evalh cases build --check` prints A=76, B=63; the counts are asserted in tests
- [ ] Kappa, bootstrap CI, balanced accuracy, bad-class P/R, unparseable rate per suite and judge
- [ ] Deterministic baselines reported; an LLM judge that does not beat them is the result
- [ ] Spend guard: worst-case estimate, refusal without approval, stop at cap, no fallback judge
- [ ] Gate trips on an injected regression and passes an identical rerun
- [ ] `PREREG.md` frozen before any real judge call; every README number replays offline

## Project-specific notes

- Suites are never pooled. `cited_gold` from `production-rag` is a secondary, rule-derived label,
  never called human ground truth.
- Tests and CI are replay-only: `SECRETS_NO_KEYRING=1`, no network, fake or cached providers.
- No hosted call without a pinned price in `pricing.json`, a `max_usd` cap and the approval flag.
