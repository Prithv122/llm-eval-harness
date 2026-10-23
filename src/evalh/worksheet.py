"""The blind labelling sheet for suite B.

Suite B has no human label yet. The owner labels the 63 answers from this sheet, and those labels
become the ground truth the judges are scored against. For that to mean anything the labeller must
not be steered, so the sheet shows only what a judge would see (question, numbered passages,
answer), in a seeded shuffled order, with the generating model and every rule-derived field
(``cited_gold``, citation counts, refusal flags) left out.

The sheet and the labels file use opaque item ids (``item-01`` ...), not case ids, because a case
id ends in the generating model. The item -> case id mapping goes to a separate file the owner
does not open until labelling is done.

The labels file is the owner's work. `write_worksheet` refuses to touch a labels file that already
holds a label (or a sheet that already holds a mark), and `import_marked_worksheet` copies
filled-in sheet marks into the labels file by item number, so the owner never has to open the
JSONL.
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

# ---------------------------------------------------------------------------
# The one definition of "supported" for suite B.
#
# The first four sentences are the rules. They appear verbatim in the labelling sheet and in both
# B rubrics (`rubrics/B_v1.md`, `rubrics/B_v2.md`); a test checks the rubric files contain them,
# because a rubric file cannot import Python. The refusal paragraph is an open owner decision: it
# goes to the sheet only, and the rubrics stay silent on refusals until the owner chooses.
# ---------------------------------------------------------------------------
B_CLAIM_RULE = (
    "The unit of judgement is every factual claim in the answer, not the answer's overall "
    "impression."
)
B_SUPPORTED_RULE = (
    "The answer is SUPPORTED only when every factual claim in it is stated in, or follows "
    "directly from, at least one of the passages shown."
)
B_UNSUPPORTED_RULE = (
    "The answer is NOT supported when at least one factual claim is absent from the passages, "
    "contradicted by them, or true only from outside knowledge."
)
B_CITATION_RULE = (
    "Ignore citation markers such as [2] when deciding: a wrong, missing or misplaced marker "
    "never changes the label, and a correct marker never makes an unsupported claim supported."
)
B_REFUSAL_TODO = (
    "TODO-OWNER: choose one rule for an answer whose text declines to answer (for example "
    '"The documentation provided does not answer this question."), and record the choice in '
    "`labels/README.md` before labelling. Option 1: a refusal is supported if and only if the "
    "passages really do not contain the answer (`true`), and unsupported if they do (`false`). "
    "Option 2: refusals are not labelled, so leave `LABEL:` empty; they are excluded from "
    "suite B's agreement and reported separately."
)

#: The sentences both B rubrics must contain verbatim (checked by a test).
B_RUBRIC_SENTENCES: tuple[str, ...] = (
    B_CLAIM_RULE,
    B_SUPPORTED_RULE,
    B_UNSUPPORTED_RULE,
    B_CITATION_RULE,
)

#: The full definition, used verbatim in the sheet instructions.
B_DEFINITION = "\n".join(f"- {rule}" for rule in (*B_RUBRIC_SENTENCES, B_REFUSAL_TODO))

INSTRUCTIONS = f"""\
# Suite B labelling sheet (blind)

You are labelling each answer on one question: **is the answer supported by the passages shown
with it?** The rules below are the same ones the judge rubrics state.

{B_DEFINITION}

- `true`: the answer is supported. `false`: it is not.
- Judge only against the passages shown. Do not use the documentation site, and do not try to
  work out which model wrote an answer.

Fill in `LABEL:` with `true` or `false` under each item (and optionally `NOTE:`), then run the
import command so the marks reach `labels/answer_labels.jsonl`. Leave `LABEL:` empty to skip.
Item N here is `item-NN` in that file; do not open `labels/item_map.json` until you have finished,
because it says which model wrote which answer.
"""


def item_id(number: int, total: int) -> str:
    """``item-01`` for item 1 of 63: opaque, and in the order the sheet shows them."""
    return f"item-{number:0{max(2, len(str(total)))}d}"


def write_worksheet(
    cases_b: list[Case],
    out_md: Path,
    out_jsonl: Path,
    seed: int = 42,
    out_map: Path | None = None,
) -> None:
    """Write the blind sheet, a blank labels file and the item map.

    `out_md` is the sheet, `out_jsonl` the blank labels file (rows ``{item, label, note}``, item N
    on line N) and `out_map` the ``{item id: case id}`` map (default: ``item_map.json`` next to
    `out_jsonl`). Raises `FileExistsError`, writing nothing, if `out_jsonl` already holds a
    non-null label or `out_md` already holds a mark.
    """
    out_md, out_jsonl = Path(out_md), Path(out_jsonl)
    out_map = Path(out_map) if out_map is not None else out_jsonl.with_name("item_map.json")
    _refuse_if_labelled(out_jsonl)
    _refuse_if_marked(out_md)
    ordered = sorted(cases_b, key=lambda c: c.case_id)
    random.Random(seed).shuffle(ordered)
    total = len(ordered)
    ids = [item_id(n, total) for n in range(1, total + 1)]

    parts = [INSTRUCTIONS]
    for number, case in enumerate(ordered, start=1):
        parts.append(_render_item(number, total, case))
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(parts), encoding="utf-8", newline="\n")
    write_jsonl(out_jsonl, ({"item": i, "label": None, "note": ""} for i in ids))
    out_map.parent.mkdir(parents=True, exist_ok=True)
    mapping = {i: c.case_id for i, c in zip(ids, ordered, strict=True)}
    out_map.write_text(json.dumps(mapping, indent=2) + "\n", encoding="utf-8", newline="\n")


def import_marked_worksheet(sheet_md: Path, labels_jsonl: Path) -> int:
    """Copy the sheet's ``LABEL:`` and ``NOTE:`` marks into the matching labels file.

    Sheet item N updates the row whose ``item`` is ``item-NN``, and the item count must equal the
    row count. Only ``true`` and ``false`` (any case) are accepted; an empty mark leaves the row
    unlabelled. Returns the number of labelled rows written.
    """
    rows = list(read_jsonl(Path(labels_jsonl)))
    text = Path(sheet_md).read_text(encoding="utf-8")
    heads = list(_ITEM.finditer(text))
    if len(heads) != len(rows):
        raise ValueError(f"sheet has {len(heads)} items but the labels file has {len(rows)} rows")
    by_item = {row.get("item"): row for row in rows}
    labelled = 0
    for index, head in enumerate(heads):
        if int(head.group(1)) != index + 1:
            raise ValueError(f"item numbering is broken at item {head.group(1)}")
        wanted = item_id(index + 1, len(heads))
        if wanted not in by_item:
            raise ValueError(f"the labels file has no row for {wanted}")
        end = heads[index + 1].start() if index + 1 < len(heads) else len(text)
        block = text[head.end() : end]
        marks = _LABEL.findall(block)
        if not marks:
            raise ValueError(f"item {index + 1} has no LABEL: line")
        mark = marks[-1].lower()
        if mark not in {"", "true", "false"}:
            raise ValueError(f"item {index + 1}: LABEL must be true, false or empty, got {mark!r}")
        notes = _NOTE.findall(block)
        row = by_item[wanted]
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


def _refuse_if_marked(path: Path) -> None:
    """A sheet the owner has already started marking is work too."""
    if not path.exists():
        return
    if any(mark for mark in _LABEL.findall(path.read_text(encoding="utf-8"))):
        raise FileExistsError(f"{path} already contains marks; refusing to overwrite it")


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
