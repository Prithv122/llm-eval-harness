"""The contracts every module in this package shares.

A `Case` is one thing a judge is asked about; a `Verdict` is one judge's answer to one case.
Both are plain frozen dataclasses with a JSON round-trip, because every artefact this harness
publishes (case files, verdict files, gate inputs) is JSONL that a reader can open and diff.

Label convention, used everywhere: ``True`` is the "good" class (suite A: the section really
documents the setting; suite B: the answer is supported by the passages it was given) and
``False`` is the "bad" class a regression gate has to catch. ``None`` means "no label": an
unlabelled case for `Case.human_label`, an unparseable or failed verdict for `Verdict.label`.
A ``None`` verdict is never coerced to either class; it is counted in its own column.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol, runtime_checkable

Suite = Literal["A", "B"]
SUITES: tuple[Suite, ...] = ("A", "B")


@dataclass(frozen=True)
class Case:
    """One item to judge.

    `input` holds exactly what a judge may see (suite A: ``section``, ``setting``;
    suite B: ``question``, ``passages``, ``answer``). `meta` holds provenance and anything a
    judge must NOT see (source ids, the source model, rule-derived secondary labels such as
    #24's ``cited_gold``). Keeping the two apart is what stops a judge from reading the answer key.
    """

    case_id: str
    suite: Suite
    input: dict[str, Any]
    human_label: bool | None
    meta: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Case:
        return cls(**data)


@dataclass(frozen=True)
class Verdict:
    """One judge's answer to one case, plus everything needed to audit and cost it."""

    case_id: str
    judge_id: str
    label: bool | None
    reason: str = ""
    raw: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_s: float = 0.0
    cached: bool = False
    error: str = ""
    # Provenance. All default to "" so verdict files written before these fields existed load.
    model: str = ""
    """The model that actually answered (`LLMResponse.model`), which can differ from the
    configured one: a hosted alias resolves to a dated snapshot."""
    rubric_sha256: str = ""
    """SHA-256 of the rubric's system text and prompt template as sent. Not the status line, so
    approving a rubric does not change it and editing its wording does."""
    created_at: str = ""
    """UTC ISO time the model's reply was produced. For a cache hit it is when the cached
    response was first created, not when it was replayed."""
    error_kind: str = ""
    """Why `label` is None: ``unparseable`` (the reply was not a strict verdict) or ``context``
    (the prompt may have been cut to fit the context window). Empty for a real verdict."""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Verdict:
        return cls(**data)


@runtime_checkable
class Judge(Protocol):
    """Anything that turns a case into a verdict.

    `judge` must not raise for a bad model reply: an unparseable reply is a `Verdict` with
    ``label=None``, ``error_kind="unparseable"`` and the reason in ``error``. It does raise when
    the run cannot go on: `evalh.providers.ProviderError` (no key, model down, retries exhausted)
    and `evalh.ledger.BudgetExceeded` both stop the run, because an infrastructure failure is not
    the judge disagreeing with a human and must never be scored as if it were.
    """

    @property
    def judge_id(self) -> str: ...

    def judge(self, case: Case) -> Verdict: ...


# ---------------------------------------------------------------------------
# JSONL helpers: one record per line, UTF-8, LF, keys sorted so files diff cleanly.
# ---------------------------------------------------------------------------
def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            n += 1
    return n


def read_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def write_cases(path: Path, cases: Iterable[Case]) -> int:
    return write_jsonl(path, (c.as_dict() for c in cases))


def read_cases(path: Path) -> list[Case]:
    return [Case.from_dict(row) for row in read_jsonl(path)]


def write_verdicts(path: Path, verdicts: Iterable[Verdict]) -> int:
    return write_jsonl(path, (v.as_dict() for v in verdicts))


def read_verdicts(path: Path) -> list[Verdict]:
    return [Verdict.from_dict(row) for row in read_jsonl(path)]
