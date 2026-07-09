"""Phase 4 — fuse_panel alignment math + the shared-level 1.5 weight (FORK 1).

  * VP and book-liquidity co-located (PRIMARY_LEVEL within the $2.0 grid) ⇒ the
    VP dimension carries weight 1.5, ``alignment_score`` includes that 1.5, and
    ``dimensions_aligned = floor(alignment_score)`` (integer-safe for bias_tracker);
  * a DEFER/degraded finding contributes 0 (excluded from the score);
  * the render emits a single <flow_vote>, a <flow_detail> "do not re-count" label,
    votable <dim/> rows (VP carrying vote_weight), the code-derived counts, and the
    collinearity legend verbatim.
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
        "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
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


def test_opposite_direction_colocation_does_not_inflate_alignment():
    # Co-located but opposing VP/book ⇒ each counts its own 1.0 to its own side, no
    # 1.5 collapse. LONG side: flow(1) + liquidity(1) + options(1) + large_trades(1)
    # = 4.0; SHORT side: VP(1.0) = 1.0 ⇒ dominant LONG score 4.0 (never a 1.5 bonus
    # to the SHORT VP).
    findings = _all_long(
        volume_profile=_f("volume_profile", "SHORT", "REVERSAL", primary_level=2350.5),
    )
    fusion = fuse_panel(_panel(findings))
    assert fusion.shared_level_weight == 1.0
    assert fusion.dim_votes["VOLUME-PROFILE"].weight == 1.0
    assert fusion.alignment_score == 4.0
    assert fusion.dimensions_aligned == 4


def test_alignment_score_includes_15_and_floor_maps_to_int():
    # CO-LOCATED VP+book are ONE 1.5 contribution (liquidity's separate 1.0 is
    # SUPPRESSED), never 2.5: flow(1) + options(1) + large_trades(1) + VP/book(1.5)
    # = 4.5 (liquidity folded into VP).
    fusion = fuse_panel(_panel(_all_long()))
    assert fusion.shared_level_weight == 1.5
    assert fusion.alignment_score == 4.5
    assert fusion.dimensions_aligned == 4  # floor(4.5)
    assert fusion.flow_vote.vote == 1


def test_alignment_score_without_colocation_is_integer():
    # VP far from liquidity ⇒ NOT co-located ⇒ VP(1.0) + liquidity(1.0) count
    # SEPARATELY: flow(1) + liquidity(1) + options(1) + large_trades(1) + VP(1.0)
    # = 5.0, dims 5.
    findings = _all_long(
        volume_profile=_f("volume_profile", "LONG", "CONTINUATION", primary_level=2400.0)
    )
    fusion = fuse_panel(_panel(findings))
    assert fusion.shared_level_weight == 1.0
    assert fusion.alignment_score == 5.0
    assert fusion.dimensions_aligned == 5


def test_degraded_dimension_contributes_zero():
    # Degrade options ⇒ it drops out of the tally; co-located VP+book still ONE 1.5.
    findings = _all_long(
        options=_f("options", "NEUTRAL", "BALANCE", degraded=True),
    )
    fusion = fuse_panel(_panel(findings))
    # flow(1) + large_trades(1) + VP/book(1.5) = 3.5 (options excluded, liquidity
    # folded into the co-located VP 1.5).
    assert fusion.alignment_score == 3.5
    assert fusion.dimensions_aligned == 3
    assert fusion.dim_votes["OPTIONS/GAMMA"].vote == 0
    assert fusion.dim_votes["OPTIONS/GAMMA"].present is False


def test_opposing_dims_count_only_the_dominant_side():
    # 2 LONG / 2 SHORT non-flow dims (no flow vote): alignment_score is the DOMINANT
    # side, NOT the sum. Here both sides tally 2.0 ⇒ score 2.0, dims 2 (never 4).
    findings = {
        "svi": _f("svi", "NEUTRAL", "NEUTRAL", degraded=True),  # no flow vote
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=2400.0),
        "options": _f("options", "LONG", "CONTINUATION"),
        "large_trades": _f("large_trades", "SHORT", "CONTINUATION"),
        "volume_profile": _f("volume_profile", "SHORT", "CONTINUATION", primary_level=2300.0),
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
        "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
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
        "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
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
    # Three LONG flow legs contribute exactly 1.0 to alignment_score (collapsed).
    only_flow = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "buysell_program": _f("buysell_program", "LONG", "BUY_PROGRAM"),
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
    # VP dim row carries vote_weight; the legend is verbatim.
    assert 'key="volume_profile"' in block
    assert "vote_weight=" in block
    assert "FLOW (collinear -> ONE vote): delta + program + svi" in block
    assert 'dominant_dimensions_aligned="4"' in block
    assert 'dominant_alignment_score="4.5"' in block
    assert 'long_dimensions_aligned="4"' in block
    assert 'short_dimensions_aligned="0"' in block
    assert 'dominant_side="LONG"' in block


def test_rendered_effective_weights_total_15_not_25_for_colocated_pair():
    """The RENDERED ledger must advertise the co-located VP+book pair as 1.5, not 2.5.

    The score was already correct; the narrative render emitted liquidity implicitly
    at 1.0 AND VP at 1.5 (= 2.5). The fix renders the EFFECTIVE vote_weight on every
    dim row: VP=1.5 and liquidity=0.0 (folded). This asserts the RENDERED weights, not
    only alignment_score.
    """
    import re

    fusion = fuse_panel(_panel(_all_long()))
    assert fusion.shared_level_weight == 1.5
    block = render_panel_block(fusion, _panel(_all_long()))

    # Parse the rendered vote_weight off each votable dim row.
    weights = {
        m.group(1): float(m.group(2))
        for m in re.finditer(r'<dim name="[^"]+" key="([^"]+)"[^>]*vote_weight="([\d.]+)"', block)
    }
    assert weights["volume_profile"] == 1.5
    assert weights["liquidity"] == 0.0  # folded into VP, not an implicit 1.0
    # The liquidity row is explicitly flagged as folded into the VP dimension.
    assert 'folded_into="VOLUME-PROFILE"' in block
    # The rendered votable weights total the SAME 1.5 for the pair (never 2.5).
    pair_total = weights["volume_profile"] + weights["liquidity"]
    assert pair_total == 1.5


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


def test_realistic_text_parses_then_fuses_to_15_end_to_end():
    """realistic liq + VP TEXT → parse_finding → fuse_panel exercises the 1.5 branch.

    The prior tests either parsed text OR hand-built Findings; this one closes the
    gap by threading the ACTUAL parser output into fusion: two realistic co-located
    LONG emissions (liquidity + volume_profile, PRIMARY_LEVEL within $2) must yield
    shared_level_weight 1.5, an alignment_score that includes the COMBINED 1.5 (not
    2.0 or 2.5), and the floored integer dims.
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

    # End-to-end through fusion: only the two co-located dims are present (no flow,
    # no options/large_trades) ⇒ alignment_score is exactly the combined 1.5.
    fusion = fuse_panel(_panel({"liquidity": liq, "volume_profile": vp}))
    assert fusion.shared_level_weight == 1.5
    assert fusion.dim_votes["VOLUME-PROFILE"].weight == 1.5
    assert fusion.alignment_score == 1.5  # liquidity's 1.0 folded into VP's 1.5
    assert fusion.dimensions_aligned == 1  # floor(1.5)


def test_legend_is_five_dimensions_absorption_folded_in():
    # The fused ledger has FIVE votable dimensions; absorption-at-levels is NOT a
    # standalone votable row (it folds into BOOK-LIQUIDITY) — the prompts must not
    # instruct the brain to count a sixth dimension the code cannot represent.
    fusion = fuse_panel(_panel(_all_long()))
    block = render_panel_block(fusion, _panel(_all_long()))
    # No standalone numbered ABSORPTION-AT-LEVEL dimension row in the legend.
    assert "ABSORPTION-AT-LEVEL:" not in block
    assert "3. ABSORPTION" not in block
    # BOOK-LIQUIDITY explicitly carries the absorption sub-stream.
    assert "BOOK-LIQUIDITY (incl. absorption-at-levels sub-stream)" in block
    # Exactly the 5 numbered dimensions (1..5), not 6.
    for n in (1, 2, 3, 4, 5):
        assert f"{n}. " in block
    assert "6. " not in block
    # The code-owned ledger likewise has no absorption dimension.
    assert "ABSORPTION-AT-LEVEL" not in fusion.dim_votes


# ── EMERGING advisory (Phase 5 / P3): vote=0 ⇒ the counted ledger is untouched; the
# render carries advisory="true"; every non-EMERGING panel renders byte-identically ──


def _emerging_flow_findings(**overrides):
    """A panel whose flow trio is a single leading-leg lean — svi LONG with BOTH other
    flow legs (cumulative_delta, buysell_program) NEUTRAL — while every non-flow dim
    stays LONG. present_signs = [+1, 0, 0] ⇒ EXACTLY ONE non-zero leg, the earliest lean
    per the model-facing contract. Flow ⇒ INCONCLUSIVE (flag off) or EMERGING LONG (flag
    on); either way the flow vote is 0 so the alignment ledger is identical."""
    base = _all_long(
        cumulative_delta=_f("cumulative_delta", "NEUTRAL", "BALANCED"),
        buysell_program=_f("buysell_program", "NEUTRAL", "BALANCED"),
    )
    base.update(overrides)
    return base


def test_emerging_does_not_move_dimensions_aligned():
    panel = _panel(_emerging_flow_findings())
    off = fuse_panel(panel)
    on = fuse_panel(panel, emerging_enabled=True)
    # Flag off is the pre-P3 INCONCLUSIVE flow; flag on is the EMERGING advisory lean.
    assert off.flow_vote.agreement == "INCONCLUSIVE"
    assert on.flow_vote.agreement == "EMERGING"
    assert on.flow_vote.direction == "LONG"
    # The advisory lean NEVER counts: vote 0 both ways ⇒ an IDENTICAL alignment ledger.
    assert off.flow_vote.vote == on.flow_vote.vote == 0
    assert on.dimensions_aligned == off.dimensions_aligned
    assert on.alignment_score == off.alignment_score
    assert on.long_alignment_score == off.long_alignment_score
    assert on.short_alignment_score == off.short_alignment_score
    # Concretely: options(1) + large_trades(1) + co-located VP/book(1.5) = 3.5 ⇒ 3
    # (flow contributes 0 in BOTH the INCONCLUSIVE and the EMERGING case).
    assert off.dimensions_aligned == 3


def test_render_marks_emerging_advisory_only_when_emerging():
    findings = _emerging_flow_findings()
    # Flag off ⇒ INCONCLUSIVE ⇒ NO advisory attribute.
    off_block = render_panel_block(fuse_panel(_panel(findings)), _panel(findings))
    assert off_block.count("<flow_vote ") == 1
    assert "advisory=" not in off_block
    assert 'agreement="INCONCLUSIVE"' in off_block

    # Flag on ⇒ EMERGING ⇒ advisory="true", direction carried, vote still "+0".
    on_block = render_panel_block(
        fuse_panel(_panel(findings), emerging_enabled=True), _panel(findings)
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
    # The two shadow fuse_panel sites call ONE function with the same flag ⇒ EMERGING
    # is deterministic: independent panels with identical findings fuse identically.
    findings = _emerging_flow_findings()
    a = fuse_panel(_panel(findings), emerging_enabled=True).flow_vote
    b = fuse_panel(_panel(findings), emerging_enabled=True).flow_vote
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
