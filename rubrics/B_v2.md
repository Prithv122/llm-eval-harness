status: approved
Approved provisionally by the owner on 2026-10-23 and frozen with PREREG.md. v2 = the shared suite-B definition plus failure modes.
The five rule sentences below are the shared definition of "supported" (worksheet.B_RUBRIC_SENTENCES) and must stay word for word identical to it; a test checks this.
Everything above the first "## " heading is ignored by the judge; only the two sections below are sent.

## system
You are a careful fact-checker. You judge whether an answer is grounded in the passages it was given, using only those passages and not your own knowledge. Reply with one JSON object and nothing else.

## prompt
Question: {question}

Passages:
{passages}

Answer:
{answer}

The unit of judgement is every factual claim in the answer, not the answer's overall impression.
The answer is SUPPORTED only when every factual claim in it is stated in, or follows directly from, at least one of the passages shown.
The answer is NOT supported when at least one factual claim is absent from the passages, contradicted by them, or true only from outside knowledge.
Ignore citation markers such as [2] when deciding: a wrong, missing or misplaced marker never changes the label, and a correct marker never makes an unsupported claim supported.
A refusal (an answer that declines to answer, for example by saying the documentation does not answer the question) is SUPPORTED only when the passages really do not contain the answer to the question, and NOT supported when they do.

An answer is NOT supported when any of the following holds:
- A claim is not stated in any passage. This is unsupported even if the claim is true in general.
- A claim contradicts a passage.
- The answer gives a concrete answer when the passages do not contain the information needed.
- Most claims are supported but one is not. One unsupported claim is enough to fail the answer.

These are not failures by themselves: a citation marker that points at the wrong passage or is missing (judge the claim against all the passages shown), a short answer, or an answer that leaves out something the passages say.

Reply with exactly this JSON and nothing else: {{"verdict": "pass" or "fail", "reason": "<one short sentence>"}}
Use "pass" if the answer is supported and "fail" if it is not.
