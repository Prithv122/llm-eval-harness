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

The suites are never pooled. Suite A cases show the judge the section's heading path as well as its
text, as the labeller saw it. Two suite-A sections are byte-identical (2 duplicate pairs, labels
consistent); the cluster bootstrap treats them as separate sections.

**Suite B label definition** (one text, used verbatim in the labelling sheet and both B rubrics):
every factual claim in the answer must be stated in the passages; citation markers are ignored for the
label. **Refusals, TODO-OWNER (choose one before labelling):** (1) a refusal is supported if and only if
the passages really do not contain the answer; (2) refusals are excluded from B's agreement and
reported separately. production-rag's `cited_gold` is a rule-derived secondary label and is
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
- **CI:** percentile **cluster** bootstrap, 10,000 resamples, seed 42. Cases are not independent: suite A
  cases share a section (resample whole sections, by `doc_id`), suite B cases share a question and its
  passages (resample whole questions, by `qid`). Resampling single cases gave a CI about 1.8x too narrow
  for the rule baseline on A. Degenerate resamples (undefined kappa) are counted and excluded.
- **Beating the rule:** paired cluster bootstrap of (judge strict kappa - rule strict kappa) on the same
  resamples; the judge beats the rule if the 95% CI of the difference is above 0.
- **Also reported, never instead:** PABAK and Gwet's AC1 (kappa misbehaves when one class dominates; A is
  71% "documents").
- **Validity:** a confirmatory run must be complete (every case judged, not stopped) with zero provider
  errors; an outage is not a disagreement. Unparseable replies stay in and count against the judge.

## 5 Decision rule (per suite, primary judge only)

| Outcome | Condition | What the README says |
|---|---|---|
| **Gate-worthy** | strict-kappa CI lower bound >= 0.60 **and** beats the rule | the judge may gate CI for this task |
| **Not trustworthy** | CI lower bound <= 0.40, or does not beat the rule | "at n = 76 / 63 an LLM judge is not trustworthy enough to gate CI for this task; the gate stays deterministic" |
| **Inconclusive** | anything in between | stated as inconclusive, with the CI; no gate claim |

At these sample sizes a cluster-bootstrap kappa CI is roughly +/-0.3 wide; that is stated in the README
next to every kappa.

**Sensitivity rows** (reported beside the primary result, never replacing it): suite A without the 4
negatives whose setting name does not occur in the section (`A-name-in-section`, 72 cases); suite B
without the 3 rows where production-rag served its fixed refusal sentence in place of a reply it could
not parse (`B-model-replies`, 60 cases).

## 6 Secondary, exploratory (no verdict rests on these)

- Rank agreement on B: the order of production-rag's 3 models by the judge's pass rate vs by the human
  labels (Kendall tau over 3 items, so only the sign and exact match are meaningful).
- Cost and latency per 100 cases from recorded token counts and owner-pinned prices in `pricing.json`.

## 7 Regression gate

A candidate is judged on the same cases as the baseline, so the gate is **paired**: an exact one-sided
McNemar test on the discordant cases (pass -> fail vs fail -> pass; an unparseable verdict counts as not
passing) fails the gate when p < 0.05 and the pass rate dropped. Runs compared across models are keyed by
question. A change of judge (rubric hash or model) is refused as invalid input, not scored as a regression.

- **Mechanism test (must trip):** the swapped-answer set (`B_swap`): each answer moved to a different
  question by a seeded derangement, so it is unsupported by construction. The gate must trip on it and
  must not trip on an identical rerun.
- **Sensitivity (reported, may not trip):** a worse production-rag model's answers through the same judge.
  The minimum detectable drop at n = 21 and 63 is computed in advance and stated; a real 3-case gap is
  expected to be below it, and the README says so rather than tuning alpha.

## 8 Spend

Hosted calls only with a price pinned in `pricing.json`, an experiment-wide hard cap
(`experiment.json` `max_usd_total`, TODO-OWNER) covering every run together, logged in
`results/spend.jsonl`, and an approval equal to the printed worst-case estimate. Reaching the cap stops the run and is recorded;
it never switches judge or model.

## 9 Order of work

0. Draft-rubric dry runs, if any, use a separate cache and verdict directory and are never reported.
1. Owner approves or rewrites the rubrics (`rubrics/*.md`, first line `status: approved`).
2. Owner labels suite B blind (`evalh worksheet`), before any B verdict is viewed.
3. Owner fills the TODO-OWNER items above and freezes this file.
4. Live runs, replay bundle export, then the report, written from the replayed numbers.
