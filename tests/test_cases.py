"""Suite A and B case building: the specified counts and the ways the data can be wrong."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest

from evalh.cases import (
    EXPECTED,
    EXPECTED_B_SWAP,
    SUBSET_NAMES,
    CaseCountError,
    CaseDataError,
    build_cases,
    build_swapped_b,
    check_counts,
    load_suite_a,
    load_suite_b,
    subset,
    write_case_files,
)
from evalh.models import Case, read_cases, read_jsonl, write_jsonl

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
NO_LABELS = REPO / "labels" / "does-not-exist.jsonl"
FIRST_B_ID = "B-q0003-dagster-conceptual-ollama-qwen"
REFUSAL_SENTENCE = "The documentation provided does not answer this question."
SUBSTITUTED_IDS = {
    "B-q0034-duckdb-conceptual-ollama-llama-3b",
    "B-q0035-duckdb-conceptual-ollama-llama-3b",
    "B-q0035-duckdb-conceptual-ollama-qwen",
}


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


def _write_labels(tmp_path: Path, case_ids: list[str], labels: list[object]) -> Path:
    """A labels file plus its item map in `tmp_path`, items numbered in the given order."""
    ids = [f"item-{n:02d}" for n in range(1, len(case_ids) + 1)]
    (tmp_path / "item_map.json").write_text(
        json.dumps(dict(zip(ids, case_ids, strict=True))), encoding="utf-8"
    )
    path = tmp_path / "labels.jsonl"
    write_jsonl(
        path, [{"item": i, "label": lab, "note": ""} for i, lab in zip(ids, labels, strict=True)]
    )
    return path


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
        assert set(case.input) == {"section", "setting", "heading_path"}
        assert case.suite == "A"
        assert {"doc_id", "bucket", "heading_path", "label_list"} <= set(case.meta)
        assert case.human_label is (case.meta["label_list"] != "cross_referenced")
        assert "label_list" not in case.input
        assert case.input["heading_path"] == case.meta["heading_path"]
        assert case.meta["heading_path"] not in case.input["section"]
        # context, not the answer key: no source path, no bucket, no label list in the input
        assert case.meta["source_path"] not in json.dumps(case.input)
        assert case.meta["bucket"] not in json.dumps(case.input)


def test_suite_a_heading_path_is_a_readable_string_and_never_names_the_answer(
    suite_a: list[Case],
) -> None:
    for case in suite_a:
        trail = case.input["heading_path"]
        assert isinstance(trail, str) and trail.strip()
        if case.human_label is True:
            assert case.input["setting"] not in trail
    narrative = next(c for c in suite_a if c.case_id == "A-narrative-0015-custom_user_agent")
    assert narrative.input["heading_path"] == "HTTP User-Agent"


def test_suite_a_duplicate_pairs_are_flagged_on_the_second_case(suite_a: list[Case]) -> None:
    dupes = {c.case_id: c.meta["duplicate_of"] for c in suite_a if "duplicate_of" in c.meta}
    assert dupes == {
        "A-narrative-0021-allocator_background_threads": (
            "A-extension-0008-allocator_background_threads"
        ),
        "A-narrative-0021-threads": "A-extension-0008-threads",
    }
    by_id = {c.case_id: c for c in suite_a}
    for second, first in dupes.items():
        assert by_id[second].input["section"] == by_id[first].input["section"]
        assert by_id[second].input["setting"] == by_id[first].input["setting"]
        assert by_id[second].human_label is by_id[first].human_label
    assert len({(c.input["section"], c.input["setting"]) for c in suite_a}) == len(suite_a) - 2


def test_suite_a_conflicting_duplicate_labels_raise(data_copy: Path) -> None:
    path = data_copy / "suite_a" / "recall_labels.jsonl"
    rows = list(read_jsonl(path))
    second = next(r for r in rows if r["doc_id"] == "narrative-0021")
    second["cross_referenced"] = second["documents"]
    second["documents"] = []
    write_jsonl(path, rows)
    with pytest.raises(CaseDataError, match="different label"):
        load_suite_a(data_copy)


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


def test_suite_b_pipeline_substituted_rows_are_the_three_unparseable_replies(
    suite_b: list[Case],
) -> None:
    flagged = {c.case_id for c in suite_b if c.meta["pipeline_substituted"]}
    assert flagged == SUBSTITUTED_IDS
    for case in suite_b:
        assert case.meta["pipeline_substituted"] is (not case.meta["reply_parsed"])
        if case.meta["pipeline_substituted"]:
            assert case.meta["refused"] is True
            assert case.meta["refusal_reason"] == "unparseable"
            assert case.input["answer"] == REFUSAL_SENTENCE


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
        assert "pipeline_substituted" not in shown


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
    path = _write_labels(tmp_path, ids[:3], [True, False, None])
    labelled = {c.case_id: c.human_label for c in load_suite_b(DATA, path)}
    assert labelled[ids[0]] is True
    assert labelled[ids[1]] is False
    assert labelled[ids[2]] is None
    assert sum(v is not None for v in labelled.values()) == 2


def test_suite_b_labels_join_through_the_item_map_not_line_order(tmp_path: Path) -> None:
    ids = [c.case_id for c in load_suite_b(DATA, NO_LABELS)]
    path = _write_labels(tmp_path, [ids[5], ids[2]], [False, True])
    write_jsonl(path, list(read_jsonl(path))[::-1])  # line order carries no information
    labelled = {c.case_id: c.human_label for c in load_suite_b(DATA, path)}
    assert labelled[ids[5]] is False
    assert labelled[ids[2]] is True
    assert sum(v is not None for v in labelled.values()) == 2


def test_suite_b_explicit_item_map_path(tmp_path: Path) -> None:
    ids = [c.case_id for c in load_suite_b(DATA, NO_LABELS)]
    path = _write_labels(tmp_path, ids[:2], [True, False])
    moved = tmp_path / "elsewhere" / "map.json"
    moved.parent.mkdir()
    (tmp_path / "item_map.json").replace(moved)
    labelled = load_suite_b(DATA, path, moved)
    assert sum(c.human_label is not None for c in labelled) == 2


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ({"item": "item-99", "label": True, "note": ""}, "unknown items"),
        ({"item": "item-01", "label": "yes", "note": ""}, "true, false"),
        ({"case_id": FIRST_B_ID, "label": True, "note": ""}, "keyed by 'item'"),
    ],
)
def test_suite_b_bad_label_rows_raise(tmp_path: Path, row: dict, message: str) -> None:
    _write_labels(tmp_path, [FIRST_B_ID], [None])
    path = tmp_path / "labels.jsonl"
    write_jsonl(path, [row])
    with pytest.raises(CaseDataError, match=message):
        load_suite_b(DATA, path)


def test_suite_b_duplicate_label_rows_raise(tmp_path: Path) -> None:
    _write_labels(tmp_path, [FIRST_B_ID], [True])
    path = tmp_path / "labels.jsonl"
    row = {"item": "item-01", "label": True, "note": ""}
    write_jsonl(path, [row, row])
    with pytest.raises(CaseDataError, match="duplicate"):
        load_suite_b(DATA, path)


def test_suite_b_labels_without_an_item_map_raise(tmp_path: Path) -> None:
    path = tmp_path / "labels.jsonl"
    write_jsonl(path, [{"item": "item-01", "label": True, "note": ""}])
    with pytest.raises(CaseDataError, match=r"item_map\.json is missing"):
        load_suite_b(DATA, path)


def test_suite_b_blank_labels_need_no_item_map(tmp_path: Path) -> None:
    path = tmp_path / "labels.jsonl"
    write_jsonl(path, [{"item": "item-01", "label": None, "note": ""}])
    assert all(c.human_label is None for c in load_suite_b(DATA, path))


def test_suite_b_item_map_to_an_unknown_case_raises(tmp_path: Path) -> None:
    path = _write_labels(tmp_path, ["B-nope"], [True])
    with pytest.raises(CaseDataError, match="unknown case ids"):
        load_suite_b(DATA, path)


def test_suite_b_item_map_with_a_repeated_case_raises(tmp_path: Path) -> None:
    path = _write_labels(tmp_path, [FIRST_B_ID, FIRST_B_ID], [True, False])
    with pytest.raises(CaseDataError, match="same case id"):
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


# ---------------------------------------------------------------- subsets
def test_subset_all_keeps_everything_for_either_suite(
    suite_a: list[Case], suite_b: list[Case]
) -> None:
    assert subset(suite_a, "all") == suite_a
    assert subset(suite_b, "all") == suite_b
    assert subset([], "all") == []


def test_subset_a_name_in_section_drops_the_four_username_negatives(
    suite_a: list[Case],
) -> None:
    kept = subset(suite_a, "A-name-in-section")
    assert len(kept) == 72
    assert sum(c.human_label is False for c in kept) == 18
    assert sum(c.human_label is True for c in kept) == 54
    assert all(c.input["setting"] in c.input["section"] for c in kept)
    assert [c.case_id for c in kept] == [c.case_id for c in suite_a if c.meta["name_in_section"]]


def test_subset_b_model_replies_drops_the_three_substituted_rows(suite_b: list[Case]) -> None:
    kept = subset(suite_b, "B-model-replies")
    assert len(kept) == 60
    assert {c.case_id for c in suite_b} - {c.case_id for c in kept} == SUBSTITUTED_IDS


def test_subset_refuses_the_wrong_suite_and_unknown_names(
    suite_a: list[Case], suite_b: list[Case]
) -> None:
    assert SUBSET_NAMES == ("all", "A-name-in-section", "B-model-replies")
    with pytest.raises(ValueError, match="suite A only"):
        subset(suite_b, "A-name-in-section")
    with pytest.raises(ValueError, match="suite B only"):
        subset(suite_a, "B-model-replies")
    with pytest.raises(ValueError, match="unknown subset"):
        subset(suite_a, "everything")


# ---------------------------------------------------------------- swapped regression set
def _passage_blocks(passages: str) -> set[str]:
    return {re.sub(r"^\[\d+\] ", "", p) for p in re.split(r"\n\n(?=\[\d+\] )", passages)}


@pytest.fixture(scope="module")
def swapped(suite_b: list[Case]) -> list[Case]:
    return build_swapped_b(suite_b)


def test_swapped_counts_and_ids(swapped: list[Case], suite_b: list[Case]) -> None:
    assert len(swapped) == EXPECTED_B_SWAP == 56
    assert len({c.case_id for c in swapped}) == 56
    originals = {c.case_id: c for c in suite_b}
    for case in swapped:
        assert case.case_id == f"{case.meta['swap_of']}-swap"
        assert case.suite == "B"
    assert {c.meta["swap_of"] for c in swapped} <= set(originals)
    excluded = set(originals) - {c.meta["swap_of"] for c in swapped}
    assert len(excluded) == 7
    assert all(originals[i].meta["refused"] for i in excluded)
    assert excluded >= SUBSTITUTED_IDS


def test_swapped_labels_are_by_construction(swapped: list[Case]) -> None:
    for case in swapped:
        assert case.human_label is False
        assert case.meta["label_source"] == "by construction"
        assert case.meta["cited_gold"] is None
        assert case.meta["refused"] is False


def test_swapped_no_case_keeps_its_own_answer(swapped: list[Case], suite_b: list[Case]) -> None:
    originals = {c.case_id: c for c in suite_b}
    for case in swapped:
        own = originals[case.meta["swap_of"]]
        donor = originals[case.meta["answer_from"]]
        assert case.input["question"] == own.input["question"]
        assert case.input["passages"] == own.input["passages"]
        assert case.input["answer"] == donor.input["answer"]
        assert case.input["answer"] != own.input["answer"]
        assert donor.meta["qid"] != own.meta["qid"]
        assert donor.meta["arm"] == own.meta["arm"]
        assert case.meta["answer_from_qid"] == donor.meta["qid"]
        assert not donor.meta["refused"]
        assert case.meta["qid"] == own.meta["qid"]
        assert case.meta["model"] == own.meta["model"]


def test_swapped_is_a_derangement_per_arm(swapped: list[Case]) -> None:
    for arm in {c.meta["arm"] for c in swapped}:
        rows = [c for c in swapped if c.meta["arm"] == arm]
        recipients = [c.meta["qid"] for c in rows]
        donors = [c.meta["answer_from_qid"] for c in rows]
        assert sorted(recipients) == sorted(donors)  # a permutation: each answer used once
        assert all(r != d for r, d in zip(recipients, donors, strict=True))


def test_swapped_donor_never_shares_a_passage_or_a_docs_family(
    swapped: list[Case], suite_b: list[Case]
) -> None:
    originals = {c.case_id: c for c in suite_b}
    for case in swapped:
        donor = originals[case.meta["answer_from"]]
        assert not _passage_blocks(case.input["passages"]) & _passage_blocks(
            donor.input["passages"]
        )
        assert case.meta["qid"].split("-")[1] != donor.meta["qid"].split("-")[1]


def test_swapped_is_deterministic_and_seeded(suite_b: list[Case], swapped: list[Case]) -> None:
    assert build_swapped_b(suite_b) == swapped
    assert build_swapped_b(list(reversed(suite_b))) == swapped
    other = build_swapped_b(suite_b, seed=1)
    assert [c.case_id for c in other] == [c.case_id for c in swapped]
    assert [c.meta["answer_from"] for c in other] != [c.meta["answer_from"] for c in swapped]


def test_swapped_ignores_human_labels(tmp_path: Path, suite_b: list[Case]) -> None:
    path = _write_labels(tmp_path, [c.case_id for c in suite_b], [True] * 63)
    labelled = load_suite_b(DATA, path)
    assert all(c.human_label is True for c in labelled)
    assert build_swapped_b(labelled) == build_swapped_b(suite_b)


def test_swapped_gives_up_loudly_when_no_swap_exists(suite_b: list[Case]) -> None:
    one = [c for c in suite_b if c.case_id == FIRST_B_ID]
    with pytest.raises(CaseDataError, match="no valid answer swap"):
        build_swapped_b(one)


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
    assert read_cases(data_copy / "cases" / "B_swap.jsonl") == build_swapped_b(built["B"])


def test_committed_case_files_are_current() -> None:
    built = build_cases(DATA, REPO / "labels" / "answer_labels.jsonl")
    for suite in ("A", "B"):
        assert read_cases(DATA / "cases" / f"{suite}.jsonl") == built[suite], (
            f"data/cases/{suite}.jsonl is stale: run `evalh cases build`"
        )
    assert read_cases(DATA / "cases" / "B_swap.jsonl") == build_swapped_b(built["B"]), (
        "data/cases/B_swap.jsonl is stale: run `evalh cases build`"
    )
