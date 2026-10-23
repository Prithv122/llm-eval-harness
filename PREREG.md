# Pre-registration — is an LLM judge good enough to gate CI on these two tasks?

**Status: FROZEN 2026-10-23**, before any judge call on an evaluation case, by the owner's decisions of
the same day. Nothing below changes after this commit except through a dated amendment at the end of the
file that says what was known when it was written. The rubrics are frozen with it (section 3).

## 1 Question

On each of two human-labelled suites, separately, is the lower bound of the 95% cluster-bootstrap CI of
Cohen's kappa (strict, section 4) between the primary judge and the human labels at least 0.60, and does
that judge beat the deterministic rule for the same suite?

## 2 Data (fixed before any judge call)

| Suite | Primary analysis set | Human label | Sensitivity row |
|---|---|---|---|
| A, documents-setting (structured-extract) | all 76 (section, setting) pairs from 45 sections; 54 documents, 22 cross-referenced | the owner's labels in structured-extract `recall_labels.jsonl` | `A-name-in-section`, 72 cases: without the 4 negatives whose setting name does not occur in the section |
| B, answer-grounded (production-rag) | `B-model-replies`, 60 cases: the 63 answers (21 verified questions x 3 local models) minus the 3 rows where production-rag served its fixed refusal sentence in place of a reply it could not parse | the owner's blind labels in `labels/answer_labels.jsonl`, all 63 labelled | all 63 |

The suites are never pooled. Suite-A judges see the section's heading path as well as its text, as the
labeller saw it. Two suite-A sections are byte-identical (2 duplicate pairs, labels consistent); the
cluster bootstrap treats them as separate sections. production-rag's `cited_gold` is a rule-derived
secondary label and is never called human ground truth.

**Suite B label definition** (one text, verbatim in the labelling sheet and both B rubrics, checked by a
test): every factual claim in the answer must be stated in, or follow directly from, the passages shown;
an answer with one claim that is absent, contradicted or true only from outside knowledge is not
supported; citation markers are ignored for the label. **Refusals** (owner's decision): a refusal is
supported only when the passages really do not contain the answer to the question, and not supported
when they do. A refusal that is not warranted is a failure.

**Order:** suite B is labelled blind (shuffled, opaque item ids, model hidden) before any judge verdict on
any evaluation case is produced or viewed.

## 3 Judges and rubrics

| Role | Judge | Notes |
|---|---|---|
| **Primary** (the only one the verdict rests on) | suite A: `A-v2-qwen7b`; suite B: `B-v2-qwen7b` (rubric v2 x local `qwen2.5:7b-instruct-q3_K_M`) | fixed here so the result is not best of six |
| Secondary, reported, not confirmatory | rubric v1 with the same model; both rubrics with local `llama3.2:3b`; both rubrics with hosted `claude-haiku-4-5` | same cases, same settings |
| Baselines | majority class; rule A (name in a markdown table row or backticked at line start); rule B (`cited_gold`) | deterministic |

Settings: temperature 0, `max_tokens` 256, binary verdict `{"verdict": "pass"|"fail", "reason": ...}`,
one call per case, no retry on a parsed reply, no fallback model, local context window 8192 tokens with a
fit check before the run and a truncation check after every call.

**Rubrics frozen** (SHA-256 of the system text and prompt template as sent; the status line is not part of
it): `A_v1` `17ebcc06…0906a`, `A_v2` `62c8b521…7b3e`, `B_v1` `9f7f025e…6831`, `B_v2` `77c44054…9c0a`
(full hashes in `results/rubric_hashes.txt`). Every verdict records the hash it was produced with.

**Disclosed: one rubric edit made after reading labelled data.** The approval was provisional, subject to
a consistency check against the label definitions. That check found that A_v2 called a code example "a
mention", while 11 of the 54 positives name the setting only in a code example with prose saying what it
is for (for example `SET s3_region = ...` under "the correct region should be set"). The labeller counted
those as documented. A_v2 was changed to say so, after reading 3 labelled sections. No judge output had
been seen. A_v1 was not changed.

**Disclosed: the primary judge grades its own answers.** `qwen2.5:7b-instruct-q3_K_M` is also production-
rag's `ollama-qwen` arm, so on suite B it judges 20 of the 60 primary cases that it wrote. Agreement is
also reported per arm (own answers vs the other two arms). This is secondary and no verdict rests on it.

## 4 Metrics

- **Primary metric: strict kappa.** An unparseable verdict counts as a disagreement with the human
  label. A judge that cannot answer cannot gate. Parsed-only kappa, the unparseable rate, raw agreement,
  balanced accuracy, and bad-class precision and recall are reported beside it.
- **CI:** percentile cluster bootstrap, 10,000 resamples, seed 42; suite A resamples whole sections
  (`doc_id`), suite B whole questions (`qid`). Degenerate resamples are counted and excluded.
- **Beating the rule:** paired cluster bootstrap of (judge strict kappa - rule strict kappa) on the same
  resamples; the judge beats the rule if the 95% CI of the difference is above 0.
- **Also reported, never instead:** PABAK and Gwet's AC1.
- **Validity:** a confirmatory run must be complete (every case judged, not stopped) with zero provider
  errors. An outage is not a disagreement and voids the run, which is then repeated in full.

## 5 Decision rule (per suite, primary judge, primary analysis set)

| Outcome | Condition | What the README says |
|---|---|---|
| **Gate-worthy** | strict-kappa CI lower bound >= 0.60 **and** beats the rule | the judge may gate CI for this task |
| **Not trustworthy** | CI lower bound <= 0.40, or does not beat the rule | "at n = 76 / 60 an LLM judge is not trustworthy enough to gate CI for this task; the gate stays deterministic" |
| **Inconclusive** | anything in between | stated as inconclusive, with the CI; no gate claim |

A cluster-bootstrap kappa CI at these sizes is roughly +/-0.3 wide; that is stated next to every kappa.
Sensitivity rows (section 2) are reported beside the primary result and never replace it.

## 6 Secondary, exploratory (no verdict rests on these)

- Rank agreement on B: production-rag's 3 models ordered by the judge's pass rate vs by the human labels
  (Kendall tau over 3 items: only the sign and an exact match mean anything).
- Agreement per production-rag arm, including the primary judge on its own answers (section 3).
- Cost and latency per 100 cases from recorded token counts and the prices pinned in `pricing.json`.

## 7 Regression gate

The original thresholds are kept: alpha = 0.05, one-sided. A candidate is judged on the same cases as the
baseline, so the **primary gate is paired**: an exact one-sided McNemar test on the discordant cases (an
unparseable verdict counts as not passing) fails when p < 0.05 and the pass rate dropped. The brief's
original band rule (fail when the pass rate falls below baseline minus the one-sided 5% bootstrap band) is
reported beside it. A change of judge (rubric hash or model) is invalid input, not a regression.

- **Mechanism test (must trip in both modes):** the primary B judge on the 56 non-refusal answers vs the
  same judge on `B_swap` (each answer moved to a different question by a seeded matching, unsupported by
  construction), paired answer slot by answer slot (`gate-input --key pair`). It must also not trip on an
  identical rerun. If it does not trip, that is reported as the result. No threshold is changed to make it
  trip.
- **Sensitivity (reported, may not trip):** a worse production-rag model's answers through the same judge,
  keyed by question. Computed in advance, the paired gate cannot fire below 6 of 21 cases regressing (best
  case); a real 3-case gap is below that, and the README says so.

## 8 Spend

Hosted calls only with the price pinned in `pricing.json` (`claude-haiku-4-5`: $1 / $5 per million input /
output tokens, checked on the provider's pricing page 2026-10-23), the experiment-wide hard cap of **$10**
in `experiment.json` covering every hosted call (retries and exploratory runs included), the spend log
`results/spend.jsonl`, and an approval equal to the printed worst-case estimate. Reaching the cap stops
the run and is recorded; it never switches judge or model. Hosted runs come after the local runs.

## 9 Order of work

1. ~~Owner decisions, rubric approval and consistency check, freeze~~ (this commit).
2. Owner labels suite B blind: `evalh worksheet`, mark the sheet, `evalh worksheet import`,
   `evalh cases build`. No judge runs on evaluation cases before the last label is written.
3. Local runs: primary judges, then the secondary local judges, then the swap set.
4. Agreement, rule comparison, gate mechanism test, sensitivity rows.
5. Hosted secondary judge under the cap, after a printed estimate and its approval.
6. Replay bundle export; the README is written from replayed numbers only.

## Amendments

### A1 — 2026-10-24: provenance of the suite-B labels (written before any judge call on an evaluation case)

The 63 suite-B labels did not arrive through the blank sheet. They arrived in a reformatted copy of it
(`labels/suite_b_ai_annotated.md`, created 2026-10-23 22:12:42 +0530, 12 minutes after the sheet was
written at 22:00:03). Its first line read: "AI-generated annotations: These labels were produced by an AI
from the passages in this worksheet. They are not valid human ground truth under the frozen
pre-registration." The owner states that they labelled all 63 items themselves and used an AI tool only to
reformat the file and tidy notes, so that header is wrong.

What was checked: the copy has the same 63 items in the same order, with the same questions, passages and
answers word for word (the only difference is two dropped `text` fence labels per item); exactly one
`true`/`false` mark per item (48 true, 15 false); no notes. The marks were carried into
`labels/answer_sheet.md` by item number and imported with the standard importer. The untouched original
is kept outside the repository (sha256 `456ae2a6…a384`).

The analysis treats these as the owner's labels, as stated. A reader should know that the authorship rests
on that statement against a file header that said otherwise. Nothing else in this file changes.
