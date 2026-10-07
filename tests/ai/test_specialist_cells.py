"""``build_cells`` turns a cycle's context into the numbers the cards draw."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.ai.specialist_cells import build_cells
from booksmart.core.types import Side
from booksmart.indicators.delta.reward import REWARD_DELTA_FLOOR
from booksmart.indicators.large_trades.study import build_study
from booksmart.indicators.large_trades.types import LargeTradeAlert

NOW = datetime(2026, 8, 4, 16, 0, 0, tzinfo=timezone.utc)
SESSION_START = datetime(2026, 8, 3, 22, 0, 0, tzinfo=timezone.utc)


def _delta_row(delta, returns_points, fill=0.9):
    return {"delta": delta, "returns_points": returns_points, "window_fill_pct": fill}


def _delta_ctx(timeframes, **state):
    return {"delta": {"timeframes": timeframes, **state}}


def test_delta_cells_follow_the_tracker_order_and_carry_the_verdict():
    big = 5 * REWARD_DELTA_FLOOR["5m"]
    ctx = _delta_ctx(
        {
            "24h": _delta_row(10, 1.0),
            "15m": _delta_row(0, 1.0),
            "5m": _delta_row(big, -1.0),
        }
    )

    timeframes = build_cells(ctx)["cumulative_delta"]["timeframes"]

    assert [cell["tf"] for cell in timeframes] == ["5m", "15m"]
    five, fifteen = timeframes
    assert five["verdict"] == "DIVERGENT"
    assert five["below_floor"] is False
    assert five["delta"] == big
    assert five["points"] == -1.0
    assert fifteen["verdict"] == "FLAT"
    assert fifteen["below_floor"] is True


def test_a_timeframe_under_half_a_window_has_a_null_verdict():
    ctx = _delta_ctx({"5m": _delta_row(900, 3.5, fill=0.4)})

    (cell,) = build_cells(ctx)["cumulative_delta"]["timeframes"]

    assert cell["verdict"] is None
    assert cell["below_floor"] is None
    assert cell["delta"] == 900
    assert cell["points"] == 3.5


def test_session_delta_is_the_trading_days_total():
    ctx = _delta_ctx({}, full_session_cvd=-1234.0)

    cells = build_cells(ctx)

    assert cells["cumulative_delta"]["session_delta"] == -1234.0


def test_session_points_is_the_value_the_caller_passes():
    ctx = _delta_ctx({"5m": _delta_row(900, 3.5)})

    cells = build_cells(ctx, session_points=14.5)

    assert cells["cumulative_delta"]["session_points"] == 14.5


def test_session_points_is_null_when_the_caller_passes_none():
    ctx = _delta_ctx({"5m": _delta_row(900, 3.5)})

    delta_cells = build_cells(ctx)["cumulative_delta"]

    assert "session_points" in delta_cells
    assert delta_cells["session_points"] is None


def test_candle_cells_keep_the_fixed_order_and_skip_a_missing_timeframe():
    ctx = {
        "candles": {
            "timeframes": {
                "daily": {"state": "BUYERS_IN_CONTROL", "flow": "FLOW_FLAT"},
                "15m": {"state": "SELLERS_IN_CONTROL", "flow": "FLOW_WITH"},
                "1h": {"state": "BUYERS_IN_CONTROL", "flow": "FLOW_AGAINST"},
            }
        }
    }

    timeframes = build_cells(ctx)["candles"]["timeframes"]

    assert [cell["tf"] for cell in timeframes] == ["15m", "1h", "daily"]
    assert timeframes[0] == {
        "tf": "15m",
        "state": "SELLERS_IN_CONTROL",
        "flow": "FLOW_WITH",
        "lean": "DOWN",
    }


def _large_print(minutes_ago, side, volume, price=3400.0):
    return LargeTradeAlert(
        instrument="GCZ6",
        alert_timestamp=NOW - timedelta(minutes=minutes_ago),
        threshold_contracts=20,
        trade_volume=volume,
        side=Side(side),
        price=price,
        trade_id=f"t{minutes_ago}",
    )


def _large_ctx(prints, *, min_prints=3):
    study = build_study(
        list(prints),
        now=NOW,
        session_start=SESSION_START,
        last_price=3401.0,
        floor=20,
        min_prints=min_prints,
        lean_share=0.33,
        burst_gap_seconds=5.0,
    )
    return {"large_trades": {"recent_alerts": [], "study": study}}


def test_large_trade_cells_carry_one_row_per_window_in_order():
    ctx = _large_ctx(
        [
            _large_print(10, "BUY", 40),
            _large_print(45, "SELL", 25),
            _large_print(200, "BUY", 60),
        ]
    )

    cells = build_cells(ctx)["large_trades"]

    rows = cells["windows"]
    assert [row["name"] for row in rows] == ["30m", "1h", "4h", "session"]
    assert [(row["buy_count"], row["sell_count"]) for row in rows] == [
        (1, 0),
        (1, 1),
        (2, 1),
        (2, 1),
    ]
    assert [row["net_volume"] for row in rows] == [40, 15, 75, 75]
    assert cells["floor"] == 20
    assert cells["last_price"] == 3401.0


def test_large_trade_cells_name_the_window_the_read_was_taken_from():
    thin_then_full = _large_ctx(
        [
            _large_print(10, "BUY", 40),
            _large_print(100, "BUY", 40),
            _large_print(200, "BUY", 40),
        ]
    )
    one_print = _large_ctx([_large_print(45, "SELL", 25)])

    assert build_cells(thin_then_full)["large_trades"]["deciding"] == "4h"
    assert build_cells(one_print)["large_trades"]["deciding"] == "1h"
    assert build_cells(_large_ctx([]))["large_trades"]["deciding"] is None


def test_no_study_gives_no_large_trade_cells():
    assert "large_trades" not in build_cells({"large_trades": {"recent_alerts": []}})
    assert "large_trades" not in build_cells({"large_trades": {"study": "junk"}})
    assert "large_trades" not in build_cells({})


def test_no_delta_and_no_candles_gives_no_cells():
    assert build_cells({}) == {}


def test_a_malformed_ctx_gives_no_cells_and_does_not_raise():
    assert build_cells({"delta": "not a mapping", "candles": 7}) == {}
