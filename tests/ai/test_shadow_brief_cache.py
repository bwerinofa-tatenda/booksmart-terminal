"""Shadow brief-cache read-only seam.

When ``external_brief_cache=True`` + ``brief_source`` is the prod orchestrator,
``_ensure_canonical_brief`` reads prod's cached canonical brief and NEVER calls
``generate_brief_result``. A cold prod cache returns ``("", None)`` and
``generate_signal`` proceeds brief-less (prod's own no-brief degradation path).
"""

from __future__ import annotations

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import ParsedBrief


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        self._ctx = ctx or {"instrument": "GCM6", "killzone": {"name": "LON1", "slot": 1}}

    async def build_context(self, instrument: str) -> dict:
        return {**self._ctx, "instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        # Capture what macro_brief the signal stage saw.
        self.last_macro_brief = macro_brief
        return "system signal", "user signal"

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        return "system brief", "user brief"


class _ScriptedProvider:
    def __init__(self, name: str, *, responses: list[str | Exception]) -> None:
        self.name = name
        self.responses = list(responses)

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        next_resp = self.responses.pop(0)
        if isinstance(next_resp, Exception):
            raise next_resp
        return AIResponse(
            text=next_resp,
            provider=self.name,
            model=model or f"{self.name}-default",
            total_tokens=10,
            latency_ms=1.0,
        )


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def _make_shadow(prod, *, micro_responses: list[str | Exception]) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider("deepseek", responses=micro_responses))
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        external_brief_cache=True,
        brief_source=prod,
    )


def _make_prod() -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider("deepseek", responses=[]))
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )


def _boom(*args, **kwargs):
    raise AssertionError("generate_brief_result must NOT be called by the shadow")


async def test_reads_prod_cache_without_generating():
    prod = _make_prod()
    parsed = ParsedBrief(
        regime="CONTINUATION",
        bias="LONG",
        conviction="STRONG",
        primary_p=0.6,
        dimensions_aligned=3,
        invalidation=None,
        malformed=False,
        raw="BRIEF",
    )
    prod._latest_canonical_brief = ("BRIEF", parsed)

    shadow = _make_shadow(prod, micro_responses=[])
    shadow.generate_brief_result = _boom  # would raise if called

    text, got = await shadow._ensure_canonical_brief({"instrument": "GCM6"})
    assert text == "BRIEF"
    assert got is parsed


async def test_cold_cache_returns_empty_without_generating():
    prod = _make_prod()
    assert prod._latest_canonical_brief is None

    shadow = _make_shadow(prod, micro_responses=[])
    shadow.generate_brief_result = _boom

    text, got = await shadow._ensure_canonical_brief({"instrument": "GCM6"})
    assert text == ""
    assert got is None


async def test_generate_signal_runs_briefless_on_cold_prod_cache(_init_bd):
    """Full generate_signal against a cold prod cache must not raise and must
    feed an empty macro_brief into the signal prompt."""
    prod = _make_prod()  # cold cache

    micro_output = "SIGNAL TYPE: NO SIGNAL\nWaiting for confluence."
    shadow = _make_shadow(prod, micro_responses=[micro_output])
    shadow.generate_brief_result = _boom  # shadow must never generate

    result = await shadow.generate_signal("GCM6")
    assert result is None  # NO_SIGNAL path
    # The signal prompt saw an empty macro brief (cold cache -> "").
    assert shadow.prompts.last_macro_brief == ""
