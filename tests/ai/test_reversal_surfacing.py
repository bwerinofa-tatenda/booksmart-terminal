"""Phase 4 / P5 — Reversal-against-active-position surfacing.

While a directional position is LIVE (its last target not yet hit), the
orchestrator injects a compact ``<active_position>`` FACT block into the signal
prompt so the micro can weigh an OPPOSING setup as DECISION SUPPORT under the
reversal-bar discipline (promoted permanently into ``trader_expert.md``,
Decision 7). An emitted opposing signal is deterministically LABELED
``reversal_against_position`` (drives the Telegram ``REVERSAL …`` prefix) and
INVALIDATES the prior opposite-side ACTIVE signal (status→INVALIDATED, surfaced
via a ``REVERSED`` ``SignalUpdated``; Decision 5). Dark by default ⇒ no block, no
label, no invalidation ⇒ the signal prompt is byte-identical (the golden guard
``test_prod_orchestrator_unchanged`` anchors that separately).
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalUpdated
from booksmart.signals.bias_tracker import parse_brief_directive

_CTX = {
    "_freshness_meta": {},
    "instrument": "GCM6",
    "delta": {"session_cvd": 0, "timeframes": {
        "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
}


def _active_long(
    *,
    sid: str = "300625NY1",
    instrument: str = "GCM6",
    timestamp: str = "2026-06-30T13:00:00+00:00",
    confidence: str = "MEDIUM",
    status: str = "ACTIVE",
    t1_hit: bool = True,
    t2_hit: bool = False,
    t3_hit: bool = False,
) -> dict:
    """An in-registry ACTIVE LONG with a 3-rung ladder (T1 hit by default)."""
    return {
        "id": sid,
        "instrument": instrument,
        "signal_type": "LONG",
        "status": status,
        "entry_price": 2345.0,
        "stop_loss": 2338.0,
        "confidence": confidence,
        "timestamp": timestamp,
        "targets": [
            {"label": "T1", "price": 2350.0, "hit": t1_hit},
            {"label": "T2", "price": 2355.0, "hit": t2_hit},
            {"label": "T3", "price": 2360.0, "hit": t3_hit},
        ],
    }


# ── PromptBuilder: _format_active_position + splice byte-identity ─────────────


def test_format_active_position_none_returns_empty():
    assert PromptBuilder._format_active_position(None) == ""
    assert PromptBuilder._format_active_position({}) == ""


def test_signal_prompt_byte_identical_without_active_position():
    """Default render == explicit ``active_position=""`` (empty ⇒ no block)."""
    pb = PromptBuilder()
    s_def, u_def = pb.build_signal_prompt(_CTX, macro_brief="Macro.")
    s_empty, u_empty = pb.build_signal_prompt(_CTX, macro_brief="Macro.", active_position="")
    assert (s_def, u_def) == (s_empty, u_empty)
    assert "<active_position" not in u_def


def test_active_position_spliced_once_after_bias_and_before_macro_brief():
    from booksmart.signals.bias_tracker import BiasStatus

    pb = PromptBuilder()
    bias = BiasStatus("HOLDS", None, "none", "LONG", 5)
    block = PromptBuilder._format_active_position(_active_long())
    _, u = pb.build_signal_prompt(
        _CTX, macro_brief="Macro.", bias_status=bias, active_position=block
    )
    assert u.count("<active_position") == 1
    assert (
        u.index("<bias_status")
        < u.index("<active_position")
        < u.index("<macro_brief>")
    )
    # A blank line separates the block from <macro_brief> (populated ⇒ ends "\n\n").
    assert "</active_position>\n\n<macro_brief>" in u


def test_format_active_position_content_facts_and_discipline():
    block = PromptBuilder._format_active_position(_active_long())
    # FACT attributes: side / entry / stop / targets_hit=k/n / next_target.
    assert block.startswith('<active_position side="LONG"')
    assert 'entry="2345"' in block
    assert 'stop="2338"' in block
    assert 'targets_hit="1/3"' in block
    assert 'next_target="T2@2355"' in block
    # Reversal-bar discipline pointer (judgment lives in trader_expert.md).
    assert "DECISION SUPPORT" in block
    assert "REVERSAL" in block and "BAR" in block
    assert "## Reversal Against an Active Position" in block
    assert block.endswith("</active_position>\n\n")


def test_format_active_position_next_target_none_when_all_hit():
    """Formatter is defensive: a fully-hit ladder renders next_target="none"."""
    sig = _active_long(t1_hit=True, t2_hit=True, t3_hit=True)
    block = PromptBuilder._format_active_position(sig)
    assert 'targets_hit="3/3"' in block
    assert 'next_target="none"' in block


# ── Orchestrator selection + injection (_select / _maybe_build) ──────────────


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _RecordingPromptBuilder:
    """Captures the ``active_position`` kwarg the orchestrator forwards (or its
    default empty when the conditional-kwargs idiom omits it)."""

    def __init__(self) -> None:
        self.active_position: str | None = None

    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel="",
                            hunt_directive="", active_position=""):
        del context, macro_brief, uoa_context, bias_status, specialist_panel, hunt_directive
        self.active_position = active_position
        return "system", "user"


class _ScriptedProvider:
    """Returns a fixed micro body so generate_signal emits a parseable signal."""

    name = "deepseek"

    def __init__(self, body: str = "") -> None:
        self.body = body

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        return AIResponse(text=self.body, provider=self.name, model="m",
                          total_tokens=0, latency_ms=0.0)


def _orchestrator(
    *,
    reversal_surfacing_enabled: bool = True,
    prompt_builder=None,
    provider: _ScriptedProvider | None = None,
    event_bus: EventBus | None = None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider or _ScriptedProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=prompt_builder or _RecordingPromptBuilder(),
        event_bus=event_bus or EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        reversal_surfacing_enabled=reversal_surfacing_enabled,
    )


def test_maybe_build_active_position_dark_by_default():
    o = _orchestrator(reversal_surfacing_enabled=False)
    o._active_signals["300625NY1"] = _active_long()
    assert o._maybe_build_active_position("GCM6") == ("", None)


def test_maybe_build_active_position_empty_registry():
    o = _orchestrator()
    assert o._maybe_build_active_position("GCM6") == ("", None)


def test_maybe_build_active_position_live_long():
    o = _orchestrator()
    active = _active_long()  # T1 hit, T2/T3 unhit
    o._active_signals["300625NY1"] = active
    block, selected = o._maybe_build_active_position("GCM6")
    assert selected is active
    assert 'side="LONG"' in block
    assert 'targets_hit="1/3"' in block
    assert 'next_target="T2@2355"' in block


def test_select_active_position_excludes_fully_hit():
    """Finding #4: a signal with NO unhit targets (closed) is excluded."""
    o = _orchestrator()
    o._active_signals["A"] = _active_long(sid="A", t1_hit=True, t2_hit=True, t3_hit=True)
    assert o._select_active_position("GCM6") is None
    assert o._maybe_build_active_position("GCM6") == ("", None)


def test_select_active_position_excludes_targetless():
    o = _orchestrator()
    sig = _active_long(sid="A")
    sig["targets"] = []
    o._active_signals["A"] = sig
    assert o._select_active_position("GCM6") is None


def test_select_active_position_filters_status_and_instrument():
    o = _orchestrator()
    o._active_signals["done"] = _active_long(sid="done", status="INVALIDATED")
    o._active_signals["other"] = _active_long(sid="other", instrument="ESM6")
    assert o._select_active_position("GCM6") is None


def test_select_active_position_picks_most_recent():
    o = _orchestrator()
    older = _active_long(sid="older", timestamp="2026-06-30T13:00:00+00:00")
    newer = _active_long(sid="newer", timestamp="2026-06-30T14:30:00+00:00")
    o._active_signals["older"] = older
    o._active_signals["newer"] = newer
    assert o._select_active_position("GCM6") is newer


def test_signal_recency_key_defensive_on_bad_timestamp():
    o = _orchestrator()
    good = _active_long(sid="good", timestamp="2026-06-30T14:00:00+00:00")
    bad = _active_long(sid="bad", timestamp="not-a-timestamp")
    o._active_signals["good"] = good
    o._active_signals["bad"] = bad
    # The malformed timestamp floors to datetime.min and never wins / raises.
    assert o._select_active_position("GCM6") is good


# ── End-to-end wiring through generate_signal (label + invalidation) ──────────


_SHORT_BODY = (
    "SIGNAL TYPE: SHORT\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 2350.0\n"
    "Stop Loss: 2356.0\n"
    "Targets:\n"
    "T1: 2344.0 (tier:A)\n"
    "T2: 2340.0 (tier:B)\n"
)
_LONG_BODY = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 2351.0\n"
    "Stop Loss: 2345.0\n"
    "Targets:\n"
    "T1: 2356.0 (tier:A)\n"
    "T2: 2360.0 (tier:B)\n"
)


def _brief():
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: SHORT\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        "invalidation: PRICE_CLOSE:ABOVE@2400\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def _run_generate(o: AIOrchestrator):
    parsed = _brief()
    ctx = {
        "instrument": "GCM6",
        "delta": {"last_price": 2350.0},
        # Mechanical geometry anchors the stop on structure; value edges 3 ticks
        # either side of the live price keep both directions inside GC's LOW cap.
        "volume_profile": {"value_area_high": 2350.3, "value_area_low": 2349.7},
    }
    return asyncio.run(
        o.generate_signal("GCM6", macro_brief_override=(parsed.raw, parsed), ctx_override=ctx)
    )


def test_generate_signal_labels_reversal_and_invalidates_prior(_init_bd):
    """Flag on + a live LONG, emit SHORT ⇒ reversal_against_position + prior INVALIDATED + surfaced."""
    rec = _RecordingPromptBuilder()
    bus = EventBus()
    updates: list[SignalUpdated] = []
    bus.subscribe(SignalUpdated, updates.append)
    o = _orchestrator(prompt_builder=rec, provider=_ScriptedProvider(_SHORT_BODY), event_bus=bus)
    active = _active_long()
    o._active_signals[active["id"]] = active

    signal = _run_generate(o)

    # The block reached the builder with the live-position facts.
    assert rec.active_position is not None
    assert 'targets_hit="1/3"' in rec.active_position
    assert 'next_target="T2@2355"' in rec.active_position
    # The emitted SHORT is labeled as opposing the live LONG.
    assert signal is not None and signal["signal_type"] == "SHORT"
    assert signal.get("reversal_against_position") is True
    # Decision 5: the prior opposite-side ACTIVE signal is invalidated + surfaced.
    assert active["status"] == "INVALIDATED"
    reversed_updates = [u for u in updates if u.update_type == "REVERSED"]
    assert len(reversed_updates) == 1
    assert reversed_updates[0].signal_id == active["id"]
    assert reversed_updates[0].confidence == "MEDIUM"


def test_generate_signal_same_side_add_not_labeled(_init_bd):
    """A same-side (LONG) emission over a live LONG is NOT a reversal — no label, prior stays ACTIVE."""
    o = _orchestrator(provider=_ScriptedProvider(_LONG_BODY))
    active = _active_long()
    o._active_signals[active["id"]] = active

    signal = _run_generate(o)

    assert signal is not None and signal["signal_type"] == "LONG"
    assert "reversal_against_position" not in signal
    assert active["status"] == "ACTIVE"


def test_generate_signal_no_active_position_no_label(_init_bd):
    """Flag on but empty registry ⇒ no block, no label."""
    rec = _RecordingPromptBuilder()
    o = _orchestrator(prompt_builder=rec, provider=_ScriptedProvider(_SHORT_BODY))

    signal = _run_generate(o)

    assert rec.active_position == ""
    assert signal is not None and signal["signal_type"] == "SHORT"
    assert "reversal_against_position" not in signal


def test_generate_signal_flag_off_no_block_no_label(_init_bd):
    """Flag off + a live LONG ⇒ builder sees no active_position kwarg, no label/invalidation."""
    rec = _RecordingPromptBuilder()
    o = _orchestrator(
        reversal_surfacing_enabled=False, prompt_builder=rec, provider=_ScriptedProvider(_SHORT_BODY)
    )
    active = _active_long()
    o._active_signals[active["id"]] = active

    signal = _run_generate(o)

    assert rec.active_position == ""
    assert signal is not None
    assert "reversal_against_position" not in signal
    assert active["status"] == "ACTIVE"


def test_generate_signal_fully_hit_position_not_surfaced(_init_bd):
    """Finding #4 e2e: a fully-hit LONG is not a live position ⇒ SHORT is not a reversal."""
    rec = _RecordingPromptBuilder()
    o = _orchestrator(prompt_builder=rec, provider=_ScriptedProvider(_SHORT_BODY))
    active = _active_long(t1_hit=True, t2_hit=True, t3_hit=True)
    o._active_signals[active["id"]] = active

    signal = _run_generate(o)

    assert rec.active_position == ""
    assert signal is not None
    assert "reversal_against_position" not in signal
    assert active["status"] == "ACTIVE"


# ── E2: reversal invalidation skips CLOSED (fully-hit / target-less) ladders ──


def test_fully_hit_opposite_ladder_not_invalidated(_init_bd):
    """A fully-hit opposite ACTIVE ladder is a CLOSED record — the reversal
    invalidation predicate must skip it (no status change, no REVERSED event)."""
    bus = EventBus()
    updates: list[SignalUpdated] = []
    bus.subscribe(SignalUpdated, updates.append)
    o = _orchestrator(event_bus=bus)
    active = _active_long(t1_hit=True, t2_hit=True, t3_hit=True)  # all targets hit
    o._active_signals[active["id"]] = active

    now = datetime(2026, 6, 30, 15, 0, 0, tzinfo=timezone.utc)
    asyncio.run(o._invalidate_opposing_active_signals("GCM6", "SHORT", now))

    assert active["status"] == "ACTIVE"  # closed ladder not relabelled
    assert [u for u in updates if u.update_type == "REVERSED"] == []


def test_unhit_opposite_ladder_still_invalidated(_init_bd):
    """A LIVE opposite ladder (an unhit target) is still invalidated + surfaced."""
    bus = EventBus()
    updates: list[SignalUpdated] = []
    bus.subscribe(SignalUpdated, updates.append)
    o = _orchestrator(event_bus=bus)
    active = _active_long()  # T1 hit, T2/T3 unhit ⇒ live
    o._active_signals[active["id"]] = active

    now = datetime(2026, 6, 30, 15, 0, 0, tzinfo=timezone.utc)
    asyncio.run(o._invalidate_opposing_active_signals("GCM6", "SHORT", now))

    assert active["status"] == "INVALIDATED"
    reversed_updates = [u for u in updates if u.update_type == "REVERSED"]
    assert len(reversed_updates) == 1
    assert reversed_updates[0].signal_id == active["id"]
