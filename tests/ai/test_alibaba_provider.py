"""Tests for the Alibaba (Bailian/DashScope) provider — Qwen-direct.

Pins:
- The explicit context-cache marker is sent on the system-prompt prefix when
  ``explicit_cache=True`` (Anthropic-style ``cache_control`` block), and a plain
  string when False.
- The POST goes to ``{base_url}/chat/completions`` with a Bearer header.
- Base URL normalisation (trailing slash) is handled.
- The response is parsed, and cached_tokens are read from BOTH the OpenAI-compat
  shape (``usage.prompt_tokens_details.cached_tokens``) and the DashScope-native
  shape (``usage.prompt_cache_hit_tokens``).
- HTTP >= 400 raises a RuntimeError carrying the status code.

No real API calls — ``httpx.AsyncClient`` is monkeypatched.
"""

from __future__ import annotations

import json

import httpx
import pytest

from booksmart.ai.providers import AlibabaProvider

_BASE = "https://workspace.maas.aliyuncs.com/compatible-mode/v1"


class _FakeResponse:
    """Minimal httpx.Response stand-in."""

    def __init__(self, status_code: int, payload: dict) -> None:
        self.status_code = status_code
        self._payload = payload
        self.reason_phrase = "OK" if status_code < 400 else "ERROR"
        self.text = json.dumps(payload)

    def json(self) -> dict:
        return self._payload


class _FakeClient:
    """Captures the request and returns a scripted response. Drop-in for the
    ``async with httpx.AsyncClient(...)`` block the provider uses."""

    def __init__(self, response: _FakeResponse) -> None:
        self.response = response
        self.captured_url: str | None = None
        self.captured_headers: dict | None = None
        self.captured_payload: dict | None = None

    async def __aenter__(self) -> "_FakeClient":
        return self

    async def __aexit__(self, *exc) -> None:
        return None

    async def post(self, url: str, *, headers=None, json=None) -> _FakeResponse:
        self.captured_url = url
        self.captured_headers = dict(headers or {})
        self.captured_payload = json
        return self.response


def _ok_payload(*, cached: int = 0, dashscope_cached: int = 0) -> dict:
    usage: dict = {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}
    if cached:
        usage["prompt_tokens_details"] = {"cached_tokens": cached}
    if dashscope_cached:
        usage["prompt_cache_hit_tokens"] = dashscope_cached
    return {
        "model": "qwen3.7-max",
        "choices": [{"message": {"role": "assistant", "content": "OK response"}}],
        "usage": usage,
    }


def _patch_httpx(monkeypatch, fake: _FakeClient) -> None:
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda *a, **kw: fake, raising=True
    )


async def test_explicit_cache_marker_sent(monkeypatch):
    fake = _FakeClient(_FakeResponse(200, _ok_payload()))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("key", base_url=_BASE, explicit_cache=True)
    resp = await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)

    payload = fake.captured_payload
    system_msg = payload["messages"][0]
    # The system prompt becomes a content array carrying cache_control.
    assert system_msg["role"] == "system"
    assert isinstance(system_msg["content"], list)
    block = system_msg["content"][0]
    assert block["type"] == "text"
    assert block["text"] == "SYS"
    assert block["cache_control"] == {"type": "ephemeral"}
    # User prompt stays a plain string.
    assert payload["messages"][1] == {"role": "user", "content": "USR"}
    # Response parsed.
    assert resp.text == "OK response"
    assert resp.provider == "alibaba"
    assert resp.model == "qwen3.7-max"


async def test_no_cache_sends_plain_string(monkeypatch):
    fake = _FakeClient(_FakeResponse(200, _ok_payload()))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("key", base_url=_BASE, explicit_cache=False)
    await provider.generate("SYS", "USR", model="qwen3.7-plus", max_tokens=10)

    system_msg = fake.captured_payload["messages"][0]
    # With cache off, the system prompt is a plain string — identical to the
    # other OpenAI-compatible providers.
    assert system_msg == {"role": "system", "content": "SYS"}


async def test_url_and_auth_header(monkeypatch):
    fake = _FakeClient(_FakeResponse(200, _ok_payload()))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("secret-key", base_url=_BASE, explicit_cache=False)
    await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)

    assert fake.captured_url == f"{_BASE}/chat/completions"
    assert fake.captured_headers["Authorization"] == "Bearer secret-key"


async def test_base_url_trailing_slash_normalised(monkeypatch):
    fake = _FakeClient(_FakeResponse(200, _ok_payload()))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("key", base_url=_BASE + "/", explicit_cache=False)
    await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)

    # No double slash despite the trailing slash on the configured base URL.
    assert fake.captured_url == f"{_BASE}/chat/completions"


async def test_cached_tokens_from_openai_shape(monkeypatch):
    fake = _FakeClient(_FakeResponse(200, _ok_payload(cached=88)))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("key", base_url=_BASE, explicit_cache=True)
    resp = await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)

    assert resp.cached_tokens == 88


async def test_cached_tokens_from_dashscope_shape(monkeypatch):
    # No prompt_tokens_details at all — only the DashScope-native field.
    fake = _FakeClient(_FakeResponse(200, _ok_payload(dashscope_cached=44)))
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("key", base_url=_BASE, explicit_cache=True)
    resp = await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)

    assert resp.cached_tokens == 44


async def test_http_error_raises_runtime_error(monkeypatch):
    fake = _FakeClient(
        _FakeResponse(401, {"error": {"message": "Invalid api-key"}})
    )
    _patch_httpx(monkeypatch, fake)

    provider = AlibabaProvider("bad", base_url=_BASE, explicit_cache=True)
    with pytest.raises(RuntimeError, match="401"):
        await provider.generate("SYS", "USR", model="qwen3.7-max", max_tokens=10)


def test_is_available_reflects_key():
    assert AlibabaProvider("key", base_url=_BASE).is_available() is True
    assert AlibabaProvider("", base_url=_BASE).is_available() is False
