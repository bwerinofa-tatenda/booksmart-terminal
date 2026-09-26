"""The first screen's session features (tasks/first-screen-2026-09-25.md, P3).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_data import MinuteBar

features = importlib.import_module("scripts.first_screen_features")

ET = ZoneInfo("America/New_York")
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)
SWAPPED = {"BUYERS": "SELLERS", "SELLERS": "BUYERS", "LOW": "HIGH", "HIGH": "LOW"}


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _session(bars_by_minute, contract="GCZ6"):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return features.Session(date(2026, 7, 20), contract, START, tuple(grid))


def _slot_values(value):
    return {metric: [[value] for _ in range(46)] for metric in features.METRICS}


def _other_side(state):
    return "_".join(SWAPPED.get(word, word) for word in state.split("_"))


def _trend_inputs(ret, delta):
    empty = [None] * 1380
    r60, d60 = list(empty), list(empty)
    r60[45], d60[45] = ret, delta
    median = {"d15": [None] * 46, "d60": [100.0] * 46, "r60": [1.0] * 46, "rng60": [None] * 46}
    return features.Features(empty, empty, d60, r60, empty), features.Norms(median, median)


def test_build_session_places_bars_by_minute_and_leaves_out_the_break():
    bars = [_bar(m, 1.0, 1.0, 1.0, 1.0) for m in (0, 5, 1379, 1410)]
    session = features.build_session(date(2026, 7, 20), "GCZ6", bars, ET)
    assert (session.start, len(session.bars)) == (START, 1380)
    assert [m for m, bar in enumerate(session.bars) if bar is not None] == [0, 5, 1379]


def test_rolling_values_need_both_end_bars():
    grid = [None] * 30
    for m in range(23):
        if m != 7:
            grid[m] = _bar(m, float(m), m + 1.0, m - 1.0, m + 0.5, delta=1.0)
    delta, ret, rng = features.rolling(grid, 15)
    assert (delta[14], ret[14], rng[14]) == (14.0, 14.5, 16.0)
    assert delta[22] == 15.0
    assert [delta[m] for m in (13, 21, 23)] == [None, None, None]


def test_mirror_negates_prices_swaps_the_extremes_and_negates_delta():
    session = _session({3: _bar(3, 100.0, 101.0, 99.0, 100.5, volume=7.0, delta=4.0)})
    flipped = features.mirror(session)
    bar = flipped.bars[3]
    assert (bar.open, bar.high, bar.low, bar.close) == (-100.0, -99.0, -101.0, -100.5)
    assert (bar.volume, bar.delta, bar.at) == (7.0, -4.0, START + timedelta(minutes=3))
    assert flipped.bars[4] is None


def test_nearest_rank_is_integer_and_needs_twenty_values():
    values = [float(v) for v in range(20, 0, -1)]
    assert (features.nearest_rank(values, 50), features.nearest_rank(values, 90)) == (10.0, 18.0)
    assert features.nearest_rank(values[:19], 50) is None


def test_norms_come_from_the_twenty_sessions_before_k():
    history = [_slot_values(float(i + 1)) for i in range(21)]
    norms = features.norms_for(features.prior_window(history, 20))
    for metric in features.METRICS:
        assert (norms.median[metric][0], norms.p90[metric][45]) == (10.0, 18.0)
    with pytest.raises(ValueError, match="fewer than 20"):
        features.prior_window(history, 19)


def test_slot_values_hold_absolute_defined_values_by_slot():
    series = [None] * 1380
    series[0], series[29], series[31] = -3.0, 2.0, 5.0
    empty = [None] * 1380
    grouped = features.slot_values(features.Features(series, empty, empty, empty, empty))
    assert (grouped["d15"][0], grouped["d15"][1], grouped["d60"][0]) == ([3.0, 2.0], [5.0], [])


def test_candle_aggregates_the_present_bars():
    grid = [None] * 20
    grid[5] = _bar(5, 10.0, 12.0, 9.0, 11.0, volume=3.0, delta=2.0)
    grid[7] = _bar(7, 11.0, 13.0, 10.0, 12.5, volume=4.0, delta=-5.0)
    assert features.candle(grid, 5, 5) == features.Candle(5, 10.0, 13.0, 9.0, 12.5, 7.0, -3.0)
    assert (features.candle(grid, 10, 5), features.candle(grid, -5, 5)) == (None, None)


@pytest.mark.parametrize(
    ("ohlc", "state"),
    [
        ((100.0, 100.0, 100.0, 100.0), "NO_CONTROL"),
        ((100.6, 101.0, 99.0, 100.9), "BUYERS_DEFENDED_LOW"),
        ((99.4, 101.0, 99.0, 99.1), "SELLERS_DEFENDED_HIGH"),
        ((100.0, 101.0, 99.0, 100.2), "NO_CONTROL"),
        ((100.0, 101.0, 99.0, 100.0), "NO_CONTROL"),
        ((99.1, 101.0, 99.0, 100.9), "BUYERS_IN_CONTROL"),
        ((99.0, 101.0, 99.0, 100.0), "BUYERS_PUSHED_BACK"),
        ((99.6, 101.0, 99.0, 100.4), "BUYERS_LEAN"),
        ((100.9, 101.0, 99.0, 99.1), "SELLERS_IN_CONTROL"),
        ((101.0, 101.0, 99.0, 100.0), "SELLERS_PUSHED_BACK"),
        ((100.4, 101.0, 99.0, 99.6), "SELLERS_LEAN"),
    ],
)
def test_shape_follows_v1_and_the_mirror_reads_the_other_side(ohlc, state):
    o, h, lo, c = ohlc
    assert features.shape(features.Candle(0, o, h, lo, c, 1.0, 0.0)) == state
    assert features.shape(features.Candle(0, -o, -lo, -h, -c, 1.0, 0.0)) == _other_side(state)


def test_flow_reads_delta_against_the_side_not_the_colour():
    red = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 100.0, 10.0)
    assert (features.flow(red, "LONG"), features.flow(red, "SHORT")) == ("WITH", "AGAINST")
    thin = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 100.0, 1.0)
    empty = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 0.0, 0.0)
    assert (features.flow(thin, "LONG"), features.flow(empty, "SHORT")) == ("FLAT", "FLAT")


def test_vwap_reads_only_bars_before_t0():
    bars = {m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(10)}
    bars[10] = _bar(10, 200.0, 200.0, 200.0, 200.0, volume=10.0)
    assert features.references(_session(bars), None, 10, 930) == [100.0]


def test_vwap_weights_the_typical_price_by_volume():
    bars = {0: _bar(0, 100.0, 106.0, 100.0, 100.0), 1: _bar(1, 99.0, 99.0, 99.0, 99.0, volume=3.0)}
    assert features.references(_session(bars), None, 2, 930) == [pytest.approx(99.75)]


def test_overnight_and_ib_levels_appear_once_they_are_known():
    bars = {m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(1100)}
    bars[100] = _bar(100, 100.0, 105.0, 100.0, 100.0)
    bars[200] = _bar(200, 100.0, 100.0, 95.0, 100.0)
    bars[950] = _bar(950, 100.0, 107.0, 100.0, 100.0)
    bars[960] = _bar(960, 100.0, 100.0, 98.0, 100.0)
    session = _session(bars)
    levels = {t0: features.references(session, None, t0, 930) for t0 in (929, 930, 989, 990)}
    assert [len(levels[t0]) for t0 in (929, 930, 989, 990)] == [1, 3, 3, 5]
    assert levels[990][1:] == [105.0, 95.0, 107.0, 98.0]
    assert levels[990][0] == pytest.approx(100.0, abs=0.01)


def test_prior_extremes_count_only_on_the_same_contract():
    today = _session({m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(10)})
    prior = {0: _bar(0, 100.0, 120.0, 100.0, 100.0), 5: _bar(5, 100.0, 100.0, 80.0, 100.0)}
    same, other = _session(prior), _session(prior, contract="GCQ6")
    assert features.references(today, same, 10, 930) == [100.0, 120.0, 80.0]
    assert features.references(today, other, 10, 930) == [100.0]


@pytest.mark.parametrize(
    ("ret", "delta", "side"),
    [
        (1.0, 100.0, "LONG"),
        (-2.0, -150.0, "SHORT"),
        (0.9, 100.0, None),
        (1.0, 99.0, None),
        (1.0, -100.0, None),
        (None, 100.0, None),
    ],
)
def test_trend_side_needs_both_signs_and_both_sizes(ret, delta, side):
    feats, norms = _trend_inputs(ret, delta)
    assert features.trend_side(feats, norms, 45) == side


def test_trend_side_is_none_before_the_session_and_without_a_norm():
    feats, norms = _trend_inputs(1.0, 100.0)
    assert features.trend_side(feats, norms, -1) is None
    norms.median["r60"][1] = None
    assert features.trend_side(feats, norms, 45) is None


def test_cash_open_is_minute_930_for_every_product():
    minutes = [features.cash_open_minute(get_product(p).market_hours) for p in ("GC", "ES", "NQ")]
    assert minutes == [930, 930, 930]
