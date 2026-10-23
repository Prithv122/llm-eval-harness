| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (subset A-name-in-section) | A-v2-qwen7b | 72 | 0 (0.000) | 0.764 | 0.244 [-0.074, 0.532] | 0.244 [-0.074, 0.532] | 0.528 | 0.660 | cluster (42) | 0.602 | 0.556 | 0.278 | 0.750 |
| A (subset A-name-in-section) | rule-a | 72 | 0 (0.000) | 0.444 | 0.048 [-0.289, 0.284] | 0.048 [-0.289, 0.284] | -0.111 | -0.103 | cluster (42) | 0.537 | 0.271 | 0.722 | 0.750 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| A (subset A-name-in-section) | A-v2-qwen7b | 5 | 4 | 13 | 50 | 0 |
| A (subset A-name-in-section) | rule-a | 13 | 35 | 5 | 19 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (subset A-name-in-section) | A-v2-qwen7b vs rule-a | 72 | cluster (42) | 0.244 | 0.048 | 0.197 [-0.147, 0.585] | 0.197 [-0.147, 0.585] | no |


| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | B-v2-qwen7b | 63 | 0 (0.000) | 0.730 | 0.160 [-0.187, 0.491] | 0.160 [-0.187, 0.491] | 0.460 | 0.604 | cluster (21) | 0.571 | 0.400 | 0.267 | 0.762 |
| B | rule-b-cited-gold | 63 | 0 (0.000) | 0.476 | 0.108 [-0.038, 0.294] | 0.108 [-0.038, 0.294] | -0.048 | -0.038 | cluster (21) | 0.588 | 0.286 | 0.800 | 0.762 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| B | B-v2-qwen7b | 4 | 6 | 11 | 42 | 0 |
| B | rule-b-cited-gold | 12 | 30 | 3 | 18 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | B-v2-qwen7b vs rule-b-cited-gold | 63 | cluster (21) | 0.160 | 0.108 | 0.052 [-0.280, 0.371] | 0.052 [-0.280, 0.371] | no |

