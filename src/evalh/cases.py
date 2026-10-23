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

import json
import random
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from evalh.models import SUITES, Case, Suite, read_jsonl, write_cases
from evalh.providers import extract_json

DATA_ROOT = Path("data")
DEFAULT_LABELS_PATH = Path("labels/answer_labels.jsonl")
DEFAULT_ITEM_MAP_PATH = Path("labels/item_map.json")
SWAP_FILE = "B_swap.jsonl"

EXPECTED: dict[str, int] = {"A": 76, "B": 63}
EXPECTED_B_SWAP = 56  # 63 minus the 7 refusal rows (3 of them pipeline-substituted)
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

    ``input["heading_path"]`` is the heading trail of the section (``" > "``-joined, as stored),
    because the person who labelled it saw that trail and some sections only make sense under
    their heading. It is context, not the answer key: it never names a setting the section
    documents. The source file path is deliberately not in the input (it stays in ``meta``): it
    is not text of the section, and its directory names are a topic taxonomy a judge could lean
    on instead of reading.

    Two sections are byte-identical (extension-0008 and narrative-0021), which gives two
    duplicate (section, setting) pairs. Both are kept, the second of each pair carries
    ``meta["duplicate_of"]`` (the first's case id), and their labels must agree.
    """
    suite_dir = Path(root) / "suite_a"
    rows = sorted(read_jsonl(suite_dir / "recall_labels.jsonl"), key=lambda r: r["doc_id"])
    cases: list[Case] = []
    first_seen: dict[tuple[str, str], Case] = {}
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
                meta: dict[str, Any] = {
                    "doc_id": doc_id,
                    "bucket": row["bucket"],
                    "heading_path": row["heading_path"],
                    "source_path": row["source_path"],
                    "label_list": list_name,
                    "name_in_section": name in text,
                }
                earlier = first_seen.get((text, name))
                if earlier is not None:
                    if earlier.human_label is not positive:
                        raise CaseDataError(
                            f"{doc_id}: duplicate of {earlier.case_id} with a different label"
                        )
                    meta["duplicate_of"] = earlier.case_id
                case = Case(
                    case_id=f"A-{doc_id}-{name}",
                    suite="A",
                    input={
                        "section": text,
                        "setting": name,
                        "heading_path": row["heading_path"],
                    },
                    human_label=positive,
                    meta=meta,
                )
                first_seen.setdefault((text, name), case)
                cases.append(case)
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
def load_suite_b(
    root: Path = DATA_ROOT,
    labels_path: Path = DEFAULT_LABELS_PATH,
    item_map_path: Path | None = None,
) -> list[Case]:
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

    ``human_label`` is read from `labels_path` (rows ``{item, label, note}``, keyed by the opaque
    item id the blind sheet used) when that file exists, and joined to case ids through the item
    map at `item_map_path` (default: ``item_map.json`` next to the labels file). A null label
    stays ``None``; a labels file with any label but no item map raises. ``meta["cited_gold"]``
    is #24's own rule-derived secondary label and is never human truth.

    ``meta["pipeline_substituted"]`` is true for the rows where the model did return text but
    #24 could not parse it as JSON and served its fixed refusal sentence instead. The judge sees
    that sentence, not the model's reply, so those rows are not a test of the model.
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
    labels = _read_answer_labels(Path(labels_path), item_map_path)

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
                    "pipeline_substituted": not parsed_ok,
                },
            )
        )
    _require_unique_ids(cases)
    unknown = sorted(set(labels) - {c.case_id for c in cases})
    if unknown:
        raise CaseDataError(f"{labels_path}: labels for unknown case ids {unknown[:5]}")
    return cases


def read_item_map(path: Path) -> dict[str, str]:
    """``{item id: case id}`` as written by `evalh.worksheet.write_worksheet`."""
    path = Path(path)
    if not path.exists():
        raise CaseDataError(f"{path} is missing; the labels cannot be joined to cases without it")
    mapping = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(mapping, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in mapping.items()
    ):
        raise CaseDataError(f"{path}: expected a JSON object of item id -> case id")
    if len(set(mapping.values())) != len(mapping):
        raise CaseDataError(f"{path}: two items map to the same case id")
    return mapping


def _read_answer_labels(path: Path, item_map_path: Path | None = None) -> dict[str, bool]:
    """Case id -> label for every non-null row of the labels file (empty if no file)."""
    if not path.exists():
        return {}
    by_item: dict[str, bool] = {}
    seen: set[str] = set()
    for row in read_jsonl(path):
        if "item" not in row:
            raise CaseDataError(
                f"{path}: label rows are keyed by 'item', got keys {sorted(row)}; "
                "regenerate the sheet with `evalh worksheet`"
            )
        item, label = row["item"], row.get("label")
        if item in seen:
            raise CaseDataError(f"{path}: duplicate label row for {item}")
        seen.add(item)
        if label is None:
            continue
        if not isinstance(label, bool):
            raise CaseDataError(f"{path}: label for {item} must be true, false or null")
        by_item[item] = label
    if not by_item:
        return {}
    mapping = read_item_map(item_map_path or path.with_name("item_map.json"))
    unknown = sorted(set(by_item) - set(mapping))
    if unknown:
        raise CaseDataError(f"{path}: labels for unknown items {unknown[:5]}")
    return {mapping[item]: label for item, label in by_item.items()}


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
    root: Path = DATA_ROOT,
    labels_path: Path = DEFAULT_LABELS_PATH,
    item_map_path: Path | None = None,
) -> dict[Suite, list[Case]]:
    return {"A": load_suite_a(root), "B": load_suite_b(root, labels_path, item_map_path)}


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
    root: Path = DATA_ROOT,
    labels_path: Path = DEFAULT_LABELS_PATH,
    item_map_path: Path | None = None,
) -> dict[Suite, int]:
    """Write ``<root>/cases/A.jsonl``, ``B.jsonl`` and ``B_swap.jsonl``; return counts for A, B.

    Suite B carries a ``human_label`` only for rows that `labels_path` labels, so rebuild after
    labelling to refresh the file. The swapped regression set is derived from B and does not
    depend on labels.
    """
    built = build_cases(root, labels_path, item_map_path)
    counts = {
        suite: write_cases(Path(root) / "cases" / f"{suite}.jsonl", built[suite])
        for suite in SUITES
    }
    write_cases(Path(root) / "cases" / SWAP_FILE, build_swapped_b(built["B"]))
    return counts


# ---------------------------------------------------------------------------
# Named subsets, for sensitivity analyses
# ---------------------------------------------------------------------------
#: name -> (the one suite it is defined for, or None for any; keep-this-case predicate)
_SUBSETS: dict[str, tuple[Suite | None, Callable[[Case], bool]]] = {
    "all": (None, lambda c: True),
    # Drops suite-A cases whose setting name never appears in the section: those negatives are
    # trivial (4 of 22, all the setting `username`) and inflate agreement.
    "A-name-in-section": ("A", lambda c: bool(c.meta["name_in_section"])),
    # Drops suite-B rows where #24 served its fixed refusal sentence for a reply it could not
    # parse (3 of 63): the judge there grades the pipeline's sentence, not a model's answer.
    "B-model-replies": ("B", lambda c: not c.meta["pipeline_substituted"]),
}
SUBSET_NAMES: tuple[str, ...] = tuple(_SUBSETS)


def subset(cases: list[Case], name: str) -> list[Case]:
    """The cases in the named subset, in their original order.

    ``"all"`` keeps everything. ``"A-name-in-section"`` and ``"B-model-replies"`` are defined for
    one suite and raise `ValueError` for a case from the other, so a subset can never silently be
    applied to the wrong suite. An unknown name raises `ValueError`.
    """
    if name not in _SUBSETS:
        raise ValueError(f"unknown subset {name!r}; known: {', '.join(SUBSET_NAMES)}")
    suite, keep = _SUBSETS[name]
    wrong = [c.case_id for c in cases if suite is not None and c.suite != suite]
    if wrong:
        raise ValueError(f"subset {name!r} is defined for suite {suite} only, got {wrong[0]}")
    return [c for c in cases if keep(c)]


# ---------------------------------------------------------------------------
# Swapped-answer regression set
# ---------------------------------------------------------------------------
def build_swapped_b(cases_b: list[Case], seed: int = 0) -> list[Case]:
    """Suite B with every answer replaced by another question's answer from the same model.

    The regression gate needs an injected regression with a known cause. Each case here keeps its
    question and passages but takes the answer the same model gave to a different question, so
    the answer is unsupported by the passages by construction, whatever the model did.
    ``human_label`` is ``False`` and ``meta["label_source"]`` is ``"by construction"``; no person
    labelled these.

    Per model arm, the eligible question ids are rearranged by a seeded derangement (no question
    keeps its own answer) with two extra constraints, so that "unsupported" is safe: donor and
    recipient must not share a passage and must not come from the same documentation family (the
    middle part of the qid, such as ``duckdb``), because two questions about the same docs could
    be answered by the same facts.

    Refusals and pipeline-substituted rows are left out, as recipients and as donors: swapping
    does not make a refusal unsupported, it is still a refusal. That leaves 56 of the 63 cases.

    ``case_id`` is the original id plus ``-swap``; ``meta["swap_of"]`` repeats the original id,
    ``meta["answer_from"]`` is the donor case id. Question-level provenance is copied.
    ``meta["cited_gold"]`` is ``None``: the rule is undefined for an answer written for another
    question (`CitedGoldJudge` reads it as "not cited"). The same seed gives the same set.
    """
    rng = random.Random(seed)
    eligible = [c for c in cases_b if not _is_refusal_row(c)]
    swapped: list[Case] = []
    for arm in sorted({c.meta["arm"] for c in eligible}):
        arm_cases = sorted((c for c in eligible if c.meta["arm"] == arm), key=lambda c: c.case_id)
        by_qid = {c.meta["qid"]: c for c in arm_cases}
        donors = _derange(sorted(by_qid), by_qid, rng)
        for qid, case in by_qid.items():
            swapped.append(_swap_case(case, by_qid[donors[qid]]))
    swapped.sort(key=lambda c: c.case_id)
    _require_unique_ids(swapped)
    return swapped


def _is_refusal_row(case: Case) -> bool:
    return bool(case.meta["refused"]) or bool(case.meta.get("pipeline_substituted"))


def _family(qid: str) -> str:
    parts = qid.split("-")
    return parts[1] if len(parts) >= 3 else ""


def _passage_set(case: Case) -> set[str]:
    return {p for p in re.split(r"\n\n(?=\[\d+\] )", case.input["passages"]) if p}


def _derange(qids: list[str], by_qid: dict[str, Case], rng: random.Random) -> dict[str, str]:
    """recipient qid -> donor qid: a seeded permutation with no fixed point and no conflict."""
    passages = {q: _passage_set(by_qid[q]) for q in qids}

    def conflict(recipient: str, donor: str) -> bool:
        if recipient == donor or passages[recipient] & passages[donor]:
            return True
        family = _family(recipient)
        return bool(family) and family == _family(donor)

    order = list(qids)
    rng.shuffle(order)
    allowed = {r: [d for d in qids if not conflict(r, d)] for r in order}
    for options in allowed.values():
        rng.shuffle(options)

    # Kuhn's augmenting-path matching: finds a complete assignment whenever one exists, where a
    # plain greedy or backtracking pick can paint itself into a corner.
    donor_of: dict[str, str] = {}  # donor qid -> recipient qid

    def assign(recipient: str, visited: set[str]) -> bool:
        for donor in allowed[recipient]:
            if donor in visited:
                continue
            visited.add(donor)
            if donor not in donor_of or assign(donor_of[donor], visited):
                donor_of[donor] = recipient
                return True
        return False

    for recipient in order:
        if not assign(recipient, set()):
            raise CaseDataError(f"no valid answer swap exists for questions {qids}")
    return {recipient: donor for donor, recipient in donor_of.items()}


def _swap_case(case: Case, donor: Case) -> Case:
    keep = (
        "qid",
        "category",
        "model",
        "arm",
        "should_refuse",
        "refused",
        "refusal_reason",
        "reply_parsed",
        "pipeline_substituted",
    )
    meta: dict[str, Any] = {k: case.meta[k] for k in keep if k in case.meta}
    meta.update(
        {
            "cited_gold": None,
            "label_source": "by construction",
            "swap_of": case.case_id,
            "answer_from": donor.case_id,
            "answer_from_qid": donor.meta["qid"],
        }
    )
    return Case(
        case_id=f"{case.case_id}-swap",
        suite="B",
        input={**case.input, "answer": donor.input["answer"]},
        human_label=False,
        meta=meta,
    )


def _require_unique_ids(cases: list[Case]) -> None:
    ids = [c.case_id for c in cases]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise CaseDataError(f"duplicate case ids: {dupes[:5]}")
