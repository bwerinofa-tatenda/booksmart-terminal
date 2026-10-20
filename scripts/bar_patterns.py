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
import math
import sys
from bisect import bisect_left
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from statistics import NormalDist

sys.path.insert(0, "src")

from bias_backtest import (  # noqa: E402
    EDGE_T,
    PERMUTATION_SEED,
    Obs,
    SlotTest,
    Verdict,
    _f,
    _md,
    _pct,
    clustered_t,
    edge_verdict,
    half_of,
    query,
    slot_test,
)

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
CHANCE = 1 - NormalDist().cdf(EDGE_T)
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


# -- verdicts -----------------------------------------------------------------


def stage_two_line(k: int) -> float | None:
    """The one-sided Bonferroni line over k candidates; None when there are none."""
    return NormalDist().inv_cdf(1 - ALPHA / k) if k > 0 else None


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _halves(cell: Cell) -> dict[str, list[Event]]:
    split = DISCOVERY_LAST[cell.product]
    halves: dict[str, list[Event]] = {"discovery": [], "holdout": []}
    for e in cell.events:
        halves[half_of(e.session, split)].append(e)
    return halves


def _t(events: list[Event]) -> float | None:
    return clustered_t([e.excess for e in events], [e.session for e in events])


def _is_tested(cell: Cell, halves: dict[str, list[Event]]) -> bool:
    return len(cell.events) >= MIN_ROWS and all(
        len({e.session for e in rows}) >= MIN_HALF_SESSIONS for rows in halves.values()
    )


def _confirmed(v: CellVerdict, line: float | None) -> bool:
    """Stage two: a stage-one candidate whose holdout is positive and clears the line."""
    return bool(
        v.candidate
        and line is not None
        and v.fixed is not None
        and v.fixed.holdout_mean is not None
        and v.fixed.holdout_mean > 0
        and v.holdout_t is not None
        and v.holdout_t >= line
    )


def judge(cells: list[Cell]) -> Family:
    """Fixed bar, stage-one screen and stage-two holdout confirmation for every cell."""
    screened = {}
    for cell in cells:
        halves = _halves(cell)
        if not _is_tested(cell, halves):
            continue
        fixed = edge_verdict(
            [e.excess for e in cell.events],
            [e.session for e in cell.events],
            DISCOVERY_LAST[cell.product],
        )
        discovery_t = _t(halves["discovery"])
        candidate = bool(
            fixed.discovery_mean is not None
            and fixed.discovery_mean > 0
            and discovery_t is not None
            and discovery_t >= EDGE_T
        )
        screened[cell.key] = (fixed, discovery_t, _t(halves["holdout"]), candidate)
    k = sum(item[3] for item in screened.values())
    line = stage_two_line(k)
    verdicts = {}
    for cell in cells:
        if cell.key not in screened:
            verdicts[cell.key] = CellVerdict(False, None, None, None, False, False)
            continue
        fixed, discovery_t, holdout_t, candidate = screened[cell.key]
        staged = CellVerdict(True, fixed, discovery_t, holdout_t, candidate, False)
        verdicts[cell.key] = replace(staged, passed=fixed.edge and _confirmed(staged, line))
    return Family(
        verdicts,
        len(screened),
        k,
        line,
        len(screened) * CHANCE,
        [key for key, v in verdicts.items() if v.passed],
    )


def _bucket_groups(cell: Cell) -> dict[str, list[Event]]:
    mh = get_product(cell.product).market_hours
    groups: dict[str, list[Event]] = defaultdict(list)
    for e in cell.events:
        groups[window_of(e.when, mh)].append(e)
        groups[e.session.strftime("%a")].append(e)
    return groups


def bucket_family(cells: list[Cell], verdicts: dict) -> BucketFamily:
    """Window and weekday cells of the tested cells that hold enough events."""
    rows = []
    for cell in cells:
        verdict = verdicts.get(cell.key)
        if verdict is None or not verdict.tested:
            continue
        for label, events in _bucket_groups(cell).items():
            if len(events) >= MIN_ROWS:
                mean = _mean([e.excess for e in events])
                rows.append((cell.key, label, len(events), mean, _t(events)))
    line = stage_two_line(len(rows))
    return BucketFamily(
        rows,
        len(rows),
        line,
        sum(1 for r in rows if r[3] > 0 and r[4] is not None and r[4] >= EDGE_T),
        len(rows) * CHANCE,
        [r for r in rows if line is not None and r[3] > 0 and r[4] is not None and r[4] >= line],
    )


def runs_z(signs: list[int]) -> float | None:
    """Wald-Wolfowitz z over a sign sequence; negative when the signs run in streaks."""
    signs = [s for s in signs if s]
    n1, n2 = sum(s > 0 for s in signs), sum(s < 0 for s in signs)
    if n1 == 0 or n2 == 0:
        return None
    n = n1 + n2
    runs = 1 + sum(a != b for a, b in zip(signs, signs[1:], strict=False))
    var = 2 * n1 * n2 * (2 * n1 * n2 - n) / (n * n * (n - 1))
    if var <= 0:
        return None
    return (runs - (2 * n1 * n2 / n + 1)) / math.sqrt(var)


def _session_signs(cell: Cell) -> list[int]:
    by_session: dict[date, list[float]] = defaultdict(list)
    for e in cell.events:
        by_session[e.session].append(e.excess)
    means = [sum(v) / len(v) for _, v in sorted(by_session.items())]
    return [(m > 0) - (m < 0) for m in means]


def slot_pass(cells: list[Cell], verdicts: dict, n_perm: int) -> dict:
    """One slot test per tested cell, over the excess of its events."""
    return {
        c.key: slot_test(
            [Obs(e.when, e.excess) for e in c.events],
            n_perm=n_perm,
            seed=PERMUTATION_SEED,
            min_rows=SLOT_MIN_ROWS,
        )
        for c in cells
        if verdicts[c.key].tested
    }


# -- the study ----------------------------------------------------------------


@dataclass(frozen=True)
class Study:
    sessions: dict[str, list[Session]]
    measured: dict[tuple[str, str], Measured]
    cells: list[Cell]
    family: Family
    buckets: BucketFamily
    slots: dict[tuple[str, str, str, str], SlotTest]
    n_perm: int


def analyse(bars: dict[str, dict[str, list[Bar]]], n_perm: int) -> Study:
    """Every product's sessions, measures, cells and verdicts from the loaded bars."""
    sessions = {
        p: build_sessions(p, bars.get(p, {}), get_product(p).market_hours) for p in PRODUCTS
    }
    measured = {(p, tf): measure(p, sessions[p], tf) for p in PRODUCTS for tf in TIMEFRAMES}
    cells = [
        Cell(
            p,
            tf,
            pattern,
            side,
            [
                e
                for e in measured[(p, tf)].events
                if e.pattern == pattern and e.side == side
            ],
        )
        for p in PRODUCTS
        for tf in TIMEFRAMES
        for pattern in PATTERNS
        for side in SIDES
    ]
    family = judge(cells)
    buckets = bucket_family(cells, family.verdicts)
    return Study(
        sessions, measured, cells, family, buckets, slot_pass(cells, family.verdicts, n_perm), n_perm
    )


# -- the report ---------------------------------------------------------------


def _key(key: tuple[str, str, str, str]) -> str:
    return " ".join(key)


def _share(part: int, whole: int) -> str:
    return _pct(part / whole if whole else None)


def _scope_section(study: Study, source: str) -> list[str]:
    lines = [
        "## Scope",
        "",
        f"Source: {source}",
        "",
        "Front-month windows by session date (plan D3), and the split date of each product (D9):",
        "",
    ]
    rows = [
        [p, contract, first.isoformat(), last.isoformat(), DISCOVERY_LAST[p].isoformat()]
        for p in PRODUCTS
        for contract, first, last in WINDOWS[p]
    ]
    lines += _md(["product", "contract", "first session", "last session", "discovery last"], rows)
    rows = []
    for p in PRODUCTS:
        split = DISCOVERY_LAST[p]
        days = [s.day for s in study.sessions[p]]
        rows.append(
            [
                p,
                str(len(days)),
                str(sum(half_of(d, split) == "discovery" for d in days)),
                str(sum(half_of(d, split) == "holdout" for d in days)),
            ]
        )
    lines += _md(["product", "sessions", "discovery", "holdout"], rows)
    rows = []
    for (p, tf), m in study.measured.items():
        candles = sum(len(s.candles.get(tf, [])) for s in study.sessions[p])
        rows.append(
            [p, tf, str(candles), str(len(m.events)), str(m.no_unit), str(m.no_forward)]
        )
    lines += _md(
        ["product", "timeframe", "candles", "events", "candles with no unit", "events with no forward window"],
        rows,
    )
    rows = []
    for (p, tf), m in study.measured.items():
        for window in WINDOW_ORDER:
            with_unit, at_one, at_one_half = m.floor_share.get(window, (0, 0, 0))
            rows.append(
                [
                    p,
                    tf,
                    window,
                    str(with_unit),
                    _share(at_one, with_unit),
                    _share(at_one_half, with_unit),
                ]
            )
    lines += [
        "Share of candles at or over the size floor, by window (the floor's measured effect):",
        "",
        *_md(["product", "timeframe", "window", "candles", "R >= 1.0U", "R >= 1.5U"], rows),
    ]
    return lines


def _slot_family(study: Study) -> tuple[int, float | None, list[tuple[str, str, str, str]]]:
    """K_s, the line 0.05 / K_s, and the cells whose slot test clears it."""
    with_p = [(k, s.p) for k, s in study.slots.items() if s.p is not None]
    line = ALPHA / len(with_p) if with_p else None
    return len(with_p), line, [k for k, p in with_p if line is not None and p < line]


def _family_section(study: Study) -> list[str]:
    fam, buckets = study.family, study.buckets
    fixed_alone = sum(1 for v in fam.verdicts.values() if v.fixed is not None and v.fixed.edge)
    confirmed = sum(_confirmed(v, fam.line) for v in fam.verdicts.values())
    slot_k, slot_line, slot_clears = _slot_family(study)
    z_values = [runs_z(_session_signs(c)) for c in study.cells if c.key in study.slots]
    clustered = sum(1 for z in z_values if z is not None and z <= -2.0)
    lines = ["## Family summary", ""]
    lines += [
        f"- Cells: {len(study.cells)}. Tested (at least {MIN_ROWS} events and {MIN_HALF_SESSIONS} "
        f"sessions in each half): {fam.tested}. Thin: {len(study.cells) - fam.tested}.",
        f"- Stage 1 (discovery mean > 0 and clustered t >= {EDGE_T}): {fam.candidates} candidates "
        f"found against {_f(fam.expected_candidates, 2)} expected by chance "
        f"({fam.tested} x {_f(CHANCE, 5)}).",
        f"- Stage 2 line for K = {fam.candidates}: z* = {_f(fam.line)}. Confirmed in the holdout: "
        f"{confirmed}.",
        f"- Cells that clear the fixed bar alone (DE-83): {fixed_alone}.",
        f"- **PASS** (fixed bar and confirmed): {len(fam.passes)}"
        + (": " + ", ".join(_key(k) for k in fam.passes) if fam.passes else "."),
        f"- Bucket family (window and weekday cells with at least {MIN_ROWS} events): "
        f"K_b = {buckets.k}, line {_f(buckets.line)}. Reaching t >= {EDGE_T}: {buckets.over_two} "
        f"against {_f(buckets.expected_over_two, 2)} expected. Timing candidates: "
        f"{len(buckets.candidates)}.",
        f"- Slot family: K_s = {slot_k} tested cells with a p, line {_f(slot_line, 5)} "
        f"({study.n_perm} permutations, seed {PERMUTATION_SEED}). Cells that clear it: "
        f"{len(slot_clears)}"
        + (": " + ", ".join(_key(k) for k in slot_clears) if slot_clears else "."),
        f"- Runs across sessions: {clustered} tested cells with z <= -2.0 against "
        f"{_f(fam.tested * CHANCE, 2)} expected.",
        "- A pass is a candidate for the replay re-test on new held-out sessions (DE-83). A timing "
        "candidate is a candidate for the next discovery round, never an edge.",
        "",
    ]
    return lines


def _verdict_rows(study: Study) -> list[list[str]]:
    rows = []
    for c in study.cells:
        v = study.family.verdicts[c.key]
        head = [*c.key[:2], c.pattern, c.side]
        if not v.tested or v.fixed is None:
            sessions = len({e.session for e in c.events})
            rows.append([*head, str(len(c.events)), str(sessions), *["-"] * 5, "thin", *["-"] * 8])
            continue
        events = c.events
        raw = {h: [e.raw[h] for e in events if e.raw.get(h) is not None] for h in HORIZONS}
        rows.append(
            [
                *head,
                str(v.fixed.n),
                str(v.fixed.sessions),
                _f(_mean(raw[PRIMARY])),
                _f(v.fixed.mean),
                _f(v.fixed.t, 2),
                _f(v.fixed.discovery_mean),
                _f(v.fixed.holdout_mean),
                "EDGE" if v.fixed.edge else "no",
                "yes" if v.candidate else "no",
                _f(v.holdout_t, 2),
                "PASS" if v.passed else "no",
                _pct(sum(x > 0 for x in raw[PRIMARY]) / len(raw[PRIMARY])),
                _f(_mean(raw[1])),
                _f(_mean(raw[4])),
                _f(_mean([e.mfe for e in events])),
                _f(_mean([e.mae for e in events])),
            ]
        )
    return rows


VERDICT_HEADERS = [
    "product", "tf", "pattern", "side", "n", "sessions", "raw mean", "excess mean", "t",
    "discovery mean", "holdout mean", "fixed bar", "stage 1", "holdout t", "PASS", "hit rate",
    "mean at 1", "mean at 4", "MFE", "MAE",
]  # fmt: skip


def _mean_with_n(groups: dict[str, list[Event]], label: str) -> str:
    events = groups.get(label, [])
    return f"{_f(_mean([e.excess for e in events]))} ({len(events)})"


def _timing_rows(study: Study) -> tuple[list[list[str]], list[list[str]]]:
    windows, weekdays = [], []
    for c in study.cells:
        if not study.family.verdicts[c.key].tested:
            continue
        groups = _bucket_groups(c)
        windows.append(
            [
                _key(c.key),
                *[_mean_with_n(groups, w) for w in WINDOW_ORDER],
                _f(study.slots[c.key].p, 4),
                _f(runs_z(_session_signs(c)), 2),
            ]
        )
        weekdays.append([_key(c.key), *[_mean_with_n(groups, d) for d in WEEKDAYS]])
    return windows, weekdays


def _detail_block(study: Study, cell: Cell, why: str) -> list[str]:
    v = study.family.verdicts[cell.key]
    lines = [f"### {_key(cell.key)} ({why})", ""]
    groups = _bucket_groups(cell)
    rows = [
        [label, str(len(groups[label])), _f(_mean([e.excess for e in groups[label]])),
         _f(_t(groups[label]), 2)]
        for label in (*WINDOW_ORDER, *WEEKDAYS)
        if label in groups
    ]  # fmt: skip
    lines += _md(["bucket", "n", "mean excess", "t"], rows)
    slot = study.slots[cell.key]
    if cell.key in _slot_family(study)[2]:
        lines += [f"Slots clear the family line (p = {slot.p:.4f}):", ""]
        lines += _md(["slot", "n", "mean excess"], [[a, str(b), _f(m)] for a, b, m in slot.tested])
    weeks: dict[str, list[float]] = defaultdict(list)
    for e in cell.events:
        iso = e.session.isocalendar()
        weeks[f"{iso[0]}-W{iso[1]:02d}"].append(e.excess)
    lines += _md(
        ["ISO week", "n", "mean excess"],
        [[w, str(len(x)), _f(_mean(x))] for w, x in sorted(weeks.items())],
    )
    edge = "EDGE" if v.fixed is not None and v.fixed.edge else "no"
    stage = "yes" if v.candidate else "no"
    return [*lines, f"Fixed bar {edge}, stage 1 {stage}, PASS {'yes' if v.passed else 'no'}.", ""]


def render(study: Study, source: str) -> str:
    """The markdown report of plan D13."""
    lines = ["# Bar patterns on GC, ES and NQ: results", ""]
    lines += _scope_section(study, source)
    lines += _family_section(study)
    lines += ["## Verdict table", "", *_md(VERDICT_HEADERS, _verdict_rows(study))]
    windows, weekdays = _timing_rows(study)
    lines += [
        "## Timing: windows, slot test and runs",
        "",
        "Mean excess (events) per window on the exchange clock, the slot-test p, and the runs z "
        "(negative means wins and losses come in streaks).",
        "",
        *_md(["cell", *WINDOW_ORDER, "slot p", "runs z"], windows),
        "## Timing: weekday of the session",
        "",
        *_md(["cell", *WEEKDAYS], weekdays),
        "## Detail blocks",
        "",
    ]
    fam = study.family
    reasons: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    for key, v in fam.verdicts.items():
        if v.candidate:
            reasons[key].append("stage-1 candidate")
        if v.passed:
            reasons[key].append("PASS")
    for key, label, *_ in study.buckets.candidates:
        reasons[key].append(f"timing candidate in {label}")
    by_key = {c.key: c for c in study.cells}
    for key, why in reasons.items():
        lines += _detail_block(study, by_key[key], ", ".join(why))
    if not reasons:
        lines += ["No cell is a stage-1 candidate, a pass or a timing candidate.", ""]
    return "\n".join(lines)


# -- the door to Postgres -----------------------------------------------------

FIRST_BAR = "2026-03-22 22:00:00+00"
LAST_BAR = "2026-10-19 21:00:00+00"
CONTRACTS = tuple(contract for windows in WINDOWS.values() for contract, _, _ in windows)
BARS_SQL = f"""
COPY (
    SELECT instrument, extract(epoch FROM timestamp)::bigint AS epoch,
           "open", high, low, "close", source
    FROM public.minute_bars
    WHERE instrument IN ({", ".join(f"'{c}'" for c in CONTRACTS)})
      AND timestamp >= '{FIRST_BAR}' AND timestamp < '{LAST_BAR}'
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""
SOURCE = (
    "`public.minute_bars`, all sources (history and live), the seven front-month contracts "
    f"of D3, bars from {FIRST_BAR} to {LAST_BAR}"
)


def load() -> dict[str, dict[str, list[Bar]]]:
    """Minute bars per product and contract, read through the container."""
    bars: dict[str, dict[str, list[Bar]]] = {p: defaultdict(list) for p in PRODUCTS}
    for row in query(BARS_SQL):
        name = row["instrument"]
        bars[name[:2]][name].append(
            Bar(
                int(row["epoch"]),
                float(row["open"]),
                float(row["high"]),
                float(row["low"]),
                float(row["close"]),
                0,
                0,
                0,
                0,
                row["source"],
            )
        )
    if not any(bars.values()):
        raise SystemExit("no minute bars for the front-month contracts")
    return {p: dict(by_contract) for p, by_contract in bars.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="write the report here instead of printing it")
    parser.add_argument("--permutations", type=int, default=PERMUTATIONS)
    args = parser.parse_args()
    text = render(analyse(load(), args.permutations), SOURCE)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
