"""Judge tests: rendering, strict parsing, the draft-rubric guard, cache order, fake judges.

No network and no model: every provider here is a scripted in-memory stand-in.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.judges import (
    DRAFT_CACHE_NAME,
    FAKE_JUDGE_IDS,
    FAKE_JUDGES,
    JUDGE_SPECS,
    RUBRICS_DIR,
    DraftRubricError,
    FakeJudge,
    JudgeSpec,
    RubricJudge,
    build_judge,
    cache_dir_for,
    load_rubric,
    parse_verdict,
    resolve_judge,
)
from evalh.models import Case, Judge, Verdict
from evalh.providers import LLMResponse, ProviderError, ReplayMiss


@dataclass
class ScriptedProvider:
    """Returns a fixed reply (or raises) and records every call it receives."""

    reply: str | Callable[[str], str] = '{"verdict": "pass", "reason": "ok"}'
    error: Exception | None = None
    prompt_tokens: int = 11
    completion_tokens: int = 7
    latency_s: float = 0.25
    created_at: str = ""
    calls: list[dict] = field(default_factory=list)
    name: str = "scripted"
    model: str = "scripted-1"

    def complete(
        self,
        prompt: str,
        *,
        system: str = "",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        json_object: bool = False,
    ) -> LLMResponse:
        self.calls.append(
            {
                "prompt": prompt,
                "system": system,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "json_object": json_object,
            }
        )
        if self.error is not None:
            raise self.error
        text = self.reply(prompt) if callable(self.reply) else self.reply
        return LLMResponse(
            text=text,
            model=self.model,
            provider=self.name,
            latency_s=self.latency_s,
            prompt_tokens=self.prompt_tokens,
            completion_tokens=self.completion_tokens,
            created_at=self.created_at,
        )


def case_a(case_id: str = "a1", label: bool | None = True) -> Case:
    return Case(
        case_id=case_id,
        suite="A",
        input={
            "section": "threads: the number of worker threads. Default 8.",
            "setting": "threads",
            "heading_path": "Configuration > Threads",
        },
        human_label=label,
    )


def case_b(case_id: str = "b1", label: bool | None = True) -> Case:
    return Case(
        case_id=case_id,
        suite="B",
        input={
            "question": "How many threads by default?",
            "passages": "[1] The default is 8 threads.",
            "answer": "Eight [1].",
        },
        human_label=label,
    )


SPEC_A = JUDGE_SPECS["A-v1-qwen7b"]
SPEC_B = JUDGE_SPECS["B-v2-haiku"]


def make_rubrics(tmp_path: Path, status: str) -> Path:
    """Copy the real rubrics into tmp with the first line set to `status`."""
    out = tmp_path / "rubrics"
    out.mkdir()
    for path in RUBRICS_DIR.glob("*.md"):
        lines = path.read_text(encoding="utf-8").split("\n")
        lines[0] = f"status: {status}"
        (out / path.name).write_text("\n".join(lines), encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# Rubric files and the registry
# ---------------------------------------------------------------------------
def test_shipped_rubrics_are_approved_and_frozen() -> None:
    for stem in ("A_v1", "A_v2", "B_v1", "B_v2"):
        text = (RUBRICS_DIR / f"{stem}.md").read_text(encoding="utf-8")
        assert text.split("\n", 1)[0] == "status: approved"
        assert "TODO-OWNER" not in text
        rubric = load_rubric(stem)
        assert rubric.approved
        assert rubric.system and rubric.prompt_template


def test_load_rubric_rejects_bad_names_and_malformed_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        load_rubric("../A_v1")
    (tmp_path / "X_v1.md").write_text("no status line\n## system\ns\n## prompt\np\n", "utf-8")
    with pytest.raises(ValueError, match="status"):
        load_rubric("X_v1", tmp_path)
    (tmp_path / "Y_v1.md").write_text("status: draft\n## system\ns\n", "utf-8")
    with pytest.raises(ValueError, match="prompt"):
        load_rubric("Y_v1", tmp_path)


def test_registry_has_every_suite_rubric_and_model() -> None:
    assert len(JUDGE_SPECS) == 12
    for suite in "AB":
        for version in ("v1", "v2"):
            for tag in ("qwen7b", "llama3b", "haiku"):
                spec = JUDGE_SPECS[f"{suite}-{version}-{tag}"]
                assert spec.suite == suite
                assert spec.rubric == f"{suite}_{version}"
                assert spec.temperature == 0.0
                assert spec.max_tokens == 256
    assert JUDGE_SPECS["A-v1-qwen7b"].model == "qwen2.5:7b-instruct-q3_K_M"
    assert JUDGE_SPECS["B-v2-llama3b"].model == "llama3.2:3b"
    assert JUDGE_SPECS["A-v2-haiku"].provider == "anthropic"
    assert JUDGE_SPECS["A-v2-haiku"].model == "claude-haiku-4-5"


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("spec_id", sorted(JUDGE_SPECS))
def test_render_is_deterministic_and_contains_input(spec_id: str) -> None:
    spec = JUDGE_SPECS[spec_id]
    judge = RubricJudge(spec, ScriptedProvider())
    case = case_a() if spec.suite == "A" else case_b()
    first = judge.render(case)
    assert first == judge.render(case)
    system, prompt = first
    assert system
    for value in case.input.values():
        assert value in prompt
    assert '"verdict"' in prompt and "{" in prompt  # JSON example survived str.format


def test_render_does_not_leak_label_or_meta() -> None:
    case = Case(
        "a9",
        "A",
        {"section": "S", "setting": "x", "heading_path": "H"},
        True,
        meta={"secret": "ANSWER-KEY"},
    )
    _, prompt = RubricJudge(SPEC_A, ScriptedProvider()).render(case)
    assert "ANSWER-KEY" not in prompt


def test_render_does_not_reformat_braces_inside_input() -> None:
    case = Case(
        "a2", "A", {"section": "use {braces} and {0}", "setting": "x", "heading_path": "H"}, True
    )
    _, prompt = RubricJudge(SPEC_A, ScriptedProvider()).render(case)
    assert "use {braces} and {0}" in prompt


def test_render_rejects_wrong_suite_and_missing_fields() -> None:
    judge = RubricJudge(SPEC_A, ScriptedProvider())
    with pytest.raises(ValueError, match="suite"):
        judge.render(case_b())
    with pytest.raises(ValueError, match="missing"):
        judge.render(Case("a3", "A", {"section": "only"}, True))


# ---------------------------------------------------------------------------
# Strict parsing
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("reply", "label"),
    [
        ('{"verdict": "pass", "reason": "defines it"}', True),
        ('{"verdict": "fail", "reason": "only a link"}', False),
        ('```json\n{"verdict": "pass"}\n```', True),
        ('Sure! Here is my verdict: {"verdict": "fail", "reason": "x"} Hope that helps.', False),
        ('{"verdict": "  Pass  "}', True),
        ('{"verdict": "FAIL"}', False),
        ('{"verdict": "pass", "reason": "ok",}', True),
    ],
)
def test_accepted_replies(reply: str, label: bool) -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider(reply=reply)).judge(case_a())
    assert verdict.label is label
    assert verdict.error == ""
    assert verdict.raw == reply


@pytest.mark.parametrize(
    "reply",
    [
        '{"reason": "no verdict key"}',
        '{"verdict": "maybe"}',
        '{"verdict": true}',
        '{"verdict": 1}',
        '{"verdict": null}',
        '["pass"]',
        '"pass"',
        "pass",
        "",
        "   ",
        "I think the section documents it.",
        '{"verdict": "pass"',
    ],
)
def test_unparseable_replies_are_none_with_error(reply: str) -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider(reply=reply)).judge(case_a())
    assert verdict.label is None
    assert verdict.error.startswith("unparseable:")
    assert verdict.raw == reply


def test_non_string_reason_is_dropped_not_fatal() -> None:
    assert parse_verdict('{"verdict": "pass", "reason": 5}') == (True, "", "")


def test_reason_is_kept() -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider()).judge(case_a())
    assert verdict.reason == "ok"


# ---------------------------------------------------------------------------
# Provider behaviour
# ---------------------------------------------------------------------------
def test_provider_error_is_an_outage_not_a_verdict() -> None:
    # No key, Ollama down, retries exhausted: the run must stop, not score a disagreement.
    provider = ScriptedProvider(error=ProviderError("boom"))
    with pytest.raises(ProviderError, match="boom"):
        RubricJudge(SPEC_A, provider).judge(case_a())
    assert len(provider.calls) == 1


def test_provider_error_propagates_in_every_mode(tmp_path: Path) -> None:
    (tmp_path / "r").mkdir()
    rubrics = make_rubrics(tmp_path / "r", "approved")
    live = build_judge(
        "A-v1-qwen7b",
        cache_dir=tmp_path / "c",
        offline=False,
        inner=ScriptedProvider(error=ProviderError("model down")),
        rubrics_dir=rubrics,
    )
    with pytest.raises(ProviderError, match="model down"):
        live.judge(case_a())
    replay = build_judge(
        "A-v1-qwen7b",
        cache_dir=tmp_path / "c",
        offline=True,
        inner=ScriptedProvider(),
        rubrics_dir=rubrics,
    )
    with pytest.raises(ReplayMiss):
        replay.judge(case_a())


class BudgetExceeded(RuntimeError):
    pass


def test_other_exceptions_propagate() -> None:
    provider = ScriptedProvider(error=BudgetExceeded("cap reached"))
    with pytest.raises(BudgetExceeded):
        RubricJudge(SPEC_A, provider).judge(case_a())
    with pytest.raises(KeyError):
        RubricJudge(SPEC_A, ScriptedProvider(error=KeyError("bug"))).judge(case_a())


def test_call_uses_spec_parameters_and_json_mode() -> None:
    provider = ScriptedProvider()
    judge = RubricJudge(SPEC_A, provider)
    case = case_a()
    judge.judge(case)
    system, prompt = judge.render(case)
    assert provider.calls == [
        {
            "prompt": prompt,
            "system": system,
            "temperature": 0.0,
            "max_tokens": 256,
            "json_object": True,
        }
    ]


def test_tokens_latency_and_cached_are_copied() -> None:
    class CachedFlag(ScriptedProvider):
        def complete(self, prompt: str, **kwargs) -> LLMResponse:  # type: ignore[override]
            response = super().complete(prompt, **kwargs)
            return LLMResponse(**{**response.__dict__, "cached": True})

    verdict = RubricJudge(SPEC_A, CachedFlag()).judge(case_a())
    assert (verdict.prompt_tokens, verdict.completion_tokens) == (11, 7)
    assert verdict.latency_s == 0.25
    assert verdict.cached is True
    plain = RubricJudge(SPEC_A, ScriptedProvider()).judge(case_a())
    assert plain.cached is False


def test_custom_spec_and_judge_protocol() -> None:
    spec = JudgeSpec("custom", "B", "fake", "m", "B_v1", max_tokens=64, temperature=0.2)
    provider = ScriptedProvider()
    judge = RubricJudge(spec, provider)
    assert isinstance(judge, Judge)
    judge.judge(case_b())
    assert provider.calls[0]["max_tokens"] == 64
    assert provider.calls[0]["temperature"] == 0.2


# ---------------------------------------------------------------------------
# Draft guard and cache order
# ---------------------------------------------------------------------------
def test_live_call_on_draft_rubric_is_refused(tmp_path: Path) -> None:
    rubrics = make_rubrics(tmp_path, "draft")
    with pytest.raises(DraftRubricError, match=r"rubric A_v1 is a draft.*PREREG\.md"):
        build_judge(
            "A-v1-qwen7b",
            cache_dir=tmp_path / "c",
            offline=False,
            inner=ScriptedProvider(),
            rubrics_dir=rubrics,
        )


def test_a_draft_rubric_is_refused_live(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    rubrics = make_rubrics(tmp_path / "d", "draft")
    with pytest.raises(DraftRubricError):
        build_judge("B-v1-llama3b", cache_dir=tmp_path / "c", offline=False, rubrics_dir=rubrics)


def test_replay_and_allow_draft_and_approved_are_allowed(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    rubrics = make_rubrics(tmp_path / "d", "draft")
    for offline, allow in ((True, False), (False, True)):
        judge = build_judge(
            "A-v1-qwen7b",
            cache_dir=tmp_path / "c",
            offline=offline,
            allow_draft=allow,
            inner=ScriptedProvider(),
            rubrics_dir=rubrics,
        )
        assert judge.judge_id == "A-v1-qwen7b"
    (tmp_path / "ok").mkdir()
    approved = make_rubrics(tmp_path / "ok", "approved")
    judge = build_judge(
        "A-v1-qwen7b",
        cache_dir=tmp_path / "c",
        offline=False,
        inner=ScriptedProvider(),
        rubrics_dir=approved,
    )
    assert judge.rubric.approved


def test_unknown_judge_id(tmp_path: Path) -> None:
    with pytest.raises(KeyError, match="unknown judge"):
        build_judge("nope", cache_dir=tmp_path, offline=True)


def test_cache_is_outermost_so_replay_never_reaches_wrap_or_inner(tmp_path: Path) -> None:
    (tmp_path / "r").mkdir()
    rubrics = make_rubrics(tmp_path / "r", "approved")
    wrap_calls: list[str] = []

    class Guard:
        def __init__(self, inner: ScriptedProvider) -> None:
            self.inner = inner

        @property
        def name(self) -> str:
            return self.inner.name

        @property
        def model(self) -> str:
            return self.inner.model

        def complete(self, prompt: str, **kwargs) -> LLMResponse:
            wrap_calls.append(prompt)
            return self.inner.complete(prompt, **kwargs)

    inner = ScriptedProvider()
    kwargs = dict(cache_dir=tmp_path / "cache", wrap=Guard, inner=inner, rubrics_dir=rubrics)

    live = build_judge("A-v1-qwen7b", offline=False, **kwargs)
    first = live.judge(case_a())
    assert (len(wrap_calls), len(inner.calls)) == (1, 1)
    assert first.cached is False

    replay = build_judge("A-v1-qwen7b", offline=True, **kwargs)
    second = replay.judge(case_a())
    assert (len(wrap_calls), len(inner.calls)) == (1, 1)  # unchanged: served from cache
    assert second.cached is True
    assert (second.label, second.raw) == (first.label, first.raw)

    # A miss in replay stops the run rather than becoming a failed verdict, and never calls out.
    other = Case(
        "a4", "A", {"section": "different text", "setting": "x", "heading_path": "H"}, True
    )
    with pytest.raises(ProviderError, match="replay mode"):
        replay.judge(other)
    assert (len(wrap_calls), len(inner.calls)) == (1, 1)


def test_no_fallback_provider_is_added(tmp_path: Path) -> None:
    (tmp_path / "r").mkdir()
    rubrics = make_rubrics(tmp_path / "r", "approved")
    failing = ScriptedProvider(error=ProviderError("model down"))
    judge = build_judge(
        "A-v1-qwen7b",
        cache_dir=tmp_path / "c",
        offline=False,
        inner=failing,
        rubrics_dir=rubrics,
    )
    with pytest.raises(ProviderError, match="model down"):
        judge.judge(case_a())
    assert len(failing.calls) == 1  # one attempt, and no other model was asked


# ---------------------------------------------------------------------------
# Fake judges
# ---------------------------------------------------------------------------
def labelled_cases(n: int = 40) -> list[Case]:
    return [
        Case(f"c{i}", "A", {"section": "s", "setting": "x", "heading_path": "H"}, i % 3 != 0)
        for i in range(n)
    ]


def test_fake_registry_ids() -> None:
    assert (
        set(FAKE_JUDGES)
        == set(FAKE_JUDGE_IDS)
        == {
            "fake-perfect",
            "fake-inverted",
            "fake-random",
            "fake-always-pass",
            "fake-unparseable",
        }
    )
    assert all(isinstance(j, Judge) for j in FAKE_JUDGES.values())
    with pytest.raises(ValueError):
        FakeJudge("fake-bogus")


def test_fake_perfect_and_inverted() -> None:
    for case in labelled_cases():
        assert FAKE_JUDGES["fake-perfect"].judge(case).label is case.human_label
        assert FAKE_JUDGES["fake-inverted"].judge(case).label is (not case.human_label)
    unlabelled = Case("u", "B", {}, None)
    for jid in ("fake-perfect", "fake-inverted"):
        verdict = FAKE_JUDGES[jid].judge(unlabelled)
        assert verdict.label is None and verdict.error


def test_fake_always_pass_and_unparseable() -> None:
    for case in labelled_cases(10):
        assert FAKE_JUDGES["fake-always-pass"].judge(case).label is True
        assert FAKE_JUDGES["fake-unparseable"].judge(case).label is None
    assert FAKE_JUDGES["fake-always-pass"].judge(Case("u", "A", {}, None)).label is True


def test_fake_random_is_stable_seeded_and_label_independent() -> None:
    cases = labelled_cases(200)
    judge = FakeJudge("fake-random", seed=7)
    labels = [judge.judge(c).label for c in cases]
    assert labels == [FakeJudge("fake-random", seed=7).judge(c).label for c in cases]
    assert labels != [FakeJudge("fake-random", seed=8).judge(c).label for c in cases]
    assert all(label is not None for label in labels)
    assert 0.35 < sum(labels) / len(labels) < 0.65
    # Same verdict whatever the human label is.
    flipped = [Case(c.case_id, c.suite, c.input, not c.human_label) for c in cases]
    assert labels == [judge.judge(c).label for c in flipped]


def test_resolve_judge_returns_fake_without_touching_cache(tmp_path: Path) -> None:
    judge = resolve_judge("fake-perfect", cache_dir=tmp_path / "never", offline=True)
    assert judge is FAKE_JUDGES["fake-perfect"]
    assert not (tmp_path / "never").exists()


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------
def test_verdict_records_model_rubric_hash_and_creation_time() -> None:
    provider = ScriptedProvider(created_at="2026-10-01T10:00:00+00:00", model="scripted-dated")
    judge = RubricJudge(SPEC_A, provider)
    verdict = judge.judge(case_a())
    assert verdict.model == "scripted-dated"  # what answered, not what was configured
    assert verdict.rubric_sha256 == judge.rubric.sha256 and len(verdict.rubric_sha256) == 64
    assert verdict.created_at == "2026-10-01T10:00:00+00:00"
    assert verdict.error_kind == ""


def test_live_reply_without_a_timestamp_is_stamped_now() -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider()).judge(case_a())
    assert verdict.created_at.endswith("+00:00")


def test_cache_hit_keeps_the_time_the_response_was_created(tmp_path: Path) -> None:
    (tmp_path / "r").mkdir()
    rubrics = make_rubrics(tmp_path / "r", "approved")
    kwargs = dict(cache_dir=tmp_path / "c", rubrics_dir=rubrics, inner=ScriptedProvider())
    first = build_judge("A-v1-qwen7b", offline=False, **kwargs).judge(case_a())
    again = build_judge("A-v1-qwen7b", offline=True, **kwargs).judge(case_a())
    assert again.cached and not first.cached
    assert first.created_at and again.created_at == first.created_at
    assert again.model == first.model == "scripted-1"


def test_rubric_hash_ignores_the_status_line_but_not_the_wording(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    (tmp_path / "ok").mkdir()
    draft = load_rubric("A_v1", make_rubrics(tmp_path / "d", "draft"))
    approved = load_rubric("A_v1", make_rubrics(tmp_path / "ok", "approved"))
    assert draft.status != approved.status and draft.sha256 == approved.sha256
    edited = type(draft)(draft.status, draft.system + " Be brief.", draft.prompt_template)
    assert edited.sha256 != draft.sha256
    assert load_rubric("B_v1").sha256 != load_rubric("A_v1").sha256


def test_old_verdict_files_load_without_the_new_fields() -> None:
    old = {
        "case_id": "c",
        "judge_id": "j",
        "label": True,
        "reason": "",
        "raw": "",
        "prompt_tokens": 1,
        "completion_tokens": 2,
        "latency_s": 0.5,
        "cached": False,
        "error": "",
    }
    verdict = Verdict.from_dict(old)
    assert (verdict.model, verdict.rubric_sha256, verdict.created_at, verdict.error_kind) == (
        "",
        "",
        "",
        "",
    )


# ---------------------------------------------------------------------------
# Draft runs must not seed confirmatory runs
# ---------------------------------------------------------------------------
def test_draft_and_approved_rubrics_use_different_cache_directories(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    (tmp_path / "ok").mkdir()
    draft = load_rubric("A_v1", make_rubrics(tmp_path / "d", "draft"))
    approved = load_rubric("A_v1", make_rubrics(tmp_path / "ok", "approved"))
    live = tmp_path / ".cache" / "llm"
    assert cache_dir_for(live, approved) == live
    assert (
        cache_dir_for(live, draft)
        == tmp_path / ".cache" / DRAFT_CACHE_NAME
        == (tmp_path / ".cache" / "llm-draft")
    )


def test_a_draft_run_is_never_served_to_an_approved_run(tmp_path: Path) -> None:
    (tmp_path / "d").mkdir()
    (tmp_path / "ok").mkdir()
    draft_rubrics = make_rubrics(tmp_path / "d", "draft")
    approved_rubrics = make_rubrics(tmp_path / "ok", "approved")  # identical but for the status
    live_cache = tmp_path / ".cache" / "llm"

    # 1. A dry run under the draft rubric calls the model and caches the answer.
    draft_provider = ScriptedProvider(reply='{"verdict": "fail", "reason": "draft run"}')
    draft = build_judge(
        "A-v1-qwen7b",
        cache_dir=live_cache,
        offline=False,
        allow_draft=True,
        inner=draft_provider,
        rubrics_dir=draft_rubrics,
    )
    draft_verdict = draft.judge(case_a())
    assert len(draft_provider.calls) == 1 and not draft_verdict.cached
    assert any((tmp_path / ".cache" / "llm-draft").rglob("*.json"))
    assert not live_cache.exists()  # nothing reached the confirmatory cache

    # The draft's own replay still works.
    draft_replay = build_judge(
        "A-v1-qwen7b",
        cache_dir=live_cache,
        offline=True,
        inner=ScriptedProvider(),
        rubrics_dir=draft_rubrics,
    )
    assert draft_replay.judge(case_a()).cached

    # 2. The same prompt under the approved rubric is a miss: replay refuses, live calls the model.
    approved_replay = build_judge(
        "A-v1-qwen7b",
        cache_dir=live_cache,
        offline=True,
        inner=ScriptedProvider(),
        rubrics_dir=approved_rubrics,
    )
    assert approved_replay.render(case_a()) == draft.render(case_a())  # the very same prompt
    with pytest.raises(ReplayMiss):
        approved_replay.judge(case_a())

    approved_provider = ScriptedProvider(reply='{"verdict": "pass", "reason": "approved run"}')
    approved = build_judge(
        "A-v1-qwen7b",
        cache_dir=live_cache,
        offline=False,
        inner=approved_provider,
        rubrics_dir=approved_rubrics,
    )
    verdict = approved.judge(case_a())
    assert len(approved_provider.calls) == 1 and not verdict.cached
    assert verdict.label is True and verdict.reason == "approved run"
    assert any(live_cache.rglob("*.json"))


# ---------------------------------------------------------------------------
# Context truncation
# ---------------------------------------------------------------------------
def test_ollama_prompt_that_may_have_been_cut_is_a_context_verdict() -> None:
    edge = SPEC_A.num_ctx - SPEC_A.max_tokens  # 8192 - 256
    fits = RubricJudge(SPEC_A, ScriptedProvider(prompt_tokens=edge - 1)).judge(case_a())
    assert fits.label is True and fits.error_kind == ""

    cut = RubricJudge(SPEC_A, ScriptedProvider(prompt_tokens=edge)).judge(case_a())
    assert cut.label is None and cut.error_kind == "context"
    assert cut.error.startswith("context:") and "8192" in cut.error
    assert cut.raw  # the reply is kept for the audit, but never parsed into a label
    assert cut.prompt_tokens == edge and cut.model == "scripted-1"


def test_context_check_applies_to_ollama_only() -> None:
    hosted = RubricJudge(SPEC_B, ScriptedProvider(prompt_tokens=500_000))
    assert hosted.judge(case_b()).label is True
    no_window = JudgeSpec("w", "A", "ollama", "m", "A_v1", num_ctx=None)
    assert RubricJudge(no_window, ScriptedProvider(prompt_tokens=500_000)).judge(case_a()).label


# ---------------------------------------------------------------------------
# Strict parsing: duplicate keys, error kinds
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "reply",
    [
        '{"verdict": "pass", "reason": "a", "verdict": "fail"}',
        '{"verdict": "fail", "verdict": "fail"}',
        '```json\n{"verdict": "pass", "verdict": "pass"}\n```',
        'Sure: {"verdict": "pass", "reason": "x", "reason": "y"}',
    ],
)
def test_duplicate_keys_are_unparseable(reply: str) -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider(reply=reply)).judge(case_a())
    assert verdict.label is None
    assert verdict.error_kind == "unparseable"
    assert "duplicate key" in verdict.error


def test_unparseable_replies_carry_their_kind() -> None:
    for reply in ("pass", '{"verdict": "maybe"}', ""):
        verdict = RubricJudge(SPEC_A, ScriptedProvider(reply=reply)).judge(case_a())
        assert (verdict.label, verdict.error_kind) == (None, "unparseable")
    assert FAKE_JUDGES["fake-unparseable"].judge(case_a()).error_kind == "unparseable"
    assert FAKE_JUDGES["fake-perfect"].judge(case_a()).error_kind == ""


def test_verdict_round_trips_through_json() -> None:
    verdict = RubricJudge(SPEC_A, ScriptedProvider(created_at="2026-10-01T00:00:00+00:00")).judge(
        case_a()
    )
    assert Verdict.from_dict(json.loads(json.dumps(verdict.as_dict()))) == verdict


def test_rubrics_match_the_hashes_frozen_with_the_preregistration() -> None:
    """Editing a frozen rubric needs a dated amendment in PREREG.md and a new hash file entry."""
    frozen = {}
    for line in (
        (RUBRICS_DIR.parent / "results" / "rubric_hashes.txt").read_text("utf-8").splitlines()
    ):
        if line and not line.startswith("#"):
            stem, digest = line.split()
            frozen[stem] = digest
    assert frozen == {stem: load_rubric(stem).sha256 for stem in ("A_v1", "A_v2", "B_v1", "B_v2")}
