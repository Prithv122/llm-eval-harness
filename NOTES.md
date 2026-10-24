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

### 2026-10-24 — labels in, primary judges run, verdict: not trustworthy on either suite

- **Labels:** 63 suite-B labels (48 supported, 15 not) arrived in a reformatted copy of the sheet whose header
  said an AI produced them; the owner states they labelled all 63 and used AI only to reformat. Checked that
  every item matches the sheet word for word, carried the marks across by item number, imported them, and
  recorded the provenance as PREREG amendment A1 before any judge call. The untouched original is kept outside
  the repo.
- **Runs:** A-v2-qwen7b (76), B-v2-qwen7b (63) and the swap set (56), 0 unparseable, 0 stops, 43 min total on
  the laptop GPU. Replay from a fresh clone reproduces all 195 verdicts byte for byte on label, raw reply,
  tokens, model and rubric hash.
- **Result:** A strict kappa 0.335 [0.036, 0.600], B 0.048 [-0.216, 0.367]; neither beats its rule. Both are
  "not trustworthy" under the frozen rule. The judge says "pass" far too easily on B (52 of 60) and misses 10
  of 12 unsupported answers. Raw agreement of 0.73-0.76 hides this because most answers are good.
- **The gate mechanism test passes cleanly** (0.911 -> 0.071 on swapped answers, p = 8.9e-14). So the judge
  separates on-topic from off-topic answers but not supported from subtly unsupported ones. That split is the
  most useful finding: the harness can tell which kind of regression a judge can gate.
- **Self-preference, exploratory:** the qwen judge passed 95% of qwen's own answers vs my 70%, and ranked its
  own model first where I rank it last.
- **Not done:** secondary judges (rubric v1, llama 3B, hosted Haiku under the $10 cap), the worse-model
  sensitivity gate, INTERVIEW, RESUME_BULLET, README section 7, ship gate.

### 2026-10-24 — local secondary judges: none beats its rule

- **Runs** (frozen protocol, clean tree at `04bf43e`, committed `3f03b4c`): rubric v1 x qwen 7B, then rubric v1
  and v2 x llama 3.2 3B, on A (76) and B (63). 417 of 417 verdicts, 0 unparseable, 0 provider errors, 0 stops,
  62 min (17:54-18:56 UTC). No hosted call, no label or rubric change.
- **Replay:** a fresh clone of `3f03b4c`, `cache import`, then `--replay` for all nine runs (these six, the two
  primaries and the swap set): 612 of 612 verdicts identical on label, raw reply, reason, tokens, model, rubric
  hash and timestamp, every call served from the bundle. The bundle holds 600 entries for 612 verdicts because
  each B run had 3 byte-identical prompts (cached hits), 4 B runs x 3 = 12.
- **Result:** on A the kappas are 0.183 (v1 qwen), 0.082 (v1 llama), 0.211 (v2 llama); on B 0.103, -0.017,
  0.048. No paired difference against the rule excludes 0. The primary verdict does not depend on which rubric
  or model was picked.
- **What I learned from it:** the two models fail in opposite directions. Qwen says "pass" to almost anything
  (v1 on A catches 3 of 22 bad with zero false alarms); llama 3B says "fail" to almost anything (passes 3 of 60
  B answers under v1). Raw agreement and "bad caught" each look good for one of them and mean nothing alone,
  which is why kappa is the headline. Rubric v2 helps both models on A (point estimate only).
- **Self-preference, again exploratory:** each judge ranks its own production-rag model first. For qwen it is
  real in size (95% vs my 70% on both rubrics); for llama it is one answer, so noise.
- **Hosted estimate** (computed offline from the rendered prompts with the harness's own bound, no provider
  built): worst case $0.24 (A v1), $0.31 (A v2), $0.70 (B v1), $0.75 (B v2), $2.00 summed as printed, against
  the $10 cap with $0 spent. Not run: needs the owner's approval of each printed figure.
- **Broken on the way, fixed:** `ruff format --check .` (a CI step) had failed since `04bf43e`: `A_primary.md`
  and `B_primary.md` each held one cp1252 dash byte, written by redirecting `evalh agree` on Windows, where
  Python's redirected output is not UTF-8. Re-encoded (one byte each, no content change). Redirect with
  `PYTHONUTF8=1` on Windows.

### 2026-10-25 — worse-model sensitivity gate; hosted run blocked by the key

- **Which pair.** PREREG section 7 says "a worse production-rag model" without naming it. My labels order the
  arms qwen-coder (19/21) > llama-3b (15/21) > qwen (14/21), so the baseline is qwen-coder and **both** worse arms
  are candidates; picking one after looking would be choosing the result. Primary judge, `gate-input --arm`, keyed
  by question, all 21 questions per arm, paired and band modes, identical rerun as the control.
- **Result:** passes in both modes on both candidates (llama-3b 2 regressed / 0 improved, p = 0.25; qwen 1 / 2,
  p = 0.875); the identical rerun passes. Pre-registered as allowed not to trip.
- **Reference with a perfect judge:** the same exact one-sided McNemar on my labels trips on qwen-coder -> qwen
  (5 / 0, p = 0.031), not on -> llama-3b (5 / 1, p = 0.109). The judge misses a real, detectable regression, and
  the one it misses is its own model's, where its pass rate rose. Consistent with the self-preference rows.
- **An error in the pre-registration, kept as written:** "cannot fire below 6 of 21" is the two-sided floor. The
  gate is one-sided: 5 regressed with 0 improved gives p = 1/32 = 0.031 and trips. The frozen text is unchanged;
  README states the correct floor. Nothing was decided on the wrong figure (the row was "may not trip" either way).
- **Hosted Haiku:** approved by the owner at the printed estimates. Attempt 1 stopped before any request: the
  `secrets` extra (keyring) was not installed in the environment. Attempt 2 got HTTP 400: the key is not scoped
  to a workspace, so the API wants an `anthropic-workspace-id` header. Both stopped at the first call with 0
  verdicts; the ledger books its worst case for an errored call ($0.0025 each, $0.0051 total), though a rejected
  request should not be billed. No code change: the fix is a workspace-scoped key for this project.
- **Attempt 3** (`06eca46`): the key stored for this project is byte-identical to the shared one (same hash),
  so the same 400. The owner chose to keep the key and send the workspace id instead.
- **Change** (`544fffb`): `AnthropicProvider` takes an optional `workspace_id`, falling back to
  `ANTHROPIC_WORKSPACE_ID` (environment, then credential store, like the key), and sends it as
  `anthropic-workspace-id` only when set, so requests without it are unchanged. It is not part of the cache key
  (it routes billing, not the reply), which a test checks, so replay is unaffected. 6 tests; local CI replay on
  a fresh clone of `544fffb`: ruff clean, 412 passed, coverage 93%, case counts and gate steps as the workflow.
- **Spend ceiling for the hosted runs: $2.00 cumulative** (owner, 2026-10-25), tighter than the $10 file cap,
  enforced with `--max-usd` set to what is left of $2.00 on each run.

### 2026-10-25 — hosted Haiku 4.5: the first judge to beat the rules, still not gate-worthy

- **Auth smoke test** (`27007c0`): one call, `--limit 1` (smoke tag, never a result), workspace header on, the
  owner's existing key: answered, parsed, $0.0005 by usage. Then the four approved runs from that clean tree, each
  with `--approve-usd` equal to its printed figure and `--max-usd` set to what was left of the $2.00 ceiling.
- **Runs** (`b67e8b1`): A-v1, A-v2, B-v1, B-v2, 278 of 278 verdicts, 0 provider errors, 0 stops, about 6 min,
  model `claude-haiku-4-5-20251001`. 2 unparseable on B-v2: a stray `"` before the closing brace, both meant
  "pass"; counted against the judge, no retry, as frozen. Haiku wraps its JSON in a code fence; the parser
  already handled that.
- **Spend:** $0.4811 for the four runs by usage, $0.0005 smoke, $0.0076 booked worst case for the three rejected
  calls; log total $0.4893, inside the $2.00 ceiling and the $10 cap. Run metadata reads higher ($0.4999)
  because it prices cached replies too; the spend log counts new calls only.
- **Replay:** fresh clone of `b67e8b1`, no key available, `cache import`, `--replay`: 278 of 278 identical on
  every content field and timestamp. Bundle 872 entries.
- **Result:** A 0.399 (v1) / 0.513 (v2), B 0.412 / 0.386 (parsed 0.439). Every paired difference against the rule
  is above 0, the only judge where that holds. No lower bound reaches 0.40 (best 0.241), so under the frozen
  rule it would still read "not trustworthy", and the pre-registered verdict, which rests on the primary judge
  only, is unchanged. Rubric v1 orders the three answer models exactly as my labels do.
- **How I read it:** the local 7B and 3B judges were the bottleneck, not the task: a stronger judge is clearly
  closer to me. Whether it is close enough needs more labelled cases; at n = 60-76 Haiku's CIs are +/-0.22 to +/-0.34 wide.
  That is the honest headline for the hosted run, and it is secondary.

### 2026-10-25 — final docs and ship gate (local; hosted CI not used, repo not published)

- **Docs:** README section 7 (conclusions: the frozen verdict first, Haiku as secondary; then the 100x changes),
  INTERVIEW (five answers and a pitch), RESUME_BULLET (two bullets, roles, keywords). `.env.example` now lists
  `ANTHROPIC_WORKSPACE_ID` and `SECRETS_SERVICE` and says no registered judge uses OpenRouter.
- **Ship gate on a fresh clone with a fresh install (`bb9eeb8`):** README "How to run" verbatim (`uv sync`,
  `pytest` 412 passed, `cases build --check` A=76 B=63 B_swap=56, rule `agree`, the README's mechanism example
  exits 1); then the CI workflow in order (`uv sync --all-groups`, `SECRETS_NO_KEYRING=1`): ruff check and format
  clean, 412 passed, coverage 93%, case counts, gate passes the identical rerun, gate exits 1 on the injected
  regression in paired and band mode.
- **Reproducibility:** `cache import` then `--replay` for all 13 judge runs: 890 of 890 verdicts identical on
  label, raw reply, reason, tokens, model, rubric hash and timestamp. All 10 agreement and rank tables in
  `results/analysis/` and all 5 gate inputs regenerate identically from the replayed verdicts (the cost tables
  carry wall-clock latency, so they are records, not replay outputs); the
  gate outputs reproduce (p = 8.882e-14, 0.25, 0.875); the per-arm table's point values recompute exactly. All 78
  three-decimal numbers in the README appear in a committed analysis table.
- **Security:** no real key in tracked files or in any commit of any branch (only the header name in code and
  fake test keys match); no `.env` tracked; no assistant-named file now or ever; `CLAUDE.md` ignored globally;
  attribution grep 0; one author. `pip-audit` 2.9.0 on the 48 locked packages: no known vulnerabilities.
- **Differences from the hosted runner:** Windows 11, not ubuntu; `--basetemp` in a scratch directory and
  `-p no:cacheprovider`; `UV_NO_CACHE=1`. Hosted Actions was not run: the repo is not published yet.

## Rejected approaches

| Approach | Why rejected |
|---|---|
| Fallback provider chain (as in production-rag) | in a judge comparison it silently swaps the model under test |
| Raw accuracy as the headline | suite A's majority class alone scores 0.711 |
| Dropping unparseable verdicts | flatters a judge that cannot answer; reported, and counted against it in strict kappa |
| Three-point verdict scale | kappa on fewer than 80 cases is too noisy to split three ways |

## Open questions

- [x] Primary judge per suite, hosted model and spend cap (owner, in `PREREG.md`): rubric v2 x qwen 7B per
  suite, `claude-haiku-4-5` as a secondary, $10 cap (section 3 and 8); the owner later held hosted runs to $2.00
- [x] How a correct refusal is labelled in suite B (7 of 63 are refusals): supported only when the passages do not
  contain the answer (`PREREG.md` section 2)
- [x] Which injected regression proves the gate: answers swapped between questions is the mechanism test; a worse
  model's answers is a sensitivity row allowed not to trip (`PREREG.md` section 7)
