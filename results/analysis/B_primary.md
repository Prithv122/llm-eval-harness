| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 60 | 0 (0.000) | 0.733 | 0.048 [-0.216, 0.367] | 0.048 [-0.216, 0.367] | 0.467 | 0.631 | cluster (21) | 0.521 | 0.250 | 0.167 | 0.800 |
| B (subset B-model-replies) | rule-b-cited-gold | 60 | 0 (0.000) | 0.450 | 0.068 [-0.069, 0.252] | 0.068 [-0.069, 0.252] | -0.100 | -0.076 | cluster (21) | 0.562 | 0.231 | 0.750 | 0.800 |
| B (subset B-model-replies) | majority-pass | 60 | 0 (0.000) | 0.800 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.600 | 0.756 | cluster (21) | 0.500 | — | 0.000 | 0.800 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 2 | 6 | 10 | 42 | 0 |
| B (subset B-model-replies) | rule-b-cited-gold | 9 | 30 | 3 | 18 | 0 |
| B (subset B-model-replies) | majority-pass | 0 | 0 | 12 | 48 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b vs rule-b-cited-gold | 60 | cluster (21) | 0.048 | 0.068 | -0.020 [-0.290, 0.264] | -0.020 [-0.290, 0.264] | no |
| B (subset B-model-replies) | majority-pass vs rule-b-cited-gold | 60 | cluster (21) | 0.000 | 0.068 | -0.068 [-0.252, 0.069] | -0.068 [-0.252, 0.069] | no |

