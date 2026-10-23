Secondary (PREREG section 6): B-v2-qwen7b agreement per production-rag arm, primary set, cluster bootstrap by qid, 10,000 resamples, seed 42.
The judge model is the ollama-qwen arm's own model.

| Arm | n | human bad | judge pass rate | raw agreement | strict kappa [95% CI] |
|---|---|---|---|---|---|
| ollama-qwen | 20 | 6 | 0.950 | 0.650 | -0.094 [-0.266, 0.000] |
| ollama-qwen-coder | 21 | 2 | 0.857 | 0.857 | 0.323 [-0.129, 0.859] |
| ollama-llama-3b | 19 | 4 | 0.789 | 0.684 | 0.050 [-0.305, 0.513] |
