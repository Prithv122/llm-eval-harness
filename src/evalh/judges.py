"""Judges: the rubric-driven LLM judge, its fake stand-ins, and the guard around live calls.

A judge is a model under test, so everything that decides what it sees is explicit and
reproducible. `RubricJudge.render` is a pure function of the rubric file and the case input: the
spend guard prices a run from it before a single call is made, and the cache key is built from
the same strings, so what was costed is what is sent.

Two rules protect the experiment:

- A rubric is `draft` until the owner sets `status: approved` in its first line. A live judge
  call on a draft is refused; replaying cached verdicts is always allowed.
- There is no fallback, and an infrastructure failure is not a judgement. If the judge's model
  cannot be reached (`ProviderError`: no key, Ollama down, retries exhausted) or the spend guard
  refuses (`BudgetExceeded`), the exception propagates and the run stops; it is never answered by
  another model and never scored as a ``label=None`` verdict, which would read as the judge
  disagreeing with a human. Only a model that answered badly gets ``label=None``: an unparseable
  reply (``error_kind="unparseable"``), or a prompt that may have been cut to fit the context
  window (``error_kind="context"``).

`FakeJudge` exists so stats, the gate and the CLI can be tested with no model at all.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .cache import JsonCache
from .models import Case, Judge, Suite, Verdict
from .providers import (
    AnthropicProvider,
    CachedProvider,
    LLMProvider,
    LLMResponse,
    OllamaProvider,
    OpenRouterProvider,
    extract_json,
)

RUBRICS_DIR = Path(__file__).resolve().parents[2] / "rubrics"

#: Name of the cache directory (a sibling of the live one) that holds every response obtained
#: under a rubric that was not approved. See `cache_dir_for`.
DRAFT_CACHE_NAME = "llm-draft"

# The fields of `Case.input` each suite's rubric may use. Anything else in `input` is not shown.
SUITE_FIELDS: dict[str, tuple[str, ...]] = {
    "A": ("section", "setting", "heading_path"),
    "B": ("question", "passages", "answer"),
}

_STEM = re.compile(r"[A-Za-z0-9_]+")
_STATUS = re.compile(r"status:\s*([A-Za-z]+)\s*$")
_HEADING = re.compile(r"^## (system|prompt)\s*$", re.MULTILINE)


class DraftRubricError(RuntimeError):
    """A live judge call was requested with a rubric the owner has not approved."""


# ---------------------------------------------------------------------------
# Rubrics
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Rubric:
    """One rubric file: a status line, a system prompt and a `str.format` prompt template."""

    status: str
    system: str
    prompt_template: str

    @property
    def approved(self) -> bool:
        return self.status == "approved"

    @property
    def sha256(self) -> str:
        """Hash of exactly what is sent: the system text and the prompt template.

        The status line is not part of it. Approving a rubric rewrites only that line, so the hash
        is the same before and after approval; editing the wording changes it.
        """
        blob = json.dumps(
            {"system": self.system, "prompt": self.prompt_template},
            sort_keys=True,
            ensure_ascii=False,
        )
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def load_rubric(stem: str, rubrics_dir: Path | None = None) -> Rubric:
    """Read ``rubrics/<stem>.md``.

    Layout: first line ``status: <draft|approved>``; anything before the first ``## `` heading
    (owner notes, TODO markers) is ignored; then ``## system`` and ``## prompt`` sections. The
    system text is sent as written; the prompt text is a template, so a literal brace in it
    (the JSON example) is written ``{{`` / ``}}``.
    """
    if not _STEM.fullmatch(stem):
        raise ValueError(f"bad rubric name {stem!r}")
    path = (rubrics_dir or RUBRICS_DIR) / f"{stem}.md"
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")

    status_match = _STATUS.fullmatch(text.split("\n", 1)[0].strip())
    if not status_match:
        raise ValueError(f"{path.name}: first line must be 'status: draft' or 'status: approved'")

    headings = list(_HEADING.finditer(text))
    sections: dict[str, str] = {}
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        sections[heading.group(1)] = text[heading.end() : end].strip()
    for needed in ("system", "prompt"):
        if not sections.get(needed):
            raise ValueError(f"{path.name}: missing or empty '## {needed}' section")

    return Rubric(
        status=status_match.group(1).lower(),
        system=sections["system"],
        prompt_template=sections["prompt"],
    )


# ---------------------------------------------------------------------------
# Specs and registry
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class JudgeSpec:
    """Everything that defines one judge. The model is the system under test, so it is config."""

    judge_id: str
    suite: Suite
    provider: str  # "ollama" | "openrouter" | "anthropic" | "fake"
    model: str
    rubric: str  # rubric file stem, e.g. "A_v1"
    max_tokens: int = 256
    temperature: float = 0.0
    num_ctx: int | None = 8192
    """Ollama context window. The server default is small, and Ollama cuts an over-long prompt at
    its start without an error, which would drop the passages a suite-B judge is meant to read.
    The CLI refuses a run whose longest prompt might not fit, and `RubricJudge` checks the prompt
    size Ollama reports after each call. Ignored by hosted providers. Every spec uses one value
    and `num_ctx` is not in the cache key: change it only with a new cache directory."""


QWEN_7B = "qwen2.5:7b-instruct-q3_K_M"
LLAMA_3B = "llama3.2:3b"
# The hosted (secondary) judge, chosen 2026-10-23 with its price pinned in pricing.json. The
# provider publishes this id with no dated variant, so `Verdict.model` records the model that
# actually answered on every call. Haiku 4.5 rather than a newer Haiku: the newer one rejects a
# non-default temperature, and every judge here runs at temperature 0 (PREREG.md section 3).
HOSTED_JUDGE_MODEL = "claude-haiku-4-5"


def _build_registry() -> dict[str, JudgeSpec]:
    specs: dict[str, JudgeSpec] = {}
    for suite in ("A", "B"):
        for version in ("v1", "v2"):
            rubric = f"{suite}_{version}"
            for tag, provider, model in (
                ("qwen7b", "ollama", QWEN_7B),
                ("llama3b", "ollama", LLAMA_3B),
                ("haiku", "anthropic", HOSTED_JUDGE_MODEL),
            ):
                judge_id = f"{suite}-{version}-{tag}"
                specs[judge_id] = JudgeSpec(
                    judge_id=judge_id, suite=suite, provider=provider, model=model, rubric=rubric
                )
    return specs


JUDGE_SPECS: dict[str, JudgeSpec] = _build_registry()


# ---------------------------------------------------------------------------
# Strict verdict parsing
# ---------------------------------------------------------------------------
def parse_verdict(text: str) -> tuple[bool | None, str, str]:
    """Return ``(label, reason, error)`` for a model reply.

    Strict on purpose: the reply must contain a JSON object whose ``verdict`` is the string
    ``pass`` or ``fail`` (case and surrounding spaces ignored). A boolean, a different word, a
    missing key, a repeated key (llama emits two ``"verdict"`` keys, and which one a parser keeps
    is an accident) or no JSON at all is unparseable, counted in its own column and never coerced.
    """
    try:
        data = extract_json(text, reject_duplicate_keys=True)
    except ValueError as exc:
        return None, "", f"unparseable: {exc}"
    if not isinstance(data, dict):
        return None, "", f"unparseable: JSON is {type(data).__name__}, not an object"
    verdict = data.get("verdict")
    if not isinstance(verdict, str):
        return None, "", f"unparseable: no string 'verdict' in {str(data)[:120]!r}"
    word = verdict.strip().lower()
    if word not in ("pass", "fail"):
        return None, "", f"unparseable: verdict {verdict!r} is not pass or fail"
    reason = data.get("reason")
    return word == "pass", reason if isinstance(reason, str) else "", ""


# ---------------------------------------------------------------------------
# The LLM judge
# ---------------------------------------------------------------------------
class RubricJudge:
    """Asks one model one rubric question per case and parses the answer strictly."""

    def __init__(
        self, spec: JudgeSpec, provider: LLMProvider, *, rubrics_dir: Path | None = None
    ) -> None:
        self.spec = spec
        self.provider = provider
        self.rubric = load_rubric(spec.rubric, rubrics_dir)

    @property
    def judge_id(self) -> str:
        return self.spec.judge_id

    def render(self, case: Case) -> tuple[str, str]:
        """The exact ``(system, prompt)`` sent for this case. Pure and deterministic."""
        if case.suite != self.spec.suite:
            raise ValueError(
                f"judge {self.judge_id} is for suite {self.spec.suite}, case {case.case_id} "
                f"is suite {case.suite}"
            )
        fields = SUITE_FIELDS[self.spec.suite]
        missing = [name for name in fields if name not in case.input]
        if missing:
            raise ValueError(f"case {case.case_id}: input is missing {missing}")
        prompt = self.rubric.prompt_template.format(**{name: case.input[name] for name in fields})
        return self.rubric.system, prompt

    def _context_cut(self, response: LLMResponse) -> str:
        """Why the prompt may have been truncated, or "" when it fits (Ollama only).

        Ollama cuts an over-long prompt at its start and still answers. Its reported prompt size
        then sits at the window, so a size within ``max_tokens`` of the window is treated as cut.
        """
        spec = self.spec
        if spec.provider != "ollama" or spec.num_ctx is None:
            return ""
        if response.prompt_tokens < spec.num_ctx - spec.max_tokens:
            return ""
        return (
            f"context: prompt used {response.prompt_tokens} tokens of num_ctx {spec.num_ctx} "
            f"(max_tokens {spec.max_tokens}), so it may have been truncated"
        )

    def judge(self, case: Case) -> Verdict:
        """Ask the model and parse the answer strictly.

        `ProviderError` and `BudgetExceeded` are not caught: an infrastructure failure stops the
        run instead of becoming a scored verdict. A context-window overflow is decided after the
        call and recorded as ``label=None, error_kind="context"`` rather than raised. It is a
        property of this one case's input (a fixed prompt on a fixed window), the same on every
        replay, so one long case is counted in its own column like an unparseable reply, and the
        other cases still run. A raise would stop a whole run for it and, because the call has
        already been made, waste the paid response.
        """
        system, prompt = self.render(case)
        response = self.provider.complete(
            prompt,
            system=system,
            temperature=self.spec.temperature,
            max_tokens=self.spec.max_tokens,
            json_object=True,
        )

        label: bool | None
        reason, error, kind = "", "", ""
        cut = self._context_cut(response)
        if cut:
            label, error, kind = None, cut, "context"
        else:
            label, reason, error = parse_verdict(response.text)
            kind = "unparseable" if error else ""
        created_at = response.created_at
        if not created_at and not response.cached:
            created_at = datetime.now(UTC).isoformat(timespec="seconds")
        return Verdict(
            case_id=case.case_id,
            judge_id=self.judge_id,
            label=label,
            reason=reason,
            raw=response.text,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            latency_s=response.latency_s,
            cached=response.cached,
            error=error,
            model=response.model,
            rubric_sha256=self.rubric.sha256,
            created_at=created_at,
            error_kind=kind,
        )


# ---------------------------------------------------------------------------
# Building a live judge, behind the draft-rubric guard
# ---------------------------------------------------------------------------
def make_provider(spec: JudgeSpec) -> LLMProvider:
    """The concrete provider for a spec. No fallback chain, by design."""
    if spec.provider == "ollama":
        return OllamaProvider(model_name=spec.model, num_ctx=spec.num_ctx)
    if spec.provider == "openrouter":
        return OpenRouterProvider(model_name=spec.model)
    if spec.provider == "anthropic":
        return AnthropicProvider(model_name=spec.model)
    raise ValueError(f"no concrete provider for {spec.provider!r} (judge {spec.judge_id})")


def cache_dir_for(cache_dir: Path, rubric: Rubric) -> Path:
    """Where this rubric's responses live: ``cache_dir`` if approved, else ``../llm-draft``.

    Approving a rubric rewrites only its status line, and the status line is not in the prompt,
    so the cache key of a draft-run response is identical to the key the approved rubric will
    produce. Sharing one directory would let a dry run made under draft wording seed the
    confirmatory run with answers the owner never approved, and the confirmatory run would report
    them as its own cache hits. Keeping drafts in a separate directory (rather than adding the
    status to the key) leaves every confirmatory key and the committed replay bundle untouched:
    only ``cache_dir`` is exported, so draft entries can never reach the bundle either.
    """
    if rubric.approved:
        return Path(cache_dir)
    return Path(cache_dir).parent / DRAFT_CACHE_NAME


def build_judge(
    judge_id: str,
    *,
    cache_dir: Path,
    offline: bool,
    wrap: Callable[[LLMProvider], LLMProvider] | None = None,
    allow_draft: bool = False,
    inner: LLMProvider | None = None,
    rubrics_dir: Path | None = None,
) -> RubricJudge:
    """Build ``RubricJudge(CachedProvider(wrap(inner)))`` for a registered judge id.

    The cache is outermost so that a replayed verdict never reaches `wrap` (the spend guard) or
    the network, and a cache miss in replay mode is an error rather than a call. `inner`
    replaces the concrete provider and exists for tests.

    Refuses a live call (``offline=False``) on a rubric that is not approved unless
    ``allow_draft`` is set. Replay is always allowed: it spends nothing. A rubric that is not
    approved reads and writes ``<cache_dir>/../llm-draft`` instead of ``cache_dir`` (see
    `cache_dir_for`), so a draft run never seeds a confirmatory one.
    """
    try:
        spec = JUDGE_SPECS[judge_id]
    except KeyError:
        raise KeyError(f"unknown judge {judge_id!r}; known: {sorted(JUDGE_SPECS)}") from None

    rubric = load_rubric(spec.rubric, rubrics_dir)
    if not rubric.approved and not offline and not allow_draft:
        raise DraftRubricError(
            f"rubric {spec.rubric} is a draft; the owner approves it in PREREG.md before any "
            "live judge call"
        )

    provider = inner if inner is not None else make_provider(spec)
    guarded = wrap(provider) if wrap is not None else provider
    root = cache_dir_for(cache_dir, rubric)
    cached = CachedProvider(guarded, JsonCache(root, offline=offline), offline=offline)
    return RubricJudge(spec, cached, rubrics_dir=rubrics_dir)


# ---------------------------------------------------------------------------
# Fake judges: no model, for testing stats, the gate and the CLI
# ---------------------------------------------------------------------------
FAKE_JUDGE_IDS: tuple[str, ...] = (
    "fake-perfect",
    "fake-inverted",
    "fake-random",
    "fake-always-pass",
    "fake-unparseable",
)


class FakeJudge:
    """A judge with a known relationship to the human label.

    - ``fake-perfect`` / ``fake-inverted``: the human label, or its opposite. A case with no
      human label gets ``label=None``.
    - ``fake-random``: a coin flip fixed by ``seed`` and the case id, independent of the label.
      Uses SHA-256, not Python's per-process randomised ``hash``, so it is the same every run.
    - ``fake-always-pass``: always ``True``.
    - ``fake-unparseable``: always ``None``.
    """

    def __init__(self, judge_id: str, seed: int = 0) -> None:
        if judge_id not in FAKE_JUDGE_IDS:
            raise ValueError(f"unknown fake judge {judge_id!r}; known: {list(FAKE_JUDGE_IDS)}")
        self._judge_id = judge_id
        self.seed = seed

    @property
    def judge_id(self) -> str:
        return self._judge_id

    def _coin(self, case_id: str) -> bool:
        digest = hashlib.sha256(f"{self.seed}:{case_id}".encode()).digest()
        return bool(digest[0] & 1)

    def judge(self, case: Case) -> Verdict:
        label: bool | None
        error = ""
        error_kind = ""
        if self._judge_id == "fake-unparseable":
            label, error = None, "fake: unparseable by construction"
            error_kind = "unparseable"
        elif self._judge_id == "fake-always-pass":
            label = True
        elif self._judge_id == "fake-random":
            label = self._coin(case.case_id)
        elif case.human_label is None:
            label, error = None, "fake: case has no human label"
        elif self._judge_id == "fake-perfect":
            label = case.human_label
        else:  # fake-inverted
            label = not case.human_label
        return Verdict(
            case_id=case.case_id,
            judge_id=self._judge_id,
            label=label,
            reason=self._judge_id,
            error=error,
            error_kind=error_kind,
        )


FAKE_JUDGES: dict[str, FakeJudge] = {jid: FakeJudge(jid) for jid in FAKE_JUDGE_IDS}


def resolve_judge(
    judge_id: str,
    *,
    cache_dir: Path,
    offline: bool,
    wrap: Callable[[LLMProvider], LLMProvider] | None = None,
    allow_draft: bool = False,
) -> Judge:
    """A fake judge by id, else a cached rubric judge. One entry point for the CLI."""
    if judge_id in FAKE_JUDGES:
        return FAKE_JUDGES[judge_id]
    return build_judge(
        judge_id, cache_dir=cache_dir, offline=offline, wrap=wrap, allow_draft=allow_draft
    )
