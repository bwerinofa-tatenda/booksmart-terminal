"""Tests for the session's price change, read from the minute bars."""

from __future__ import annotations  # noqa: I001

from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar, BarSeries
from booksmart.feeds.bars.session_change import SessionChangeProvider
from booksmart.products.base import MarketHoursSpec

HOURS = MarketHoursSpec(
    tz=ZoneInfo("America/New_York"),
    open=time(18, 0),
    close=time(17, 0),
    daily_break=(time(17, 0), time(18, 0)),
    holidays=(),
)


def _utc(year: int, month: int, day: int, hour: int, minute: int, second: int = 0) -> int:
    return int(datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc).timestamp())


def _bar(epoch: int, open_: float = 4300.0, close: float = 4300.0) -> Bar:
    return Bar(
        epoch=epoch,
        open=open_,
        high=max(open_, close),
        low=min(open_, close),
        close=close,
        volume=10,
        bid_volume=5,
        ask_volume=5,
        num_trades=3,
        source=SOURCE_LIVE,
    )


def _provider(series: BarSeries) -> SessionChangeProvider:
    return SessionChangeProvider(series, HOURS, staleness_s=180)


def _summer_series(first_minute: int) -> BarSeries:
    """One bar a minute from 22:00Z plus ``first_minute`` to 02:10Z, last close 4311.8."""
    series = BarSeries()
    last = _utc(2026, 6, 16, 2, 10)
    for epoch in range(_utc(2026, 6, 15, 22, first_minute), last + 60, 60):
        open_ = 4297.3 if epoch == _utc(2026, 6, 15, 22, 0) else 4305.0
        close = 4311.8 if epoch == last else 4305.0
        series.upsert(_bar(epoch, open_=open_, close=close))
    return series


def test_points_are_the_last_close_less_the_open_of_the_open_bar() -> None:
    provider = _provider(_summer_series(0))

    result = provider.get_session_points(now_epoch=_utc(2026, 6, 16, 2, 11, 30))

    assert result == pytest.approx(14.5, abs=1e-6)


def test_no_bar_at_the_open_minute_gives_none() -> None:
    provider = _provider(_summer_series(1))

    result = provider.get_session_points(now_epoch=_utc(2026, 6, 16, 2, 11, 30))

    assert result is None, (
        f"no bar is keyed at the 22:00Z open, so the answer is None; got {result}, "
        "which means a later bar was used as the anchor"
    )


def test_a_bar_before_the_open_is_not_the_anchor() -> None:
    series = _summer_series(1)
    series.upsert(_bar(_utc(2026, 6, 15, 21, 58), open_=4280.0))
    series.upsert(_bar(_utc(2026, 6, 15, 21, 59), open_=4281.0))

    result = _provider(series).get_session_points(now_epoch=_utc(2026, 6, 16, 2, 11, 30))

    assert result is None, f"a bar before the 22:00Z open anchored the session: {result}"


def test_a_stale_last_bar_gives_none() -> None:
    provider = _provider(_summer_series(0))

    result = provider.get_session_points(now_epoch=_utc(2026, 6, 16, 2, 20, 0))

    assert result is None, f"the last bar ended 540 s ago, past the 180 s limit; got {result}"


def test_an_empty_series_gives_none() -> None:
    result = _provider(BarSeries()).get_session_points(now_epoch=_utc(2026, 6, 16, 2, 11, 30))

    assert result is None


def test_the_winter_open_is_an_hour_later_in_utc() -> None:
    series = BarSeries()
    series.upsert(_bar(_utc(2026, 1, 13, 22, 0), open_=4000.0, close=4000.0))
    series.upsert(_bar(_utc(2026, 1, 13, 23, 0), open_=4010.0, close=4010.0))
    series.upsert(_bar(_utc(2026, 1, 14, 1, 0), open_=4020.0, close=4025.0))

    result = _provider(series).get_session_points(now_epoch=_utc(2026, 1, 14, 1, 2, 0))

    assert result == pytest.approx(15.0, abs=1e-6), (
        f"in January the 18:00 New York open is 23:00Z (open 4010.0), so 15.0; got {result}"
    )


def test_a_morning_reads_from_the_evening_before() -> None:
    series = BarSeries()
    series.upsert(_bar(_utc(2026, 6, 15, 22, 0), open_=100.0, close=100.0))
    series.upsert(_bar(_utc(2026, 6, 16, 13, 0), open_=98.0, close=97.5))

    result = _provider(series).get_session_points(now_epoch=_utc(2026, 6, 16, 13, 1, 30))

    assert result == pytest.approx(-2.5, abs=1e-6), (
        f"at 13:01Z the session opened at 22:00Z the evening before (open 100.0); got {result}"
    )
