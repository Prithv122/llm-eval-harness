# LLM Eval Harness

> Treat the LLM judge as a model under test: measure its agreement with human labels, then gate CI on it only if it earns it.

**Status:** harness built, independently reviewed and tested; **no LLM judge has been run yet.** The rubrics are drafts and the
pre-registration (`PREREG.md`) is frozen before the first live call. The only numbers below are from
deterministic baselines.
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
| Human label | existing, written for structured-extract | written blind for this project (`evalh worksheet`), before any judge verdict on B is viewed |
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
| Hosted spend | worst-case estimate (characters bound tokens), explicit approval of that figure, hard cap that stops the run | a soft budget warning | an upper bound needs no tokenizer and fails in the safe direction |
| Primary judge | one rubric x model per suite, fixed in `PREREG.md` before any run | best of six | picking the best of six after the fact inflates kappa |

## 5. Results

**No LLM judge has been run yet.** Deterministic baselines on suite A (cluster bootstrap over the 45 sections, 10,000 resamples, seed 42):

| Judge | Raw agreement | Kappa [95% CI] | Bad-class recall |
|---|---|---|---|
| Majority class ("documents") | 0.711 | 0.000 | 0.000 |
| Rule A: name in a table row or backticked at line start | 0.474 | 0.089 [-0.255, 0.331] | 0.773 |

Suite B has no human labels yet. At n = 76 and 63, with cases clustered by section or question, a kappa CI is roughly +/-0.3 wide; that is stated next
to every kappa once judges have run.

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
for the hosted judge, `ANTHROPIC_API_KEY` in the environment. The committed replay bundle
(`evalh cache import`) answers every judge call offline.

## 7. What I'd change at 100x scale

_Written after the results._

---

## References

- Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement* 20(1).
- Landis, J. R., and Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics* 33(1).
