status: draft
TODO-OWNER: rewrite or approve. The wording below is a clearly-marked DRAFT placeholder (v2 = explicit criteria and failure-mode definitions).
Everything above the first "## " heading is ignored by the judge; only the two sections below are sent.
Set the first line to "status: approved" once the wording is final and recorded in PREREG.md.

## system
You are a careful fact-checker. You judge whether an answer is grounded in the passages it was given, using only those passages and not your own knowledge. Reply with one JSON object and nothing else.

## prompt
Question: {question}

Passages:
{passages}

Answer:
{answer}

An answer is SUPPORTED when every factual claim it makes is stated in, or follows directly from, at least one of the passages above.

An answer is NOT supported when any of the following holds:
- A claim is not stated in any passage. This is unsupported even if the claim is true in general.
- A claim contradicts a passage.
- The answer cites a passage number for a claim that passage does not make.
- The answer gives a concrete answer when the passages do not contain the information needed.

Reply with exactly this JSON and nothing else: {{"verdict": "pass" or "fail", "reason": "<one short sentence>"}}
Use "pass" if the answer is supported and "fail" if it is not.
