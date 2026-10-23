## mode paired: main vs swap
gate FAIL (regression): suite B, judge B-v2-qwen7b, n=56, mode paired
  baseline pass rate  0.911 (0 unparseable counted as not-pass)
  candidate pass rate 0.071 (0 unparseable counted as not-pass)
  discordant pairs: 48 regressed, 1 improved; p=8.882e-14, alpha 0.05
  48 regressed, 1 improved; pass rate fell 0.839 (0.911 -> 0.071); one-sided exact McNemar p=8.882e-14 < alpha 0.05
exit 1
## mode paired: identical rerun
gate PASS: suite B, judge B-v2-qwen7b, n=56, mode paired
  baseline pass rate  0.911 (0 unparseable counted as not-pass)
  candidate pass rate 0.911 (0 unparseable counted as not-pass)
  discordant pairs: 0 regressed, 0 improved; p=1, alpha 0.05
  0 regressed, 0 improved; pass rate 0.911 -> 0.911; one-sided exact McNemar p=1 is not below alpha 0.05 (or the rate did not drop)
exit 0
## mode band: main vs swap
gate FAIL (regression): suite B, judge B-v2-qwen7b, n=56, mode band
  baseline pass rate  0.911 (0 unparseable counted as not-pass)
  candidate pass rate 0.071 (0 unparseable counted as not-pass)
  band 0.071, threshold 0.839
  pass rate fell 0.839, more than the allowed 0.071: 0.071 < threshold 0.839
exit 1
## mode band: identical rerun
gate PASS: suite B, judge B-v2-qwen7b, n=56, mode band
  baseline pass rate  0.911 (0 unparseable counted as not-pass)
  candidate pass rate 0.911 (0 unparseable counted as not-pass)
  band 0.071, threshold 0.839
  pass rate 0.911 is within the band of the baseline 0.911 (drop +0.000, allowed 0.071)
exit 0
