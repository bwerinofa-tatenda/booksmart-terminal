"""Bar-derived window returns, injected into DeltaTracker as ``returns_provider``."""

from __future__ import annotations

import time

from .series import BarSeries, data_age_seconds


class BarReturnsProvider:
    """Computes ``returns_points`` / ``returns_pct`` from closed minute bars.

    Returns ``None`` (the caller propagates it as None) when the series is
    empty, the latest bar is older than ``staleness_s``, window coverage is
    below ``min_coverage`` (a coarse near-empty floor), no anchor bar exists at
    the window start, or the measured span between the anchor and the latest bar
    is shorter than ``span_floor`` of the window. The single window-proportional
    span check scales with window length: a few missing edge minutes barely dent
    a long window's span but legitimately collapse a short one, so a 5m window
    stays tight while a 4h/8h window survives routine edge gaps.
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

    def get_returns(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        now = int(time.time()) if now_epoch is None else now_epoch
        latest = self._series.latest()
        if latest is None:
            return None
        if data_age_seconds(latest, now) > self._staleness_s:
            return None
        if self._series.coverage(window_seconds, now_epoch=now) < self._min_coverage:
            return None
        floor = now - (now % 60)
        # coverage() counts the closed minutes ``[floor - W, floor)``, so the first
        # bar inside the window is the one keyed exactly ``floor - W`` and its open
        # is the displacement origin. Anchor selection is kept identical to the
        # window coverage is measured over, so the two can never disagree.
        anchor = self._series.bar_at_or_after(floor - window_seconds)
        if anchor is None:
            return None
        # Span-integrity guard (F3): require the measured span between the anchor
        # and the latest bar to cover at least ``span_floor`` of the window. The
        # anchor OPENS its minute and the latest bar CLOSES its own, so the span the
        # endpoints actually measure is ``latest.epoch - anchor.epoch + 60``. This
        # one window-proportional check replaces the former absolute-slot head and
        # tail guards: it scales with window length, so a few missing edge minutes
        # only collapse a short window while a 4h/8h window validates on most of
        # its span.
        if latest.epoch - anchor.epoch + 60 < self._span_floor * window_seconds:
            return None
        points = latest.close - anchor.open
        pct = points / anchor.open * 100 if anchor.open else 0.0
        return {"returns_points": round(points, 4), "returns_pct": round(pct, 4)}
