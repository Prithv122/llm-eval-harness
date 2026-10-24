# Interview Prep — LLM Eval Harness

**Five questions, five answers.** An unanswered question means this project is not shipped.

If you can't answer one, you don't understand that part of your own project yet — go back and understand it. This file is the difference between a portfolio that survives a technical screen and one that collapses in it.

---

### Q1. Walk me through the architecture in 90 seconds.

_A:_ It treats an LLM judge as a model under test. Two human-labelled suites from my own shipped projects, never
pooled: A is 76 (documentation section, setting) cases from structured-extract, B is 63 RAG answers from
production-rag, 21 questions times 3 local models, labelled blind before any judge ran. `cases build` turns the
vendored data into case files. A judge is a frozen rubric plus a model: two local Ollama models and hosted Haiku
4.5, all behind one provider interface. Every call goes through a content-addressed cache, then a spend guard,
then the model, with no fallback model anywhere. Verdicts land in JSONL with the model snapshot, rubric hash,
tokens and timestamps. `agree` computes Cohen's kappa with a cluster bootstrap CI and compares each judge with a
deterministic rule; `gate` is a paired exact McNemar test used as the CI regression gate; `cost` reads the token
ledger. The cache is exported as a committed bundle, so all 890 verdicts replay offline, and tests and CI never
touch a model.

### Q2. Why did you choose Cohen's kappa with a cluster bootstrap, and one pre-registered judge, over accuracy and picking the best judge?

_A:_ Accuracy rewards saying "pass" to everything: suite A is 71% one class, so the majority baseline scores 0.711
and kappa 0. Kappa subtracts chance agreement, which is exactly what exposed my two local models failing in
opposite directions: qwen passes almost everything, llama 3B fails almost everything, and each looks good on one
raw metric. The bootstrap is clustered because cases are not independent: several suite-A cases share a section
and every B question has three answers, so resampling single cases would make the CI too narrow. I fixed one
primary judge per suite in `PREREG.md` before any judge call, because with eight judges reporting the best one
after the fact is a forking-paths problem; the others are reported as secondary and no verdict rests on them.
"Unparseable" counts as a disagreement (strict kappa), because a judge that cannot answer cannot gate; parsed-only
kappa is reported beside it.

### Q3. What's the weakest part of this, and what would break first under load?

_A:_ Sample size and labelling. At 60-76 clustered cases every kappa CI is about +/-0.3 wide, so the study can say
"not trustworthy" but cannot certify a judge: even Haiku's best lower bound is 0.241. There is one labeller, so
there is no human-human kappa to say what ceiling a judge should reach. Two things are disclosed rather than hidden:
one rubric was edited after reading three labelled sections (no judge output seen), and the B labels arrived in a
reformatted file whose header claimed AI authorship; I state I labelled them, which is amendment A1. I also found
an error in my own pre-registration: it put the gate's trip floor at 6 of 21, which is the two-sided figure; the
gate is one-sided, so 5 of 5 trips. The frozen text stays as written and the README states the correct figure.
Under load the first thing to break is local latency: 10-17 s per case on a 4 GB laptop GPU. Hosted is 1.2-1.5 s,
so after that it is rate limits, the JSONL replay bundle growing past what belongs in git, and labelling throughput.

### Q4. How do you know it works? What did you measure, and against what baseline?

_A:_ Against my labels and against two baselines per suite: majority class, and a deterministic rule (for A, the setting
name appears in a markdown table row or backticked at the start of a line; for B, production-rag's `cited_gold`
flag: the answer cites a passage holding the gold evidence). The primary judge, qwen 7B with rubric v2, got
strict kappa 0.335 [0.036, 0.600] on A and 0.048 [-0.216, 0.367] on B; neither beats its rule, so the pre-registered
verdict is "not trustworthy, the gate stays deterministic". For the harness itself: the gate trips on an injected
regression (answers swapped between questions, 0.911 -> 0.071, p = 8.9e-14) and passes an identical rerun; CI
asserts exit code 1, not just "non-zero", because exit 2 means invalid input. A fresh clone with no key reproduces
all 890 verdicts byte for byte on label, reply, tokens, model and rubric hash. The spend guard is tested to refuse
without the exact-cent approval and to stop at the cap. And for the sensitivity test, I ran my own labels through
the same gate as a perfect judge, which showed the worse-model regression was detectable and the judge missed it.

### Q5. Haiku beat both rules. Why is your conclusion still "don't gate CI on an LLM judge"?

_A:_ Two separate reasons. First, the frozen protocol: the verdict rests on the primary judge, chosen before any
run, and that judge failed. Switching the headline to whichever judge did best afterwards is the thing
pre-registration exists to prevent. Second, even on its own numbers Haiku does not meet the bar: it beats the rules
(A 0.513 [0.241, 0.734], B 0.412 [0.030, 0.712]; B with rubric v2 is 0.386 strict, 0.439 parsed-only, its two
malformed replies kept as failures), but the rule needs a lower bound of 0.60 and its best is 0.241. Two of its four
wins over the rule clear zero by less than 0.06, among ten secondary comparisons. The defensible reading is that
the small local judges were the bottleneck and a strong judge closes much of the gap; whether it closes enough
needs more labelled cases and a second labeller, which a new registered run would test. There is also a bias
finding that argues for caution: the qwen judge passed 95% of its own model's answers where I passed 70%, and when
I swapped in that worse model, my labels would have tripped the gate (p = 0.031) while the judge saw its own model
improve. A judge should never grade its own model.

---

## 30-second pitch

Teams gate model changes on an LLM judge that nobody has checked against a person. I built a harness that tests
the judge first: two human-labelled suites from my own projects, a frozen pre-registration, kappa with cluster
bootstrap CIs against deterministic baselines, a paired regression gate and a spend-guarded cost ledger. The
pre-registered local judge was not trustworthy on either task; hosted Haiku 4.5 beat both rules for $0.48 but
still missed the reliability bar. The gate caught gross failures but missed a subtly worse model, and every one of
the 890 verdicts replays offline from a fresh clone.
