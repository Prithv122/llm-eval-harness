Rank agreement on B (subset B-model-replies): pass rate per production-rag arm, by the judge and by the human labels, on the same 60 labelled cases (an unparseable verdict counts as not passing).

| Judge | Arm | n | Human pass rate | Judge pass rate |
| --- | --- | --- | --- | --- |
| B-v2-qwen7b | ollama-llama-3b | 19 | 0.789 | 0.789 |
| B-v2-qwen7b | ollama-qwen | 20 | 0.700 | 0.950 |
| B-v2-qwen7b | ollama-qwen-coder | 21 | 0.905 | 0.857 |
| B-v1-haiku | ollama-llama-3b | 19 | 0.789 | 0.737 |
| B-v1-haiku | ollama-qwen | 20 | 0.700 | 0.650 |
| B-v1-haiku | ollama-qwen-coder | 21 | 0.905 | 0.905 |
| B-v2-haiku | ollama-llama-3b | 19 | 0.789 | 0.579 |
| B-v2-haiku | ollama-qwen | 20 | 0.700 | 0.650 |
| B-v2-haiku | ollama-qwen-coder | 21 | 0.905 | 0.857 |

| Judge | Human order | Judge order | Kendall tau-b | Sign | Exact match |
| --- | --- | --- | --- | --- | --- |
| B-v2-qwen7b | ollama-qwen-coder > ollama-llama-3b > ollama-qwen | ollama-qwen > ollama-qwen-coder > ollama-llama-3b | -0.333 | negative | no |
| B-v1-haiku | ollama-qwen-coder > ollama-llama-3b > ollama-qwen | ollama-qwen-coder > ollama-llama-3b > ollama-qwen | 1.000 | positive | yes |
| B-v2-haiku | ollama-qwen-coder > ollama-llama-3b > ollama-qwen | ollama-qwen-coder > ollama-qwen > ollama-llama-3b | 0.333 | positive | no |

Note: with 3 items only the exact match and the sign of tau mean anything; a tau of 0.333 or 1.000 is not a measured correlation. Exploratory: no verdict rests on it.
