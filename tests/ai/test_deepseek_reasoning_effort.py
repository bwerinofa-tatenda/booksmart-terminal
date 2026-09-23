"""Tests for DeepSeek-direct ``reasoning_effort`` handling.

Pins the fix for the deterministic veto bug: the DeepSeek API 400s on
``reasoning_effort=none`` ("unknown variant `none`, expected one of high, low,
medium, max, xhigh"), and ``max`` exhausts the max_tokens budget on the pro
reasoning model, yielding empty content. The provider must therefore OMIT the
field unless given a value DeepSeek accepts, and only for deepseek-v4 models and
deepseek-flash.

Regression guard: ``_deepseek_reasoning_effort`` + the request-body behaviour of
``DeepSeekProvider.generate`` (httpx monkeypatched, no real API calls).
"""

from __future__ import annotations

import json

import httpx
import pytest

from booksmart.ai.providers import DeepSeekProvider, _deepseek_reasoning_effort

# ── _deepseek_reasoning_effort ───────────────────────────────────────────────


@pytest.mark.parametrize(
    "effort, model, expected",
    [
        # Valid levels pass through for v4 reasoning models.
        ("high", "deepseek-v4-pro", "high"),
        ("low", "deepseek-v4-pro", "low"),
        ("medium", "deepseek-v4-pro", "medium"),
        ("max", "deepseek-v4-pro", "max"),
        ("xhigh", "deepseek-v4-pro", "xhigh"),
        # The v4-flash model also accepts reasoning_effort.
        ("high", "deepseek-v4-flash", "high"),
        ("medium", "deepseek-v4-flash", "medium"),
        # V4.1 Flash on the DeepSeek API is named deepseek-flash.
        ("high", "deepseek-flash", "high"),
        # Whitespace/case tolerated.
        ("  HIGH  ", "deepseek-v4-pro", "high"),
    ],
)
def test_valid_levels_pass_through(effort, model, expected):
    assert _deepseek_reasoning_effort(effort, model) == expected


@pytest.mark.parametrize(
    "effort, model",
    [
        # "none" MUST map to omit — sending it 400s the API.
        ("none", "deepseek-v4-pro"),
        ("none", "deepseek-v4-flash"),
        ("none", "deepseek-flash"),
        # None/empty/disabled variants also omit.
        (None, "deepseek-v4-pro"),
        ("", "deepseek-v4-pro"),
        ("off", "deepseek-v4-pro"),
        ("disabled", "deepseek-v4-pro"),
        ("false", "deepseek-v4-pro"),
        # Unknown values omit (never send something that 400s).
        ("turbo", "deepseek-v4-pro"),
        ("minimal", "deepseek-v4-pro"),
    ],
)
def test_none_and_unknown_omit(effort, model):
    assert _deepseek_reasoning_effort(effort, model) is None


@pytest.mark.parametrize(
    "model",
    ["deepseek-chat", "deepseek-reasoner", "deepseek-coder", "deepseek-flash-lite"],
)
def test_non_v4_models_never_send_effort(model):
    """Only deepseek-v4-* and deepseek-flash honour reasoning_effort. Other
    models ignore or reject it, so it is never returned for them."""
    assert _deepseek_reasoning_effort("high", model) is None
    assert _deepseek_reasoning_effort("none", model) is None


# ── DeepSeekProvider request body ────────────────────────────────────────────


class _FakeResponse:
    def __init__(self) -> None:
        self.status_code = 200
        self.reason_phrase = "OK"
        self.text = json.dumps(
            {
                "model": "deepseek-v4-pro",
                "choices": [
                    {"message": {"role": "assistant", "content": "PASS"}}
                ],
                "usage": {"prompt_tokens": 50, "completion_tokens": 1, "total_tokens": 51},
            }
        )

    def json(self) -> dict:
        return json.loads(self.text)


class _FakeClient:
    def __init__(self) -> None:
        self.captured_payload: dict | None = None

    async def __aenter__(self) -> "_FakeClient":
        return self

    async def __aexit__(self, *exc) -> None:
        return None

    async def post(self, url, *, headers=None, json=None) -> _FakeResponse:
        self.captured_payload = json
        return _FakeResponse()


def _patch(monkeypatch, fake: _FakeClient) -> None:
    monkeypatch.setattr(httpx, "AsyncClient", lambda *a, **kw: fake, raising=True)


async def test_body_omits_reasoning_effort_when_none(monkeypatch):
    """The veto config (AI_VETO_REASONING_EFFORT=none) MUST NOT send the field."""
    fake = _FakeClient()
    _patch(monkeypatch, fake)
    provider = DeepSeekProvider("key")
    await provider.generate(
        "SYS", "USR", model="deepseek-v4-pro", max_tokens=512,
        reasoning_effort="none",
    )
    assert "reasoning_effort" not in fake.captured_payload


async def test_body_sends_reasoning_effort_when_valid(monkeypatch):
    fake = _FakeClient()
    _patch(monkeypatch, fake)
    provider = DeepSeekProvider("key")
    await provider.generate(
        "SYS", "USR", model="deepseek-v4-pro", max_tokens=512,
        reasoning_effort="high",
    )
    assert fake.captured_payload["reasoning_effort"] == "high"


async def test_body_sends_reasoning_effort_for_v41_flash(monkeypatch):
    fake = _FakeClient()
    _patch(monkeypatch, fake)
    provider = DeepSeekProvider("key")
    await provider.generate(
        "SYS", "USR", model="deepseek-flash", max_tokens=512,
        reasoning_effort="high",
    )
    assert fake.captured_payload.get("reasoning_effort") == "high", (
        f"deepseek-flash request body sent reasoning_effort="
        f"{fake.captured_payload.get('reasoning_effort')!r}, expected 'high'"
    )
    assert fake.captured_payload["model"] == "deepseek-flash"


async def test_body_omits_for_non_v4_model_even_with_valid_effort(monkeypatch):
    fake = _FakeClient()
    _patch(monkeypatch, fake)
    provider = DeepSeekProvider("key")
    await provider.generate(
        "SYS", "USR", model="deepseek-chat", max_tokens=512,
        reasoning_effort="high",
    )
    assert "reasoning_effort" not in fake.captured_payload


async def test_body_no_longer_defaults_to_max(monkeypatch):
    """Regression: the old code did ``reasoning_effort or "max"``, which sent
    ``max`` on empty input and exhausted the reasoning budget (empty content).
    Empty/None effort must now OMIT the field instead of forcing max."""
    fake = _FakeClient()
    _patch(monkeypatch, fake)
    provider = DeepSeekProvider("key")
    await provider.generate(
        "SYS", "USR", model="deepseek-v4-pro", max_tokens=512,
        reasoning_effort=None,
    )
    assert "reasoning_effort" not in fake.captured_payload
