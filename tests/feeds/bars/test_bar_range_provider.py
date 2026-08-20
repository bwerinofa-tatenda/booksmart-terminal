"""Tests for the bar-derived high-low range provider (vol-regime substrate)."""

from __future__ import annotations

from booksmart.feeds.bars.range_provider import BarRangeProvider
from booksmart.feeds.bars.series import SOURCE_LIVE, Bar, BarSeries

NOW = 600_000  # minute-aligned probe time


def _bar(
    epoch: int,
    open_: float = 100.0,
    high: float | None = None,
    low: float | None = None,
    close: float = 100.0,
) -> Bar:
    return Bar(
        epoch=epoch,
        open=open_,
        high=high if high is not None else max(open_, close),
        low=low if low is not None else min(open_, close),
        close=close,
        volume=10,
        bid_volume=5,
        ask_volume=5,
        num_trades=3,
        source=SOURCE_LIVE,
    )


def _uniform_series(window_seconds: int, level: float = 100.0) -> BarSeries:
    """One flat bar per minute (high=low=level) covering [NOW - window, NOW).

    Epochs are opening edges, so the newest bar a feed can hold at NOW is the one
    keyed NOW - 60: the minute keyed NOW is still being traded.
    """
    series = BarSeries()
    for epoch in range(NOW - window_seconds, NOW, 60):
        series.upsert(_bar(epoch, open_=level, close=level))
    return series


def test_range_captures_wick_beyond_displacement() -> None:
    """A wick bar's high/low widen the range even though close-open is flat."""
    series = _uniform_series(300)
    # Middle bar: open=close=100 (zero displacement) but a 130/95 wick.
    series.upsert(_bar(NOW - 120, open_=100.0, high=130.0, low=95.0, close=100.0))
    provider = BarRangeProvider(series)

    assert provider.get_range(300, now_epoch=NOW) == {"range_points": 35.0}


def test_anchor_bar_high_low_in_window_population() -> None:
    """The anchor bar (first in-window, at floor-W) is part of the range set."""
    series = _uniform_series(300)
    series.upsert(_bar(NOW - 300, open_=100.0, high=150.0, low=100.0, close=100.0))
    provider = BarRangeProvider(series)

    # 150 (anchor high) - 100 (min low) = 50; excluding the anchor would give 0.
    assert provider.get_range(300, now_epoch=NOW) == {"range_points": 50.0}


def test_rounding_to_four_decimals() -> None:
    series = _uniform_series(300, level=3.0)
    series.upsert(_bar(NOW - 120, open_=3.0, high=3.0001, low=3.0, close=3.0))
    provider = BarRangeProvider(series)

    assert provider.get_range(300, now_epoch=NOW) == {"range_points": 0.0001}


def test_none_when_series_empty() -> None:
    provider = BarRangeProvider(BarSeries())

    assert provider.get_range(300, now_epoch=NOW) is None


def test_none_when_stale() -> None:
    provider = BarRangeProvider(_uniform_series(300), staleness_s=180.0)

    assert provider.get_range(300, now_epoch=NOW + 181) is None


def test_none_when_coverage_below_minimum() -> None:
    """Coverage below the coarse 0.25 floor -> None (mirrors returns provider)."""
    series = BarSeries()
    series.upsert(_bar(NOW - 60, high=101.0, low=99.0, close=100.0))
    series.upsert(_bar(NOW - 120))
    provider = BarRangeProvider(series, min_coverage=0.25)

    assert provider.get_range(600, now_epoch=NOW) is None  # 2/10 slots = 0.2 < 0.25


def test_none_when_span_below_floor() -> None:
    """A trailing gap shortens the span below 0.75 * W -> None."""
    series = BarSeries()
    series.upsert(_bar(NOW - 300, open_=100.0))   # slot 1 — anchor
    series.upsert(_bar(NOW - 240, open_=100.0))   # slot 2
    series.upsert(_bar(NOW - 180, open_=100.0, high=110.0, low=90.0, close=100.0))  # latest
    provider = BarRangeProvider(series)

    assert provider.get_range(300, now_epoch=NOW) is None  # span 180s < 225s


def test_accepts_now_epoch_kwarg() -> None:
    series = _uniform_series(300)
    series.upsert(_bar(NOW - 60, open_=100.0, high=112.0, low=100.0, close=100.0))
    provider = BarRangeProvider(series)

    assert provider.get_range(300, now_epoch=NOW) == {"range_points": 12.0}


def test_range_spans_provisional_in_progress_bar_matching_returns() -> None:
    """Returns' endpoint is the global latest bar, which may be the in-progress
    minute keyed ``floor`` itself (backfill delivers it — see
    test_bar_returns_provider.test_the_in_progress_minute_is_not_stale). The range
    must span that bar too, or a ``floor``-capped population would drop the returns
    endpoint and report range < |displacement|, breaking the vol/price invariant."""
    from booksmart.feeds.bars.returns import BarReturnsProvider

    series = _uniform_series(300, 100.0)
    # The minute still being traded, keyed NOW: 115 high, 110 close.
    series.upsert(_bar(NOW, open_=100.0, high=115.0, low=100.0, close=110.0))

    range_result = BarRangeProvider(series).get_range(300, now_epoch=NOW)
    returns_result = BarReturnsProvider(series).get_returns(300, now_epoch=NOW)

    # Range spans [anchor .. provisional latest]: 115 high - 100 low.
    assert range_result == {"range_points": 15.0}
    # Returns uses the provisional close: 110 - 100 = 10 displacement.
    assert returns_result is not None and returns_result["returns_points"] == 10.0
    # The invariant the vol/price-axis divergence rests on.
    assert range_result["range_points"] >= abs(returns_result["returns_points"])
