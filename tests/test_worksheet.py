"""The suite B labelling sheet: blinding, ordering, item ids, the shared definition, the guard."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from evalh.cases import load_suite_b
from evalh.models import Case, read_jsonl, write_jsonl
from evalh.worksheet import (
    B_CITATION_RULE,
    B_CLAIM_RULE,
    B_DEFINITION,
    B_REFUSAL_TODO,
    B_RUBRIC_SENTENCES,
    B_SUPPORTED_RULE,
    B_UNSUPPORTED_RULE,
    import_marked_worksheet,
    item_id,
    write_worksheet,
)

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
RUBRICS = REPO / "rubrics"


@pytest.fixture(scope="module")
def cases_b() -> list[Case]:
    return load_suite_b(DATA, DATA / "none.jsonl")


@pytest.fixture
def sheet(tmp_path: Path, cases_b: list[Case]) -> tuple[Path, Path]:
    md, labels = tmp_path / "sheet.md", tmp_path / "answer_labels.jsonl"
    write_worksheet(cases_b, md, labels, seed=42)
    return md, labels


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def test_sheet_is_blind(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    text = sheet[0].read_text("utf-8")
    for needle in ("cited_gold", "n_valid_citations", "n_citations", "refused", "qid"):
        assert needle not in text
    for case in cases_b:
        assert case.meta["model"] not in text
        assert case.meta["arm"] not in text
        assert case.case_id not in text


def test_labels_file_never_mentions_a_case_id_or_a_model(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    text = sheet[1].read_text("utf-8")
    assert "B-q" not in text and "ollama" not in text and "qid" not in text
    for case in cases_b:
        assert case.case_id not in text
        assert case.meta["arm"] not in text


def test_sheet_shows_question_passages_and_answer(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    text = sheet[0].read_text("utf-8")
    assert text.count("## Item ") == 63
    for case in cases_b:
        assert case.input["question"] in text
        assert case.input["passages"] in text
        assert case.input["answer"] in text


def test_sheet_states_the_shared_definition_verbatim(sheet: tuple[Path, Path]) -> None:
    head = sheet[0].read_text("utf-8").split("## Item 1")[0]
    assert B_DEFINITION in head
    for sentence in (B_CLAIM_RULE, B_SUPPORTED_RULE, B_UNSUPPORTED_RULE, B_CITATION_RULE):
        assert sentence in head


def test_definition_is_explicit_on_claims_citations_and_leaves_refusals_to_the_owner() -> None:
    assert "every factual claim" in B_CLAIM_RULE
    assert "Ignore citation markers" in B_CITATION_RULE
    assert "never changes the label" in B_CITATION_RULE
    assert "TODO-OWNER: choose one" in B_REFUSAL_TODO
    assert "Option 1" in B_REFUSAL_TODO and "Option 2" in B_REFUSAL_TODO
    assert "refus" in B_REFUSAL_TODO
    assert "TODO-OWNER" not in "".join(B_RUBRIC_SENTENCES)
    assert B_DEFINITION.endswith(B_REFUSAL_TODO)


@pytest.mark.parametrize("stem", ["B_v1", "B_v2"])
def test_b_rubrics_state_the_same_rules_as_the_worksheet(stem: str) -> None:
    text = (RUBRICS / f"{stem}.md").read_text("utf-8")
    head, _, rest = text.partition("## system")
    assert text.startswith("status: draft\n")
    _, _, prompt = rest.partition("## prompt")
    for sentence in B_RUBRIC_SENTENCES:
        assert _squash(sentence) in _squash(prompt), sentence
    # the open refusal decision is an owner note above the first heading, never sent to a judge
    assert "TODO-OWNER" in head and "refusal" in head
    assert "TODO-OWNER" not in rest


def test_b_rubrics_agree_on_citations_and_v2_adds_failure_modes() -> None:
    v1 = (RUBRICS / "B_v1.md").read_text("utf-8")
    v2 = (RUBRICS / "B_v2.md").read_text("utf-8")
    for text in (v1, v2):
        assert "cites a passage" not in text  # the old rule that contradicted the sheet
    assert "NOT supported when any of the following holds" in v2
    assert len(v2) > len(v1)


def test_jsonl_is_blank_keyed_by_item_and_covers_every_case(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    rows = list(read_jsonl(sheet[1]))
    assert len(rows) == 63
    assert all(set(r) == {"item", "label", "note"} for r in rows)
    assert all(r["label"] is None and r["note"] == "" for r in rows)
    assert [r["item"] for r in rows] == [f"item-{n:02d}" for n in range(1, 64)]
    mapping = json.loads((sheet[0].parent / "item_map.json").read_text("utf-8"))
    assert list(mapping) == [r["item"] for r in rows]
    assert sorted(mapping.values()) == sorted(c.case_id for c in cases_b)


def test_item_ids_are_opaque_and_padded() -> None:
    assert item_id(1, 63) == "item-01"
    assert item_id(63, 63) == "item-63"
    assert item_id(7, 1200) == "item-0007"


def test_sheet_items_follow_the_item_map(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    by_id = {c.case_id: c for c in cases_b}
    text = sheet[0].read_text("utf-8")
    mapping = json.loads((sheet[0].parent / "item_map.json").read_text("utf-8"))
    for number, (_, case_id) in enumerate(mapping.items(), start=1):
        start = text.index(f"## Item {number} of 63")
        end = text.find("## Item ", start + 1)
        block = text[start : end if end != -1 else len(text)]
        assert by_id[case_id].input["question"] in block
        assert by_id[case_id].input["answer"] in block


def test_item_map_path_can_be_given(tmp_path: Path, cases_b: list[Case]) -> None:
    out_map = tmp_path / "maps" / "m.json"
    write_worksheet(cases_b, tmp_path / "s.md", tmp_path / "l.jsonl", out_map=out_map)
    assert len(json.loads(out_map.read_text("utf-8"))) == 63
    assert not (tmp_path / "item_map.json").exists()


def test_order_is_seeded_and_independent_of_input_order(
    tmp_path: Path, cases_b: list[Case]
) -> None:
    def order(cases: list[Case], seed: int, name: str) -> list[str]:
        write_worksheet(
            cases,
            tmp_path / f"{name}.md",
            tmp_path / f"{name}.jsonl",
            seed=seed,
            out_map=tmp_path / f"{name}.map.json",
        )
        mapping = json.loads((tmp_path / f"{name}.map.json").read_text("utf-8"))
        return list(mapping.values())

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


def test_refuses_to_overwrite_a_marked_sheet(sheet: tuple[Path, Path], cases_b: list[Case]) -> None:
    md, labels = sheet
    md.write_text(md.read_text("utf-8").replace("LABEL: ", "LABEL: true", 1), encoding="utf-8")
    before = (md.read_text("utf-8"), labels.read_text("utf-8"))
    with pytest.raises(FileExistsError, match="already contains marks"):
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
    assert [r["item"] for r in rows[:2]] == ["item-01", "item-02"]
    assert [r["label"] for r in rows[:4]] == [True, False, None, None]
    assert rows[1]["note"] == "unsupported claim in sentence 2"
    assert sum(r["label"] is not None for r in rows) == 2


def test_imported_labels_reach_the_right_cases(
    sheet: tuple[Path, Path], cases_b: list[Case]
) -> None:
    md, labels = sheet
    mapping = json.loads((md.parent / "item_map.json").read_text("utf-8"))
    out: list[str] = []
    item = ""
    for line in md.read_text("utf-8").split("\n"):
        if line.startswith("## Item "):
            item = line.split()[2]
        if line.startswith("LABEL:") and item == "5":
            line = "LABEL: false"
        out.append(line)
    md.write_text("\n".join(out), encoding="utf-8")
    import_marked_worksheet(md, labels)
    labelled = {c.case_id: c.human_label for c in load_suite_b(DATA, labels)}
    assert labelled[mapping["item-05"]] is False
    assert sum(v is not None for v in labelled.values()) == 1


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


def test_import_rejects_a_labels_file_whose_items_do_not_match(sheet: tuple[Path, Path]) -> None:
    md, labels = sheet
    rows = list(read_jsonl(labels))
    rows[0]["item"] = "item-99"
    write_jsonl(labels, rows)
    with pytest.raises(ValueError, match="no row for item-01"):
        import_marked_worksheet(md, labels)
