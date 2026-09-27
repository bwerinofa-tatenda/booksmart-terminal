"""The candles specialist casts one vote: the closed 30m candle's lean."""

from __future__ import annotations

import time

from booksmart.ai import dimension_ledger
from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.runtime import SpecialistPanel


def _f(key, bias, state, *, degraded=False):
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
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None if not degraded else "no_call",
        raw="",
    )


def _panel(findings):
    return SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c1")


def _candles(bias, *, degraded=False):
    return {"candles": _f("candles", bias, "AGREE", degraded=degraded)}


def test_a_long_candles_finding_adds_one_to_the_long_side():
    fused = fuse_panel(_panel(_candles("LONG")))
    assert fused.long_alignment_score == 1.0
    assert fused.dimensions_aligned == 1


def test_a_neutral_candles_finding_adds_nothing():
    fused = fuse_panel(_panel(_candles("NEUTRAL")))
    assert fused.alignment_score == 0.0
    assert fused.dim_votes["CANDLES"].present is True


def test_a_degraded_candles_finding_adds_nothing():
    fused = fuse_panel(_panel(_candles("LONG", degraded=True)))
    assert fused.alignment_score == 0.0
    assert fused.dim_votes["CANDLES"].present is False


def test_candles_is_a_votable_dimension():
    fused = fuse_panel(_panel(_candles("LONG")))
    assert fused.dim_votes["CANDLES"].key == "candles"
    assert len(fused.dim_votes) == 4


def test_the_ledger_counts_five():
    assert dimension_ledger.DIMENSION_COUNT == 5
    assert "CANDLES" in dimension_ledger.DIMENSION_ROWS


def test_candles_opposing_three_aligned_dimensions_does_not_flip_the_side():
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION"),
        "options": _f("options", "LONG", "CONTINUATION"),
        **_candles("SHORT"),
    }
    fused = fuse_panel(_panel(findings))
    assert fused.long_alignment_score == 3.0
    assert fused.short_alignment_score == 1.0
    assert fused.dimensions_aligned == 3
