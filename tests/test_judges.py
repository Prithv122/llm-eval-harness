"""Judge tests: rendering, strict parsing, the draft-rubric guard, cache order, fake judges.

No network and no model: every provider here is a scripted in-memory stand-in.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from evalh.judges import (
    FAKE_JUDGE_IDS,
    FAKE_JUDGES,
    JUDGE_SPECS,
    RUBRICS_DIR,
    DraftRubricError,
    FakeJudge,
    JudgeSpec,
    RubricJudge,
    build_judge,
    load_rubric,
    parse_verdict,
    resolve_judge,
)
from evalh.models import Case, Judge
from evalh.providers import LLMResponse, ProviderError


@dataclass
class ScriptedProvider:
    """Returns a fixed reply (or raises) and records every call it receives."""

    reply: str | Callable[[str], str] = '{"verdict": "pass", "reason": "ok"}'
    error: Exception | None = None
    prompt_tokens: int = 11
    completion_tokens: int = 7
    latency_s: float = 0.25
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
        )


def case_a(case_id: str = "a1", label: bool | None = True) -> Case:
    return Case(
        case_id=case_id,
        suite="A",
        input={
            "section": "threads: the number of worker threads. Default 8.",
            "setting": "threads",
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
def test_shipped_rubrics_are_drafts_with_owner_marker() -> None:
    for stem in ("A_v1", "A_v2", "B_v1", "B_v2"):
        text = (RUBRICS_DIR / f"{stem}.md").read_text(encoding="utf-8")
        assert text.split("\n", 1)[0] == "status: draft"
        assert "TODO-OWNER: rewrite or approve" in text
        rubric = load_rubric(stem)
        assert not rubric.approved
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
    case = Case("a9", "A", {"section": "S", "setting": "x"}, True, meta={"secret": "ANSWER-KEY"})
    _, prompt = RubricJudge(SPEC_A, ScriptedProvider()).render(case)
    assert "ANSWER-KEY" not in prompt


def test_render_does_not_reformat_braces_inside_input() -> None:
    case = Case("a2", "A", {"section": "use {braces} and {0}", "setting": "x"}, True)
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
def test_provider_error_becomes_none_verdict() -> None:
    provider = ScriptedProvider(error=ProviderError("boom"))
    verdict = RubricJudge(SPEC_A, provider).judge(case_a())
    assert verdict.label is None
    assert verdict.error == "provider: boom"
    assert verdict.judge_id == SPEC_A.judge_id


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


def test_default_shipped_rubric_is_refused_live(tmp_path: Path) -> None:
    with pytest.raises(DraftRubricError):
        build_judge("B-v1-llama3b", cache_dir=tmp_path / "c", offline=False)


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

    # A miss in replay is a provider error -> a None verdict, and still no call out.
    other = Case("a4", "A", {"section": "different text", "setting": "x"}, True)
    miss = replay.judge(other)
    assert miss.label is None and miss.error.startswith("provider: replay mode")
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
    verdict = judge.judge(case_a())
    assert verdict.label is None and "model down" in verdict.error
    assert len(failing.calls) == 1


# ---------------------------------------------------------------------------
# Fake judges
# ---------------------------------------------------------------------------
def labelled_cases(n: int = 40) -> list[Case]:
    return [Case(f"c{i}", "A", {"section": "s", "setting": "x"}, i % 3 != 0) for i in range(n)]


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
