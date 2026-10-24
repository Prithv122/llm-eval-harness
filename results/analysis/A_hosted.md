Hosted secondary judge (PREREG section 3: reported, not confirmatory; no verdict rests on it). claude-haiku-4-5 (snapshot claude-haiku-4-5-20251001), run at `27007c0`, committed `b67e8b1`; strict kappa, cluster bootstrap, 10,000 resamples, seed 42. The primary judge is repeated for reference.

| Suite | Judge | n | Unparseable | Raw agreement | Strict kappa (primary) [95% CI] | Kappa, parsed [95% CI] | PABAK | Gwet AC1 | CI resampling | Balanced acc. | Bad precision | Bad recall | Majority baseline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 76 | 0 (0.000) | 0.763 | 0.335 [0.036, 0.600] | 0.335 [0.036, 0.600] | 0.526 | 0.637 | cluster (45) | 0.645 | 0.667 | 0.364 | 0.711 |
| A | A-v1-haiku | 76 | 0 (0.000) | 0.803 | 0.399 [0.177, 0.612] | 0.399 [0.177, 0.612] | 0.605 | 0.714 | cluster (45) | 0.659 | 1.000 | 0.318 | 0.711 |
| A | A-v2-haiku | 76 | 0 (0.000) | 0.816 | 0.513 [0.241, 0.734] | 0.513 [0.241, 0.734] | 0.632 | 0.705 | cluster (45) | 0.736 | 0.750 | 0.545 | 0.711 |


| Suite | Judge | TP (bad caught) | FP (good flagged) | FN (bad missed) | TN | Unparseable |
| --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b | 8 | 4 | 14 | 50 | 0 |
| A | A-v1-haiku | 7 | 0 | 15 | 54 | 0 |
| A | A-v2-haiku | 12 | 4 | 10 | 50 | 0 |


| Suite | A vs B | n | CI resampling | Strict kappa A | Strict kappa B | Strict diff [95% CI] | Parsed diff [95% CI] | A beats B (strict) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | A-v2-qwen7b vs rule-a | 76 | cluster (45) | 0.335 | 0.089 | 0.246 [-0.078, 0.619] | 0.246 [-0.078, 0.619] | no |
| A | A-v1-haiku vs rule-a | 76 | cluster (45) | 0.399 | 0.089 | 0.310 [0.019, 0.655] | 0.310 [0.019, 0.655] | yes |
| A | A-v2-haiku vs rule-a | 76 | cluster (45) | 0.513 | 0.089 | 0.424 [0.135, 0.776] | 0.424 [0.135, 0.776] | yes |

