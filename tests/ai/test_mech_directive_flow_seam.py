"""The fusion-to-directive seam, composed from the REAL fuse_panel (M3).

Council major, 2026-08-17. Every other test of the flow vote stops at
``FlowVote``, and every other test of the directive hand-writes its
``flow_agreement`` / ``dominant_side`` / ``long_dims`` inputs. Nothing joined the
two, so a change to what fusion CALLS a panel could not fail a directive test.
That is the seam B1 went through: fusion started treating a DIVERGENT delta leg
as an abstention, the flow vote went COHERENT, ``dominant_side`` went directional,
and R3 - a WAIT-class safety rule that fires on exactly that state - was SUSPENDED
instead. Every test in the tree stayed green.

These tests run findings through ``fuse_panel`` and bind its OUTPUT into
``SynthInputs`` the way ``mech_inputs.build_synth_inputs`` does (``:332-338``), so
the assertion is about the directive the panel actually produces.
"""

from __future__ import annotations

from types import SimpleNamespace

from booksmart.ai.mech_directive import (
    SynthInputs,
    SynthParams,
    synthesize_directive,
)
from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel

PARAMS = SynthParams(tick_size=0.10, level_grid=2.0)

# R3's fired text, matched on the rule tag so the prose can be reworded without
# silently unpinning the test.
_R3 = "R3"


def _f(key, bias, state):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def _directive(findings, **ctx):
    """findings -> real fuse_panel -> SynthInputs -> real synthesize_directive."""
    fusion = fuse_panel(SimpleNamespace(findings=findings, panel_id="seam"))
    inputs = SynthInputs(
        dominant_side=fusion.dominant_side,
        long_dims=fusion.long_dimensions_aligned,
        short_dims=fusion.short_dimensions_aligned,
        flow_agreement=fusion.flow_vote.agreement,
        flow_direction=fusion.flow_vote.direction,
        flow_quality=fusion.flow_vote.quality,
        findings=findings,
        **ctx,
    )
    return fusion, synthesize_directive(inputs, PARAMS, None)


def _rule_tags(directive):
    return [r.split()[0].rstrip(":,") for r in directive.rules_fired]


def _r3_state(directive):
    """FIRED / SUSPENDED / ABSENT for R3, read off rules_fired.

    The suspension is announced under the JOINT tag ``R3/R8``
    (``mech_directive.py:641-642``), because one line covers both rules; a caller
    that needs R3 specifically suspended must set up ``r3_raw`` itself. This used
    to match on ``R3`` alone, which made the SUSPENDED branch unreachable.
    """
    for entry in directive.rules_fired:
        tag = entry.split()[0].rstrip(":,")
        if tag == f"{_R3}/R8":
            return "SUSPENDED"
        if tag == _R3:
            return "FIRED"
    return "ABSENT"


# ── B1: a counter-state leg must keep R3 firing ───────────────────────────────


def test_divergent_delta_keeps_r3_firing_against_an_opposing_trend():
    # THE MEASURED BLOCKER. svi says the tape is trending up, delta says that trend
    # is not being paid, and the hourly trend is down. R3 exists for this. If the
    # flow vote counts the svi leg alone, dominant_side goes LONG, reversal_candidate
    # is satisfied (mech_directive.py:456-458) and R3 is SUSPENDED at :616 - the one
    # outcome that must not happen.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.flow_vote.agreement == "INCONCLUSIVE"
    assert fusion.dominant_side == "NONE"
    assert _r3_state(directive) == "FIRED"
    assert directive.bias in {"NEUTRAL", "NONE"}


def test_absorbing_svi_keeps_r3_firing_against_an_opposing_trend():
    # The mirror through the other leg: delta is trending long, svi says the push is
    # being absorbed, the hourly trend is down.
    findings = {
        "svi": _f("svi", "NEUTRAL", "ABSORBING"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.flow_vote.agreement == "INCONCLUSIVE"
    assert fusion.dominant_side == "NONE"
    assert _r3_state(directive) == "FIRED"


def test_divergent_delta_contributes_no_counted_dimension():
    # The arithmetic half. A counter-state panel must not put a dimension on the
    # board, because dimensions_aligned is what the emission floor reads and one
    # flow vote is worth 1.75 net emission points there, not 1.0.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fusion, directive = _directive(findings)
    assert fusion.dimensions_aligned == 0
    assert directive.dimensions_aligned == 0


# ── F1: the ruled win must survive the B1 fix ─────────────────────────────────


def test_quiet_delta_still_lets_the_trending_svi_leg_carry_the_directive():
    # THE CONTROL, and the reason this file exists in both directions. A BALANCED
    # delta leg is genuine silence: it raises no rev_count and sets no r3_raw. The
    # panel must still count, or the B1 fix has reverted F1 at the directive level
    # rather than at the fusion level where the unit tests would have caught it.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_UP")
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "LONG"
    assert fusion.dimensions_aligned == 1
    assert _r3_state(directive) == "ABSENT"
    assert directive.dimensions_aligned == 1


def test_choppy_svi_abstains_and_r6_holds_the_directive_at_balance():
    # The same control through the other leg, and the boundary that stops the
    # counter-state set from growing by habit: CHOPPY is not ABSORBING, so the delta
    # leg carries a counted COHERENT vote and R3 stays absent.
    #
    # The DIRECTIVE is still BALANCE/WAIT, and R6 is what makes it so: svi CHOPPY is
    # a WAIT-class rule (mech_directive.py:568, :630-632) and `wait_class` short
    # circuits `regime = "BALANCE"` at :645-646 WITHOUT calling `_select_regime` at
    # all. The R6 assertion below is therefore load-bearing, not decoration.
    #
    # Gate 2, A1-4: this test used to credit `_select_regime`'s SVI-state gate for
    # the BALANCE, which it cannot reach. That gate is real and is pinned on its own
    # by `test_a_delta_carried_vote_cannot_reach_a_continuation_regime`.
    findings = {
        "svi": _f("svi", "NEUTRAL", "CHOPPY"),
        "cumulative_delta": _f("cumulative_delta", "SHORT", "TRENDING"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "SHORT"
    assert fusion.dimensions_aligned == 1
    assert _r3_state(directive) == "ABSENT"
    assert "R6" in _rule_tags(directive)
    assert directive.regime == "BALANCE"
    assert directive.dimensions_aligned == 0


def test_a_delta_carried_vote_cannot_reach_a_continuation_regime():
    # Gate 2, A3-1. `_select_regime` requires the SVI STATE itself to be
    # TRENDING_*/DRIFT_* before any CONTINUATION_* (mech_directive.py:825, :832),
    # whatever the flow vote says, and deleting that requirement passed the whole
    # 5,799-test suite. It is what bounds F1's continuation route, so it is pinned
    # here.
    #
    # The panel routes AROUND R6 on purpose - svi NEUTRAL rather than CHOPPY - so no
    # WAIT-class rule fires and `_select_regime` is actually called. The trend agrees
    # with the flow, so there is no reversal candidacy either: BALANCE can only come
    # from the SVI-state gate.
    findings = {
        "svi": _f("svi", "NEUTRAL", "NEUTRAL"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_UP")
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "LONG"
    assert directive.rules_fired == []
    assert directive.regime == "BALANCE"


# ── A1-5: a lone flow leg must not unlock the reversal gate ───────────────────


def test_a_lone_flow_leg_cannot_suspend_r3_into_a_reversal():
    # THE GATE-2 BLOCKER. R3 has a THIRD source that is not a leg state at all -
    # `inputs.svi_pressure_price_divergence`, straight off ctx (mech_directive.py
    # :531-535) - so B1's counter-state set cannot see it by construction.
    #
    # F1 lets the svi leg carry a COHERENT vote beside a silent sibling. That makes
    # `dominant_side` directional, which satisfies `reversal_candidate` (:456-458),
    # which SUSPENDS R3 at :616. Pre-F1 this panel was a MECH_WAIT that emitted
    # nothing; measured at HEAD it reached REVERSAL_BOTTOM and emitted with net 3.25.
    #
    # The rev_count here comes from LIQUIDITY, which is not a flow leg, so no
    # addition to `_COUNTER_STATES` could have closed this.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
        "liquidity": _f("liquidity", "NEUTRAL", "ABSORPTION_WALL"),
    }
    fusion, directive = _directive(
        findings,
        trend_1h="TRENDING_DOWN",
        svi_pressure_price_divergence=True,
    )
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "LONG"
    assert _r3_state(directive) == "FIRED"
    assert directive.regime == "BALANCE"
    assert directive.conviction == "WAIT"


def test_a_lone_flow_leg_cannot_manufacture_a_reversal_regime():
    # The same gate with NO rule involved at all, which is why the fix cannot live
    # in R3. rev_count comes from liquidity alone, r3_raw is false, nothing fires,
    # and F1's lone-leg vote is the entire reason a direction exists. At HEAD this
    # produced REVERSAL_BOTTOM with an EMPTY rules_fired, so the audit trail
    # recorded nothing about why.
    findings = {
        "svi": _f("svi", "NEUTRAL", "NEUTRAL"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "UNREWARDED"),
        "liquidity": _f("liquidity", "NEUTRAL", "ABSORPTION_WALL"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "LONG"
    assert directive.regime == "BALANCE"


def test_two_agreeing_legs_still_suspend_r3_for_a_reversal():
    # THE CONTROL THAT BOUNDS THE FIX, and it is the same panel as the blocker with
    # the delta leg turned directional. Two agreeing legs were COHERENT before F1
    # too, so this reversal candidacy predates the change and must survive it. A fix
    # that also kills this one has repealed the reversal gate rather than closing
    # F1's route into it.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "NEUTRAL", "ABSORPTION_WALL"),
    }
    _, directive = _directive(
        findings,
        trend_1h="TRENDING_DOWN",
        svi_pressure_price_divergence=True,
    )
    assert _r3_state(directive) == "SUSPENDED"
    assert directive.regime == "REVERSAL_BOTTOM"


def test_a_lone_flow_leg_still_reverses_when_other_dimensions_carry_the_side():
    # The second bound, and the reason the guard is not simply "one flow leg is
    # never enough". Here the dominant side survives WITHOUT the flow vote - two
    # non-flow dimensions already point long - so pre-F1 this was a reversal
    # candidate with a flow vote of zero. F1 adds a point to a side that was already
    # dominant; it does not manufacture the side.
    findings = {
        "svi": _f("svi", "LONG", "DRIFT_LONG"),
        "cumulative_delta": _f("cumulative_delta", "NEUTRAL", "BALANCED"),
        "liquidity": _f("liquidity", "LONG", "ABSORPTION_WALL"),
        "large_trades": _f("large_trades", "LONG", "ONE_SIDED"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.long_dimensions_aligned == 3
    assert directive.regime == "REVERSAL_BOTTOM"


def test_two_agreeing_legs_still_count_when_one_is_absorbing():
    # The narrow edge of the B1 rule. An ABSORBING leg that CARRIES a direction and
    # agrees with its sibling is not contradicting anything, so the vote stands and
    # the exhaustion label rides along as quality. R3 still fires on the ABSORBING
    # state itself when the trend opposes, which is the correct division of labour:
    # fusion counts the agreement, R3 decides whether to act on it.
    findings = {
        "svi": _f("svi", "LONG", "ABSORBING"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
    }
    fusion, _ = _directive(findings)
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.flow_vote.vote == 1
    assert "EXHAUSTION(svi_absorbing)" in fusion.flow_vote.quality
    assert fusion.dimensions_aligned == 1
