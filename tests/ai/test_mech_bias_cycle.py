"""Phase 5 / D4 — the bias cycle runs with specialists off.

The live loop skips a slot whenever no specialist bias snapshot is current
(``main.py``'s freshness gate). That gate is fine; the defect was upstream —
``_build_specialist_bias_cycle`` returned None outright whenever
``AI_SPECIALIST_ENABLED`` was false, so no snapshot was ever produced and every
slot skipped. Measured on 1,200 recent attempts: 970 were
``PIPELINE_ERROR / NO_CURRENT_SPECIALIST_BIAS``, never reaching ``build_context``.

The 2026-07-30 ruling behind that early return said "there is no mechanical
specialist to fall back to". Phase 4a made that false. These tests pin the
repeal: specialists off + mech dimensions on ⇒ a panel is still built, from ctx,
with no LLM call.

**This is the check that would have caught `51ce0ab` before it shipped.**
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus

_NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


class _StubContextEngine:
    delta_tracker = None

    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, **kwargs):
        del context, kwargs
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        return AIResponse(
            text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0
        )


class _StubRuntime:
    """Stands in for the specialist runtime. Its panel call MUST NOT be reached
    on the mechanical path — reaching it means an LLM fan-out survived."""

    _provider = "openrouter"
    _model = "deepseek/deepseek-v4-flash:free"
    _level_grid = 2.0

    def __init__(self) -> None:
        self.calls = 0

    async def generate_panel(self, ctx, *, cycle_id=None):
        self.calls += 1
        raise AssertionError("the LLM panel fan-out ran on the mechanical path")


def _orchestrator(*, mech_dimensions_enabled: bool, runtime: _StubRuntime):
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        brief_mode="mech",
        mech_dimensions_enabled=mech_dimensions_enabled,
        specialist_runtime=runtime,
    )


# ── The panel builder ────────────────────────────────────────────────────────


def test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx():
    """The panel contract: every key present, a no-input key as a typed DEFER.

    ``classify_all`` omits keys with no input, which is right for the DIRECTIVE
    but would silently shrink a panel — fusion and persistence both count over
    ``findings``, so a short dict is a miscount, not an absence.
    """
    o = _orchestrator(mech_dimensions_enabled=True, runtime=_StubRuntime())
    panel = o._build_mech_panel({}, "cycle-1", ladder={}, now=_NOW)

    assert set(panel.findings) == {
        "svi",
        "cumulative_delta",
        "liquidity",
        "volume_profile",
        "large_trades",
        "options",
    }
    assert all(f.degraded for f in panel.findings.values())
    assert panel.cycle_id == "cycle-1"


def test_the_mech_panel_reports_zero_paid_calls():
    """Call accounting must not be forged — the Phase 7 gauges read these.

    ``invoked_keys`` is the true call count (a cache hit is not a call, a
    timed-out paid call is). Stamping anything non-empty here would fabricate the
    measurement the sprint closes against.
    """
    o = _orchestrator(mech_dimensions_enabled=True, runtime=_StubRuntime())
    panel = o._build_mech_panel({}, "cycle-1", ladder={}, now=_NOW)

    assert panel.invoked_keys == ()
    assert panel.cache_hit_keys == ()
    assert len(panel.no_call_keys) == 6


def test_a_raising_ladder_read_degrades_to_an_empty_ladder():
    """``delta_tracker`` is None on this stub ⇒ the ladder read raises ⇒ ``{}``.

    The read moved OUT of the panel builder and up to the cycle (council #21 —
    one read per cycle, shared with the swap and the distiller), so the
    never-raises guarantee is asserted where the read now lives.
    """
    o = _orchestrator(mech_dimensions_enabled=True, runtime=_StubRuntime())
    ladder = o._read_regime_ladder("GCZ6:COMEX")  # must not raise
    assert ladder == {}

    panel = o._build_mech_panel({}, "cycle-1", ladder=ladder, now=_NOW)
    assert len(panel.findings) == 6


# ── The repealed guard ───────────────────────────────────────────────────────


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def _run_cycle(o):
    return asyncio.run(
        o._build_specialist_bias_cycle(
            "GCZ6:COMEX", source_killzone="NY_AM", cycle_mode="live_bias"
        )
    )


def test_specialists_off_and_mech_off_still_declines_the_cycle(_init_bd, monkeypatch):
    """The 2026-07-30 ruling is intact wherever the mechanical path is dark."""
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    rt = _StubRuntime()
    o = _orchestrator(mech_dimensions_enabled=False, runtime=rt)

    assert _run_cycle(o) is None
    assert rt.calls == 0


def test_specialists_off_but_mech_on_builds_a_panel_without_the_llm(
    _init_bd, monkeypatch
):
    """The repeal: the cycle gets past the guard and never calls the fan-out.

    It is asserted through the runtime's call counter rather than the cycle's
    return value: the cycle continues into brief generation and persistence,
    which this lightweight harness does not stand up, so the return value is not
    the claim. What IS the claim is that the guard no longer short-circuits and
    no LLM panel ran — the runtime raises if it is ever reached.
    """
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    rt = _StubRuntime()
    o = _orchestrator(mech_dimensions_enabled=True, runtime=rt)

    seen: dict = {}
    real = o._build_mech_panel

    def _spy(ctx, cycle_id, **kwargs):
        panel = real(ctx, cycle_id, **kwargs)
        seen["panel"] = panel
        return panel

    monkeypatch.setattr(o, "_build_mech_panel", _spy)
    _run_cycle(o)

    assert "panel" in seen, "the guard still short-circuited before the panel"
    assert rt.calls == 0, "an LLM panel fan-out survived"
    assert len(seen["panel"].findings) == 6
