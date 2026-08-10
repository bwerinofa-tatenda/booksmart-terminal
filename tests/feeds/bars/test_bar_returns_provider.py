"""Tests for the bar-derived returns provider."""

from __future__ import annotations

from booksmart.feeds.bars.returns import BarReturnsProvider
from booksmart.feeds.bars.series import SOURCE_LIVE, Bar, BarSeries

NOW = 600_000  # minute-aligned probe time


def _bar(epoch: int, open_: float = 100.0, close: float = 100.0) -> Bar:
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


def _full_series(window_seconds: int, first_open: float, last_close: float) -> BarSeries:
    """One bar per minute with end labels covering (NOW - window, NOW]."""
    series = BarSeries()
    epochs = list(range(NOW - window_seconds + 60, NOW + 60, 60))
    for i, epoch in enumerate(epochs):
        open_ = first_open if i == 0 else 100.0
        close = last_close if i == len(epochs) - 1 else 100.0
        series.upsert(_bar(epoch, open_=open_, close=close))
    return series


def test_rising_window_returns_points_and_pct() -> None:
    provider = BarReturnsProvider(_full_series(300, first_open=100.0, last_close=110.0))

    assert provider.get_returns(300, now_epoch=NOW) == {
        "returns_points": 10.0,
        "returns_pct": 10.0,
    }


def test_falling_window_returns_negative() -> None:
    provider = BarReturnsProvider(_full_series(300, first_open=110.0, last_close=99.0))

    result = provider.get_returns(300, now_epoch=NOW)
    assert result == {"returns_points": -11.0, "returns_pct": -10.0}


def test_rounding_to_four_decimals() -> None:
    provider = BarReturnsProvider(_full_series(300, first_open=3.0, last_close=3.0001))

    result = provider.get_returns(300, now_epoch=NOW)
    assert result == {"returns_points": 0.0001, "returns_pct": 0.0033}


def test_none_when_series_empty() -> None:
    provider = BarReturnsProvider(BarSeries())

    assert provider.get_returns(300, now_epoch=NOW) is None


def test_none_when_stale() -> None:
    provider = BarReturnsProvider(_full_series(300, 100.0, 101.0), staleness_s=180.0)

    assert provider.get_returns(300, now_epoch=NOW + 181) is None


def test_future_end_label_is_not_stale() -> None:
    # Backfill can deliver the in-progress bar whose end label is ahead of now.
    series = _full_series(300, 100.0, 102.0)
    series.upsert(_bar(NOW + 60, close=103.0))
    provider = BarReturnsProvider(series)

    result = provider.get_returns(300, now_epoch=NOW)
    assert result is not None
    assert result["returns_points"] == 3.0  # latest (provisional) close wins


def test_none_when_coverage_below_minimum() -> None:
    """Coverage below the coarse 0.25 floor (F3 D3b) -> None."""
    series = BarSeries()
    series.upsert(_bar(NOW, close=101.0))
    series.upsert(_bar(NOW - 60))
    provider = BarReturnsProvider(series, min_coverage=0.25)

    assert provider.get_returns(600, now_epoch=NOW) is None  # 2/10 slots = 0.2 < 0.25


def test_coverage_at_quarter_boundary_is_coarse_floor() -> None:
    """Coverage is only a coarse near-empty floor at 0.25 (F3 D3b).

    A 600s window (10 slots) with slots 8,9,10 present is coverage 0.3, above the
    0.25 floor, so coverage no longer gates here. The binding check is the span
    guard: anchor slot 8 -> latest slot 10 spans 180s, far short of 0.75 * 600 =
    450s, so the provider declines on span even though coverage clears -- and it
    still declines when the floor is dropped well below 0.3, proving coverage is
    not the limiting factor.
    """
    series = BarSeries()
    series.upsert(_bar(NOW - 120, open_=100.0))   # slot 8
    series.upsert(_bar(NOW - 60, open_=100.0))    # slot 9
    series.upsert(_bar(NOW, open_=100.0, close=101.0))  # slot 10
    provider = BarReturnsProvider(series)

    assert provider.get_returns(600, now_epoch=NOW) is None  # span 180s < 450s
    low = BarReturnsProvider(series, min_coverage=0.1)
    assert low.get_returns(600, now_epoch=NOW) is None  # still span-gated


def test_eight_hour_window_one_missing_edge_returns_value() -> None:
    """F3 span guard: an 8h window missing a single edge bar still RETURNS.

    The pre-F3 head guard required the anchor in slot 1/2, so one missing bar at
    the 8-hour-ago edge nulled the whole window. With the window-proportional
    span check (>= 0.75 of the window), 479 of 480 bars present anchors at slot 2,
    spanning window - 60s >> 0.75 * window, and yields a value.
    """
    window = 8 * 3600  # 28_800s, 480 one-minute slots
    epochs = list(range(NOW - window + 60, NOW + 60, 60))
    series = BarSeries(maxlen=len(epochs))
    for i, epoch in enumerate(epochs):
        if i == 0:
            continue  # missing leading edge bar -> anchor forced to slot 2
        close = 120.0 if i == len(epochs) - 1 else 100.0
        series.upsert(_bar(epoch, open_=100.0, close=close))
    provider = BarReturnsProvider(series)

    result = provider.get_returns(window, now_epoch=NOW)
    assert result is not None
    assert result["returns_points"] == 20.0


def test_bar_at_exact_window_start_is_not_anchor() -> None:
    """The bar labelled exactly NOW-window is an END label OUTSIDE the window.

    With end-of-interval semantics, the window coverage() counts is
    (floor-W, floor]; the bar at floor-W covers [floor-W-60, floor-W] and lies
    outside it. The anchor must be the first bar INSIDE the window, at
    floor-W+60. This test fails if the anchor reverts to ``floor - window``.
    """
    series = BarSeries()
    window = 300
    # Boundary bar (outside window): open 50.0 -> would give points 110-50=60.
    series.upsert(_bar(NOW - window, open_=50.0))
    # First in-window bar (correct anchor): open 100.0 -> points 110-100=10.
    for epoch in range(NOW - window + 60, NOW + 60, 60):
        close = 110.0 if epoch == NOW else 100.0
        series.upsert(_bar(epoch, open_=100.0, close=close))
    provider = BarReturnsProvider(series)

    result = provider.get_returns(window, now_epoch=NOW)
    assert result == {"returns_points": 10.0, "returns_pct": 10.0}


def test_end_label_semantics_anchor_open() -> None:
    """Anchor.open is read from the END-labelled bar at floor-W+60.

    This test pins the end-of-interval interpretation of epochs: it fails if
    epochs are reinterpreted as bar-OPEN labels (which would shift the anchor
    by one minute and read a different open).
    """
    series = _full_series(300, first_open=100.0, last_close=107.0)
    provider = BarReturnsProvider(series)

    result = provider.get_returns(300, now_epoch=NOW)
    # Anchor is the bar at NOW-240 (= floor-300+60), open 100.0; latest close 107.0.
    assert result == {"returns_points": 7.0, "returns_pct": 7.0}


def test_zero_anchor_open_guards_pct() -> None:
    provider = BarReturnsProvider(_full_series(300, first_open=0.0, last_close=4.0))

    result = provider.get_returns(300, now_epoch=NOW)
    assert result == {"returns_points": 4.0, "returns_pct": 0.0}


def test_short_window_too_short_span_returns_none() -> None:
    """F3 span guard: a 5m window whose measured span is too short -> None.

    Bars only at slots 3..5 of the 300s window: the anchor lands at slot 3, so
    the span (latest - anchor + 60 = 180s) is below 0.75 * 300 = 225s. Unlike a
    long window, a short window legitimately collapses when its leading minutes
    are missing, so the provider declines.
    """
    series = BarSeries()
    series.upsert(_bar(NOW - 120, open_=100.0))   # slot 3 (599_880) — anchor
    series.upsert(_bar(NOW - 60, open_=100.0))    # slot 4 (599_940)
    series.upsert(_bar(NOW, open_=100.0, close=110.0))  # slot 5 (600_000)
    provider = BarReturnsProvider(series)

    assert provider.get_returns(300, now_epoch=NOW) is None  # span 180s < 225s


# --- F3 window-proportional span guard --------------------------------------

# 5m window at NOW=600_000 (floor=600_000): window is (599_700, 600_000].
# Slot end-labels: slot1=599_760, slot2=599_820, slot3=599_880, slot4=599_940,
# slot5=600_000. Span floor at 0.75 needs span >= 0.75*300 = 225s.


def test_span_just_below_floor_returns_none() -> None:
    """Span 180s (slots 3..5) is below 0.75 * 300 = 225s -> None."""
    series = BarSeries()
    series.upsert(_bar(NOW - 120, open_=100.0))   # slot 3 (599_880) — anchor
    series.upsert(_bar(NOW - 60, open_=100.0))    # slot 4 (599_940)
    series.upsert(_bar(NOW, open_=100.0, close=110.0))  # slot 5 (600_000)
    provider = BarReturnsProvider(series)

    assert provider.get_returns(300, now_epoch=NOW) is None


def test_span_at_floor_returns_value() -> None:
    """Span 240s (slots 2..5) meets 0.75 * 300 = 225s -> value."""
    series = BarSeries()
    series.upsert(_bar(NOW - 180, open_=100.0))   # slot 2 (599_820) — anchor
    series.upsert(_bar(NOW - 120, open_=100.0))   # slot 3
    series.upsert(_bar(NOW - 60, open_=100.0))    # slot 4
    series.upsert(_bar(NOW, open_=100.0, close=104.0))  # slot 5
    provider = BarReturnsProvider(series)

    assert provider.get_returns(300, now_epoch=NOW) == {
        "returns_points": 4.0,
        "returns_pct": 4.0,
    }


def test_trailing_gap_shortens_span_below_floor_returns_none() -> None:
    """A trailing gap shortens the span below the floor -> None.

    Slots 1,2,3 present; the latest bar (slot 3) is two minutes behind the floor,
    so the span (slot 1 -> slot 3 = 180s) falls below 0.75 * 300 = 225s. The
    span check subsumes the former tail guard.
    """
    series = BarSeries()
    series.upsert(_bar(NOW - 240, open_=100.0))   # slot 1 (599_760) — anchor
    series.upsert(_bar(NOW - 180, open_=100.0))   # slot 2 (599_820)
    series.upsert(_bar(NOW - 120, open_=100.0, close=103.0))  # slot 3 (599_880) — latest
    provider = BarReturnsProvider(series)

    assert provider.get_returns(300, now_epoch=NOW) is None  # span 180s < 225s


def test_minor_trailing_gap_keeps_span_above_floor_returns_value() -> None:
    """A one-slot trailing gap leaves the span above the floor -> value.

    Slots 1..4 present; latest is slot 4 (one slot behind the floor), span
    slot 1 -> slot 4 = 240s >= 0.75 * 300 = 225s, so the return is reported.
    """
    series = BarSeries()
    series.upsert(_bar(NOW - 240, open_=100.0))   # slot 1 (anchor)
    series.upsert(_bar(NOW - 180, open_=100.0))   # slot 2
    series.upsert(_bar(NOW - 120, open_=100.0))   # slot 3
    series.upsert(_bar(NOW - 60, open_=100.0, close=102.0))  # slot 4 (latest)
    provider = BarReturnsProvider(series)

    assert provider.get_returns(300, now_epoch=NOW) == {
        "returns_points": 2.0,
        "returns_pct": 2.0,
    }
