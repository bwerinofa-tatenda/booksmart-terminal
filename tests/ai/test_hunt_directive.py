"""Phase 2 / P2 — HuntDirective: prompt splice + orchestrator arming tests.

The HuntDirective is a ``<hunt_directive>`` priming block spliced into the signal
prompt between ``<bias_status>`` and ``<macro_brief>`` whenever a
``DirectionalWatch`` is armed AND ``AI_HUNT_DIRECTIVE_ENABLED`` is on. It primes
the micro to score the armed-direction entry and permits a LOW-tier
armed-direction emission with every GATE intact; an opposing terminal / bias flip
disarms it. Dark by default ⇒ no kwarg ⇒ signal prompt byte-identical (the
golden-hash guard ``test_prod_orchestrator_unchanged`` anchors that separately;
these tests exercise the on-path behaviour).
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import BiasStatus, parse_brief_directive

_T0 = datetime(2026, 6, 11, 12, 0, 0, tzinfo=timezone.utc)
_INV = "PRICE_CLOSE:BELOW@3300"
_ALT = "bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320"

_CTX = {
    "_freshness_meta": {},
    "instrument": "GCM6",
    "delta": {"session_cvd": 0, "timeframes": {
        "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
}


# ── PromptBuilder splice (byte-identity + placement) ─────────────────────────


def test_signal_prompt_byte_identical_without_hunt_directive():
    """Default render == explicit ``hunt_directive=""`` (empty ⇒ no block)."""
    pb = PromptBuilder()
    s_def, u_def = pb.build_signal_prompt(_CTX, macro_brief="Macro.")
    s_empty, u_empty = pb.build_signal_prompt(_CTX, macro_brief="Macro.", hunt_directive="")
    assert (s_def, u_def) == (s_empty, u_empty)
    assert "<hunt_directive" not in u_def


def test_hunt_directive_spliced_once_between_bias_status_and_macro_brief():
    pb = PromptBuilder()
    bias = BiasStatus("HOLDS", None, "none", "LONG", 5)
    block = AIOrchestrator._render_hunt_directive("LONG")
    _, u = pb.build_signal_prompt(
        _CTX, macro_brief="Macro.", bias_status=bias, hunt_directive=block
    )
    assert u.count("<hunt_directive") == 1
    assert (
        u.index("<bias_status")
        < u.index("<hunt_directive")
        < u.index("<macro_brief>")
    )
    # A blank line separates the block from <macro_brief> (populated ⇒ ends "\n\n").
    assert "</hunt_directive>\n\n<macro_brief>" in u


# ── Rendered block content (skill-voice, all required language present) ───────


def test_render_hunt_directive_long_content():
    block = AIOrchestrator._render_hunt_directive("LONG")
    assert block.startswith('<hunt_directive direction="LONG">')
    assert block.endswith("</hunt_directive>\n\n")
    # armed direction
    assert "ARMED LONG" in block
    # score the entry + report preconditions met vs missing
    assert "ACTIVELY score the LONG-aligned entry" in block
    assert "preconditions" in block and "MET vs MISSING" in block
    # LOW-tier armed-direction, referencing the skill section by name (Decision 11)
    assert "LOW tier in LONG ONLY" in block
    assert '"## LOW Tier Emission Profile"' in block
    # gates unchanged, all enumerated
    assert "UNCHANGED" in block
    for gate in ("GATE 1", "GATE 4", "GATE 5", "GATE 6", "GATE 7"):
        assert gate in block
    # opposing terminal / flip disarms
    assert "DISARMS" in block
    assert "opposing terminal confirmation" in block
    assert "FLIPS against LONG" in block
    assert "SHORT is then the sanctioned handoff" in block


def test_render_hunt_directive_short_mirrors():
    block = AIOrchestrator._render_hunt_directive("SHORT")
    assert block.startswith('<hunt_directive direction="SHORT">')
    assert "ARMED SHORT" in block
    assert "LOW tier in SHORT ONLY" in block
    assert "FLIPS against SHORT" in block
    assert "LONG is then the sanctioned handoff" in block


# ── Orchestrator arming (_maybe_build_hunt_directive) ─────────────────────────


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _RecordingPromptBuilder:
    """Captures the ``hunt_directive`` kwarg the orchestrator forwards (or its
    default when the conditional-kwargs idiom omits it)."""

    def __init__(self) -> None:
        self.hunt_directive: str | None = None

    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel="", hunt_directive=""):
        del context, macro_brief, uoa_context, bias_status, specialist_panel
        self.hunt_directive = hunt_directive
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        # Empty micro output ⇒ NO_SIGNAL on the e2e path (the splice runs earlier).
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


def _orchestrator(
    *,
    hunt_directive_enabled: bool = True,
    bias_flip_confirmation_cycles: int = 3,
    prompt_builder=None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=prompt_builder or _RecordingPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        bias_flip_confirmation_cycles=bias_flip_confirmation_cycles,
        hunt_directive_enabled=hunt_directive_enabled,
    )


def _brief(*, squeeze="LONG", bias="LONG", regime="CONTINUATION"):
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        f"bias: {bias}\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        f"squeeze_watch: {squeeze}\n"
        "alternatives:\n"
        f"- {_ALT}\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def _arm(o: AIOrchestrator, parsed, *, now: datetime = _T0, price: float = 3310.0) -> None:
    o._bias_tracker.evaluate(parsed, {"delta": {"last_price": price}}, now=now)


def test_maybe_build_hunt_directive_dark_by_default():
    o = _orchestrator(hunt_directive_enabled=False)
    _arm(o, _brief(squeeze="LONG"))
    assert o._maybe_build_hunt_directive(now=_T0) == ""


def test_maybe_build_hunt_directive_fresh_tracker_returns_empty():
    o = _orchestrator()
    assert o._maybe_build_hunt_directive(now=_T0) == ""


def test_maybe_build_hunt_directive_unarmed_returns_empty():
    o = _orchestrator()
    _arm(o, _brief(squeeze="NONE"))  # squeeze_watch NONE ⇒ no watch armed
    assert o._maybe_build_hunt_directive(now=_T0) == ""


def test_maybe_build_hunt_directive_armed_long():
    o = _orchestrator()
    _arm(o, _brief(squeeze="LONG"))
    block = o._maybe_build_hunt_directive(now=_T0)
    assert block.startswith('<hunt_directive direction="LONG">')
    assert "ARMED LONG" in block


def test_maybe_build_hunt_directive_armed_short():
    o = _orchestrator()
    _arm(o, _brief(squeeze="SHORT", bias="SHORT"))
    block = o._maybe_build_hunt_directive(now=_T0)
    assert block.startswith('<hunt_directive direction="SHORT">')


def test_maybe_build_hunt_directive_past_ttl_returns_empty():
    o = _orchestrator()
    _arm(o, _brief(squeeze="LONG"), now=_T0)
    assert o._maybe_build_hunt_directive(now=_T0 + timedelta(minutes=181)) == ""


def test_hunt_directive_disarms_on_opposing_confirmed_flip():
    """An opposing CONFIRMED flip disarms the watch ⇒ the block vanishes next cycle."""
    o = _orchestrator(bias_flip_confirmation_cycles=2)
    parsed = _brief(squeeze="LONG", bias="LONG")
    t = o._bias_tracker
    t.evaluate(parsed, {"delta": {"last_price": 3310.0}}, now=_T0)  # arm LONG, prime
    assert o._maybe_build_hunt_directive(now=_T0).startswith(
        '<hunt_directive direction="LONG">'
    )
    # Price crosses the SHORT alternative's activation (3320) for the confirmation
    # streak ⇒ a confirmed FLIP to SHORT, which disarms the opposing LONG watch.
    t.evaluate(parsed, {"delta": {"last_price": 3330.0}}, now=_T0 + timedelta(minutes=1))
    flipped = t.evaluate(
        parsed, {"delta": {"last_price": 3330.0}}, now=_T0 + timedelta(minutes=2)
    )
    assert flipped.status == "FLIPPED" and flipped.new_bias == "SHORT"
    assert o._maybe_build_hunt_directive(now=_T0 + timedelta(minutes=2)) == ""


# ── End-to-end wiring through generate_signal ────────────────────────────────


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def test_generate_signal_forwards_hunt_directive_when_armed(_init_bd):
    """Flag on + a watch armed (from the override brief) ⇒ the block reaches the builder."""
    rec = _RecordingPromptBuilder()
    o = _orchestrator(hunt_directive_enabled=True, prompt_builder=rec)
    parsed = _brief(squeeze="LONG")
    ctx = {"instrument": "GCM6", "delta": {"last_price": 3310.0}}
    asyncio.run(
        o.generate_signal("GCM6", macro_brief_override=(parsed.raw, parsed), ctx_override=ctx)
    )
    assert rec.hunt_directive is not None
    assert rec.hunt_directive.startswith('<hunt_directive direction="LONG">')


def test_generate_signal_omits_hunt_directive_when_flag_off(_init_bd):
    """Flag off ⇒ no kwarg forwarded ⇒ the builder sees its default empty block."""
    rec = _RecordingPromptBuilder()
    o = _orchestrator(hunt_directive_enabled=False, prompt_builder=rec)
    parsed = _brief(squeeze="LONG")
    ctx = {"instrument": "GCM6", "delta": {"last_price": 3310.0}}
    asyncio.run(
        o.generate_signal("GCM6", macro_brief_override=(parsed.raw, parsed), ctx_override=ctx)
    )
    assert rec.hunt_directive == ""
