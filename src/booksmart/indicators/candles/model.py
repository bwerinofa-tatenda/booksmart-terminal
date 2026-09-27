"""Closed-candle model: shape, state and flow from one-minute bars."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...feeds.bars.series import Bar

TIMEFRAMES = ("15m", "30m", "1h", "4h", "daily")
STEP_SECONDS = {"15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}

STRONG_BODY_SHARE = 0.60
SMALL_BODY_SHARE = 0.25
DEFENDED_WICK_SHARE = 0.50
PUSHBACK_WICK_SHARE = 0.33
CLOSE_HIGH_SHARE = 0.67
CLOSE_LOW_SHARE = 0.33
FLOW_FLAT_SHARE = 0.02
SIZE_LOOKBACK = 10
MIN_COVERAGE = 0.5

_UP = frozenset({"BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW", "BUYERS_LEAN"})
_DOWN = frozenset({"SELLERS_IN_CONTROL", "SELLERS_DEFENDED_HIGH", "SELLERS_LEAN"})

_RELATION = {
    ("UP", "UP"): "BUYERS_HOLD_BOTH",
    ("DOWN", "DOWN"): "SELLERS_HOLD_BOTH",
    ("UP", "DOWN"): "CORRECTION_AGAINST_BUYERS",
    ("DOWN", "UP"): "CORRECTION_AGAINST_SELLERS",
    ("UP", "NONE"): "PAUSE_UNDER_BUYERS",
    ("DOWN", "NONE"): "PAUSE_UNDER_SELLERS",
    ("NONE", "UP"): "BUYERS_STEPPING_IN",
    ("NONE", "DOWN"): "SELLERS_STEPPING_IN",
    ("NONE", "NONE"): "NO_CONTROL",
}


@dataclass(frozen=True)
class Candle:
    timeframe: str
    start_epoch: int
    end_epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int
    bar_count: int


@dataclass(frozen=True)
class CandleShape:
    body_share: float
    upper_wick_share: float
    lower_wick_share: float
    close_location: float
    direction: int


def aggregate(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> Candle | None:
    """One candle over bars keyed in [start_epoch, end_epoch), or None if thin."""
    sel = [b for b in bars if start_epoch <= b.epoch < end_epoch]
    expected = (end_epoch - start_epoch) // 60
    if not sel or len(sel) < MIN_COVERAGE * expected:
        return None
    first = min(sel, key=lambda b: b.epoch)
    last = max(sel, key=lambda b: b.epoch)
    return Candle(
        timeframe=timeframe,
        start_epoch=start_epoch,
        end_epoch=end_epoch,
        open=float(first.open),
        high=max(float(b.high) for b in sel),
        low=min(float(b.low) for b in sel),
        close=float(last.close),
        volume=sum(int(b.volume) for b in sel),
        # bid_volume is the BUY aggressor on this tape (D578).
        delta=sum(int(b.bid_volume) - int(b.ask_volume) for b in sel),
        bar_count=len(sel),
    )


def build_candles(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> list[Candle]:
    """Candles of one timeframe, anchored on the session open at start_epoch."""
    if timeframe == "daily":
        daily = aggregate(bars, timeframe, start_epoch, end_epoch)
        return [daily] if daily is not None else []
    step = STEP_SECONDS[timeframe]
    buckets: dict[int, list[Bar]] = {}
    for bar in bars:
        if start_epoch <= bar.epoch < end_epoch:
            buckets.setdefault((bar.epoch - start_epoch) // step, []).append(bar)
    candles = []
    for index in sorted(buckets):
        edge = start_epoch + index * step
        candle = aggregate(buckets[index], timeframe, edge, min(edge + step, end_epoch))
        if candle is not None:
            candles.append(candle)
    return candles


def build_day(
    bars: Sequence[Bar], start_epoch: int, end_epoch: int, cutoff_epoch: int | None
) -> dict[str, list[Candle]]:
    """Every timeframe's candles for one trading date, closed by cutoff_epoch."""
    day = {}
    for timeframe in TIMEFRAMES:
        candles = build_candles(bars, timeframe, start_epoch, end_epoch)
        if cutoff_epoch is not None:
            candles = [c for c in candles if c.end_epoch <= cutoff_epoch]
        day[timeframe] = candles
    return day


def shape_of(candle: Candle) -> CandleShape | None:
    """Shares of the full range; None when the candle has no range."""
    full = candle.high - candle.low
    if full <= 0:
        return None
    top = max(candle.open, candle.close)
    bottom = min(candle.open, candle.close)
    direction = 0
    if candle.close > candle.open:
        direction = 1
    elif candle.close < candle.open:
        direction = -1
    return CandleShape(
        body_share=(top - bottom) / full,
        upper_wick_share=(candle.high - top) / full,
        lower_wick_share=(bottom - candle.low) / full,
        close_location=(candle.close - candle.low) / full,
        direction=direction,
    )


def classify_candle(shape: CandleShape | None) -> str:
    """Name which side held the candle. Rule order is load-bearing."""
    if shape is None:
        return "NO_CONTROL"
    if (
        shape.lower_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location >= CLOSE_HIGH_SHARE
    ):
        return "BUYERS_DEFENDED_LOW"
    if (
        shape.upper_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location <= CLOSE_LOW_SHARE
    ):
        return "SELLERS_DEFENDED_HIGH"
    if shape.body_share <= SMALL_BODY_SHARE or shape.direction == 0:
        return "NO_CONTROL"
    if shape.direction > 0:
        if shape.body_share >= STRONG_BODY_SHARE and shape.close_location >= CLOSE_HIGH_SHARE:
            return "BUYERS_IN_CONTROL"
        if shape.upper_wick_share >= PUSHBACK_WICK_SHARE:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if shape.body_share >= STRONG_BODY_SHARE and shape.close_location <= CLOSE_LOW_SHARE:
        return "SELLERS_IN_CONTROL"
    if shape.lower_wick_share >= PUSHBACK_WICK_SHARE:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow_state(candle: Candle, shape: CandleShape | None) -> str:
    """The candle's own delta against its direction."""
    if shape is None or shape.direction == 0 or candle.volume <= 0:
        return "FLOW_FLAT"
    if abs(candle.delta / candle.volume) < FLOW_FLAT_SHARE:
        return "FLOW_FLAT"
    if (candle.delta > 0) == (shape.direction > 0):
        return "FLOW_WITH"
    return "FLOW_AGAINST"


def lean_of(state: str) -> str:
    if state in _UP:
        return "UP"
    if state in _DOWN:
        return "DOWN"
    return "NONE"


def relate(long_lean: str, short_lean: str) -> str:
    """Name how the short candle sits inside the long one."""
    return _RELATION[(long_lean, short_lean)]


def size_ratio(candle: Candle, prior: Sequence[Candle]) -> float | None:
    """Range over the mean range of the last SIZE_LOOKBACK prior candles."""
    if len(prior) < SIZE_LOOKBACK:
        return None
    ranges = [p.high - p.low for p in prior[-SIZE_LOOKBACK:]]
    mean = sum(ranges) / SIZE_LOOKBACK
    if mean <= 0:
        return None
    return (candle.high - candle.low) / mean


def range_per_delta(candle: Candle) -> float | None:
    """Points of range per contract of net aggressive volume."""
    if candle.delta == 0:
        return None
    return (candle.high - candle.low) / abs(candle.delta)
