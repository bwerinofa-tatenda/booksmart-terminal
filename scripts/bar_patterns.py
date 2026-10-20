"""Bar patterns on GC, ES and NQ candles: counts, forward moves and a verdict per cell.

Reads ``public.minute_bars`` for the front-month contracts of plan decision D3, builds the
live indicator's candles, counts ten two-to-eight-bar patterns on four timeframes, reads the
move after each in units of the prior five sessions' mean candle range, and prints a
markdown report (or writes it with ``--out``). Writes nothing to the database.
Every parameter is fixed in ``tasks/bar-patterns-plan-2026-10-20.md``.

Run from the host: ``docker compose exec`` is the only route to Postgres here, because the
caddy overlay clears its host port. Statistics come from ``bias_backtest``, imported.
"""

from __future__ import annotations

import argparse
import sys
from bisect import bisect_left
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

sys.path.insert(0, "src")

from bias_backtest import Verdict, half_of  # noqa: E402

from booksmart.feeds.bars.series import Bar  # noqa: E402
from booksmart.indicators.candles.model import (  # noqa: E402
    CLOSE_HIGH_SHARE,
    CLOSE_LOW_SHARE,
    Candle,
    build_candles,
)
from booksmart.indicators.liquidity.historical_levels import (  # noqa: E402
    _trading_date_window_utc,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402

PRODUCTS = ("GC", "ES", "NQ")
TIMEFRAMES = ("15m", "30m", "1h", "4h")
PATTERNS = ("OB", "ENG", "IB", "SC", "TBR", "KR", "FT", "PIN", "3BR", "NR7")
SIDES = ("LONG", "SHORT")

LAST_SESSION = date(2026, 10, 19)
WINDOWS = {
    "GC": (
        ("GCM6", date(2026, 3, 23), date(2026, 5, 26)),
        ("GCQ6", date(2026, 5, 27), date(2026, 7, 28)),
        ("GCZ6", date(2026, 8, 3), LAST_SESSION),
    ),
    "ES": (
        ("ESU6", date(2026, 6, 15), date(2026, 9, 17)),
        ("ESZ6", date(2026, 9, 18), LAST_SESSION),
    ),
    "NQ": (
        ("NQU6", date(2026, 6, 15), date(2026, 9, 17)),
        ("NQZ6", date(2026, 9, 18), LAST_SESSION),
    ),
}
DISCOVERY_LAST = {
    "GC": date(2026, 7, 1),
    "ES": date(2026, 8, 17),
    "NQ": date(2026, 8, 17),
}

UNIT_SESSIONS = 5
FLOOR = 1.0
WIDE = 1.5
SMALL = 0.5
TWEEZER = 0.1
WICK = 2 / 3
HI = CLOSE_HIGH_SHARE
LO = CLOSE_LOW_SHARE

HORIZONS = (1, 2, 4)
PRIMARY = 2
DAILY_BREAK_GAP = 3600

MIN_ROWS = 30
MIN_HALF_SESSIONS = 10
SLOT_MIN_ROWS = 10
ALPHA = 0.05
PERMUTATIONS = 10000
WINDOW_ORDER = ("asia", "london", "us data", "cash open", "midday", "close", "late")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")


@dataclass(frozen=True)
class Session:
    day: date
    contract: str
    candles: dict[str, list[Candle]]


@dataclass(frozen=True)
class Placed:
    candle: Candle
    day: date
    contract: str


@dataclass(frozen=True)
class Event:
    product: str
    timeframe: str
    pattern: str
    side: str
    when: int
    session: date
    half: str
    raw: dict[int, float | None]
    mfe: float
    mae: float
    excess: float


@dataclass(frozen=True)
class Measured:
    events: list[Event]
    baseline: dict[str, float]
    no_unit: int
    no_forward: int
    floor_share: dict[str, tuple[int, int, int]]


@dataclass(frozen=True)
class Cell:
    product: str
    timeframe: str
    pattern: str
    side: str
    events: list[Event]

    @property
    def key(self) -> tuple[str, str, str, str]:
        return (self.product, self.timeframe, self.pattern, self.side)


@dataclass(frozen=True)
class CellVerdict:
    tested: bool
    fixed: Verdict | None
    discovery_t: float | None
    holdout_t: float | None
    candidate: bool
    passed: bool


@dataclass(frozen=True)
class Family:
    verdicts: dict[tuple[str, str, str, str], CellVerdict]
    tested: int
    candidates: int
    line: float | None
    expected_candidates: float
    passes: list[tuple[str, str, str, str]]


@dataclass(frozen=True)
class BucketFamily:
    rows: list[tuple[tuple[str, str, str, str], str, int, float, float | None]]
    k: int
    line: float | None
    over_two: int
    expected_over_two: float
    candidates: list


# -- patterns -----------------------------------------------------------------


def _range(c: Candle) -> float:
    return c.high - c.low


def _clv(c: Candle) -> float:
    return (c.close - c.low) / _range(c)


def _position(first: Candle, second: Candle) -> float:
    """Where the second close sits in the first bar's range."""
    return (second.close - first.low) / _range(first)


def _sides(long_ok: bool, short_ok: bool) -> list[str]:
    return [side for side, ok in (("LONG", long_ok), ("SHORT", short_ok)) if ok]


def _outside(b1: Candle, b2: Candle, u: float) -> list[str]:
    if not (b2.high > b1.high and b2.low < b1.low and _range(b2) >= FLOOR * u):
        return []
    return _sides(_clv(b2) >= HI, _clv(b2) <= LO)


def _engulfing(b1: Candle, b2: Candle, u: float) -> list[str]:
    if _range(b2) < FLOOR * u:
        return []
    return _sides(
        b1.close < b1.open and b2.close > b2.open and b2.close > b1.open,
        b1.close > b1.open and b2.close < b2.open and b2.close < b1.open,
    )


def _inside(b1: Candle, b2: Candle, u: float) -> list[str]:
    if not (_range(b1) >= WIDE * u and b2.high <= b1.high and b2.low >= b1.low):
        return []
    p = _position(b1, b2)
    return _sides(p >= HI, p <= LO)


def _small(b1: Candle, b2: Candle, u: float) -> list[str]:
    if not (
        _range(b1) >= WIDE * u
        and _range(b2) <= SMALL * _range(b1)
        and b1.low <= b2.close <= b1.high
    ):
        return []
    p = _position(b1, b2)
    return _sides(p >= HI, p <= LO)


def _tweezer(b1: Candle, b2: Candle, u: float) -> list[str]:
    if _range(b2) < FLOOR * u:
        return []
    return _sides(
        abs(b2.low - b1.low) <= TWEEZER * u
        and b1.close < b1.open
        and b2.close > b2.open
        and _clv(b2) >= HI,
        abs(b2.high - b1.high) <= TWEEZER * u
        and b1.close > b1.open
        and b2.close < b2.open
        and _clv(b2) <= LO,
    )


def _key_reversal(b1: Candle, b2: Candle, u: float) -> list[str]:
    if _range(b2) < FLOOR * u:
        return []
    return _sides(
        b2.low < b1.low and b2.close > b1.close and _clv(b2) >= HI,
        b2.high > b1.high and b2.close < b1.close and _clv(b2) <= LO,
    )


def _follow_through(b1: Candle, b2: Candle, u: float) -> list[str]:
    if _range(b1) < WIDE * u:
        return []
    return _sides(
        b1.close > b1.open and b2.close > b1.high,
        b1.close < b1.open and b2.close < b1.low,
    )


def _pin(b1: Candle, b2: Candle, u: float) -> list[str]:
    if not (_range(b2) >= FLOOR * u and b1.low <= b2.close <= b1.high):
        return []
    body_low, body_high = min(b2.open, b2.close), max(b2.open, b2.close)
    return _sides(
        body_low - b2.low >= WICK * _range(b2) and b2.low < b1.low,
        b2.high - body_high >= WICK * _range(b2) and b2.high > b1.high,
    )


def _three_bar(b1: Candle, b2: Candle, b3: Candle, u: float) -> list[str]:
    wide_first = _range(b1) >= WIDE * u
    if not (wide_first and _range(b2) <= SMALL * _range(b1) and _range(b3) >= FLOOR * u):
        return []
    middle = (b1.open + b1.close) / 2
    return _sides(
        b1.close < b1.open and b3.close > b3.open and b3.close > middle,
        b1.close > b1.open and b3.close < b3.open and b3.close < middle,
    )


def _narrow_seven(bars: Sequence[Candle], u: float) -> list[str]:
    *prior, narrow, brk = bars
    if not (0 < _range(narrow) < min(_range(b) for b in prior) and _range(brk) >= FLOOR * u):
        return []
    return _sides(brk.close > narrow.high, brk.close < narrow.low)


_PAIRS = (
    ("OB", _outside),
    ("ENG", _engulfing),
    ("IB", _inside),
    ("SC", _small),
    ("TBR", _tweezer),
    ("KR", _key_reversal),
    ("FT", _follow_through),
    ("PIN", _pin),
)


def _consecutive(bars: Sequence[Candle]) -> bool:
    return all(a.end_epoch == b.start_epoch for a, b in zip(bars, bars[1:], strict=False))


def detect(candles: Sequence[Candle], i: int, unit: float) -> list[tuple[str, str]]:
    """Every pattern whose last bar is candles[i], as (code, side)."""
    found: list[tuple[str, str]] = []
    if i >= 1 and _consecutive(candles[i - 1 : i + 1]):
        b1, b2 = candles[i - 1], candles[i]
        for code, test in _PAIRS:
            found += [(code, side) for side in test(b1, b2, unit)]
    if i >= 2 and _consecutive(candles[i - 2 : i + 1]):
        found += [("3BR", side) for side in _three_bar(*candles[i - 2 : i + 1], unit)]
    if i >= 7 and _consecutive(candles[i - 7 : i + 1]):
        found += [("NR7", side) for side in _narrow_seven(candles[i - 7 : i + 1], unit)]
    return found


# -- clock, sessions and units ------------------------------------------------


def window_of(epoch: float, mh: MarketHoursSpec) -> str:
    """The timing window of a moment, on the exchange clock."""
    local = datetime.fromtimestamp(epoch, mh.tz)
    minute = local.hour * 60 + local.minute
    cash_open, cash_close = (t.hour * 60 + t.minute for t in mh.cash_session)
    if cash_open <= minute < cash_open + 60:
        return "cash open"
    if cash_open + 60 <= minute < cash_close - 60:
        return "midday"
    if cash_close - 60 <= minute < cash_close:
        return "close"
    session_open = mh.open.hour * 60 + mh.open.minute
    if cash_close <= minute < session_open:
        return "late"
    if minute >= session_open or minute < 3 * 60:
        return "asia"
    return "london" if minute < 8 * 60 else "us data"


def build_sessions(
    product: str, bars_by_contract: dict[str, list[Bar]], mh: MarketHoursSpec
) -> list[Session]:
    """One session per date and front-month contract, from that contract's bars only."""
    sessions = []
    for contract, first, last in WINDOWS[product]:
        bars = bars_by_contract.get(contract, [])
        epochs = [b.epoch for b in bars]
        day = first
        while day <= last:
            start, end = (int(t.timestamp()) for t in _trading_date_window_utc(day, mh))
            inside = bars[bisect_left(epochs, start) : bisect_left(epochs, end)]
            if inside:
                candles = {tf: build_candles(inside, tf, start, end) for tf in TIMEFRAMES}
                sessions.append(Session(day, contract, candles))
            day = date.fromordinal(day.toordinal() + 1)
    return sorted(sessions, key=lambda s: s.day)


def session_units(sessions: list[Session], timeframe: str) -> dict[date, float]:
    """Mean candle range of the five earlier sessions that have candles of the timeframe."""
    ordered = sorted((s for s in sessions if s.candles.get(timeframe)), key=lambda s: s.day)
    units = {}
    for k in range(UNIT_SESSIONS, len(ordered)):
        ranges = [_range(c) for s in ordered[k - UNIT_SESSIONS : k] for c in s.candles[timeframe]]
        mean = sum(ranges) / len(ranges)
        if mean > 0:
            units[ordered[k].day] = mean
    return units


# -- forward moves ------------------------------------------------------------


def forward_candles(series: list[Placed], i: int, h: int) -> list[Candle] | None:
    """The h candles after series[i], or None if the run breaks or changes contract."""
    base = series[i]
    ahead = series[i + 1 : i + 1 + h]
    if len(ahead) < h:
        return None
    previous = base.candle
    for p in ahead:
        gap = p.candle.start_epoch - previous.end_epoch
        if gap not in (0, DAILY_BREAK_GAP) or p.contract != base.contract:
            return None
        previous = p.candle
    return [p.candle for p in ahead]


def signed_excess(fwd_long: float, baseline: float, side: str) -> float:
    """The move after the pattern, net of the half's drift, signed to the trade."""
    return (1 if side == "LONG" else -1) * (fwd_long - baseline)


def _move(base: Candle, ahead: list[Candle] | None, unit: float) -> float | None:
    return None if ahead is None else (ahead[-1].close - base.close) / unit


def measure(product: str, sessions: list[Session], timeframe: str) -> Measured:
    """Events of one product and timeframe, with the drift baseline per half."""
    mh = get_product(product).market_hours
    split = DISCOVERY_LAST[product]
    ordered = sorted(sessions, key=lambda s: s.day)
    units = session_units(ordered, timeframe)
    series: list[Placed] = []
    offset: dict[date, int] = {}
    for s in ordered:
        offset[s.day] = len(series)
        series += [Placed(c, s.day, s.contract) for c in s.candles.get(timeframe, [])]

    drift: dict[str, list[float]] = {"discovery": [], "holdout": []}
    shares = {w: [0, 0, 0] for w in WINDOW_ORDER}
    no_unit = 0
    for s in ordered:
        candles = s.candles.get(timeframe, [])
        unit = units.get(s.day)
        if unit is None:
            no_unit += len(candles)
            continue
        for k, c in enumerate(candles):
            move = _move(c, forward_candles(series, offset[s.day] + k, PRIMARY), unit)
            if move is not None:
                drift[half_of(s.day, split)].append(move)
            row = shares[window_of(c.end_epoch, mh)]
            row[0] += 1
            row[1] += _range(c) >= FLOOR * unit
            row[2] += _range(c) >= WIDE * unit
    baseline = {half: sum(v) / len(v) for half, v in drift.items() if v}

    events: list[Event] = []
    no_forward = 0
    for s in ordered:
        candles = s.candles.get(timeframe, [])
        unit = units.get(s.day)
        if unit is None:
            continue
        half = half_of(s.day, split)
        for k, c in enumerate(candles):
            for pattern, side in detect(candles, k, unit):
                ahead = {h: forward_candles(series, offset[s.day] + k, h) for h in HORIZONS}
                if ahead[PRIMARY] is None:
                    no_forward += 1
                    continue
                sign = 1 if side == "LONG" else -1
                long_move = {h: _move(c, a, unit) for h, a in ahead.items()}
                raw = {h: None if m is None else sign * m for h, m in long_move.items()}
                top = (max(x.high for x in ahead[PRIMARY]) - c.close) / unit
                bottom = (c.close - min(x.low for x in ahead[PRIMARY])) / unit
                events.append(
                    Event(
                        product,
                        timeframe,
                        pattern,
                        side,
                        c.end_epoch,
                        s.day,
                        half,
                        raw,
                        top if side == "LONG" else bottom,
                        bottom if side == "LONG" else top,
                        signed_excess(long_move[PRIMARY], baseline[half], side),
                    )
                )
    return Measured(events, baseline, no_unit, no_forward, {w: tuple(v) for w, v in shares.items()})


def judge(cells: list[Cell]) -> Family:
    verdicts = {c.key: CellVerdict(False, None, None, None, False, False) for c in cells}
    return Family(verdicts, 0, 0, None, 0.0, [])


def stage_two_line(k: int) -> float | None:
    return None


def bucket_family(cells: list[Cell], verdicts: dict) -> BucketFamily:
    return BucketFamily([], 0, None, 0, 0.0, [])


def runs_z(signs: list[int]) -> float | None:
    return 0.0


def render(*args, **kwargs) -> str:
    raise NotImplementedError


def load() -> dict[str, dict[str, list[Bar]]]:
    raise NotImplementedError


def main() -> None:
    argparse.ArgumentParser(description=__doc__)
    raise NotImplementedError


if __name__ == "__main__":
    main()
