"""Commit B wiring tests for the Plan-1 emission decision (shadow mode).

Drive ``AIOrchestrator.generate_signal`` end-to-end with a scripted provider
(house pattern of ``tests/ai/test_orchestrator_attempts.py``) and assert the
shadow-mode contract: the decision is COMPUTED + PERSISTED but changes NO
behavior — the signal still emits with its declared confidence, the breakdown
rides ``signal["emission_decision"]`` and the attempt's ``decision_json``, and a
would-block fixture logs one ``EMISSION-DIVERGENCE`` WARNING. Legacy mode stays
byte-identical (no decision, no key, no log). Panel threading is proven by the
E1 component reflecting the panel's per-direction dims rather than the None
fallback.

Local fakes only (no conftest changes); ``bd_session`` provides the in-memory
booksmart_data store.
"""

from __future__ import annotations

import json
import logging

import pytest
from sqlalchemy import select

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.booksmart_data_models import SignalAttemptModel
from booksmart.core.event_bus import EventBus

_LONG_SIGNAL = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 3372.0 - 3373.0\n"
    "Stop Loss: 3370.0 (below POC)\n"
    "Targets:\n"
    "T1: 3375.0 (tier:A, VP level)\n"
    "T2: 3378.0 (tier:B, wall)\n"
)


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        self._ctx = ctx if ctx is not None else {"killzone": {"name": "LON1", "slot": 1}}

    async def build_context(self, instrument: str) -> dict:
        return {**self._ctx, "instrument": instrument}


class _StubPromptBuilder:
    def build_macro_prompt(self, context: dict) -> tuple[str, str]:
        del context
        return "system macro", "user macro"

    def build_signal_prompt(
        self, context: dict, macro_brief: str = "", uoa_context: str = "", bias_status=None
    ) -> tuple[str, str]:
        del context, macro_brief, uoa_context, bias_status
        return "system signal", "user signal"

    def build_brief_prompt(
        self, context: dict, uoa_summary_text: str | None = None, **kwargs
    ) -> tuple[str, str]:
        del context, uoa_summary_text, kwargs
        return "system brief", "user brief"


class _ScriptedProvider:
    """Provider returning a queued list of response texts in call order."""

    def __init__(self, name: str, *, responses: list[str]) -> None:
        self.name = name
        self.responses = list(responses)

    def is_available(self) -> bool:
        return True

    async def generate(
        self, system_prompt: str, user_prompt: str, *, model: str = "", **kwargs
    ) -> AIResponse:
        del system_prompt, user_prompt, kwargs
        if not self.responses:
            raise RuntimeError(f"{self.name}: no more scripted responses")
        return AIResponse(
            text=self.responses.pop(0),
            provider=self.name,
            model=model or f"{self.name}-default",
            total_tokens=42,
            latency_ms=5.0,
        )


class _StubPanel:
    """Minimal FusionPanel stand-in: per-direction dims lookup only."""

    def __init__(self, dims: dict[str, int]) -> None:
        self._dims = dims

    def dimensions_for_bias(self, bias: str) -> int:
        return self._dims.get(bias, 0)


def _orchestrator(*, mode: str, ctx: dict | None = None) -> AIOrchestrator:
    provider = _ScriptedProvider("deepseek", responses=["macro brief", _LONG_SIGNAL])
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(ctx),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        emission_decision_mode=mode,
    )


async def _attempt_rows(bd_session) -> list[SignalAttemptModel]:
    async with bd_session.get_bd_session() as db:
        return list((await db.execute(select(SignalAttemptModel))).scalars().all())


async def test_shadow_mode_emits_unchanged_and_records_decision(bd_session, caplog):
    """Shadow: signal emits with its declared tier, payload carries the decision,
    a would-block fixture (no live price -> H2_NO_LIVE_PRICE) logs a divergence,
    and the attempt row's decision_json round-trips the same breakdown."""
    orch = _orchestrator(mode="shadow")  # ctx has no delta.last_price -> live None
    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6")

    # (1) emits unchanged
    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "MEDIUM"  # shadow never mutates the tier

    # (2) payload carries the decision, stamped with the mode
    decision = signal["emission_decision"]
    assert isinstance(decision, dict)
    assert decision["mode"] == "shadow"
    assert decision["emit"] is False  # H2 blocked it (would_block)
    assert decision["primary_reason"] == "H2_NO_LIVE_PRICE"
    assert decision["gates"]["H1"] == "PASS"

    # (2b) divergence WARNING fired
    assert "EMISSION-DIVERGENCE" in caplog.text

    # (4) attempt row carries decision_json matching the payload breakdown
    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].decision_json is not None
    assert json.loads(rows[0].decision_json) == decision


async def test_legacy_mode_computes_nothing(bd_session, caplog):
    """Legacy: byte-identical to pre-Plan-1 — no decision key, no log, no
    decision_json on the attempt."""
    orch = _orchestrator(mode="legacy")
    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert "emission_decision" not in signal
    assert "EMISSION-DIVERGENCE" not in caplog.text

    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].decision_json is None


async def test_panel_threading_feeds_e1_from_panel_dims(bd_session, caplog):
    """A threaded FusionPanel reaches decide_emission: E1 = aligned - opposed
    from the panel (5.0), not the panel-None fallback (0.0, brief absent). A live
    price makes the signal a clean emit (no divergence)."""
    orch = _orchestrator(mode="shadow", ctx={"delta": {"last_price": 3373.0}})
    panel = _StubPanel({"LONG": 5, "SHORT": 0})
    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6", fusion_panel=panel)

    assert signal is not None
    decision = signal["emission_decision"]
    assert decision["components"]["E1"] == 5.0  # panel path, not fallback 0.0
    assert decision["emit"] is True
    assert decision["final_tier"] == "MEDIUM"
    # clean emit: final tier equals declared confidence -> no divergence line
    assert "EMISSION-DIVERGENCE" not in caplog.text
