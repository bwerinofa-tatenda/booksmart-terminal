"""The session's price change in points, read from the minute bars."""

from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone

from ...products.base import MarketHoursSpec
from .series import BarSeries, data_age_seconds


class SessionChangeProvider:
    """Latest close less the open of the bar at the session's open minute.

    Returns ``None`` when the series is empty, the latest bar is older than
    ``staleness_s``, or no bar is keyed exactly at the open minute. A later bar
    never stands in for the anchor.
    """

    def __init__(
        self, series: BarSeries, market_hours: MarketHoursSpec, *, staleness_s: float
    ) -> None:
        self._series = series
        self._market_hours = market_hours
        self._staleness_s = staleness_s

    def _session_open_epoch(self, now_epoch: int) -> int:
        tz = self._market_hours.tz
        local = datetime.fromtimestamp(now_epoch, tz=timezone.utc).astimezone(tz)
        # Built on the local calendar date, so the open stays at the same wall
        # time across a daylight time change.
        opened = datetime.combine(local.date(), self._market_hours.open, tzinfo=tz)
        if opened > local:
            opened = datetime.combine(
                local.date() - timedelta(days=1), self._market_hours.open, tzinfo=tz
            )
        return int(opened.timestamp())

    def get_session_points(self, *, now_epoch: int | None = None) -> float | None:
        now = int(time.time()) if now_epoch is None else now_epoch
        latest = self._series.latest()
        if latest is None:
            return None
        if data_age_seconds(latest, now) > self._staleness_s:
            return None
        open_epoch = self._session_open_epoch(now)
        anchor = self._series.bar_at_or_after(open_epoch)
        if anchor is None or anchor.epoch != open_epoch:
            return None
        return round(latest.close - anchor.open, 4)
