"""The deterministic baseline judges, on small hand-written cases."""

from __future__ import annotations

from pathlib import Path

import pytest

from evalh.baselines import (
    BASELINE_SUITES,
    BASELINES,
    CitedGoldJudge,
    MajorityJudge,
    RuleJudgeA,
)
from evalh.cases import load_suite_a, load_suite_b
from evalh.models import Case, Judge

DATA = Path(__file__).resolve().parents[1] / "data"


def a_case(section: str, setting: str = "threads") -> Case:
    return Case(
        case_id=f"A-t-{setting}",
        suite="A",
        input={"section": section, "setting": setting},
        human_label=None,
    )


def b_case(cited_gold: object) -> Case:
    return Case(
        case_id="B-t",
        suite="B",
        input={"question": "q", "passages": "[1] p", "answer": "a"},
        human_label=None,
        meta={"cited_gold": cited_gold},
    )


@pytest.mark.parametrize(
    ("section", "expected"),
    [
        ("| `threads` | The number of threads | BIGINT |", True),
        ("| threads | The number of threads |", True),
        ("  | threads | x |", True),
        ("`threads` controls parallelism.", True),
        ("- `threads` controls parallelism.", True),
        ("  * `threads`: how many.", True),
        ("1. `threads` is set first.", True),
        ("2) `threads` is set first.", True),
        ("Set the number with `threads` to change it.", False),
        ("The threads setting is mentioned in prose.", False),
        ("| `worker_threads` | alias |", False),
        ("`worker_threads` is another name.", False),
        ("| other | threads are mentioned in the description |", True),
        ("| other | nothing here |\n`threads`", True),
        ("Intro line\n\n`memory_limit` only.", False),
        ("", False),
    ],
)
def test_rule_a(section: str, expected: bool) -> None:
    verdict = RuleJudgeA().judge(a_case(section))
    assert verdict.label is expected
    assert verdict.judge_id == "rule-a"
    assert verdict.case_id == "A-t-threads"


def test_rule_a_escapes_the_setting_name() -> None:
    assert RuleJudgeA().judge(a_case("| a.b | x |", "a.b")).label is True
    assert RuleJudgeA().judge(a_case("| aXb | x |", "a.b")).label is False


def test_rule_a_rejects_suite_b_cases() -> None:
    with pytest.raises(ValueError, match="suite A"):
        RuleJudgeA().judge(b_case(True))


@pytest.mark.parametrize(
    ("gold", "expected"), [(True, True), (False, False), (1, True), (0, False)]
)
def test_cited_gold_judge(gold: object, expected: bool) -> None:
    verdict = CitedGoldJudge().judge(b_case(gold))
    assert verdict.label is expected
    assert verdict.judge_id == "rule-b-cited-gold"


def test_cited_gold_judge_rejects_suite_a_cases() -> None:
    with pytest.raises(ValueError, match="suite B"):
        CitedGoldJudge().judge(a_case("x"))


def test_majority_judge() -> None:
    assert MajorityJudge(True).judge_id == "majority-pass"
    assert MajorityJudge(False).judge_id == "majority-fail"
    assert MajorityJudge(True).judge(b_case(False)).label is True
    assert MajorityJudge(False).judge(a_case("x")).label is False


def test_registry_builds_judges_that_never_return_none() -> None:
    cases = {"A": load_suite_a(DATA), "B": load_suite_b(DATA, DATA / "none.jsonl")}
    assert set(BASELINES) == {"rule-a", "rule-b-cited-gold", "majority-pass", "majority-fail"}
    for judge_id, factory in BASELINES.items():
        judge = factory()
        assert isinstance(judge, Judge)
        assert judge.judge_id == judge_id
        suites = [BASELINE_SUITES[judge_id]] if judge_id in BASELINE_SUITES else ["A", "B"]
        for suite in suites:
            for case in cases[suite]:
                verdict = judge.judge(case)
                assert verdict.label in (True, False)
                assert verdict.case_id == case.case_id
                assert verdict.judge_id == judge_id


def test_rule_a_reads_only_the_section_and_the_setting() -> None:
    plain = a_case("| `threads` | The number of threads | BIGINT |")
    with_heading = Case(
        case_id=plain.case_id,
        suite="A",
        input={**plain.input, "heading_path": "Configuration > Threads"},
        human_label=None,
    )
    assert RuleJudgeA().judge(with_heading) == RuleJudgeA().judge(plain)
    absent = Case(
        case_id="A-t-username",
        suite="A",
        input={"section": "no mention here", "setting": "username", "heading_path": "x"},
        human_label=None,
    )
    assert RuleJudgeA().judge(absent).label is False
