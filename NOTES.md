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
- **Baseline:** rule A (name in a table row or backticked at line start) gets kappa 0.089 [-0.072, 0.247]
  on suite A. The bar an LLM judge has to clear is low; the 0.60 lower bound is not.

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
