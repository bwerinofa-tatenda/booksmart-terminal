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
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.booksmart_data_models import SignalAttemptModel
from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalGenerated
from booksmart.signals.construction import locked_construction_params

_LONG_SIGNAL = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 3372.0 - 3373.0\n"
    "Stop Loss: 3370.0 (below POC)\n"
    "Targets:\n"
    "T1: 3375.0 (tier:A, VP level)\n"
    "T2: 3378.0 (tier:B, wall)\n"
)

# Same plan, but the LLM declares LOW. In enforce the code OWNS the tier, so a
# strong panel lifts the code-owned tier to MEDIUM regardless of this LOW.
_LONG_SIGNAL_LOW = _LONG_SIGNAL.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: LOW")

# Mechanical geometry is the sole author of the stop, and it anchors on
# structure. Without a level below the 3372.5 entry every LONG here would be
# declined for want of a stop and these wiring tests would measure the decline
# instead of the emission path.
# 3369.0 rather than a few ticks under: the stop lands 37 ticks out, clear of
# the 30-tick minimum-T1 floor H4 rejects a ladder under (D548).
_VP_LEVELS = {"volume_profile": {"value_area_high": 3374.0, "value_area_low": 3369.0}}


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        base = ctx if ctx is not None else {"killzone": {"name": "LON1", "slot": 1}}
        self._ctx = {**_VP_LEVELS, **base}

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


class _StubATR:
    """ATR provider walking ``points``, then repeating the last one forever.

    More than one value because a re-plan is only observable as a SECOND
    reading: a provider that never moves cannot tell geometry that was
    re-derived from geometry that was left alone.
    """

    def __init__(self, *points: float) -> None:
        self._points = list(points)

    def atr_points(self) -> float:
        return self._points.pop(0) if len(self._points) > 1 else self._points[0]


def _orchestrator(
    *,
    mode: str,
    ctx: dict | None = None,
    veto_enabled: bool = False,
    responses: list[str] | None = None,
    atr: _StubATR | None = None,
    params=None,
) -> AIOrchestrator:
    if responses is None:
        responses = ["macro brief", _LONG_SIGNAL]
    provider = _ScriptedProvider("deepseek", responses=responses)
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
        signal_veto_enabled=veto_enabled,
        emission_decision_mode=mode,
        atr_provider=atr,
        construction_params=params,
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


async def test_the_attempt_row_carries_the_inputs_that_produced_the_decision(bd_session):
    # Item 2, D504. The decision was already persisted and its inputs were not,
    # so no stored row could say which panel or brief produced it, which is what
    # let a time-proximity join stand in as evidence.
    orch = _orchestrator(mode="shadow", ctx={"delta": {"last_price": 3373.0}})
    await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}))

    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    persisted = json.loads(rows[0].decision_json)["inputs"]
    assert persisted["panel_aligned"] == 5
    assert persisted["panel_opposed"] == 0
    assert {"brief_bias", "brief_conviction", "brief_dimensions_aligned"} <= set(persisted)


# ── Commit D: enforce mode ──────────────────────────────────────────────────


async def test_enforce_blocked_returns_none_records_gated_no_event(bd_session):
    """Enforce + would-block (no live price -> H2_NO_LIVE_PRICE): generate_signal
    returns None, records exactly one GATED attempt with failed_gate set to the
    primary reason, adds nothing to _active_signals, and publishes no
    SignalGenerated event."""
    orch = _orchestrator(mode="enforce")  # ctx has no delta.last_price -> live None
    published: list[SignalGenerated] = []
    orch.event_bus.subscribe(SignalGenerated, published.append)

    signal = await orch.generate_signal("GCM6")

    # blocked -> None, nothing broadcast, nothing tracked
    assert signal is None
    assert published == []
    assert orch._active_signals == {}
    assert orch.get_active_signals() == []

    # exactly one attempt row, GATED, failed_gate = the primary reason
    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].outcome == "GATED"
    assert rows[0].failed_gate == "H2_NO_LIVE_PRICE"
    assert rows[0].decision_json is not None
    assert json.loads(rows[0].decision_json)["primary_reason"] == "H2_NO_LIVE_PRICE"


async def test_enforce_emits_a_sub_minimum_structural_stop_at_the_minimum_size(bd_session):
    """The value area this once carried, kept on purpose: VAL 3 ticks under the
    3372.5 entry gives a 5-tick GC stop, under the 30-tick minimum size.

    H4 used to gate that ladder here. Geometry now refuses the stop and plans at
    the minimum size instead, so the signal emits and H4 passes it (D603). The
    widened stop has to survive the whole path to the published signal.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3373.0},
            "volume_profile": {"value_area_high": 3374.0, "value_area_low": 3372.2},
        },
    )
    published: list[SignalGenerated] = []
    orch.event_bus.subscribe(SignalGenerated, published.append)

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}))

    assert signal is not None
    assert signal["stop_source"] == "min_size"
    assert signal["stop_loss"] == 3369.5
    assert len(published) == 1

    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].outcome == "EMITTED"
    decision = json.loads(rows[0].decision_json)
    assert decision["gates"]["H4"] == "PASS"
    assert decision["inputs"]["stop"] == 3369.5


async def test_enforce_emit_uses_code_owned_tier(bd_session):
    """Enforce + clean emit: the signal emits with confidence == decision.final_tier
    and confidence_explicit True (the code owns the tier)."""
    orch = _orchestrator(mode="enforce", ctx={"delta": {"last_price": 3373.0}})
    panel = _StubPanel({"LONG": 5, "SHORT": 0})

    signal = await orch.generate_signal("GCM6", fusion_panel=panel)

    assert signal is not None
    decision = signal["emission_decision"]
    assert decision["emit"] is True
    assert signal["confidence"] == decision["final_tier"] == "MEDIUM"
    assert signal["confidence_explicit"] is True


async def test_enforce_veto_no_longer_downgrades_confidence(bd_session):
    """Enforce: a fired veto captures its reason for the score (P1 fires) but no
    longer mutates confidence — the emitted/recorded tier is the code-owned
    final_tier (== the pre-veto MEDIUM), not the veto downgrade (LOW)."""
    orch = _orchestrator(
        mode="enforce",
        ctx={"delta": {"last_price": 3373.0}},
        veto_enabled=True,
        responses=["macro brief", _LONG_SIGNAL, "VETO: opposite case is stronger"],
    )
    panel = _StubPanel({"LONG": 5, "SHORT": 0})

    signal = await orch.generate_signal("GCM6", fusion_panel=panel)

    assert signal is not None
    decision = signal["emission_decision"]
    # the veto reason reached the score (P1 fired) ...
    assert decision["components"]["P1"] != 0.0
    # ... but confidence was NOT downgraded MEDIUM->LOW; the code owns the tier.
    assert signal["confidence"] == decision["final_tier"] == "MEDIUM"
    assert signal["confidence_explicit"] is True

    # the EMITTED attempt records the un-downgraded, code-owned tier
    rows = await _attempt_rows(bd_session)
    emitted = [r for r in rows if r.outcome == "EMITTED"]
    assert len(emitted) == 1
    assert emitted[0].confidence == "MEDIUM"


async def test_enforce_emit_dedup_ranks_code_owned_tier(bd_session):
    """Enforce: the code-owned tier is set BEFORE duplicate-suppression, so dedup
    ranks on the NEW tier (§D.3). A prior LONG@LOW sits inside the cooldown; the
    fresh signal declares LOW (LLM) but the panel lifts the code-owned tier to
    MEDIUM — an escalation that bypasses the cooldown. Had dedup ranked on the
    LLM's LOW it would suppress (LOW == the prior LOW); emitting proves it ranked
    on the code-owned MEDIUM."""
    orch = _orchestrator(
        mode="enforce",
        ctx={"delta": {"last_price": 3373.0}},
        responses=["macro brief", _LONG_SIGNAL_LOW],
    )
    orch._signal_dedup_window = timedelta(minutes=60)
    orch._last_directional_emission["GCM6"] = (
        datetime.now(timezone.utc) - timedelta(minutes=1),
        "LONG",
        "LOW",
    )
    panel = _StubPanel({"LONG": 5, "SHORT": 0})

    signal = await orch.generate_signal("GCM6", fusion_panel=panel)

    # not suppressed: dedup saw the code-owned MEDIUM escalate over the prior LOW.
    assert signal is not None
    assert signal["confidence"] == signal["emission_decision"]["final_tier"] == "MEDIUM"


async def test_enforce_re_tier_re_plans_the_stop_and_gates_when_it_cannot(bd_session):
    """The code-owned tier moves the risk cap, so the stop is re-derived against
    it — a stop measured at the declared tier is not grandfathered into a lower
    one.

    Both runs declare HIGH over a context whose only structural level is 35 ticks
    under the entry (seven times GC's LOW cap, and clear of the 30-tick
    minimum-T1 floor H4 rejects since D548) and differ ONLY in the panel:

    * 4 aligned dimensions -> code-owned MEDIUM, cap flag clear;
    * 3 aligned dimensions -> still an EMIT decision, code-owned LOW, same stop,
      cap flag now breached. (2 or fewer would block on score before the
      re-tier, which would not exercise this path at all.)

    A breach records rather than declines (``signals.geometry``), so the flag is
    the probe — and the stricter one: a plan carried over from MEDIUM was
    computed with ``cap=None`` and would still read ``False``.
    """
    wide_ctx = {
        "delta": {"last_price": 3372.5},
        "volume_profile": {"value_area_low": 3369.20},  # stop 3369.00 = 35 ticks
    }
    high = _LONG_SIGNAL.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: HIGH")

    strong = _orchestrator(mode="enforce", ctx=wide_ctx, responses=["macro brief", high])
    emitted = await strong.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 4, "SHORT": 0}))
    assert emitted is not None
    assert emitted["confidence"] == "MEDIUM"
    assert emitted["risk_ticks"] == 35.0
    assert emitted["stop_cap_exceeded"] is False

    weaker = _orchestrator(mode="enforce", ctx=wide_ctx, responses=["macro brief", high])
    published: list[SignalGenerated] = []
    weaker.event_bus.subscribe(SignalGenerated, published.append)
    retiered = await weaker.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 3, "SHORT": 0}))

    assert retiered is not None
    assert retiered["confidence"] == "LOW"
    assert retiered["stop_loss"] == emitted["stop_loss"]
    assert retiered["risk_ticks"] == 35.0
    assert retiered["stop_cap_exceeded"] is True
    assert len(published) == 1
    rows = await _attempt_rows(bd_session)
    assert [r for r in rows if r.failed_gate == "NO_MECHANICAL_STOP"] == []


async def test_enforce_re_decides_the_geometry_the_re_tier_re_planned(bd_session):
    """The re-planned ladder is DECIDED, not published against the old verdict.

    The declared HIGH plans on the only structural level, 45 ticks out. Three
    aligned dimensions pull the code-owned tier to LOW, whose cap is lifted to 35
    ticks here: the locked 5-tick cap sits under the 30-tick minimum size, so no
    re-plan could move the stop (D603). The walk serves the lifted cap from the
    ATR candidate at 33 ticks. That ladder is what emits, so the decision on the
    record has to be the one made on it.

    One structural level cannot express this: the wide candidate must OUTRANK the
    tight one, which needs either a recipe stop or the ATR's last-resort slot.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3372.5},
            "volume_profile": {"value_area_low": 3368.20},  # stop 3368.00 = 45 ticks
        },
        responses=["macro brief", _LONG_SIGNAL.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: HIGH")],
        atr=_StubATR(2.2),  # 1.5 ATRs = 33 ticks, inside the lifted cap
        params=replace(locked_construction_params("GC"), low_risk_cap_ticks=35),
    )
    published: list[SignalGenerated] = []
    orch.event_bus.subscribe(SignalGenerated, published.append)

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 3, "SHORT": 0}))

    assert signal is not None
    assert signal["confidence"] == "LOW"
    assert signal["stop_loss"] == 3369.2
    assert len(published) == 1

    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].outcome == "EMITTED"
    decision = json.loads(rows[0].decision_json)
    # the re-planned stop, not the 3368.00 the declared HIGH was decided on
    assert decision["inputs"]["stop"] == 3369.2


async def test_enforce_leaves_the_plan_alone_when_the_re_tier_moves_no_cap(bd_session):
    """A MEDIUM-to-HIGH re-tier moves nothing the ladder reads: ``tier_cap_ticks``
    is None on both, so re-planning can only re-read inputs that have since moved.

    The ATR reads 0.30 once and 8.0 afterwards. A re-plan drops the 35-tick
    structural candidate under the 40-tick volatility floor and slides the stop to
    3360.50, which is a stop the emitted decision never saw.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3372.5},
            "volume_profile": {"value_area_low": 3369.20},
        },
        atr=_StubATR(0.30, 8.0),
    )

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 8, "SHORT": 0}))

    assert signal is not None
    assert signal["confidence"] == "HIGH"  # re-tiered off the declared MEDIUM
    assert signal["stop_loss"] == 3369.00
    assert signal["atr_points"] == 0.30


async def test_enforce_reports_a_re_decision_that_moved_the_published_tier(bd_session, caplog):
    """The re-decision can return a tier the published row never takes, and until
    now nothing said so in enforce mode.

    signal["confidence"] is written from the FIRST decision and is never
    rewritten once the re-decision is adopted; the payload carries the SECOND.
    Only the row's tier reaches the ladder, through plan_trade_geometry's cap, so
    the payload is the outlier and the divergence is a reporting one. The line
    that compares exactly these two values sits in the shadow branch, so it
    cannot fire here.

    Arranged at the re-decision seam rather than end to end, on purpose. The four
    live preconditions have never co-occurred in 82 GC enforce emissions, so a
    fixture reproducing them would pin a numeric coincidence rather than the
    contract; what is asserted is the report, through the log, not the internals.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3372.5},
            "volume_profile": {"value_area_low": 3369.20},  # stop 3369.00 = 35 ticks
        },
        responses=["macro brief", _LONG_SIGNAL.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: HIGH")],
    )
    decided = orch._decide_emission_safely
    calls = {"n": 0}

    def _tier_moves_on_the_re_decision(*args, **kwargs):
        # hygiene: an ARRANGE at the seam the re-decision already goes through.
        calls["n"] += 1
        decision = decided(*args, **kwargs)
        if decision is None or calls["n"] < 2:
            return decision
        return replace(decision, final_tier="HIGH")

    orch._decide_emission_safely = _tier_moves_on_the_re_decision

    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 3, "SHORT": 0}))

    assert signal is not None
    assert calls["n"] == 2  # the re-decision ran, so the divergence is reachable
    assert signal["confidence"] == "LOW"
    assert signal["emission_decision"]["final_tier"] == "HIGH"
    assert "EMISSION-TIER-DIVERGENCE" in caplog.text
    assert "row=LOW" in caplog.text  # the tier the ladder was capped with
    assert "payload=HIGH" in caplog.text  # the tier only the record carries


async def test_enforce_stays_quiet_when_the_re_decision_keeps_the_published_tier(
    bd_session, caplog
):
    """The control for the arm above: same seam, same re-decision, tier agrees.

    An unconditional warning would fire on every enforce emission, 82 of 82 on
    the measured GC window, so the silence is the half worth pinning.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3372.5},
            "volume_profile": {"value_area_low": 3369.20},  # stop 3369.00 = 35 ticks
        },
        responses=["macro brief", _LONG_SIGNAL.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: HIGH")],
    )
    decided = orch._decide_emission_safely
    calls = {"n": 0}

    def _tier_holds_on_the_re_decision(*args, **kwargs):
        # hygiene: an ARRANGE at the seam the re-decision already goes through.
        calls["n"] += 1
        decision = decided(*args, **kwargs)
        if decision is None or calls["n"] < 2:
            return decision
        return replace(decision, final_tier="LOW")

    orch._decide_emission_safely = _tier_holds_on_the_re_decision

    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 3, "SHORT": 0}))

    assert signal is not None
    assert calls["n"] == 2  # the re-decision ran, so a report was reachable
    assert signal["confidence"] == "LOW"
    assert signal["emission_decision"]["final_tier"] == "LOW"
    assert "EMISSION-TIER-DIVERGENCE" not in caplog.text


async def test_h4_measures_the_floor_in_the_tick_the_ladder_was_built_with(bd_session):
    """H4 multiplies min_t1_ticks by a tick, and it has to be the ladder's own.

    Geometry read ConstructionParams while H4 read the ProductSpec. The two agree
    on all three products today, so the copies were free to drift with nothing
    measuring it. Planned in 0.05 ticks this 2.00-point stop clears the
    1.50-point floor, so it emits; read in GC's 0.10 ProductSpec tick the floor
    would be 3.00 and the same ladder would be gated.
    """
    orch = _orchestrator(
        mode="enforce",
        ctx={
            "delta": {"last_price": 3373.0},
            "volume_profile": {"value_area_low": 3370.60},  # stop 3370.50 = 2.00 pts
        },
        params=replace(locked_construction_params("GC"), tick=0.05),
    )

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}))

    assert signal is not None
    assert signal["stop_loss"] == 3370.5
    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].outcome == "EMITTED"


# ── Plan 2 §D.2/§D.3: TRANSITION_ALIGN wiring ────────────────────────────────


def _transition(direction: str, *, minutes_ago: float = 0.0, kind: str = "ONSET",
                grade: str = "ALIGNED", axis: str = "PRICE"):
    from types import SimpleNamespace

    return SimpleNamespace(
        axis=axis,
        kind=kind,
        direction=direction,
        timestamp=datetime.now(timezone.utc) - timedelta(minutes=minutes_ago),
        conjunction={"C1_VOL": True, "C3_FLOW": True, "C4_BRIEF": True, "grade": grade},
    )


def test_note_regime_transition_filters_and_prunes():
    orch = _orchestrator(mode="shadow")
    # Non-qualifying events are ignored.
    orch.note_regime_transition(_transition("LONG", grade="WATCH"))
    orch.note_regime_transition(_transition("LONG", kind="ESCALATION", grade="ALIGNED"))
    orch.note_regime_transition(_transition(None, axis="VOL", kind="VOL_SHIFT"))
    assert orch._recent_regime_onsets == []
    # Qualifying ALIGNED ONSET is retained; expired entries prune on write.
    orch.note_regime_transition(_transition("LONG", minutes_ago=45.0))
    assert orch._recent_regime_onsets == []  # already past the 30-min decay
    orch.note_regime_transition(_transition("LONG", minutes_ago=5.0))
    assert len(orch._recent_regime_onsets) == 1


def test_most_recent_qualifying_event_wins_and_expires():
    orch = _orchestrator(mode="shadow")
    now = datetime.now(timezone.utc)
    orch.note_regime_transition(_transition("LONG", minutes_ago=20.0))
    orch.note_regime_transition(
        _transition("SHORT", minutes_ago=2.0, kind="REVERSAL")
    )
    # Both directions live: the most recent (the ALIGNED REVERSAL) wins.
    assert orch._current_aligned_onset_direction(now) == "SHORT"
    # 15 minutes later the LONG onset (35 min old) has expired; SHORT remains.
    later = now + timedelta(minutes=15)
    assert orch._current_aligned_onset_direction(later) == "SHORT"
    # After the reversal's own decay, nothing qualifies.
    assert orch._current_aligned_onset_direction(now + timedelta(minutes=29)) is None


async def test_aligned_onset_feeds_transition_align_component(bd_session):
    """An ALIGNED ONSET noted → the next generate_signal decision carries the
    component computed from the event's direction (§D.3)."""
    orch = _orchestrator(mode="shadow")
    orch.note_regime_transition(_transition("LONG", minutes_ago=1.0))

    signal = await orch.generate_signal("GCM6")
    assert signal is not None
    decision = signal["emission_decision"]
    assert decision["components"]["TRANSITION_ALIGN"] == 1.0


async def test_aligned_reversal_opposing_signal_subtracts(bd_session):
    orch = _orchestrator(mode="shadow")
    orch.note_regime_transition(
        _transition("SHORT", minutes_ago=1.0, kind="REVERSAL")
    )

    signal = await orch.generate_signal("GCM6")  # scripted signal is LONG
    assert signal is not None
    decision = signal["emission_decision"]
    assert decision["components"]["TRANSITION_ALIGN"] == -1.0


# ── H12: the closed 15m candle's deny, through the real adapter ─────────────

_NEVER_STALE = 4_102_444_800  # 2100-01-01, so the wall clock never ages it out


def _candles_ctx(state: str, as_of_epoch: int) -> dict:
    return {
        "delta": {"last_price": 3373.0},
        "candles": {"as_of_epoch": as_of_epoch, "timeframes": {"15m": {"state": state}}},
    }


async def test_enforce_gates_a_long_a_sellers_in_control_candle_opposes(bd_session):
    orch = _orchestrator(
        mode="enforce", ctx=_candles_ctx("SELLERS_IN_CONTROL", _NEVER_STALE)
    )

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}))

    assert signal is None
    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].outcome == "GATED"
    assert rows[0].failed_gate == "H12_CANDLE_OPPOSES"


async def test_a_stale_candle_state_does_not_gate(bd_session):
    orch = _orchestrator(mode="enforce", ctx=_candles_ctx("SELLERS_IN_CONTROL", 0))

    signal = await orch.generate_signal("GCM6", fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}))

    assert signal is not None
    assert signal["emission_decision"]["gates"]["H12"] == "PASS"
