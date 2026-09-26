"""The first screen's entry, race, overlap rule and controls (tasks/first-screen-2026-09-25.md).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_data import PULL_END, MinuteBar
from scripts.first_screen_features import Features, Norms, Session, features_of

scoring = importlib.import_module("scripts.first_screen_scoring")

HOURS = get_product("GC").market_hours
OPEN = datetime(2026, 7, 20, 13, 30, tzinfo=timezone.utc)
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)
X_DAY, Y_DAY = date(2026, 7, 20), date(2026, 7, 21)
FLAT = (100.0, 100.5, 99.5, 100.0)
DRIFT = (100.0, 100.5, 99.5, 100.5)


def _bar(at, o=100.0, h=100.0, lo=100.0, c=100.0, instrument="GCZ6"):
    return MinuteBar(at, instrument, o, h, lo, c, 1.0, 0.0)


def _tape(start, minutes, missing=()):
    skipped = set(missing)
    bars = [_bar(start + timedelta(minutes=m)) for m in range(minutes) if m not in skipped]
    return scoring.tapes_of(bars)["GCZ6"]


def _window(*prices):
    return [_bar(OPEN + timedelta(minutes=m), *ohlc) for m, ohlc in enumerate(prices)]


def _session(bars_by_minute):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return Session(X_DAY, "GCZ6", START, tuple(grid))


def _flat_session(missing=()):
    skipped = set(missing)
    bars = {m: _bar(START + timedelta(minutes=m)) for m in range(1380) if m not in skipped}
    return _session(bars)


def _context(session, features=None, norms=None):
    if features is None:
        features = features_of(session)
    return Context(session, features, norms, None, 930, 0.1, 9.0)


def _session_tapes(session):
    return scoring.tapes_of([bar for bar in session.bars if bar is not None])


def _trade(entry_minute, exit_minute, side="LONG", arm="A4"):
    return scoring.Trade(
        arm=arm,
        product="GC",
        day=X_DAY,
        side=side,
        key=0,
        entry_at=START + timedelta(minutes=840 + entry_minute),
        minute=840 + entry_minute,
        d=1.0,
        reach=2.0,
        kind="TIMEOUT",
        gross=0.0,
        net=0.0,
        exit_at=START + timedelta(minutes=840 + exit_minute),
    )


def _race_tape(instrument, low, high):
    bars = [
        _bar(OPEN + timedelta(minutes=m), 100.0, high, low, 100.0, instrument) for m in range(40)
    ]
    return scoring.tapes_of(bars)[instrument]


def _candidates(day, contract, trend=None):
    return [scoring.Candidate(day, 840 + i, contract, i, trend) for i in range(20)]


TAPES = {"UP": _race_tape("UP", 100.0, 103.0), "DN": _race_tape("DN", 98.5, 100.0)}


def test_geometry_floors_the_stop_at_two_thirds_of_t3():
    assert scoring.geometry("LONG", 100.0, 99.8, None, 9.0) == pytest.approx((6.0, 12.0))
    assert scoring.geometry("SHORT", 111.5, 112.1, 99.5, 9.0) == pytest.approx((6.0, 12.0))
    assert scoring.geometry("LONG", 100.0, 90.0, None, 9.0) == pytest.approx((10.0, 20.0))


def test_geometry_drops_a_stop_through_and_a_target_already_reached():
    assert scoring.geometry("LONG", 99.8, 99.8, None, 9.0) == "stop through"
    assert scoring.geometry("SHORT", 112.2, 112.1, None, 9.0) == "stop through"
    assert scoring.geometry("SHORT", 99.4, 112.1, 99.5, 9.0) == "target reached"


@pytest.mark.parametrize(("missing", "length", "complete"), [(16, 100, False), (15, 225, True)])
def test_window_is_cut_before_more_than_fifteen_open_minutes_without_a_bar(
    missing, length, complete
):
    tape = _tape(OPEN, 240, missing=range(100, 100 + missing))
    window, is_complete = scoring.forward_window(tape, 0, HOURS)
    assert (len(window), is_complete) == (length, complete)


@pytest.mark.parametrize(
    ("minutes", "length", "complete"), [(224, 224, False), (225, 225, True), (300, 240, True)]
)
def test_window_holds_240_minutes_and_is_incomplete_when_its_tape_stops_early(
    minutes, length, complete
):
    window, is_complete = scoring.forward_window(_tape(OPEN, minutes), 0, HOURS)
    assert (len(window), is_complete) == (length, complete)


def test_window_crosses_the_daily_break_on_the_same_contract():
    tape = _tape(datetime(2026, 7, 20, 20, 0, tzinfo=timezone.utc), 240, missing=range(60, 120))
    window, complete = scoring.forward_window(tape, 0, HOURS)
    assert (len(window), complete) == (180, True)


def test_window_ending_after_the_pull_end_is_incomplete():
    late = _tape(PULL_END - timedelta(minutes=100), 240)
    on_time = _tape(PULL_END - timedelta(minutes=240), 240)
    assert scoring.forward_window(late, 0, HOURS)[1] is False
    assert scoring.forward_window(on_time, 0, HOURS)[1] is True


@pytest.mark.parametrize(
    ("side", "prices", "kind", "gross", "exit_minute"),
    [
        ("LONG", [FLAT, (100.0, 102.0, 99.5, 101.0)], "TARGET", 2.0, 1),
        ("LONG", [FLAT, (100.0, 100.5, 99.0, 99.5)], "STOP", -1.0, 1),
        ("LONG", [(100.0, 102.0, 99.0, 100.0)], "AMBIGUOUS", -1.0, 0),
        ("LONG", [FLAT, DRIFT], "TIMEOUT", 0.5, 1),
        ("SHORT", [FLAT, DRIFT], "TIMEOUT", -0.5, 1),
    ],
)
def test_bracket_scores_each_way_a_race_can_end(side, prices, kind, gross, exit_minute):
    outcome = scoring.bracket(side, 100.0, 1.0, 2.0, _window(*prices), True)
    assert (outcome.kind, outcome.exit_at) == (kind, OPEN + timedelta(minutes=exit_minute))
    assert outcome.gross == pytest.approx(gross)


@pytest.mark.parametrize(
    ("reach", "touch", "kind", "gross"),
    [
        (3.0, (100.0, 103.5, 99.5, 101.0), "TARGET", 3.0),
        (3.0, (100.0, 100.5, 98.5, 99.5), "STOP", -1.0),
    ],
)
def test_bracket_exits_at_the_touch_and_scores_a_level_at_its_reach(reach, touch, kind, gross):
    outcome = scoring.bracket("LONG", 100.0, 1.0, reach, _window(FLAT, touch, FLAT), True)
    assert (outcome.kind, outcome.exit_at) == (kind, OPEN + timedelta(minutes=1))
    assert outcome.gross == pytest.approx(gross)


def test_bracket_is_unscorable_when_an_incomplete_window_touched_nothing():
    assert scoring.bracket("LONG", 100.0, 1.0, 2.0, _window(FLAT), False) is None


def test_net_r_charges_two_ticks_over_the_stop_distance():
    assert scoring.net_r(2.0, 0.1, 6.0) == pytest.approx(59 / 30)


def test_entry_is_the_open_of_the_first_bar_within_five_minutes_of_the_trigger():
    session = _flat_session(missing=(600, 601))
    firing = Firing("A4", "LONG", 600, 99.0, None, 585)
    trade = scoring.score_firing(firing, _context(session), _session_tapes(session), HOURS, "GC")
    assert (trade.minute, trade.entry_at) == (602, START + timedelta(minutes=602))
    assert trade.kind == "TIMEOUT"
    assert (trade.d, trade.reach, trade.net) == pytest.approx((6.0, 12.0, -1 / 30))


@pytest.mark.parametrize("trigger_end", [600, 1380])
def test_a_firing_with_no_bar_in_its_entry_minutes_is_dropped(trigger_end):
    session = _flat_session(missing=range(600, 606))
    firing = Firing("A4", "LONG", trigger_end, 99.0, None, 585)
    dropped = scoring.score_firing(firing, _context(session), _session_tapes(session), HOURS, "GC")
    assert dropped == "no entry bar"


def test_one_trade_at_a_time_across_both_sides():
    first, blocked, later = _trade(0, 30), _trade(30, 60, side="SHORT"), _trade(31, 50)
    assert scoring.take_non_overlapping([later, blocked, first]) == [first, later]


def test_pool_reads_the_trend_at_the_minute_before_each_bar():
    bars = {m: _bar(START + timedelta(minutes=m)) for m in (99, 100, 101)}
    series = [None] * 1380
    series[100] = 1.0
    features = Features(series, series, series, series, series)
    norms = Norms({"r60": [0.0] * 46, "d60": [0.0] * 46}, {})
    tapes = scoring.tapes_of(list(bars.values()))
    pool = scoring.build_pool([_context(_session(bars), features, norms)], tapes)
    assert [(c.minute, c.trend) for c in pool[3]] == [(99, None), (100, None), (101, "LONG")]
    assert [tapes["GCZ6"].bars[c.index] for c in pool[3]] == list(bars.values())


def test_control_is_drawn_only_from_other_sessions():
    pool = {28: _candidates(X_DAY, "UP") + _candidates(Y_DAY, "DN")}
    assert scoring.control_r(_trade(0, 30), pool, TAPES, HOURS, 0.1) == pytest.approx(-1.2)


def test_control_races_the_trades_own_target_distance():
    pool = {28: _candidates(Y_DAY, "UP")}
    trade = replace(_trade(0, 30), reach=2.5)
    assert scoring.control_r(trade, pool, TAPES, HOURS, 0.1) == pytest.approx(2.3)


def test_a5_control_keeps_only_bars_whose_trend_is_the_trades_side():
    pool = {28: _candidates(Y_DAY, "UP", trend="LONG") + _candidates(Y_DAY, "DN", trend="SHORT")}
    a5 = scoring.control_r(_trade(0, 30, arm="A5"), pool, TAPES, HOURS, 0.1)
    a4 = scoring.control_r(_trade(0, 30), pool, TAPES, HOURS, 0.1)
    assert a5 == pytest.approx(1.8)
    assert a4 < a5


def test_a_trade_without_a_scorable_control_is_dropped():
    trades = [_trade(0, 30)]
    none_left = scoring.with_controls(trades, {28: _candidates(X_DAY, "UP")}, TAPES, HOURS, 0.1)
    assert none_left == ([], 1)
    kept, dropped = scoring.with_controls(trades, {28: _candidates(Y_DAY, "DN")}, TAPES, HOURS, 0.1)
    assert (len(kept), dropped) == (1, 0)
    assert kept[0].control == pytest.approx(-1.2)
