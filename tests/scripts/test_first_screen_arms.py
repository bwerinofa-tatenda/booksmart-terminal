"""The first screen's four detectors on synthetic sessions (tasks/first-screen-2026-09-25.md, P7).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from scripts.first_screen_data import MinuteBar
from scripts.first_screen_features import Norms, Session, features_of

arms = importlib.import_module("scripts.first_screen_arms")

START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _flat(minutes, price, volume=1.0):
    return {m: _bar(m, price, price, price, price, volume) for m in minutes}


def _norms(d15=50.0, d60=100.0, r60=1.0, rng60=1.0, p90_d15=100.0):
    median = {"d15": [d15] * 46, "d60": [d60] * 46, "r60": [r60] * 46, "rng60": [rng60] * 46}
    p90 = {"d15": [p90_d15] * 46, "d60": [None] * 46, "r60": [None] * 46, "rng60": [None] * 46}
    return Norms(median, p90)


def _session(day, bars_by_minute):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return Session(day, "GCZ6", START, tuple(grid))


def _ctx(bars_by_minute, norms, prior=None):
    session = _session(date(2026, 7, 20), bars_by_minute)
    before = None if prior is None else _session(date(2026, 7, 17), prior)
    return arms.Context(session, features_of(session), norms, before, 930, 0.1, 9.0)


def _flip(bars_by_minute):
    """The session turned over about 100: its mirror, lifted back to positive prices."""
    return {
        m: replace(
            bar,
            open=200.0 - bar.open,
            high=200.0 - bar.low,
            low=200.0 - bar.high,
            close=200.0 - bar.close,
            delta=-bar.delta,
        )
        for m, bar in bars_by_minute.items()
    }


def _spoil(bars_by_minute, start):
    spoiled = dict(bars_by_minute)
    for m in range(start, min(start + 60, 1380)):
        spoiled[m] = _bar(m, 100.0, 200.0, 0.0, 100.0, 1000.0, 1000.0)
    return spoiled


def _f1_bars():
    bars = _flat(range(480), 101.0)
    bars[480] = _bar(480, 101.0, 101.0, 99.5, 100.0)
    for m in range(481, 601):
        close = 100.0 + 0.1 * (m - 480)
        delta = 10.0 if m <= 540 else 20.0
        bars[m] = _bar(m, close - 0.1, close, close - 0.1, close, 20.0, delta)
    bars.update(_flat(range(601, 675), 111.5))
    bars[675] = _bar(675, 111.5, 111.6, 109.5, 109.6, 100.0, -50.0)
    return bars


def _f4_bars():
    bars = _flat(range(600), 100.0)
    for m in range(600, 610):
        o = 100.0 + 0.5 * (m - 600)
        bars[m] = _bar(m, o, o + 0.5, o, o + 0.5, 20.0, 20.0)
    bars.update(_flat(range(610, 651), 105.0))
    bars[635] = _bar(635, 105.0, 105.2, 105.0, 105.0)
    bars[646] = _bar(646, 105.0, 105.25, 105.0, 105.0)
    return bars


def _a4_bars(o=100.0, h=102.0, lo=99.9, c=101.9, delta=-10.0, flat=100.0):
    bars = _flat(range(990), flat)
    bars[990] = _bar(990, o, h, lo, c, 100.0, delta)
    return bars


def _a5_bars():
    bars = _flat(range(900), 100.0, volume=10.0)
    for m in range(900, 960):
        o = 100.0 + 0.1 * (m - 900)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    for m in range(960, 970):
        o = 105.9 - 0.1 * (m - 960)
        bars[m] = _bar(m, o, o, o - 0.1, o - 0.1, 20.0, -20.0)
    for m in range(970, 975):
        o = 105.0 + 0.1 * (m - 970)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    return bars


def test_f1_fires_short_after_a_paid_less_extension_and_a_pause():
    firings = arms.detect_f1(_ctx(_f1_bars(), _norms()))
    assert [(f.arm, f.side, f.trigger_end, f.key) for f in firings] == [("F1", "SHORT", 690, 600)]
    assert (firings[0].stop_level, firings[0].target) == pytest.approx((112.1, 99.5))


def test_f1_needs_the_extension(monkeypatch):
    monkeypatch.setattr(arms, "F1_K", 40.0)
    assert arms.detect_f1(_ctx(_f1_bars(), _norms())) == []


def test_f1_needs_the_second_half_to_pay_less():
    bars = _f1_bars()
    for m in range(481, 601):
        bars[m] = replace(bars[m], delta=20.0 if m <= 540 else 10.0)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_needs_the_pause():
    bars = _f1_bars()
    bars[630] = _bar(630, 111.5, 111.9, 110.4, 111.5)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_needs_sellers_hitting_bids_on_the_trigger_candle():
    bars = _f1_bars()
    bars[675] = replace(bars[675], delta=50.0)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_is_cancelled_by_a_higher_high_before_the_trigger_closes():
    bars = _f1_bars()
    bars[665] = _bar(665, 111.5, 112.5, 111.5, 111.5)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f4_fires_short_on_the_first_lower_high_after_the_flow_ends():
    firings = arms.detect_f4(_ctx(_f4_bars(), _norms(d15=20.0)))
    assert [(f.arm, f.side, f.trigger_end, f.key) for f in firings] == [("F4", "SHORT", 645, 605)]
    assert (firings[0].stop_level, firings[0].target) == pytest.approx((105.3, 105.0 - 5.0 / 3))


def test_f4_ends_the_episode_when_the_flow_falls_below_its_median():
    bars = _f4_bars()
    for m in range(610, 651):
        bars[m] = replace(bars[m], delta=1.0)
    firings = arms.detect_f4(_ctx(bars, _norms(d15=20.0)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("SHORT", 645, 605)]


def test_f4_is_cancelled_by_a_new_episode_before_the_trigger_closes():
    bars = _f4_bars()
    for m in range(640, 645):
        bars[m] = _bar(m, 105.1, 105.1, 105.1, 105.1, 30.0, 30.0)
    assert arms.detect_f4(_ctx(bars, _norms(d15=20.0))) == []


def test_a4_fires_long_on_a_buyer_candle_paid_against_at_a_level():
    firings = arms.detect_a4(_ctx(_a4_bars(), _norms()))
    assert [(f.side, f.trigger_end, f.key, f.target) for f in firings] == [("LONG", 1005, 990, None)]
    assert firings[0].stop_level == pytest.approx(99.8)


def test_a4_mirror_fires_short_on_a_seller_candle_paid_against():
    bars = _a4_bars(o=100.0, h=100.1, lo=98.0, c=98.1, delta=10.0)
    firings = arms.detect_a4(_ctx(bars, _norms()))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("SHORT", 1005, 990)]
    assert firings[0].stop_level == pytest.approx(100.2)


def test_a4_fires_on_a_defended_low():
    firings = arms.detect_a4(_ctx(_a4_bars(o=101.6, h=102.0, lo=100.0, c=101.9), _norms()))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("LONG", 1005, 990)]
    assert firings[0].stop_level == pytest.approx(99.9)


@pytest.mark.parametrize(("delta", "flat"), [(10.0, 100.0), (-10.0, 97.0)])
def test_a4_needs_flow_against_and_a_level_within_reach(delta, flat):
    assert arms.detect_a4(_ctx(_a4_bars(delta=delta, flat=flat), _norms())) == []


@pytest.mark.parametrize(
    ("candle", "prior_price", "side", "stop"),
    [
        ((100.0, 102.0, 99.9, 101.9, -10.0), 99.0, "LONG", 99.8),
        ((100.0, 100.1, 98.0, 98.1, 10.0), 101.0, "SHORT", 100.2),
    ],
)
def test_a4_reaches_the_prior_sessions_extremes_on_both_sides(candle, prior_price, side, stop):
    o, h, lo, c, delta = candle
    bars = _a4_bars(o=o, h=h, lo=lo, c=c, delta=delta, flat=97.0 if side == "LONG" else 103.0)
    firings = arms.detect_a4(_ctx(bars, _norms(), prior=_flat(range(10), prior_price)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [(side, 1005, 990)]
    assert firings[0].stop_level == pytest.approx(stop)
    assert arms.detect_a4(_ctx(bars, _norms())) == []


def test_a5_fires_long_on_an_absorbed_dip_in_an_up_hour():
    firings = arms.detect_a5(_ctx(_a5_bars(), _norms()))
    assert [(f.side, f.trigger_end, f.key, f.target) for f in firings] == [("LONG", 975, 959, None)]
    assert firings[0].stop_level == pytest.approx(104.8)


@pytest.mark.parametrize("norm_values", [{"r60": 7.0}, {"d15": 250.0}])
def test_a5_needs_the_trend_and_a_pullback_of_size(norm_values):
    assert arms.detect_a5(_ctx(_a5_bars(), _norms(**norm_values))) == []


def test_a5_reads_the_trend_at_the_pullback_high():
    firings = arms.detect_a5(_ctx(_a5_bars(), _norms(r60=5.0)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("LONG", 975, 959)]


def test_a5_fires_once_per_pullback_high():
    bars = _a5_bars()
    for m in range(975, 980):
        o = 105.4 - 0.1 * (m - 975)
        bars[m] = _bar(m, o, o, o - 0.1, o - 0.1, 20.0, -20.0)
    for m in range(980, 985):
        o = 104.9 + 0.1 * (m - 980)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    firings = arms.detect_a5(_ctx(bars, _norms()))
    assert [(f.trigger_end, f.key) for f in firings] == [(975, 959)]


@pytest.mark.parametrize(
    ("arm", "make_bars", "norm_values"),
    [
        ("F1", _f1_bars, {}),
        ("F4", _f4_bars, {"d15": 20.0}),
        ("A4", _a4_bars, {}),
        ("A5", _a5_bars, {}),
    ],
)
def test_a_firing_survives_any_change_from_its_trigger_end(arm, make_bars, norm_values):
    detect = arms.DETECTORS[arm]
    (firing,) = detect(_ctx(make_bars(), _norms(**norm_values)))
    spoiled = _spoil(make_bars(), firing.trigger_end)
    assert firing in detect(_ctx(spoiled, _norms(**norm_values)))


@pytest.mark.parametrize(
    ("arm", "make_bars", "norm_values"),
    [
        ("F1", _f1_bars, {}),
        ("F4", _f4_bars, {"d15": 20.0}),
        ("A4", _a4_bars, {}),
        ("A5", _a5_bars, {}),
    ],
)
def test_the_flipped_session_fires_the_other_side_at_the_flipped_levels(
    arm, make_bars, norm_values
):
    detect = arms.DETECTORS[arm]
    (firing,) = detect(_ctx(make_bars(), _norms(**norm_values)))
    (flipped,) = detect(_ctx(_flip(make_bars()), _norms(**norm_values)))
    side = {"LONG": "SHORT", "SHORT": "LONG"}[firing.side]
    assert (flipped.side, flipped.trigger_end, flipped.key) == (side, firing.trigger_end, firing.key)
    assert flipped.stop_level == pytest.approx(200.0 - firing.stop_level)
    target = None if firing.target is None else pytest.approx(200.0 - firing.target)
    assert flipped.target == target
