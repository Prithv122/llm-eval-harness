"""Turn the vendored source data into the two case suites the harness judges.

Suite A ("documents-setting") is built from 45 hand-labelled documentation sections of
`structured-extract`; suite B ("answer-grounded") from 63 answers that `production-rag`
generated for questions whose gold evidence a person verified. The loaders read only
`data/suite_a/` and `data/suite_b/`, which are committed copies (see `data/SOURCES.md`), so
building cases needs no sibling repo, no network and no key.

The suites are never pooled. Each case keeps what a judge may see in `Case.input` and everything
else (source ids, the generating model, rule-derived fields such as ``cited_gold``) in
`Case.meta`, so a judge cannot read the answer key.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from evalh.models import SUITES, Case, Suite, read_jsonl, write_cases
from evalh.providers import extract_json

DATA_ROOT = Path("data")
DEFAULT_LABELS_PATH = Path("labels/answer_labels.jsonl")

EXPECTED: dict[str, int] = {"A": 76, "B": 63}
EXPECTED_A_CLASSES: tuple[int, int] = (54, 22)  # (documents, not documents)
EXPECTED_B_QUESTIONS = 21
EXPECTED_B_MODELS = 3

_QUESTION_MARKER = "\n\nQUESTION\n"
_PASSAGES_MARKER = "\n\nPASSAGES\n"
_ANSWER_MAX_CHARS = 600  # production-rag truncates the stored row text at this length


class CaseDataError(ValueError):
    """The vendored data does not have the shape the case rules rely on."""


class CaseCountError(CaseDataError):
    """A suite does not have the number of cases the project is specified to have."""


# ---------------------------------------------------------------------------
# Suite A
# ---------------------------------------------------------------------------
_A_LISTS: tuple[tuple[str, bool], ...] = (
    ("documents", True),
    ("documented_not_in_binary", True),
    ("cross_referenced", False),
)


def load_suite_a(root: Path = DATA_ROOT) -> list[Case]:
    """One case per (section, setting name) from the hand-labelled sections.

    A name the section *documents* is positive (``human_label=True``). That is every name in
    ``documents`` plus every name in ``documented_not_in_binary``: the section documents it, the
    shipped binary just no longer lists it, and the question asked here is about the section.
    A name only *cross-referenced* (mentioned, not documented) is negative (``False``).

    ``documented_not_in_binary`` is not a subset of ``documents``, so the positives are the
    union and not a double count. A name that sits in two buckets of one section is a labelling
    conflict and raises rather than being resolved by a guess.

    The section text is the whole `.md` file minus its single trailing newline; its length is
    checked against the label row's ``n_chars`` so the text is exactly what the label refers to.
    """
    suite_dir = Path(root) / "suite_a"
    rows = sorted(read_jsonl(suite_dir / "recall_labels.jsonl"), key=lambda r: r["doc_id"])
    cases: list[Case] = []
    for row in rows:
        doc_id = row["doc_id"]
        if row["documents"] is None:
            raise CaseDataError(f"{doc_id}: unlabelled section (documents is null)")
        text = _read_section(suite_dir / "documents" / f"{doc_id}.md", row)
        seen: dict[str, str] = {}
        for list_name, positive in _A_LISTS:
            for name in row[list_name]:
                if name in seen:
                    raise CaseDataError(
                        f"{doc_id}: setting {name!r} is in both {seen[name]!r} and {list_name!r}"
                    )
                seen[name] = list_name
                cases.append(
                    Case(
                        case_id=f"A-{doc_id}-{name}",
                        suite="A",
                        input={"section": text, "setting": name},
                        human_label=positive,
                        meta={
                            "doc_id": doc_id,
                            "bucket": row["bucket"],
                            "heading_path": row["heading_path"],
                            "source_path": row["source_path"],
                            "label_list": list_name,
                            "name_in_section": name in text,
                        },
                    )
                )
    _require_unique_ids(cases)
    return cases


def _read_section(path: Path, row: dict[str, Any]) -> str:
    text = path.read_text(encoding="utf-8").rstrip("\n")
    if len(text) != row["n_chars"]:
        raise CaseDataError(
            f"{row['doc_id']}: section file has {len(text)} chars, label row says {row['n_chars']}"
        )
    return text


# ---------------------------------------------------------------------------
# Suite B
# ---------------------------------------------------------------------------
def load_suite_b(root: Path = DATA_ROOT, labels_path: Path = DEFAULT_LABELS_PATH) -> list[Case]:
    """One case per (verified question, local model) answer from `production-rag`.

    Qualifying rule: take every row of ``answers.jsonl`` whose question has
    ``verified == "accepted"`` in ``questions.jsonl``. That is a per-question filter only. The
    #24 answer eval ran 60 questions x 3 local models = 180 rows, and 21 of those 60 questions
    have human-verified gold evidence, giving 21 x 3 = 63. Rows are not filtered on arm, model,
    ``refused`` or ``error``: a refusal is an outcome a judge has to grade, and 7 of the 63 are
    refusals (3 of them are replies the pipeline could not parse and served as a refusal).

    The judge input is recovered from the replay cache: the one cache entry for that model whose
    prompt ends with that question. Zero or several matches, or a recovered reply that disagrees
    with the stored row (token counts, parsed answer, refusal flag), fail loudly.

    ``human_label`` is read from `labels_path` (rows ``{case_id, label, note}``) when that file
    exists; a null label stays ``None``. ``meta["cited_gold"]`` is #24's own rule-derived
    secondary label and is never human truth.
    """
    suite_dir = Path(root) / "suite_b"
    questions = {q["qid"]: q for q in read_jsonl(suite_dir / "questions.jsonl")}
    answers = [
        r
        for r in read_jsonl(suite_dir / "answers.jsonl")
        if questions.get(r["qid"], {}).get("verified") == "accepted"
    ]
    answers.sort(key=lambda r: (r["qid"], r["arm"]))
    cache = list(read_jsonl(suite_dir / "llm_cache.jsonl"))
    labels = _read_answer_labels(Path(labels_path))

    cases: list[Case] = []
    for row in answers:
        question = questions[row["qid"]]["text"]
        entry = _find_cache_entry(cache, row["model"], question)
        passages = _passages_from_prompt(entry["key"]["prompt"], question)
        answer, parsed_ok = _served_answer(entry["value"], row)
        case_id = f"B-{row['qid']}-{row['arm']}"
        cases.append(
            Case(
                case_id=case_id,
                suite="B",
                input={"question": question, "passages": passages, "answer": answer},
                human_label=labels.get(case_id),
                meta={
                    "qid": row["qid"],
                    "category": row["category"],
                    "model": row["model"],
                    "arm": row["arm"],
                    "refused": row["refused"],
                    "refusal_reason": row["refusal_reason"],
                    "should_refuse": row["should_refuse"],
                    "n_citations": row["n_citations"],
                    "n_valid_citations": row["n_valid_citations"],
                    "cited_gold": row["cited_gold"],
                    "prompt_tokens": row["prompt_tokens"],
                    "completion_tokens": row["completion_tokens"],
                    "latency_s": row["latency_s"],
                    "reply_parsed": parsed_ok,
                },
            )
        )
    _require_unique_ids(cases)
    unknown = sorted(set(labels) - {c.case_id for c in cases})
    if unknown:
        raise CaseDataError(f"{labels_path}: labels for unknown case ids {unknown[:5]}")
    return cases


def _read_answer_labels(path: Path) -> dict[str, bool]:
    if not path.exists():
        return {}
    labels: dict[str, bool] = {}
    for row in read_jsonl(path):
        case_id, label = row["case_id"], row.get("label")
        if case_id in labels:
            raise CaseDataError(f"{path}: duplicate label row for {case_id}")
        if label is None:
            continue
        if not isinstance(label, bool):
            raise CaseDataError(f"{path}: label for {case_id} must be true, false or null")
        labels[case_id] = label
    return labels


def _find_cache_entry(cache: list[dict[str, Any]], model: str, question: str) -> dict[str, Any]:
    suffix = f"{_QUESTION_MARKER}{question}\n"
    found = [e for e in cache if e["key"]["model"] == model and e["key"]["prompt"].endswith(suffix)]
    if len(found) != 1:
        raise CaseDataError(
            f"{len(found)} cache entries for model {model!r}, question {question!r}"
        )
    return found[0]


def _passages_from_prompt(prompt: str, question: str) -> str:
    """The exact numbered-passage block the model was shown."""
    if prompt.count(_PASSAGES_MARKER) != 1:
        raise CaseDataError(f"prompt for {question!r} has no single PASSAGES block")
    start = prompt.index(_PASSAGES_MARKER) + len(_PASSAGES_MARKER)
    end = prompt.rindex(f"{_QUESTION_MARKER}{question}\n")
    return prompt[start:end]


def _served_answer(value: dict[str, Any], row: dict[str, Any]) -> tuple[str, bool]:
    """The answer text the pipeline served, checked against the stored answer row.

    Mirrors `production-rag`: parse the reply as JSON and take ``answer``; a reply it cannot
    parse is served as the fixed refusal sentence, which is what the stored row carries.
    Returns the text and whether the reply parsed.
    """
    if (value["prompt_tokens"], value["completion_tokens"]) != (
        row["prompt_tokens"],
        row["completion_tokens"],
    ):
        raise CaseDataError(f"{row['qid']}/{row['arm']}: cache entry token counts differ from row")
    parsed_ok = True
    try:
        payload = extract_json(value["text"])
        if not isinstance(payload, dict):
            raise ValueError("expected a JSON object")
        text = str(payload["answer"]).strip()
    except (ValueError, KeyError, TypeError):
        parsed_ok = False
        payload, text = {}, ""
    if parsed_ok != (not row["error"]):
        raise CaseDataError(f"{row['qid']}/{row['arm']}: parse outcome disagrees with row.error")
    if parsed_ok and (not payload.get("sufficient", True)) != row["refused"]:
        raise CaseDataError(f"{row['qid']}/{row['arm']}: refusal flag disagrees with row")
    served = text or row["text"]
    if not served.startswith(row["text"]) or len(row["text"]) != min(
        len(served), _ANSWER_MAX_CHARS
    ):
        raise CaseDataError(f"{row['qid']}/{row['arm']}: recovered answer disagrees with row text")
    return served, parsed_ok


# ---------------------------------------------------------------------------
# Both suites
# ---------------------------------------------------------------------------
def build_cases(
    root: Path = DATA_ROOT, labels_path: Path = DEFAULT_LABELS_PATH
) -> dict[Suite, list[Case]]:
    return {"A": load_suite_a(root), "B": load_suite_b(root, labels_path)}


def check_counts(cases: dict[Suite, list[Case]]) -> None:
    """Raise `CaseCountError` unless the suites have exactly the specified shape."""
    problems: list[str] = []
    for suite in SUITES:
        got = len(cases.get(suite, []))
        if got != EXPECTED[suite]:
            problems.append(f"suite {suite}: {got} cases, expected {EXPECTED[suite]}")
    a_cases = cases.get("A", [])
    classes = (
        sum(1 for c in a_cases if c.human_label is True),
        sum(1 for c in a_cases if c.human_label is False),
    )
    if a_cases and classes != EXPECTED_A_CLASSES:
        problems.append(
            f"suite A: {classes[0]} positive / {classes[1]} negative, "
            f"expected {EXPECTED_A_CLASSES[0]} / {EXPECTED_A_CLASSES[1]}"
        )
    b_cases = cases.get("B", [])
    qids = {c.meta["qid"] for c in b_cases}
    models = {c.meta["model"] for c in b_cases}
    if b_cases and (len(qids), len(models)) != (EXPECTED_B_QUESTIONS, EXPECTED_B_MODELS):
        problems.append(
            f"suite B: {len(qids)} questions x {len(models)} models, "
            f"expected {EXPECTED_B_QUESTIONS} x {EXPECTED_B_MODELS}"
        )
    if problems:
        raise CaseCountError("; ".join(problems))


def write_case_files(
    root: Path = DATA_ROOT, labels_path: Path = DEFAULT_LABELS_PATH
) -> dict[Suite, int]:
    """Write ``<root>/cases/A.jsonl`` and ``B.jsonl``; return the case count per suite.

    Suite B carries a ``human_label`` only for rows that `labels_path` labels, so rebuild after
    labelling to refresh the file.
    """
    built = build_cases(root, labels_path)
    return {
        suite: write_cases(Path(root) / "cases" / f"{suite}.jsonl", built[suite])
        for suite in SUITES
    }


def _require_unique_ids(cases: list[Case]) -> None:
    ids = [c.case_id for c in cases]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise CaseDataError(f"duplicate case ids: {dupes[:5]}")
