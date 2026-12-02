# Resume Bullets — LLM Eval Harness

Form: **action → technical specifics → measured outcome.** Numbers or it doesn't go on the resume.

---

## Bullets

- Built an LLM-as-judge evaluation harness that tests a judge against human labels before it may gate CI: a
  frozen pre-registration, Cohen's kappa with cluster-bootstrap CIs against deterministic baselines, and a paired
  exact-McNemar regression gate. Across 890 verdicts (612 local, 278 hosted), the pre-registered local 7B judge was
  not trustworthy on either task (kappa 0.335 and 0.048, neither beating its rule), so the gate stayed deterministic.
- Showed that a hosted judge (Claude Haiku 4.5) beats both rule baselines (kappa 0.513 and 0.412) for $0.48 but
  still misses the 0.40 lower-bound bar, and that the judge-based gate catches swapped answers (pass rate
  0.911 -> 0.071, p = 8.9e-14) yet misses a worse model that the human labels flag (p = 0.031); all 890 verdicts
  replay byte for byte offline from a fresh clone.

**Shorter variant (one line):** Built a pre-registered LLM-judge evaluation harness (kappa with cluster bootstrap,
McNemar gate, spend-capped hosted runs, offline replay); found neither a local 7B nor Claude Haiku 4.5 reliable
enough to gate CI on 60-76 human-labelled cases, while the deterministic rule held.

## Which roles this supports

- [x] Data Scientist / ML — agreement statistics, cluster bootstrap, paired tests, pre-registration, sensitivity analysis
- [x] AI Engineer (LLM/NLP/CV) — LLM-as-judge, rubric design, provider abstraction, replay cache, cost and latency ledger
- [ ] Data Engineer
- [x] Data Analyst / Python Developer — Python CLI, tests and CI, reproducible analysis tables

## Keywords this project earns

_Only list what you actually used and could be questioned on._

LLM-as-judge · LLM evaluation · Cohen's kappa · PABAK / Gwet's AC1 · cluster bootstrap · exact McNemar test ·
pre-registration · regression gate in CI · deterministic baselines · self-preference bias · Ollama ·
Anthropic Messages API · content-addressed response cache and offline replay · spend guard with hard cap ·
Python 3.12 · uv · pytest · ruff · GitHub Actions

---

### Bad vs good

❌ "Built a machine learning model to predict customer churn using Python."
✅ "Built a churn classifier on 240k accounts (LightGBM, 1:40 class imbalance) with isotonic calibration and cost-sensitive thresholding, lifting precision@10% from 0.31 to 0.58 over the business's existing rules baseline."

The second one is answerable in an interview. The first invites the question you can't answer.
