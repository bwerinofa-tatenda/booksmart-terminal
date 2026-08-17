"""Phase 4 — fuse_flow_vote: the deterministic flow-duo collapse (FORK 1).

The flow duo (svi + cumulative_delta) collapses to ONE vote:
  * all flow legs LONG ⇒ vote=+1, COHERENT — counted exactly ONCE;
  * ANY disagreement among present legs ⇒ vote=0, INTERNAL_DISAGREE;
  * a warming (degraded) SVI ⇒ vote=0, WARMING (flow only past WARMING_UP).
"""

from __future__ import annotations

from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_flow_vote


def _finding(key, bias, state, *, trajectory="STABLE", degraded=False):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory=trajectory,
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def _defer(key, state):
    return Finding(
        specialist_key=key,
        bias="NEUTRAL",
        state=state,
        trajectory="STABLE",
        confidence=0.0,
        one_line="insufficient",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=True,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class="no_call",
        raw="",
    )


def test_all_long_flow_legs_collapse_to_single_plus_one_coherent():
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 1
    assert fv.agreement == "COHERENT"
    assert fv.direction == "LONG"


def test_all_short_flow_legs_collapse_to_minus_one_coherent():
    findings = {
        "svi": _finding("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == -1
    assert fv.agreement == "COHERENT"
    assert fv.direction == "SHORT"


def test_any_disagreement_zeroes_the_vote_internal_disagree():
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INTERNAL_DISAGREE"
    assert fv.direction == "NEUTRAL"


def test_all_present_legs_flat_is_inconclusive_with_no_flags():
    # LOAD-BEARING DOCTRINE, as it survives F1: abstention is not agreement. When
    # EVERY present healthy leg abstains there is no directional leg to carry the
    # vote, so the panel is INCONCLUSIVE rather than a coherent reading of "flat".
    # (This case used to be reached with one directional leg too; since F1 that shape
    # is COHERENT, and the all-flat panel is what still lands here flag-off. The
    # flag-on spelling is test_emerging_flag_on_all_neutral_present_stays_inconclusive.)
    findings = {
        "svi": _finding("svi", "NEUTRAL", "BALANCED"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.direction == "NEUTRAL"


def test_warming_svi_yields_zero_vote_warming():
    # Even with delta LONG, a degraded (warming) SVI ⇒ WARMING, 0.
    findings = {
        "svi": _defer("svi", "NEUTRAL"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "WARMING"
    assert fv.direction == "NEUTRAL"


def test_degraded_cvd_leg_zeroes_the_vote():
    # LONG SVI but a DEFER (degraded) cumulative_delta leg present: the panel
    # cannot claim coherent flow when a present leg has no usable reading. A
    # present-but-degraded leg is NOT an abstention ⇒ INCONCLUSIVE, vote 0.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _defer("cumulative_delta", "BALANCED"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INCONCLUSIVE"


def test_svi_absorbing_flags_exhaustion_quality_without_changing_vote():
    findings = {
        "svi": _finding("svi", "LONG", "ABSORBING"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 1
    assert "EXHAUSTION(svi_absorbing)" in fv.quality


# ── EMERGING advisory lean (Phase 5 / P3, decision 7) ─────────────────────────
# A single directional leg, none opposing and NOT exhausted ⇒ agreement="EMERGING",
# direction set, vote=0 (advisory, non-counting). Reachable ONLY with BOTH flags on.
#
# REWRITTEN 2026-08-17 (F1 + M1). This header used to say that for a leg beside a
# PRESENT-NEUTRAL sibling "the flag-off fall-through is already INCONCLUSIVE so the
# flag only relabels", and that the render flag alone did the relabelling. Both are
# now false. F1 made that shape COHERENT +1 with the flags off, and M1 deleted the
# render-only arm, so the render flag alone changes nothing at all and the two flags
# are one switch. What is unchanged: the switch never touches INTERNAL_DISAGREE,
# WARMING, or a genuine two-leg COHERENT agreement, and under the promoted
# architecture fuse_panel feeds the SOLE production bias path, so it is LIVE.


def _emerging_findings(**overrides):
    """SVI LONG leads; cumulative_delta present-NEUTRAL and genuinely quiet.

    present_signs = [+1, 0]. Since F1 the flat leg ABSTAINS, so ``non_zero`` is
    [+1] and this shape is COHERENT +1 with the flags off — it is no longer a
    fall-through. Reaching the EMERGING lean from here now requires BOTH flags,
    which route it past the COHERENT arm via ``lone_leading_leg``. quality is NONE
    (SVI not ABSORBING) so the lean is unexhausted, and BALANCED is not a
    counter-state, so B1 does not collapse it.
    """
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    findings.update(overrides)
    return findings


# NOTE: the flag-OFF baseline for this shape moved to
# test_healthy_flat_sibling_abstains_so_the_lone_directional_leg_counts (F1 section
# below), which asserts COHERENT where this section's old baseline asserted
# INCONCLUSIVE. Since F1 the demotion to the advisory lean needs BOTH flags, exactly
# as it always has for an ABSENT sibling.


def test_emerging_leading_leg_becomes_emerging_advisory_under_both_flags():
    fv = fuse_flow_vote(
        _emerging_findings(), emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert fv.agreement == "EMERGING"
    assert fv.direction == "LONG"
    assert fv.vote == 0  # advisory — NEVER counts


def test_emerging_short_direction_tracks_the_leading_leg_sign():
    findings = {
        "svi": _finding("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fv = fuse_flow_vote(
        findings, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert fv.agreement == "EMERGING"
    assert fv.direction == "SHORT"
    assert fv.vote == 0


def test_lone_directional_leg_sibling_absent_emerges_when_flag_on():
    # P3 / Decision 7: svi LONG with its one sibling flow leg (cumulative_delta)
    # genuinely ABSENT (no finding at all — NOT present-NEUTRAL). Flag OFF ⇒ "all present legs agree" is satisfied
    # vacuously by the lone leg ⇒ COHERENT, vote=+1 (the pre-P3 behaviour, preserved
    # byte-identically). Flag ON ⇒ this is the EARLIEST leading-leg lean per the
    # model-facing contract (trader_expert.md "### The EMERGING flow lean": one leg
    # directional while the others are still NEUTRAL *or absent*) ⇒ EMERGING, vote=0
    # (advisory, non-counting). This is the ONE case where the flag changes the shadow
    # dimensions_aligned (a deliberate Decision-7 tradeoff, called out here rather than
    # hidden in a test); fuse_panel feeds the sole production bias path, so this is a
    # LIVE change gated behind both flags.
    # go-live DP3: the lone-leg demotion now requires BOTH flags (emerging_enabled +
    # emerging_counts_lone_leg). The render flag alone leaves the lone leg COHERENT.
    findings = {"svi": _finding("svi", "LONG", "TRENDING_LONG")}
    off = fuse_flow_vote(dict(findings))
    on = fuse_flow_vote(
        dict(findings), emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert off.agreement == "COHERENT"
    assert off.vote == 1
    assert off.direction == "LONG"
    assert on.agreement == "EMERGING"
    assert on.vote == 0
    assert on.direction == "LONG"


def test_emerging_suppressed_when_svi_absorbing_exhaustion():
    # decision-7 exhaustion filter: an ABSORBING SVI flags exhaustion ⇒ the lean is
    # late, not early ⇒ EMERGING is suppressed back to INCONCLUSIVE. Asserted with
    # BOTH flags on, which since F1 is the only setting that reaches the EMERGING
    # branch for this shape; with the render flag alone the lone directional leg is
    # COHERENT and EXHAUSTION is a quality label that never changes a vote, which is
    # what it has always been for an ABSENT sibling
    # (test_lone_leg_counts_when_count_flag_off).
    findings = _emerging_findings(svi=_finding("svi", "LONG", "ABSORBING"))
    fv = fuse_flow_vote(
        findings, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert "EXHAUSTION(svi_absorbing)" in fv.quality
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_emerging_flag_on_all_neutral_present_stays_inconclusive():
    # Pure-NEUTRAL present legs (no leading leg) ⇒ non_zero is empty ⇒ NOT EMERGING;
    # stays INCONCLUSIVE with the flag on.
    findings = {
        "svi": _finding("svi", "NEUTRAL", "BALANCED"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_emerging_flag_leaves_coherent_unanimity_untouched():
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    off = fuse_flow_vote(findings)
    on = fuse_flow_vote(findings, emerging_enabled=True)
    assert off.agreement == on.agreement == "COHERENT"
    assert off.vote == on.vote == 1
    assert off.direction == on.direction == "LONG"


def test_emerging_flag_leaves_internal_disagree_untouched():
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
    }
    off = fuse_flow_vote(findings)
    on = fuse_flow_vote(findings, emerging_enabled=True)
    assert off.agreement == on.agreement == "INTERNAL_DISAGREE"
    assert off.vote == on.vote == 0


def test_emerging_flag_leaves_warming_svi_untouched():
    findings = {
        "svi": _defer("svi", "NEUTRAL"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    off = fuse_flow_vote(findings)
    on = fuse_flow_vote(findings, emerging_enabled=True)
    assert off.agreement == on.agreement == "WARMING"
    assert off.vote == on.vote == 0


def test_emerging_flag_does_not_resurrect_a_degraded_present_leg():
    # A present-but-degraded non-SVI leg short-circuits to INCONCLUSIVE BEFORE the
    # EMERGING branch (a degraded leg has no usable read) — the flag must not turn it
    # into a lean.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _defer("cumulative_delta", "BALANCED"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0


# ── go-live DP3: the lone-leg COUNTING split (emerging_counts_lone_leg) ────────
# The render flag (emerging_enabled) alone NEVER changes what is counted: a LONE
# present directional leg stays COHERENT (vote +/-1). Demoting that lone leg to the
# vote-0 EMERGING lean — the ONE counting change — requires BOTH flags on.
#
# The last sentence here used to read "the present-NEUTRAL-sibling case (which never
# counted anyway) is relabelled to the advisory EMERGING by the render flag alone".
# That is false twice over since 2026-08-17: F1 made that case COUNT with the flags
# off, and M1 deleted the render-only relabelling. It sat directly above the F1
# section that contradicts it, which is how a stale header does its damage here.


def test_lone_leg_counts_when_count_flag_off():
    # One directional svi leg, cumulative_delta ABSENT. Render flag on, count flag OFF ⇒
    # the lone leg is still counted COHERENT (nothing counted changed).
    findings = {"svi": _finding("svi", "LONG", "TRENDING_LONG")}
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "COHERENT"
    assert fv.vote == 1
    assert fv.direction == "LONG"


def test_lone_leg_demoted_when_both_flags_on():
    # Same findings, BOTH flags on ⇒ the lone leg is demoted to the vote-0 EMERGING
    # lean (the one counting change).
    findings = {"svi": _finding("svi", "LONG", "TRENDING_LONG")}
    fv = fuse_flow_vote(
        findings, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert fv.agreement == "EMERGING"
    assert fv.vote == 0
    assert fv.direction == "LONG"


def test_count_flag_alone_is_inert():
    # The count flag without the render flag is inert ⇒ lone leg stays COHERENT.
    findings = {"svi": _finding("svi", "LONG", "TRENDING_LONG")}
    fv = fuse_flow_vote(findings, emerging_counts_lone_leg=True)
    assert fv.agreement == "COHERENT"
    assert fv.vote == 1
    assert fv.direction == "LONG"


# NOTE: the present-NEUTRAL-sibling flag matrix moved to
# test_present_flat_sibling_matches_absent_sibling_under_both_flags (F1 section
# below), which asserts the same two flag settings plus the symmetry with the ABSENT
# sibling that F1 exists to establish.


# ── F1 (2026-08-17): a HEALTHY leg with nothing to say ABSTAINS ────────────────
# Doctrine change, ruled by the operator on 2026-08-17 after the stand-aside
# measurement: a healthy present leg reading NEUTRAL is treated EXACTLY like an
# absent leg everywhere in the flow vote. It declines to vote; it does not veto
# the sibling that did vote. COHERENT therefore means "at least one directional
# present leg, and no present leg opposing it".
#
# The asymmetry this removes: a lone directional leg whose sibling is ABSENT
# already counted COHERENT (test_lone_leg_counts_when_count_flag_off), while the
# SAME leg beside a present-but-flat sibling read INCONCLUSIVE. Nothing about the
# market differs between those two panels; only whether the quiet leg happened to
# report. Measured consequence of the old reading: 1 COHERENT panel in 411
# (0.24 %), rising to 40 (9.7 %) on replay under this doctrine.
#
# UNCHANGED by F1, and each has its own guard below or above: a degraded present
# leg still collapses the vote (it has no usable read, which is not the same as
# having nothing to say), opposing signs are still INTERNAL_DISAGREE, a degraded
# or warming SVI is still WARMING, an all-flat panel is still INCONCLUSIVE, and
# the both-flags-on EMERGING demotion still applies to any lone directional leg.


def test_healthy_flat_sibling_abstains_so_the_lone_directional_leg_counts():
    # svi LONG, cumulative_delta present and HEALTHY but flat. The flat leg has no
    # opinion, so the vote is the svi leg's ⇒ COHERENT +1, exactly as it already is
    # when the cumulative_delta leg is absent entirely.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "COHERENT"
    assert fv.vote == 1
    assert fv.direction == "LONG"


def test_abstention_holds_when_the_flat_leg_is_svi_and_delta_carries_direction():
    # The mirror case, and the one the old first-sign test could not express at all:
    # the FIRST flow leg (svi) is the flat one and cumulative_delta carries the
    # direction. Abstention is a property of the reading, not of which leg reported.
    findings = {
        "svi": _finding("svi", "NEUTRAL", "BALANCED"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "COHERENT"
    assert fv.vote == -1
    assert fv.direction == "SHORT"


def test_present_flat_sibling_matches_absent_sibling_under_both_flags():
    # The abstention must be symmetric with the ABSENT-sibling case at every flag
    # setting, or F1 has merely moved the asymmetry. Render flag alone ⇒ still
    # COHERENT and counted (mirrors test_lone_leg_counts_when_count_flag_off); BOTH
    # flags ⇒ demoted to the advisory EMERGING lean (mirrors
    # test_lone_leg_demoted_when_both_flags_on).
    findings = _emerging_findings()
    render_only = fuse_flow_vote(findings, emerging_enabled=True)
    both = fuse_flow_vote(
        findings, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert render_only.agreement == "COHERENT"
    assert render_only.vote == 1
    assert render_only.direction == "LONG"
    assert both.agreement == "EMERGING"
    assert both.vote == 0
    assert both.direction == "LONG"


# ── B1 (2026-08-17): a COUNTER-STATE leg is saying no, not saying nothing ──────
# Council blocker, ruled by the operator the same day F1 was ruled. F1 tested
# ``bias == "NEUTRAL"`` to decide who abstained, and that is the wrong test for
# two of the states the flow legs can publish:
#
#   cumulative_delta DIVERGENT -> bias NEUTRAL (mech_dimensions.py:419-420)
#   svi              ABSORBING -> bias NEUTRAL (mech_dimensions.py:170-178)
#
# Both classifiers wrote down that this NEUTRAL is not silence. The delta one
# says the cost of the choice is that "a present-NEUTRAL delta leg collapses the
# flow vote to INCONCLUSIVE - which is the honest reading of 'svi says trend,
# delta says the trend is not being paid'" (:393-396). The svi one says the
# non-directional members "are genuinely non-directional reads, not abstentions"
# (:234-236). F1 turned both into abstentions.
#
# The directive layer agrees with the classifiers and not with F1: each of these
# two states raises ``rev_count`` (mech_directive.py:437-440) and sets ``r3_raw``
# (:531-535). So letting the sibling carry the vote makes ``dominant_side``
# directional (mech_inputs.py:333), which satisfies ``reversal_candidate``
# (:456-458), which SUSPENDS R3 (:616-618) - the WAIT-class rule those states
# exist to fire. Measured end to end by the council: svi TRENDING_LONG + delta
# DIVERGENT with the 1h trend opposing went from BALANCE/WAIT to
# REVERSAL_BOTTOM/LONG/WEAK/LOW.
#
# The rule: a present healthy leg abstains only when its STATE is genuinely
# quiet. A counter-state leg neither abstains NOR carries a lone vote.
#
# The boundary matters as much as the rule. CHOPPY and NEUTRAL on svi, and
# BALANCED and UNREWARDED on cumulative_delta, are still abstentions: the
# directive layer reads none of them as evidence, so they are silence and F1
# stays correct for them. test_svi_choppy_sibling_still_abstains and
# test_unrewarded_delta_is_not_a_counter_state are those controls, and they are
# the tests that stop this fix from quietly reverting F1.


def test_divergent_delta_sibling_collapses_the_vote():
    # THE BLOCKER. Delta has diverged, svi is trending. The delta leg is not
    # quiet, it is contradicting the svi leg on the one question the flow duo
    # answers: is the trend being paid?
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_absorbing_svi_sibling_collapses_the_vote():
    # The mirror through the other leg. svi ABSORBING publishes bias NEUTRAL, and
    # absorption is the reversal-risk read, not an absence of opinion.
    findings = {
        "svi": _finding("svi", "NEUTRAL", "ABSORBING"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_exhausted_lone_leg_does_not_carry_a_vote():
    # The other half of the same rule: a counter-state leg does not CARRY a lone
    # vote either. Unreachable on the mech path, where ABSORBING forces bias
    # NEUTRAL, so this is the LLM fallback path where a specialist can publish a
    # direction and an exhausted state together.
    findings = {"svi": _finding("svi", "LONG", "ABSORBING")}
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert "EXHAUSTION" in fv.quality


def test_svi_choppy_sibling_still_abstains():
    # THE CONTROL. CHOPPY is a genuinely quiet read: it raises no rev_count and
    # sets no r3_raw, so nothing downstream treats it as a statement. It must
    # keep abstaining, or this fix has reverted F1 rather than corrected it.
    findings = {
        "svi": _finding("svi", "NEUTRAL", "CHOPPY"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "COHERENT"
    assert fv.vote == 1
    assert fv.direction == "LONG"


def test_unrewarded_delta_is_not_a_counter_state():
    # THE SECOND CONTROL, and it pins a ruling rather than an accident. Gate 2
    # A1-6 argued cumulative_delta UNREWARDED belongs in _COUNTER_STATES beside
    # DIVERGENT, on the grounds that both describe a trend the tape is not
    # paying for.
    #
    # Ruled OUT, on the classifier's own documented semantics
    # (mech_dimensions.py:283-285): UNREWARDED is the majority outcome when more
    # timeframes read UNREWARDED than REWARDED, and a TIE resolves to it as "the
    # weaker claim - aggressors right, price hasn't paid YET". The signs MATCH
    # and the reward is merely below floor. That is weak-but-aligned, not the
    # contradiction DIVERGENT reports, and it carries the majority delta sign as
    # its bias (:383-384) rather than collapsing to NEUTRAL the way DIVERGENT
    # does. It also fails the membership criterion on both halves: it raises no
    # rev_count and sets no r3_raw.
    #
    # The assertion is on the LONE-leg shape deliberately. _counter_state_blocks
    # only fires when the counter-state leg publishes bias 0 or is the ONLY
    # directional leg, so a two-agreeing-legs panel stays COHERENT whether or not
    # UNREWARDED is in the set - it cannot see the change and would pin nothing.
    # An UNREWARDED delta carrying the vote beside a genuinely silent svi is the
    # case the membership question decides, and adding UNREWARDED to the set
    # turns this INCONCLUSIVE.
    findings = {
        "svi": _finding("svi", "NEUTRAL", "NEUTRAL"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "UNREWARDED"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.agreement == "COHERENT"
    assert fv.vote == 1
    assert fv.direction == "LONG"

    # And the sibling-agreement shape, stated as the boundary rather than as the
    # pin: two legs pointing the same way is a coherent read either way.
    both = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "UNREWARDED"),
    }
    assert fuse_flow_vote(both).agreement == "COHERENT"


def test_counter_state_collapse_matches_pre_f1_under_both_flags():
    # Both flags on is the escape hatch, and there the answer must be what it was
    # before F1: the lone directional leg was already demoted to the advisory
    # vote-0 EMERGING lean, so the counted ledger is unchanged and dominant_side
    # stays NONE. The counter-state rule must not silently re-rule that path.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fv = fuse_flow_vote(
        findings, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    assert fv.agreement == "EMERGING"
    assert fv.vote == 0


def test_render_only_flag_reaches_no_emerging_branch_at_all():
    # M1 (council major, ruled 2026-08-17): the render flag ALONE is no longer a
    # third configuration. It used to gate the EMERGING branch by itself, which
    # meant "label the lean but do not count it" - Decision 8's A/B arm. F1 made
    # that arm emit nothing for a lone leg (COHERENT claims it first), it was never
    # enabled in production, and the question it existed to answer was ruled
    # directly, so it is deleted rather than left reading live.
    #
    # This is the pin, and without it the deletion is invisible: a counter-state
    # panel is the ONE shape that now falls past COHERENT carrying exactly one
    # directional leg, so re-gating the branch on emerging_enabled would quietly
    # resurrect the arm HERE and nowhere else in the file.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"
