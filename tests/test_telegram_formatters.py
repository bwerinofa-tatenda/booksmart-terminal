import re
from datetime import datetime, timezone

from telegram.constants import ParseMode

from booksmart.core.types import (
    AbsorptionEvent,
    FlowAbsorptionEvent,
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
    LevelReactionEvent,
    LiquidityMarkerEvent,
    Side,
    SignalHorizon,
    SignalUpdated,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
)
from booksmart.indicators.large_trades import LargeTradeAlert, LargeTradeFollowThroughAlert
from booksmart.indicators.liquidity.cob import CobBlock, CobRow, CobSnapshot
from booksmart.telegram.formatters import (
    EPISODE_NEWLY_LIVE_RIDER,
    format_absorption,
    format_breaking_news_digest,
    format_brief_message,
    format_delta_snapshot,
    format_flow_absorption,
    format_hedging_pressure,
    format_hedging_pressure_0dte,
    format_key_levels_snapshot,
    format_large_trade_alert,
    format_large_trade_followthrough,
    format_level_reaction,
    format_liquidity_cob,
    format_liquidity_marker_event,
    format_macro_release_update,
    format_signal,
    format_signal_update,
    format_svi_alert,
    format_svi_snapshot,
    format_sweep,
    format_weekly_macro_releases,
)
from booksmart.telegram.rendering import TelegramMessage


def _ts() -> datetime:
    return datetime(2026, 4, 22, 8, 15, tzinfo=timezone.utc)


def _message_text(payload: TelegramMessage | str) -> str:
    if isinstance(payload, TelegramMessage):
        assert payload.parse_mode == ParseMode.HTML
        assert payload.disable_web_page_preview is True
        return payload.text
    return payload


def test_format_brief_message_converts_market_brief_markdown_to_html():
    payload = format_brief_message(
        "15/05/26: NY6\n\n"
        "## PRIMARY HYPOTHESIS\n"
        "Pre-breakout compression around 4555 contested pivot.\n"
        "Confidence: LOW · Probability: 0.40\n\n"
        "## ALTERNATIVE HYPOTHESES\n"
        "- Upside trap — P: 0.25 — Invalidates primary if: 4560 holds\n\n"
        "## KEY EVIDENCE\n"
        "- Heatmap BREAKOUT_IMMINENT + MIXED delta alignment → supports A\n\n"
        "## KEY LEVELS & TRIGGERS\n"
        "- 4555.00 — contested pivot — break below confirms C\n\n"
        "## ACTION WINDOW\n"
        "Watch whether stacking at 4559-4560 persists."
    )
    text = _message_text(payload)

    assert "<b>GOLD MARKET BRIEF</b>" in text
    assert "<b>15/05/26: NY6</b>" in text
    assert "<b>PRIMARY HYPOTHESIS</b>" in text
    assert "## PRIMARY HYPOTHESIS" not in text
    assert "<b>Confidence</b>: LOW · <b>Probability</b>: 0.40" in text
    assert "- Upside trap" in text


def test_format_brief_message_accepts_daily_title_without_rewriting_body():
    content = "SESSION_REGIME: BALANCE\nRANGE: high 2355.0 / low 2338.5 / close 2348.0"

    payload = format_brief_message(content, title="GOLD DAILY BRIEF")
    text = _message_text(payload)

    assert "<b>GOLD DAILY BRIEF</b>" in text
    assert "SESSION_REGIME: BALANCE" in text
    assert "RANGE: high 2355.0 / low 2338.5 / close 2348.0" in text
    assert "GOLD MARKET BRIEF" not in text


def test_format_signal_includes_targets_and_reasoning():
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCM6",
            "confidence": "HIGH",
            "entry_price": 3350.0,
            "stop_loss": 3346.5,
            "targets": [3353.0, 3356.0],
            "bias_reasoning": "Order flow remains supportive.",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "<b>SIGNAL - LONG GCM6</b>" in text
    assert "<b>Confidence</b>: HIGH" in text
    # The "Killzone: NY2 (#1/3)" line was dropped with the killzone model; the
    # session now reaches the operator through the signal CODE instead (see
    # test_format_signal_with_id_renders_coded_header). Pinned negatively so the
    # line cannot silently come back on a payload that still carries the key.
    assert "Killzone" not in text
    assert "T1" in text and "$3,353.00" in text
    assert "T2" in text and "$3,356.00" in text
    assert "<pre>Order flow remains supportive.</pre>" in text
    assert "<b>Status</b>:" not in text


def test_format_signal_renders_the_achieved_multiple_beside_each_rung():
    # D548: the floor lifts T1 far off 1R, so the label reads as a plan while
    # the multiple the rung sits at reaches nobody. Entry 4450.00 against a
    # 4449.50 stop is 0.50 of risk, so 4455.10 is 10.2R and 4460.00 is 20R.
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCZ6",
            "confidence": "HIGH",
            "entry_price": 4450.00,
            "stop_loss": 4449.50,
            "targets": [
                {
                    "label": "T1",
                    "price": 4455.10,
                    "source": "mechanical 1R",
                    "achieved_r": 10.2,
                },
                {
                    "label": "T2",
                    "price": 4460.00,
                    "source": "mechanical 2R",
                    "achieved_r": 20.0,
                },
            ],
            "bias_reasoning": "Floor-bound stop.",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "T1 (10.2R)" in text
    assert "T2 (20R)" in text


def test_format_signal_renders_a_bare_rung_when_no_multiple_is_carried():
    # Bare floats and a null multiple both render the label alone. Anchored at
    # line start so the Level cell is read, not the price beside it.
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCZ6",
            "confidence": "HIGH",
            "targets": [3353.0, {"label": "T2", "price": 3356.0, "achieved_r": None}],
            "timestamp": _ts().isoformat(),
        }
    )
    text = _message_text(payload)

    assert re.search(r"^T1 +\| +\$3,353\.00", text, re.MULTILINE)
    assert re.search(r"^T2 +\| +\$3,356\.00", text, re.MULTILINE)


def test_format_signal_renders_a_bare_rung_when_the_multiple_is_not_a_number():
    # Dropped rather than formatted, because `:g` on a str raises.
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCZ6",
            "confidence": "HIGH",
            "targets": [{"label": "T1", "price": 3353.0, "achieved_r": "10.2"}],
            "timestamp": _ts().isoformat(),
        }
    )
    text = _message_text(payload)

    assert re.search(r"^T1 +\| +\$3,353\.00", text, re.MULTILINE)


def test_format_signal_with_id_renders_coded_header():
    payload = format_signal(
        {
            "id": "050626NY1",
            "signal_type": "LONG",
            "instrument": "GCM6",
            "confidence": "HIGH",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "<b>SIGNAL 050626NY1 - LONG GCM6</b>" in text


def test_format_signal_low_tier_visual_treatment():
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCM6",
            "confidence": "LOW",
            "entry_price": 3350.0,
            "stop_loss": 3349.0,
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "<b>LOW SIGNAL - LONG GCM6</b>" in text
    assert "EXPLORATORY" in text and "half size" in text
    # The episode rider is the other branch of the same choice, so its absence
    # belongs where the LOW rider's presence is pinned.
    assert "NEWLY LIVE" not in text


def test_format_signal_high_tier_has_no_low_treatment():
    payload = format_signal(
        {
            "signal_type": "LONG",
            "instrument": "GCM6",
            "confidence": "HIGH",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "LOW SIGNAL" not in text
    assert "EXPLORATORY" not in text


def test_format_signal_reversal_against_position_prefix():
    """P5: a reversal-against-position emission gets the REVERSAL {type} SIGNAL prefix."""
    payload = format_signal(
        {
            "id": "050626NY1",
            "signal_type": "SHORT",
            "instrument": "GCM6",
            "confidence": "MEDIUM",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
            "reversal_against_position": True,
        }
    )
    text = _message_text(payload)

    assert "<b>REVERSAL SHORT SIGNAL 050626NY1 - SHORT GCM6</b>" in text


def test_format_signal_reversal_prefix_takes_precedence_over_low():
    """A LOW reversal emission still reads REVERSAL (not LOW SIGNAL) — the flag wins."""
    payload = format_signal(
        {
            "id": "050626NY1",
            "signal_type": "LONG",
            "instrument": "GCM6",
            "confidence": "LOW",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
            "reversal_against_position": True,
        }
    )
    text = _message_text(payload)

    assert "REVERSAL LONG SIGNAL" in text
    assert "LOW SIGNAL" not in text
    # The exploratory tier note still shows (only the prefix changes).
    assert "EXPLORATORY" in text


def test_format_signal_without_reversal_flag_keeps_current_prefix():
    """Absent flag ⇒ unchanged prefix (no REVERSAL leakage)."""
    payload = format_signal(
        {
            "id": "050626NY1",
            "signal_type": "SHORT",
            "instrument": "GCM6",
            "confidence": "MEDIUM",
            "timestamp": _ts().isoformat(),
            "status": "ACTIVE",
        }
    )
    text = _message_text(payload)

    assert "<b>SIGNAL 050626NY1 - SHORT GCM6</b>" in text


def _episode_signal() -> dict:
    """P7: what `EpisodeEmission.to_signal` actually hands the formatter.

    No entry, no stop and no targets, because the episode row carries none.
    """
    return {
        "id": "EP250826NY1",
        "instrument": "GCZ6",
        "signal_type": "LONG",
        "confidence": "LOW",
        "timestamp": _ts().isoformat(),
        "trigger": "STOP_RUN_RECLAIM",
        "episode_emission": True,
        "episode_type": "STOP_RUN_RECLAIM",
        "level_price": 3408.0,
        "conviction": 0.6,
        "conviction_threshold": 0.6,
        "bias_reasoning": "long case 0.60, up from 0.50",
    }


def test_format_signal_episode_emission_names_the_pattern_in_its_header():
    """A thread list previews the header alone, so the type has to be in it.

    `STOP_RUN_RECLAIM` otherwise reaches a trader only inside the reasoning
    block, which is invisible until the message is opened. `EPISODE` stays in
    front of it so an unproven mechanism cannot read as a graded signal.
    """
    text = _message_text(format_signal(_episode_signal()))

    assert "<b>EPISODE STOP RUN RECLAIM EP250826NY1 - LONG GCZ6</b>" in text


def test_format_signal_episode_emission_header_survives_a_missing_type():
    """A payload with no type still gets a header, not a dangling marker.

    `load_active_signals` rehydrates rows written before the type existed, and
    the header is built before anything validates the payload.
    """
    stale = _episode_signal()
    del stale["episode_type"]

    text = _message_text(format_signal(stale))

    assert "<b>EPISODE EP250826NY1 - LONG GCZ6</b>" in text


def test_format_signal_episode_emission_header_names_a_faded_confirmation():
    faded = {
        **_episode_signal(),
        "signal_type": "SHORT",
        "episode_type": "BREAK_ACCEPT",
        "confirming_side": "LONG",
    }
    text = _message_text(format_signal(faded))
    assert "<b>EPISODE BREAK ACCEPT FADE EP250826NY1 - SHORT GCZ6</b>" in text


def test_format_signal_episode_emission_header_has_no_fade_on_its_own_side():
    same = {**_episode_signal(), "confirming_side": "LONG"}
    text = _message_text(format_signal(same))
    assert "<b>EPISODE STOP RUN RECLAIM EP250826NY1 - LONG GCZ6</b>" in text


def test_format_signal_episode_emission_shows_the_level_it_fired_on():
    """The level is the one number a trader needs and nothing else prints it.

    An episode emission has no entry, stop or target, so the price table that
    normally carries the geometry renders empty and the level would otherwise
    survive only inside the reasoning block.
    """
    text = _message_text(format_signal(_episode_signal()))

    assert "<b>Level</b>: $3,408.00" in text


def test_format_signal_episode_emission_replaces_the_low_rider():
    """The LOW rider names a stop this payload does not have.

    "stop at the trigger's invalidation" is an instruction a reader cannot
    follow here, which is worse than no rider at all.
    """
    text = _message_text(format_signal(_episode_signal()))

    assert "EXPLORATORY" not in text
    assert "half size" not in text
    assert "stop at the trigger's invalidation" not in text
    assert EPISODE_NEWLY_LIVE_RIDER in text


def test_format_signal_episode_emission_leads_with_the_gate_score_not_the_tier():
    """`confidence` is LOW so the row stores at the weakest tier, and that is a
    storage decision. Printing it at the top of the message states a tier the
    emission was never graded on, where the number the gate actually used is
    what the reader needs.

    The label is `Gate score` and not `Conviction` because the measurement says
    the number tracks arrival density rather than confidence in the direction.
    D494.
    """
    text = _message_text(format_signal(_episode_signal()))

    assert "<b>Gate score</b>: 0.60" in text
    assert "<b>Conviction</b>" not in text
    assert "<b>Confidence</b>: LOW" not in text
    assert "REVERSAL" not in text


def test_format_liquidity_cob_renders_ladder_and_blocks():
    snapshot = CobSnapshot(
        mid=4496.0,
        rows=[
            CobRow(bin_price=4515.0, bid=0, ask=44, newest_age_s=300.0),
            CobRow(bin_price=4505.0, bid=0, ask=20, newest_age_s=60.0),
            CobRow(bin_price=4500.0, bid=0, ask=62, newest_age_s=0.0),
            CobRow(bin_price=4495.0, bid=30, ask=38, newest_age_s=0.0),
            CobRow(bin_price=4492.5, bid=77, ask=0, newest_age_s=0.0),
        ],
        blocks=[
            CobBlock(price=4450.1, side="BID", size=202, age_s=360.0),
            CobBlock(price=4515.0, side="ASK", size=44, age_s=300.0),
            CobBlock(price=4488.0, side="BID", size=36, age_s=0.0),
        ],
    )

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert "<b>LIQUIDITY COB</b>" in text
    assert "<b>Mid</b>: $4,496.0" in text
    assert "Price" in text and "Bid" in text and "Ask" in text and "Age" in text
    assert "<b>LARGE RESTING BLOCKS (&gt;=20)</b>" in text
    assert "<pre>" in text
    # Zero side renders as "-" in the correct (column-pinned) cell: the 4515
    # ask-only row shows "-" in the Bid column and 44 in the Ask column.
    assert re.search(r"\$4,515\.0 \|\s+- \|\s+44 \|", text)
    # Mirror on the bid side: the 4492.5 row shows 77 bid and "-" ask.
    assert re.search(r"\$4,492\.5 \|\s+77 \|\s+- \|", text)
    # Block side mapping and sizes are present.
    assert "BID" in text and "ASK" in text
    assert "202" in text
    assert "? = beyond $50 unverified" not in text
    # No emoji code points leak into the rendered message.
    assert all(ord(ch) < 0x1F000 for ch in text)


def test_format_liquidity_cob_age_buckets_now_minutes_hours():
    snapshot = CobSnapshot(
        mid=4496.0,
        rows=[
            CobRow(bin_price=4500.0, bid=0, ask=62, newest_age_s=0.0),  # now
            CobRow(bin_price=4505.0, bid=0, ask=20, newest_age_s=90.0),  # 1m
            CobRow(bin_price=4515.0, bid=0, ask=44, newest_age_s=7200.0),  # 2h
        ],
        blocks=[],
    )

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert "now" in text
    assert "1m" in text
    assert "2h" in text
    # No blocks -> explicit none line.
    assert "None &gt;= 20 within $100" in text


def test_format_liquidity_cob_age_bucket_boundaries_are_inclusive():
    # _format_cob_age boundaries via the rendered ladder: 59.9 -> "now",
    # exactly 60.0 -> "1m", exactly 3600.0 -> "1h".
    snapshot = CobSnapshot(
        mid=4496.0,
        rows=[
            CobRow(bin_price=4515.0, bid=0, ask=44, newest_age_s=59.9),
            CobRow(bin_price=4505.0, bid=0, ask=20, newest_age_s=60.0),
            CobRow(bin_price=4500.0, bid=0, ask=62, newest_age_s=3600.0),
        ],
        blocks=[],
    )

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert re.search(r"\$4,515\.0 \|\s+- \|\s+44 \| now", text)
    assert re.search(r"\$4,505\.0 \|\s+- \|\s+20 \|\s+1m", text)
    assert re.search(r"\$4,500\.0 \|\s+- \|\s+62 \|\s+1h", text)


def test_format_liquidity_cob_empty_state():
    snapshot = CobSnapshot(mid=4496.0, rows=[], blocks=[])

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert "<b>LIQUIDITY COB</b>" in text
    assert "<b>Status</b>: Order book empty" in text


def test_format_liquidity_cob_blocks_only_skips_ladder_table():
    # Levels can sit beyond the $25 ladder window but inside the $100 block
    # window — the post must render blocks without an empty ladder header.
    snapshot = CobSnapshot(
        mid=4500.0,
        rows=[],
        blocks=[CobBlock(price=4450.1, side="BID", size=202, age_s=360.0)],
    )

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert "<b>LARGE RESTING BLOCKS (&gt;=20)</b>" in text
    assert "202" in text
    # No header-only ladder table before the blocks section ("Bid"/"Ask"
    # column headers only exist in the ladder table; block side is "BID").
    assert "Bid" not in text
    assert "Ask" not in text


def test_format_liquidity_cob_marks_far_blocks_with_age_suffix_and_footnote():
    snapshot = CobSnapshot(
        mid=4500.0,
        rows=[],
        blocks=[
            CobBlock(
                price=4450.1,
                side="BID",
                size=202,
                age_s=360.0,
                far_unverified=True,
            ),
            CobBlock(price=4515.0, side="ASK", size=44, age_s=300.0),
        ],
    )

    text = _message_text(format_liquidity_cob(snapshot, tick_size=0.10))

    assert re.search(r"\$4,450\.1 \| BID\s+\|\s+202 \| 6m\?", text)
    assert "? = beyond $50 unverified" in text
    match = re.search(r"<pre>(.*?)</pre>", text, re.S)
    assert match is not None
    assert max(len(line) for line in match.group(1).splitlines()) <= 40


def test_format_liquidity_marker_event_renders_window_seconds():
    event = LiquidityMarkerEvent(
        instrument="GCM6",
        timestamp=_ts(),
        price_level=3350.0,
        event_type="STACKING",
        side="BUY",
        volume_delta=180,
        volume_before=320,
        volume_after=500,
        at_key_level=True,
        order_count=6,
        dominant="STACKING",
        implication="BULLISH",
        bucket_start=3349.5,
        bucket_end=3350.5,
        size_bucket="LARGE",
        window_seconds=75.0,
    )

    text = _message_text(format_liquidity_marker_event(event))

    assert "<b>LIQUIDITY MARKER - GCM6</b>" in text
    assert "<b>Window</b>: 75s" in text


def _key_level(**overrides) -> dict:
    level = {
        "price_zone": 3345.0,
        "above_price": False,
        "level_type": "resting",
        "sources": ["resting"],
        "resting_volume": 500,
        "bid_volume": 500,
        "ask_volume": 0,
        "avg_volume": 480,
        "max_volume": 900,
        "traded_volume": 1200,
        "persistence_pct": 0.65,
        "persistence_8h": 0.42,
        "newest_age_s": 0.0,
        "oldest_age_s": 0.0,
        "largest_resting_level": 0,
        "largest_resting_age_s": None,
        "block_flag": False,
        "score": 100.0,
        "trend": "building",
        "distance_ticks": 8,
        "distance_category": "near",
        "role": "support",
    }
    level.update(overrides)
    return level


def test_format_key_levels_snapshot_splits_resistance_and_support_with_mid():
    levels = [
        _key_level(price_zone=3360.0, above_price=True, ask_volume=300, resting_volume=300),
        _key_level(price_zone=3340.0, above_price=False, bid_volume=500, resting_volume=500),
    ]

    text = _message_text(
        format_key_levels_snapshot(levels, tick_size=0.10, max_levels=5, mid_price=3350.0)
    )

    assert "<b>KEY LEVELS SNAPSHOT</b>" in text
    assert "<b>Mid</b>: $3,350.0" in text
    assert "<b>RESISTANCE</b>" in text
    assert "<b>SUPPORT</b>" in text
    assert "$3,360.0" in text
    assert "$3,340.0" in text
    assert "<pre>" in text


def test_format_key_levels_snapshot_omits_mid_line_when_none():
    levels = [_key_level(price_zone=3340.0, above_price=False)]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10))
    assert "<b>Mid</b>" not in text


def test_format_key_levels_snapshot_renders_src_codes_and_block():
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="confluence",
            sources=["resting", "vah", "hvn"],
            resting_volume=120,
            block_flag=True,
            largest_resting_level=85,
        )
    ]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "VAH+HVN+BLK" in text


def test_format_key_levels_snapshot_renders_naked_poc_source_code():
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="structure",
            sources=["naked_poc"],
            resting_volume=0,
            newest_age_s=None,
        )
    ]

    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))

    assert "nPOC" in text


def test_format_key_levels_snapshot_renders_session_extreme_source_codes():
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="structure",
            sources=["prior_high", "prior_low", "session_high", "session_low"],
            resting_volume=0,
            newest_age_s=None,
        )
    ]

    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))

    assert "pHI+pLO+sHI+sLO" in text


def test_format_key_levels_snapshot_structure_only_rest_is_dash():
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="structure",
            sources=["poc"],
            resting_volume=0,
            newest_age_s=None,
        )
    ]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    # Resting column "-" and Age column "-" for structure-only; Src code POC.
    assert "POC" in text
    assert re.search(r"\$3,360\.0 \|\s+POC \|\s+- \|\s+-", text)


def test_format_key_levels_snapshot_caps_per_side():
    # Six resistances; max_levels=5 per side -> only five render. Lowest-score
    # resting level (3361) must be dropped.
    levels = [
        _key_level(
            price_zone=3360.0 + i,
            above_price=True,
            resting_volume=100 + i,
            score=float(10 * (i + 1)),
        )
        for i in range(6)
    ]
    levels[0]["score"] = 1.0  # 3360 lowest score -> dropped
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "$3,365.0" in text
    assert "$3,360.0" not in text


def test_format_key_levels_snapshot_volume_profile_footer_renders_both_lines():
    levels = [_key_level(price_zone=3340.0, above_price=False)]
    vp_state = {
        "low_volume_nodes": [
            {"price": 3348.0, "volume": 120},
            {"price": 3356.0, "volume": 90},
        ],
        "naked_prior_pocs": [
            {"price": 3332.0, "date": "2026-06-01", "age_days": 3},
        ],
    }

    text = _message_text(
        format_key_levels_snapshot(
            levels,
            tick_size=0.10,
            mid_price=3350.0,
            volume_profile=vp_state,
        )
    )

    assert "Thin zones: 3,348.0 | 3,356.0" in text
    assert "Untested POCs: 3,332.0 (3d)" in text


def test_format_key_levels_snapshot_volume_profile_footer_omits_empty_byte_identical():
    levels = [_key_level(price_zone=3340.0, above_price=False)]
    baseline = _message_text(
        format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0)
    )
    with_empty_vp = _message_text(
        format_key_levels_snapshot(
            levels,
            tick_size=0.10,
            mid_price=3350.0,
            volume_profile={"low_volume_nodes": [], "naked_prior_pocs": []},
        )
    )

    assert with_empty_vp == baseline


def test_format_key_levels_snapshot_renders_hilo_family_code_in_src():
    # A confluence level carrying a daily-high tag renders dHI(0610) in the Src
    # column (family decoded, dated detail kept verbatim).
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="confluence",
            sources=["resting", "dhi:0610"],
            resting_volume=120,
        )
    ]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "dHI(0610)" in text


def test_format_key_levels_snapshot_renders_hilo_block_when_present():
    levels = [
        _key_level(
            price_zone=3360.0,
            above_price=True,
            level_type="structure",
            sources=["mhi:Jun"],
            resting_volume=0,
            newest_age_s=None,
        ),
        _key_level(
            price_zone=3340.0,
            above_price=False,
            level_type="structure",
            sources=["sglo:NY:Wed0610"],
            resting_volume=0,
            newest_age_s=None,
        ),
    ]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "HISTORICAL HI/LO" in text
    assert "mHI(Jun)" in text
    assert "sgLO(NY:Wed0610)" in text


def test_format_key_levels_snapshot_omits_hilo_block_when_absent():
    # Plain resting levels (no hi/lo tags) -> block omitted entirely.
    levels = [_key_level(price_zone=3340.0, above_price=False)]
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "HISTORICAL HI/LO" not in text


def test_format_key_levels_snapshot_resting_cap_unaffected_by_hilo_levels():
    # Six resistances (cap 5/side) plus a hi/lo structure level. The hi/lo block
    # is separate and must not consume a resting slot: the five highest-score
    # resting levels still render, the lowest-score one is still dropped.
    levels = [
        _key_level(
            price_zone=3360.0 + i,
            above_price=True,
            resting_volume=100 + i,
            score=float(10 * (i + 1)),
        )
        for i in range(6)
    ]
    levels[0]["score"] = 1.0  # 3360 lowest score -> dropped
    levels.append(
        _key_level(
            price_zone=3380.0,
            above_price=True,
            level_type="structure",
            sources=["dhi:0610"],
            resting_volume=0,
            newest_age_s=None,
            score=0.0,
        )
    )
    text = _message_text(format_key_levels_snapshot(levels, tick_size=0.10, mid_price=3350.0))
    assert "$3,365.0" in text
    assert "$3,360.0" not in text
    assert "dHI(0610)" in text  # rendered in the hi/lo block


def _delta_state() -> dict:
    return {
        "instrument": "GCM6",
        "session_cvd": 42,
        "timeframes": {
            "5m": {
                "delta": 15,
                "returns_points": 5.5,
                "returns_pct": 0.1149,
            }
        },
    }


def test_format_delta_snapshot_includes_returns_in_points_and_percent_by_default():
    text = _message_text(format_delta_snapshot(_delta_state()))

    assert "<b>DELTA SNAPSHOT - GCM6</b>" in text
    assert "Returns" in text
    assert "+5.50" in text


def test_format_delta_snapshot_supports_points_only_returns_mode():
    text = _message_text(format_delta_snapshot(_delta_state(), returns_mode="points"))

    assert "+5.50" in text
    assert "+0.11%" not in text


def test_format_delta_snapshot_supports_pct_only_returns_mode():
    text = _message_text(format_delta_snapshot(_delta_state(), returns_mode="pct"))

    assert "+0.11%" in text
    assert "pts" not in text


def _delta_row(text: str, timeframe: str) -> str:
    """Return the rendered table row (line) for one timeframe label."""
    for line in text.splitlines():
        if line.lstrip().startswith(timeframe):
            return line
    raise AssertionError(f"row {timeframe!r} not found in: {text}")


def test_format_delta_snapshot_renders_na_for_none_returns():
    # Returns-unavailable is propagated as an explicit None by the tracker; that
    # frame must render "n/a pts" rather than raising or showing a misleading
    # +0.00. (Frames absent from this partial fixture keep the legacy 0.0.)
    state = {
        "instrument": "GCM6",
        "session_cvd": 42,
        "timeframes": {"5m": {"delta": 15, "returns_points": None, "returns_pct": None}},
    }
    row_5m = _delta_row(_message_text(format_delta_snapshot(state)), "5m")

    assert "n/a pts" in row_5m
    assert "+0.00" not in row_5m


def test_format_delta_snapshot_na_in_every_returns_mode():
    # An explicit None must render as n/a regardless of the configured returns mode.
    state = {
        "instrument": "GCM6",
        "session_cvd": 0,
        "timeframes": {"5m": {"delta": 0, "returns_points": None, "returns_pct": None}},
    }
    for mode in ("points", "pct", "both"):
        row_5m = _delta_row(_message_text(format_delta_snapshot(state, returns_mode=mode)), "5m")
        assert "n/a pts" in row_5m


def test_format_svi_alert_is_plain_text():
    event = SVIAlert(
        instrument="GCM6",
        timestamp=_ts(),
        flow_regime="TRENDING_LONG",
        previous_regime="DRIFT_LONG",
        signed_pressure_short=0.42,
        persistence_lag1=0.31,
        message="SVI regime changed",
    )

    text = _message_text(format_svi_alert(event))

    assert "<b>SVI ALERT - GCM6</b>" in text
    assert "<b>Regime</b>: TRENDING_LONG" in text
    assert "<b>Signed pressure</b>: +0.420" in text
    assert "<pre>SVI regime changed</pre>" in text
    assert "🚨" not in text
    assert "⚠" not in text
    assert "📊" not in text


def test_format_svi_snapshot_includes_bucket_context():
    event = SVIUpdate(
        instrument="GCM6",
        timestamp=_ts(),
        bucket_volume=500,
        buckets_completed=14,
        bucket_duration_seconds=31.5,
        signed_imbalance=0.22,
        signed_pressure_short=0.30,
        signed_pressure_long=0.18,
        signed_pressure_ema=None,
        cum_signed_volume=1200,
        persistence_lag1=0.27,
        persistence_lag_k=[0.27, 0.12],
        run_length=4,
        sign_flip_rate=0.10,
        imbalance_dispersion=0.20,
        lead_corr_k=0.33,
        pressure_price_divergence=False,
        flow_regime="DRIFT_LONG",
    )

    text = _message_text(format_svi_snapshot(event))

    assert "<b>SVI SNAPSHOT - GCM6</b>" in text
    assert "DRIFT_LONG" in text
    assert "+0.220" in text
    assert "+0.300" in text
    assert "+1,200" in text
    assert "14" in text
    assert "31.5s" in text


def test_format_large_trade_alert_includes_single_trade_threshold_metadata():
    event = LargeTradeAlert(
        instrument="GCM6",
        alert_timestamp=_ts(),
        threshold_contracts=20,
        trade_volume=25,
        side=Side.BUY,
        price=3350.5,
        trade_id="abc123",
    )

    text = _message_text(format_large_trade_alert(event))

    assert "<b>LARGE TRADE ALERT - GCM6</b>" in text
    assert "<b>Threshold</b>: 20 contracts" in text
    assert "<b>Trade size</b>: 25 contracts" in text
    assert "<b>Side</b>: BUY" in text
    assert "<b>Price</b>: $3,350.50" in text
    assert "<b>Trade ID</b>: abc123" in text


def test_format_large_trade_followthrough_includes_window_metadata():
    event = LargeTradeFollowThroughAlert(
        instrument="GCM6",
        side=Side.BUY,
        stage="1m",
        window_start=_ts(),
        window_end=_ts(),
        triggered_at=_ts(),
        threshold=100,
        volume_total=125,
        opposite_volume_total=20,
        net_volume=105,
        contributing_trades=3,
        originating_trade_id="abc123",
    )

    text = _message_text(format_large_trade_followthrough(event))

    assert "<b>LARGE TRADE FOLLOW-THROUGH - GCM6</b>" in text
    assert "<b>Stage</b>: 1m" in text
    assert "<b>Side</b>: BUY" in text
    assert "<b>Net directional</b>: 105 contracts" in text
    assert "<b>Volume</b>: 125 contracts" in text
    assert "<b>Opposite</b>: 20 contracts" in text
    assert "<b>Threshold</b>: 100 contracts" in text
    assert "<b>Contributing trades</b>: 3" in text
    assert "<b>Origin trade ID</b>: abc123" in text


def test_format_absorption_includes_outcome_displacement_and_aggressor():
    event = AbsorptionEvent(
        instrument="GCM6",
        timestamp=_ts(),
        price_level=3350.0,
        volume=120,
        side=Side.BUY,
        time_window_ms=45_000,
        aggressor_trades=8,
        first_trade_time=_ts(),
        last_trade_time=_ts(),
        detection_method="ABSORPTION",
        threshold_used=100,
        signal_horizon=SignalHorizon.TACTICAL,
        volume_delta_ratio=0.125,
        measurement_windows_minutes=(3, 7),
        outcome="HELD",
        displacement_ticks=1.5,
        peak_displacement_ticks=2.3,
        refill_ratio=0.82,
        aggressor_side=Side.BUY,
        absorbing_side=Side.SELL,
    )

    text = _message_text(format_absorption(event))

    assert "<b>ABSORPTION - GCM6</b>" in text
    assert "<b>Aggressor</b>: BUY" in text
    assert "Side" not in text
    assert "<b>Outcome</b>: HELD" in text
    assert "<b>Displacement</b>: +1.5 ticks" in text
    assert "<b>Peak move</b>: +2.3 ticks" in text
    assert "<b>Refill</b>: 0.82x" in text
    assert "Method" in text and "ABSORPTION" in text
    assert "Window" in text and "45s" in text
    assert "Volume delta ratio" not in text
    assert "Measurement windows" not in text


def test_format_absorption_omits_refill_when_none():
    event = AbsorptionEvent(
        instrument="GCM6",
        timestamp=_ts(),
        price_level=3350.0,
        volume=120,
        side=Side.SELL,
        time_window_ms=45_000,
        aggressor_trades=8,
        first_trade_time=_ts(),
        last_trade_time=_ts(),
        detection_method="ABSORPTION",
        outcome="HELD",
        displacement_ticks=-2.0,
        refill_ratio=None,
        aggressor_side=Side.SELL,
    )

    text = _message_text(format_absorption(event))

    assert "Refill" not in text
    assert "<b>Aggressor</b>: SELL" in text
    assert "<b>Displacement</b>: -2.0 ticks" in text


def test_format_sweep_includes_outcome_displacement_and_aggressor():
    event = SweepEvent(
        instrument="GCM6",
        timestamp=_ts(),
        price_level=3350.0,
        volume=150,
        side=Side.BUY,
        time_window_ms=8_000,
        aggressor_trades=12,
        first_trade_time=_ts(),
        last_trade_time=_ts(),
        detection_method="IMPACT",
        price_impact=3.50,
        volume_delta_ratio=0.85,
        displacement_ticks=6.0,
        outcome="BROKEN",
    )

    text = _message_text(format_sweep(event))

    assert "<b>SWEEP - GCM6</b>" in text
    assert "<b>Aggressor</b>: BUY" in text
    assert "Side" not in text
    assert "<b>Outcome</b>: BROKEN" in text
    assert "<b>Displacement</b>: +6.0 ticks" in text
    assert "Method" in text and "IMPACT" in text
    assert "Window" in text and "8s" in text
    assert "Price impact" in text and "+3.50" in text


def test_format_absorption_renders_rejected_outcome():
    event = AbsorptionEvent(
        instrument="GCM6",
        timestamp=_ts(),
        price_level=3350.0,
        volume=120,
        side=Side.BUY,
        time_window_ms=12_000,
        aggressor_trades=8,
        first_trade_time=_ts(),
        last_trade_time=_ts(),
        detection_method="ABSORPTION",
        outcome="REJECTED",
        displacement_ticks=-6.0,
        one_sided=True,
        refill_ratio=0.91,
        aggressor_side=Side.BUY,
        absorbing_side=Side.SELL,
    )

    text = _message_text(format_absorption(event))

    assert "<b>ABSORPTION - GCM6</b>" in text
    assert "<b>Outcome</b>: REJECTED" in text
    assert "<b>Aggressor</b>: BUY" in text
    assert "<b>Displacement</b>: -6.0 ticks" in text


def test_format_flow_absorption_delta_variant():
    event = FlowAbsorptionEvent(
        instrument="GCM6",
        timestamp=_ts(),
        detection_method="FLOW_DELTA",
        timeframe="5m",
        window_seconds=300,
        side=Side.SELL,
        returns_points=-0.80,
        directional_return_points=0.80,
        returns_floor_points=5.0,
        delta=-312,
        delta_threshold=200,
    )

    text = _message_text(format_flow_absorption(event))

    assert "<b>ABSORPTION (FLOW) - GCM6</b>" in text
    assert "<b>Method</b>: FLOW_DELTA 5m" in text
    assert "<b>Flow</b>: SELL flow, 5m delta -312 (threshold 200)" in text
    assert "<b>Returns</b>: 5m return +0.80 pts vs floor 5.00 - not rewarded" in text
    assert "Aggressive SELL flow absorbed without price progress." in text


def test_format_flow_absorption_follow_through_variant():
    event = FlowAbsorptionEvent(
        instrument="GCM6",
        timestamp=_ts(),
        detection_method="LARGE_TRADE_FT",
        timeframe="5m",
        window_seconds=300,
        side=Side.BUY,
        returns_points=1.25,
        directional_return_points=1.25,
        returns_floor_points=5.0,
        delta=None,
        delta_threshold=100,
        ft_volume_total=612,
        originating_trade_id="abc123",
    )

    text = _message_text(format_flow_absorption(event))

    assert "<b>ABSORPTION (FLOW) - GCM6</b>" in text
    assert "<b>Method</b>: LARGE_TRADE_FT 5m" in text
    assert "<b>Flow</b>: BUY follow-through 612 contracts" in text
    assert "<b>Returns</b>: 5m return +1.25 pts vs floor 5.00 - not rewarded" in text
    assert "Aggressive BUY flow absorbed without price progress." in text


def test_format_signal_update_includes_target_number():
    event = SignalUpdated(
        signal_id="050626NY1",
        update_type="TARGET_HIT",
        timestamp=_ts(),
        target_index=1,
        instrument="GCM6",
        signal_type="LONG",
    )

    text = _message_text(format_signal_update(event))

    assert "<b>SIGNAL UPDATE - 050626NY1 LONG GCM6</b>" in text
    assert "<b>Update</b>: TARGET HIT" in text
    assert "<b>Target</b>: T2" in text


def test_format_signal_update_without_identity_keeps_legacy_header():
    # Events from before instrument/signal_type were carried render the id-only header.
    event = SignalUpdated(
        signal_id="050626NY1",
        update_type="TARGET_HIT",
        timestamp=_ts(),
        target_index=1,
    )

    text = _message_text(format_signal_update(event))

    assert "<b>SIGNAL UPDATE - 050626NY1</b>" in text
    assert "<b>Update</b>: TARGET HIT" in text


def test_format_level_reaction_terminal_scenario():
    event = LevelReactionEvent(
        instrument="GC",
        timestamp=_ts(),
        price=3310.5,
        role="support",
        state="S1_CONFIRMED",
        previous_state="REVERSAL_WATCH",
        tier="A",
        scenario="S1_CONFIRMED",
        confidence=0.82,
        block_size=120,
        block_age_s=180.0,
        distance_ticks=12,
        evidence={"absorption": "HELD", "refill_ratio": 1.4, "delta_divergence": True},
    )

    text = _message_text(format_level_reaction(event))

    assert "<b>LEVEL REACTION</b>" in text
    assert "<b>Price</b>: $3,310.50" in text
    assert "<b>Role</b>: support" in text
    assert "<b>Tier</b>: A" in text
    # The "->" arrow is HTML-escaped by the rendering layer.
    assert "<b>State</b>: REVERSAL WATCH -&gt; S1 CONFIRMED" in text
    assert "<b>Scenario</b>: S1 CONFIRMED" in text
    assert "<b>Confidence</b>: 0.82" in text
    # Top evidence items render compactly.
    assert "<b>absorption</b>: HELD" in text
    assert "<b>refill ratio</b>: 1.40" in text
    assert "CAT" in text


def test_format_level_reaction_omits_scenario_when_none():
    event = LevelReactionEvent(
        instrument="GC",
        timestamp=_ts(),
        price=3300.0,
        role="resistance",
        state="APPROACH",
        previous_state="TRACKING",
        tier="B",
        scenario=None,
        confidence=0.0,
        evidence={},
    )

    text = _message_text(format_level_reaction(event))

    assert "<b>LEVEL REACTION</b>" in text
    assert "<b>State</b>: TRACKING -&gt; APPROACH" in text
    assert "Scenario" not in text


def test_format_hedging_pressure_includes_walls_and_time():
    event = HedgingPressureUpdate(
        symbol="GC",
        timestamp=_ts(),
        score=0.42,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MEAN_REVERSION,
        regime_intensity=0.73,
        call_wall_strike=3360.0,
        put_wall_strike=3325.0,
        narrative="Positive GEX keeps price pinned between walls.",
    )

    text = _message_text(format_hedging_pressure(event))

    assert "<b>HEDGING PRESSURE - GC</b>" in text
    assert "<b>Direction</b>: BULLISH" in text
    assert "<b>Score</b>: +0.42" in text
    assert "<b>Call wall</b>: $3,360.00" in text
    assert "<b>Put wall</b>: $3,325.00" in text
    assert "Positive GEX keeps price pinned between walls." in text
    # Component breakdown and source-chain age now render on every post.
    assert "Components" in text
    assert "Data age" in text


def test_format_hedging_pressure_0dte_renders_bucket_with_dedicated_title():
    bucket = {
        "snapshot": {},
        "quote_count": 12,
        "hedging": {
            "score": -0.31,
            "direction": "BEARISH",
            "regime": "MOMENTUM",
            "regime_intensity": 0.55,
            "gex_regime_score": -0.20,
            "wall_gravity": -0.10,
            "zero_gamma_score": -0.05,
            "pc_trend_score": -0.08,
            "call_wall_strike": 3360.0,
            "put_wall_strike": 3325.0,
            "narrative": "Negative GEX (MOMENTUM regime).",
        },
    }

    text = _message_text(format_hedging_pressure_0dte(bucket, "GC", _ts()))

    assert "<b>HEDGING PRESSURE 0DTE - GC</b>" in text
    assert "<b>Direction</b>: BEARISH" in text
    assert "<b>Score</b>: -0.31" in text
    assert "<b>Regime</b>: MOMENTUM" in text
    assert "<b>Call wall</b>: $3,360.00" in text
    assert "<b>Put wall</b>: $3,325.00" in text
    assert "Negative GEX (MOMENTUM regime)." in text
    # 0DTE post inherits the component breakdown and data-age lines.
    assert "Components" in text
    assert "Data age" in text
    # Plain text only — no emoji code points leaked into the rendered message.
    assert all(ord(ch) < 0x1F000 for ch in text)


def test_format_hedging_pressure_renders_gex_ladder():
    # The OI-basis ladder renders 5-above/5-below strikes around spot; here a
    # one-each ladder pins the header label, the K/M-scaled net GEX per side, and
    # the spot divider between the above- and below-spot rows.
    event = HedgingPressureUpdate(
        symbol="GC",
        timestamp=_ts(),
        score=0.42,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MEAN_REVERSION,
        regime_intensity=0.73,
        call_wall_strike=3360.0,
        put_wall_strike=3325.0,
        narrative="Positive GEX keeps price pinned between walls.",
    )
    ladder = {
        "basis": "oi",
        "spot": 3312.4,
        "above": [{"strike": 3350.0, "net_gex": 41.2e6}],
        "below": [{"strike": 3300.0, "net_gex": -22.0e6}],
    }

    text = _message_text(format_hedging_pressure(event, ladder=ladder))

    assert "GEX LADDER (OI)" in text
    assert "+41.2M" in text
    assert "-22.0M" in text
    # Spot divider separates the above-spot and below-spot rows.
    assert "spot 3312.40" in text
    # Plain ASCII only — no emoji code points leaked into the rendered message.
    assert all(ord(ch) < 0x1F000 for ch in text)


def _hedging_event() -> HedgingPressureUpdate:
    return HedgingPressureUpdate(
        symbol="GC",
        timestamp=_ts(),
        score=0.42,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MEAN_REVERSION,
        regime_intensity=0.73,
        call_wall_strike=3360.0,
        put_wall_strike=3325.0,
        narrative="Positive GEX keeps price pinned between walls.",
    )


def test_format_hedging_pressure_renders_gex_basis_when_volume_fallback():
    # When the engine weights GEX off volume (low OI coverage), the post flags it
    # so readers discount the walls/score as flow-derived rather than inventory.
    text = _message_text(format_hedging_pressure(_hedging_event(), gex_basis="volume_fallback"))
    assert "<b>GEX basis</b>: volume fallback (low OI)" in text


def test_format_hedging_pressure_omits_gex_basis_for_oi():
    # "oi" is the nominal basis; rendering it would be noise, so it stays absent.
    text = _message_text(format_hedging_pressure(_hedging_event(), gex_basis="oi"))
    assert "GEX basis" not in text


def test_format_hedging_pressure_omits_gex_basis_when_none():
    text = _message_text(format_hedging_pressure(_hedging_event()))
    assert "GEX basis" not in text


def test_format_hedging_pressure_0dte_surfaces_gex_basis_from_snapshot():
    bucket = {
        "snapshot": {"gex_basis": "volume_fallback"},
        "quote_count": 12,
        "hedging": {
            "score": -0.31,
            "direction": "BEARISH",
            "regime": "MOMENTUM",
            "regime_intensity": 0.55,
            "gex_regime_score": -0.20,
            "wall_gravity": -0.10,
            "zero_gamma_score": -0.05,
            "pc_trend_score": -0.08,
            "call_wall_strike": 3360.0,
            "put_wall_strike": 3325.0,
            "narrative": "Negative GEX (MOMENTUM regime).",
        },
    }

    text = _message_text(format_hedging_pressure_0dte(bucket, "GC", _ts()))

    assert "<b>GEX basis</b>: volume fallback (low OI)" in text


def test_format_weekly_macro_releases_formats_calendar_rows():
    text = _message_text(
        format_weekly_macro_releases(
            [
                {
                    "event_date": "2026-04-27",
                    "event_time": "12:30",
                    "event_name": "Core PCE Price Index m/m",
                    "forecast": "0.3%",
                    "previous": "0.4%",
                },
                {
                    "event_date": "2026-04-29",
                    "event_time": "18:00",
                    "event_name": "FOMC Statement",
                    "forecast": "-",
                    "previous": "-",
                },
            ]
        )
    )

    assert "MACRO RELEASES (THIS WEEK)" in text
    assert "<b>Event</b>: 1. Core PCE Price Index m/m" in text
    assert "<b>Event</b>: 2. FOMC Statement" in text
    assert "<b>Forecast</b>: 0.3%" in text
    assert "<b>Previous</b>: 0.4%" in text
    assert "\n\n<b>Event</b>: 2. FOMC Statement" in text
    assert "CAT" in text


def test_format_macro_release_update_includes_actual_value():
    text = _message_text(
        format_macro_release_update(
            {
                "event_date": "2026-04-27",
                "event_time": "12:30",
                "event_name": "Core PCE Price Index m/m",
                "forecast": "0.3%",
                "previous": "0.4%",
                "actual": "0.5%",
            }
        )
    )

    assert "MACRO RELEASE UPDATE" in text
    assert "<b>Event</b>: Core PCE Price Index m/m" in text
    assert "<b>Forecast</b>: 0.3%" in text
    assert "<b>Previous</b>: 0.4%" in text
    assert "<b>Actual</b>: 0.5%" in text


# ── S41: the calendar is no longer USD-only, and the cards must say so ────────


def test_macro_cards_name_the_country_that_owns_the_event():
    """FF titles the Fed's, the ECB's, the BoE's and the BoJ's events
    identically, so a card without the country cannot say whose decision it
    is — and the operator would read three "Monetary Policy Statement" lines
    as three Fed events."""
    text = _message_text(
        format_weekly_macro_releases(
            [
                {
                    "event_date": "2026-04-27",
                    "event_time": "12:30",
                    "event_name": "Monetary Policy Statement",
                    "country": "USD",
                },
                {
                    "event_date": "2026-04-28",
                    "event_time": "11:45",
                    "event_name": "Monetary Policy Statement",
                    "country": "EUR",
                },
                {
                    "event_date": "2026-04-29",
                    "event_time": "11:00",
                    "event_name": "Monetary Policy Statement",
                    "country": "GBP",
                },
            ]
        )
    )

    assert "<b>Country</b>: USD" in text
    assert "<b>Country</b>: EUR" in text
    assert "<b>Country</b>: GBP" in text


def test_macro_release_update_names_the_country_too():
    text = _message_text(
        format_macro_release_update(
            {
                "event_date": "2026-04-27",
                "event_time": "11:45",
                "event_name": "Main Refinancing Rate",
                "country": "EUR",
                "actual": "2.15%",
            }
        )
    )

    assert "<b>Country</b>: EUR" in text


def test_macro_headers_do_not_claim_the_events_are_usd():
    """Both header strings broadcast live. Under the widened scope they would
    assert an ECB/BoE/BoJ release is a USD one."""
    populated = _message_text(
        format_weekly_macro_releases(
            [
                {
                    "event_date": "2026-04-28",
                    "event_time": "11:45",
                    "event_name": "Main Refinancing Rate",
                    "country": "EUR",
                }
            ]
        )
    )
    empty = _message_text(format_weekly_macro_releases([]))

    assert "USD" not in populated
    assert "USD" not in empty
    assert "high-impact" in populated
    assert "high-impact" in empty


def test_weekly_macro_releases_flags_the_events_it_truncated():
    """The list is date-sorted, so the cap always eats the END of the week.
    S41 roughly doubled the weekly High count — silently dropping Thursday and
    Friday would make the post look complete when it is not."""
    events = [
        {
            "event_date": f"2026-04-{20 + i}",
            "event_time": "12:30",
            "event_name": f"Event {i}",
            "country": "USD",
        }
        for i in range(9)
    ]

    truncated = _message_text(format_weekly_macro_releases(events, max_items=4))
    assert "+5 more later this week (not shown)" in truncated
    assert "<b>Event</b>: 5. Event 4" not in truncated

    whole = _message_text(format_weekly_macro_releases(events, max_items=20))
    assert "more later this week" not in whole


def test_format_breaking_news_digest_lists_titles_and_links():
    text = _message_text(
        format_breaking_news_digest(
            [
                {
                    "title": "Fed official says inflation is easing",
                    "date": "2026-04-24T10:15:00+00:00",
                    "url": "https://example.com/story-1",
                },
                {
                    "title": "Treasury yields fall after data miss",
                    "date": "2026-04-24T11:05:00+00:00",
                    "url": "https://example.com/story-2",
                },
            ]
        )
    )

    assert "BREAKING NEWS" in text
    assert "Fed official says inflation is easing" in text
    assert "https://example.com/story-1" in text
    assert "Treasury yields fall after data miss" in text


# ── ARMED_SETUP advisory (Phase 1 / P1) ──────────────────────────────────────


def test_format_armed_setup_advisory_is_non_executable():
    from booksmart.telegram.formatters import format_armed_setup_advisory

    payload = {
        "direction": "LONG",
        "source_trigger": "squeeze_watch:LONG",
        "primary_p": 0.62,
        "primary_bias": "LONG",
        "invalidation": "PRICE_CLOSE:BELOW@3300",
        "alternatives": [
            {"activation": "PRICE_CLOSE:ABOVE@3320", "bias": "SHORT", "p": 0.30},
        ],
    }
    text = _message_text(format_armed_setup_advisory(payload))

    # Unmistakably non-executable: WATCHING title + disclaimer, no trade fields.
    assert "<b>ARMED SETUP — WATCHING LONG</b>" in text
    assert "Not a trade signal — watching for activation" in text
    assert "Entry" not in text and "Stop" not in text and "Target" not in text
    # D2: concise "Armed by" descriptor, never the raw directive XML.
    assert "squeeze_watch:LONG" in text
    assert "<brief_directive" not in text
    # Primary hypothesis line.
    assert "<b>Primary</b>: LONG p=0.62" in text
    # Conditional (if/then) map for each alternative.
    assert "PRICE_CLOSE:ABOVE@3320" in text
    assert "flips SHORT" in text
    assert "p=0.30" in text
    # Invalidation as "thesis dies IF …".
    assert "Thesis dies IF" in text
    assert "PRICE_CLOSE:BELOW@3300" in text


def test_format_armed_setup_advisory_minimal_payload_does_not_crash():
    from booksmart.telegram.formatters import format_armed_setup_advisory

    text = _message_text(format_armed_setup_advisory({"direction": "SHORT"}))
    assert "<b>ARMED SETUP — WATCHING SHORT</b>" in text
    assert "Not a trade signal — watching for activation" in text


# ── Plan 2 §1.7: regime Watching advisories ──────────────────────────────────


def _regime_payload(**overrides) -> dict:
    base = {
        "instrument": "GCQ6",
        "timestamp": _ts(),
        "axis": "PRICE",
        "window": "30m",
        "previous_label": "BALANCED",
        "new_label": "DRIFT_UP",
        "magnitude": 12.5,
        "vol_regime": "ELEVATED",
        "window_fill_pct": 0.91,
        "confirmed_minutes": 3,
        "kind": "ONSET",
        "direction": "LONG",
        "conjunction": {
            "C1_VOL": True,
            "C3_FLOW": True,
            "C4_BRIEF": True,
            "grade": "ALIGNED",
        },
        "message": "PRICE 30m BALANCED -> DRIFT_UP (ONSET, LONG, grade ALIGNED)",
    }
    base.update(overrides)
    return base


def test_format_regime_watch_onset_aligned():
    from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
    from booksmart.telegram.formatters import format_regime_watch_advisory

    text = _message_text(format_regime_watch_advisory(_regime_payload()))
    assert "⚡ REGIME WATCH — LONG side (30m)" in text
    assert "NOT A SIGNAL — conditions aligned; watching for a setup" in text
    # The rung is resolved, not transcribed: this line used to read "vs 20 rung"
    # with a comment claiming 20 came from PRICE_REGIME_THRESHOLDS, and the
    # #129/D118 re-seed (30m drift 20.0 -> 10.0) proved it was a stale copy.
    # The fixture's 12.5 pts now sits between the 30m drift and trend rungs, so
    # the payload is a coherent DRIFT_UP rather than one labelled below its rung.
    rung = PRICE_REGIME_THRESHOLDS["30m"]["drift"]
    assert f"Price: BALANCED → DRIFT_UP (+12.5 pts vs {rung:g} rung)" in text
    assert "Vol: ELEVATED ✓" in text
    assert "Flow: ✓" in text and "Brief: ✓" in text
    assert "Held 3 min before confirming." in text


def test_regime_watch_rung_follows_the_live_ladder_for_the_event_window(monkeypatch):
    """The rendered rung is looked up live, per event window.

    Resolving the expected value from the same dict the formatter reads would be
    tautological on its own, so this pins the behaviour underneath: swap the
    ladder (which is what ``configure_price_regime`` does in place at boot, and
    is why ES/NQ render their own rungs) and the advisory must follow — and it
    must read the EVENT's window, not a hardcoded 30m.
    """
    from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
    from booksmart.telegram.formatters import format_regime_watch_advisory

    monkeypatch.setitem(PRICE_REGIME_THRESHOLDS, "30m", {"drift": 111.0, "trend": 222.0})
    monkeypatch.setitem(PRICE_REGIME_THRESHOLDS, "1h", {"drift": 333.0, "trend": 444.0})

    text = _message_text(format_regime_watch_advisory(_regime_payload()))
    assert "vs 111 rung" in text
    text_1h = _message_text(format_regime_watch_advisory(_regime_payload(window="1h")))
    assert "vs 333 rung" in text_1h


def test_format_regime_watch_onset_watch_framing_and_cross_marks():
    from booksmart.telegram.formatters import format_regime_watch_advisory

    payload = _regime_payload(
        conjunction={
            "C1_VOL": True,
            "C3_FLOW": False,
            "C4_BRIEF": True,
            "grade": "WATCH",
        }
    )
    text = _message_text(format_regime_watch_advisory(payload))
    assert "NOT A SIGNAL — attention: displacement starting" in text
    assert "Flow: ✗" in text and "Brief: ✓" in text


def test_format_regime_reversal_uses_new_label_direction():
    from booksmart.telegram.formatters import format_regime_watch_advisory

    payload = _regime_payload(
        kind="REVERSAL",
        previous_label="TRENDING_DOWN",
        new_label="DRIFT_UP",
        direction="LONG",
        conjunction={
            "C1_VOL": True,
            "C3_FLOW": True,
            "C4_BRIEF": True,
            "grade": "ALIGNED",
        },
    )
    text = _message_text(format_regime_watch_advisory(payload))
    assert "⚡ REGIME REVERSAL — LONG side (30m)" in text
    assert "Price: TRENDING_DOWN → DRIFT_UP" in text
    assert "NOT A SIGNAL" in text


def test_format_regime_escalation_exact_one_liner():
    from booksmart.telegram.formatters import format_regime_watch_advisory

    payload = _regime_payload(
        kind="ESCALATION",
        previous_label="DRIFT_UP",
        new_label="TRENDING_UP",
        direction=None,
        conjunction=None,
    )
    text = _message_text(format_regime_watch_advisory(payload))
    # Exact sheet line first; the post-plan invariant (every advisory carries
    # NOT A SIGNAL) rides as the second line — council finding 3 resolution.
    assert text.splitlines()[0] == "TREND CONFIRMED (30m) LONG — late-entry caution"
    assert "NOT A SIGNAL" in text


def test_format_regime_vol_shift_exact_one_liner():
    from booksmart.telegram.formatters import format_regime_watch_advisory

    payload = _regime_payload(
        axis="VOL",
        kind="VOL_SHIFT",
        previous_label="ELEVATED",
        new_label="EXPANDED",
        magnitude=48.0,
        vol_regime=None,
        direction=None,
        conjunction=None,
        window="1h",
    )
    text = _message_text(format_regime_watch_advisory(payload))
    assert text.splitlines()[0] == "VOL EXPANDED (1h) — expect displacement"
    assert "NOT A SIGNAL" in text


# ── Operational formatters (wired 2026-07-26, #94) ──────────────────────────
# These seven shipped in the formatting sprint but were never called, so they had
# no tests either. Now that they are on the live delivery paths, the behaviours
# their callers depend on are pinned here. ``_message_text`` asserts
# ParseMode.HTML on the way past, which is the invariant that makes the markup
# render instead of arriving as literal tags.


def test_format_brief_fallback_alert_parses_the_real_producer_text():
    """The shape ``orchestrator.py`` actually emits must hit the PARSE branch.

    The pattern is strict (provider, model, attempt count, fallback provider and
    model), and the only in-tree fixture for this alert predates it and does not
    match — so without this test the branch that renders structured fields was
    live and uncovered.
    """
    from booksmart.telegram.formatters import format_brief_fallback_alert

    text = _message_text(
        format_brief_fallback_alert(
            "MARKET BRIEF ALERT\n\n"
            "Primary anthropic (claude-opus-5) unavailable after 3 attempts. "
            "Switched to deepseek (deepseek-v4-pro)."
        )
    )
    assert "<b>Primary</b>: anthropic (claude-opus-5)" in text
    assert "<b>Attempts</b>: 3" in text
    assert "<b>Fallback</b>: deepseek (deepseek-v4-pro)" in text


def test_format_brief_fallback_alert_does_not_repeat_the_title_when_unparsed():
    """Non-matching text echoes verbatim — minus the duplicated title.

    The producer prefixes its own ``<TYPE> ALERT`` heading, so echoing the raw
    text under the bold title printed it twice.
    """
    from booksmart.telegram.formatters import format_brief_fallback_alert

    text = _message_text(
        format_brief_fallback_alert("MARKET BRIEF ALERT\n\nWording drifted entirely.")
    )
    assert text.count("MARKET BRIEF ALERT") == 1
    assert "Wording drifted entirely." in text


def test_format_uoa_alert_survives_a_missing_conviction():
    """A ``None`` conviction must render, not raise.

    The inline text this replaced formatted ``conviction_weight`` with ``:.0%``,
    which raises TypeError on None and would have taken out the UOA broadcast.
    """
    from booksmart.telegram.formatters import format_uoa_alert

    class _Alert:
        underlying = "GC"
        headline = "Large call sweep"
        details = ""
        directional_bias = "BULLISH"
        conviction_weight = None
        timestamp = None

    text = _message_text(format_uoa_alert(_Alert()))
    assert "<b>UOA ALERT - GC</b>" in text
    assert "<b>Conviction</b>: N/A" in text


def test_format_monitoring_alert_puts_severity_in_the_header():
    from booksmart.telegram.formatters import format_monitoring_alert

    text = _message_text(format_monitoring_alert("critical", "Rithmic bridge unreachable"))
    assert "<b>MONITORING ALERT - CRITICAL</b>" in text
    assert "Rithmic bridge unreachable" in text


def test_format_monitoring_alert_names_the_product_when_given():
    """Three products share one wording; the critical chat merges all three,
    so an untagged alert cannot say which container is in trouble."""
    from booksmart.telegram.formatters import format_monitoring_alert

    text = _message_text(
        format_monitoring_alert("critical", "Options feed down", instrument="GC")
    )
    assert "<b>GC MONITORING ALERT - CRITICAL</b>" in text


def test_format_monitoring_heartbeat_omits_bridge_rows_when_absent():
    """Bridge rows are conditional — a feed with no bridge metrics shows neither.

    ``_send_heartbeat`` passes None for both when the snapshot carries no
    ``bridge.connected``, so this is the contract that keeps a non-NATS feed from
    reporting a phantom bridge at 0ms.
    """
    from booksmart.telegram.formatters import format_monitoring_heartbeat

    now = datetime(2026, 7, 26, 14, 5, tzinfo=timezone.utc)
    without = _message_text(
        format_monitoring_heartbeat(
            now, feed_status="connected", memory_mb=300.0, db_status="healthy"
        )
    )
    assert "Bridge" not in without

    with_bridge = _message_text(
        format_monitoring_heartbeat(
            now,
            feed_status="connected",
            memory_mb=300.0,
            db_status="healthy",
            bridge_state="streaming",
            bridge_heartbeat_rtt_ms=123.456,
        )
    )
    assert "STREAMING" in with_bridge
    assert "123ms" in with_bridge  # :.0f — no decimals


def test_format_watchdog_dead_man_alert_reports_staleness_and_last_seen():
    from booksmart.telegram.formatters import format_watchdog_dead_man_alert

    text = _message_text(
        format_watchdog_dead_man_alert(
            datetime(2026, 7, 26, 14, 5, tzinfo=timezone.utc),
            stale_seconds=185.4,
            last_seen="16:02:11",
        )
    )
    assert "<b>DEAD MAN TRIGGERED</b>" in text
    assert "185s" in text
    assert "16:02:11" in text
    # Parity with the inline text this formatter replaced, which led with a marker
    # glyph. Pinned because wiring the formatter up silently dropped it, and this
    # is the one alert where scannability matters most — it fires only when the
    # system is already down. The glyph is ⚠️ rather than the original 🚨 by
    # operator ruling (2026-07-26). Emoji are not banned in this project; see
    # tests/test_monitoring_db_threshold.py for the ruling that retired the ban.
    #
    # The escape includes U+FE0F deliberately: bare U+26A0 renders monochrome on
    # most clients, so dropping the selector would silently lose the yellow
    # triangle the ruling asked for while still passing a laxer assertion.
    assert text.startswith("⚠️ ")


def test_format_monitoring_started_and_stopped_carry_feed_mode_and_time():
    from booksmart.telegram.formatters import (
        format_monitoring_started,
        format_monitoring_stopped,
    )

    now = datetime(2026, 7, 26, 14, 5, tzinfo=timezone.utc)
    started = _message_text(format_monitoring_started(now, "nats"))
    assert "<b>BOOKSMART STARTED</b>" in started
    assert "<b>Feed mode</b>: nats" in started
    assert "CAT" in started

    stopped = _message_text(format_monitoring_stopped(now))
    assert "<b>BOOKSMART STOPPING</b>" in stopped
    assert "CAT" in stopped
