Sensitivity (PREREG section 7, reported, may not trip): primary judge B-v2-qwen7b, baseline = ollama-qwen-coder (best arm by the human labels, 19 of 21 supported), candidates = the two worse arms (ollama-llama-3b 15 of 21, ollama-qwen 14 of 21), keyed by question (n = 21). Both worse arms are reported, so no pair was picked after the fact.

## mode paired: ollama-qwen-coder vs ollama-llama-3b
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode paired
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.762 (0 unparseable counted as not-pass)
  discordant pairs: 2 regressed, 0 improved; p=0.25, alpha 0.05
  2 regressed, 0 improved; pass rate 0.857 -> 0.762; one-sided exact McNemar p=0.25 is not below alpha 0.05 (or the rate did not drop)
exit 0
```
## mode band: ollama-qwen-coder vs ollama-llama-3b
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode band
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.762 (0 unparseable counted as not-pass)
  band 0.143, threshold 0.714
  pass rate 0.762 is within the band of the baseline 0.857 (drop +0.095, allowed 0.143)
exit 0
```
## mode paired: ollama-qwen-coder vs ollama-qwen
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode paired
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.905 (0 unparseable counted as not-pass)
  discordant pairs: 1 regressed, 2 improved; p=0.875, alpha 0.05
  1 regressed, 2 improved; pass rate 0.857 -> 0.905; one-sided exact McNemar p=0.875 is not below alpha 0.05 (or the rate did not drop)
exit 0
```
## mode band: ollama-qwen-coder vs ollama-qwen
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode band
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.905 (0 unparseable counted as not-pass)
  band 0.143, threshold 0.714
  pass rate 0.905 is within the band of the baseline 0.857 (drop -0.048, allowed 0.143)
exit 0
```
## mode paired: ollama-qwen-coder vs ollama-qwen-coder
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode paired
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.857 (0 unparseable counted as not-pass)
  discordant pairs: 0 regressed, 0 improved; p=1, alpha 0.05
  0 regressed, 0 improved; pass rate 0.857 -> 0.857; one-sided exact McNemar p=1 is not below alpha 0.05 (or the rate did not drop)
exit 0
```
## mode band: ollama-qwen-coder vs ollama-qwen-coder
```
gate PASS: suite B, judge B-v2-qwen7b, n=21, mode band
  baseline pass rate  0.857 (0 unparseable counted as not-pass)
  candidate pass rate 0.857 (0 unparseable counted as not-pass)
  band 0.143, threshold 0.714
  pass rate 0.857 is within the band of the baseline 0.857 (drop +0.000, allowed 0.143)
exit 0
```

## Reference: the same paired test on the human labels (a perfect judge), n = 21
Exact one-sided McNemar on the owner's labels, same pairing by question. Not a judge result; it shows the size of the real gap.

| Baseline vs candidate | human pass rates | regressed | improved | one-sided p | would trip |
|---|---|---|---|---|---|
| ollama-qwen-coder vs ollama-llama-3b | 0.905 -> 0.714 | 5 | 1 | 0.109 | no |
| ollama-qwen-coder vs ollama-qwen | 0.905 -> 0.667 | 5 | 0 | 0.031 | yes |
