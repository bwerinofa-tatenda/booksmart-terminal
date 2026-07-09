"""Phase 1 / P1 — ARMED_SETUP advisory: orchestrator stash / consume tests.

The ARMED_SETUP advisory is a NON-EXECUTABLE Telegram card emitted exactly once
at a ``DirectionalWatch`` arm-edge on the PROD signal path. These tests exercise
the self-gated stash (``_maybe_stash_armed_setup``) + drain
(``consume_pending_armed_setup``) directly on a minimally-constructed orchestrator
(the pattern in ``tests/ai/test_orchestrator_parse.py``), plus one end-to-end
proof through ``generate_signal`` on the real specialist-live prod-path shape
(``macro_brief_override`` present, ``specialist_runtime is None``).

Prod-gate note: the sole LIVE signal loop (``specialist_live_signal_loop``) calls
``generate_signal`` WITH a ``macro_brief_override``; the prod discriminator is
therefore ``_specialist_runtime is None`` (excludes the disconnected specialist
shadow), NOT the v1 plan's ``macro_brief_override is None``.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import (
    SQUEEZE_WATCH_TTL_MINUTES,
    parse_brief_directive,
)

_T0 = datetime(2026, 6, 11, 12, 0, 0, tzinfo=timezone.utc)
_INV = "PRICE_CLOSE:BELOW@3300"
_ALT = "bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320"


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel=""):
        del context, macro_brief, uoa_context, bias_status, specialist_panel
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        # Empty micro output ⇒ NO_SIGNAL on the e2e path (the stash runs earlier).
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


def _orchestrator(
    *,
    armed_setup_enabled: bool = True,
    armed_setup_min_p: float = 0.55,
    specialist_runtime=None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        armed_setup_enabled=armed_setup_enabled,
        armed_setup_min_p=armed_setup_min_p,
        specialist_runtime=specialist_runtime,
    )


def _brief(*, squeeze="LONG", primary_p=0.62, bias="LONG", regime="CONTINUATION"):
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        f"bias: {bias}\n"
        "conviction: STRONG\n"
        f"primary_p: {primary_p}\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        f"squeeze_watch: {squeeze}\n"
        "alternatives:\n"
        f"- {_ALT}\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def _arm(o: AIOrchestrator, parsed, *, now: datetime = _T0, ctx_price: float = 3310.0) -> None:
    """Arm the standing watch on the orchestrator's default (prod) bias tracker."""
    o._bias_tracker.evaluate(parsed, {"delta": {"last_price": ctx_price}}, now=now)


# ── stash on a fresh arm-edge ────────────────────────────────────────────────


def test_arm_edge_stashes_payload():
    o = _orchestrator()
    parsed = _brief()
    _arm(o, parsed)
    o._maybe_stash_armed_setup(parsed, now=_T0)

    payload = o.consume_pending_armed_setup()
    assert payload is not None
    assert payload["direction"] == "LONG"
    assert payload["primary_p"] == 0.62
    assert payload["primary_bias"] == "LONG"
    # D2: concise descriptor, not the raw arming directive XML.
    assert payload["source_trigger"] == "squeeze_watch:LONG"
    assert "<brief_directive" not in payload["source_trigger"]
    assert payload["invalidation"] == "PRICE_CLOSE:BELOW@3300"
    assert payload["alternatives"] == [
        {"activation": "PRICE_CLOSE:ABOVE@3320", "bias": "SHORT", "p": 0.30}
    ]
    # consume drains it — the next drain is empty.
    assert o.consume_pending_armed_setup() is None


# ── emit exactly once per arm-edge ───────────────────────────────────────────


def test_same_arm_edge_emits_once():
    o = _orchestrator()
    parsed = _brief()
    _arm(o, parsed)

    o._maybe_stash_armed_setup(parsed, now=_T0)
    assert o.consume_pending_armed_setup() is not None
    # Same episode a cycle later ⇒ no re-stash (dedup on episode identity).
    o._maybe_stash_armed_setup(parsed, now=_T0 + timedelta(minutes=1))
    assert o.consume_pending_armed_setup() is None


def test_rearm_new_edge_stashes_again():
    o = _orchestrator()
    long_brief = _brief(squeeze="LONG", bias="LONG")
    _arm(o, long_brief, now=_T0)
    o._maybe_stash_armed_setup(long_brief, now=_T0)
    first = o.consume_pending_armed_setup()
    assert first is not None and first["direction"] == "LONG"

    # A NEW directive re-arms SHORT at a later time ⇒ new episode_at ⇒ new advisory.
    short_brief = _brief(squeeze="SHORT", bias="SHORT", regime="REVERSAL")
    _arm(o, short_brief, now=_T0 + timedelta(minutes=5))
    o._maybe_stash_armed_setup(short_brief, now=_T0 + timedelta(minutes=5))
    second = o.consume_pending_armed_setup()
    assert second is not None and second["direction"] == "SHORT"


# ── episode dedup: same-direction re-state vs flip vs disarm/re-arm (D1) ──────


def test_same_direction_restate_does_not_reemit():
    o = _orchestrator()
    long_brief = _brief(squeeze="LONG", bias="LONG")
    _arm(o, long_brief, now=_T0)
    o._maybe_stash_armed_setup(long_brief, now=_T0)
    assert o.consume_pending_armed_setup() is not None  # first arm emits

    # A NEW directive re-states LONG 50 min later (hourly re-brief): armed_at
    # refreshes (TTL clock) but the arm EPISODE is unchanged ⇒ NO re-emit.
    restate = _brief(squeeze="LONG", bias="LONG", regime="REVERSAL")
    _arm(o, restate, now=_T0 + timedelta(minutes=50))
    o._maybe_stash_armed_setup(restate, now=_T0 + timedelta(minutes=50))
    assert o.consume_pending_armed_setup() is None


def test_disarm_then_rearm_reemits():
    o = _orchestrator()
    first = _brief(squeeze="LONG", bias="LONG")
    _arm(o, first, now=_T0)
    o._maybe_stash_armed_setup(first, now=_T0)
    assert o.consume_pending_armed_setup() is not None

    # TTL lapses: a later evaluation disarms the watch entirely.
    expired_at = _T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES + 1)
    o._bias_tracker.evaluate(
        _brief(squeeze="NONE", regime="REVERSAL"),
        {"delta": {"last_price": 3310.0}},
        now=expired_at,
    )
    assert o._bias_tracker.current_directional_watch(now=expired_at) is None

    # A fresh arm after the disarm is a NEW episode ⇒ re-emits.
    rearm_at = _T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES + 5)
    rearm_brief = _brief(squeeze="LONG", bias="LONG", regime="TREND")
    _arm(o, rearm_brief, now=rearm_at)
    o._maybe_stash_armed_setup(rearm_brief, now=rearm_at)
    payload = o.consume_pending_armed_setup()
    assert payload is not None and payload["direction"] == "LONG"


# ── gates: below floor / flag off / specialist shadow ────────────────────────


def test_below_floor_not_stashed():
    o = _orchestrator(armed_setup_min_p=0.55)
    parsed = _brief(primary_p=0.50)
    _arm(o, parsed)
    o._maybe_stash_armed_setup(parsed, now=_T0)
    assert o.consume_pending_armed_setup() is None


def test_flag_off_not_stashed():
    o = _orchestrator(armed_setup_enabled=False)
    parsed = _brief()
    _arm(o, parsed)
    o._maybe_stash_armed_setup(parsed, now=_T0)
    assert o.consume_pending_armed_setup() is None


def test_specialist_shadow_not_stashed():
    # A set _specialist_runtime marks the disconnected specialist-shadow
    # orchestrator, which must never emit the advisory (prevents double-emit).
    o = _orchestrator(specialist_runtime=object())
    parsed = _brief()
    _arm(o, parsed)
    o._maybe_stash_armed_setup(parsed, now=_T0)
    assert o.consume_pending_armed_setup() is None


def test_no_watch_armed_not_stashed():
    o = _orchestrator()
    parsed = _brief(squeeze="NONE")
    _arm(o, parsed)  # squeeze_watch NONE ⇒ no watch armed
    o._maybe_stash_armed_setup(parsed, now=_T0)
    assert o.consume_pending_armed_setup() is None


# ── end-to-end wiring through generate_signal (real prod-path shape) ──────────


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def test_generate_signal_prod_path_stashes_on_arm_edge(_init_bd):
    """The sole live prod loop calls generate_signal WITH a macro_brief_override.

    On the PROD orchestrator (``specialist_runtime is None``) that call arms the
    watch from the override brief and stashes the advisory BEFORE the micro stage,
    so even a NO_SIGNAL cycle surfaces the arm-edge — drained exactly as the main
    loop does it.
    """
    import asyncio

    o = _orchestrator()  # flag on, prod (specialist_runtime None)
    parsed = _brief(squeeze="LONG", primary_p=0.62)
    ctx = {"instrument": "GCM6", "delta": {"last_price": 3310.0}}

    signal = asyncio.run(
        o.generate_signal("GCM6", macro_brief_override=(parsed.raw, parsed), ctx_override=ctx)
    )
    assert signal is None  # empty micro output ⇒ NO_SIGNAL this cycle

    payload = o.consume_pending_armed_setup()
    assert payload is not None
    assert payload["direction"] == "LONG"
    assert payload["primary_p"] == 0.62


def test_generate_signal_shadow_override_does_not_stash(_init_bd):
    """The specialist-shadow orchestrator (runtime set) never stashes, even though
    it too runs generate_signal with a macro_brief_override."""
    import asyncio

    o = _orchestrator(specialist_runtime=object())
    parsed = _brief(squeeze="LONG", primary_p=0.62)
    ctx = {"instrument": "GCM6", "delta": {"last_price": 3310.0}}

    asyncio.run(
        o.generate_signal("GCM6", macro_brief_override=(parsed.raw, parsed), ctx_override=ctx)
    )
    assert o.consume_pending_armed_setup() is None
