# Pre-registration — is an LLM judge good enough to gate CI on these two tasks?

**Status: DRAFT, not frozen.** Written from the approved project brief (2026-09-30) for the owner to
edit. It is frozen by a commit that changes this line to `FROZEN <date>` before any live judge call;
nothing below may change after that except through a dated amendment that says what was known when
it was written.

## 1 Question

On each of two human-labelled suites, separately, is the lower bound of the 95% bootstrap CI of
Cohen's kappa between the primary judge and the human labels at least 0.60, and does that judge
beat the deterministic rule for the same suite?

## 2 Data (fixed before any judge call)

| Suite | Cases | Human label | Majority baseline |
|---|---|---|---|
| A, documents-setting (structured-extract) | 76 (section, setting) pairs from 45 sections | the owner's labels in structured-extract `recall_labels.jsonl`: documents = 54, cross-referenced = 22 | 54/76 = 0.711 |
| B, answer-grounded (production-rag) | 63 = 21 verified questions x 3 local models | the owner's blind labels in `labels/answer_labels.jsonl` (written before any judge verdict on B is viewed) | from the labels |

The suites are never pooled. production-rag's `cited_gold` is a rule-derived secondary label and is
never called human ground truth.

## 3 Judges

| Role | Judge | Notes |
|---|---|---|
| **Primary** (the only one the verdict rests on) | TODO-OWNER: one rubric x one model per suite, e.g. rubric v2 x the hosted model | picked here, before any run, so the result is not best-of-six |
| Secondary, reported, not confirmatory | the other rubric x model combinations: local `qwen2.5:7b-instruct-q3_K_M`, local `llama3.2:3b`, hosted model | same cases, same settings |
| Baselines | majority class; rule A (name in a markdown table row or backticked at line start); rule B (`cited_gold`) | deterministic |

Settings: temperature 0, `max_tokens` 256, binary verdict `{"verdict": "pass"|"fail", "reason": ...}`,
one call per case, no retries on a parsed reply, no fallback model. Local models run with a context
window large enough for the longest prompt (checked before the run, never silently truncated).

## 4 Metrics

- **Primary metric: strict kappa.** An unparseable or failed verdict counts as a disagreement with
  the human label. A judge that cannot answer cannot gate, so this is the conservative reading.
  Kappa on parsed pairs only, the unparseable rate, raw agreement, balanced accuracy, and precision and
  recall on the bad class are reported beside it.
- **CI:** percentile bootstrap, 10,000 resamples of cases with replacement, seed 42; degenerate
  resamples (undefined kappa) are counted and excluded.
- **Beating the rule:** paired bootstrap of (judge kappa - rule kappa) on the same resamples; the judge
  beats the rule if the 95% CI of the difference is above 0.

## 5 Decision rule (per suite, primary judge only)

| Outcome | Condition | What the README says |
|---|---|---|
| **Gate-worthy** | strict-kappa CI lower bound >= 0.60 **and** beats the rule | the judge may gate CI for this task |
| **Not trustworthy** | CI lower bound <= 0.40, or does not beat the rule | "at n = 76 / 63 an LLM judge is not trustworthy enough to gate CI for this task; the gate stays deterministic" |
| **Inconclusive** | anything in between | stated as inconclusive, with the CI; no gate claim |

At these sample sizes a kappa CI is roughly +/-0.2 wide; that is stated in the README next to every kappa.

## 6 Secondary, exploratory (no verdict rests on these)

- Rank agreement on B: the order of production-rag's 3 models by the judge's pass rate vs by the human
  labels (Kendall tau over 3 items, so only the sign and exact match are meaningful).
- Cost and latency per 100 cases from recorded token counts and owner-pinned prices in `pricing.json`.

## 7 Regression gate

The gate fails when a suite's judged pass rate drops below `baseline - band`, where the band is the
one-sided 5% bootstrap quantile drop of the baseline's own pass rate. It is proven by an injected
regression with a known cause, TODO-OWNER (pick one): (a) replay a worse model's production-rag answers
through the same judge; (b) pair each question with another question's answer, so every answer is
unsupported by construction. It must trip on the regression and must not trip on an identical rerun.

## 8 Spend

Hosted calls only with a price pinned in `pricing.json`, a hard `max_usd` cap of TODO-OWNER, and an
explicit approval of the printed worst-case estimate. Reaching the cap stops the run and is recorded;
it never switches judge or model.

## 9 Order of work

1. Owner approves or rewrites the rubrics (`rubrics/*.md`, first line `status: approved`).
2. Owner labels suite B blind (`evalh worksheet`), before any B verdict is viewed.
3. Owner fills the TODO-OWNER items above and freezes this file.
4. Live runs, replay bundle export, then the report, written from the replayed numbers.
