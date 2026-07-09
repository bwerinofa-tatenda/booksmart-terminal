"""Tests for code-derived signal trigger extraction."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.signals.trigger import extract_trigger


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _minutes_ago(n: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(minutes=n)).isoformat()


# ---------------------------------------------------------------------------
# Empty / sparse context
# ---------------------------------------------------------------------------


def test_extract_trigger_none_on_empty():
    assert extract_trigger({}) is None


def test_extract_trigger_none_on_no_indicators():
    ctx = {"instrument": "GCM6", "timestamp": _now_iso()}
    assert extract_trigger(ctx) is None


# ---------------------------------------------------------------------------
# SVI regime
# ---------------------------------------------------------------------------


def test_svi_trending_long_fires_event():
    ctx = {"svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.1}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_REGIME:TRENDING_LONG" in result


def test_svi_trending_short_fires_event():
    ctx = {"svi": {"flow_regime": "TRENDING_SHORT", "signed_pressure_long": -0.3}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_REGIME:TRENDING_SHORT" in result


def test_svi_non_trending_does_not_fire_regime_event():
    ctx = {"svi": {"flow_regime": "DRIFT_NEUTRAL", "signed_pressure_long": 0.05}}
    result = extract_trigger(ctx)
    assert result is None or "SVI_REGIME" not in result


def test_svi_strong_pressure_adds_extreme():
    # NEUTRAL is not a regime-event, so strong pressure surfaces as an extreme.
    ctx = {"svi": {"flow_regime": "NEUTRAL", "signed_pressure_long": 0.35}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_PRESSURE" in result


def test_svi_drift_surfaces_pressure_not_regime():
    # DRIFT is no longer a regime-event token; strong pressure surfaces numerically.
    ctx = {"svi": {"flow_regime": "DRIFT_LONG", "signed_pressure_long": 0.32}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_REGIME:DRIFT_LONG" not in result
    assert "SVI_PRESSURE:LONG=0.32" in result


def test_svi_absorbing_fires_regime_event():
    ctx = {"svi": {"flow_regime": "ABSORBING", "signed_pressure_long": 0.1}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_REGIME:ABSORBING" in result


# ---------------------------------------------------------------------------
# Absorption
# ---------------------------------------------------------------------------


def test_absorption_broken_recent_fires_event():
    # Real producer shape: heatmap.get_absorption_at_levels rows under the
    # "absorption_at_levels" key. The BOOK verdict (level_outcome) drives the
    # trigger; the event-level outcome is a display field only (Decision D3).
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
                "price_level": 3310.3,
                "level_persistence_pct": 0.4,
                "timestamp": _minutes_ago(2),
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is not None
    # Label price is the key-level zone, not the raw absorption price_level.
    assert "ABSORPTION_BROKEN:3310.5" in result


def test_absorption_held_event_with_broken_book_fires_broken():
    # The event outcome is always HELD by construction; only level_outcome
    # distinguishes a broken level. A collapsed book (level_outcome=BROKEN) must
    # fire ABSORPTION_BROKEN even though outcome=HELD.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
                "timestamp": _minutes_ago(1),
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "ABSORPTION_BROKEN:3310.5" in result


def test_absorption_broken_old_does_not_fire_event():
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
                "timestamp": _minutes_ago(20),
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is None or "ABSORPTION_BROKEN" not in result


def test_absorption_broken_missing_timestamp_does_not_fire_event():
    # timestamp is optionally present (added by the at-levels producer). Without
    # it, recency cannot be proven, so BROKEN must NOT fire.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is None or "ABSORPTION_BROKEN" not in result


def test_absorption_held_adds_extreme():
    # Intact book (level_outcome=HELD) fires HELD as before.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_price_zone": 3300.0,
                "level_persistence_pct": 0.85,
                "timestamp": _minutes_ago(1),
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "ABSORPTION_HELD:3300.0" in result


def test_absorption_collapsed_book_does_not_fire_held():
    # A collapsed book (level_outcome=BROKEN) must NOT surface ABSORPTION_HELD,
    # even though the event outcome is HELD by construction.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3300.0,
                "level_persistence_pct": 0.85,
                "timestamp": _minutes_ago(1),
            }
        ]
    }
    result = extract_trigger(ctx)
    assert result is None or "ABSORPTION_HELD" not in result


def test_absorption_held_ranks_by_level_persistence_pct():
    # Two HELD levels; the higher level_persistence_pct ranks first among the
    # extremes (events list is empty, so extremes drive the output).
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_price_zone": 3300.0,
                "level_persistence_pct": 0.30,
            },
            {
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_price_zone": 3320.0,
                "level_persistence_pct": 0.90,
            },
        ]
    }
    result = extract_trigger(ctx)
    assert result is not None
    parts = result.split(" + ")
    assert parts[0] == "ABSORPTION_HELD:3320.0"


# ---------------------------------------------------------------------------
# Program
# ---------------------------------------------------------------------------


def test_fresh_program_fires_event():
    ctx = {"program": {"regime": "BUY_PROGRAM", "duration_seconds": 300.0}}
    result = extract_trigger(ctx)
    assert result is not None
    assert "PROGRAM_FRESH:BUY_5min" in result


def test_stale_program_adds_extreme_not_event():
    ctx = {"program": {"regime": "SELL_PROGRAM", "duration_seconds": 2100.0}}
    result = extract_trigger(ctx)
    assert result is None or "PROGRAM_FRESH" not in result


def test_fresh_program_from_production_context():
    """Test using the actual dict shape from DetectionManager.get_current_state()."""
    ctx = {"program": {
        "instrument": "GCM6",
        "regime": "BUY_PROGRAM",
        "since": _minutes_ago(5),
        "cumulative_volume": 1500,
        "duration_seconds": 300.0,
        "signal_horizon": "SESSION",
        "window_seconds": 300.0,
        "window_fill_pct": 1.0,
    }}
    result = extract_trigger(ctx)
    assert result is not None
    assert "PROGRAM_FRESH:BUY_5min" in result


def test_stale_program_from_production_context():
    ctx = {"program": {
        "instrument": "GCM6",
        "regime": "SELL_PROGRAM",
        "since": _minutes_ago(35),
        "cumulative_volume": 5000,
        "duration_seconds": 2100.0,
        "signal_horizon": "STRUCTURAL",
        "window_seconds": 2100.0,
        "window_fill_pct": 1.0,
    }}
    result = extract_trigger(ctx)
    assert result is None or "PROGRAM_FRESH" not in result
    assert result is not None
    assert "PROGRAM_ACTIVE:SELL_35min" in result


def test_neutral_program_does_not_fire():
    ctx = {"program": {
        "instrument": "GCM6",
        "regime": "NEUTRAL",
        "since": None,
        "cumulative_volume": 0,
        "duration_seconds": 0.0,
        "signal_horizon": "TACTICAL",
        "window_seconds": 0.0,
        "window_fill_pct": 0.0,
    }}
    result = extract_trigger(ctx)
    assert result is None or "PROGRAM" not in result


# ---------------------------------------------------------------------------
# Multiple indicators combine
# ---------------------------------------------------------------------------


def test_multiple_events_combined():
    ctx = {
        "svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.4},
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3315.0,
                "timestamp": _minutes_ago(1),
            }
        ],
        "program": {"direction": "BUY", "age_minutes": 3},
    }
    result = extract_trigger(ctx)
    assert result is not None
    parts = result.split(" + ")
    assert len(parts) >= 2
    assert "SVI_REGIME:TRENDING_LONG" in parts or any("SVI" in p for p in parts)
    assert any("ABSORPTION_BROKEN" in p for p in parts)


def test_event_cap_at_three():
    ctx = {
        "svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.4},
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3315.0,
                "timestamp": _minutes_ago(1),
            },
        ],
        "program": {"direction": "BUY", "age_minutes": 3},
        "large_trades": {
            "recent_alerts": [
                {"side": "BUY", "trade_volume": 25},
            ]
        },
    }
    result = extract_trigger(ctx)
    assert result is not None
    parts = result.split(" + ")
    assert len(parts) <= 3


# ---------------------------------------------------------------------------
# Large trades
# ---------------------------------------------------------------------------


def test_large_trade_alert_fires_event():
    ctx = {
        "large_trades": {
            "recent_alerts": [{"side": "sell", "trade_volume": 30}]
        }
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "LARGE_TRADE:SELL:30" in result


def test_large_trade_uses_newest_alert():
    # recent_alerts is append-ordered oldest->newest; the label must reflect the
    # NEWEST alert (the tail), not the oldest.
    ctx = {
        "large_trades": {
            "recent_alerts": [
                {"side": "BUY", "trade_volume": 21},
                {"side": "SELL", "trade_volume": 44},
                {"side": "BUY", "trade_volume": 80},
            ]
        }
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "LARGE_TRADE:BUY:80" in result


# ---------------------------------------------------------------------------
# Heatmap dynamics (stacking / pulling)
# ---------------------------------------------------------------------------


def test_stacking_at_key_level_fires_event():
    # F18: stacking at a key level is now an EVENT (symmetric with pulling),
    # not an extremes-only entry.
    ctx = {
        "heatmap_dynamics": {
            "active_stacking": [{"at_key_level": True, "price": 3312.0}],
        }
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "STACKING_AT_LEVEL:3312.0" in result


def test_pulling_at_key_level_fires_event():
    ctx = {
        "heatmap_dynamics": {
            "active_pulling": [{"at_key_level": True, "price": 3308.0}],
        }
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "PULLING_AT_LEVEL:3308.0" in result


# ---------------------------------------------------------------------------
# Fallback to extremes only
# ---------------------------------------------------------------------------


def test_fallback_to_extremes_when_no_events():
    ctx = {
        "svi": {"flow_regime": "DRIFT_NEUTRAL", "signed_pressure_long": 0.30},
    }
    result = extract_trigger(ctx)
    assert result is not None
    assert "SVI_PRESSURE" in result


# ---------------------------------------------------------------------------
# SQUEEZE_SETUP annotation trigger (Phase F)
# ---------------------------------------------------------------------------


def test_squeeze_setup_fires_when_armed_and_no_other_event():
    # An armed watch with no fresh event yields the SQUEEZE_SETUP token alone.
    result = extract_trigger({"instrument": "GCM6"}, squeeze_watch="LONG")
    assert result == "SQUEEZE_SETUP:LONG"


def test_squeeze_setup_short_direction():
    result = extract_trigger({"instrument": "GCM6"}, squeeze_watch="SHORT")
    assert result == "SQUEEZE_SETUP:SHORT"


def test_squeeze_watch_none_yields_previous_behavior():
    # NONE / absent leaves the trigger output identical to the un-armed path.
    ctx = {"svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.1}}
    baseline = extract_trigger(ctx)
    assert extract_trigger(ctx, squeeze_watch="NONE") == baseline
    assert extract_trigger(ctx, squeeze_watch=None) == baseline
    assert "SQUEEZE_SETUP" not in (baseline or "")


def test_squeeze_setup_outranks_svi_and_program():
    # SQUEEZE_SETUP ranks ABOVE the PROGRAM/SVI annotation triggers — it must be
    # the primary token even though SVI/PROGRAM events are present.
    ctx = {
        "svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.1},
        "program": {"regime": "BUY_PROGRAM", "duration_seconds": 300.0},
    }
    result = extract_trigger(ctx, squeeze_watch="LONG")
    assert result is not None
    parts = result.split(" + ")
    assert parts[0] == "SQUEEZE_SETUP:LONG"
    assert any("SVI_REGIME:TRENDING_LONG" in p for p in parts)
    assert any("PROGRAM_FRESH" in p for p in parts)


def test_fresh_absorption_broken_outranks_squeeze_setup():
    # A fresh ABSORPTION_BROKEN event outranks the standing setup state.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3315.0,
                "timestamp": _minutes_ago(1),
            }
        ],
        "program": {"regime": "BUY_PROGRAM", "duration_seconds": 300.0},
    }
    result = extract_trigger(ctx, squeeze_watch="LONG")
    assert result is not None
    parts = result.split(" + ")
    assert parts[0] == "ABSORPTION_BROKEN:3315.0"
    # SQUEEZE_SETUP sits below absorption but above PROGRAM.
    assert parts.index("SQUEEZE_SETUP:LONG") < parts.index(
        next(p for p in parts if p.startswith("PROGRAM"))
    )


def test_fresh_level_reaction_outranks_squeeze_setup():
    # An S1/S2/S3 level-reaction confirmation outranks the standing setup state:
    # SQUEEZE_SETUP is inserted strictly AFTER the level-reaction token. (SVI's
    # pre-existing top-of-list placement is unchanged — out of scope for Phase F.)
    ctx = {
        "level_reaction": {
            "last_confirmation": {
                "scenario": "S1_CONFIRMED",
                "price": 3310.5,
                "timestamp": _now_iso(),
            }
        },
        "program": {"regime": "BUY_PROGRAM", "duration_seconds": 300.0},
    }
    result = extract_trigger(ctx, squeeze_watch="SHORT")
    assert result is not None
    parts = result.split(" + ")
    assert parts[0] == "S1_REVERSAL@3310.5"
    # SQUEEZE_SETUP sits below the level-reaction token but above PROGRAM.
    assert parts.index("S1_REVERSAL@3310.5") < parts.index("SQUEEZE_SETUP:SHORT")
    assert parts.index("SQUEEZE_SETUP:SHORT") < parts.index(
        next(p for p in parts if p.startswith("PROGRAM"))
    )


def test_squeeze_setup_unknown_direction_adds_nothing():
    ctx = {"svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.1}}
    result = extract_trigger(ctx, squeeze_watch="MAYBE")
    assert result is not None
    assert "SQUEEZE_SETUP" not in result


def test_squeeze_setup_lowercase_direction_normalized():
    result = extract_trigger({"instrument": "GCM6"}, squeeze_watch="long")
    assert result == "SQUEEZE_SETUP:LONG"


def test_squeeze_setup_below_svi_only_when_outranking_event_present():
    # Realizable contract: events are append-ordered by check, so SVI renders
    # first whenever an outranking fresh event co-exists; SQUEEZE_SETUP lands
    # after that event (below SVI positionally). Without such an event,
    # SQUEEZE_SETUP renders above SVI (see test_squeeze_setup_outranks_svi...).
    ctx = {
        "svi": {"flow_regime": "TRENDING_LONG", "signed_pressure_long": 0.1},
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3315.0,
                "timestamp": _minutes_ago(1),
            }
        ],
    }
    result = extract_trigger(ctx, squeeze_watch="LONG")
    parts = result.split(" + ")
    assert parts == [
        "SVI_REGIME:TRENDING_LONG",
        "ABSORPTION_BROKEN:3315.0",
        "SQUEEZE_SETUP:LONG",
    ]


def test_squeeze_setup_does_not_suppress_absorption_held():
    # HELD outranks SQUEEZE_SETUP (archetype D's trap evidence): with no fresh
    # events, the armed watch must not mask the held level — it is promoted
    # ahead of the squeeze token instead.
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_price_zone": 3300.0,
                "level_persistence_pct": 0.85,
                "timestamp": _minutes_ago(1),
            }
        ]
    }
    result = extract_trigger(ctx, squeeze_watch="LONG")
    assert result == "ABSORPTION_HELD:3300.0 + SQUEEZE_SETUP:LONG"


def test_squeeze_setup_held_promotion_only_when_no_fresh_events():
    # With a fresh event present, HELD stays in the extremes pool exactly as
    # before the squeeze feature (pool semantics unchanged — no scope creep).
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "HELD",
                "level_price_zone": 3300.0,
                "level_persistence_pct": 0.85,
                "timestamp": _minutes_ago(1),
            }
        ],
        "program": {"regime": "BUY_PROGRAM", "duration_seconds": 300.0},
    }
    result = extract_trigger(ctx, squeeze_watch="LONG")
    parts = result.split(" + ")
    assert parts[0] == "SQUEEZE_SETUP:LONG"
    assert "ABSORPTION_HELD" not in result
