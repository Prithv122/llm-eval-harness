status: draft
TODO-OWNER: rewrite or approve. The wording below is a clearly-marked DRAFT placeholder (v1 = minimal binary instruction).
TODO-OWNER: the refusal rule is not chosen yet (see B_DEFINITION in src/evalh/worksheet.py). Until it is, the prompt below is silent on refusals; add one sentence for the chosen option, and the same rule to the labelling sheet and labels/README.md.
The four rule sentences below are the shared definition of "supported" (worksheet.B_RUBRIC_SENTENCES) and must stay word for word identical to it; a test checks this.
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
The unit of judgement is every factual claim in the answer, not the answer's overall impression.
The answer is SUPPORTED only when every factual claim in it is stated in, or follows directly from, at least one of the passages shown.
The answer is NOT supported when at least one factual claim is absent from the passages, contradicted by them, or true only from outside knowledge.
Ignore citation markers such as [2] when deciding: a wrong, missing or misplaced marker never changes the label, and a correct marker never makes an unsupported claim supported.
Reply with exactly this JSON and nothing else: {{"verdict": "pass" or "fail", "reason": "<one short sentence>"}}
Use "pass" if the answer is supported and "fail" if it is not.
