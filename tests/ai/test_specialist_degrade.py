"""Phase 5 — per-specialist failure / staleness / warmup degrade doctrine.

Verifies the three degrade behaviours the sprint specifies:
  * a missing OWN input (options outage) ⇒ the options specialist DEFERs with
    ZERO LLM calls (the no-call path);
  * a warming / degraded SVI ⇒ ``fuse_flow_vote`` yields flow vote 0 (WARMING);
  * a DEFER / degraded finding contributes 0 to ``alignment_score`` (excluded
    from the votable tally);
  * the assembler stamps each evolution block with the suite's freshness/warmup
    meta (reuse of ``_freshness_meta``) so a warming/stale suite's shipped prompt
    can DEFER (the doctrine lives in the .md — no code branch).
"""

from __future__ import annotations

import asyncio
import re
from types import SimpleNamespace

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import fuse_flow_vote, fuse_panel
from booksmart.ai.specialists.registry import SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistPanel, SpecialistRuntime
from booksmart.core.event_bus import EventBus

_EVOLUTION_KEY_RE = re.compile(r'<evolution key="([^"]+)"')


def _good(key: str) -> str:
    state = sorted(STATE_ENUMS[key])[0]
    return (
        f"SPECIALIST: {key}\n=== READ ===\n"
        "CURRENT_BIAS: LONG\n"
        f"STATE: {state}\n"
        "TRAJECTORY: STRENGTHENING\n"
        "CONFIDENCE: 0.7\n"
        "ONE_LINE: ok\n"
        "=== REPORT ===\nbody\n"
    )


def _key_from_user(user_prompt: str) -> str:
    m = _EVOLUTION_KEY_RE.search(user_prompt)
    if m and m.group(1) in SPECIALISTS:
        return m.group(1)
    raise AssertionError("could not identify specialist key from user prompt")


class _Provider:
    """Good output per key, except ``empty_keys`` which return whitespace (DEFER)."""

    name = "openrouter"

    def __init__(self, *, empty_keys=()):
        self.calls_by_key: dict[str, int] = {}
        self._empty = set(empty_keys)

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, kwargs
        key = _key_from_user(user_prompt)
        self.calls_by_key[key] = self.calls_by_key.get(key, 0) + 1
        text = "   " if key in self._empty else _good(key)
        return AIResponse(text=text, provider=self.name, model=model or "x")


class _StubContext:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


def _ai_config():
    return SimpleNamespace(
        specialist_provider="openrouter",
        specialist_model="deepseek/deepseek-v4-flash:free",
        specialist_reasoning_effort="high",
        specialist_timeout_seconds=110,
        specialist_concurrency=3,
        specialist_refresh_seconds=300,
    )


def _runtime(*, empty_keys=()):
    provider = _Provider(empty_keys=empty_keys)
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContext(),
        prompt_builder=SimpleNamespace(),
        event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config())
    return rt, provider


def _full_ctx(**overrides):
    ctx = {
        "instrument": "GCM6",
        "session": "NEW_YORK",
        "timestamp": "2026-06-19T14:00:00+00:00",
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4},
        "delta": {
            "session_cvd": 1200, "last_price": 2350.5,
            "timeframes": {"5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9}},
        },
        "program": {"regime": "BUY_PROGRAM"},
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "volume_profile": {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        "large_trades": {"recent_alerts": [
            {"price": 2350.0, "trade_volume": 120, "side": "BUY"}]},
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD"}],
    }
    ctx.update(overrides)
    return ctx


# ── DEFER / fusion helpers ───────────────────────────────────────────────────


def _finding(key: str, *, bias="LONG", degraded=False, primary_level=None) -> Finding:
    state = "NEUTRAL" if degraded and "NEUTRAL" in STATE_ENUMS[key] else sorted(STATE_ENUMS[key])[0]
    return Finding(
        specialist_key=key,
        bias="NEUTRAL" if degraded else bias,
        state=state,
        trajectory="STABLE",
        confidence=0.0 if degraded else 0.7,
        one_line="x",
        report="r",
        primary_level=primary_level,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class="empty" if degraded else None,
        raw="",
    )


def _panel(findings: dict[str, Finding]) -> SpecialistPanel:
    return SpecialistPanel(findings=findings, generated_at=0.0, cycle_id="c", panel_id="p")


# ── Tests ────────────────────────────────────────────────────────────────────


def test_options_absent_yields_no_call_defer_and_zero_calls():
    """Options outage (no hedging_pressure OWN input) ⇒ DEFER + 0 calls."""
    rt, provider = _runtime()
    ctx = _full_ctx()
    ctx.pop("hedging_pressure")  # the options OWN input
    panel = asyncio.run(rt.generate_panel(ctx, cycle_id="c1"))
    assert panel.findings["options"].degraded
    assert panel.findings["options"].failure_class == "no_call"
    assert provider.calls_by_key.get("options", 0) == 0


def test_warming_svi_yields_flow_vote_zero():
    """A warming / degraded SVI ⇒ flow vote 0 (WARMING), regardless of the legs."""
    findings = {
        "svi": _finding("svi", degraded=True),
        "cumulative_delta": _finding("cumulative_delta", bias="LONG"),
        "buysell_program": _finding("buysell_program", bias="LONG"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "WARMING"


def test_degraded_finding_contributes_zero_to_alignment_score():
    """A DEFER / degraded non-flow finding adds 0 to ``alignment_score``."""
    # Baseline: a present aligned options dim contributes 1.0.
    present = {
        "svi": _finding("svi", degraded=True),  # no flow vote
        "options": _finding("options", bias="LONG"),
    }
    fused_present = fuse_panel(_panel(present))
    assert fused_present.dim_votes["OPTIONS/GAMMA"].vote != 0
    assert fused_present.alignment_score >= 1.0

    # Degrade options ⇒ its dim contributes 0 (vote 0, present=False).
    degraded = {
        "svi": _finding("svi", degraded=True),
        "options": _finding("options", degraded=True),
    }
    fused_degraded = fuse_panel(_panel(degraded))
    assert fused_degraded.dim_votes["OPTIONS/GAMMA"].vote == 0
    assert fused_degraded.dim_votes["OPTIONS/GAMMA"].present is False
    assert fused_degraded.alignment_score == 0.0


def test_evolution_block_stamped_with_freshness_meta():
    """The rendered evolution block carries the suite's freshness/warmup meta."""
    ctx = _full_ctx()
    ctx["_freshness_meta"] = {
        "svi": {"freshness": "live", "warmup": "incomplete", "coverage_complete": False},
        "options": {"freshness": "stale", "coverage_complete": True},
    }
    svi_block = SpecialistRuntime._render_evolution_block("svi", ctx)
    assert 'freshness="live"' in svi_block
    assert 'warmup="incomplete"' in svi_block
    assert 'coverage_complete="false"' in svi_block

    opt_block = SpecialistRuntime._render_evolution_block("options", ctx)
    assert 'freshness="stale"' in opt_block
    assert "warmup=" not in opt_block  # options meta has no warmup field
