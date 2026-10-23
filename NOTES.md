# Build Notes — LLM Eval Harness

Working notes: what broke, what I tried, why X over Y.

---

## Log

### 2026-10-23 — harness built, no judge run

- **Built:** case loaders (A = 76, B = 63, both counts asserted), rule and fake judges, the rubric judge
  with strict `pass`/`fail` parsing, a hosted provider, the cost ledger and spend guard, agreement stats,
  the regression gate and the CLI. Everything is replay-only in tests and CI.
- **Checked against the brief:** suite A is 54 documents + 22 cross-referenced; 15 of 45 sections document
  nothing; 20 contribute negatives; `documented_not_in_binary` is not a subset of `documents` (2 sections).
  Suite B keeps every answer row of the 21 accepted questions, refusals included (7 of 63), so the count
  is 63 with no filter on model or outcome.
- **Found:** 4 suite-A negatives use the setting `username`, which never appears in the section text. They
  are trivial negatives for any judge; each case carries `meta.name_in_section` so the report can split them.
- **Found:** the vendored provider turned a replay cache miss into a failed verdict, which would have
  replayed as "unparseable" instead of stopping. A replay miss now stops the run.
- **Found:** Ollama's default context window is small and it cuts an over-long prompt at the start with no
  error, which would hide the passages from a suite-B judge. Judges set `num_ctx = 8192` and the CLI refuses
  a run whose longest prompt might not fit (characters / 3 + reply budget).
- **Found:** git on this machine converts line endings on checkout, and the suite-A loader checks exact
  section lengths. `.gitattributes` pins LF.
- **Baseline:** rule A (name in a table row or backticked at line start) gets kappa 0.089 [-0.072, 0.247] (per-case CI; the cluster CI adopted after review is [-0.255, 0.331])
  on suite A. The bar an LLM judge has to clear is low; the 0.60 lower bound is not.

### 2026-10-23 — independent review before any live call, and the fixes

A fresh-context review of the whole harness found problems that would have made the eventual numbers
wrong or easy to over-read. All fixed before any judge ran:

- **CI too narrow.** Cases share a section (A) or a question (B). Resampling cases one by one gave the rule
  baseline [-0.072, 0.247]; resampling sections gives about [-0.26, 0.34]. The cluster bootstrap is now the
  pre-registered primary CI.
- **"Beats the rule" had no code.** Added a paired cluster bootstrap of the kappa difference.
- **Labels and rubric disagreed on suite B.** The sheet ignored citation markers, the v2 rubric failed on
  them, and neither defined refusals. One definition now feeds both; refusals wait on the owner.
- **3 suite-B "refusals" are not the model's.** production-rag served its fixed refusal sentence in place
  of replies it could not parse; they are flagged and get a sensitivity row (n = 60).
- **The gate was unpaired and could not compare models.** Case ids carry the model arm, so a cross-model
  gate failed validation, and CI read that exit 2 as a trip. The gate is now an exact paired McNemar test,
  runs can be keyed by question, CI asserts exit code 1, and a swapped-answer set (56 cases, unsupported by
  construction) is the mechanism test. Best case, the gate needs 6 of 21 or 7 of 63 cases to regress
  before it can fire, so a 3-case gap between production-rag's models is below what it can see.
- **Outages would have scored as disagreements; smoke runs would have overwritten full runs; the spend cap
  was per command.** Provider errors now stop the run; smoke and partial runs get their own files; one
  experiment-wide cap with a spend log and exact-cent approval.
- **Draft runs could seed the confirmatory cache.** Approving a rubric only edits its status line, so draft
  runs now use a separate cache; every verdict records the answering model, rubric hash and time.
- **Suite A judges saw less than the labeller.** They now see the heading path too.

### 2026-10-23 — owner decisions, consistency check, freeze

- **Decisions (owner):** primary judge local qwen 7B (rubric v2) on both suites; hosted Haiku 4.5 as a
  secondary judge only, price checked on the provider's page and pinned ($1 / $5 per MTok); $10 cap for
  every hosted call together; a refusal is supported only when the passages really lack the answer; the 3
  pipeline-substituted refusals leave the primary B set (60), with all 63 as a sensitivity row; original
  gate alpha kept.
- **Consistency check found a real conflict.** A_v2 called a code example "a mention", but 11 of the 54
  suite-A positives name the setting only in a code example with prose saying what it is for, and the
  labeller counted those as documented. A_v2 now says so. Disclosed in PREREG as an edit made after
  reading labelled sections, before any judge output existed.
- **Found:** the primary judge model is also production-rag's `ollama-qwen` arm, so it grades 20 of its
  own 60 primary answers. Disclosed; per-arm agreement reported as a secondary row.
- **Hosted model:** Haiku 4.5, not the newer Haiku, because the newer one rejects a non-default
  temperature and every judge here runs at temperature 0.
- **Gate pairing:** the swap set now pairs with the main set answer slot by answer slot across all three
  arms (56 pairs), instead of one arm at a time (about 19 each, near the gate's detection floor).
- **Frozen** at `03820be`; rubric hashes in `results/rubric_hashes.txt`, checked by a test. Blank blind
  sheet committed before any judge run.

## Rejected approaches

| Approach | Why rejected |
|---|---|
| Fallback provider chain (as in production-rag) | in a judge comparison it silently swaps the model under test |
| Raw accuracy as the headline | suite A's majority class alone scores 0.711 |
| Dropping unparseable verdicts | flatters a judge that cannot answer; reported, and counted against it in strict kappa |
| Three-point verdict scale | kappa on fewer than 80 cases is too noisy to split three ways |

## Open questions

- [ ] Primary judge per suite, hosted model and spend cap (owner, in `PREREG.md`)
- [ ] How a correct refusal is labelled in suite B (7 of 63 are refusals)
- [ ] Which injected regression proves the gate: a worse model's answers, or answers swapped between questions
