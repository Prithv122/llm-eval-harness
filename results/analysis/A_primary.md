| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 76 | 0 (0.000) | 0.763 | 0.335 [0.036, 0.600] | 0.335 [0.036, 0.600] | 0.526 | 0.637 | cluster (45) | 0.645 | 0.667 | 0.364 | 0.711 |
| A | rule-a | 76 | 0 (0.000) | 0.474 | 0.089 [-0.255, 0.331] | 0.089 [-0.255, 0.331] | -0.053 | -0.052 | cluster (45) | 0.562 | 0.327 | 0.773 | 0.711 |
| A | majority-pass | 76 | 0 (0.000) | 0.711 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.421 | 0.615 | cluster (45) | 0.500 | — | 0.000 | 0.711 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 8 | 4 | 14 | 50 | 0 |
| A | rule-a | 17 | 35 | 5 | 19 | 0 |
| A | majority-pass | 0 | 0 | 22 | 54 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b vs rule-a | 76 | cluster (45) | 0.335 | 0.089 | 0.246 [-0.078, 0.619] | 0.246 [-0.078, 0.619] | no |
| A | majority-pass vs rule-a | 76 | cluster (45) | 0.000 | 0.089 | -0.089 [-0.331, 0.255] | -0.089 [-0.331, 0.255] | no |

