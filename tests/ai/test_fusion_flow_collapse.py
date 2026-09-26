"""Phase 4 — fuse_flow_vote: the deterministic flow-duo collapse (FORK 1).

The flow duo (svi + cumulative_delta) collapses to ONE vote:
  * all flow legs LONG ⇒ vote=+1, COHERENT — counted exactly ONCE;
  * ANY disagreement among present legs ⇒ vote=0, INTERNAL_DISAGREE;
  * a warming (degraded) SVI ⇒ vote=0, WARMING (flow only past WARMING_UP).

Doctrine, and what each change actually moved: F1 and B1 in
tasks/standaside-fix-plan-2026-08-17.md, replayed over stored panels in
docs/standaside-f1-m2-replay-2026-08-17.md. M1 is D261; the UNREWARDED
membership ruling is D259; P3 decision 7 and go-live DP3 are
docs/archive/signal-pipeline-{anticipatory-sprint-plan,go-live-implementation-plan}.md.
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


def _defer(key, state, *, failure_class="no_call"):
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
        failure_class=failure_class,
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
    # Abstention is not agreement, and this survives F1: with every present healthy
    # leg abstaining there is no directional leg to carry the vote, so the panel is
    # INCONCLUSIVE rather than a coherent reading of "flat".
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
# One directional leg, none opposing and not exhausted: EMERGING, direction set,
# vote 0. Since M1 the two flags are one switch, so BOTH must be on to reach it.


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


# The flag-OFF baseline for this shape is
# test_healthy_flat_sibling_abstains_so_the_lone_directional_leg_counts in the F1
# section below, which asserts COHERENT where the old baseline asserted INCONCLUSIVE.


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
    # The sibling is genuinely ABSENT here, not present-NEUTRAL, which is the shape
    # trader_expert.md's "EMERGING flow lean" describes. This is the ONE case where
    # the flags move the shadow dimensions_aligned, a deliberate decision-7 tradeoff.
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
    # Decision 7's exhaustion filter: an ABSORBING SVI makes the lean late rather
    # than early, so EMERGING is suppressed to INCONCLUSIVE. Asserted with BOTH flags
    # on, the only setting that reaches the EMERGING branch for this shape since F1.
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


# ── go-live DP3: the lone-leg COUNTING split (emerging_counts_lone_leg) ───────
# The render flag alone never changes what is COUNTED. Demoting a lone directional
# leg to the vote-0 EMERGING lean is the one counting change, and it needs both.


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


# ── F1 (2026-08-17): a HEALTHY leg with nothing to say ABSTAINS ───────────────
# Operator doctrine ruling. A present leg reading NEUTRAL is treated exactly like an
# absent one, so COHERENT means one directional present leg and none opposing it.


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
    # The abstention must be symmetric with the ABSENT-sibling case at EVERY flag
    # setting, or F1 has merely moved the asymmetry. The two mirrors are
    # test_lone_leg_counts_when_count_flag_off and _demoted_when_both_flags_on.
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


# ── B1 (2026-08-17): a COUNTER-STATE leg is saying no, not saying nothing ─────
# DIVERGENT and svi ABSORBING publish NEUTRAL bias but a directive-visible STATE,
# so such a leg must not abstain, and a lone vote there suspends R3 (D258).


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
    # The other half of B1: a counter-state leg does not CARRY a lone vote either.
    # Unreachable on the mech path, where ABSORBING forces bias NEUTRAL, so this is
    # the LLM fallback, where a specialist can publish a direction and exhaustion.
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
    # The second control, and it pins a ruling rather than an accident: D259.
    # The LONE-leg shape is deliberate, because _counter_state_blocks cannot see
    # the set change on a two-agreeing-legs panel and such a test pins nothing.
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
    # Both flags on is the escape hatch, and there the answer must be the pre-F1
    # one: the lone leg was already demoted to the vote-0 lean, so the counted
    # ledger is unchanged. B1 must not silently re-rule that path.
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
    # M1 deleted the render-only configuration, Decision 8's A/B arm (D261). This
    # is the pin: a counter-state panel is the ONE shape that now falls past
    # COHERENT with exactly one directional leg, so a re-gate shows up only here.
    findings = {
        "svi": _finding("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _finding("cumulative_delta", "NEUTRAL", "DIVERGENT"),
    }
    fv = fuse_flow_vote(findings, emerging_enabled=True)
    assert fv.agreement == "INCONCLUSIVE"
    assert fv.vote == 0
    assert fv.direction == "NEUTRAL"


def test_stale_clock_reports_its_own_cause_and_a_warmup_still_says_warming(caplog):
    caplog.set_level("INFO", logger="booksmart.ai.specialists.fusion")
    delta = _finding("cumulative_delta", "LONG", "TRENDING")

    def _blind_lines():
        return [r for r in caplog.records if "panel.flow_blind_stale_clock" in r.getMessage()]

    warm = fuse_flow_vote(
        {"svi": _defer("svi", "NEUTRAL", failure_class="warmup"), "cumulative_delta": delta}
    )
    assert warm.agreement == "WARMING"
    assert _blind_lines() == [], "a warm-up logged the stale-clock line"

    stale = fuse_flow_vote(
        {"svi": _defer("svi", "NEUTRAL", failure_class="stale_clock"), "cumulative_delta": delta}
    )
    assert stale.agreement == "STALE_CLOCK"
    assert stale.vote == 0
    assert stale.direction == "NEUTRAL"
    assert len(_blind_lines()) == 1, (
        f"a stale clock should log panel.flow_blind_stale_clock once; got {len(_blind_lines())}"
    )
