Secondary judges (PREREG section 3: reported, not confirmatory; no verdict rests on them). Run at `04bf43e`, committed `3f03b4c`; strict kappa, cluster bootstrap, 10,000 resamples, seed 42. The primary judge is repeated for reference.

| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 76 | 0 (0.000) | 0.763 | 0.335 [0.036, 0.600] | 0.335 [0.036, 0.600] | 0.526 | 0.637 | cluster (45) | 0.645 | 0.667 | 0.364 | 0.711 |
| A | A-v1-qwen7b | 76 | 0 (0.000) | 0.750 | 0.183 [0.000, 0.388] | 0.183 [0.000, 0.388] | 0.500 | 0.655 | cluster (45) | 0.568 | 1.000 | 0.136 | 0.711 |
| A | A-v1-llama3b | 76 | 0 (0.000) | 0.434 | 0.082 [-0.048, 0.203] | 0.082 [-0.048, 0.203] | -0.132 | -0.127 | cluster (45) | 0.561 | 0.322 | 0.864 | 0.711 |
| A | A-v2-llama3b | 76 | 0 (0.000) | 0.605 | 0.211 [0.009, 0.386] | 0.211 [0.009, 0.386] | 0.211 | 0.244 | cluster (45) | 0.628 | 0.395 | 0.682 | 0.711 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 8 | 4 | 14 | 50 | 0 |
| A | A-v1-qwen7b | 3 | 0 | 19 | 54 | 0 |
| A | A-v1-llama3b | 19 | 40 | 3 | 14 | 0 |
| A | A-v2-llama3b | 15 | 23 | 7 | 31 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b vs rule-a | 76 | cluster (45) | 0.335 | 0.089 | 0.246 [-0.078, 0.619] | 0.246 [-0.078, 0.619] | no |
| A | A-v1-qwen7b vs rule-a | 76 | cluster (45) | 0.183 | 0.089 | 0.095 [-0.206, 0.470] | 0.095 [-0.206, 0.470] | no |
| A | A-v1-llama3b vs rule-a | 76 | cluster (45) | 0.082 | 0.089 | -0.007 [-0.230, 0.332] | -0.007 [-0.230, 0.332] | no |
| A | A-v2-llama3b vs rule-a | 76 | cluster (45) | 0.211 | 0.089 | 0.122 [-0.164, 0.512] | 0.122 [-0.164, 0.512] | no |

