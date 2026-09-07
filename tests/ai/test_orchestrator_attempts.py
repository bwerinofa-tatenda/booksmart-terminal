"""Tests that ``AIOrchestrator.generate_signal`` records exactly one row in
``signal_attempts`` per call, with the correct outcome at each exit path
(EMITTED, NO_SIGNAL, PIPELINE_ERROR). The veto is downgrade-only and never
blocks, so the live path no longer produces a VETOED outcome; the enum is
retained for historical/replay rows.

This is the synthetic-feed smoke test for the Phase 1 instrumentation
described in ``signal_lab/tier_1_measure/attempt_counter/README.md``.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.geometry import ATRReading

# Stubs


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        # `session` is a bare four-session label, not the old {name, slot} dict:
        # the context engine writes it straight from the scheduler
        # (context_engine.py:200) and the orchestrator feeds it to
        # `session_abbrev` when minting the signal code (orchestrator.py:1838).
        self._ctx = ctx or {
            "instrument": "GCM6",
            "session": "LONDON",
            # Mechanical geometry is the sole author of the stop and it anchors
            # on structure. Value edges 3 ticks either side of the 3372.50 entry
            # keep a LONG or a SHORT inside GC's 5-tick LOW cap once the 2-tick
            # buffer is added; without them every directional body below would
            # be declined for want of a stop.
            "volume_profile": {"value_area_high": 3372.80, "value_area_low": 3372.20},
        }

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

    def build_weekly_brief_prompt(self, context: dict, daily_briefs: list[dict]) -> tuple[str, str]:
        del context, daily_briefs
        return "system weekly", "user weekly"


class _ScriptedProvider:
    """Provider returning a queued list of (text, raise_exc) responses per call."""

    def __init__(self, name: str, *, responses: list[str | Exception]) -> None:
        self.name = name
        self.responses = list(responses)
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del system_prompt, user_prompt, temperature, max_tokens, kwargs
        self.calls += 1
        if not self.responses:
            raise RuntimeError(f"{self.name}: no more scripted responses")
        next_resp = self.responses.pop(0)
        if isinstance(next_resp, Exception):
            raise next_resp
        return AIResponse(
            text=next_resp,
            provider=self.name,
            model=model or f"{self.name}-default",
            total_tokens=42,
            latency_ms=5.0,
        )


def _build_orchestrator(
    *,
    brief_responses: list[str | Exception],
    deepseek_responses: list[str | Exception],
    signal_veto_enabled: bool = False,
    veto_response: str | None = None,
) -> AIOrchestrator:
    # DeepSeek-only pipeline: the canonical-brief stage and the micro signal
    # stage both run on DeepSeek, consuming one scripted queue in call order
    # (brief first, then signal, then the optional veto pass).
    deepseek_seq = list(brief_responses) + list(deepseek_responses)
    if signal_veto_enabled:
        # When veto is enabled, an extra deepseek call follows the signal generation
        # for the veto pass. Append the veto response.
        if veto_response is None:
            veto_response = "PASS"
        deepseek_seq.append(veto_response)
    deepseek = _ScriptedProvider("deepseek", responses=deepseek_seq)

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", deepseek)

    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=signal_veto_enabled,
    )


# Fixtures


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


# Exit-path coverage — one row per call, correct outcome each time


async def test_emitted_path_records_attempt(_init_bd):
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: MEDIUM\n"
        "Entry Zone: 3372.50\n"
        "STOP: 3370.00\n"
        "T1: 3375.00\n"
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output],
        signal_veto_enabled=False,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    row = rows[0]
    assert row.outcome == attempts.OUTCOME_EMITTED
    assert row.instrument == "GCM6"
    assert row.signal_type == "LONG"
    assert row.confidence == "MEDIUM"
    assert row.signal_id == signal["id"]
    # `signal_attempts.killzone` is gone, but the context's session did not stop
    # mattering — it survives in the signal CODE, which the orchestrator mints as
    # DDMMYY + session_abbrev(ctx["session"]) + seq (orchestrator.py:1838). Pin it
    # there so a context that stops carrying `session` still fails loudly rather
    # than silently minting an OFF-session code.
    from booksmart.signals.signal_code import source_date_for

    expected_prefix = source_date_for(datetime.now(timezone.utc)).strftime("%d%m%y") + "LON"
    assert signal["id"].startswith(expected_prefix), signal["id"]
    # Post-CRB-overhaul: the signal loop reuses the cached canonical brief and
    # no longer re-claims its provenance per attempt. macro_provider is recorded
    # ONLY when a cold-start provider-fallback fires; a clean brief generation
    # (here DeepSeek succeeds) leaves it None — provenance lives with the brief.
    assert row.macro_provider is None
    assert row.micro_provider == "deepseek"
    assert row.latency_ms is not None and row.latency_ms >= 0
    # context_payload populated for replay harness
    assert row.context_payload_size_bytes is not None and row.context_payload_size_bytes > 0
    assert row.suppressed_duplicate is False


async def test_same_direction_repeat_is_suppressed_before_publish(_init_bd):
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: MEDIUM\n"
        "Entry Zone: 3372.50\n"
        "STOP: 3370.00\n"
        "T1: 3375.00\n"
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output, micro_output],
        signal_veto_enabled=False,
    )
    orchestrator._signal_dedup_window = timedelta(minutes=10)

    first = await orchestrator.generate_signal("GCM6")
    second = await orchestrator.generate_signal("GCM6")

    assert first is not None
    assert second is None
    assert len(orchestrator._active_signals) == 1
    rows = await attempts.list_attempts()
    assert len(rows) == 2
    assert rows[0].suppressed_duplicate is True
    assert rows[1].suppressed_duplicate is False


def test_direction_flip_tier_escalation_and_expiry_bypass_cooldown():
    orchestrator = _build_orchestrator(
        brief_responses=[],
        deepseek_responses=[],
        signal_veto_enabled=False,
    )
    orchestrator._signal_dedup_window = timedelta(minutes=10)
    now = datetime(2026, 6, 18, 14, 0, tzinfo=timezone.utc)
    orchestrator._last_directional_emission["GCM6"] = (
        now - timedelta(minutes=2),
        "LONG",
        "LOW",
    )

    assert orchestrator._should_suppress_directional_signal(
        {"instrument": "GCM6", "signal_type": "LONG", "confidence": "LOW"}, now
    )
    assert not orchestrator._should_suppress_directional_signal(
        {"instrument": "GCM6", "signal_type": "SHORT", "confidence": "LOW"}, now
    )
    assert not orchestrator._should_suppress_directional_signal(
        {"instrument": "GCM6", "signal_type": "LONG", "confidence": "MEDIUM"}, now
    )

    orchestrator._last_directional_emission["GCM6"] = (
        now - timedelta(minutes=10),
        "LONG",
        "HIGH",
    )
    assert not orchestrator._should_suppress_directional_signal(
        {"instrument": "GCM6", "signal_type": "LONG", "confidence": "LOW"}, now
    )


def test_cooldown_is_scoped_by_instrument():
    orchestrator = _build_orchestrator(
        brief_responses=[],
        deepseek_responses=[],
        signal_veto_enabled=False,
    )
    orchestrator._signal_dedup_window = timedelta(minutes=10)
    now = datetime(2026, 6, 18, 14, 0, tzinfo=timezone.utc)
    orchestrator._last_directional_emission["GCM6"] = (
        now - timedelta(minutes=2),
        "LONG",
        "HIGH",
    )

    assert not orchestrator._should_suppress_directional_signal(
        {
            "instrument": "GCQ6",
            "signal_type": "LONG",
            "confidence": "LOW",
        },
        now,
    )


async def test_low_confidence_signal_emitted_through_veto(_init_bd):
    """A LOW-tier directional signal survives the (now confidence-adjusted)
    veto and is EMITTED — a flat >=3 veto would have killed it."""
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: LOW\n"
        "Entry Zone: 3372.50\n"
        "Stop Loss: 3372.00 (at the heatmap key level)\n"
        "Targets:\n"
        "  T1: 3374.00 (tier:A, heatmap target)\n"
        "  T2: 3376.00 (tier:B, VP HVN)\n"
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output],
        signal_veto_enabled=True,
        veto_response="PASS",
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "LOW"
    assert signal["confidence_explicit"] is True

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].outcome == attempts.OUTCOME_EMITTED
    assert rows[0].confidence == "LOW"


async def test_no_signal_path_records_attempt(_init_bd):
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: NO SIGNAL\n"
        "Frameworks missing: SVI TRENDING_SHORT opposing proposed LONG."
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output],
        signal_veto_enabled=False,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is None  # NO_SIGNAL paths return None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    row = rows[0]
    assert row.outcome == attempts.OUTCOME_NO_SIGNAL
    assert row.instrument == "GCM6"
    assert row.signal_type == "NO_SIGNAL"
    assert row.signal_id is None  # never reached store step


async def test_veto_downgrades_instead_of_blocking(_init_bd):
    """A fired veto no longer drops the signal — it caps the tier one step
    (MEDIUM→LOW) and the signal still EMITS, with the veto reason recorded."""
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: MEDIUM\n"
        "Entry Zone: 3372.50\n"
        "STOP: 3370.00\n"
        "T1: 3375.00\n"
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output],
        signal_veto_enabled=True,
        veto_response="VETO: insufficient confirming frameworks",
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None  # never blocks
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "LOW"  # downgraded MEDIUM→LOW

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    row = rows[0]
    assert row.outcome == attempts.OUTCOME_EMITTED
    assert row.instrument == "GCM6"
    assert row.confidence == "LOW"
    assert row.veto_reason is not None
    assert "insufficient" in row.veto_reason.lower()


async def test_veto_downgrade_floors_at_low(_init_bd):
    """A vetoed LOW signal stays LOW (floor) and still emits — never blocked."""
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: SHORT\n"
        "CONFIDENCE: LOW\n"
        "Entry Zone: 3372.50\n"
        "STOP: 3375.00\n"
        "T1: 3368.00\n"
    )
    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[micro_output],
        signal_veto_enabled=True,
        veto_response="VETO: opposite case stronger",
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["confidence"] == "LOW"

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].outcome == attempts.OUTCOME_EMITTED
    assert rows[0].veto_reason is not None


async def test_veto_downgrade_re_plans_the_stop_against_the_new_tier(_init_bd):
    """The veto moves the tier, and the tier moves the cap — so the stop must be
    re-derived, not carried over from the tier it was measured under.

    The only structural level is 20 ticks under the entry: fine for MEDIUM,
    four times GC's 5-tick LOW cap. Two identical runs differing ONLY in whether
    the veto fires:

    * veto PASSes  -> stays MEDIUM, and the cap flag reads clear;
    * veto FIRES   -> MEDIUM->LOW, same 20-tick stop, and the cap flag now reads
      breached.

    ``stop_cap_exceeded`` is the assertion rather than a decline because a
    breach is recorded, not fatal (``signals.geometry`` module docstring). It is
    the stricter probe of the two: a plan grandfathered from MEDIUM was computed
    with ``cap=None`` and would still report ``False`` here, so only a genuine
    re-derivation under the LOW cap can flip it.
    """
    from booksmart.signals import attempts

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: MEDIUM\n"
        "Entry Zone: 3372.50\n"
    )
    wide_ctx = {
        "instrument": "GCM6",
        "session": "LONDON",
        "volume_profile": {"value_area_low": 3370.70},  # stop 3370.50 = 20 ticks
    }

    def _orch(veto_response: str) -> AIOrchestrator:
        deepseek = _ScriptedProvider(
            "deepseek", responses=["macro brief", micro_output, veto_response]
        )
        providers = ProviderManager(default="deepseek")
        providers.register("deepseek", deepseek)
        return AIOrchestrator(
            provider_manager=providers,
            context_engine=_StubContextEngine(ctx=wide_ctx),
            prompt_builder=_StubPromptBuilder(),
            event_bus=EventBus(),
            macro_provider="deepseek",
            macro_model="deepseek-v4-pro",
            micro_provider="deepseek",
            micro_model="deepseek-v4-pro",
            brief_provider="deepseek",
            brief_model="deepseek-v4-pro",
            signal_veto_enabled=True,
        )

    passed = await _orch("PASS").generate_signal("GCM6")
    assert passed is not None
    assert passed["confidence"] == "MEDIUM"
    assert passed["risk_ticks"] == 20.0
    assert passed["stop_cap_exceeded"] is False

    vetoed = await _orch("VETO: opposite case is stronger").generate_signal("GCM6")
    assert vetoed is not None
    assert vetoed["confidence"] == "LOW"
    # Same stop, re-measured against the tier it is now carried at.
    assert vetoed["stop_loss"] == passed["stop_loss"]
    assert vetoed["risk_ticks"] == 20.0
    assert vetoed["stop_cap_exceeded"] is True
    assert vetoed["stop_cap_ticks"] == 5

    rows = await attempts.list_attempts()
    assert [r.outcome for r in rows].count(attempts.OUTCOME_EMITTED) == 2
    assert [r for r in rows if r.failed_gate == "NO_MECHANICAL_STOP"] == []


async def test_pipeline_error_path_records_attempt(_init_bd):
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=[RuntimeError("upstream macro provider failed catastrophically")],
        deepseek_responses=[],
        signal_veto_enabled=False,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is None

    rows = await attempts.list_attempts()
    # On pipeline error, one row should be recorded with error_class populated.
    assert len(rows) == 1
    row = rows[0]
    assert row.outcome == attempts.OUTCOME_PIPELINE_ERROR
    # The DeepSeek brief chain exhausts (no cross-provider hop) and the micro
    # stage then finds no scripted response; whatever the exception is,
    # error_class is non-null.
    assert row.error_class is not None


async def test_market_closed_does_not_record_attempt(_init_bd):
    """Market-CLOSED is an upstream gate; deliberately not histogrammed."""
    from booksmart.signals import attempts

    closed_ctx = {
        "instrument": "GCM6",
        "session": "LONDON",
        "macro": {"holiday": {"type": "CLOSED", "name": "Christmas Day"}},
    }

    deepseek = _ScriptedProvider("deepseek", responses=["should never be called"])
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", deepseek)
    orchestrator = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(ctx=closed_ctx),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=False,
    )

    result = await orchestrator.generate_signal("GCM6")

    assert result is None
    assert deepseek.calls == 0  # short-circuited before macro stage
    assert (await attempts.summarize())["total"] == 0


# Cross-path: all four outcomes captured in one summary


async def test_signal_paths_produce_expected_outcomes(_init_bd):
    """End-to-end synthetic-feed smoke: 4 calls → 4 rows. The veto leg now
    DOWNGRADES rather than blocking, so it records EMITTED (not VETOED) — the
    orchestrator no longer produces a VETOED outcome on the live path."""
    from booksmart.signals import attempts

    # 1. EMITTED (clean)
    o1 = _build_orchestrator(
        brief_responses=["macro 1"],
        deepseek_responses=[
            "SIGNAL TYPE: LONG\nCONFIDENCE: MEDIUM\nEntry Zone: 3372.50\nSTOP: 3370.0\nT1: 3375.0\n"
        ],
        signal_veto_enabled=False,
    )
    await o1.generate_signal("GCM6")

    o2 = _build_orchestrator(
        brief_responses=["macro 2"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nFrameworks missing."],
        signal_veto_enabled=False,
    )
    await o2.generate_signal("GCM6")

    # 3. EMITTED (downgraded by a fired veto, HIGH→MEDIUM)
    o3 = _build_orchestrator(
        brief_responses=["macro 3"],
        deepseek_responses=[
            "SIGNAL TYPE: SHORT\nCONFIDENCE: HIGH\nEntry Zone: 3372.50\nSTOP: 3375.0\nT1: 3370.0\n"
        ],
        signal_veto_enabled=True,
        veto_response="VETO: stop_not_at_structural_level",
    )
    await o3.generate_signal("GCM6")

    # 4. PIPELINE_ERROR
    o4 = _build_orchestrator(
        brief_responses=[RuntimeError("macro down")],
        deepseek_responses=[],
        signal_veto_enabled=False,
    )
    await o4.generate_signal("GCM6")

    summary = await attempts.summarize()
    assert summary["total"] == 4
    assert summary["outcomes"][attempts.OUTCOME_EMITTED] == 2
    assert summary["outcomes"][attempts.OUTCOME_NO_SIGNAL] == 1
    assert summary["outcomes"][attempts.OUTCOME_PIPELINE_ERROR] == 1
    assert summary["outcomes"].get(attempts.OUTCOME_VETOED, 0) == 0

    # The downgraded leg recorded its veto reason on the EMITTED row.
    downgraded = [
        r for r in await attempts.list_attempts()
        if r.outcome == attempts.OUTCOME_EMITTED and r.veto_reason
    ]
    assert len(downgraded) == 1
    assert downgraded[0].confidence == "MEDIUM"  # HIGH→MEDIUM
    assert "structural" in downgraded[0].veto_reason.lower()


# Emitted path: mechanical trade plan + deterministic front-run clamp


async def test_emitted_long_builds_mechanical_plan_and_clamps_offending_target(_init_bd):
    """End-to-end emitted LONG.

    The body's ``Stop Loss:`` and ``T<n>:`` lines are inert prose — mechanical
    geometry writes the whole plan from the entry, the structural level and the
    locked GC params. The scripted prose deliberately names a DIFFERENT stop
    (3369.00) and targets (3375/3378/3380/3385) so anything reading them shows
    up as a failure here.

    The clamp still applies, now to a mechanical target: the context carries a
    Tier-A ranked row whose front-run placement sits below T2.
    """
    from booksmart.signals import attempts

    # Tier-A ask-side wall at 3380.00 (place 3379.80 = wall - 2 ticks). With
    # zone_width_ticks=20 and a 0.10 tick the bin half-width is 1.00, so the
    # offending window is [3379.80, 3381.00]: the mechanical T2 (3380.50)
    # offends; T3 (3384.50) is outside the bin and stays put.
    ranked_row = {
        "tier": "A",
        "placement_price": 3379.80,
        "price_zone": 3380.00,
        "zone_width_ticks": 20,
        "above_price": True,
    }
    ctx = {
        "instrument": "GCM6",
        "session": "LONDON",
        "heatmap_targets_ranked": [ranked_row],
        # The only level below entry: the stop anchors here.
        "volume_profile": {"value_area_low": 3368.70},
    }

    micro_output = (
        "SIGNAL TYPE: LONG\n"
        "CONFIDENCE: HIGH\n"
        "Entry Zone: 3372.00 - 3373.00\n"
        "Stop Loss: 3369.00 (below the swing low)\n"
        "Targets:\n"
        "  T1: 3375.00 (tier:B, prior VAH)\n"
        "  T2: 3378.00 (tier:B, structure)\n"
        "  T3: 3380.00 (tier:A, resting block)\n"
        "  T4: 3385.00 (tier:A, magnet)\n"
    )

    deepseek = _ScriptedProvider("deepseek", responses=["macro brief", micro_output])
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", deepseek)
    orchestrator = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(ctx=ctx),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=False,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    # Entry range -> midpoint (the one field still read off the body).
    assert signal["entry_price"] == 3372.50
    assert isinstance(signal["entry_price"], float)
    # Stop = value-area low 3368.70 less GC's 2-tick buffer, NOT the prose 3369.00.
    assert signal["stop_loss"] == 3368.50
    assert isinstance(signal["stop_loss"], float)
    assert signal["stop_source"] == "structure"

    # Three mechanical R-multiples of the 4.00-point risk, not the four prose lines.
    targets = signal["targets"]
    assert [t["label"] for t in targets] == ["T1", "T2", "T3"]

    # T2 (3380.50) landed inside the Tier-A bin -> clamped to the front-run
    # placement, raw_price preserved. Neighbours untouched.
    assert targets[0]["price"] == 3376.50
    assert "clamped" not in targets[0]
    t2 = targets[1]
    assert t2["clamped"] is True
    assert t2["price"] == 3379.80
    assert t2["raw_price"] == 3380.50
    assert targets[2]["price"] == 3384.50
    assert "clamped" not in targets[2]

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    row = rows[0]
    assert row.outcome == attempts.OUTCOME_EMITTED
    assert row.signal_type == "LONG"
    assert row.signal_id == signal["id"]


# Stateful bias tracking wiring (bias-refresh tuning sprint)


_BRIEF_WITH_BORN_TRUE_ALT = (
    "<brief_directive>\n"
    "regime: CONTINUATION\n"
    "bias: LONG\n"
    "conviction: STRONG\n"
    "primary_p: 0.62\n"
    "dimensions_aligned: 3\n"
    "invalidation: PRICE_CLOSE:BELOW@3300\n"
    "alternatives:\n"
    "- bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320\n"
    "</brief_directive>\n"
    "## PRIMARY HYPOTHESIS\nCoil above value.\n"
)


async def test_bias_tracker_stateful_wiring_suppresses_born_true_flip(_init_bd):
    """Two signal cycles against one cached canonical whose directional alt is
    already true at directive birth must both record bias_status HOLDS
    (born-true suppression) and never flag a pending refresh.

    Pins the wiring switch to the stateful ``BiasStatusTracker``: the
    pre-sprint stateless evaluator returned FLIPPED on every cycle here, even
    at confirmation_cycles=1.
    """
    from booksmart.signals import attempts

    ctx = {
        "instrument": "GCM6",
        "session": "LONDON",
        "delta": {"last_price": 3330.0},  # PRICE_CLOSE:ABOVE@3320 true at birth
    }
    deepseek = _ScriptedProvider(
        "deepseek",
        responses=[
            _BRIEF_WITH_BORN_TRUE_ALT,  # canonical brief (cycle 1 cache miss)
            "SIGNAL TYPE: NO SIGNAL\nWaiting for confluence.",  # micro, cycle 1
            "SIGNAL TYPE: NO SIGNAL\nWaiting for confluence.",  # micro, cycle 2
        ],
    )
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", deepseek)
    orchestrator = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(ctx=ctx),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        bias_flip_confirmation_cycles=1,
    )

    assert await orchestrator.generate_signal("GCM6") is None  # NO_SIGNAL path
    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 2
    assert all(row.bias_status == "HOLDS" for row in rows)
    assert all(row.bias_fired_trigger is None for row in rows)
    # Born-true suppression means the refresh flag is never raised.
    assert orchestrator._pending_brief_refresh is None


_BRIEF_WITH_SQUEEZE_WATCH = (
    "<brief_directive>\n"
    "regime: CONTINUATION\n"
    "bias: LONG\n"
    "conviction: STRONG\n"
    "primary_p: 0.62\n"
    "dimensions_aligned: 3\n"
    "squeeze_watch: LONG\n"
    "invalidation: PRICE_CLOSE:BELOW@3300\n"
    "alternatives:\n"
    "- bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320\n"
    "</brief_directive>\n"
    "## PRIMARY HYPOTHESIS\nWatching for a squeeze.\n"
)


def test_build_attempt_chain_includes_configured_fallback_models():
    """The OpenRouter per-task fallback list is appended after the primary's
    retries, in order, before any legacy per-provider alternates."""
    providers = ProviderManager(default="openrouter")
    providers.register("openrouter", _ScriptedProvider("openrouter", responses=[]))

    orch = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="openrouter",
        micro_model="xiaomi/mimo-v2.5-pro",
        micro_fallback_models=("minimax/minimax-m3", "qwen/qwen3.7-plus"),
    )

    chain = orch._build_attempt_chain(
        "openrouter", "xiaomi/mimo-v2.5-pro", orch._micro_fallback_models
    )

    # primary appears 1 + PRIMARY_RETRIES times, first in the chain
    assert chain[0] == ("openrouter", "xiaomi/mimo-v2.5-pro")
    assert chain.count(("openrouter", "xiaomi/mimo-v2.5-pro")) == 1 + AIOrchestrator.PRIMARY_RETRIES
    # both fallbacks present, in order, after the primary block
    i_m3 = chain.index(("openrouter", "minimax/minimax-m3"))
    i_qwen = chain.index(("openrouter", "qwen/qwen3.7-plus"))
    assert i_m3 >= 1 + AIOrchestrator.PRIMARY_RETRIES
    assert i_m3 < i_qwen


def test_veto_inherits_micro_unless_explicit():
    """Veto provider/model defaults to the micro pair (historical behaviour) and
    is overridden when explicitly configured."""
    providers = ProviderManager(default="openrouter")
    providers.register("openrouter", _ScriptedProvider("openrouter", responses=[]))

    inherited = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="openrouter",
        micro_model="xiaomi/mimo-v2.5-pro",
    )
    assert inherited._veto_provider == "openrouter"
    assert inherited._veto_model == "xiaomi/mimo-v2.5-pro"

    explicit = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="openrouter",
        micro_model="xiaomi/mimo-v2.5-pro",
        veto_provider="openrouter",
        veto_model="deepseek/deepseek-v4-flash",
    )
    assert explicit._veto_model == "deepseek/deepseek-v4-flash"


async def test_squeeze_watch_lands_in_attempt_context_payload(_init_bd):
    """F3 end-to-end: a brief arming ``squeeze_watch=LONG`` must surface in the
    recorded attempt's gzipped ``context_payload`` (bias_tracker arms ->
    orchestrator stamps ``ctx['bias']`` -> attempts gzips ctx into the payload).
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=[_BRIEF_WITH_SQUEEZE_WATCH],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nWatching for the squeeze."],
        signal_veto_enabled=False,
    )

    assert await orchestrator.generate_signal("GCM6") is None  # NO_SIGNAL path

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    payload = await attempts.get_attempt_context(rows[0].id)
    assert payload is not None
    bias_block = payload.get("bias", {})
    assert bias_block.get("squeeze_watch") == "LONG"
    assert bias_block.get("squeeze_watch_armed_minutes", -1) >= 0


# D377(1): the orchestrator stamps ATR availability onto every attempt


class _StubATR:
    """Anything exposing ``atr_points() -> float | None`` (orchestrator:589)."""

    def __init__(self, value: float | None) -> None:
        self._value = value

    def atr_points(self) -> float | None:
        return self._value


class _ReadingATR:
    """A provider that attributes its own absent reading."""

    def atr_points(self) -> float | None:
        return None

    def atr_reading(self) -> ATRReading:
        return ATRReading(None, "STALE")


async def test_no_signal_attempt_carries_the_atr(_init_bd):
    """A NO_SIGNAL attempt records the ATR, which is the point of D377(1).

    The emitted path already carried ``atr_points`` in the signal dict. The gap
    was that 38 of 2,015 poll instants emitted, so the only rows holding the
    figure were the ones least representative of the question: emission is
    itself conditional on the ATR. This is therefore deliberately asserted on
    the NO_SIGNAL path and not on the emitted one.
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nNothing here."],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = _StubATR(2.5)

    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].outcome == attempts.OUTCOME_NO_SIGNAL
    assert rows[0].atr_points == pytest.approx(2.5)
    assert rows[0].atr_reason is None


async def test_attempt_records_a_null_atr_when_the_provider_has_none(_init_bd):
    """An unavailable ATR is NULL on the row, which is the measurement.

    ``MinuteBarATR`` returns None whenever ``_trailing_contiguous`` cannot find
    ``period + 1`` buckets of live tape, which is every attempt in the first
    3h45m of a session on every product. Those rows are the finding, so they
    have to be distinguishable from rows where nothing was asked.
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nNothing here."],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = _StubATR(None)

    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].atr_points is None
    assert rows[0].atr_reason == "UNATTRIBUTED"


async def test_a_failing_atr_provider_does_not_break_the_attempt(_init_bd):
    """Instrumentation must never break the pipeline it instruments.

    ``_atr_points`` swallows provider exceptions by design, so a broken provider
    costs the reading and nothing else. Without this arm the new call site is a
    fresh way for a raise inside the ATR to take out attempt recording, and the
    attempt row is the diagnosis surface for everything else.
    """
    from booksmart.signals import attempts

    class _ExplodingATR:
        def atr_points(self) -> float | None:
            raise RuntimeError("bar series is wedged")

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nNothing here."],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = _ExplodingATR()

    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].outcome == attempts.OUTCOME_NO_SIGNAL
    assert rows[0].atr_points is None
    assert rows[0].atr_reason == "ERROR"


async def test_a_providers_own_reason_reaches_the_attempt_row(_init_bd):
    """A provider that attributes its own absent reading is believed.

    The three doubles above expose only ``atr_points``, so this is the only arm
    that can see whether the orchestrator asks for the richer reading at all. A
    reader that ignored ``atr_reading`` and fell through would record
    UNATTRIBUTED here and look correct everywhere else.
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nNothing here."],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = _ReadingATR()

    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].atr_points is None
    assert rows[0].atr_reason == "STALE"


async def test_an_attempt_with_no_provider_records_no_provider(_init_bd):
    """No provider at all is a different fault from one with nothing to say.

    NO_PROVIDER means the ATR was never wired at this construction site, which
    is a deployment defect. UNATTRIBUTED means it was asked and declined to
    answer, which is a feed condition. One NULL cannot separate the two, and
    separating them is what this column is for.
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=["SIGNAL TYPE: NO SIGNAL\nNothing here."],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = None

    assert await orchestrator.generate_signal("GCM6") is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].atr_points is None
    assert rows[0].atr_reason == "NO_PROVIDER"


class _HealthyReadingATR:
    """Production's shape: the value arrives through the richer method.

    ``atr_points`` answers a DIFFERENT number so a reader that fell through to
    the legacy branch is a wrong answer here rather than an absent one.
    """

    def atr_points(self) -> float | None:
        return 2.5

    def atr_reading(self) -> ATRReading:
        return ATRReading(12.0, None)


async def test_a_healthy_reading_survives_the_richer_atr_seam(_init_bd):
    """A present ATR has to reach the row and the stop through ``atr_reading``.

    Production wires ``MinuteBarATR``, which exposes the richer method, so every
    live read takes that branch; every other healthy-value arm in this suite goes
    through the legacy ``atr_points`` one, and the only double exposing the
    richer method returns an empty reading. So nothing saw a value crossing the
    branch production actually uses, and nulling it there was invisible.

    The 12.0 reading puts the volatility floor at 60 ticks, which drops the
    5-tick structural stop and leaves the ATR candidate, so the value is legible
    in the product as well as in the column: 3354.50 through the richer method,
    3368.75 if the legacy 2.5 were read instead, 3372.00 if it were nulled.
    """
    from booksmart.signals import attempts

    orchestrator = _build_orchestrator(
        brief_responses=["macro brief"],
        deepseek_responses=[
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: HIGH\n"
            "Entry Zone: 3372.00 - 3373.00\n"
            "Stop Loss: 3369.00 (inert prose, geometry writes the plan)\n"
            "Targets:\n"
            "  T1: 3375.00 (tier:B, prior VAH)\n"
        ],
        signal_veto_enabled=False,
    )
    orchestrator._atr_provider = _HealthyReadingATR()

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["stop_loss"] == pytest.approx(3354.50, abs=0.005)
    assert isinstance(signal["stop_loss"], float)
    assert signal["stop_source"] == "atr"
    assert signal["atr_points"] == pytest.approx(12.0, abs=0.0001)
    assert signal["atr_reason"] is None

    rows = await attempts.list_attempts()
    assert len(rows) == 1
    assert rows[0].outcome == attempts.OUTCOME_EMITTED
    assert rows[0].atr_points == pytest.approx(12.0, abs=0.0001)
    assert rows[0].atr_reason is None
