"""Contract tests for the confidence-adjusted pre-trade veto.

``AIOrchestrator._veto_signal`` applies a dimension threshold matched to the
proposed signal's DECLARED confidence (HIGH >= 3 / MEDIUM >= 2 / LOW >= 1 + a
tight trigger-invalidation stop). A flat ">= 3" (the old behaviour) vetoed every MEDIUM/LOW
signal the skill is allowed to emit. These verify the prompt carries the tiered
thresholds and the declared confidence, and that PASS/VETO parsing is unchanged.

A recording provider captures the prompts so we assert on the contract rather
than on (non-deterministic) model behaviour. Construction mirrors
``tests/ai/test_orchestrator_parse.py``.
"""

from __future__ import annotations

import asyncio

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        del context, macro_brief, uoa_context, bias_status
        return "system", "user"


class _RecordingProvider:
    """Captures the (system, user) prompts of the last generate call."""

    name = "deepseek"

    def __init__(self, reply: str = "PASS") -> None:
        self.reply = reply
        self.system: str | None = None
        self.user: str | None = None

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, **kwargs) -> AIResponse:
        del kwargs
        self.system = system_prompt
        self.user = user_prompt
        return AIResponse(
            text=self.reply, provider=self.name, model="m", total_tokens=1, latency_ms=0.0
        )


def _make(provider: _RecordingProvider) -> AIOrchestrator:
    pm = ProviderManager(default="deepseek")
    pm.register("deepseek", provider)
    return AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
    )


def _run_veto(provider: _RecordingProvider, signal_text: str, signal_type: str, confidence):
    return asyncio.run(_make(provider)._veto_signal(signal_text, signal_type, confidence))


def test_veto_prompt_lists_tiered_thresholds():
    prov = _RecordingProvider("PASS")
    result = _run_veto(prov, "SIGNAL TYPE: LONG\nCONFIDENCE: LOW\n", "LONG", "LOW")
    assert result is None  # PASS
    assert "HIGH requires >=3" in prov.system
    assert "MEDIUM requires >=2" in prov.system
    assert "LOW requires >=1" in prov.system
    assert "trigger-invalidation stop" in prov.system
    # The flow trio must still collapse to one vote inside the threshold check.
    assert "ONE dimension" in prov.system


def test_veto_user_prompt_carries_declared_confidence():
    for conf in ("HIGH", "MEDIUM", "LOW"):
        prov = _RecordingProvider("PASS")
        _run_veto(prov, "body", "LONG", conf)
        assert f"declared confidence: {conf}" in prov.user


def test_veto_none_confidence_defaults_to_medium():
    prov = _RecordingProvider("PASS")
    _run_veto(prov, "body", "SHORT", None)
    assert "declared confidence: MEDIUM" in prov.user


def test_veto_returns_reason_on_veto():
    prov = _RecordingProvider("VETO: opposite case is stronger")
    result = _run_veto(prov, "body", "LONG", "LOW")
    assert result == "opposite case is stronger"


def test_veto_pass_returns_none():
    prov = _RecordingProvider("PASS (survives scrutiny)")
    assert _run_veto(prov, "body", "LONG", "HIGH") is None
