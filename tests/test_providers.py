"""AnthropicProvider tests: request building, response parsing, errors and retries.

`_post_json` is monkeypatched everywhere, so nothing here touches the network.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from evalh import providers
from evalh.cache import JsonCache
from evalh.providers import (
    ANTHROPIC_URL,
    AnthropicProvider,
    CachedProvider,
    DuplicateKeyError,
    LLMProvider,
    LLMResponse,
    ProviderError,
    ReplayMiss,
    extract_json,
)

GOOD = {
    "id": "msg_1",
    "type": "message",
    "role": "assistant",
    "model": "claude-haiku-4-5",
    "content": [
        {"type": "text", "text": '{"verdict": '},
        {"type": "thinking", "thinking": "ignored"},
        {"type": "text", "text": '"pass"}'},
    ],
    "stop_reason": "end_turn",
    "usage": {"input_tokens": 120, "output_tokens": 9},
}


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    slept: list[float] = []
    monkeypatch.setattr(providers.time, "sleep", slept.append)
    return slept


def patch_post(monkeypatch: pytest.MonkeyPatch, *replies: Any) -> list[dict]:
    """Make `_post_json` return/raise each reply in turn; return the recorded calls."""
    calls: list[dict] = []
    queue = list(replies)

    def fake(url: str, payload: dict, headers: dict, timeout: float) -> dict:
        calls.append({"url": url, "payload": payload, "headers": headers, "timeout": timeout})
        reply = queue.pop(0) if len(queue) > 1 else queue[0]
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(providers, "_post_json", fake)
    return calls


def test_request_is_built_to_the_messages_api_shape(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.delenv("ANTHROPIC_WORKSPACE_ID", raising=False)
    calls = patch_post(monkeypatch, GOOD)
    provider = AnthropicProvider("claude-haiku-4-5", api_key="test-key")
    provider.complete(
        "Is it?", system="Be strict.", temperature=0.0, max_tokens=256, json_object=True
    )

    (call,) = calls
    assert call["url"] == ANTHROPIC_URL == "https://api.anthropic.com/v1/messages"
    assert call["headers"] == {"x-api-key": "test-key", "anthropic-version": "2023-06-01"}
    assert call["payload"] == {
        "model": "claude-haiku-4-5",
        "max_tokens": 256,
        "temperature": 0.0,
        "system": "Be strict.",
        "messages": [{"role": "user", "content": "Is it?"}],
    }
    assert "response_format" not in call["payload"]  # json_object is accepted and ignored


def test_empty_system_is_omitted(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = patch_post(monkeypatch, GOOD)
    AnthropicProvider("m", api_key="k").complete("hi")
    assert "system" not in calls[0]["payload"]
    assert calls[0]["payload"]["max_tokens"] == 1024


def test_response_is_parsed(monkeypatch: pytest.MonkeyPatch) -> None:
    patch_post(monkeypatch, GOOD)
    response = AnthropicProvider("claude-haiku-4-5", api_key="k").complete("hi")
    assert response.text == '{"verdict": "pass"}'  # text blocks joined, thinking skipped
    assert response.model == "claude-haiku-4-5"
    assert response.provider == "anthropic"
    assert response.prompt_tokens == 120
    assert response.completion_tokens == 9
    assert response.finish_reason == "end_turn"
    assert response.latency_s >= 0
    assert response.cached is False


def test_provider_satisfies_protocol_and_names() -> None:
    provider = AnthropicProvider("some-model", api_key="k")
    assert isinstance(provider, LLMProvider)
    assert provider.name == "anthropic"
    assert provider.model == "some-model"


def test_missing_usage_and_stop_reason_default_to_zero_and_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    patch_post(monkeypatch, {"content": [{"type": "text", "text": "x"}]})
    response = AnthropicProvider("m", api_key="k").complete("hi")
    assert (response.prompt_tokens, response.completion_tokens, response.finish_reason) == (
        0,
        0,
        "",
    )
    assert response.model == "m"


def test_missing_key_raises_without_calling(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    calls = patch_post(monkeypatch, GOOD)
    with pytest.raises(ProviderError, match="ANTHROPIC_API_KEY"):
        AnthropicProvider("m").complete("hi")
    assert calls == []


def test_key_is_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "env-key")
    calls = patch_post(monkeypatch, GOOD)
    AnthropicProvider("m").complete("hi")
    assert calls[0]["headers"]["x-api-key"] == "env-key"


def test_workspace_id_is_sent_as_its_header(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.delenv("ANTHROPIC_WORKSPACE_ID", raising=False)
    calls = patch_post(monkeypatch, GOOD)
    AnthropicProvider("m", api_key="k", workspace_id="wrkspc_test").complete("hi")
    assert calls[0]["headers"] == {
        "x-api-key": "k",
        "anthropic-version": "2023-06-01",
        "anthropic-workspace-id": "wrkspc_test",
    }


def test_workspace_id_is_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.setenv("ANTHROPIC_WORKSPACE_ID", "  wrkspc_env  ")
    calls = patch_post(monkeypatch, GOOD)
    AnthropicProvider("m", api_key="k").complete("hi")
    assert calls[0]["headers"]["anthropic-workspace-id"] == "wrkspc_env"


@pytest.mark.parametrize("value", [None, "", "   "])
def test_no_workspace_header_when_unset_or_blank(
    monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    if value is None:
        monkeypatch.delenv("ANTHROPIC_WORKSPACE_ID", raising=False)
    else:
        monkeypatch.setenv("ANTHROPIC_WORKSPACE_ID", value)
    calls = patch_post(monkeypatch, GOOD)
    AnthropicProvider("m", api_key="k").complete("hi")
    assert "anthropic-workspace-id" not in calls[0]["headers"]


def test_workspace_id_is_not_part_of_the_cache_key(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The header only routes billing, so a reply cached without it replays with it."""
    monkeypatch.setenv("SECRETS_NO_KEYRING", "1")
    monkeypatch.delenv("ANTHROPIC_WORKSPACE_ID", raising=False)
    calls = patch_post(monkeypatch, GOOD)
    cache = JsonCache(tmp_path)
    CachedProvider(AnthropicProvider("m", api_key="k"), cache).complete("hi")
    scoped = AnthropicProvider("m", api_key="k", workspace_id="wrkspc_test")
    hit = CachedProvider(scoped, JsonCache(tmp_path), offline=True).complete("hi")
    assert hit.cached is True
    assert len(calls) == 1


@pytest.mark.parametrize("bad", [{}, {"content": "text"}, {"error": "x"}, {"content": None}])
def test_unexpected_shape_raises(monkeypatch: pytest.MonkeyPatch, bad: dict) -> None:
    patch_post(monkeypatch, bad)
    with pytest.raises(ProviderError, match="unexpected response shape"):
        AnthropicProvider("m", api_key="k").complete("hi")


def test_http_400_is_not_retried(monkeypatch: pytest.MonkeyPatch, no_sleep: list[float]) -> None:
    calls = patch_post(monkeypatch, ProviderError("HTTP 400 from u: invalid_request_error"))
    with pytest.raises(ProviderError, match="HTTP 400"):
        AnthropicProvider("m", api_key="k").complete("hi")
    assert len(calls) == 1
    assert no_sleep == []


def test_http_401_is_not_retried(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = patch_post(monkeypatch, ProviderError("HTTP 401 from u: authentication_error"))
    with pytest.raises(ProviderError, match="HTTP 401"):
        AnthropicProvider("m", api_key="k").complete("hi")
    assert len(calls) == 1


@pytest.mark.parametrize("code", [429, 500, 503, 529])
def test_transient_http_errors_are_retried_then_succeed(
    monkeypatch: pytest.MonkeyPatch, no_sleep: list[float], code: int
) -> None:
    calls = patch_post(monkeypatch, ProviderError(f"HTTP {code} from u: busy"), GOOD)
    response = AnthropicProvider("m", api_key="k").complete("hi")
    assert response.text == '{"verdict": "pass"}'
    assert len(calls) == 2
    assert len(no_sleep) == 1


def test_at_most_two_retries(monkeypatch: pytest.MonkeyPatch, no_sleep: list[float]) -> None:
    calls = patch_post(monkeypatch, ProviderError("HTTP 529 from u: overloaded"))
    with pytest.raises(ProviderError, match="HTTP 529"):
        AnthropicProvider("m", api_key="k").complete("hi")
    assert len(calls) == 3  # first try + 2 retries
    assert len(no_sleep) == 2


def test_overloaded_error_body_with_http_200_is_retried(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    overloaded = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}
    calls = patch_post(monkeypatch, overloaded, GOOD)
    response = AnthropicProvider("m", api_key="k").complete("hi")
    assert response.text == '{"verdict": "pass"}'
    assert len(calls) == 2


def test_non_transient_error_body_raises_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    bad = {"type": "error", "error": {"type": "invalid_request_error", "message": "nope"}}
    calls = patch_post(monkeypatch, bad)
    with pytest.raises(ProviderError, match="invalid_request_error"):
        AnthropicProvider("m", api_key="k").complete("hi")
    assert len(calls) == 1


# ---------------------------------------------------------------------------
# CachedProvider: created_at and replay misses
# ---------------------------------------------------------------------------
class Echo:
    name = "echo"
    model = "echo-1"

    def __init__(self) -> None:
        self.calls = 0

    def complete(self, prompt: str, **kwargs: Any) -> LLMResponse:
        self.calls += 1
        return LLMResponse(text="ok", model="echo-1-dated", provider="echo", prompt_tokens=3)


def test_cached_provider_stamps_and_keeps_created_at(tmp_path: Path) -> None:
    inner = Echo()
    cache = JsonCache(tmp_path)
    live = CachedProvider(inner, cache).complete("p")
    assert live.cached is False
    assert live.created_at.endswith("+00:00")

    (entry_file,) = tmp_path.rglob("*.json")
    stored = json.loads(entry_file.read_text(encoding="utf-8"))["value"]
    assert stored["created_at"] == live.created_at

    hit = CachedProvider(inner, JsonCache(tmp_path), offline=True).complete("p")
    assert hit.cached is True
    assert hit.created_at == live.created_at  # when it was produced, not when it was replayed
    assert hit.model == "echo-1-dated"
    assert inner.calls == 1


def test_an_entry_cached_before_created_at_existed_still_loads(tmp_path: Path) -> None:
    inner = Echo()
    cache = JsonCache(tmp_path)
    provider = CachedProvider(inner, cache)
    provider.complete("p")
    (entry_file,) = tmp_path.rglob("*.json")
    entry = json.loads(entry_file.read_text(encoding="utf-8"))
    del entry["value"]["created_at"]
    entry_file.write_text(json.dumps(entry), encoding="utf-8")

    hit = CachedProvider(inner, JsonCache(tmp_path), offline=True).complete("p")
    assert hit.cached is True and hit.created_at == "" and hit.text == "ok"


def test_a_replay_miss_is_a_provider_error_that_never_calls_out(tmp_path: Path) -> None:
    inner = Echo()
    with pytest.raises(ReplayMiss, match="replay mode") as raised:
        CachedProvider(inner, JsonCache(tmp_path), offline=True).complete("p")
    assert isinstance(raised.value, ProviderError)
    assert inner.calls == 0


# ---------------------------------------------------------------------------
# extract_json: strict duplicate keys
# ---------------------------------------------------------------------------
def test_duplicate_keys_are_rejected_only_when_asked() -> None:
    text = '{"verdict": "pass", "reason": "x", "verdict": "fail"}'
    assert extract_json(text)["verdict"] == "fail"  # default: last one wins, as before
    with pytest.raises(DuplicateKeyError, match="verdict"):
        extract_json(text, reject_duplicate_keys=True)


@pytest.mark.parametrize(
    "text",
    [
        '```json\n{"a": 1, "a": 2}\n```',
        'Sure: {"a": 1, "a": 2} done',
        '{"a": 1, "a": 2,}',
        '{"outer": {"a": 1, "a": 2}}',
    ],
)
def test_duplicate_keys_are_rejected_through_every_repair(text: str) -> None:
    with pytest.raises(ValueError, match="duplicate key"):
        extract_json(text, reject_duplicate_keys=True)


def test_strict_mode_accepts_ordinary_json() -> None:
    assert extract_json('Here: {"a": 1, "b": {"a": 2}}', reject_duplicate_keys=True) == {
        "a": 1,
        "b": {"a": 2},
    }
