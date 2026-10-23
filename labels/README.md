# Human labels for suite B

`answer_labels.jsonl` holds the repo owner's labels for the 63 suite B answers (21 verified
questions x 3 local models). It does not exist until the owner has started labelling, and the
loaders treat a missing file or a null label as "unlabelled" and never invent one.

## Format

One JSON object per line:

```json
{"case_id": "B-q0003-dagster-conceptual-ollama-qwen", "label": true, "note": ""}
```

- `case_id`: the stable id of a suite B case (`B-<qid>-<arm>`). It ends in the generating model.
- `label`: `true` when every factual claim in the answer is supported by the passages shown with
  it (the good class), `false` when at least one is not (the bad class), `null` when not yet
  labelled. Nothing else is accepted.
- `note`: optional free text, for example why a hard case was labelled the way it was.

## Who labels

The repo owner, by hand, and nobody else. A model or a rule never writes this file. The
rule-derived `cited_gold` field that `production-rag` computed is a secondary label, kept in the
case metadata for comparison, and is never called human ground truth.

## Blind protocol

1. `evalh worksheet` writes `labels/answer_sheet.md` and a blank `answer_labels.jsonl`. The sheet
   shows only the question, the numbered passages and the answer, in a seeded shuffled order. The
   model name and every rule-derived field are left out.
2. Label from the sheet only. Do not open the JSONL while labelling: its case ids end in the
   model name. Write `true` or `false` after `LABEL:` under each item.
3. Import the marks into `answer_labels.jsonl` (item N is line N), then rebuild the case files so
   `data/cases/B.jsonl` carries the labels.
4. Do not look at any judge verdict before the last label is written. Labels are frozen before
   the first real judge call.
5. Writing a new sheet never overwrites a labels file that already holds a label.

Open decision (owner): how to label an answer that refuses. Write the rule here before labelling.
