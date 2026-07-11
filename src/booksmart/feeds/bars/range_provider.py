"""Bar-derived window high-low range, injected into DeltaTracker as ``range_provider``."""

from __future__ import annotations

import time

from .series import BarSeries


class BarRangeProvider:
    """Computes ``range_points`` (max high - min low) from closed minute bars.

    Window-acceptance gates mirror ``BarReturnsProvider`` exactly (staleness /
    min_coverage / anchor-at-or-after / span_floor) so the range axis and the
    returns axis describe the same window population: a window that yields
    returns also yields a range, and vice versa.
    """

    def __init__(
        self,
        series: BarSeries,
        *,
        staleness_s: float = 180.0,
        min_coverage: float = 0.25,
        span_floor: float = 0.75,
    ) -> None:
        self._series = series
        self._staleness_s = staleness_s
        self._min_coverage = min_coverage
        self._span_floor = span_floor

    def get_range(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        now = int(time.time()) if now_epoch is None else now_epoch
        latest = self._series.latest()
        if latest is None:
            return None
        if now - latest.epoch > self._staleness_s:
            return None
        if self._series.coverage(window_seconds, now_epoch=now) < self._min_coverage:
            return None
        floor = now - (now % 60)
        anchor = self._series.bar_at_or_after(floor - window_seconds + 60)
        if anchor is None:
            return None
        if latest.epoch - anchor.epoch + 60 < self._span_floor * window_seconds:
            return None
        bars = self._series.bars_in_window(window_seconds, now_epoch=now)
        if not bars:
            return None
        hi = max(b.high for b in bars)
        lo = min(b.low for b in bars)
        return {"range_points": round(hi - lo, 4)}
