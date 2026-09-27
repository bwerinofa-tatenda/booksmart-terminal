"""Candle reader: the one loader, the payload and the 15-minute refresh."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from booksmart.indicators.candles.reader import CandleReader, Day, build_payload, load_days

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.liquidity.historical_levels import (
    _bar_key_bounds,
    _trading_date_window_utc,
)

# Wednesday 2026-09-16, New York on daylight time: the trading date opened at
# 22:00 UTC on 09-15 and closes at 21:00 UTC on 09-16.
_OPEN = datetime(2026, 9, 15, 22, 0, tzinfo=timezone.utc)
_NOW = datetime(2026, 9, 16, 14, 10, tzinfo=timezone.utc)
_AS_OF = int(datetime(2026, 9, 16, 14, 0, tzinfo=timezone.utc).timestamp())
_BASE = int(_OPEN.timestamp())


class FakeBarRepository:
    def __init__(self, bars):
        self.bars = bars
        self.calls = []

    async def load_front_month_range(self, root, start_epoch, end_epoch, *, sources):
        self.calls.append((root, start_epoch, end_epoch, tuple(sources)))
        return [b for b in self.bars if start_epoch <= b.epoch <= end_epoch]


class RaisingBarRepository:
    async def load_front_month_range(self, *args, **kwargs):
        raise RuntimeError("db down")


def _rising_bars(minutes):
    return [
        Bar(
            epoch=_BASE + 60 * i,
            open=3000.0 + i,
            high=3001.0 + i,
            low=3000.0 + i,
            close=3001.0 + i,
            volume=10,
            bid_volume=8,
            ask_volume=2,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]


def _range_day(start, minutes, high, low):
    bars = [
        Bar(
            epoch=start + 60 * i,
            open=100.0,
            high=high,
            low=low,
            close=100.0,
            volume=10,
            bid_volume=5,
            ask_volume=5,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]
    return Day(date(2026, 1, 1), bars, start, start + 23 * 3600)


def _one_day():
    return [Day(date(2026, 9, 16), _rising_bars(970), _BASE, _BASE + 23 * 3600)]


async def test_refresh_publishes_the_latest_closed_candles():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    assert await reader.refresh(_NOW) is True
    state = reader.get_state("GCZ6")
    assert state["as_of_epoch"] == _AS_OF
    assert state["relation"] == "BUYERS_HOLD_BOTH"
    cell = state["timeframes"]["30m"]
    assert (cell["state"], cell["flow"]) == ("BUYERS_IN_CONTROL", "FLOW_WITH")
    assert (cell["prior_high"], cell["prior_low"]) == (3930.0, 3900.0)
    assert (cell["prior_close"], cell["prior_mid"]) == (3930.0, 3915.0)
    assert cell["size_ratio"] == 1.0
    assert state["timeframes"]["4h"]["end_epoch"] == _AS_OF
    assert "daily" not in state["timeframes"], "the forming day must not publish a daily candle"
    assert set(state["sessions"]) == {"ASIA", "LON"}, "NY has not closed at 14:10 UTC"
    assert "15m" in state["timeframes"], "the gate reads the 15m cell and must find one"
    assert "survivors" not in state, "the survivor table was deleted in revision 2"


async def test_refresh_runs_once_per_settled_slot():
    repo = FakeBarRepository(_rising_bars(1100))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    assert len(repo.calls) == 12, "one range read per trading date"
    assert await reader.refresh(_NOW + timedelta(seconds=30)) is False
    assert len(repo.calls) == 12, "the same slot must not re-read the store"
    assert await reader.refresh(_NOW + timedelta(minutes=15)) is True
    assert reader.get_state()["as_of_epoch"] == _AS_OF + 900


async def test_a_candle_is_not_read_until_its_bars_have_settled():
    reader = CandleReader(FakeBarRepository(_rising_bars(1100)), "GCZ6")
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 29, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF - 900
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 30, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF


async def test_repoint_clears_the_payload_and_forces_a_recompute():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    await reader.refresh(_NOW)
    reader.repoint("GCG7")
    assert reader.get_state() == {}
    assert await reader.refresh(_NOW) is True


async def test_a_store_failure_is_swallowed_and_publishes_nothing():
    reader = CandleReader(RaisingBarRepository(), "GCZ6")
    assert await reader.refresh(_NOW) is False
    assert reader.get_state() == {}


async def test_an_empty_read_keeps_the_last_payload_and_retries():
    repo = FakeBarRepository(_rising_bars(970))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    repo.bars = []
    later = _NOW + timedelta(minutes=15)
    assert await reader.refresh(later) is False
    assert reader.get_state()["as_of_epoch"] == _AS_OF
    await reader.refresh(later + timedelta(seconds=30))
    assert len(repo.calls) == 36, "an empty read must not consume the slot"


def test_the_payload_does_not_move_inside_one_slot():
    first = build_payload(_one_day(), _AS_OF + 60)
    second = build_payload(_one_day(), _AS_OF + 660)
    assert first == second


async def test_the_loader_reads_the_window_the_published_day_levels_use():
    repo = FakeBarRepository([])
    days = await load_days(repo, "GC", _NOW, 3)
    expected = _bar_key_bounds(*_trading_date_window_utc(date(2026, 9, 16)))
    assert repo.calls[0][1:3] == expected
    assert repo.calls[0][3] == ("live", "history")
    assert [d.trading_date for d in days] == [
        date(2026, 9, 16),
        date(2026, 9, 15),
        date(2026, 9, 14),
    ]
    assert (days[0].start_epoch, days[0].end_epoch) == (_BASE, _BASE + 23 * 3600)


async def test_the_evening_session_loads_the_next_trading_date_first():
    evening = datetime(2026, 9, 16, 22, 30, tzinfo=timezone.utc)
    days = await load_days(FakeBarRepository([]), "GC", evening, 1)
    assert days[0].trading_date == date(2026, 9, 17), "18:30 New York belongs to 09-17"


def test_the_ten_day_flag_needs_ten_closed_daily_candles():
    prior = [_range_day(_BASE - k * 86400, 700, 110.0, 90.0) for k in range(1, 11)]
    today = _range_day(_BASE, 60, 110.0, 95.0)
    cell = build_payload([today, *prior], _BASE + 3600)["timeframes"]["30m"]
    assert (cell["at_10d_high"], cell["at_10d_low"]) == (True, False)
    thin = build_payload([today, *prior[:9]], _BASE + 3600)["timeframes"]["30m"]
    assert (thin["at_10d_high"], thin["at_10d_low"]) == (None, None)
