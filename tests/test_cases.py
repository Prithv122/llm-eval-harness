"""Suite A and B case building: the specified counts and the ways the data can be wrong."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from evalh.cases import (
    EXPECTED,
    CaseCountError,
    CaseDataError,
    build_cases,
    check_counts,
    load_suite_a,
    load_suite_b,
    write_case_files,
)
from evalh.models import Case, read_cases, read_jsonl, write_jsonl

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
NO_LABELS = REPO / "labels" / "does-not-exist.jsonl"
FIRST_B_ID = "B-q0003-dagster-conceptual-ollama-qwen"


@pytest.fixture(scope="module")
def suite_a() -> list[Case]:
    return load_suite_a(DATA)


@pytest.fixture(scope="module")
def suite_b() -> list[Case]:
    return load_suite_b(DATA, NO_LABELS)


@pytest.fixture
def data_copy(tmp_path: Path) -> Path:
    shutil.copytree(DATA, tmp_path / "data", ignore=shutil.ignore_patterns("cases"))
    return tmp_path / "data"


def _labels() -> list[dict]:
    return list(read_jsonl(DATA / "suite_a" / "recall_labels.jsonl"))


# ---------------------------------------------------------------- suite A
def test_suite_a_counts(suite_a: list[Case]) -> None:
    assert len(suite_a) == EXPECTED["A"] == 76
    assert sum(c.human_label is True for c in suite_a) == 54
    assert sum(c.human_label is False for c in suite_a) == 22
    assert all(c.human_label is not None for c in suite_a)


def test_suite_a_label_structure_matches_the_brief() -> None:
    rows = _labels()
    assert len(rows) == 45
    assert all(r["documents"] is not None for r in rows)
    assert sum(len(r["documents"]) for r in rows) == 51
    assert sum(len(r["documented_not_in_binary"]) for r in rows) == 3
    assert sum(len(r["cross_referenced"]) for r in rows) == 22
    assert sum(1 for r in rows if not r["documents"] and not r["documented_not_in_binary"]) == 15
    assert sum(1 for r in rows if r["cross_referenced"]) == 20
    not_subset = [r for r in rows if not set(r["documented_not_in_binary"]) <= set(r["documents"])]
    assert len(not_subset) == 2


def test_suite_a_no_name_in_two_buckets() -> None:
    for row in _labels():
        names = row["documents"] + row["documented_not_in_binary"] + row["cross_referenced"]
        assert len(names) == len(set(names)), row["doc_id"]


def test_suite_a_ids_unique_and_stable(suite_a: list[Case]) -> None:
    ids = [c.case_id for c in suite_a]
    assert len(set(ids)) == len(ids)
    assert "A-extension-0001-s3_region" in ids
    assert ids == [c.case_id for c in load_suite_a(DATA)]


def test_suite_a_input_and_meta_separation(suite_a: list[Case]) -> None:
    for case in suite_a:
        assert set(case.input) == {"section", "setting"}
        assert case.suite == "A"
        assert {"doc_id", "bucket", "heading_path", "label_list"} <= set(case.meta)
        assert case.human_label is (case.meta["label_list"] != "cross_referenced")
        assert "label_list" not in case.input
        assert case.meta["heading_path"] not in case.input["section"]


def test_suite_a_section_is_exactly_the_labelled_section(suite_a: list[Case]) -> None:
    by_doc = {r["doc_id"]: r for r in _labels()}
    for case in suite_a:
        row = by_doc[case.meta["doc_id"]]
        assert len(case.input["section"]) == row["n_chars"]
        assert case.meta["heading_path"] == row["heading_path"]
        assert case.meta["source_path"] == row["source_path"]
        on_disk = (DATA / "suite_a" / "documents" / f"{row['doc_id']}.md").read_text("utf-8")
        assert on_disk == case.input["section"] + "\n"


def test_suite_a_not_in_binary_names_are_positive(suite_a: list[Case]) -> None:
    nib = [c for c in suite_a if c.meta["label_list"] == "documented_not_in_binary"]
    assert len(nib) == 3
    assert all(c.human_label is True for c in nib)


def test_suite_a_names_absent_from_their_section_are_all_negatives(suite_a: list[Case]) -> None:
    absent = [c for c in suite_a if not c.meta["name_in_section"]]
    assert len(absent) == 4
    assert {c.input["setting"] for c in absent} == {"username"}
    assert all(c.human_label is False for c in absent)


def test_suite_a_name_in_two_buckets_raises(data_copy: Path) -> None:
    path = data_copy / "suite_a" / "recall_labels.jsonl"
    rows = list(read_jsonl(path))
    target = next(r for r in rows if r["documents"])
    target["cross_referenced"] = [*target["cross_referenced"], target["documents"][0]]
    write_jsonl(path, rows)
    with pytest.raises(CaseDataError, match="both"):
        load_suite_a(data_copy)


def test_suite_a_section_length_mismatch_raises(data_copy: Path) -> None:
    doc = data_copy / "suite_a" / "documents" / "extension-0001.md"
    doc.write_text(doc.read_text("utf-8") + "extra words\n", encoding="utf-8")
    with pytest.raises(CaseDataError, match="chars"):
        load_suite_a(data_copy)


# ---------------------------------------------------------------- suite B
def test_suite_b_counts(suite_b: list[Case]) -> None:
    assert len(suite_b) == EXPECTED["B"] == 63
    qids = {c.meta["qid"] for c in suite_b}
    assert len(qids) == 21
    assert len({c.meta["model"] for c in suite_b}) == 3
    assert all(sum(c.meta["qid"] == qid for c in suite_b) == 3 for qid in qids)


def test_suite_b_only_human_verified_questions(suite_b: list[Case]) -> None:
    questions = {q["qid"]: q for q in read_jsonl(DATA / "suite_b" / "questions.jsonl")}
    assert all(q["verified"] == "accepted" for q in questions.values())
    assert all(questions[c.meta["qid"]]["text"] == c.input["question"] for c in suite_b)


def test_suite_b_row_rule_keeps_refusals_and_errors(suite_b: list[Case]) -> None:
    assert sum(c.meta["refused"] for c in suite_b) == 7
    assert sum(not c.meta["reply_parsed"] for c in suite_b) == 3
    assert sum(bool(c.meta["cited_gold"]) for c in suite_b) == 21


def test_suite_b_ids_unique(suite_b: list[Case]) -> None:
    ids = [c.case_id for c in suite_b]
    assert len(set(ids)) == len(ids) == 63
    assert FIRST_B_ID in ids


def test_suite_b_input_and_meta_separation(suite_b: list[Case]) -> None:
    for case in suite_b:
        assert set(case.input) == {"question", "passages", "answer"}
        assert case.suite == "B"
        shown = json.dumps(case.input)
        assert "cited_gold" not in shown
        assert case.meta["model"] not in shown
        assert case.meta["arm"] not in shown
        assert {"qid", "category", "model", "arm", "refused", "cited_gold"} <= set(case.meta)


def test_suite_b_passages_are_the_numbered_block_the_model_saw(suite_b: list[Case]) -> None:
    for case in suite_b:
        passages = case.input["passages"]
        assert passages.startswith("[1] ")
        assert "\n\nQUESTION" not in passages
        assert not passages.endswith("\n")


def test_suite_b_answers_match_stored_rows(suite_b: list[Case]) -> None:
    rows = {(r["qid"], r["arm"]): r for r in read_jsonl(DATA / "suite_b" / "answers.jsonl")}
    for case in suite_b:
        row = rows[(case.meta["qid"], case.meta["arm"])]
        assert case.input["answer"].startswith(row["text"])
        assert case.meta["cited_gold"] == row["cited_gold"]


def test_suite_b_has_no_human_labels_without_a_labels_file(suite_b: list[Case]) -> None:
    assert all(c.human_label is None for c in suite_b)


def test_suite_b_human_labels_come_only_from_the_labels_file(tmp_path: Path) -> None:
    ids = [c.case_id for c in load_suite_b(DATA, NO_LABELS)]
    path = tmp_path / "labels.jsonl"
    write_jsonl(
        path,
        [
            {"case_id": ids[0], "label": True, "note": ""},
            {"case_id": ids[1], "label": False, "note": "x"},
            {"case_id": ids[2], "label": None, "note": ""},
        ],
    )
    labelled = {c.case_id: c.human_label for c in load_suite_b(DATA, path)}
    assert labelled[ids[0]] is True
    assert labelled[ids[1]] is False
    assert labelled[ids[2]] is None
    assert sum(v is not None for v in labelled.values()) == 2


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ({"case_id": "B-nope", "label": True, "note": ""}, "unknown case ids"),
        ({"case_id": FIRST_B_ID, "label": "yes", "note": ""}, "true, false"),
    ],
)
def test_suite_b_bad_label_rows_raise(tmp_path: Path, row: dict, message: str) -> None:
    path = tmp_path / "labels.jsonl"
    write_jsonl(path, [row])
    with pytest.raises(CaseDataError, match=message):
        load_suite_b(DATA, path)


def test_suite_b_duplicate_label_rows_raise(tmp_path: Path) -> None:
    path = tmp_path / "labels.jsonl"
    row = {"case_id": FIRST_B_ID, "label": True, "note": ""}
    write_jsonl(path, [row, row])
    with pytest.raises(CaseDataError, match="duplicate"):
        load_suite_b(DATA, path)


def test_suite_b_missing_cache_entry_fails_loudly(data_copy: Path) -> None:
    path = data_copy / "suite_b" / "llm_cache.jsonl"
    write_jsonl(path, list(read_jsonl(path))[1:])
    with pytest.raises(CaseDataError, match="0 cache entries"):
        load_suite_b(data_copy, NO_LABELS)


def test_suite_b_duplicate_cache_entry_fails_loudly(data_copy: Path) -> None:
    path = data_copy / "suite_b" / "llm_cache.jsonl"
    rows = list(read_jsonl(path))
    write_jsonl(path, [*rows, rows[0]])
    with pytest.raises(CaseDataError, match="2 cache entries"):
        load_suite_b(data_copy, NO_LABELS)


def test_suite_b_answer_that_disagrees_with_its_row_fails_loudly(data_copy: Path) -> None:
    path = data_copy / "suite_b" / "answers.jsonl"
    rows = list(read_jsonl(path))
    target = next(r for r in rows if not r["error"])
    target["text"] = "something the model never said"
    write_jsonl(path, rows)
    with pytest.raises(CaseDataError, match="disagrees"):
        load_suite_b(data_copy, NO_LABELS)


# ---------------------------------------------------------------- both
def test_check_counts_accepts_the_real_suites(suite_a: list[Case], suite_b: list[Case]) -> None:
    check_counts({"A": suite_a, "B": suite_b})


def test_check_counts_names_the_wrong_suite(suite_a: list[Case], suite_b: list[Case]) -> None:
    with pytest.raises(CaseCountError, match=r"suite B: 62 cases, expected 63"):
        check_counts({"A": suite_a, "B": suite_b[:-1]})
    with pytest.raises(CaseCountError, match=r"suite A: 75 cases, expected 76"):
        check_counts({"A": suite_a[:-1], "B": suite_b})


def test_build_cases_returns_both_suites_separately() -> None:
    built = build_cases(DATA, NO_LABELS)
    assert set(built) == {"A", "B"}
    assert {c.suite for c in built["A"]} == {"A"}
    assert {c.suite for c in built["B"]} == {"B"}


def test_case_files_round_trip(data_copy: Path) -> None:
    counts = write_case_files(data_copy, NO_LABELS)
    assert counts == {"A": 76, "B": 63}
    built = build_cases(data_copy, NO_LABELS)
    for suite in ("A", "B"):
        assert read_cases(data_copy / "cases" / f"{suite}.jsonl") == built[suite]


def test_committed_case_files_are_current() -> None:
    built = build_cases(DATA, REPO / "labels" / "answer_labels.jsonl")
    for suite in ("A", "B"):
        assert read_cases(DATA / "cases" / f"{suite}.jsonl") == built[suite], (
            f"data/cases/{suite}.jsonl is stale: run `evalh cases build`"
        )
