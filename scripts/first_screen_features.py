"""Per-session features of the first edge screen: rolling flow, slot norms, candles and levels.

The definitions are P3 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``. A value stamped
at minute ``m`` reads no bar after ``m``, and a level known at ``t0`` reads no bar at or after it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

from booksmart.products.base import MarketHoursSpec
from scripts.first_screen_data import (
    SESSION_MINUTES,
    MinuteBar,
    clock_minute,
    session_minute,
    session_start,
)

SLOT_MINUTES = 30
SLOTS = SESSION_MINUTES // SLOT_MINUTES
NORM_SESSIONS = 20
MIN_NORM_VALUES = 20
METRICS = ("d15", "d60", "r60", "rng60")
IB_MINUTES = 60
DEFENDED_WICK = 0.50
CLOSE_HIGH = 0.67
CLOSE_LOW = 0.33
SMALL_BODY = 0.25
STRONG_BODY = 0.60
PUSHBACK_WICK = 0.33
FLOW_FLAT_SHARE = 0.02

Grid = Sequence[MinuteBar | None]
Series = list[float | None]
SlotValues = dict[str, list[list[float]]]


@dataclass(frozen=True)
class Session:
    """One admitted trading date on its front contract; ``bars[m]`` is minute ``m`` or None."""

    day: date
    contract: str
    start: datetime
    bars: tuple[MinuteBar | None, ...]


@dataclass(frozen=True)
class Features:
    d15: Series
    r15: Series
    d60: Series
    r60: Series
    rng60: Series


@dataclass(frozen=True)
class Norms:
    """Per metric, one value per slot: the nearest-rank median and p90, or None."""

    median: dict[str, Series]
    p90: dict[str, Series]


@dataclass(frozen=True)
class Candle:
    start: int
    open: float
    high: float
    low: float
    close: float
    volume: float
    delta: float


def build_session(day: date, contract: str, bars: list[MinuteBar], tz: ZoneInfo) -> Session:
    """Place each bar at its session minute; a bar in the daily break is left out."""
    grid: list[MinuteBar | None] = [None] * SESSION_MINUTES
    for bar in bars:
        minute = session_minute(bar.at, tz)
        if minute < SESSION_MINUTES:
            grid[minute] = bar
    return Session(day, contract, session_start(day, tz), tuple(grid))


def _mirror_bar(bar: MinuteBar) -> MinuteBar:
    return replace(
        bar, open=-bar.open, high=-bar.low, low=-bar.high, close=-bar.close, delta=-bar.delta
    )


def mirror(session: Session) -> Session:
    """Every price negated, high and low swapped, every delta negated (P3)."""
    return replace(
        session, bars=tuple(None if bar is None else _mirror_bar(bar) for bar in session.bars)
    )


def rolling(bars: Grid, width: int) -> tuple[Series, Series, Series]:
    """``D_W``, ``R_W`` and ``RNG_W`` at each minute; None unless both end bars exist."""
    delta: Series = [None] * len(bars)
    ret: Series = [None] * len(bars)
    rng: Series = [None] * len(bars)
    for minute in range(width - 1, len(bars)):
        first, last = bars[minute - width + 1], bars[minute]
        if first is None or last is None:
            continue
        present = [bar for bar in bars[minute - width + 1 : minute + 1] if bar is not None]
        delta[minute] = sum(bar.delta for bar in present)
        ret[minute] = last.close - first.open
        rng[minute] = max(bar.high for bar in present) - min(bar.low for bar in present)
    return delta, ret, rng


def features_of(session: Session) -> Features:
    d15, r15, _ = rolling(session.bars, 15)
    d60, r60, rng60 = rolling(session.bars, 60)
    return Features(d15, r15, d60, r60, rng60)


def slot_values(feats: Features) -> SlotValues:
    """The absolute defined values of each norm metric, grouped by slot."""
    grouped: SlotValues = {}
    for metric in METRICS:
        slots: list[list[float]] = [[] for _ in range(SLOTS)]
        for minute, value in enumerate(getattr(feats, metric)):
            if value is not None:
                slots[minute // SLOT_MINUTES].append(abs(value))
        grouped[metric] = slots
    return grouped


def nearest_rank(values: list[float], pct: int) -> float | None:
    """``sorted[ceil(pct * n / 100) - 1]`` in integer arithmetic; None under 20 values."""
    if len(values) < MIN_NORM_VALUES:
        return None
    return sorted(values)[(pct * len(values) + 99) // 100 - 1]


def prior_window(history: list[SlotValues], k: int) -> list[SlotValues]:
    """The slot values of the 20 sessions before position ``k``, never ``k`` itself (P3)."""
    if k < NORM_SESSIONS:
        raise ValueError(f"session {k} has fewer than {NORM_SESSIONS} sessions before it")
    return history[k - NORM_SESSIONS : k]


def norms_for(window: list[SlotValues], upper: int = 90) -> Norms:
    """Per slot, the median and the ``upper`` percentile, which ``Norms.p90`` holds."""
    median: dict[str, Series] = {}
    p90: dict[str, Series] = {}
    for metric in METRICS:
        pooled = [
            [value for values in window for value in values[metric][slot]] for slot in range(SLOTS)
        ]
        median[metric] = [nearest_rank(values, 50) for values in pooled]
        p90[metric] = [nearest_rank(values, upper) for values in pooled]
    return Norms(median, p90)


def candle(bars: Grid, start: int, width: int) -> Candle | None:
    """The candle of minutes ``[start, start + width)``; None when it holds no bar."""
    if start < 0:
        return None
    present = [bar for bar in bars[start : start + width] if bar is not None]
    if not present:
        return None
    return Candle(
        start,
        present[0].open,
        max(bar.high for bar in present),
        min(bar.low for bar in present),
        present[-1].close,
        sum(bar.volume for bar in present),
        sum(bar.delta for bar in present),
    )


def shape(c: Candle) -> str:
    """The V1 state of a candle, rules in their order (``candlestick-specialist-plan.md:207``)."""
    full = c.high - c.low
    if full <= 0:
        return "NO_CONTROL"
    top, bottom = max(c.open, c.close), min(c.open, c.close)
    body = (top - bottom) / full
    upper = (c.high - top) / full
    lower = (bottom - c.low) / full
    location = (c.close - c.low) / full
    if lower >= DEFENDED_WICK and location >= CLOSE_HIGH:
        return "BUYERS_DEFENDED_LOW"
    if upper >= DEFENDED_WICK and location <= CLOSE_LOW:
        return "SELLERS_DEFENDED_HIGH"
    if body <= SMALL_BODY or c.close == c.open:
        return "NO_CONTROL"
    if c.close > c.open:
        if body >= STRONG_BODY and location >= CLOSE_HIGH:
            return "BUYERS_IN_CONTROL"
        if upper >= PUSHBACK_WICK:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if body >= STRONG_BODY and location <= CLOSE_LOW:
        return "SELLERS_IN_CONTROL"
    if lower >= PUSHBACK_WICK:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow(c: Candle, side: str) -> str:
    """FLAT, WITH or AGAINST: the candle's delta read against ``side``, not its colour (P3)."""
    if c.volume <= 0 or abs(c.delta) / c.volume < FLOW_FLAT_SHARE:
        return "FLAT"
    if (c.delta > 0) == (side == "LONG"):
        return "WITH"
    return "AGAINST"


def cash_open_minute(hours: MarketHoursSpec) -> int:
    """The session minute of the cash open: 930 for 09:30 New York time."""
    return clock_minute(hours.cash_session[0])


def _extremes(bars: Grid) -> list[float]:
    present = [bar for bar in bars if bar is not None]
    if not present:
        return []
    return [max(bar.high for bar in present), min(bar.low for bar in present)]


def references(session: Session, prior: Session | None, t0: int, cash_open: int) -> list[float]:
    """The levels known at minute ``t0`` (P3): VWAP, then prior, overnight and IB extremes."""
    levels: list[float] = []
    before = [bar for bar in session.bars[:t0] if bar is not None]
    volume = sum(bar.volume for bar in before)
    if volume > 0:
        weighted = sum((bar.high + bar.low + bar.close) / 3 * bar.volume for bar in before)
        levels.append(weighted / volume)
    if prior is not None and prior.contract == session.contract:
        levels += _extremes(prior.bars)
    if t0 >= cash_open:
        levels += _extremes(session.bars[:cash_open])
    if t0 >= cash_open + IB_MINUTES:
        levels += _extremes(session.bars[cash_open : cash_open + IB_MINUTES])
    return levels


def trend_side(feats: Features, norms: Norms, minute: int) -> str | None:
    """The 1h trend at ``minute`` (P3): LONG, SHORT, or None when either test fails."""
    if minute < 0:
        return None
    ret, delta = feats.r60[minute], feats.d60[minute]
    slot = minute // SLOT_MINUTES
    ret_norm, delta_norm = norms.median["r60"][slot], norms.median["d60"][slot]
    if ret is None or delta is None or ret_norm is None or delta_norm is None:
        return None
    if abs(ret) < ret_norm or abs(delta) < delta_norm:
        return None
    if ret > 0 and delta > 0:
        return "LONG"
    if ret < 0 and delta < 0:
        return "SHORT"
    return None
