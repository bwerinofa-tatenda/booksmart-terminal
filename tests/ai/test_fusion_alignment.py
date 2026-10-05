"""Phase 4 — fuse_panel alignment math + the shared-level observable (FORK 1).

A4 (2026-08-12) removed volume_profile from the counted set, so the file's
subject moved with it. What the shared level still does, and no longer does:

  * ``fuse_shared_level`` still returns 1.5 for a co-located non-degraded pair
    and 1.0 otherwise. It is persisted and rendered as an OBSERVABLE;
  * it no longer weights any dimension and never folds liquidity's own vote.
    VP is absent from ``dim_votes`` and from the rendered ledger entirely;
  * a DEFER/degraded finding contributes 0 (excluded from the score);
  * the render emits a single <flow_vote>, a <flow_detail> "do not re-count" label,
    votable <dim/> rows, the code-derived counts, and the collinearity legend
    verbatim over FOUR dimensions.
"""

from __future__ import annotations

import time

import pytest

from booksmart.ai.specialists.contract import Finding, parse_finding
from booksmart.ai.specialists.fusion import fuse_panel, fuse_shared_level, render_panel_block
from booksmart.ai.specialists.runtime import SpecialistPanel


def _f(key, bias, state, *, primary_level=None, degraded=False):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=primary_level,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None if not degraded else "no_call",
        raw="",
    )


def _panel(findings):
    return SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c1")


def _all_long(**overrides):
    base = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0),
        "options": _f("options", "LONG", "CONTINUATION"),
        "large_trades": _f("large_trades", "LONG", "CONTINUATION"),
        "volume_profile": _f("volume_profile", "LONG", "CONTINUATION", primary_level=2350.5),
    }
    base.update(overrides)
    return base


def test_shared_level_weight_15_when_colocated():
    vp = _f("volume_profile", "LONG", "CONTINUATION", primary_level=2350.5)
    liq = _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0)
    assert fuse_shared_level(vp, liq) == 1.5


def test_shared_level_weight_10_when_apart():
    vp = _f("volume_profile", "LONG", "CONTINUATION", primary_level=2360.0)
    liq = _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0)
    assert fuse_shared_level(vp, liq) == 1.0


def test_shared_level_weight_10_when_level_missing_or_degraded():
    vp = _f("volume_profile", "LONG", "CONTINUATION", primary_level=None)
    liq = _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0)
    assert fuse_shared_level(vp, liq) == 1.0
    vp2 = _f("volume_profile", "LONG", "CONTINUATION", primary_level=2350.0, degraded=True)
    assert fuse_shared_level(vp2, liq) == 1.0


def test_shared_level_weight_10_when_colocated_but_opposite_direction():
    # SAME level (within $2) but OPPOSITE bias: VP SHORT into a level the book is
    # defending LONG is a CONFLICT, not confluence — no 1.5 bonus.
    vp = _f("volume_profile", "SHORT", "REVERSAL", primary_level=2350.5)
    liq = _f("liquidity", "LONG", "CONTINUATION", primary_level=2350.0)
    assert fuse_shared_level(vp, liq) == 1.0


def test_colocation_is_observable_only_and_never_reaches_the_score():
    # The co-located pair still REPORTS 1.5, and the score is unmoved by it:
    # flow(1) + liquidity(1) + options(1) + large_trades(1) = 4.0 either way.
    # This is the pair of assertions A4 turned from contradictory into compatible.
    fusion = fuse_panel(_panel(_all_long()))
    assert fusion.shared_level_weight == 1.5
    assert fusion.alignment_score == 4.0
    assert fusion.flow_vote.vote == 1


def test_volume_profile_apart_is_also_not_counted():
    # VP far from liquidity ⇒ NOT co-located ⇒ shared weight 1.0. The counted set
    # is the same four dimensions as the co-located case, so the score is the same
    # 4.0: VP adds no fifth dimension from either distance.
    findings = _all_long(
        volume_profile=_f("volume_profile", "LONG", "CONTINUATION", primary_level=2400.0)
    )
    fusion = fuse_panel(_panel(findings))
    assert fusion.shared_level_weight == 1.0
    assert "VOLUME-PROFILE" not in fusion.dim_votes
    assert fusion.alignment_score == 4.0
    assert fusion.dimensions_aligned == 4


def test_a_stray_volume_profile_finding_reports_no_shared_level():
    fusion = fuse_panel(_panel(_all_long()))
    assert fusion.shared_level_weight == 1.0, (
        f"shared_level_weight was {fusion.shared_level_weight}, expected 1.0: the "
        "volume_profile specialist is removed, so the co-located pair "
        "(volume_profile at 2350.5, liquidity at 2350.0) must not raise the weight"
    )


def test_volume_profile_is_not_a_counted_dimension():
    """A4: volume_profile leaves the counted set, and liquidity keeps its own vote.

    Deliberately built on a NON-degraded, co-located VP. Production VP is always
    degraded, and on a degraded panel removal and always-DEFER are identical
    (measured 4.0 / 4 dims either way), so a degraded-VP test would pin nothing.
    This shape is the only one that separates all three outcomes:

      * VP still counted           -> "VOLUME-PROFILE" present, score 4.5
      * partial removal (key only) -> score 3.0, liquidity folded to 0.0
      * complete removal           -> score 4.0, liquidity at its own 1.0

    ``dimensions_aligned`` cannot discriminate here, because floor(4.5) and
    floor(4.0) are both 4, which is why the assertions are on the score and on
    the per-dimension weight instead.
    """
    fusion = fuse_panel(_panel(_all_long()))
    assert "VOLUME-PROFILE" not in fusion.dim_votes
    assert fusion.alignment_score == 4.0
    assert fusion.dim_votes["BOOK-LIQUIDITY"].weight == 1.0


def test_degraded_dimension_contributes_zero():
    # Degrade options ⇒ it drops out of the tally.
    findings = _all_long(
        options=_f("options", "NEUTRAL", "BALANCE", degraded=True),
    )
    fusion = fuse_panel(_panel(findings))
    # flow(1) + liquidity(1) + large_trades(1) = 3.0, options excluded. One of the
    # four counted dimensions is gone, so this must be 3.0 and not the 4.0 of a
    # whole panel.
    assert fusion.alignment_score == 3.0
    assert fusion.dimensions_aligned == 3
    assert fusion.dim_votes["OPTIONS/GAMMA"].vote == 0
    assert fusion.dim_votes["OPTIONS/GAMMA"].present is False


def test_opposing_dims_count_only_the_dominant_side():
    # 2 LONG / 2 SHORT counted dims: alignment_score is the DOMINANT side, NOT the
    # sum. Both sides tally 2.0 ⇒ score 2.0, dims 2 (never 4).
    #
    # Flow carries one of the LONG votes because A4 left only three non-flow
    # dimensions, and an even split needs four. Before A4 this panel made its tie
    # out of liquidity/options against large_trades/volume_profile with flow
    # degraded out; volume_profile no longer votes, so the tie has to come from
    # somewhere that still does.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=2400.0),
        "options": _f("options", "SHORT", "REVERSAL"),
        "large_trades": _f("large_trades", "SHORT", "CONTINUATION"),
    }
    fusion = fuse_panel(_panel(findings))
    assert fusion.alignment_score == 2.0
    assert fusion.dimensions_aligned == 2
    assert fusion.dominant_side == "TIE"
    assert fusion.dimensions_for_bias("LONG") == 0
    assert fusion.dimensions_for_bias("SHORT") == 0


def test_dominant_long_side_wins_when_unbalanced():
    # 3 LONG (flow + liquidity + options) vs 1 SHORT (large_trades): dominant LONG
    # side = flow(1) + liquidity(1) + options(1) = 3.0; SHORT = 1.0 ⇒ score 3.0.
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=2400.0),
        "options": _f("options", "LONG", "CONTINUATION"),
        "large_trades": _f("large_trades", "SHORT", "CONTINUATION"),
    }
    fusion = fuse_panel(_panel(findings))
    assert fusion.alignment_score == 3.0
    assert fusion.dimensions_aligned == 3


def test_side_specific_counts_follow_emitted_bias_not_dominant_side():
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "SHORT", "REVERSAL", primary_level=2400.0),
        "options": _f("options", "SHORT", "REVERSAL"),
        "large_trades": _f("large_trades", "SHORT", "REVERSAL"),
    }
    fusion = fuse_panel(_panel(findings))
    assert fusion.alignment_score == 3.0
    assert fusion.dimensions_aligned == 3
    assert fusion.long_alignment_score == 1.0
    assert fusion.short_alignment_score == 3.0
    assert fusion.long_dimensions_aligned == 1
    assert fusion.short_dimensions_aligned == 3
    assert fusion.dimensions_for_bias("LONG") == 1
    assert fusion.dimensions_for_bias("SHORT") == 3
    assert fusion.dimensions_for_bias("NEUTRAL") == 0
    assert fusion.dominant_side == "SHORT"


def test_flow_counted_once_not_thrice():
    # Two LONG flow legs contribute exactly 1.0 to alignment_score (collapsed).
    only_flow = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
    }
    fusion = fuse_panel(_panel(only_flow))
    assert fusion.alignment_score == 1.0
    assert fusion.dimensions_aligned == 1


def test_render_panel_block_single_flow_vote_and_legend():
    fusion = fuse_panel(_panel(_all_long()))
    block = render_panel_block(fusion, _panel(_all_long()))
    # Exactly one <flow_vote element.
    assert block.count("<flow_vote ") == 1
    # The flow_detail "do not re-count" label is present.
    assert "ONE vote — ALREADY collapsed; do not re-count" in block
    # Dim rows carry vote_weight; the legend is verbatim.
    assert "vote_weight=" in block
    assert "FLOW (collinear -> ONE vote): delta + svi" in block
    assert 'dominant_dimensions_aligned="4"' in block
    assert 'dominant_alignment_score="4.0"' in block
    assert 'long_dimensions_aligned="4"' in block
    assert 'short_dimensions_aligned="0"' in block
    assert 'dominant_side="LONG"' in block


def test_rendered_ledger_has_no_volume_profile_row_and_never_folds_liquidity():
    """The RENDERED ledger is what the brain reads, so A4 has to land here too.

    Removing volume_profile from ``_DIM_OF_KEY`` alone would satisfy every
    alignment_score assertion in this file while the render still advertised a VP
    row at 1.5 and a liquidity row folded to 0.0 — the model would keep counting a
    dimension the code no longer counts, which is the exact divergence A4 exists to
    close. These assertions are on the rendered text for that reason.
    """
    import re

    panel = _panel(_all_long())
    fusion = fuse_panel(panel)
    assert fusion.shared_level_weight == 1.5  # still computed, still persisted
    block = render_panel_block(fusion, panel)

    # Parse the rendered vote_weight off each votable dim row.
    weights = {
        m.group(1): float(m.group(2))
        for m in re.finditer(r'<dim name="[^"]+" key="([^"]+)"[^>]*vote_weight="([\d.]+)"', block)
    }
    assert "volume_profile" not in weights
    assert weights["liquidity"] == 1.0  # its own vote, never folded away
    assert "folded_into=" not in block
    assert set(weights) == {"liquidity", "options", "large_trades", "candles"}
    assert sum(weights.values()) == 4.0  # plus the separate flow vote = 5.0


def _emission(key, bias, state, *, primary_level, role):
    """A realistic specialist emission in the SHIPPED contract layout.

    Mirrors what a model actually emits: a reasoning preamble, the SPECIALIST label,
    the === READ === block with PRIMARY_LEVEL / PRIMARY_LEVEL_ROLE between CONFIDENCE
    and ONE_LINE, then the === REPORT === body.
    """
    return (
        "Reasoning narrative before the contract.\n"
        f"SPECIALIST: {key}\n"
        "=== READ ===\n"
        f"CURRENT_BIAS: {bias}\n"
        f"STATE: {state}\n"
        "TRAJECTORY: STRENGTHENING\n"
        "CONFIDENCE: 0.71\n"
        f"PRIMARY_LEVEL: {primary_level}\n"
        f"PRIMARY_LEVEL_ROLE: {role}\n"
        "ONE_LINE: holding the shared shelf.\n"
        "=== REPORT ===\n"
        "Body sentence one. Sentence two.\n"
    )


def test_realistic_text_parses_then_fuses_end_to_end():
    """realistic liq + VP TEXT → parse_finding → fuse_panel, through the real parser.

    The other tests either parse text OR hand-build Findings; this one closes the
    gap by threading the ACTUAL parser output into fusion. Two realistic co-located
    LONG emissions (liquidity + volume_profile, PRIMARY_LEVEL within $2) must report
    shared_level_weight 1.5 and still score exactly 1.0: liquidity's own vote, with
    the VP emission parsed, co-located, and counted nowhere.
    """
    liq = parse_finding(
        "liquidity",
        _emission("liquidity", "LONG", "CONTINUATION", primary_level=2350.0, role="SUPPORT"),
    )
    vp = parse_finding(
        "volume_profile",
        _emission("volume_profile", "LONG", "CONTINUATION", primary_level=2350.5, role="SUPPORT"),
    )
    # The parser actually extracted the levels (the co-location precondition).
    assert liq is not None and vp is not None
    assert liq.primary_level == pytest.approx(2350.0)
    assert vp.primary_level == pytest.approx(2350.5)

    # End-to-end through fusion: of the two parsed findings only liquidity is a
    # counted dimension (no flow, no options/large_trades) ⇒ score exactly 1.0.
    fusion = fuse_panel(_panel({"liquidity": liq, "volume_profile": vp}))
    assert fusion.shared_level_weight == 1.5
    assert "VOLUME-PROFILE" not in fusion.dim_votes
    assert fusion.alignment_score == 1.0
    assert fusion.dimensions_aligned == 1


def test_legend_is_five_dimensions_absorption_and_volume_profile_folded_out():
    # The fused ledger has FIVE votable dimensions. Two things are named in the
    # legend without being votable rows: absorption-at-levels (folded into
    # BOOK-LIQUIDITY) and, since A4, Volume Profile (context, never a vote). The
    # prompts must not instruct the brain to count either of them.
    fusion = fuse_panel(_panel(_all_long()))
    block = render_panel_block(fusion, _panel(_all_long()))
    # No standalone numbered ABSORPTION-AT-LEVEL dimension row in the legend.
    assert "ABSORPTION-AT-LEVEL:" not in block
    assert "3. ABSORPTION" not in block
    # BOOK-LIQUIDITY explicitly carries the absorption sub-stream.
    assert "BOOK-LIQUIDITY (incl. absorption-at-levels sub-stream)" in block
    # Volume Profile is named as context and carries no number of its own.
    assert "Volume Profile is NOT a votable dimension" in block
    assert "5. VOLUME-PROFILE" not in block
    # Exactly the 5 numbered dimensions (1..5), not 6.
    for n in (1, 2, 3, 4, 5):
        assert f"{n}. " in block
    assert "6. " not in block
    # The code-owned ledger likewise has neither dimension.
    assert "ABSORPTION-AT-LEVEL" not in fusion.dim_votes
    assert "VOLUME-PROFILE" not in fusion.dim_votes


# ── EMERGING advisory (Phase 5 / P3): vote=0 ⇒ the counted ledger is untouched; the
# render carries advisory="true"; every non-EMERGING panel renders byte-identically ──


def _emerging_flow_findings(**overrides):
    """A panel whose flow duo is a single leading-leg lean — svi LONG with the other
    flow leg (cumulative_delta) NEUTRAL — while every non-flow dim
    stays LONG. present_signs = [+1, 0] ⇒ EXACTLY ONE non-zero leg, the earliest lean
    per the model-facing contract. Since F1 the abstaining sibling lets that leg
    COUNT, so flow ⇒ COHERENT LONG (no flags) or the vote-0 EMERGING lean (BOTH
    flags), which is the same matrix an ABSENT sibling has always had."""
    base = _all_long(
        cumulative_delta=_f("cumulative_delta", "NEUTRAL", "BALANCED"),
    )
    base.update(overrides)
    return base


def test_both_flags_demote_the_lone_leg_and_drop_one_counted_dimension():
    # RENAMED 2026-08-17 (council m5). It was called
    # test_emerging_does_not_move_dimensions_aligned, which is now a false invariant:
    # the body asserts 3 against 4, so on this panel the flags DO move
    # dimensions_aligned. That was always the point of the demotion flag; only the
    # name said otherwise, and a name is what a later reader greps for.
    panel = _panel(_emerging_flow_findings())
    counted = fuse_panel(panel)
    advisory = fuse_panel(
        panel, emerging_enabled=True, emerging_counts_lone_leg=True
    )
    # Since F1 the lone directional leg COUNTS when its healthy sibling abstains;
    # both flags demote that same panel to the advisory lean, which NEVER counts.
    assert counted.flow_vote.agreement == "COHERENT"
    assert counted.flow_vote.vote == 1
    assert advisory.flow_vote.agreement == "EMERGING"
    assert advisory.flow_vote.direction == "LONG"
    assert advisory.flow_vote.vote == 0
    # Concretely: liquidity(1) + options(1) + large_trades(1) = 3.0. The counted flow
    # vote adds exactly one more; the advisory lean adds none. That gap IS the
    # counting change the demotion flag exists to gate.
    assert advisory.dimensions_aligned == 3
    assert counted.dimensions_aligned == 4
    assert advisory.long_alignment_score == 3.0
    assert counted.long_alignment_score == 4.0
    assert advisory.short_alignment_score == counted.short_alignment_score == 0.0


def test_render_marks_emerging_advisory_only_when_emerging():
    findings = _emerging_flow_findings()
    # No flags ⇒ COHERENT ⇒ NO advisory attribute.
    off_block = render_panel_block(fuse_panel(_panel(findings)), _panel(findings))
    assert off_block.count("<flow_vote ") == 1
    assert "advisory=" not in off_block
    assert 'agreement="COHERENT"' in off_block

    # Both flags ⇒ EMERGING ⇒ advisory="true", direction carried, vote still "+0".
    on_block = render_panel_block(
        fuse_panel(
            _panel(findings), emerging_enabled=True, emerging_counts_lone_leg=True
        ),
        _panel(findings),
    )
    assert on_block.count("<flow_vote ") == 1
    assert 'advisory="true"' in on_block
    assert 'agreement="EMERGING"' in on_block
    assert 'direction="LONG"' in on_block
    assert 'vote="+0"' in on_block


def test_coherent_panel_render_unchanged_by_emerging_flag():
    # A non-EMERGING (COHERENT) panel renders BYTE-IDENTICALLY whether the flag is on
    # or off — the advisory attribute is EMERGING-only. Same panel object so panel_id
    # is constant across the two renders (a fresh _panel would mint a new UUID).
    panel = _panel(_all_long())
    off_block = render_panel_block(fuse_panel(panel), panel)
    on_block = render_panel_block(fuse_panel(panel, emerging_enabled=True), panel)
    assert off_block == on_block
    assert "advisory=" not in on_block


def test_both_fuse_panel_calls_produce_emerging_identically():
    # The two shadow fuse_panel sites call ONE function with the same flags ⇒ EMERGING
    # is deterministic: independent panels with identical findings fuse identically.
    findings = _emerging_flow_findings()
    a = fuse_panel(
        _panel(findings), emerging_enabled=True, emerging_counts_lone_leg=True
    ).flow_vote
    b = fuse_panel(
        _panel(findings), emerging_enabled=True, emerging_counts_lone_leg=True
    ).flow_vote
    assert a == b
    assert a.agreement == "EMERGING" and a.direction == "LONG" and a.vote == 0


# ── F3-code: panel generated_at stamp on the rendered block ────────────────────


def test_render_panel_block_stamps_generated_at_when_present():
    import re
    from datetime import datetime, timezone

    findings = _all_long()
    panel = SpecialistPanel(
        findings=findings, generated_at=1750000000.0, cycle_id="c1"
    )
    block = render_panel_block(fuse_panel(panel), panel)
    m = re.search(r'<specialist_panel id="[^"]*" generated_at="([^"]+)">', block)
    assert m is not None
    # The stamped attribute is a parseable UTC ISO timestamp for 2025-06-15.
    assert m.group(1).startswith("2025-06-15T")
    assert datetime.fromisoformat(m.group(1)) == datetime.fromtimestamp(
        1750000000.0, tz=timezone.utc
    )


def test_render_panel_block_legacy_tag_without_generated_at():
    from types import SimpleNamespace

    findings = _all_long()
    fusion = fuse_panel(_panel(findings))
    block = render_panel_block(fusion, SimpleNamespace(findings=findings))
    assert block.splitlines()[0].startswith('<specialist_panel id="')
    assert "generated_at=" not in block.splitlines()[0]
