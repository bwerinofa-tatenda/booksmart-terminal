"""Phase 4 — fuse_flow_vote: the deterministic flow-trio collapse (FORK 1).

The flow trio (svi + cumulative_delta + buysell_program) collapses to ONE vote:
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
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 1
    assert fv.agreement == "COHERENT"
    assert fv.direction == "LONG"


def test_all_short_flow_legs_collapse_to_minus_one_coherent():
    findings = {
        "svi": _finding("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
        "buysell_program": _finding("buysell_program", "SHORT", "SELL_PROGRAM"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == -1
    assert fv.agreement == "COHERENT"
    assert fv.direction == "SHORT"


def test_any_disagreement_zeroes_the_vote_internal_disagree():
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INTERNAL_DISAGREE"
    assert fv.direction == "NEUTRAL"


def test_neutral_present_leg_is_inconclusive_not_active_disagreement():
    # LOAD-BEARING DOCTRINE: a NEUTRAL finding from a non-degraded (present) leg is
    # NOT an abstention — it declines the directional stance the other legs took, so
    # "all present legs must agree" fails ⇒ vote collapses to 0, INTERNAL_DISAGREE.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _finding("buysell_program", "NEUTRAL", "NEUTRAL"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INCONCLUSIVE"


def test_absent_program_leg_does_not_break_coherence():
    # An ABSENT leg (no finding for buysell_program at all) is not present, so the
    # two present directional legs still agree ⇒ vote stands. Absence ≠ NEUTRAL.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 1
    assert fv.agreement == "COHERENT"


def test_warming_svi_yields_zero_vote_warming():
    # Even with delta + program both LONG, a degraded (warming) SVI ⇒ WARMING, 0.
    findings = {
        "svi": _defer("svi", "NEUTRAL"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "WARMING"
    assert fv.direction == "NEUTRAL"


def test_degraded_cvd_leg_zeroes_the_vote():
    # LONG SVI + LONG program but a DEFER (degraded) cumulative_delta leg present:
    # the panel cannot claim coherent flow when a present leg has no usable reading.
    # A present-but-degraded leg is NOT an abstention ⇒ INTERNAL_DISAGREE, vote 0.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _defer("cumulative_delta", "BALANCED"),
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INCONCLUSIVE"


def test_degraded_program_leg_zeroes_the_vote():
    # Same invariant for a degraded buysell_program leg.
    findings = {
        "svi": _finding("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _finding("cumulative_delta", "SHORT", "TRENDING"),
        "buysell_program": _defer("buysell_program", "NEUTRAL"),
    }
    fv = fuse_flow_vote(findings)
    assert fv.vote == 0
    assert fv.agreement == "INCONCLUSIVE"


def test_svi_absorbing_flags_exhaustion_quality_without_changing_vote():
    findings = {
        "svi": _finding("svi", "LONG", "ABSORBING"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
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
    """SVI LONG leads; cumulative_delta present-NEUTRAL; buysell_program absent.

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


def test_emerging_flag_off_leading_leg_stays_inconclusive():
    # The default (flag off) reproduces today's behaviour EXACTLY: one leading leg +
    # one NEUTRAL leg ⇒ INCONCLUSIVE, vote 0, NEUTRAL direction (no EMERGING leakage).
    fv = fuse_flow_vote(_emerging_findings())
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_emerging_flag_on_leading_leg_becomes_emerging_advisory():
    fv = fuse_flow_vote(_emerging_findings(), emerging_enabled=True)
    assert fv.agreement == "EMERGING"
    assert fv.direction == "LONG"
    assert fv.vote == 0  # advisory — NEVER counts


def test_emerging_short_direction_tracks_the_leading_leg_sign():
    findings = {
        "svi": _finding("svi", "SHORT", "TRENDING_SHORT"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "BALANCED"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "EMERGING"
    assert fv.direction == "SHORT"
    assert fv.vote == 0


def test_emerging_absent_third_leg_still_leans():
    # A genuinely ABSENT third leg (buysell_program has no finding) does not block the
    # lean: svi LONG + cvd NEUTRAL present is still ≥1 directional + ≥1 NEUTRAL, none
    # opposing ⇒ EMERGING LONG when the flag is on.
    fv = fuse_flow_vote(_emerging_findings(), emerging_enabled=True)
    assert fv.agreement == "EMERGING"
    assert fv.direction == "LONG"


def test_lone_directional_leg_both_siblings_absent_emerges_when_flag_on():
    # P3 / Decision 7: svi LONG with BOTH sibling flow legs genuinely ABSENT (no finding
    # at all — NOT present-NEUTRAL). Flag OFF ⇒ "all present legs agree" is satisfied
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


def test_emerging_two_same_direction_present_legs_is_not_emerging():
    # [+1, +1, 0]: TWO same-direction present legs (svi + cvd both LONG) plus one present
    # NEUTRAL leg is a PARTIAL 2-of-3 agreement — neither coherence (the NEUTRAL leg
    # declines) nor the EARLIEST single-leg lean. The model-facing contract
    # (trader_expert.md "### The EMERGING flow lean") defines EMERGING as EXACTLY ONE leg
    # carrying direction while the others are NEUTRAL/absent, so the branch requires
    # len(non_zero) == 1 and this falls through to INCONCLUSIVE even flag-on — a
    # multi-leg lean must NEVER surface as an EMERGING advisory the model could act on.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _finding("buysell_program", "NEUTRAL", "NEUTRAL"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement != "EMERGING"
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_emerging_suppressed_when_svi_absorbing_exhaustion():
    # decision-7 exhaustion filter: an ABSORBING SVI flags exhaustion ⇒ the lean is
    # late, not early ⇒ EMERGING is suppressed back to INCONCLUSIVE even flag-on.
    findings = _emerging_findings(svi=_finding("svi", "LONG", "ABSORBING"))
    fv = fuse_flow_vote(findings, emerging_enabled=True)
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
        "buysell_program": _finding("buysell_program", "LONG", "BUY_PROGRAM"),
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
    # One directional svi leg, cvd/program ABSENT. Render flag on, count flag OFF ⇒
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


def test_present_neutral_sibling_renders_emerging_under_render_flag():
    # Directional svi + PRESENT-NEUTRAL cvd. Render flag alone ⇒ EMERGING vote 0 (this
    # case never counted: flag-off is INCONCLUSIVE vote 0 — no counting difference).
    findings = _emerging_findings()
    off = fuse_flow_vote(findings)
    on = fuse_flow_vote(findings, emerging_enabled=True)
    assert off.agreement == "INCONCLUSIVE"
    assert off.vote == 0
    assert on.agreement == "EMERGING"
    assert on.vote == 0
    assert on.direction == "LONG"
