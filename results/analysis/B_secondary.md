Secondary judges (PREREG section 3: reported, not confirmatory; no verdict rests on them). Run at `04bf43e`, committed `3f03b4c`; strict kappa, cluster bootstrap, 10,000 resamples, seed 42. The primary judge is repeated for reference.

| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 60 | 0 (0.000) | 0.733 | 0.048 [-0.216, 0.367] | 0.048 [-0.216, 0.367] | 0.467 | 0.631 | cluster (21) | 0.521 | 0.250 | 0.167 | 0.800 |
| B (subset B-model-replies) | B-v1-qwen7b | 60 | 0 (0.000) | 0.767 | 0.103 [-0.184, 0.426] | 0.103 [-0.184, 0.426] | 0.533 | 0.687 | cluster (21) | 0.542 | 0.333 | 0.167 | 0.800 |
| B (subset B-model-replies) | B-v1-llama3b | 60 | 0 (0.000) | 0.217 | -0.017 [-0.067, 0.000] | -0.017 [-0.067, 0.000] | -0.567 | -0.532 | cluster (21) | 0.479 | 0.193 | 0.917 | 0.800 |
| B (subset B-model-replies) | B-v2-llama3b | 60 | 0 (0.000) | 0.333 | 0.048 [-0.032, 0.146] | 0.048 [-0.032, 0.146] | -0.333 | -0.332 | cluster (21) | 0.552 | 0.220 | 0.917 | 0.800 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 2 | 6 | 10 | 42 | 0 |
| B (subset B-model-replies) | B-v1-qwen7b | 2 | 4 | 10 | 44 | 0 |
| B (subset B-model-replies) | B-v1-llama3b | 11 | 46 | 1 | 2 | 0 |
| B (subset B-model-replies) | B-v2-llama3b | 11 | 39 | 1 | 9 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b vs rule-b-cited-gold | 60 | cluster (21) | 0.048 | 0.068 | -0.020 [-0.290, 0.264] | -0.020 [-0.290, 0.264] | no |
| B (subset B-model-replies) | B-v1-qwen7b vs rule-b-cited-gold | 60 | cluster (21) | 0.103 | 0.068 | 0.035 [-0.255, 0.321] | 0.035 [-0.255, 0.321] | no |
| B (subset B-model-replies) | B-v1-llama3b vs rule-b-cited-gold | 60 | cluster (21) | -0.017 | 0.068 | -0.085 [-0.259, 0.061] | -0.085 [-0.259, 0.061] | no |
| B (subset B-model-replies) | B-v2-llama3b vs rule-b-cited-gold | 60 | cluster (21) | 0.048 | 0.068 | -0.020 [-0.176, 0.128] | -0.020 [-0.176, 0.128] | no |

