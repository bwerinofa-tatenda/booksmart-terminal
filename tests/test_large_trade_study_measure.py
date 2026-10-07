"""The large-print vote measurement: its grid, its scoring and its selection rule."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import Side
from booksmart.indicators.large_trades.types import LargeTradeAlert
from booksmart.products.registry import get_product
from booksmart.research.episode_outcomes import Bar, t3_distance
from scripts.large_trade_study_measure import (
    FALLBACK,
    Stats,
    drift_of,
    prints_from,
    read_times,
    reads_for,
    runs_test,
    score,
    select,
    verdict,
)

# A Tuesday inside the Globex day, clear of the maintenance hour.
BASE = datetime(2026, 9, 8, 13, 0, tzinfo=timezone.utc)
GC_HOURS = get_product("GC").market_hours


def _print(at: datetime, side: Side, price: float, volume: int = 25) -> LargeTradeAlert:
    return LargeTradeAlert(
        instrument="GCZ6",
        alert_timestamp=at,
        threshold_contracts=20,
        trade_volume=volume,
        side=side,
        price=price,
        trade_id=f"{at.isoformat()}-{side.value}",
    )


def _bars(start: datetime, minutes: int, price_at) -> list[Bar]:
    out = []
    for index in range(minutes):
        at = start + timedelta(minutes=index)
        close = price_at(at)
        out.append(Bar(at=at, high=close, low=close, close=close))
    return out


def _reads(prints, bars):
    return reads_for("GCZ6", prints, bars, GC_HOURS, burst_gap_seconds=5.0)


def _three_buys_then_a_rise(rise: float):
    """Three buys before 13:30 under a flat 3400, then ``rise`` points by 14:30."""
    prints = [
        _print(BASE + timedelta(minutes=m), Side.BUY, 3399.0) for m in (10, 15, 20)
    ] + [_print(BASE + timedelta(minutes=31), Side.BUY, 3399.0)]
    turn = BASE + timedelta(minutes=30)
    bars = _bars(BASE, 180, lambda at: 3400.0 + (rise if at > turn else 0.0))
    return prints, bars


def _stats(n: int, sessions: int, mean: float, z: float) -> Stats:
    return Stats(n=n, sessions=sessions, mean=mean, win_rate=0.5, z=z)


def test_read_times_are_the_half_hours_between_the_first_and_last_print():
    first = BASE + timedelta(minutes=7)
    last = BASE + timedelta(minutes=90)

    assert read_times(first, last) == [
        BASE + timedelta(minutes=30),
        BASE + timedelta(minutes=60),
        BASE + timedelta(minutes=90),
    ]


def test_a_print_at_another_floor_is_dropped_and_counted():
    row = {
        "ts": "2026-09-08 13:10:00+00",
        "instrument": "GCZ6",
        "threshold_contracts": "20",
        "trade_volume": "31",
        "side": "BUY",
        "price": "3400.5",
        "trade_id": "a",
    }

    prints, dropped = prints_from([row, {**row, "threshold_contracts": "100", "trade_id": "b"}])

    assert [p.trade_id for p in prints["GCZ6"]] == ["a"]
    assert dropped["another floor"] == 1


def test_a_read_carries_the_change_over_the_next_sixty_minutes():
    prints, bars = _three_buys_then_a_rise(4.0)

    reads, dropped = _reads(prints, bars)

    assert [read.at for read in reads] == [BASE + timedelta(minutes=30)]
    assert reads[0].change == pytest.approx(4.0, abs=1e-9)
    assert not dropped


def test_a_read_with_no_bar_at_its_minute_is_dropped_and_counted():
    prints, bars = _three_buys_then_a_rise(4.0)
    held = [bar for bar in bars if bar.at != BASE + timedelta(minutes=30)]

    reads, dropped = _reads(prints, held)

    assert reads == []
    assert dropped["market open, no bar"] == 1


def test_a_buy_lean_in_profit_votes_and_is_scored_less_the_drift_over_t3():
    prints, bars = _three_buys_then_a_rise(4.0)
    reads, _ = _reads(prints, bars)
    halves = {reads[0].session: "D"}

    rows = score(reads, halves, {("GC", "D"): 1.0}, FALLBACK)

    assert [(row.sign, row.votes, row.out_of_profit) for row in rows] == [(1, True, False)]
    assert rows[0].outcome == pytest.approx((4.0 - 1.0) / t3_distance("GC"), rel=1e-9)


def test_a_fall_after_a_buy_vote_scores_below_zero():
    prints, bars = _three_buys_then_a_rise(-4.0)
    reads, _ = _reads(prints, bars)

    rows = score(reads, {reads[0].session: "D"}, {("GC", "D"): 0.0}, FALLBACK)

    assert rows[0].outcome == pytest.approx(-4.0 / t3_distance("GC"), rel=1e-9)


def test_a_lean_out_of_profit_does_not_vote_and_is_scored_on_its_side():
    prints, bars = _three_buys_then_a_rise(4.0)
    underwater = [_print(p.alert_timestamp, Side.BUY, 3402.0) for p in prints]
    reads, _ = _reads(underwater, bars)

    rows = score(reads, {reads[0].session: "D"}, {("GC", "D"): 0.0}, FALLBACK)

    assert [(row.sign, row.votes, row.out_of_profit) for row in rows] == [(1, False, True)]
    assert rows[0].outcome == pytest.approx(4.0 / t3_distance("GC"), rel=1e-9)


def test_too_few_prints_for_the_cell_is_neither_a_vote_nor_an_out_of_profit_lean():
    prints, bars = _three_buys_then_a_rise(4.0)
    reads, _ = _reads(prints, bars)

    rows = score(reads, {reads[0].session: "D"}, {("GC", "D"): 0.0}, (5, 0.33))

    assert [(row.votes, row.out_of_profit) for row in rows] == [(False, False)]


def test_drift_is_the_mean_change_of_a_product_in_a_half():
    prints, bars = _three_buys_then_a_rise(4.0)
    reads, _ = _reads(prints, bars)

    assert drift_of(reads, {reads[0].session: "H"}) == {("GC", "H"): pytest.approx(4.0, abs=1e-9)}


def test_select_takes_the_highest_z_among_the_eligible_cells_only():
    discovery = {
        (2, 0.20): _stats(n=12, sessions=9, mean=0.9, z=5.0),
        (3, 0.33): _stats(n=40, sessions=8, mean=0.2, z=1.1),
        (5, 0.50): _stats(n=40, sessions=8, mean=0.3, z=2.4),
        (2, 0.33): _stats(n=40, sessions=4, mean=0.9, z=6.0),
        (3, 0.20): None,
    }

    assert select(discovery) == (5, 0.50)


def test_select_returns_nothing_when_no_cell_is_eligible():
    assert select({(2, 0.20): _stats(n=29, sessions=9, mean=0.9, z=5.0)}) is None


@pytest.mark.parametrize(
    ("stats", "expected"),
    [
        (_stats(n=40, sessions=8, mean=0.2, z=1.65), "pass"),
        (_stats(n=40, sessions=8, mean=0.2, z=1.64), "no edge"),
        (_stats(n=40, sessions=8, mean=-0.2, z=-1.64), "no edge"),
        (_stats(n=40, sessions=8, mean=-0.2, z=-1.65), "wrong way"),
        (_stats(n=29, sessions=8, mean=0.9, z=4.0), "not testable"),
        (None, "not testable"),
    ],
)
def test_the_holdout_verdict_turns_on_the_two_bars(stats, expected):
    assert verdict(stats) == expected


def test_alternating_signs_make_more_runs_than_chance_expects():
    runs, expected, z = runs_test([1, -1] * 6)

    assert runs == 12
    assert expected == pytest.approx(7.0, abs=1e-9)
    assert z > 2.0


def test_clustered_signs_make_fewer_runs_than_chance_expects():
    runs, expected, z = runs_test([1] * 6 + [-1] * 6)

    assert runs == 2
    assert z < -2.0


def test_a_single_sign_has_no_runs_test():
    assert runs_test([1, 1, 1, 0]) is None
