# LLM Eval Harness

> Treat the LLM judge as a model under test: measure its agreement with human labels, then gate CI on it only if it earns it.

**Status:** harness built and tested; **no LLM judge has been run yet.** The rubrics are drafts and the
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

**No LLM judge has been run yet.** Deterministic baselines on suite A (10,000 bootstrap resamples, seed 42):

| Judge | Raw agreement | Kappa [95% CI] | Bad-class recall |
|---|---|---|---|
| Majority class ("documents") | 0.711 | 0.000 | 0.000 |
| Rule A: name in a table row or backticked at line start | 0.474 | 0.089 [-0.072, 0.247] | 0.773 |

Suite B has no human labels yet. At n = 76 and 63, a kappa CI is roughly +/-0.2 wide; that is stated next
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

Live judge runs need [Ollama](https://ollama.com) with `qwen2.5:7b-instruct-q3_K_M` and `llama3.2:3b`, or,
for the hosted judge, `ANTHROPIC_API_KEY` in the environment, a pinned price in `pricing.json`, and
`--max-usd` plus `--approve-usd` equal to the printed worst-case estimate.

## 7. What I'd change at 100x scale

_Written after the results._

---

## References

- Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement* 20(1).
- Landis, J. R., and Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics* 33(1).
