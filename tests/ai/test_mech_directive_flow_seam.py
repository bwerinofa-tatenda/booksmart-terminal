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
    """FIRED / SUSPENDED / ABSENT for R3, read off rules_fired."""
    for entry in directive.rules_fired:
        if entry.split()[0].rstrip(":,") != _R3:
            continue
        return "SUSPENDED" if "suspended" in entry.lower() else "FIRED"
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


def test_choppy_svi_abstains_but_cannot_reach_a_continuation_regime():
    # The same control through the other leg, and the boundary that stops the
    # counter-state set from growing by habit: CHOPPY is not ABSORBING, so the delta
    # leg carries a counted COHERENT vote and R3 stays absent.
    #
    # But the DIRECTIVE is still BALANCE/WAIT, and that is not a bug - it is a second
    # gate nothing else in the tree pins. `_select_regime` requires the SVI state
    # itself to be TRENDING_*/DRIFT_* before any CONTINUATION_* (mech_directive.py
    # :822-835), independently of what the flow vote says. So a COHERENT vote carried
    # by the DELTA leg alone can never become a continuation, and BALANCE reports
    # dimensions_aligned 0 even though fusion counted 1.
    #
    # This materially bounds F1: of the panels F1 newly makes COHERENT, only the ones
    # where SVI is the directional leg can reach a directional regime at all.
    findings = {
        "svi": _f("svi", "NEUTRAL", "CHOPPY"),
        "cumulative_delta": _f("cumulative_delta", "SHORT", "TRENDING"),
    }
    fusion, directive = _directive(findings, trend_1h="TRENDING_DOWN")
    assert fusion.flow_vote.agreement == "COHERENT"
    assert fusion.dominant_side == "SHORT"
    assert fusion.dimensions_aligned == 1
    assert _r3_state(directive) == "ABSENT"
    assert directive.regime == "BALANCE"
    assert directive.dimensions_aligned == 0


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
