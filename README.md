# LLM Eval Harness

> Treat the LLM judge as a model under test: measure its agreement with human labels, then gate CI on it only if it earns it.

**Status:** pre-registered (`PREREG.md`, frozen before any judge call), run on the primary judge and on every
pre-registered secondary judge (890 verdicts, all replayable).
**Result: on both tasks the LLM judge is not trustworthy enough to gate CI; the gate stays deterministic.** The
same judge does reliably catch gross failures (answers swapped between questions). The local secondary judges
(rubric v1, `llama3.2:3b` on both rubrics) do no better: none of the six beats its rule. Hosted Haiku 4.5 (a
secondary judge, $0.48) is the first to beat the rule on both tasks, but its kappa lower bounds stay below 0.40, so
it is not gate-worthy at these sample sizes either. Swapping in a worse answer model does not trip the gate, though
a perfect judge would have caught one of the two. Every number below replays offline from the committed bundle.
**Stack:** Python 3.12 · stdlib `urllib` providers (local Ollama, one hosted judge) · content-addressed
response cache with offline replay · numpy bootstrap · pytest · ruff. Not deployed: it is a measurement tool.

---

## 1. The problem

Teams gate prompt and model changes on an LLM judge ("is this answer grounded?") that nobody has checked
against a person. If the judge agrees with humans only by chance, every green CI run is noise. This
harness asks the question first, per task: does the judge agree with a human well enough (Cohen's kappa,
with a confidence interval) to be trusted as a gate, and does it beat a simple deterministic rule? Only a
judge that passes becomes the CI regression gate, with its token, latency and dollar cost on record.

## 2. The data

Two human-labelled suites from my own shipped projects. They are different tasks and are **never pooled**.

| | Suite A: documents-setting | Suite B: answer-grounded |
|---|---|---|
| Source | [structured-extract](https://github.com/Prithv122/structured-extract): my hand labels of which DuckDB settings each documentation section documents | [production-rag](https://github.com/Prithv122/production-rag): answers from 3 local models to the 21 questions whose gold evidence I verified |
| Case | (section, setting name): does the section *document* the setting or only mention it? | (question, the passages the model saw, its answer): is the answer supported? |
| Size | 76 cases from 45 sections: 54 documents, 22 cross-referenced | 63 = 21 questions x 3 models (7 are refusals) |
| Human label | existing, written for structured-extract | written for this project from a blind, shuffled sheet before any judge ran ([provenance note](PREREG.md#amendments)) |
| Licence | DuckDB docs, MIT | dbt and Dagster docs, Apache-2.0 |

Vendored copies, source commits and filters are in [`data/SOURCES.md`](data/SOURCES.md). production-rag's
`cited_gold` flag is a rule-derived secondary label and is never called human ground truth here.

## 3. Architecture

```mermaid
flowchart LR
    S[Vendored suites] --> C[cases build: A=76, B=63]
    C --> W[worksheet: blind labels for B]
    C --> J[judge run]
    R[rubrics/*.md] --> J
    J --> P["CachedProvider (replay) -> spend guard -> Ollama / hosted"]
    J --> V[results/verdicts/*.jsonl]
    W --> AG
    V --> AG[agree: kappa + bootstrap CI]
    V --> CO[cost: tokens, latency, USD]
    V --> G[gate: pass-rate regression]
```

`src/evalh/`: `cases.py` loaders · `baselines.py` rule judges · `judges.py` rubric and fake judges ·
`providers.py` / `cache.py` (vendored from production-rag, minus its fallback chain) · `ledger.py` prices
and the spend guard · `runner.py` · `stats.py` · `gate.py` · `report.py` · `cli.py`.

## 4. Key decisions & tradeoffs

| Decision | Chose | Over | Why |
|---|---|---|---|
| What "good judge" means | Cohen's kappa with a 95% bootstrap CI, bar on the lower bound | raw accuracy | Suite A is 71% one class; a judge that always says "documents" scores 0.711 accuracy and kappa 0 |
| Unparseable verdicts | own column; primary metric counts them as disagreements ("strict kappa") | dropping them or coercing to a class | a judge that cannot answer cannot gate; dropping them flatters it |
| Baselines | majority class and a deterministic rule per suite | judge-vs-judge only | if no LLM judge beats the rule, the gate should be the rule |
| Judge stack | cache outermost, then spend guard, then the model; no fallback | production-rag's fallback chain | a silent fallback would attribute one model's verdicts to another |
| Hosted spend | worst-case estimate (UTF-8 bytes bound tokens), explicit approval of that figure, hard cap that stops the run | a soft budget warning | an upper bound needs no tokenizer and fails in the safe direction |
| Primary judge | one rubric x model per suite, fixed in `PREREG.md` before any run | best of six | picking the best of six after the fact inflates kappa |

## 5. Results

Primary judge `qwen2.5:7b-instruct-q3_K_M` with rubric v2, temperature 0, fixed in `PREREG.md` before any run.
Strict kappa counts an unparseable verdict as a disagreement (there were none). CIs are 95% cluster bootstraps
(whole sections for A, whole questions for B), 10,000 resamples, seed 42. Small samples: at n = 60-76 with
clustered cases every kappa CI is about +/-0.3 wide.

**Agreement with my labels**

| Suite | Judge | n | Raw agreement | Strict kappa [95% CI] | Bad cases caught | Verdict (pre-registered rule) |
|---|---|---|---|---|---|---|
| A: documents-setting | LLM judge | 76 | 0.763 | 0.335 [0.036, 0.600] | 8 of 22 | **not trustworthy** (lower bound <= 0.40) |
| A | rule: name in a table row or backticked | 76 | 0.474 | 0.089 [-0.255, 0.331] | 17 of 22 | baseline |
| A | majority class | 76 | 0.711 | 0.000 | 0 of 22 | baseline |
| B: answer-grounded | LLM judge | 60 | 0.733 | 0.048 [-0.216, 0.367] | 2 of 12 | **not trustworthy** |
| B | rule: production-rag's `cited_gold` | 60 | 0.450 | 0.068 [-0.069, 0.252] | 9 of 12 | baseline |
| B | majority class | 60 | 0.800 | 0.000 | 0 of 12 | baseline |

**Does the judge beat the rule?** No, on either suite. Paired difference in strict kappa (judge minus rule):
A +0.246 [-0.078, 0.619], B -0.020 [-0.290, 0.264]. On B the judge passes 52 of 60 answers and misses 10 of
the 12 I marked unsupported. Raw agreement looks respectable (0.73-0.76) only because most answers are good.

**Sensitivity rows** (pre-registered, never replacing the primary): A without the 4 trivial negatives
(n = 72) 0.244 [-0.074, 0.532]; B with all 63 answers, including the 3 refusals production-rag substituted for
replies it could not parse, 0.160 [-0.187, 0.491]. Same verdict.

**The gate still works for gross failures.** Mechanism test: the same judge on the 56 non-refusal answers vs the
same slots with each answer moved to a different question (unsupported by construction). Pass rate 0.911 ->
0.071; 48 slots regressed, 1 improved; exact paired McNemar p = 8.9e-14, so the gate fails as it must, in both
the paired and the band mode, and passes an identical rerun. What the judge cannot do is the subtle part: an
answer that is on-topic but adds one claim the passages do not support.

**A real model regression does not trip it** (pre-registered sensitivity row, allowed not to trip). Baseline: the
answer model my labels rate best (`qwen-coder`, 19 of 21 supported); candidates: both worse models, so no pair was
picked after the fact. Same primary judge, paired by question, n = 21:

| Candidate | My labels: regressed / improved, p | Judge: regressed / improved, p | Judge's gate |
|---|---|---|---|
| `llama-3b` (15 of 21) | 5 / 1, p = 0.109 | 2 / 0, p = 0.25 | pass |
| `qwen` (14 of 21) | 5 / 0, p = 0.031 | 1 / 2, p = 0.875 | pass |

With my labels the `qwen` regression would have tripped the gate; the judge saw the opposite (its pass rate *rose*,
0.857 -> 0.905), and `qwen` is the judge's own model. So this gate catches answers moved to the wrong question,
but not a model that is worse in the subtle, unsupported-claim way. (The pre-registration put the trip floor at 6
of 21; that is the two-sided figure. The gate is one-sided, where 5 of 5 already gives p = 0.031.)

**Exploratory: the judge favours its own answers.** The judge model is also one of the three production-rag
answerers. I passed 70% of its answers (the lowest of the three); it passed 95% of them and ranked its own model
first, where my labels rank it last (Kendall tau -0.33 over 3 models). n = 20 per model, so this is a warning
sign, not a measurement.

**Secondary judges** (pre-registered as reported, not confirmatory; no verdict rests on them). Same cases and
settings. Local: 417 verdicts, 0 unparseable, 0 provider errors. Hosted `claude-haiku-4-5` (snapshot
`20251001`): 278 verdicts, 2 unparseable (malformed JSON, counted against it), 0 provider errors. Strict kappa
[95% CI]; ✔ marks a judge whose paired difference against the rule has a CI above 0:

| Judge | Suite A (n = 76) | Bad caught | Suite B (n = 60) | Bad caught | Passes on B |
|---|---|---|---|---|---|
| rubric v2 x qwen 7B (primary) | 0.335 [0.036, 0.600] | 8 of 22 | 0.048 [-0.216, 0.367] | 2 of 12 | 52 of 60 |
| rubric v1 x qwen 7B | 0.183 [0.000, 0.388] | 3 of 22 | 0.103 [-0.184, 0.426] | 2 of 12 | 54 of 60 |
| rubric v1 x llama 3B | 0.082 [-0.048, 0.203] | 19 of 22 | -0.017 [-0.067, 0.000] | 11 of 12 | 3 of 60 |
| rubric v2 x llama 3B | 0.211 [0.009, 0.386] | 15 of 22 | 0.048 [-0.032, 0.146] | 11 of 12 | 10 of 60 |
| rubric v1 x Haiku 4.5 | 0.399 [0.177, 0.612] ✔ | 7 of 22 | 0.412 [0.030, 0.712] ✔ | 7 of 12 | 46 of 60 |
| rubric v2 x Haiku 4.5 | 0.513 [0.241, 0.734] ✔ | 12 of 22 | 0.386 [0.067, 0.661] ✔ | 8 of 12 | 42 of 60 |

**Haiku is the only judge that beats the rules**, on both suites and both rubrics (difference vs the rule: A
+0.310 [0.019, 0.655] and +0.424 [0.135, 0.776]; B +0.344 [0.051, 0.576] and +0.318 [0.082, 0.539]). It also orders
production-rag's three models as my labels do with rubric v1. It is still not gate-worthy: under the pre-registered
rule a lower bound of 0.40 or less means "not trustworthy", and Haiku's best is 0.241. Two of its four rule
comparisons clear 0 by less than 0.06, and these are 4 of 10 secondary comparisons, so I read it as "a stronger
model is clearly closer; more labelled cases would be needed to know if it is close enough", not as a measured
pass. Strict and parsed-only kappa are equal everywhere except B-v2, where parsed-only is 0.439 [0.095, 0.724]:
its 2 malformed replies stay counted as failures in the strict figure.

None of the local judges beats its rule (every paired difference CI includes 0) and none has a lower bound near
0.60, so the primary result does not hinge on the local rubric or model chosen. The two local models fail in
opposite directions: qwen passes almost everything, llama 3B fails almost everything (it flags 46 of 48 good B
answers under v1), so llama's high "bad caught" is a side effect of rejecting everything, not discrimination.
Rubric v2 has the higher kappa on A for all three models (point estimates; the CIs overlap). On B, each local
judge ranks its own production-rag model first: for qwen by a wide margin (95% passed on both rubrics vs my 70%),
for llama by at most one answer, which is noise.

**Cost.** Local, so $0. Mean latency per case on a 4 GB laptop GPU: 10.7 s (A), 17.3 s (B), p95 14.5 s / 33.7 s
for the primary judge; llama 3B takes about half as long (5.3-10.1 s mean). Hosted Haiku 4.5: **$0.48 for all
four runs** by recorded usage (278 calls; $0.07-0.31 per 100 cases, B costs more because its prompts carry the
passages), 1.2-1.5 s mean latency. The printed worst case was $2.00; the run used about a quarter of it. The
spend log books $0.4893 in all: the $0.48 used plus a $0.0005 smoke call and $0.0076 of worst-case charges for
three calls the API rejected before the workspace header existed (booked by the guard; a rejected request should
not be billed).

Tables: `results/analysis/`. Verdicts with the model, rubric hash and timestamps: `results/verdicts/`.

## 6. How to run

Prerequisites: [uv](https://docs.astral.sh/uv/). Replay and tests need no key, no network and no model.

```bash
git clone https://github.com/Prithv122/llm-eval-harness.git
cd llm-eval-harness
uv sync
uv run pytest
uv run evalh cases build --check
uv run evalh agree --suite A --judge rule-a --judge majority-pass
```

Every command reads and writes files in the repo, so each step can be inspected and re-run alone.

| Step | Command | What it does |
|---|---|---|
| Cases | `evalh cases build [--check]` | builds `data/cases/{A,B,B_swap}.jsonl` (A=76, B=63, B_swap=56); `--check` compares all three files with a fresh build and writes nothing. B_swap is suite B with every answer moved to another question, so it is unsupported by construction |
| Labels | `evalh worksheet`, then `evalh worksheet import` | writes the blind sheet for B, a blank `labels/answer_labels.jsonl` and `labels/item_map.json` (item id to case id); `import` copies the marks back. Re-run `cases build` afterwards |
| Judge | `evalh judge run --suite {A,B} --judge ID` | writes `results/verdicts/<suite>/<judge>.jsonl` plus a meta file. `--set swap` judges B_swap (tag `swap`), `--subset NAME` a sensitivity subset, `--limit N` a smoke run (tag `smoke`, never a result), `--replay` answers from the cache only and a miss stops the run |
| Draft rubrics | `--allow-draft` | a rubric whose first line is not `status: approved` is a draft: a live call is refused without the flag, and with it the verdicts go to `results/drafts/` and the cache to `.cache/llm-draft`; neither is ever read as a result |
| Hosted judge | `--approve-usd X` and optionally `--max-usd Y` | needs a pinned price in `pricing.json` and `max_usd_total` in `experiment.json` (the cap for every hosted call together). The run prints its worst-case estimate, the cap, what `results/spend.jsonl` already holds and what remains, and starts only when `X` equals the printed estimate to the cent. `--max-usd` is an optional tighter cap for one run; reaching either cap stops the run and is recorded, never switching model |
| Agreement | `evalh agree --suite S --judge ID [--judge ID2] [--vs ID] [--set swap] [--subset NAME]` | strict and parsed kappa, PABAK, AC1, bad-class precision and recall and the confusion table. The CI is a cluster bootstrap (whole sections for A, whole questions for B; `--no-cluster` resamples single cases). `--vs` adds a paired kappa-difference table against another judge, for example a rule. Refuses a run that did not complete unless `--allow-partial` |
| Rank | `evalh rank --judge ID` | suite B: pass rate per production-rag arm by the judge and by the human labels on the same cases, the two orderings and Kendall tau. With 3 arms only an exact match and the sign mean anything |
| Cost | `evalh cost --suite S --judge ID` | tokens, latency and dollar cost per 100 cases from the recorded verdicts |
| Gate | `evalh gate-input ... --out run.json`, then `evalh gate --baseline a.json --candidate b.json` | `gate-input` turns one judge's verdicts into a run file (rubric hash and model come from the verdicts); `--arm ARM` keeps one arm and keys the cases by question, so two arms can be compared. `gate` is a paired exact McNemar test by default (`--mode band` for the bootstrap band), exit 0 pass, 1 regression, 2 invalid input |

The mechanism test is the swapped set against the main run of the same arm, both keyed by question and
judged by the same judge. It must trip, and an identical rerun must pass:

```bash
uv run evalh gate-input --suite B --judge rule-b-cited-gold --arm ollama-qwen --exclude-refusals --out base.json
uv run evalh gate-input --suite B --judge rule-b-cited-gold --arm ollama-qwen --set swap --out cand.json
uv run evalh gate --baseline base.json --candidate cand.json
```

Live judge runs need [Ollama](https://ollama.com) with `qwen2.5:7b-instruct-q3_K_M` and `llama3.2:3b`, or,
for the hosted judge, `ANTHROPIC_API_KEY` in the environment (plus `ANTHROPIC_WORKSPACE_ID` if the key is not
scoped to a workspace; both can also come from the OS credential store with the `secrets` extra and
`SECRETS_SERVICE`). The committed replay bundle
(`evalh cache import`) answers every judge call offline.

## 7. What I'd change at 100x scale

**What the results say, first.**

- **The pre-registered verdict: the primary judge fails.** On both tasks the lower bound of its strict kappa is
  at or below 0.40 (A 0.335 [0.036, 0.600], B 0.048 [-0.216, 0.367]) and it does not beat the deterministic rule.
  Under the frozen decision rule it is not trustworthy enough to gate CI, and the gate stays deterministic. Nothing
  below changes that: the verdict rests on the primary judge only.
- **A stronger judge does better, but not well enough.** Hosted Haiku 4.5, a secondary judge, is the only one of
  the eight to beat both rules (A 0.513 [0.241, 0.734] with rubric v2; B 0.412 [0.030, 0.712] with v1, and with v2
  0.386 strict / 0.439 parsed-only, its 2 malformed replies kept as failures). None of its lower bounds reaches
  0.40, so the same rule would call it "not trustworthy" too. The small local judges were the bottleneck; whether a
  strong judge is good enough is not settled at n = 60-76.
- **What a judge-based gate can and cannot catch.** It catches gross failures (answers moved to the wrong
  question: 0.911 -> 0.071, p = 8.9e-14). It misses a subtly worse model: my labels would have tripped the gate on
  `qwen-coder -> qwen` (p = 0.031); the judge, which is `qwen`, saw its own model improve.
- **Cost is not the obstacle.** All four hosted runs cost $0.48 by usage ($0.4893 booked, which includes a
  worst-case charge for three rejected calls). Labelled cases are the scarce input, not dollars.

**What I'd change with 100x the cases and users.**

| Change | Why |
|---|---|
| Label far more cases per task, with a second labeller on a shared subset | the CI half-width shrinks roughly with 1/sqrt(n): getting from about +/-0.3 to +/-0.1 takes roughly 9x the cases, and a second labeller gives the human-human kappa, the ceiling any judge is measured against |
| Never let a model judge its own outputs | the self-preference rows (qwen passed 95% of its own answers vs my 70%) and the missed `qwen` regression both come from that overlap |
| Rule first, judge on the remainder | the rules catch most bad cases but flag too many good ones; send only what the rule flags to a strong judge, and measure that cascade against the labels |
| Constrained JSON output (tool use or a schema) for hosted judges | removes malformed replies like Haiku's two; a protocol change, so it would be a new registered run, not a patch to this one |
| Batch API and prompt caching for hosted runs, per-team spend ledgers | halves the price of bulk runs; the spend log and exact-cent approval already scale, a shared ledger is the missing piece |
| Re-measure agreement whenever the judge snapshot changes | the gate already refuses a changed rubric hash or model; at scale a new snapshot (`claude-haiku-4-5-20251001` here) should trigger a re-run on the frozen label set before it can gate |
| An object store in place of the JSONL replay bundle | 872 entries is fine in git; 100x is not, but the content-addressed keys carry over unchanged |

---

## References

- Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement* 20(1).
- Landis, J. R., and Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics* 33(1).
