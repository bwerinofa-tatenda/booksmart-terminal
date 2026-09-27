"""Closed-candle model: aggregation, shape, state, flow and relation."""

from __future__ import annotations

import pytest
from booksmart.indicators.candles.model import (
    Candle,
    aggregate,
    build_candles,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar


def _candle(o, hi, lo, c, *, volume=1000, delta=0):
    return Candle(
        timeframe="30m",
        start_epoch=0,
        end_epoch=1800,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        delta=delta,
        bar_count=30,
    )


def _bar(epoch, o, hi, lo, c, *, volume=10, bid=5, ask=5):
    return Bar(
        epoch=epoch,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        bid_volume=bid,
        ask_volume=ask,
        num_trades=1,
        source=SOURCE_LIVE,
    )


def _minute_bars(minutes):
    return [_bar(i * 60, 100 + i, 101 + i, 100 + i, 101 + i) for i in range(minutes)]


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((100, 110, 99, 109), "BUYERS_IN_CONTROL"),
        ((109, 110, 99, 100), "SELLERS_IN_CONTROL"),
        ((108, 110, 100, 109), "BUYERS_DEFENDED_LOW"),
        ((102, 110, 100, 101), "SELLERS_DEFENDED_HIGH"),
        ((105, 110, 100, 106), "NO_CONTROL"),
        ((100, 110, 100, 106), "BUYERS_PUSHED_BACK"),
        ((110, 110, 100, 104), "SELLERS_PUSHED_BACK"),
        ((102, 110, 100, 107), "BUYERS_LEAN"),
        ((108, 110, 100, 103), "SELLERS_LEAN"),
    ],
)
def test_candle_state_by_shape(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected}, got {state}"


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((101, 105, 100, 104), "BUYERS_IN_CONTROL"),  # body share exactly 0.60
        ((101, 104, 100, 102), "NO_CONTROL"),  # body share exactly 0.25
        ((105, 110, 100, 108), "BUYERS_DEFENDED_LOW"),  # lower wick exactly 0.50
        ((110, 200, 100, 167), "BUYERS_PUSHED_BACK"),  # upper wick exactly 0.33
        ((100, 200, 100, 167), "BUYERS_IN_CONTROL"),  # close location exactly 0.67
    ],
)
def test_candle_state_on_each_threshold(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected} on the boundary, got {state}"


def test_a_zero_range_candle_has_no_shape_and_no_control():
    flat = _candle(100, 100, 100, 100)
    assert shape_of(flat) is None
    assert classify_candle(None) == "NO_CONTROL"
    assert flow_state(flat, None) == "FLOW_FLAT"


def test_shape_shares_sum_to_one():
    shape = shape_of(_candle(102, 110, 100, 107))
    total = shape.body_share + shape.upper_wick_share + shape.lower_wick_share
    assert total == pytest.approx(1.0, abs=1e-9)
    assert shape.close_location == pytest.approx(0.7, abs=1e-9)
    assert shape.direction == 1


@pytest.mark.parametrize(
    ("ohlc", "volume", "delta", "expected"),
    [
        ((100, 110, 99, 109), 1000, 50, "FLOW_WITH"),
        ((100, 110, 99, 109), 1000, -50, "FLOW_AGAINST"),
        ((109, 110, 99, 100), 1000, -50, "FLOW_WITH"),
        ((109, 110, 99, 100), 1000, 50, "FLOW_AGAINST"),
        ((100, 110, 99, 109), 1000, 10, "FLOW_FLAT"),
        ((100, 110, 99, 109), 100, 2, "FLOW_WITH"),  # share exactly 0.02
        ((100, 110, 99, 109), 0, 0, "FLOW_FLAT"),
    ],
)
def test_flow_state_reads_the_candles_own_delta(ohlc, volume, delta, expected):
    candle = _candle(*ohlc, volume=volume, delta=delta)
    got = flow_state(candle, shape_of(candle))
    assert got == expected, f"delta {delta} of {volume} on {ohlc}: expected {expected}, got {got}"


def test_delta_is_bid_volume_minus_ask_volume():
    bars = [_bar(i * 60, 100, 101, 99, 100, bid=8, ask=3) for i in range(30)]
    candle = aggregate(bars, "30m", 0, 1800)
    assert candle.delta == 150, "bid_volume is the BUY aggressor, so delta is bid minus ask"


def test_aggregate_reads_open_and_close_by_time_not_by_list_order():
    bars = list(reversed(_minute_bars(30)))
    candle = aggregate(bars, "30m", 0, 1800)
    assert (candle.open, candle.close) == (100.0, 130.0)
    assert (candle.high, candle.low) == (130.0, 100.0)
    assert candle.volume == 300
    assert candle.bar_count == 30


def test_aggregate_excludes_the_bar_keyed_on_the_end_edge():
    bars = [*_minute_bars(30), _bar(1800, 999, 999, 999, 999)]
    assert aggregate(bars, "30m", 0, 1800).high == 130.0


def test_aggregate_refuses_a_candle_under_half_covered():
    assert aggregate(_minute_bars(14), "30m", 0, 1800) is None
    assert aggregate(_minute_bars(15), "30m", 0, 1800) is not None
    assert aggregate([], "30m", 0, 1800) is None


def test_a_23_hour_day_ends_in_a_three_hour_4h_candle():
    bars = _minute_bars(23 * 60)
    four = build_candles(bars, "4h", 0, 23 * 3600)
    assert len(four) == 6
    assert (four[-1].start_epoch, four[-1].end_epoch) == (20 * 3600, 23 * 3600)
    assert len(build_candles(bars, "30m", 0, 23 * 3600)) == 46
    assert len(build_candles(bars, "1h", 0, 23 * 3600)) == 23
    daily = build_candles(bars, "daily", 0, 23 * 3600)
    assert [(c.open, c.close) for c in daily] == [(100.0, 100.0 + 23 * 60)]


def test_build_day_drops_a_candle_that_closes_after_the_cutoff():
    day = build_day(_minute_bars(45), 0, 23 * 3600, 1800)
    assert [c.end_epoch for c in day["30m"]] == [1800]
    assert day["daily"] == []
    uncut = build_day(_minute_bars(45), 0, 23 * 3600, None)
    assert [c.end_epoch for c in uncut["30m"]] == [1800, 3600]


@pytest.mark.parametrize(
    ("state", "lean"),
    [
        ("BUYERS_IN_CONTROL", "UP"),
        ("BUYERS_DEFENDED_LOW", "UP"),
        ("BUYERS_LEAN", "UP"),
        ("SELLERS_IN_CONTROL", "DOWN"),
        ("SELLERS_DEFENDED_HIGH", "DOWN"),
        ("SELLERS_LEAN", "DOWN"),
        ("NO_CONTROL", "NONE"),
        ("BUYERS_PUSHED_BACK", "NONE"),
        ("SELLERS_PUSHED_BACK", "NONE"),
    ],
)
def test_lean_of_each_candle_state(state, lean):
    assert lean_of(state) == lean


@pytest.mark.parametrize(
    ("long_lean", "short_lean", "relation"),
    [
        ("UP", "UP", "BUYERS_HOLD_BOTH"),
        ("DOWN", "DOWN", "SELLERS_HOLD_BOTH"),
        ("UP", "DOWN", "CORRECTION_AGAINST_BUYERS"),
        ("DOWN", "UP", "CORRECTION_AGAINST_SELLERS"),
        ("UP", "NONE", "PAUSE_UNDER_BUYERS"),
        ("DOWN", "NONE", "PAUSE_UNDER_SELLERS"),
        ("NONE", "UP", "BUYERS_STEPPING_IN"),
        ("NONE", "DOWN", "SELLERS_STEPPING_IN"),
        ("NONE", "NONE", "NO_CONTROL"),
    ],
)
def test_relation_names_how_the_short_candle_sits_in_the_long_one(
    long_lean, short_lean, relation
):
    assert relate(long_lean, short_lean) == relation


def test_size_ratio_is_range_over_the_mean_of_the_last_ten():
    prior = [_candle(100, 1100, 100, 600), *[_candle(100, 110, 100, 105)] * 10]
    assert size_ratio(_candle(100, 120, 100, 110), prior) == pytest.approx(2.0, abs=1e-9)


def test_size_ratio_is_none_with_fewer_than_ten_prior_candles():
    assert size_ratio(_candle(100, 120, 100, 110), [_candle(100, 110, 100, 105)] * 9) is None


def test_range_per_delta_is_none_without_net_flow():
    assert range_per_delta(_candle(100, 110, 100, 105, delta=0)) is None
    assert range_per_delta(_candle(100, 110, 100, 105, delta=-50)) == pytest.approx(
        0.2, abs=1e-9
    )
