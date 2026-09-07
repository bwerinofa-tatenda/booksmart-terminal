"""Tests for ClaudeProvider, the one provider that talks to the Anthropic API.

Pins the request the provider builds and the response it returns, at the seam a
caller observes: the kwargs handed to ``client.messages.create`` and the
``AIResponse`` that comes back. No real API calls; ``anthropic.AsyncAnthropic``
is monkeypatched.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import anthropic
import pytest

from booksmart.ai.providers import ClaudeProvider

_RETIRED_MODEL = "claude-sonnet-4-20250514"
_SOURCE_ROOTS = ("src", "scripts")


@dataclass
class _Block:
    type: str
    text: str = ""
    thinking: str = ""


@dataclass
class _Usage:
    input_tokens: int = 100
    output_tokens: int = 20
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0


@dataclass
class _Message:
    content: list[_Block]
    usage: _Usage = field(default_factory=_Usage)


class _Capture:
    """Holds the kwargs the provider sent and the reply it gets back."""

    def __init__(self, message: _Message) -> None:
        self.message = message
        self.kwargs: dict | None = None

    @property
    def sent(self) -> dict:
        assert self.kwargs is not None, "provider never called messages.create"
        return self.kwargs


class _FakeMessages:
    def __init__(self, capture: _Capture) -> None:
        self._capture = capture

    async def create(self, **kwargs):
        self._capture.kwargs = kwargs
        return self._capture.message


class _FakeAsyncAnthropic:
    def __init__(self, capture: _Capture) -> None:
        self.messages = _FakeMessages(capture)


def _install(monkeypatch, message: _Message | None = None) -> _Capture:
    if message is None:
        message = _Message(content=[_Block(type="text", text="OK response")])
    capture = _Capture(message)
    monkeypatch.setattr(
        anthropic, "AsyncAnthropic", lambda **_kw: _FakeAsyncAnthropic(capture)
    )
    return capture


def _provider() -> ClaudeProvider:
    return ClaudeProvider(api_key="test-key")


async def test_default_model_is_not_the_retired_sonnet_4_id(monkeypatch):
    capture = _install(monkeypatch)

    await _provider().generate("system", "user")

    sent_model = capture.sent["model"]
    assert sent_model != _RETIRED_MODEL, (
        f"ClaudeProvider defaulted to {sent_model!r}, which is retired and is "
        "400-rejected; expected a current Claude model id"
    )
    assert sent_model == "claude-opus-5", (
        f"expected the default model to be claude-opus-5, sent {sent_model!r}"
    )


async def test_sampling_parameters_are_never_sent(monkeypatch):
    """Sending temperature and top_p together 400s on every Claude 4+ model, and
    all three sampling parameters 400 on Opus 4.7 and later. The orchestrator
    passes both, so the provider must drop them rather than forward them."""
    capture = _install(monkeypatch)

    await _provider().generate("system", "user", temperature=0.35, top_p=0.9)

    forwarded = sorted(
        k for k in ("temperature", "top_p", "top_k") if k in capture.sent
    )
    assert not forwarded, (
        f"ClaudeProvider forwarded sampling parameter(s) {forwarded} to the "
        "Anthropic API; Claude 4+ rejects temperature with top_p, and Opus 4.7+ "
        "rejects all three"
    )


async def test_reasoning_effort_reaches_the_request(monkeypatch):
    capture = _install(monkeypatch)

    await _provider().generate("system", "user", reasoning_effort="high")

    assert capture.sent.get("output_config") == {"effort": "high"}, (
        "reasoning_effort='high' did not become output_config={'effort': 'high'}; "
        f"sent output_config={capture.sent.get('output_config')!r}"
    )
    assert capture.sent.get("thinking") == {"type": "adaptive"}, (
        "an effort request must enable adaptive thinking; sent "
        f"thinking={capture.sent.get('thinking')!r}"
    )


@pytest.mark.parametrize(
    ("requested", "expected"),
    [
        ("minimal", "low"),
        ("low", "low"),
        ("medium", "medium"),
        ("high", "high"),
        ("XHigh", "xhigh"),
        ("max", "max"),
    ],
)
async def test_effort_scale_maps_onto_the_anthropic_tiers(
    monkeypatch, requested, expected
):
    """The configured scale is OpenRouter's (minimal|low|medium|high|xhigh).
    Anthropic's is low|medium|high|xhigh|max, so 'minimal' has to fold."""
    capture = _install(monkeypatch)

    await _provider().generate(
        "system", "user", reasoning_effort=requested, max_tokens=64000
    )

    assert capture.sent.get("output_config") == {"effort": expected}, (
        f"reasoning_effort={requested!r} should send effort={expected!r}; sent "
        f"{capture.sent.get('output_config')!r}"
    )


@pytest.mark.parametrize("disabled", ["none", "off", "", "  ", None, "nonsense"])
async def test_no_effort_means_no_thinking_block(monkeypatch, disabled):
    capture = _install(monkeypatch)

    await _provider().generate("system", "user", reasoning_effort=disabled)

    assert "thinking" not in capture.sent, (
        f"reasoning_effort={disabled!r} must not enable thinking; sent "
        f"thinking={capture.sent.get('thinking')!r}"
    )
    assert "output_config" not in capture.sent, (
        f"reasoning_effort={disabled!r} must send no effort; sent "
        f"output_config={capture.sent.get('output_config')!r}"
    )


async def test_effort_is_capped_when_max_tokens_has_no_headroom(monkeypatch):
    """xhigh and max need max_tokens >= 64000 or thinking eats the whole budget
    and the response comes back truncated. Every call site here passes 1024 to
    8192, so the cap is what keeps a config change from emptying the reply."""
    capture = _install(monkeypatch)

    await _provider().generate(
        "system", "user", reasoning_effort="xhigh", max_tokens=8192
    )

    assert capture.sent.get("output_config") == {"effort": "high"}, (
        "effort xhigh with max_tokens=8192 must be capped to high; sent "
        f"{capture.sent.get('output_config')!r}"
    )


async def test_text_is_selected_by_block_type_not_by_index(monkeypatch):
    """With thinking enabled the first content block is a thinking block, so
    content[0].text either raises or returns the reasoning instead of the answer."""
    capture = _install(
        monkeypatch,
        _Message(
            content=[
                _Block(type="thinking", thinking="considering the question"),
                _Block(type="text", text="the answer"),
            ]
        ),
    )

    resp = await _provider().generate("system", "user", reasoning_effort="high")

    assert resp.text == "the answer", (
        "expected the first text block, got "
        f"{resp.text!r}; content[0] was a thinking block"
    )
    assert capture.sent is not None


async def test_system_prompt_carries_a_cache_control_marker(monkeypatch):
    capture = _install(monkeypatch)

    await _provider().generate("a long stable system prefix", "user")

    system = capture.sent["system"]
    assert isinstance(system, list), (
        f"system must be a content array to carry cache_control; got {type(system).__name__}"
    )
    assert system[0].get("cache_control") == {"type": "ephemeral"}, (
        "the system prefix must be marked cacheable; got "
        f"cache_control={system[0].get('cache_control')!r}"
    )
    assert system[0].get("text") == "a long stable system prefix", (
        f"the system text was altered: {system[0].get('text')!r}"
    )


async def test_cached_tokens_are_read_back_off_the_usage_block(monkeypatch):
    _install(
        monkeypatch,
        _Message(
            content=[_Block(type="text", text="OK")],
            usage=_Usage(
                input_tokens=100, output_tokens=20, cache_read_input_tokens=90
            ),
        ),
    )

    resp = await _provider().generate("system", "user")

    assert resp.cached_tokens == 90, (
        f"cache_read_input_tokens=90 should surface as cached_tokens; got {resp.cached_tokens}"
    )
    assert resp.total_tokens == 120, (
        f"total_tokens should stay input+output=120; got {resp.total_tokens}"
    )


def test_no_source_file_sends_the_retired_model_id():
    """The id 400s at Anthropic, and providers.py records that OpenRouter retired
    its slug too. A probe still naming it reports a healthy API as down, which is
    the expensive direction for a diagnostic. Comments are exempt: a comment
    cannot be sent to an API, and one of them is the record of why it moved."""
    repo = Path(__file__).resolve().parents[2]
    offenders = []
    for root in _SOURCE_ROOTS:
        for path in sorted((repo / root).rglob("*.py")):
            lines = path.read_text(encoding="utf-8").splitlines()
            for number, line in enumerate(lines, start=1):
                if _RETIRED_MODEL in line and not line.lstrip().startswith("#"):
                    offenders.append(f"{path.relative_to(repo).as_posix()}:{number}")

    assert not offenders, (
        f"{_RETIRED_MODEL} is retired and 400-rejected, but is still sent from "
        + ", ".join(offenders)
    )
