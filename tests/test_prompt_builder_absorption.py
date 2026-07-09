from booksmart.ai.prompt_builder import PromptBuilder


_ABSORPTION_CONTEXT = {
    "absorption": [
        {
            "instrument": "GCM6",
            "timestamp": "2026-05-15T08:00:00+00:00",
            "price_level": 3350.0,
            "volume": 120,
            "side": "BUY",
            "aggressor_side": "BUY",
            "absorbing_side": "SELL",
            "outcome": "HELD",
            "displacement_ticks": 1.5,
            "refill_ratio": 0.82,
            "detection_method": "ABSORPTION",
        }
    ],
    "_freshness_meta": {
        "absorption": {"freshness": "live", "coverage_complete": True},
    },
}


def test_absorption_section_uses_new_taxonomy_wording():
    pb = PromptBuilder()
    output = pb._format_context_sections(_ABSORPTION_CONTEXT)

    assert "<absorption" in output
    assert "MANUAL" not in output
    assert "AUTO" not in output
    assert "VOLUME_DELTA" not in output
    assert "window-confirmed HELD" in output
    assert "displacement_ticks" in output
    assert "refill_ratio" in output


def test_absorption_at_levels_renders_displacement():
    ctx = {
        "absorption_at_levels": [
            {
                "price_level": 3350.0,
                "absorption_volume": 120,
                "side": "BUY",
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_role": "support",
                "level_price_zone": 3350.0,
                "level_avg_volume": 500,
                "level_persistence_pct": 0.8,
                "current_volume_at_level": 480,
                "resting_volume_at_start": 500,
                "volume_delta_ratio": 0.6,
                "displacement_ticks": 1.5,
                "detection_method": "ABSORPTION",
                "timestamp": "2026-05-15T08:00:00+00:00",
            }
        ],
    }
    output = PromptBuilder()._format_context_sections(ctx)

    assert "<absorption_at_levels" in output
    assert "disp:+1.5t" in output


def _collapsed_row() -> dict:
    # Event outcome is HELD by construction; the BOOK verdict (level_outcome) is
    # BROKEN — the level collapsed since the burst (Decision D3).
    return {
        "price_level": 3350.0,
        "absorption_volume": 120,
        "side": "BUY",
        "outcome": "HELD",
        "level_outcome": "BROKEN",
        "level_role": "support",
        "level_price_zone": 3350.0,
        "level_avg_volume": 500,
        "level_persistence_pct": 0.2,
        "current_volume_at_level": 80,
        "resting_volume_at_start": 500,
        "volume_delta_ratio": 0.6,
        "displacement_ticks": 1.5,
        "detection_method": "ABSORPTION",
        "timestamp": "2026-05-15T08:00:00+00:00",
    }


def test_collapsed_book_renders_broken_label_from_level_outcome():
    # The rendered label is the book verdict, so a HELD event over a collapsed
    # level reads BROKEN (not HELD).
    output = PromptBuilder()._format_context_sections({"absorption_at_levels": [_collapsed_row()]})

    assert "<absorption_at_levels" in output
    assert "BROKEN" in output


def test_collapsed_book_emits_regime_shift_catalyst():
    # The priority-2 catalyst keys off level_outcome; a collapsed level surfaces
    # the regime-shift line as the top decision-relevant item.
    relevance = PromptBuilder._format_decision_relevance({"absorption_at_levels": [_collapsed_row()]})

    assert "BROKEN absorption at 3350.00" in relevance
    assert "regime-shift" in relevance


def test_all_held_levels_emit_no_regime_shift_catalyst():
    # An intact (level_outcome=HELD) row must NOT produce the BROKEN catalyst.
    held = _collapsed_row()
    held["level_outcome"] = "HELD"
    relevance = PromptBuilder._format_decision_relevance({"absorption_at_levels": [held]})

    assert "regime-shift" not in relevance
