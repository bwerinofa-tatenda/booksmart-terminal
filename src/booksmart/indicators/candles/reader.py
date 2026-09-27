"""Loader and live reader: closed candles from stored one-minute bars."""

from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, NamedTuple

from ...killzones.scheduler import recent_trading_dates, session_group_window_utc
from ...products.registry import get_active_product
from ..liquidity.historical_levels import (
    _LEVEL_TAPES,
    _bar_key_bounds,
    _product_root,
    _trading_date_window_utc,
)
from .model import (
    Candle,
    aggregate,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)

if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...feeds.bars.series import Bar
    from ...products.base import MarketHoursSpec

logger = logging.getLogger(__name__)

LIVE_TRADING_DATES = 12
SETTLE_SECONDS = 150
SLOT_SECONDS = 900
EXTREME_LOOKBACK_DAYS = 10

_SESSION_GROUPS = ("ASIA", "LON", "NY")


class Day(NamedTuple):
    trading_date: date
    bars: list[Bar]
    start_epoch: int
    end_epoch: int


async def load_days(
    bar_repo: BarRepository,
    root: str,
    now: datetime,
    n_dates: int,
    market_hours: MarketHoursSpec | None = None,
) -> list[Day]:
    """Front-month minute bars per CME trading date, newest date first."""
    mh = market_hours or get_active_product().market_hours
    # The evening session belongs to the trading date it opens, so shift past midnight.
    shift = timedelta(days=1) - timedelta(hours=mh.open.hour, minutes=mh.open.minute)
    days = []
    for trading_date in recent_trading_dates(n_dates, now=now + shift):
        start, end = _trading_date_window_utc(trading_date, mh)
        start_key, end_key = _bar_key_bounds(start, end)
        bars = await bar_repo.load_front_month_range(
            root, start_key, end_key, sources=_LEVEL_TAPES
        )
        days.append(Day(trading_date, bars, start_key, end_key + 60))
    return days


def _rounded(value: float | None, places: int = 4) -> float | None:
    return None if value is None else round(value, places)


def _candle_dict(candle: Candle, prior: list[Candle], dailies: list[Candle]) -> dict:
    shape = shape_of(candle)
    last = prior[-1] if prior else None
    closed = [d for d in dailies if d.end_epoch <= candle.start_epoch]
    closed = closed[-EXTREME_LOOKBACK_DAYS:]
    full = len(closed) == EXTREME_LOOKBACK_DAYS
    return {
        "state": classify_candle(shape),
        "flow": flow_state(candle, shape),
        "start_epoch": candle.start_epoch,
        "end_epoch": candle.end_epoch,
        "open": candle.open,
        "high": candle.high,
        "low": candle.low,
        "close": candle.close,
        "body_share": _rounded(shape.body_share if shape else None),
        "upper_wick_share": _rounded(shape.upper_wick_share if shape else None),
        "lower_wick_share": _rounded(shape.lower_wick_share if shape else None),
        "close_location": _rounded(shape.close_location if shape else None),
        "size_ratio": _rounded(size_ratio(candle, prior)),
        "range_per_delta": _rounded(range_per_delta(candle), 6),
        "prior_high": last.high if last else None,
        "prior_low": last.low if last else None,
        "prior_close": last.close if last else None,
        "prior_mid": (last.high + last.low) / 2 if last else None,
        "at_10d_high": candle.high >= max(d.high for d in closed) if full else None,
        "at_10d_low": candle.low <= min(d.low for d in closed) if full else None,
    }


def _session_candles(days: list[Day], cutoff_epoch: int, dailies: list[Candle]) -> dict:
    sessions = {}
    newest_first = sorted(days, key=lambda d: d.start_epoch, reverse=True)
    for group in _SESSION_GROUPS:
        for day in newest_first:
            start, end = session_group_window_utc(group, day.trading_date)
            end_epoch = int(end.timestamp())
            if end_epoch > cutoff_epoch:
                continue
            candle = aggregate(day.bars, group, int(start.timestamp()), end_epoch)
            if candle is not None:
                sessions[group] = _candle_dict(candle, [], dailies)
                break
    return sessions


def build_payload(days: list[Day], cutoff_epoch: int) -> dict:
    """The ctx payload for candles closed by cutoff_epoch; {} with no 15m candle."""
    series: dict[str, list[Candle]] = {
        "15m": [],
        "30m": [],
        "1h": [],
        "4h": [],
        "daily": [],
    }
    for day in sorted(days, key=lambda d: d.start_epoch):
        built = build_day(day.bars, day.start_epoch, day.end_epoch, cutoff_epoch)
        for timeframe, candles in built.items():
            series[timeframe].extend(candles)
    if not series["15m"]:
        return {}
    timeframes = {
        timeframe: _candle_dict(candles[-1], candles[:-1], series["daily"])
        for timeframe, candles in series.items()
        if candles
    }
    relation = ""
    if "4h" in timeframes and "30m" in timeframes:
        relation = relate(
            lean_of(timeframes["4h"]["state"]), lean_of(timeframes["30m"]["state"])
        )
    return {
        "as_of_epoch": series["15m"][-1].end_epoch,
        "relation": relation,
        "timeframes": timeframes,
        "sessions": _session_candles(days, cutoff_epoch, series["daily"]),
    }


class CandleReader:
    """Holds the latest candle payload and recomputes it once per settled 15m slot."""

    def __init__(self, bar_repo: BarRepository, instrument: str) -> None:
        self._repo = bar_repo
        self._instrument = instrument
        self._payload: dict = {}
        self._slot: int | None = None

    def get_state(self, instrument: str | None = None) -> dict:
        return self._payload

    def repoint(self, instrument: str) -> None:
        self._instrument = instrument
        self._payload = {}
        self._slot = None

    async def refresh(self, now: datetime) -> bool:
        """Recompute when a new slot has settled. Never raises; True on a new payload."""
        cutoff = int(now.timestamp()) - SETTLE_SECONDS
        slot = cutoff // SLOT_SECONDS
        if slot == self._slot:
            return False
        try:
            root = _product_root(self._instrument)
            days = await load_days(self._repo, root, now, LIVE_TRADING_DATES)
            payload = await asyncio.to_thread(build_payload, days, cutoff)
        except Exception:
            logger.warning("candles.refresh_failed", exc_info=True)
            return False
        if not payload:
            return False
        self._payload = payload
        self._slot = slot
        return True
