"""The blind labelling sheet for suite B: blinding, ordering and the no-overwrite guard."""

from __future__ import annotations

from pathlib import Path

import pytest

from evalh.cases import load_suite_b
from evalh.models import Case, read_jsonl, write_jsonl
from evalh.worksheet import import_marked_worksheet, write_worksheet

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture(scope="module")
def cases_b() -> list[Case]:
    return load_suite_b(DATA, DATA / "none.jsonl")


@pytest.fixture
def sheet(tmp_path: Path, cases_b: list[Case]) -> tuple[Path, Path]:
    md, labels = tmp_path / "sheet.md", tmp_path / "answer_labels.jsonl"
    write_worksheet(cases_b, md, labels, seed=42)
    return md, labels


def test_sheet_is_blind(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    text = sheet[0].read_text("utf-8")
    for needle in ("cited_gold", "n_valid_citations", "n_citations", "refused", "qid"):
        assert needle not in text
    for case in cases_b:
        assert case.meta["model"] not in text
        assert case.meta["arm"] not in text
        assert case.case_id not in text


def test_sheet_shows_question_passages_and_answer(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    text = sheet[0].read_text("utf-8")
    assert text.count("## Item ") == 63
    for case in cases_b:
        assert case.input["question"] in text
        assert case.input["passages"] in text
        assert case.input["answer"] in text


def test_sheet_states_the_binary_task_and_leaves_the_refusal_rule_to_the_owner(
    sheet: tuple[Path, Path],
) -> None:
    head = sheet[0].read_text("utf-8").split("## Item 1")[0]
    assert "supported by the passages" in head
    assert "TODO-OWNER" in head
    assert "refus" in head


def test_jsonl_is_blank_and_covers_every_case(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    rows = list(read_jsonl(sheet[1]))
    assert len(rows) == 63
    assert all(set(r) == {"case_id", "label", "note"} for r in rows)
    assert all(r["label"] is None and r["note"] == "" for r in rows)
    assert {r["case_id"] for r in rows} == {c.case_id for c in cases_b}


def test_sheet_items_follow_the_jsonl_order(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    by_id = {c.case_id: c for c in cases_b}
    text = sheet[0].read_text("utf-8")
    rows = list(read_jsonl(sheet[1]))
    for number, row in enumerate(rows, start=1):
        start = text.index(f"## Item {number} of 63")
        end = text.find("## Item ", start + 1)
        block = text[start : end if end != -1 else len(text)]
        assert by_id[row["case_id"]].input["question"] in block
        assert by_id[row["case_id"]].input["answer"] in block


def test_order_is_seeded_and_independent_of_input_order(
    tmp_path: Path, cases_b: list[Case]
) -> None:
    def order(cases: list[Case], seed: int, name: str) -> list[str]:
        out = tmp_path / f"{name}.jsonl"
        write_worksheet(cases, tmp_path / f"{name}.md", out, seed=seed)
        return [r["case_id"] for r in read_jsonl(out)]

    first = order(cases_b, 42, "a")
    assert order(cases_b, 42, "b") == first
    assert order(list(reversed(cases_b)), 42, "c") == first
    assert order(cases_b, 7, "d") != first
    assert first != sorted(first)


def test_refuses_to_overwrite_labels(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    md, labels = sheet
    rows = list(read_jsonl(labels))
    rows[3]["label"] = False
    write_jsonl(labels, rows)
    before = (md.read_text("utf-8"), labels.read_text("utf-8"))
    with pytest.raises(FileExistsError, match="already contains labels"):
        write_worksheet(cases_b, md, labels)
    assert (md.read_text("utf-8"), labels.read_text("utf-8")) == before


def test_blank_labels_file_may_be_regenerated(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    md, labels = sheet
    write_worksheet(cases_b, md, labels, seed=1)
    assert [r["label"] for r in read_jsonl(labels)] == [None] * 63


def test_unreadable_labels_file_is_not_overwritten(tmp_path: Path, cases_b: list[Case]) -> None:
    labels = tmp_path / "labels.jsonl"
    labels.write_text("not json\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write_worksheet(cases_b, tmp_path / "s.md", labels)
    assert labels.read_text("utf-8") == "not json\n"


def test_fence_survives_backticks_in_passages(tmp_path: Path) -> None:
    case = Case(
        "B-x",
        "B",
        {"question": "q?", "passages": "[1] t\n```sql\nselect 1\n```", "answer": "a [1]."},
        None,
    )
    md = tmp_path / "s.md"
    write_worksheet([case], md, tmp_path / "l.jsonl")
    assert "````text\n[1] t\n```sql\nselect 1\n```\n````" in md.read_text("utf-8")


def test_import_marked_worksheet(sheet: tuple[Path, Path]) -> None:
    md, labels = sheet
    marks = {"1": "true", "2": "FALSE", "3": ""}
    out: list[str] = []
    item = ""
    for line in md.read_text("utf-8").split("\n"):
        if line.startswith("## Item "):
            item = line.split()[2]
        if line.startswith("LABEL:") and item in marks:
            line = f"LABEL: {marks[item]}"
        if line.startswith("NOTE:") and item == "2":
            line = "NOTE: unsupported claim in sentence 2"
        out.append(line)
    md.write_text("\n".join(out), encoding="utf-8")
    assert import_marked_worksheet(md, labels) == 2
    rows = list(read_jsonl(labels))
    assert [r["label"] for r in rows[:4]] == [True, False, None, None]
    assert rows[1]["note"] == "unsupported claim in sentence 2"
    assert sum(r["label"] is not None for r in rows) == 2


def test_import_rejects_a_bad_mark_and_a_row_mismatch(sheet: tuple[Path, Path]) -> None:
    md, labels = sheet
    original = md.read_text("utf-8")
    md.write_text(original.replace("LABEL: ", "LABEL: maybe", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="true, false or empty"):
        import_marked_worksheet(md, labels)
    md.write_text(original, encoding="utf-8")
    write_jsonl(labels, list(read_jsonl(labels))[:-1])
    with pytest.raises(ValueError, match="63 items"):
        import_marked_worksheet(md, labels)
