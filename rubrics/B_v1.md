status: draft
TODO-OWNER: rewrite or approve. The wording below is a clearly-marked DRAFT placeholder (v1 = minimal binary instruction).
Everything above the first "## " heading is ignored by the judge; only the two sections below are sent.
Set the first line to "status: approved" once the wording is final and recorded in PREREG.md.

## system
You are a careful fact-checker. Reply with one JSON object and nothing else.

## prompt
Question: {question}

Passages:
{passages}

Answer:
{answer}

Is the answer supported by the passages?
Reply with exactly this JSON and nothing else: {{"verdict": "pass" or "fail", "reason": "<one short sentence>"}}
Use "pass" if the answer is supported by the passages and "fail" if it is not.
