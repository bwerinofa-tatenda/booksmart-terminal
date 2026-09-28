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


def test_the_mech_panel_carries_all_seven_keys_on_an_empty_ctx():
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
        "candles",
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
    assert len(panel.no_call_keys) == 7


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
    assert len(panel.findings) == 7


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
    assert len(seen["panel"].findings) == 7


# ── council F18 / F19 — the accounting and the failure_class ─────────────────


def _answering_ctx() -> dict:
    """A ctx one classifier can actually ANSWER from — ``cumulative_delta``.

    Built from the live floor tables rather than literals so a floor change
    cannot quietly turn this into another all-DEFER fixture, which is the exact
    way the accounting defect stayed invisible.
    """
    from booksmart.indicators.delta import reward

    tf = next(iter(reward.REWARD_DELTA_FLOOR))
    return {
        "delta": {
            "timeframes": {
                tf: {
                    "window_fill_pct": 0.9,
                    "returns_points": reward.REWARD_RETURNS_FLOOR_POINTS[tf] * 3,
                    "delta": reward.REWARD_DELTA_FLOOR[tf] * 5,
                }
            }
        }
    }


def test_every_key_is_no_call_even_the_ones_that_answered():
    """F18 — ``no_call_keys`` is call accounting, not an outcome tally.

    The test above passes on a ctx where all seven DEFER, so a rule that filtered
    on ``degraded`` looked identical to the honest one. Here at least one
    classifier ANSWERS from its own input, and it still made no call: the three
    tuples partition the panel's keys by cost and must sum to seven.
    """
    o = _orchestrator(mech_dimensions_enabled=True, runtime=_StubRuntime())
    panel = o._build_mech_panel(_answering_ctx(), "cycle-1", ladder={}, now=_NOW)

    answered = [k for k, f in panel.findings.items() if not f.degraded]
    assert answered, "the premise: this ctx feeds at least one classifier"

    assert set(panel.no_call_keys) == set(panel.findings)
    assert (
        len(panel.invoked_keys) + len(panel.cache_hit_keys) + len(panel.no_call_keys)
        == 7
    ), "calls + cache hits + no-calls must account for every key"


def test_a_crashed_classifier_is_not_recorded_as_a_missing_input(monkeypatch):
    """F19 — the two DEFERs fuse identically, so ``failure_class`` is the only
    place the difference can ever surface, and it is what the sprint is judged on.

    Collapsed into ``no_own_input``, a classifier crashing every cycle reads as a
    market that never carried the input — invisible for as long as it lasts.
    """
    from booksmart.ai import mech_dimensions

    def _boom(ctx, ladder=None, now=None):
        raise RuntimeError("classifier exploded")

    monkeypatch.setitem(mech_dimensions.CLASSIFIERS, "volume_profile", _boom)
    findings = mech_dimensions.classify_panel_findings(_answering_ctx(), {}, _NOW)

    assert set(findings) == set(mech_dimensions.CLASSIFIERS), "still all seven"
    crashed = findings["volume_profile"]
    assert crashed.degraded is True
    assert crashed.failure_class == "classifier_error"

    # The control: a key absent for the ordinary reason keeps the ordinary class,
    # or the new one would just be a rename.
    starved = findings["large_trades"]
    assert starved.degraded is True
    assert starved.failure_class == "no_own_input"


def test_a_crash_does_not_change_what_the_directive_sees():
    """``classify_all`` keeps its documented contract: a raised key is DROPPED.

    ``_fstate`` reads absent and degraded identically, so the directive is
    unaffected — the new class exists for the persisted panel row, not to change
    a vote.
    """
    from booksmart.ai import mech_dimensions

    assert "volume_profile" not in mech_dimensions.classify_all({}, {}, _NOW)
