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


# ── EMERGING advisory lean (Phase 5 / P3, decision 7+8) ───────────────────────
# A single leading directional leg (the other present legs NEUTRAL, or ABSENT), none
# opposing and NOT exhausted ⇒ agreement="EMERGING", direction set, vote=0 (advisory,
# non-counting) ONLY when the flag is on. For a leg beside a PRESENT-NEUTRAL sibling the
# flag-off fall-through is already INCONCLUSIVE (vote 0) so the flag only relabels; for a
# LONE directional leg (siblings ABSENT) the flag-off path is COHERENT (vote +1) and the
# flag DEMOTES it to the vote-0 lean — the one Decision-7 case where the flag moves the
# counted dimensions_aligned. Under the promoted architecture fuse_panel feeds the SOLE
# production bias path, so this is a LIVE change gated behind BOTH flags (see F1/DP3). The
# flag never touches INTERNAL_DISAGREE / WARMING nor genuine >=2-leg COHERENT agreement.


def _emerging_findings(**overrides):
    """SVI LONG leads; cumulative_delta present-NEUTRAL.

    present_signs = [+1, 0] ⇒ not all-agree (COHERENT ruled out), no opposing
    (INTERNAL_DISAGREE ruled out) ⇒ the terminal fall-through the EMERGING refinement
    targets. quality is NONE (SVI not ABSORBING) so it is unexhausted.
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
# vote-0 EMERGING lean — the ONE counting change — requires BOTH flags on. The
# present-NEUTRAL-sibling case (which never counted anyway) is relabelled to the
# advisory EMERGING by the render flag alone.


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
