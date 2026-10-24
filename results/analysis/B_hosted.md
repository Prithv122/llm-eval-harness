Hosted secondary judge (PREREG section 3: reported, not confirmatory; no verdict rests on it). claude-haiku-4-5 (snapshot claude-haiku-4-5-20251001), run at `27007c0`, committed `b67e8b1`; strict kappa, cluster bootstrap, 10,000 resamples, seed 42. The primary judge is repeated for reference.

| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 60 | 0 (0.000) | 0.733 | 0.048 [-0.216, 0.367] | 0.048 [-0.216, 0.367] | 0.467 | 0.631 | cluster (21) | 0.521 | 0.250 | 0.167 | 0.800 |
| B (subset B-model-replies) | B-v1-haiku | 60 | 0 (0.000) | 0.800 | 0.412 [0.030, 0.712] | 0.412 [0.030, 0.712] | 0.600 | 0.697 | cluster (21) | 0.719 | 0.500 | 0.583 | 0.800 |
| B (subset B-model-replies) | B-v2-haiku | 60 | 2 (0.033) | 0.793 | 0.386 [0.067, 0.661] | 0.439 [0.095, 0.724] | 0.586 | 0.674 | cluster (21) | 0.746 | 0.500 | 0.667 | 0.800 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b | 2 | 6 | 10 | 42 | 0 |
| B (subset B-model-replies) | B-v1-haiku | 7 | 7 | 5 | 41 | 0 |
| B (subset B-model-replies) | B-v2-haiku | 8 | 8 | 4 | 38 | 2 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B (subset B-model-replies) | B-v2-qwen7b vs rule-b-cited-gold | 60 | cluster (21) | 0.048 | 0.068 | -0.020 [-0.290, 0.264] | -0.020 [-0.290, 0.264] | no |
| B (subset B-model-replies) | B-v1-haiku vs rule-b-cited-gold | 60 | cluster (21) | 0.412 | 0.068 | 0.344 [0.051, 0.576] | 0.344 [0.051, 0.576] | yes |
| B (subset B-model-replies) | B-v2-haiku vs rule-b-cited-gold | 60 | cluster (21) | 0.386 | 0.068 | 0.318 [0.082, 0.539] | 0.371 [0.112, 0.596] | yes |

