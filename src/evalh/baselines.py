"""Deterministic judges an LLM judge has to beat.

If a model judge does not agree with the human labels better than these do, that is the result,
and the regression gate stays deterministic. None of them calls a model, reads a key or touches
the network, and none ever returns ``label=None``.

Each rule is named as a rule everywhere. In particular `CitedGoldJudge` repeats the labelling
rule `production-rag` already used for its own answers; it is a secondary, rule-derived label
and is never human ground truth.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from evalh.models import Case, Judge, Verdict

_LIST_MARKER = r"(?:(?:[-*+]|\d+[.)])\s+)*"


class RuleJudgeA:
    """Suite A rule: does the section lay the setting out like a reference entry?

    Positive (``True``) when either holds on some line of the section:

    1. a markdown table row (the line, after leading whitespace, starts with ``|``) contains
       the setting name as a whole identifier;
    2. the setting name, wrapped in backticks, is the first thing on the line, after optional
       whitespace and list markers (``-``, ``*``, ``+``, ``1.``, ``1)``).

    Otherwise negative (``False``). "Whole identifier" means the name is not glued to other
    letters, digits or underscores, so ``threads`` does not match ``worker_threads``.
    """

    judge_id = "rule-a"

    def judge(self, case: Case) -> Verdict:
        try:
            section, setting = case.input["section"], case.input["setting"]
        except KeyError as exc:
            raise ValueError(f"{self.judge_id} judges suite A cases, got {case.case_id}") from exc
        hit = self._matching_line(section, setting)
        reason = f"rule: {hit}" if hit else "rule: no table row or line-start backtick"
        return Verdict(case_id=case.case_id, judge_id=self.judge_id, label=bool(hit), reason=reason)

    @staticmethod
    def _matching_line(section: str, setting: str) -> str:
        name = re.escape(setting)
        whole = re.compile(rf"(?<![A-Za-z0-9_]){name}(?![A-Za-z0-9_])")
        lead = re.compile(rf"^\s*{_LIST_MARKER}`{name}`")
        for line in section.splitlines():
            if line.lstrip().startswith("|") and whole.search(line):
                return "table row"
            if lead.match(line):
                return "backticked at line start"
        return ""


class CitedGoldJudge:
    """Suite B rule: good iff the answer cites a passage that holds the gold evidence.

    Reads ``meta["cited_gold"]``, the rule `production-rag` computed for each answer. That is a
    rule applied to a human-verified question, not a human judgement of the answer.
    """

    judge_id = "rule-b-cited-gold"

    def judge(self, case: Case) -> Verdict:
        if "cited_gold" not in case.meta:
            raise ValueError(f"{self.judge_id} judges suite B cases, got {case.case_id}")
        label = bool(case.meta["cited_gold"])
        return Verdict(
            case_id=case.case_id,
            judge_id=self.judge_id,
            label=label,
            reason=f"rule: cited_gold={label}",
        )


@dataclass(frozen=True)
class MajorityJudge:
    """Always answers the same class: the floor every judge has to clear."""

    label: bool

    @property
    def judge_id(self) -> str:
        return f"majority-{'pass' if self.label else 'fail'}"

    def judge(self, case: Case) -> Verdict:
        return Verdict(
            case_id=case.case_id,
            judge_id=self.judge_id,
            label=self.label,
            reason="constant verdict",
        )


BASELINES: dict[str, Callable[[], Judge]] = {
    "rule-a": RuleJudgeA,
    "rule-b-cited-gold": CitedGoldJudge,
    "majority-pass": lambda: MajorityJudge(True),
    "majority-fail": lambda: MajorityJudge(False),
}

#: The suite a rule baseline is defined for; the majority baselines work on either.
BASELINE_SUITES: dict[str, str] = {"rule-a": "A", "rule-b-cited-gold": "B"}
