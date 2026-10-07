"""Tests for the mechanical directive synthesizer (Plan 3 Commit A, sheet §A.2).

Closed-loop grid round-trips every synthesized block through the REAL production
parser ``parse_brief_directive`` (the renderer's sole downstream consumer), plus
per-rule firing/non-firing vectors, the reversal-candidate gate, regime
reachability/precedence, the §1.10 July-8 acceptance vector, squeeze
arm/carry/supersede/NONE, and a grid-wide VALUE_REJECT-absence guard.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, replace
from datetime import date, datetime, time, timezone
from pathlib import Path

import pytest

from booksmart.ai.mech_directive import (
    AbsorptionEvent,
    CalendarFacts,
    CalendarNext,
    LargestBlockFacts,
    MechDirective,
    SqueezeCarry,
    SweepEvent,
    SynthInputs,
    SynthParams,
    render_directive_block,
    synthesize_directive,
)
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.signals.bias_tracker import parse_brief_directive

PARAMS = SynthParams(tick_size=0.10, level_grid=2.0)  # GC: near = 3 * 2.0 = $6


def mkf(
    key,
    *,
    bias=None,
    state=None,
    level=None,
    role=None,
    one_line="line",
    confidence=0.7,
    degraded=False,
):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=confidence,
        one_line=one_line,
        report=None,
        primary_level=level,
        primary_level_role=role,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def base_inputs(**kw) -> SynthInputs:
    defaults = {
        "dominant_side": "NONE",
        "long_dims": 0,
        "short_dims": 0,
        "flow_agreement": "INCONCLUSIVE",
        "flow_direction": "NEUTRAL",
        "flow_quality": "NONE",
        "findings": {},
        "price": None,
        "vah": None,
        "val": None,
        "poc": None,
        "svi_pressure_price_divergence": False,
        "absorption_events": (),
        "sweep_events": (),
        "options_regime": None,
        "call_wall": None,
        "put_wall": None,
        "value_reject_active": False,
        "calendar_next": None,
        "trend_1h": None,
        "trend_30m": None,
        "vol_30m": None,
    }
    defaults.update(kw)
    return SynthInputs(**defaults)


def synth(inputs, carry=None) -> MechDirective:
    return synthesize_directive(inputs, PARAMS, carry)


# ── Case constructors (each returns a SynthInputs, sometimes with a carry). ──


def continuation_up(n=3):
    return base_inputs(
        dominant_side="LONG",
        long_dims=n,
        short_dims=0,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        trend_1h="TRENDING_UP",
    )


def continuation_down(n=3):
    return base_inputs(
        dominant_side="SHORT",
        long_dims=0,
        short_dims=n,
        flow_agreement="COHERENT",
        flow_direction="SHORT",
        findings={
            "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
            "cumulative_delta": mkf("cumulative_delta", bias="SHORT", state="TRENDING"),
        },
        price=2345.0,
        trend_1h="TRENDING_DOWN",
    )


def reversal_bottom():
    # July-8-style: long dominant, prior downtrend, absorbed climax under longs.
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        short_dims=0,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "options": mkf("options", bias="LONG", state="CONTINUATION"),
            "large_trades": mkf("large_trades", bias="LONG", state="ABSORBED"),
            "volume_profile": mkf("volume_profile", bias="NEUTRAL", state="REVERSAL"),
        },
        price=2328.0,
        vah=2350.0,
        val=2340.0,
        poc=2345.0,
        trend_1h="TRENDING_DOWN",
        vol_30m="ELEVATED",
    )


def reversal_top():
    # Short dominant, prior uptrend, climax print — reversal precedence over
    # the continuation conditions (svi DRIFT_SHORT + coherent flow).
    return base_inputs(
        dominant_side="SHORT",
        long_dims=0,
        short_dims=3,
        flow_agreement="COHERENT",
        flow_direction="SHORT",
        findings={
            "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
            "cumulative_delta": mkf("cumulative_delta", bias="SHORT", state="TRENDING"),
            "large_trades": mkf("large_trades", bias="SHORT", state="CLIMAX"),
        },
        price=2360.0,
        trend_1h="TRENDING_UP",
    )


def balance_dominant_none():
    return base_inputs(dominant_side="NONE", flow_agreement="WARMING")


def balance_r6_chop():
    return base_inputs(
        dominant_side="LONG",
        long_dims=2,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="CHOPPY"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
    )


def coiling():
    return base_inputs(
        dominant_side="NONE",
        flow_agreement="INCONCLUSIVE",
        findings={"svi": mkf("svi", bias="NEUTRAL", state="NEUTRAL")},
        price=2349.0,
        vah=2350.0,
        val=2340.0,
        poc=2341.0,  # price far from poc → R6 inside-value clause does NOT fire
        vol_30m="QUIET",
    )


def wait_r3():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="ABSORBING"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        trend_1h="TRENDING_UP",  # aligned → not a reversal candidate
    )


def wait_r8():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "volume_profile": mkf("volume_profile", bias="NEUTRAL", state="REVERSAL"),
        },
        price=2325.0,
        vah=2350.0,
        val=2340.0,
        poc=2345.0,
        # no PT → not a reversal candidate → R8 stays WAIT-class
    )


def r5_long_downgrade():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        options_regime="MEAN_REVERSION",
        call_wall=2360.0,
        put_wall=2344.0,  # put nearer → flow LONG points away → R5 fires
        trend_1h="TRENDING_UP",
    )


def r5_short_downgrade():
    return base_inputs(
        dominant_side="SHORT",
        short_dims=3,
        flow_agreement="COHERENT",
        flow_direction="SHORT",
        findings={
            "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
            "cumulative_delta": mkf("cumulative_delta", bias="SHORT", state="TRENDING"),
        },
        price=2345.0,
        options_regime="MEAN_REVERSION",
        call_wall=2346.0,  # call nearer → flow SHORT points away → R5 fires
        put_wall=2330.0,
        trend_1h="TRENDING_DOWN",
    )


def r7_cap_on_reversal():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "large_trades": mkf("large_trades", bias="LONG", state="ABSORBED"),
            "liquidity": mkf("liquidity", bias="LONG", state="BREAKOUT"),
        },
        price=2330.0,
        sweep_events=(SweepEvent(age_seconds=100.0, price=2330.0),),
        trend_1h="TRENDING_DOWN",  # reversal candidate (REV from ABSORBED)
    )


GRID = [
    ("continuation_up_n3", continuation_up(3), None),
    ("continuation_up_n2", continuation_up(2), None),
    ("continuation_up_n1", continuation_up(1), None),
    ("continuation_up_n4", continuation_up(4), None),
    ("continuation_down_n3", continuation_down(3), None),
    ("continuation_down_n2", continuation_down(2), None),
    ("continuation_down_n1", continuation_down(1), None),
    ("reversal_bottom", reversal_bottom(), None),
    ("reversal_top", reversal_top(), None),
    ("balance_none", balance_dominant_none(), None),
    ("balance_r6", balance_r6_chop(), None),
    ("coiling", coiling(), None),
    ("wait_r3", wait_r3(), None),
    ("wait_r8", wait_r8(), None),
    ("r5_long", r5_long_downgrade(), None),
    ("r5_short", r5_short_downgrade(), None),
    ("r7_cap", r7_cap_on_reversal(), None),
    ("carry_long", base_inputs(dominant_side="NONE"), SqueezeCarry("LONG")),
    ("carry_short", base_inputs(dominant_side="NONE"), SqueezeCarry("SHORT")),
    (
        "vr_active",
        base_inputs(
            dominant_side="LONG",
            long_dims=2,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            },
            price=2345.0,
            value_reject_active=True,
            trend_1h="TRENDING_UP",
        ),
        None,
    ),
    (
        "with_calendar",
        base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            },
            price=2345.0,
            calendar_next=CalendarNext(name="CPI", minutes_until=30.0, impact="HIGH"),
            trend_1h="TRENDING_UP",
        ),
        None,
    ),
    ("all_none", base_inputs(), None),
    (
        "internal_disagree",
        base_inputs(
            dominant_side="LONG",
            long_dims=1,
            flow_agreement="INTERNAL_DISAGREE",
            flow_direction="NEUTRAL",
            findings={"svi": mkf("svi", bias="LONG", state="DRIFT_LONG")},
            price=2345.0,
        ),
        None,
    ),
]

_REGIME_BIAS = {
    "CONTINUATION_UP": "LONG",
    "REVERSAL_BOTTOM": "LONG",
    "CONTINUATION_DOWN": "SHORT",
    "REVERSAL_TOP": "SHORT",
    "BALANCE": "NEUTRAL",
    "COILING": "NEUTRAL",
}


def _assert_consistent(d: MechDirective):
    # regime ↔ bias structural mapping.
    assert _REGIME_BIAS[d.regime] == d.bias
    if d.regime in {"BALANCE", "COILING"}:
        assert d.conviction == "WAIT"
    # probability bounds + step.
    assert 0.30 <= d.primary_p <= 0.75
    assert abs((round(d.primary_p / 0.05) * 0.05) - d.primary_p) < 1e-9
    # two alternatives, each ≥ 0.05, sum ≤ 0.95.
    assert d.alt1_p >= 0.05 and d.alt2_p >= 0.05
    assert d.primary_p + d.alt1_p + d.alt2_p <= 0.95 + 1e-9
    # alt1 activation == primary invalidation (consistency by construction).
    assert d.alt1_activation == d.invalidation


@pytest.mark.parametrize("name,inputs,carry", GRID, ids=[c[0] for c in GRID])
def test_grid_round_trip_and_consistency(name, inputs, carry):
    d = synth(inputs, carry)

    _assert_consistent(d)

    parsed = parse_brief_directive(d.directive_block)
    assert parsed is not None
    assert parsed.malformed is False
    assert parsed.bias == d.bias
    assert parsed.conviction == d.conviction
    assert abs(parsed.primary_p - d.primary_p) < 1e-9
    assert parsed.dimensions_aligned == d.dimensions_aligned
    assert parsed.invalidation is not None
    # exactly two alternatives, probabilities + biases round-trip.
    assert len(parsed.alternatives) == 2
    assert parsed.alternatives[0].bias == d.alt1_bias
    assert abs(parsed.alternatives[0].p - d.alt1_p) < 1e-9
    assert parsed.alternatives[1].bias == d.alt2_bias
    assert abs(parsed.alternatives[1].p - d.alt2_p) < 1e-9
    # squeeze_watch round-trips.
    assert parsed.squeeze_watch == d.squeeze_watch


def test_grid_size_at_least_20():
    assert len(GRID) >= 20


@pytest.mark.parametrize("name,inputs,carry", GRID, ids=[c[0] for c in GRID])
def test_value_reject_never_emitted(name, inputs, carry):
    d = synth(inputs, carry)
    assert "VALUE_REJECT" not in d.directive_block
    assert "VALUE_REJECT" not in render_directive_block(d)
    assert "VALUE_REJECT" not in d.digest_text


def test_never_raises_on_all_none():
    d = synth(base_inputs())
    assert isinstance(d, MechDirective)
    assert d.regime == "BALANCE"
    assert d.bias == "NEUTRAL"
    assert d.conviction == "WAIT"
    assert parse_brief_directive(d.directive_block).malformed is False


# ── Regime reachability + precedence ─────────────────────────────────────────


def test_all_six_regimes_reachable():
    assert synth(continuation_up()).regime == "CONTINUATION_UP"
    assert synth(continuation_down()).regime == "CONTINUATION_DOWN"
    assert synth(reversal_bottom()).regime == "REVERSAL_BOTTOM"
    assert synth(reversal_top()).regime == "REVERSAL_TOP"
    assert synth(balance_dominant_none()).regime == "BALANCE"
    assert synth(coiling()).regime == "COILING"


def test_reversal_requires_pt_and_rev():
    # reversal_bottom minus the prior downtrend → not a reversal (falls to
    # continuation because coherent long flow + DRIFT_LONG remains).
    no_pt = reversal_bottom()
    no_pt = SynthInputs(**{**no_pt.__dict__, "trend_1h": None, "trend_30m": None})
    assert synth(no_pt).regime != "REVERSAL_BOTTOM"

    # reversal_bottom minus the REV evidence (large_trades no longer ABSORBED)
    # → |REV| == 0 → not a reversal.
    no_rev = reversal_bottom()
    findings = dict(no_rev.findings)
    findings["large_trades"] = mkf("large_trades", bias="LONG", state="CONTINUATION")
    no_rev = SynthInputs(**{**no_rev.__dict__, "findings": findings})
    assert synth(no_rev).regime != "REVERSAL_BOTTOM"


def test_continuation_is_refused_when_the_price_trend_opposes_it():
    """The GC 2026-08-20 14:00Z shape, and the operator's "emitted as short" report.

    The continuation branch decides on flow terms alone - dominant side,
    COHERENT agreement, svi state, not-R3 - and reads no price term at all, so
    an hourly trend running the other way never reaches it. The reversal branch
    above cannot catch the case either, because rev_count is 0 in both fixtures
    here, so the cascade falls straight through to continuation and puts a
    directional bias on a signal the price is contradicting.

    Refusing it must not invent the opposite trade. Neither fixture carries the
    value area COILING needs, so the fall-through lands on BALANCE, whose bias
    is NEUTRAL and whose conviction is therefore WAIT. The system stands aside
    rather than flipping to a side it has no flow evidence for.
    """
    short_flow_rising_price = continuation_down()
    short_flow_rising_price = SynthInputs(
        **{**short_flow_rising_price.__dict__, "trend_1h": "TRENDING_UP"}
    )
    d = synth(short_flow_rising_price)
    assert d.regime != "CONTINUATION_DOWN"
    assert d.bias == "NEUTRAL"

    long_flow_falling_price = continuation_up()
    long_flow_falling_price = SynthInputs(
        **{**long_flow_falling_price.__dict__, "trend_1h": "TRENDING_DOWN"}
    )
    d = synth(long_flow_falling_price)
    assert d.regime != "CONTINUATION_UP"
    assert d.bias == "NEUTRAL"


def test_continuation_survives_an_absent_price_trend():
    """The fail-open half, and the mutation it exists to catch.

    "Refuse an opposing trend" and "require an agreeing trend" are the same
    rule on every fixture that carries a label, and they differ only where
    there is none. trend_1h and trend_30m are both optional inputs, so the
    stricter reading would retire continuation on any product whose trend
    labels are absent, which is a far larger change than the one intended.
    """
    unlabelled = continuation_down()
    unlabelled = SynthInputs(
        **{**unlabelled.__dict__, "trend_1h": None, "trend_30m": None}
    )
    assert synth(unlabelled).regime == "CONTINUATION_DOWN"


def test_reversal_precedence_over_continuation():
    # reversal_top carries coherent short flow + DRIFT_SHORT (continuation-eligible)
    # yet reversal is selected first.
    d = synth(reversal_top())
    assert d.regime == "REVERSAL_TOP"


# ── §1.10 July-8 acceptance vector ───────────────────────────────────────────


def test_july8_reversal_bottom_vector():
    d = synth(reversal_bottom())
    assert d.regime == "REVERSAL_BOTTOM"
    assert d.bias == "LONG"
    assert d.conviction == "STRONG"
    # dimensions_aligned == N == 3 (floor(flow 1.0 + options 1.0 + large 1.0)).
    assert d.dimensions_aligned == 3
    assert d.dimensions_aligned == reversal_bottom().long_dims == 3
    # primary_p = 0.65 + 0.05 (COHERENT) + 0.00 (N<4) = 0.70.
    assert d.primary_p == 0.70
    # R8 raw-fires (VP REVERSAL, price overextended below value) but is recorded
    # SUSPENDED by the reversal-candidate gate and contributes no WAIT-class hit.
    assert any("suspended (reversal candidate)" in r for r in d.rules_fired)
    # round-trips.
    parsed = parse_brief_directive(d.directive_block)
    assert parsed.malformed is False
    assert parsed.bias == "LONG"
    assert parsed.primary_p == 0.70


# ── Reversal-candidate gate ──────────────────────────────────────────────────


def test_reversal_candidate_suspends_r8_but_r1_still_waits():
    # reversal_candidate True (long dominant, prior downtrend, absorbed climax)
    # AND R1 fires (flow long into a HELD resistance near price). R1 is WAIT-class
    # and is NOT suspended → WAIT, proving the R3/R8 suspension cannot mask a
    # genuine conflict.
    inp = base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "large_trades": mkf("large_trades", bias="LONG", state="ABSORBED"),
        },
        price=2345.0,
        absorption_events=(
            AbsorptionEvent(
                side="SELL",
                price=2348.0,
                role="resistance",
                age_seconds=100.0,
                outcome="HELD",
            ),
        ),
        trend_1h="TRENDING_DOWN",
    )
    d = synth(inp)
    assert d.regime == "BALANCE"
    assert d.bias == "NEUTRAL"
    assert d.conviction == "WAIT"
    assert any(r.startswith("R1") for r in d.rules_fired)


# ── Per-rule firing / non-firing ─────────────────────────────────────────────


def test_r1_fires_and_does_not_in_clean_continuation():
    fires = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            },
            price=2345.0,
            absorption_events=(
                AbsorptionEvent(
                    price=2348.0, role="resistance", age_seconds=60.0, outcome="HELD"
                ),
            ),
            trend_1h="TRENDING_UP",
        )
    )
    assert fires.conviction == "WAIT"
    assert any(r.startswith("R1") for r in fires.rules_fired)

    clean = synth(continuation_up())
    assert clean.rules_fired == []


def test_r2_fires_eaten_suppresses_and_archetype_d_suspends():
    def r2_case(carry=None, options_regime=None, absorption_events=(), sweep_events=()):
        return base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
                "liquidity": mkf(
                    "liquidity",
                    bias="SHORT",
                    state="ABSORPTION_WALL",
                    level=2348.0,
                    role="RESISTANCE",
                ),
            },
            price=2345.0,
            options_regime=options_regime,
            absorption_events=absorption_events,
            sweep_events=sweep_events,
            trend_1h="TRENDING_UP",
        ), carry

    inp, carry = r2_case()
    fires = synth(inp, carry)
    assert fires.conviction == "WAIT"
    assert any(r.startswith("R2") and "suspended" not in r for r in fires.rules_fired)

    # Eaten: a BROKEN print into the wall within 900s suppresses R2 entirely.
    inp, carry = r2_case(
        absorption_events=(
            AbsorptionEvent(price=2348.0, age_seconds=100.0, outcome="BROKEN"),
        )
    )
    eaten = synth(inp, carry)
    assert not any(r.startswith("R2") for r in eaten.rules_fired)
    assert eaten.regime == "CONTINUATION_UP"

    # archetype_d (carry LONG == flow LONG, options MOMENTUM) SUSPENDS R2.
    inp, carry = r2_case(carry=SqueezeCarry("LONG"), options_regime="MOMENTUM")
    suspended = synth(inp, carry)
    assert any(r.startswith("R2") and "suspended" in r for r in suspended.rules_fired)
    assert suspended.conviction != "WAIT"
    assert suspended.regime == "CONTINUATION_UP"


def test_r3_fires_and_absent_when_no_divergence():
    assert synth(wait_r3()).conviction == "WAIT"
    assert any(r.startswith("R3") and "suspended" not in r for r in synth(wait_r3()).rules_fired)
    assert not any(r.startswith("R3") for r in synth(continuation_up()).rules_fired)


def test_r4_fires_on_internal_disagree_low_dims():
    fires = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=1,
            flow_agreement="INTERNAL_DISAGREE",
            flow_direction="NEUTRAL",
            findings={"svi": mkf("svi", bias="LONG", state="DRIFT_LONG")},
            price=2345.0,
        )
    )
    assert fires.conviction == "WAIT"
    assert any(r.startswith("R4") and "suspended" not in r for r in fires.rules_fired)

    # dims_for(dominant) >= 2 → R4 does not fire.
    not_fire = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=2,
            flow_agreement="INTERNAL_DISAGREE",
            flow_direction="NEUTRAL",
            findings={"svi": mkf("svi", bias="LONG", state="DRIFT_LONG")},
            price=2345.0,
        )
    )
    assert not any(r.startswith("R4") for r in not_fire.rules_fired)


def test_r5_nearer_wall_both_sides_and_non_firing():
    long_dg = synth(r5_long_downgrade())
    assert long_dg.conviction == "MODERATE"  # STRONG (N=3) downgraded one tier
    assert any(r.startswith("R5") for r in long_dg.rules_fired)

    short_dg = synth(r5_short_downgrade())
    assert short_dg.conviction == "MODERATE"
    assert any(r.startswith("R5") for r in short_dg.rules_fired)

    # Flow toward the nearer wall → R5 does not fire.
    toward = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            },
            price=2345.0,
            options_regime="MEAN_REVERSION",
            call_wall=2346.0,  # call nearer, flow LONG points TOWARD it → no fire
            put_wall=2320.0,
            trend_1h="TRENDING_UP",
        )
    )
    assert not any(r.startswith("R5") for r in toward.rules_fired)
    assert toward.conviction == "STRONG"


def test_r7_caps_conviction_and_blocks_continuation():
    capped = synth(r7_cap_on_reversal())
    assert capped.regime == "REVERSAL_BOTTOM"
    assert capped.conviction == "WEAK"  # STRONG (N=3) capped by R7
    assert any(r.startswith("R7") for r in capped.rules_fired)

    # R7 fires on a would-be continuation → CONTINUATION_* is blocked.
    blocked = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
                "large_trades": mkf("large_trades", bias="LONG", state="NEUTRAL"),
                "liquidity": mkf("liquidity", bias="LONG", state="BREAKOUT"),
            },
            price=2345.0,
            sweep_events=(SweepEvent(age_seconds=100.0, price=2345.0),),
            trend_1h="TRENDING_UP",
        )
    )
    assert not blocked.regime.startswith("CONTINUATION")
    assert any(r.startswith("R7") for r in blocked.rules_fired)


def test_r8_fires_and_absent_when_inside_value():
    assert synth(wait_r8()).conviction == "WAIT"
    assert any(r.startswith("R8") and "suspended" not in r for r in synth(wait_r8()).rules_fired)
    assert not any(r.startswith("R8") for r in synth(continuation_up()).rules_fired)


def short_out_of_value(price: float, trend: str | None = "TRENDING_DOWN"):
    """A short-dominant panel whose price has left the value area.

    With the default trend ``pt`` agrees with the dominant side, so
    ``pt_opposes`` is false and this is NOT a reversal candidate. The existing
    R3/R8 suspension gate therefore cannot reach it, which is what leaves R8
    unopposed. ``price`` and ``trend`` are the only free variables across the
    tests below.
    """
    return base_inputs(
        dominant_side="SHORT",
        long_dims=0,
        short_dims=3,
        flow_agreement="COHERENT",
        flow_direction="SHORT",
        findings={
            "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
            "cumulative_delta": mkf("cumulative_delta", bias="SHORT", state="TRENDING"),
        },
        price=price,
        vah=2350.0,
        val=2340.0,
        poc=2345.0,
        trend_1h=trend,
    )


def test_r8_stands_down_when_the_trend_carries_the_excursion():
    """F7. R8 has no finding escape, so the trend has to supply one (D635).

    Without a trend escape R8 would veto EVERY excursion. R8 is WAIT-class, so a
    trend day that carries out of value would be refused outright at the one
    moment it is worth taking - the same failure F2 fixed one rule earlier in R6
    clause 2.

    Price is below ``val - (vah - val)`` and the hourly trend is down, so the
    trend explains the excursion. Predicted by
    ``docs/mech-dimension-feasibility.md:485`` before it was observed.
    """
    d = synth(short_out_of_value(2325.0))

    assert d.regime == "CONTINUATION_DOWN"
    assert d.bias == "SHORT"
    assert d.conviction != "WAIT"
    assert any(r.startswith("R8") and "suspended" in r for r in d.rules_fired)


def test_r8_still_vetoes_an_excursion_the_trend_opposes():
    """The direction pairing, and it is what keeps R8 worth having.

    Same inputs, same falling hourly trend, price ABOVE value instead of below.
    The trend does not explain a move away from value in that direction, so
    fade-to-value still stands and the veto is unchanged. Without this the fix
    would read as "any labelled trend disarms R8", which is a different and much
    larger change.
    """
    d = synth(short_out_of_value(2365.0))

    assert d.conviction == "WAIT"
    assert any(r.startswith("R8") and "suspended" not in r for r in d.rules_fired)


def test_r8_still_vetoes_an_excursion_with_no_trend_label():
    """An absent label must leave the veto standing, and mutation found this.

    The escape tests AGREEMENT with the excursion, not non-opposition, and the
    two differ only where ``pt`` is None. Both trend inputs are optional, so a
    non-opposition test would disarm R8 on every panel that carries no trend
    label at all - which is most of them, and a far larger change than this fix.
    The mutant swapping ``pt in _TREND_UP`` for ``pt not in _TREND_DOWN`` passed
    the whole set until this test existed.
    """
    d = synth(short_out_of_value(2365.0, trend=None))

    assert d.conviction == "WAIT"
    assert any(r.startswith("R8") and "suspended" not in r for r in d.rules_fired)


def test_a_reversal_candidate_reports_one_r8_suspension():
    """Two suspension routes now reach the same excursion; only one may report.

    ``reversal_bottom`` is long-dominant under a falling hourly trend with price
    below value, so the trend carries the excursion AND the reversal-candidate
    gate applies. The reversal gate is the older and more specific reason, so it
    keeps the line. Without the guard both fire and the card carries the same
    suspension twice under two different names. Found by mutation.
    """
    d = synth(reversal_bottom())

    assert not any(r.startswith("R8") for r in d.rules_fired)
    assert any("suspended (reversal candidate)" in r for r in d.rules_fired)


def long_out_of_value(price: float, trend: str | None = "TRENDING_UP"):
    """The mirror of ``short_out_of_value``: long-dominant, price above value."""
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        short_dims=0,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=price,
        vah=2350.0,
        val=2340.0,
        poc=2345.0,
        trend_1h=trend,
    )


def test_r8_stands_down_above_value_when_the_trend_is_up():
    """The other half of the pairing, and mutation found it unpinned.

    Deleting the ``price > vah and pt in _TREND_UP`` disjunct outright passed the
    whole set: the below-value test still stood down, and the two above-value
    tests still expected a veto because their trend was falling or absent. So the
    long half of the fix had no test at all - and a rising trend leaving value
    upward is precisely the shape of the quiet long windows this fix exists for.
    """
    d = synth(long_out_of_value(2365.0))

    assert d.regime == "CONTINUATION_UP"
    assert d.bias == "LONG"
    assert d.conviction != "WAIT"
    assert any(r.startswith("R8") and "suspended" in r for r in d.rules_fired)


def test_r6_fires_on_choppy_svi():
    # Clause 1: svi finding state CHOPPY → R6 WAIT-class (BALANCE, NEUTRAL, WAIT).
    d = synth(balance_r6_chop())
    assert d.regime in {"BALANCE", "COILING"}
    assert d.bias == "NEUTRAL"
    assert d.conviction == "WAIT"
    assert any(r.startswith("R6") for r in d.rules_fired)


def test_r6_choppy_arm_survives_a_labelled_trend():
    """The boundary of the F2 exemption, and it was unpinned until F2 added this.

    Clause 2 stands down under a labelled trend because it only ever inferred
    chop from where price was sitting. Clause 1 is a direct measurement of the
    tape, so a trend label does not contradict it: a market can be trending on
    the hour and chopping now, and that is precisely when standing aside is
    right. Extending the exemption to both arms passed the whole file before
    this test existed, because every CHOPPY fixture happened to carry no trend.
    """
    choppy_in_a_trend = balance_r6_chop()
    choppy_in_a_trend = SynthInputs(
        **{**choppy_in_a_trend.__dict__, "trend_1h": "TRENDING_UP"}
    )

    d = synth(choppy_in_a_trend)

    assert any(r.startswith("R6") for r in d.rules_fired)
    assert d.conviction == "WAIT"


def test_r6_fires_on_inside_value_poc_band_alone():
    # Clause 2: svi NOT choppy, but price sits inside value within the POC band
    # (val ≤ price ≤ vah AND |price − poc| ≤ 0.25·(vah − val)) → R6 fires ALONE.
    inp = base_inputs(
        dominant_side="LONG",
        long_dims=2,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),  # not CHOPPY
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        vah=2350.0,
        val=2340.0,
        poc=2345.0,  # |price − poc| = 0 ≤ 0.25·10 = 2.5 → inside-value clause fires
    )
    d = synth(inp)
    assert d.regime in {"BALANCE", "COILING"}
    assert d.bias == "NEUTRAL"
    assert d.conviction == "WAIT"
    assert any(r.startswith("R6") for r in d.rules_fired)
    # Existing non-firing pin retained: coiling() has svi NEUTRAL + price OUTSIDE
    # the POC band, so neither R6 clause fires.
    assert not any(r.startswith("R6") for r in synth(coiling()).rules_fired)


def test_r6_value_arm_stands_down_under_a_labelled_trend():
    """R6 is named "chop / no-trend", and clause 2 currently ignores the second half.

    Price inside value and within the POC band is the signature of rotation, but
    only while nothing else says the market is going somewhere. A labelled 1h or
    30m trend says exactly that, so the clause's own premise is false and it
    should not veto. This is the quiet-window report: a move that begins from
    the middle of value is vetoed at the one moment it is worth taking, and R6
    is WAIT-class, so the veto is total rather than a downgrade.

    Clause 1 is untouched. CHOPPY svi is a direct measurement of chop rather
    than an inference from position, so it keeps vetoing whatever the trend
    says, and test_r6_fires_on_choppy_svi pins that. The no-trend premise is
    likewise still pinned by test_r6_fires_on_inside_value_poc_band_alone,
    which carries no trend label.
    """
    trending_at_poc = continuation_up()
    trending_at_poc = SynthInputs(
        **{**trending_at_poc.__dict__, "vah": 2350.0, "val": 2340.0, "poc": 2345.0}
    )

    d = synth(trending_at_poc)

    assert not any(r.startswith("R6") for r in d.rules_fired)
    assert d.regime == "CONTINUATION_UP"
    assert d.conviction != "WAIT"


@pytest.mark.parametrize("case", [continuation_up, continuation_down], ids=["up", "down"])
def test_r3b_drops_a_continuation_one_tier_and_keeps_its_side(case):
    plain = synth(case(3))
    flagged = synth(replace(case(3), delta_divergent_timeframes=("5m", "1h")))
    assert plain.regime in {"CONTINUATION_UP", "CONTINUATION_DOWN"}
    assert plain.conviction == "STRONG"
    assert (flagged.regime, flagged.bias) == (plain.regime, plain.bias)
    assert flagged.conviction == "MODERATE", f"{flagged.regime} kept {flagged.conviction}"
    assert any(r.startswith("R3b ") for r in flagged.rules_fired), flagged.rules_fired


@pytest.mark.parametrize("case", [continuation_up, continuation_down], ids=["up", "down"])
def test_r3b_drops_a_moderate_continuation_to_weak(case):
    plain = synth(case(2))
    flagged = synth(replace(case(2), delta_divergent_timeframes=("5m",)))
    assert plain.regime in {"CONTINUATION_UP", "CONTINUATION_DOWN"}
    assert plain.conviction == "MODERATE"
    assert (flagged.regime, flagged.bias) == (plain.regime, plain.bias)
    assert flagged.conviction == "WEAK", f"{flagged.regime} kept {flagged.conviction}"
    assert any(r.startswith("R3b ") for r in flagged.rules_fired), flagged.rules_fired


@pytest.mark.parametrize("case", [continuation_up, continuation_down], ids=["up", "down"])
def test_r3b_leaves_primary_p_at_its_new_tier(case):
    flagged_in = replace(case(3), delta_divergent_timeframes=("5m",))
    plain_in = case(2)
    assert flagged_in.flow_agreement == plain_in.flow_agreement
    for inp in (flagged_in, plain_in):
        side_dims = {"LONG": inp.long_dims, "SHORT": inp.short_dims}
        n = side_dims[inp.dominant_side]
        assert n < 4, f"{inp.dominant_side} carries {n} dominant dimensions"

    flagged = synth(flagged_in)
    plain = synth(plain_in)
    assert flagged.conviction == "MODERATE"
    assert plain.conviction == "MODERATE"
    assert flagged.primary_p == plain.primary_p, (
        f"divergent {flagged.primary_p} against plain {plain.primary_p}"
    )


def test_r3b_leaves_a_reversal_alone():
    plain = synth(reversal_bottom())
    flagged = synth(replace(reversal_bottom(), delta_divergent_timeframes=("5m",)))
    assert plain.regime == "REVERSAL_BOTTOM"
    assert (flagged.regime, flagged.conviction) == (plain.regime, plain.conviction)
    assert not any(r.startswith("R3b") for r in flagged.rules_fired), flagged.rules_fired


# ── squeeze_watch: arm / carry / supersede / NONE ────────────────────────────


def test_squeeze_arm_long():
    inp = base_inputs(
        dominant_side="NONE",
        findings={"large_trades": mkf("large_trades", bias="LONG", state="ABSORBED")},
        trend_1h="TRENDING_DOWN",
    )
    assert synth(inp, carry=None).squeeze_watch == "LONG"


def test_squeeze_arm_short():
    inp = base_inputs(
        dominant_side="NONE",
        findings={"large_trades": mkf("large_trades", bias="SHORT", state="CLIMAX")},
        trend_1h="TRENDING_UP",
    )
    assert synth(inp, carry=None).squeeze_watch == "SHORT"


def test_squeeze_carry_forward():
    inp = base_inputs(dominant_side="NONE")
    assert synth(inp, carry=SqueezeCarry("LONG")).squeeze_watch == "LONG"
    assert synth(inp, carry=SqueezeCarry("SHORT")).squeeze_watch == "SHORT"


def test_squeeze_new_arm_supersedes_opposite_carry():
    inp = base_inputs(
        dominant_side="NONE",
        findings={"large_trades": mkf("large_trades", bias="LONG", state="ABSORBED")},
        trend_1h="TRENDING_DOWN",  # arms LONG
    )
    assert synth(inp, carry=SqueezeCarry("SHORT")).squeeze_watch == "LONG"


def test_squeeze_none():
    inp = base_inputs(dominant_side="NONE")
    assert synth(inp, carry=None).squeeze_watch == "NONE"



def test_conviction_tiers_by_dimension_count():
    assert synth(continuation_up(4)).conviction == "STRONG"
    assert synth(continuation_up(3)).conviction == "STRONG"
    assert synth(continuation_up(2)).conviction == "MODERATE"
    assert synth(continuation_up(1)).conviction == "WEAK"


def test_primary_p_n4_bonus_clamped():
    # STRONG base 0.65 + 0.05 (COHERENT) + 0.05 (N>=4) = 0.75 (at the clamp).
    assert synth(continuation_up(4)).primary_p == 0.75


# ── Totality: None event lists degrade to empty (A.1 contract) ────────────────


def test_none_event_lists_degrade_without_raising():
    # absorption_events / sweep_events = None must degrade to empty — the R1/R2/R7
    # iteration sites must not raise TypeError (totality contract A.1).
    inp = base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        absorption_events=None,
        sweep_events=None,
        trend_1h="TRENDING_UP",
    )
    d = synth(inp)  # must not raise
    assert isinstance(d, MechDirective)
    assert not any(r.startswith("R1") for r in d.rules_fired)
    assert not any(r.startswith("R2") for r in d.rules_fired)
    assert not any(r.startswith("R7") for r in d.rules_fired)
    assert d.regime == "CONTINUATION_UP"  # clean continuation, no conflicts
    assert parse_brief_directive(d.directive_block).malformed is False


# ── R5 equidistant-wall tie (operator ruling 2026-07-17: no nearer wall) ──────


def test_r5_equidistant_walls_fire_neither():
    # price exactly midway between put_wall and call_wall: there is no nearer
    # wall — R5's premise is undefined — so R5 fires for NEITHER direction
    # (R5_TIE_RESOLUTION, operator ruling 2026-07-17; supersedes the earlier
    # implementer-chosen call-nearer tie).
    def midway(flow_dir, dominant, dims_kw):
        return base_inputs(
            dominant_side=dominant,
            flow_agreement="COHERENT",
            flow_direction=flow_dir,
            findings={
                "svi": mkf("svi", bias=dominant, state=f"DRIFT_{dominant}"),
                "cumulative_delta": mkf(
                    "cumulative_delta", bias=dominant, state="TRENDING"
                ),
            },
            price=2345.0,
            options_regime="MEAN_REVERSION",
            put_wall=2340.0,
            call_wall=2350.0,  # |2340−2345| == |2350−2345| == 5 → exact tie
            trend_1h="TRENDING_UP" if dominant == "LONG" else "TRENDING_DOWN",
            **dims_kw,
        )

    short = synth(midway("SHORT", "SHORT", {"short_dims": 3}))
    assert not any(r.startswith("R5") for r in short.rules_fired)

    long_ = synth(midway("LONG", "LONG", {"long_dims": 3}))
    assert not any(r.startswith("R5") for r in long_.rules_fired)


# ── CAUTION line degradation (§1.8 totality) ─────────────────────────────────


def _with_calendar(cal) -> MechDirective:
    return synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=3,
            flow_agreement="COHERENT",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            },
            price=2345.0,
            calendar_next=cal,
            trend_1h="TRENDING_UP",
        )
    )


def test_caution_line_omitted_when_name_none():
    # A nameless calendar entry is a degraded read → omit the CAUTION line
    # (no literal "None (…)" leak).
    d = _with_calendar(CalendarNext(name=None, minutes_until=30.0, impact="HIGH"))
    assert "CAUTION" not in d.digest_text


def test_caution_line_renders_raw_fractional_minutes():
    # minutes_until renders raw per the "{minutes_until}" template — no int()
    # truncation of the fractional value.
    d = _with_calendar(CalendarNext(name="CPI", minutes_until=12.5, impact="HIGH"))
    assert "CAUTION: CPI (HIGH) in 12.5 min" in d.digest_text


# ── The two 2026-09-04 prose rulings (tasks/brief-directive-diagnosis §5.6). ──


def test_balance_digest_stops_asserting_balance_when_price_is_trending():
    # Ruling 3. The sentence conflated an unresolved FLOW read with a claim
    # about PRICE, and the price half was never tested against trend_1h, so a
    # trending-up tape was told "price remains balanced".
    d = synth(SynthInputs(**{**balance_r6_chop().__dict__, "trend_1h": "TRENDING_UP"}))
    assert d.regime == "BALANCE"
    assert "remains balanced" not in d.digest_text
    assert "trending up" in d.digest_text.lower()


def test_balance_digest_says_something_different_for_every_price_trend():
    # The invalidation check is the control: it holds the rest of the sentence
    # constant, so five distinct sentences can only come from the trend label.
    sentences: dict[str | None, str] = {}
    invalidations = set()
    for trend in (None, "DRIFT_UP", "TRENDING_UP", "DRIFT_DOWN", "TRENDING_DOWN"):
        d = synth(SynthInputs(**{**balance_r6_chop().__dict__, "trend_1h": trend}))
        assert d.regime == "BALANCE", f"trend_1h={trend} left the BALANCE regime"
        sentences[trend] = d.digest_text.split("\n")[1]
        invalidations.add(d.invalidation)
    assert len(invalidations) == 1, f"invalidation varies too: {invalidations}"
    assert len(set(sentences.values())) == 5, sentences


def test_a_wait_directive_publishes_no_probability():
    # Ruling 5. 0.30/0.35 is a constant of the templates, not a measured
    # stand-aside rate, and the brief presented it as one. A WAIT block ends at
    # the confidence label; primary_p stays on the object for item 3 to score.
    d = synth(balance_dominant_none())
    assert d.conviction == "WAIT"
    assert d.primary_p == pytest.approx(0.30)
    primary_block = d.digest_text.split("## ALTERNATIVE")[0]
    assert "Probability:" not in primary_block, primary_block
    assert "Confidence: Stand-aside" in primary_block


def test_a_directional_directive_still_publishes_its_probability():
    d = synth(r5_long_downgrade())
    assert d.conviction != "WAIT"
    assert f"Probability: {d.primary_p:.2f}" in d.digest_text


# ── R1/R2/R4: short-side mirrors + the suppression paths (sheet §1.2). ────────
#
# Every assertion below is bound to tasks/mech-directive-build-sheet.md:
#   :104  near = 3*level_grid; flow_short = flow_direction==SHORT and
#         flow_agreement==COHERENT; archetype_d = carry.direction==flow_direction
#         and options_regime=="MOMENTUM"
#   :119  R1 "mirror short/support"
#   :120  R2 "Mirror short"; eaten by absorption_event(BROKEN) OR sweep_event at
#         that level (±level_grid) with age ≤ 900s; SUSPENDED when archetype_d
#   :122  R4 SUSPENDED when archetype_d
#   :128  a SUSPENDED rule is recorded in rules_fired but contributes no WAIT-class
#   :172  dominant_side TIE/NONE takes the BALANCE path
#   :200  STRONG = N≥3 and R1 not fired; WEAK = N==1; WAIT = unsuspended
#         WAIT-class hit or N==0
#
# PARAMS (level_grid=2.0) ⇒ near = $6.00, level_grid band = ±$2.00. Price is
# 2345.00 throughout, so the SHORT support band is [2339.00, 2345.00).


def _short_flow(**kw) -> SynthInputs:
    """Coherent SHORT flow, 3 aligned dims, price 2345.00, prior downtrend.

    The prior trend agrees with the dominant side, so PT_opposes_dir is False
    and reversal_candidate stays False (:114) — these cases isolate R1/R2.
    """
    defaults = {
        "dominant_side": "SHORT",
        "short_dims": 3,
        "flow_agreement": "COHERENT",
        "flow_direction": "SHORT",
        "findings": {
            "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
            "cumulative_delta": mkf("cumulative_delta", bias="SHORT", state="TRENDING"),
        },
        "price": 2345.0,
        "trend_1h": "TRENDING_DOWN",
    }
    defaults.update(kw)
    return base_inputs(**defaults)


def _long_wall(level: float, **kw) -> SynthInputs:
    """Coherent LONG flow with an ABSORPTION_WALL at ``level`` (RESISTANCE)."""
    defaults = {
        "dominant_side": "LONG",
        "long_dims": 3,
        "flow_agreement": "COHERENT",
        "flow_direction": "LONG",
        "findings": {
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "liquidity": mkf(
                "liquidity",
                bias="SHORT",
                state="ABSORPTION_WALL",
                level=level,
                role="RESISTANCE",
            ),
        },
        "price": 2345.0,
        "trend_1h": "TRENDING_UP",
    }
    defaults.update(kw)
    return base_inputs(**defaults)


def test_r1_fires_on_short_side_mirror():
    """Sheet :119 mirror — flow_short + HELD absorption at SUPPORT inside the
    near band BELOW price, age ≤ 1800s, is WAIT-class exactly as the long side is.
    """
    fires = synth(
        _short_flow(
            absorption_events=(
                AbsorptionEvent(
                    price=2342.0, role="support", age_seconds=60.0, outcome="HELD"
                ),
            )
        )
    )
    assert any(r.startswith("R1") and "suspended" not in r for r in fires.rules_fired)
    assert fires.conviction == "WAIT"  # :134 unsuspended WAIT-class ⇒ WAIT
    assert fires.bias == "NEUTRAL"

    # 2338.00 sits below price - near (2339.00): outside the band, R1 must not fire.
    outside = synth(
        _short_flow(
            absorption_events=(
                AbsorptionEvent(
                    price=2338.0, role="support", age_seconds=60.0, outcome="HELD"
                ),
            )
        )
    )
    assert not any(r.startswith("R1") for r in outside.rules_fired)
    assert outside.conviction == "STRONG"  # :200 N==3 and R1 not fired

    # Age 1801s exceeds the 1800s recency bound, inside the band.
    stale = synth(
        _short_flow(
            absorption_events=(
                AbsorptionEvent(
                    price=2342.0, role="support", age_seconds=1801.0, outcome="HELD"
                ),
            )
        )
    )
    assert not any(r.startswith("R1") for r in stale.rules_fired)

    # Age EXACTLY 1800s — the bound is ``<=``, so this must still fire. Without
    # this case a `<=` → `<` off-by-one passes the whole file.
    at_bound = synth(
        _short_flow(
            absorption_events=(
                AbsorptionEvent(
                    price=2342.0, role="support", age_seconds=1800.0, outcome="HELD"
                ),
            )
        )
    )
    assert any(r.startswith("R1") and "suspended" not in r for r in at_bound.rules_fired)


def test_r2_fires_on_short_side_mirror():
    """Sheet :120 mirror — flow_short + ABSORPTION_WALL at SUPPORT inside the
    near band BELOW price is WAIT-class.
    """
    fires = synth(
        _short_flow(
            findings={
                "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
                "cumulative_delta": mkf(
                    "cumulative_delta", bias="SHORT", state="TRENDING"
                ),
                "liquidity": mkf(
                    "liquidity",
                    bias="LONG",
                    state="ABSORPTION_WALL",
                    level=2342.0,
                    role="SUPPORT",
                ),
            }
        )
    )
    assert any(r.startswith("R2") and "suspended" not in r for r in fires.rules_fired)
    assert fires.conviction == "WAIT"

    # Wall at 2336.00 is below price - near (2339.00) ⇒ no defense in front of flow.
    outside = synth(
        _short_flow(
            findings={
                "svi": mkf("svi", bias="SHORT", state="DRIFT_SHORT"),
                "cumulative_delta": mkf(
                    "cumulative_delta", bias="SHORT", state="TRENDING"
                ),
                "liquidity": mkf(
                    "liquidity",
                    bias="LONG",
                    state="ABSORPTION_WALL",
                    level=2336.0,
                    role="SUPPORT",
                ),
            }
        )
    )
    assert not any(r.startswith("R2") for r in outside.rules_fired)
    assert outside.conviction == "STRONG"


def test_r2_eaten_by_sweep_event():
    """Sheet :120 — a sweep_event at the wall level (±level_grid) with age ≤ 900s
    eats the defense, exactly like a BROKEN absorption print does.
    """
    eaten = synth(
        _long_wall(2348.0, sweep_events=(SweepEvent(age_seconds=100.0, price=2348.0),))
    )
    assert not any(r.startswith("R2") for r in eaten.rules_fired)
    assert eaten.regime == "CONTINUATION_UP"
    assert eaten.conviction == "STRONG"

    # 901s is outside the 900s recency bound ⇒ the wall still stands.
    stale = synth(
        _long_wall(2348.0, sweep_events=(SweepEvent(age_seconds=901.0, price=2348.0),))
    )
    assert any(r.startswith("R2") and "suspended" not in r for r in stale.rules_fired)
    assert stale.conviction == "WAIT"

    # 2351.00 is $3.00 from the wall — outside the ±level_grid ($2.00) band.
    off_level = synth(
        _long_wall(2348.0, sweep_events=(SweepEvent(age_seconds=100.0, price=2351.0),))
    )
    assert any(r.startswith("R2") and "suspended" not in r for r in off_level.rules_fired)
    assert off_level.conviction == "WAIT"

    # Both bounds are ``<=``, so the exact values must still EAT the defense.
    # Without these two cases a `<=` → `<` off-by-one on either passes the file.
    at_age_bound = synth(
        _long_wall(2348.0, sweep_events=(SweepEvent(age_seconds=900.0, price=2348.0),))
    )
    assert not any(r.startswith("R2") for r in at_age_bound.rules_fired)

    # 2350.00 is exactly ±level_grid ($2.00) from the wall.
    at_grid_edge = synth(
        _long_wall(2348.0, sweep_events=(SweepEvent(age_seconds=100.0, price=2350.0),))
    )
    assert not any(r.startswith("R2") for r in at_grid_edge.rules_fired)


def test_r2_absent_when_wall_outside_near_band():
    """Sheet :120 — an ABSORPTION_WALL beyond `near` is not defense in front of
    flow, so R2 must not fire and the continuation read must survive intact.
    """
    d = synth(_long_wall(2360.0))  # price + near = 2351.00
    assert not any(r.startswith("R2") for r in d.rules_fired)
    assert d.regime == "CONTINUATION_UP"
    assert d.conviction == "STRONG"


def test_r4_suspended_by_archetype_d():
    """Sheet :122 — R4 is SUSPENDED inside archetype D, contributing no WAIT-class
    outcome (:128).

    The suspension is only OBSERVABLE on the reversal path. R4's own precondition
    is flow_agreement==INTERNAL_DISAGREE, which permanently closes cascade step 2
    (:175 requires COHERENT), so a suspended R4 outside a reversal candidate still
    lands on BALANCE ⇒ NEUTRAL/WAIT by :181. Step 1 (:174) has no COHERENT
    requirement, so there the suspension decides WAIT vs a live REVERSAL read.
    """

    def r4_reversal(options_regime=None):
        # dir==LONG, PT down, |REV| >= 1 (large_trades ABSORBED) ⇒ reversal
        # candidate (:114). flow_direction LONG matches the carry, so MOMENTUM
        # is the only remaining archetype_d term (:104).
        return base_inputs(
            dominant_side="LONG",
            long_dims=1,
            flow_agreement="INTERNAL_DISAGREE",
            flow_direction="LONG",
            findings={
                "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
                "large_trades": mkf("large_trades", bias="LONG", state="ABSORBED"),
            },
            price=2345.0,
            trend_1h="TRENDING_DOWN",
            options_regime=options_regime,
        )

    suspended = synth(r4_reversal(options_regime="MOMENTUM"), SqueezeCarry("LONG"))
    assert any(r.startswith("R4") and "suspended" in r for r in suspended.rules_fired)
    assert suspended.regime == "REVERSAL_BOTTOM"  # :174 candidate selects REVERSAL
    assert suspended.bias == "LONG"
    assert suspended.conviction == "WEAK"  # :200 N==1, no unsuspended WAIT-class

    # Not archetype D ⇒ R4 is WAIT-class ⇒ :174's "unless another unsuspended
    # WAIT-class rule fired" preempts the reversal read entirely.
    unsuspended = synth(r4_reversal(), SqueezeCarry("LONG"))
    assert any(
        r.startswith("R4") and "suspended" not in r for r in unsuspended.rules_fired
    )
    assert unsuspended.regime == "BALANCE"
    assert unsuspended.conviction == "WAIT"

    # Off the reversal path the suspension is recorded but cannot change the
    # outcome — :181 pins BALANCE to WAIT "always in v1 for determinism" even
    # with an N==1 lean. Pinned so a future WEAK-lean change is a deliberate one.
    cosmetic = synth(
        base_inputs(
            dominant_side="LONG",
            long_dims=1,
            flow_agreement="INTERNAL_DISAGREE",
            flow_direction="LONG",
            findings={"svi": mkf("svi", bias="LONG", state="DRIFT_LONG")},
            price=2345.0,
            options_regime="MOMENTUM",
        ),
        SqueezeCarry("LONG"),
    )
    assert any(r.startswith("R4") and "suspended" in r for r in cosmetic.rules_fired)
    assert cosmetic.regime == "BALANCE"
    assert cosmetic.conviction == "WAIT"
    assert cosmetic.dimensions_aligned == 0


def test_non_directional_dominant_takes_balance_path():
    """Sheet :172 — a TIE/NONE dominant side takes the BALANCE path, and :200
    makes N==0 a WAIT conviction. This also exercises dims_for() on a
    non-directional side, which R4's predicate (:122) evaluates.
    """
    for side in ("TIE", "NONE"):
        d = synth(
            base_inputs(
                dominant_side=side,
                flow_agreement="INTERNAL_DISAGREE",
                flow_direction="NEUTRAL",
                findings={"svi": mkf("svi", bias="LONG", state="DRIFT_LONG")},
                price=2345.0,
            )
        )
        assert d.regime == "BALANCE", side
        assert d.bias == "NEUTRAL", side
        assert d.conviction == "WAIT", side
        assert d.dimensions_aligned == 0, side
        # The sheet does not spell out dims_for() on a non-directional side, but
        # :179 and :200 both fix a non-directional read at N=0. Binding that
        # convention here: 0 < 2, so R4's predicate (:122) holds and the rule is
        # recorded. Without this the 0-fallback is unobservable in the output.
        assert any(r.startswith("R4") for r in d.rules_fired), side


# ── df7beb31 golden (mech-calendar plan Step 0) ──────────────────────────────


_GOLDEN_PATH = (
    Path(__file__).resolve().parent.parent
    / "fixtures"
    / "mech_directive_golden_df7beb31.json"
)

# Tolerant at import so capture_mech_directive_golden.py can exec this module
# to reach GRID while the fixture does not exist yet. Absence is never silent:
# it collects as the one failing case below rather than as zero cases.
_GOLDEN = (
    json.loads(_GOLDEN_PATH.read_text(encoding="utf-8")) if _GOLDEN_PATH.exists() else {}
)
_GOLDEN_CASES = sorted(k for k in _GOLDEN if k != "_meta") or ["<fixture-missing>"]


@pytest.mark.small
@pytest.mark.parametrize("name", _GOLDEN_CASES)
def test_grid_matches_the_captured_golden(name):
    # Prospective oracle only: captured from this same code, so green today
    # says json round-trips. It turns load-bearing when a later step moves a
    # decision field in both arms of the within-tree comparison at once.
    assert _GOLDEN, f"golden fixture missing at {_GOLDEN_PATH}"
    by_name = {case_name: (inputs, carry) for case_name, inputs, carry in GRID}
    assert name in by_name, f"golden case {name!r} has no GRID case"
    inputs, carry = by_name[name]
    fresh = asdict(synth(inputs, carry))
    del fresh["digest_text"]
    assert fresh == _GOLDEN[name]


# ── Calendar fact lines (mech-calendar plan step 9) ──────────────────────────

_CALENDAR_HEADING = "## CALENDAR FACTS"
_FACT_LABELS = {"EXPIRY", "BLOCK", "GC FRIDAY"}


def _cal(**overrides) -> CalendarFacts:
    # The maximal fixture: GC at 10:00 ET on an ordinary Friday, every fact populated.
    facts = {
        "product_id": "GC",
        "holiday_semantics": "none_scheduled",
        "holiday_unavailable_reason": None,
        "weekday": "FRIDAY",
        "session": "NEW_YORK",
        "as_of_et": time(10, 0),
        "cash_close_et": time(16, 0),
        "clock_unavailable_reason": None,
        "index_options_close_et": None,
        "index_options_close_unavailable_reason": "no_index_options",
        "front_expiration": date(2026, 9, 14),
        "front_root": "OG2",
        "front_dte": 5,
        "front_settles_utc": datetime(2026, 9, 14, 17, 30, tzinfo=timezone.utc),
        "front_unavailable_reason": None,
        "front_volume_ratio": 1.25,
        "front_rank": 3,
        "baseline_sessions": 12,
        "baseline_unavailable_reason": None,
        "front_abs_gex_vol_ratio": 2.5,
        "gamma_ratio_unavailable_reason": None,
        "largest": LargestBlockFacts(date(2026, 9, 24), 0.9, True),
        "largest_unavailable_reason": None,
        "next_monthly_termination_dte": 13,
        "next_monthly_termination_unavailable_reason": None,
    }
    facts.update(overrides)
    return CalendarFacts(**facts)


_FACT_VARIANTS = {
    "maximal": {},
    "unknown_front": {
        "front_expiration": None,
        "front_root": None,
        "front_dte": None,
        "front_settles_utc": None,
        "front_unavailable_reason": "no_front_expiration",
        "front_volume_ratio": None,
        "front_rank": None,
        "baseline_sessions": None,
        "baseline_unavailable_reason": "front_context_missing",
        "front_abs_gex_vol_ratio": None,
        "gamma_ratio_unavailable_reason": "front_context_missing",
    },
    "dark_front": {
        "front_volume_ratio": None,
        "front_rank": None,
        "baseline_sessions": None,
        "baseline_unavailable_reason": "front_volume_zero",
        "front_abs_gex_vol_ratio": None,
        "gamma_ratio_unavailable_reason": "gamma_median_not_positive",
    },
    "gamma_settled": {"front_abs_gex_vol_ratio": None, "gamma_ratio_unavailable_reason": "settled"},
    "largest_off_rule": {"largest": LargestBlockFacts(date(2026, 9, 21), 0.6, False)},
    "no_largest": {
        "largest": None,
        "largest_unavailable_reason": "open_interest_coverage_not_measured",
    },
    "london": {"session": "LONDON", "as_of_et": time(4, 0)},
    "new_york_1400_et": {"as_of_et": time(14, 0)},
    "new_york_afternoon": {"as_of_et": time(14, 30)},
    "thursday": {"weekday": "THURSDAY"},
    "es": {"product_id": "ES"},
    "bare_product": {"product_id": None},
    "early_close": {
        "holiday_semantics": "early_close",
        "cash_close_et": None,
        "clock_unavailable_reason": "early_close_time_unknown",
    },
    "holiday_unknown": {
        "holiday_semantics": "unknown",
        "holiday_unavailable_reason": "calendar_horizon_exceeded",
        "cash_close_et": None,
        "clock_unavailable_reason": "calendar_horizon_exceeded",
    },
}


def _fact_lines(facts: CalendarFacts) -> list[str]:
    digest = synth(base_inputs(calendar_facts=facts)).digest_text
    for section in digest.split("\n\n"):
        heading, *lines = section.split("\n")
        if heading == _CALENDAR_HEADING:
            return lines
    return []


def _labels(facts: CalendarFacts) -> list[str]:
    return [line.split(":", 1)[0] for line in _fact_lines(facts)]


def _expiry(facts: CalendarFacts) -> str:
    lines = [line for line in _fact_lines(facts) if line.startswith("EXPIRY:")]
    assert len(lines) == 1, _fact_lines(facts)
    return lines[0]


@pytest.mark.small
def test_digest_carries_the_three_fact_lines():
    labels = _labels(_cal())
    assert all(label in labels for label in _FACT_LABELS), labels


@pytest.mark.small
def test_the_fact_section_carries_only_the_three_labels():
    assert set(_labels(_cal())) == _FACT_LABELS
    for name, overrides in _FACT_VARIANTS.items():
        labels = _labels(_cal(**overrides))
        assert set(labels) <= _FACT_LABELS, (name, labels)


@pytest.mark.small
def test_none_fact_renders_an_explicit_unknown():
    facts = _cal(**_FACT_VARIANTS["dark_front"])
    assert facts.front_dte >= 1
    expiry = _expiry(facts)
    volume_clause = re.search(r"traded volume ([^;]*)", expiry)
    assert volume_clause, expiry
    assert "front_volume_zero" in volume_clause.group(1), expiry
    assert "times its" not in volume_clause.group(1), expiry
    assert "gamma_median_not_positive" in expiry, expiry
    assert "None" not in expiry, expiry
    assert not re.search(r"\d\.\d", expiry), expiry


@pytest.mark.small
def test_expiry_and_block_lines_carry_the_bound_values():
    expiry = _expiry(_cal())
    for token in ("2026-09-14", "5 DTE", "17:30", "1.25", "12-session", "rank 3 of 13", "2.50"):
        assert token in expiry, (token, expiry)
    assert "0.80" not in expiry, expiry
    block = [line for line in _fact_lines(_cal()) if line.startswith("BLOCK:")]
    assert len(block) == 1 and "2026-09-24" in block[0] and "90" in block[0], block
    no_settle = _expiry(_cal(front_settles_utc=None))
    assert not re.search(r"\d\d:\d\d", no_settle), no_settle


@pytest.mark.small
@pytest.mark.parametrize(("name", "inputs", "carry"), GRID, ids=[case[0] for case in GRID])
def test_fact_lines_change_only_the_digest_text(name, inputs, carry):
    without = asdict(synth(inputs, carry))
    with_facts = asdict(synth(replace(inputs, calendar_facts=_cal()), carry))
    digest_without = without.pop("digest_text")
    digest_with = with_facts.pop("digest_text")
    assert with_facts == without, name
    kept = [s for s in digest_with.split("\n\n") if not s.startswith(_CALENDAR_HEADING)]
    assert kept == digest_without.split("\n\n"), name
    assert digest_with != digest_without, name


@pytest.mark.small
@pytest.mark.parametrize(
    ("matches_rule", "renders"), [(True, True), (False, False)], ids=["on_rule", "off_rule"]
)
def test_block_line_muted_when_largest_disagrees_with_the_rule(matches_rule, renders):
    labels = _labels(_cal(largest=LargestBlockFacts(date(2026, 9, 21), 0.6, matches_rule)))
    assert ("BLOCK" in labels) is renders, labels


@pytest.mark.small
@pytest.mark.parametrize(
    ("variant", "renders"),
    [
        ("maximal", True),
        ("london", False),
        ("new_york_1400_et", False),
        ("new_york_afternoon", False),
    ],
)
def test_gc_friday_absent_outside_the_new_york_morning(variant, renders):
    labels = _labels(_cal(**_FACT_VARIANTS[variant]))
    assert ("GC FRIDAY" in labels) is renders, labels


@pytest.mark.small
def test_expiry_line_carries_the_rank_and_the_session_count():
    expiry = _expiry(_cal(front_rank=3, baseline_sessions=12))
    assert "rank 3 of 13" in expiry, expiry


@pytest.mark.small
@pytest.mark.parametrize(
    ("variant", "renders"),
    [
        ("maximal", True),
        ("thursday", False),
        ("es", False),
        ("bare_product", False),
        ("early_close", False),
        ("holiday_unknown", False),
    ],
)
def test_gc_friday_absent_off_an_ordinary_gc_friday(variant, renders):
    labels = _labels(_cal(**_FACT_VARIANTS[variant]))
    assert ("GC FRIDAY" in labels) is renders, labels


# ── a profile finding is unread (D635) ───────────────────────────────────────


def _without_profile_finding(inputs: SynthInputs) -> SynthInputs:
    kept = {k: v for k, v in inputs.findings.items() if k != "volume_profile"}
    return replace(inputs, findings=kept)


def _with_finding(inputs: SynthInputs, finding: Finding) -> SynthInputs:
    return replace(
        inputs, findings={**inputs.findings, finding.specialist_key: finding}
    )


def wait_r8_upside():
    return replace(wait_r8(), price=2365.0)


@pytest.mark.parametrize(
    "build,finding",
    [
        pytest.param(
            wait_r8,
            mkf("volume_profile", bias="LONG", state="CONTINUATION"),
            id="lifts_r8",
        ),
        pytest.param(
            wait_r8_upside,
            mkf("volume_profile", bias="LONG", state="CONTINUATION"),
            id="lifts_r8_on_the_upside",
        ),
        pytest.param(
            reversal_top,
            mkf("volume_profile", bias="NEUTRAL", state="REVERSAL", level=2370.0),
            id="moves_reversal_invalidation",
        ),
        pytest.param(
            continuation_up,
            mkf("volume_profile", bias="NEUTRAL", state="BALANCE"),
            id="adds_an_evidence_line",
        ),
    ],
)
def test_a_volume_profile_finding_changes_no_field_of_the_directive(build, finding):
    without = asdict(synth(_without_profile_finding(build())))
    with_finding = asdict(synth(_with_finding(build(), finding)))

    differing = {
        k: (without[k], with_finding[k])
        for k in without
        if without[k] != with_finding[k]
    }
    assert not differing, (
        "a volume_profile finding changed the directive; differing fields "
        f"{sorted(differing)} as (without, with): {differing}"
    )


_PROFILE_FINDINGS = [
    (
        "continuation_long_support_below",
        mkf("volume_profile", bias="LONG", state="CONTINUATION", level=2300.0, role="SUPPORT"),
    ),
    (
        "continuation_short_resistance_above",
        mkf("volume_profile", bias="SHORT", state="CONTINUATION", level=2400.0, role="RESISTANCE"),
    ),
    (
        "reversal_level_above",
        mkf("volume_profile", bias="NEUTRAL", state="REVERSAL", level=2400.0, role="RESISTANCE"),
    ),
    (
        "reversal_level_below",
        mkf("volume_profile", bias="NEUTRAL", state="REVERSAL", level=2300.0, role="SUPPORT"),
    ),
    ("balance_no_level", mkf("volume_profile", bias="NEUTRAL", state="BALANCE")),
]


@pytest.mark.parametrize(
    "finding_id,finding", _PROFILE_FINDINGS, ids=[f[0] for f in _PROFILE_FINDINGS]
)
@pytest.mark.parametrize("name,inputs,carry", GRID, ids=[c[0] for c in GRID])
def test_no_grid_case_reads_a_volume_profile_finding(
    name, inputs, carry, finding_id, finding
):
    without = asdict(synth(_without_profile_finding(inputs), carry))
    with_finding = asdict(synth(_with_finding(_without_profile_finding(inputs), finding), carry))

    differing = {
        k: (without[k], with_finding[k])
        for k in without
        if without[k] != with_finding[k]
    }
    assert not differing, (
        f"case {name} with finding {finding_id}: a volume_profile finding changed "
        f"the directive; differing fields as (without, with): {differing}"
    )


def test_reversal_top_invalidates_above_the_liquidity_level():
    d = synth(
        _with_finding(
            reversal_top(),
            mkf(
                "liquidity",
                bias="SHORT",
                state="ABSORPTION_WALL",
                level=2364.0,
                role="RESISTANCE",
            ),
        )
    )

    assert d.regime == "REVERSAL_TOP", d.regime
    assert d.invalidation == "PRICE_CLOSE:ABOVE@2364.00", d.invalidation


def test_reversal_bottom_invalidates_below_the_liquidity_level():
    d = synth(
        _with_finding(
            reversal_bottom(),
            mkf(
                "liquidity",
                bias="LONG",
                state="ABSORPTION_WALL",
                level=2324.0,
                role="SUPPORT",
            ),
        )
    )

    assert d.regime == "REVERSAL_BOTTOM", d.regime
    assert d.invalidation == "PRICE_CLOSE:BELOW@2324.00", d.invalidation


# ── large_trades reaches the directive as a vote and through no rule ─────────


def _sweep_into_a_breakout():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
            "liquidity": mkf("liquidity", bias="LONG", state="BREAKOUT"),
        },
        price=2345.0,
        sweep_events=(SweepEvent(age_seconds=100.0, price=2345.0),),
        trend_1h="TRENDING_UP",
    )


def _longs_under_a_downtrend():
    return base_inputs(
        dominant_side="LONG",
        long_dims=3,
        flow_agreement="COHERENT",
        flow_direction="LONG",
        findings={
            "svi": mkf("svi", bias="LONG", state="DRIFT_LONG"),
            "cumulative_delta": mkf("cumulative_delta", bias="LONG", state="TRENDING"),
        },
        price=2345.0,
        trend_1h="TRENDING_DOWN",
    )


def _downtrend_with_no_side():
    return base_inputs(dominant_side="NONE", trend_1h="TRENDING_DOWN")


_LARGE_SCENES = {
    "r7": _sweep_into_a_breakout,
    "reversal_count": _longs_under_a_downtrend,
    "squeeze_watch": _downtrend_with_no_side,
}


def _decision(d: MechDirective):
    return (d.regime, d.bias, d.conviction, d.primary_p, d.rules_fired, d.squeeze_watch)


def test_the_large_trades_scenes_can_each_move_their_rule():
    """Positive controls: each scene sits one finding away from its rule."""
    assert any(r.startswith("R7") for r in synth(_sweep_into_a_breakout()).rules_fired)

    plain = _longs_under_a_downtrend()
    wall = mkf("liquidity", bias="LONG", state="ABSORPTION_WALL")
    assert synth(plain).regime == "BALANCE"
    assert synth(_with_finding(plain, wall)).regime == "REVERSAL_BOTTOM"

    quiet = _downtrend_with_no_side()
    absorbing = mkf("svi", bias="NEUTRAL", state="ABSORBING")
    assert synth(quiet).squeeze_watch == "NONE"
    assert synth(_with_finding(quiet, absorbing)).squeeze_watch == "LONG"


@pytest.mark.parametrize("scene", sorted(_LARGE_SCENES))
@pytest.mark.parametrize("state", sorted(STATE_ENUMS["large_trades"]))
@pytest.mark.parametrize("bias", ["LONG", "SHORT", "NEUTRAL"])
def test_a_large_trades_finding_moves_no_directive_rule(scene, state, bias):
    plain = _LARGE_SCENES[scene]()
    large = mkf("large_trades", bias=bias, state=state)

    with_large = synth(_with_finding(plain, large))

    assert _decision(with_large) == _decision(synth(plain)), (
        f"large_trades {state}/{bias} changed the {scene} scene: "
        f"{_decision(with_large)} against {_decision(synth(plain))}"
    )
