"""Tests for the in-memory minute-bar series."""

from __future__ import annotations

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar, BarSeries


def _bar(epoch: int, **overrides) -> Bar:
    fields = {
        "epoch": epoch,
        "open": 100.0,
        "high": 101.0,
        "low": 99.0,
        "close": 100.5,
        "volume": 10,
        "bid_volume": 4,
        "ask_volume": 6,
        "num_trades": 7,
        # The series stores provenance and never reads it; these tests are about
        # the store. Overridable, so a test that does care can say so.
        "source": SOURCE_LIVE,
    }
    fields.update(overrides)
    return Bar(**fields)


def test_upsert_same_epoch_overwrites() -> None:
    series = BarSeries()
    series.upsert(_bar(600, close=100.0, volume=5))
    series.upsert(_bar(600, close=101.5, volume=9))

    assert len(series) == 1
    latest = series.latest()
    assert latest is not None
    assert latest.close == 101.5
    assert latest.volume == 9


def test_latest_and_bar_at_or_after_ordering() -> None:
    series = BarSeries()
    for epoch in (180, 60, 120):  # out-of-order arrival
        series.upsert(_bar(epoch, close=float(epoch)))

    assert series.latest().epoch == 180
    assert series.bar_at_or_after(61).epoch == 120
    assert series.bar_at_or_after(120).epoch == 120
    assert series.bar_at_or_after(181) is None
    assert series.epochs() == [60, 120, 180]


def test_coverage_full_window() -> None:
    series = BarSeries()
    now = 600_000  # minute-aligned
    # Opening-edge keys: 10 bars covering [now-600, now). The bar keyed ``now`` is
    # the minute being traded right now and is not part of the closed window.
    for epoch in range(now - 600, now, 60):
        series.upsert(_bar(epoch))

    assert series.coverage(600, now_epoch=now) == 1.0


def test_coverage_partial_and_outside_window() -> None:
    series = BarSeries()
    now = 600_000
    for epoch in (now - 60, now - 120, now - 180, now - 240):
        series.upsert(_bar(epoch))
    series.upsert(_bar(now - 600))  # exactly at the open boundary: INCLUDED, 5 of 10
    series.upsert(_bar(now))  # the in-progress minute: excluded (opening-edge key)
    series.upsert(_bar(now - 6_000))  # far outside

    assert series.coverage(600, now_epoch=now) == 0.5


def test_coverage_unaligned_now_floors_to_minute() -> None:
    series = BarSeries()
    now = 600_037  # 37s into the current minute
    # floor(now) is 600_000, so the two closed minutes are 599_880 and 599_940.
    series.upsert(_bar(599_940))
    series.upsert(_bar(599_880))

    assert series.coverage(120, now_epoch=now) == 1.0


def test_maxlen_eviction_drops_oldest() -> None:
    series = BarSeries(maxlen=3)
    for epoch in (60, 120, 180, 240):
        series.upsert(_bar(epoch))

    assert len(series) == 3
    assert series.epochs() == [120, 180, 240]


def test_clear_empties_series() -> None:
    series = BarSeries()
    series.upsert(_bar(60))
    series.clear()

    assert len(series) == 0
    assert series.latest() is None
    assert series.coverage(300, now_epoch=600) == 0.0
