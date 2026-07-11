"""Bar-derived window high-low range, injected into DeltaTracker as ``range_provider``."""

from __future__ import annotations

import time

from .series import BarSeries


class BarRangeProvider:
    """Computes ``range_points`` (max high - min low) from closed minute bars.

    Window-acceptance gates mirror ``BarReturnsProvider`` exactly (staleness /
    min_coverage / anchor-at-or-after / span_floor) so a window that yields
    returns also yields a range, and vice versa. The range is taken over exactly
    the span returns measures displacement across — the anchor bar through the
    latest bar — which guarantees ``range >= |displacement|`` at every window
    (max-high >= both endpoint prices, min-low <= both), the invariant the
    vol/price axis divergence rests on.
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
        # Range over exactly the returns span: anchor bar (its OPEN is the
        # displacement origin) through latest bar (its CLOSE is the endpoint).
        # ``latest`` may be a provisional bar whose end label sits ahead of
        # ``floor`` (backfill delivers the in-progress bar — see
        # BarReturnsProvider), so a ``floor``-capped population would drop the
        # returns endpoint and could report range < |displacement|. Spanning
        # [anchor, latest] cannot: both endpoints are inside the bar set.
        bars = self._series.bars_between(anchor.epoch, latest.epoch)
        hi = max(b.high for b in bars)
        lo = min(b.low for b in bars)
        return {"range_points": round(hi - lo, 4)}
