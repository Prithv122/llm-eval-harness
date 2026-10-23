# Human labels for suite B

`answer_labels.jsonl` holds the repo owner's labels for the 63 suite B answers (21 verified
questions x 3 local models). It does not exist until `evalh worksheet` has written it, and the
loaders treat a missing file or a null label as "unlabelled" and never invent one.

## Files

| File | Who writes it | What it holds |
|---|---|---|
| `answer_sheet.md` | `evalh worksheet` | the blind sheet: question, numbered passages, answer, per item |
| `answer_labels.jsonl` | `evalh worksheet`, then `evalh worksheet import` | the labels, keyed by an opaque item id |
| `item_map.json` | `evalh worksheet` | `{"item-01": "<case id>", ...}`: which answer is which. **Do not open it until you have labelled every item.** |

## Format

`answer_labels.jsonl`, one JSON object per line, item N on line N of the sheet's order:

```json
{"item": "item-07", "label": true, "note": ""}
```

- `item`: an opaque id, `item-01` to `item-63`, in the order the sheet shows them. Case ids
  (`B-<qid>-<arm>`) end in the generating model, so they are never written here.
- `label`: `true` when the answer is supported by the passages shown with it (the good class),
  `false` when it is not (the bad class), `null` when not yet labelled. Nothing else is accepted.
- `note`: optional free text, for example why a hard case was labelled the way it was.

`cases.load_suite_b` joins the labels to cases through `item_map.json` (the file next to the
labels file unless told otherwise). A labels file that holds any label but has no map is an error,
never a guess.

## Who labels

The repo owner, by hand, and nobody else. A model or a rule never writes this file. The
rule-derived `cited_gold` field that `production-rag` computed is a secondary label, kept in the
case metadata for comparison, and is never called human ground truth.

## What "supported" means

One definition, stated in the sheet's instructions and in both B rubrics (a test keeps the rubrics
in step with `B_DEFINITION` in `src/evalh/worksheet.py`):

- The unit of judgement is every factual claim in the answer, not the answer's overall impression.
- The answer is supported only when every factual claim in it is stated in, or follows directly
  from, at least one of the passages shown.
- The answer is not supported when at least one factual claim is absent from the passages,
  contradicted by them, or true only from outside knowledge.
- Citation markers such as `[2]` are ignored when deciding: a wrong, missing or misplaced marker
  never changes the label, and a correct marker never makes an unsupported claim supported. The
  label is about content support; whether the markers are valid is already measured by
  `production-rag`'s own citation rule.

## Open decision (owner): refusals

TODO-OWNER: choose one before labelling, and write the choice here.

An answer is a refusal when its text declines to answer (for example "The documentation provided
does not answer this question."). 7 of the 63 are flagged as refusals by the pipeline. Go by what
the sheet shows, not by the flag: one flagged answer, llama-3b on q0003, is a short real answer,
and in 3 of the 7 (llama-3b on q0034 and q0035, qwen on q0035) the sentence is the pipeline's
fixed refusal substituted for a model reply it could not parse, which is not the model's choice to
refuse. The sheet does not tell you which is which, to stay blind.

- **Option 1:** a refusal is `true` (supported) if and only if the passages really do not contain
  the answer, and `false` if they do.
- **Option 2:** refusals are left unlabelled (`LABEL:` empty). They are then excluded from suite
  B's agreement and reported separately.

Option 2 makes the agreement number cover only answers that assert something; option 1 keeps all
63 but asks the labeller to judge whether the passages hold the answer. Neither is the default.

## Blind protocol

1. `evalh worksheet` writes `labels/answer_sheet.md`, a blank `answer_labels.jsonl` and
   `item_map.json`. The sheet shows only the question, the numbered passages and the answer, in a
   seeded shuffled order. The model name and every rule-derived field are left out.
2. Label from the sheet only. Do not open `answer_labels.jsonl` or `item_map.json` while
   labelling: the map reveals the model, and the labels file has nothing to add. Write `true` or
   `false` after `LABEL:` under each item.
3. Import the marks into `answer_labels.jsonl` (sheet item N is `item-NN`), then rebuild the case
   files so `data/cases/B.jsonl` carries the labels.
4. Do not look at any judge verdict before the last label is written. Labels are frozen before
   the first real judge call.
5. Writing a new sheet never overwrites a labels file that already holds a label, or a sheet that
   already holds a mark.
