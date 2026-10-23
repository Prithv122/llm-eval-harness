"""The blind labelling sheet for suite B.

Suite B has no human label yet. The owner labels the 63 answers from this sheet, and those labels
become the ground truth the judges are scored against. For that to mean anything the labeller must
not be steered, so the sheet shows only what a judge would see (question, numbered passages,
answer), in a seeded shuffled order, with the generating model and every rule-derived field
(``cited_gold``, citation counts, refusal flags) left out.

The labels file is the owner's work. `write_worksheet` refuses to touch one that already holds a
label, and `import_marked_worksheet` copies filled-in sheet marks into it by item number, so the
owner never has to open the JSONL, whose case ids end in a model name.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

from evalh.models import Case, read_jsonl, write_jsonl

_ITEM = re.compile(r"^## Item (\d+) of \d+\s*$", re.MULTILINE)
_LABEL = re.compile(r"^LABEL:[ \t]*(\S*)[ \t]*$", re.MULTILINE)
_NOTE = re.compile(r"^NOTE:[ \t]*(.*?)[ \t]*$", re.MULTILINE)

INSTRUCTIONS = """\
# Suite B labelling sheet (blind)

You are labelling each answer on one question: **is every factual claim in the answer supported
by the passages shown with it?**

- `true`: yes, every factual claim in the answer is supported by the passages.
- `false`: no, at least one claim is unsupported, contradicted, or not in the passages (including
  correct-sounding claims that come from outside knowledge).
- Judge only against the passages shown. Do not use the documentation site, and do not try to
  work out which model wrote an answer.
- Citation markers like `[2]` refer to the numbered passages. A wrong or missing marker does not
  by itself make the answer unsupported; the claim has to be supported by some passage shown.
- TODO-OWNER: decide how to label an answer that refuses (for example "The documentation
  provided does not answer this question."). Options: label it `true` when the passages really do
  not contain the answer (a correct refusal is supported), or `false`/skip when they do. This
  file does not decide it; record the rule you pick in `labels/README.md` before you start.

Fill in `LABEL:` with `true` or `false` under each item (and optionally `NOTE:`), then run the
import command so the marks reach `labels/answer_labels.jsonl`. Leave `LABEL:` empty to skip.
"""


def write_worksheet(cases_b: list[Case], out_md: Path, out_jsonl: Path, seed: int = 42) -> None:
    """Write the blind sheet to `out_md` and a matching blank labels file to `out_jsonl`.

    Item N of the sheet is line N of the JSONL. Raises `FileExistsError` if `out_jsonl` already
    contains any non-null label, and writes nothing in that case.
    """
    out_md, out_jsonl = Path(out_md), Path(out_jsonl)
    _refuse_if_labelled(out_jsonl)
    ordered = sorted(cases_b, key=lambda c: c.case_id)
    random.Random(seed).shuffle(ordered)

    parts = [INSTRUCTIONS]
    for number, case in enumerate(ordered, start=1):
        parts.append(_render_item(number, len(ordered), case))
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(parts), encoding="utf-8", newline="\n")
    write_jsonl(out_jsonl, ({"case_id": c.case_id, "label": None, "note": ""} for c in ordered))


def import_marked_worksheet(sheet_md: Path, labels_jsonl: Path) -> int:
    """Copy the sheet's ``LABEL:`` and ``NOTE:`` marks into the matching labels file.

    Item N updates line N, and the item count must equal the line count. Only ``true`` and
    ``false`` (any case) are accepted; an empty mark leaves the row unlabelled. Returns the number
    of labelled rows written.
    """
    rows = list(read_jsonl(Path(labels_jsonl)))
    text = Path(sheet_md).read_text(encoding="utf-8")
    heads = list(_ITEM.finditer(text))
    if len(heads) != len(rows):
        raise ValueError(f"sheet has {len(heads)} items but the labels file has {len(rows)} rows")
    labelled = 0
    for index, head in enumerate(heads):
        if int(head.group(1)) != index + 1:
            raise ValueError(f"item numbering is broken at item {head.group(1)}")
        end = heads[index + 1].start() if index + 1 < len(heads) else len(text)
        block = text[head.end() : end]
        marks = _LABEL.findall(block)
        if not marks:
            raise ValueError(f"item {index + 1} has no LABEL: line")
        mark = marks[-1].lower()
        if mark not in {"", "true", "false"}:
            raise ValueError(f"item {index + 1}: LABEL must be true, false or empty, got {mark!r}")
        notes = _NOTE.findall(block)
        row = rows[index]
        row["label"] = {"true": True, "false": False, "": None}[mark]
        row["note"] = notes[-1] if notes else row.get("note", "")
        labelled += mark != ""
    write_jsonl(Path(labels_jsonl), rows)
    return labelled


def _refuse_if_labelled(path: Path) -> None:
    if not path.exists():
        return
    try:
        labelled = any(row.get("label") is not None for row in read_jsonl(path))
    except (json.JSONDecodeError, AttributeError) as exc:
        raise FileExistsError(
            f"{path} exists and is not a readable labels file; not overwriting"
        ) from exc
    if labelled:
        raise FileExistsError(f"{path} already contains labels; refusing to overwrite it")


def _render_item(number: int, total: int, case: Case) -> str:
    question = case.input["question"]
    return "\n".join(
        [
            "---",
            "",
            f"## Item {number} of {total}",
            "",
            "**Question**",
            "",
            f"> {question}",
            "",
            "**Passages shown to the model**",
            "",
            _fenced(case.input["passages"]),
            "",
            "**Answer to label**",
            "",
            _fenced(case.input["answer"]),
            "",
            "LABEL: ",
            "NOTE: ",
            "",
        ]
    )


def _fenced(text: str) -> str:
    """A code fence longer than any backtick run inside, so passage markdown cannot close it."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{text}\n{fence}"
