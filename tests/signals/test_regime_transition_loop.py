"""Plan 2 Commit B wiring tests (tasks/regime-transitions-build-sheet.md §B.4).

Covers: RegimeTransition -> row conversion round-trip into the
``regime_transitions`` table (bd_session, no second subscriber involved), the
pure per-tick minute-dedup gate, flag-off short-circuit, and
``DeltaTracker.get_regime_ladder`` forcing both include-flags while filtering
to the monitored windows/keys.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import select

from booksmart.core.booksmart_data_models import BdRegimeTransitionModel
from booksmart.core.models import regime_transition_to_row_dict
from booksmart.core.types import RegimeTransition
from booksmart.indicators.delta.tracker import DeltaTracker
from booksmart.main import _regime_tick_due

_TS = datetime(2026, 7, 8, 16, 13, tzinfo=timezone.utc)


def _event(**overrides) -> RegimeTransition:
    base = {
        "instrument": "GCQ6",
        "timestamp": _TS,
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
            "C4_BRIEF": False,
            "grade": "WATCH",
        },
        "message": "PRICE 30m BALANCED -> DRIFT_UP (ONSET, LONG, grade WATCH)",
    }
    base.update(overrides)
    return RegimeTransition(**base)


def _utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


# ── row conversion round-trip ────────────────────────────────────────────────


async def test_row_conversion_round_trips_into_table(bd_session):
    evt = _event()
    row = regime_transition_to_row_dict(evt, advisory_sent=False)

    async with bd_session.get_bd_session() as db:
        db.add(BdRegimeTransitionModel(**row))
        await db.commit()

    async with bd_session.get_bd_session() as db:
        got = (await db.execute(select(BdRegimeTransitionModel))).scalars().one()

    assert _utc(got.created_at) == evt.timestamp
    assert got.instrument == "GCQ6"
    assert (got.axis, got.window) == ("PRICE", "30m")
    assert (got.previous_label, got.new_label) == ("BALANCED", "DRIFT_UP")
    assert got.kind == "ONSET"
    assert got.magnitude == 12.5
    assert got.vol_regime == "ELEVATED"
    assert got.window_fill_pct == 0.91
    assert got.confirmed_minutes == 3
    assert got.grade == "WATCH"
    assert json.loads(got.conjunction_json) == evt.conjunction
    assert got.advisory_sent is False
    # §1.8: direction/message are intentionally NOT columns.
    cols = {c.name for c in BdRegimeTransitionModel.__table__.columns}
    assert "direction" not in cols and "message" not in cols


async def test_vol_shift_row_has_null_grade_and_conjunction(bd_session):
    evt = _event(
        axis="VOL",
        previous_label="QUIET",
        new_label="EXPANDED",
        kind="VOL_SHIFT",
        magnitude=48.0,
        vol_regime=None,
        direction=None,
        conjunction=None,
        message="VOL 30m QUIET -> EXPANDED (VOL_SHIFT)",
    )
    row = regime_transition_to_row_dict(evt, advisory_sent=True)
    assert row["grade"] is None and row["conjunction_json"] is None

    async with bd_session.get_bd_session() as db:
        db.add(BdRegimeTransitionModel(**row))
        await db.commit()
        got = (await db.execute(select(BdRegimeTransitionModel))).scalars().one()
        assert got.kind == "VOL_SHIFT"
        assert got.grade is None
        assert got.conjunction_json is None
        assert got.advisory_sent is True


# ── per-tick gate (pure function) ────────────────────────────────────────────


def test_regime_tick_due_minute_dedup():
    # Boot: first open+enabled tick is due.
    assert _regime_tick_due(
        enabled=True, market_open=True, last_minute=None, now_epoch=600.0
    ) == (True, 10)
    # Same wall-clock minute -> not due (two evaluations in one minute = one call).
    assert _regime_tick_due(
        enabled=True, market_open=True, last_minute=10, now_epoch=630.0
    ) == (False, 10)
    # New minute -> due again.
    assert _regime_tick_due(
        enabled=True, market_open=True, last_minute=10, now_epoch=660.0
    ) == (True, 11)


def test_regime_tick_due_flag_off_means_zero_detector_calls():
    # Disabled: never due, regardless of minute progression.
    for epoch in (600.0, 660.0, 720.0):
        assert _regime_tick_due(
            enabled=False, market_open=True, last_minute=None, now_epoch=epoch
        ) == (False, None)


def test_regime_tick_due_market_closed_freezes():
    assert _regime_tick_due(
        enabled=True, market_open=False, last_minute=7, now_epoch=600.0
    ) == (False, 7)


# ── get_regime_ladder ────────────────────────────────────────────────────────


def _fake_state_row() -> dict:
    return {
        "price_regime": "BALANCED",
        "vol_regime": "QUIET",
        "returns_points": 1.25,
        "range_points": 3.5,
        "window_fill_pct": 0.5,
        "delta": 123,
        "buy_volume": 10,
        "signal_horizon": "SESSION",
    }


def test_get_regime_ladder_forces_flags_and_filters_windows_and_keys():
    tracker = DeltaTracker.__new__(DeltaTracker)  # no __init__: pure seam test
    captured: dict = {}

    def fake_compute_state(
        instrument: str,
        *,
        include_price_regime: bool = False,
        include_vol_regime: bool = False,
    ) -> dict:
        captured["instrument"] = instrument
        captured["flags"] = (include_price_regime, include_vol_regime)
        return {
            "instrument": instrument,
            "timeframes": {
                w: dict(_fake_state_row())
                for w in ("5m", "10m", "15m", "30m", "1h", "4h")
            },
            "session_cvd": 0,
            "last_price": None,
        }

    tracker._compute_state = fake_compute_state
    ladder = tracker.get_regime_ladder("GCQ6")

    # Both include-flags forced True — never the stored prompt flags.
    assert captured["flags"] == (True, True)
    assert captured["instrument"] == "GCQ6"
    # Only the monitored windows, only the five detector keys.
    assert set(ladder.keys()) == {"15m", "30m", "1h"}
    for row in ladder.values():
        assert set(row.keys()) == {
            "price_regime",
            "vol_regime",
            "returns_points",
            "range_points",
            "window_fill_pct",
        }
    assert ladder["30m"]["returns_points"] == 1.25
    assert ladder["1h"]["range_points"] == 3.5
