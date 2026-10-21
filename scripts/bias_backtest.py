"""30m bias: a forward-return check and a two-close backtest (plan 2026-10-19).

Reads ``booksmart_data.outlook_runs``, ``public.minute_bars`` and the high-impact
USD rows of ``booksmart_data.news_items`` for GC, ES and NQ, and prints a
markdown report (or writes it with ``--out``). Writes nothing to the database.
``--runs`` reads the runs from a replay JSONL instead of ``outlook_runs``.
Part A is the bias alone, Part B the strategy under the rules in
``tasks/bias-backtest-2026-10-19.md``. Every parameter is fixed there.

Run from the host: ``docker compose exec`` is the only route to Postgres here,
because the caddy overlay clears its host port.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, "src")

from booksmart.signals.geometry import ATR_PERIOD, atr_from_minute_bars  # noqa: E402

PSQL = [
    "docker",
    "compose",
    "--env-file",
    ".env.prod",
    "-p",
    "booksmart",
    "exec",
    "-T",
    "timescaledb",
    "psql",
    "-U",
    "booksmart",
    "-d",
    "booksmart",
]

# minute_bars holds one contract per product from this moment (plan premises).
BARS_FROM = "2026-09-20 22:00:00+00"
BARS_FROM_EPOCH = datetime.fromisoformat(BARS_FROM).timestamp()

RUNS_SQL = """
COPY (
    SELECT instrument, status, permission,
           extract(epoch FROM generated_at) AS generated_at,
           extract(epoch FROM as_of) AS as_of
    FROM booksmart_data.outlook_runs
    WHERE frame = '30m' AND trigger = 'scheduled' AND generated_at IS NOT NULL
    ORDER BY instrument, generated_at
) TO STDOUT WITH CSV HEADER
"""

BARS_SQL = f"""
COPY (
    SELECT instrument, extract(epoch FROM timestamp)::bigint AS epoch,
           "open", high, low, "close"
    FROM public.minute_bars
    WHERE timestamp >= '{BARS_FROM}' AND instrument ~ '^(GC|ES|NQ)[A-Z][0-9]+$'
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""

EVENTS_SQL = """
COPY (
    SELECT extract(epoch FROM event_time) AS event_time
    FROM booksmart_data.news_items
    WHERE kind = 'econ_event' AND impact = '3' AND country = 'USD'
      AND event_time IS NOT NULL
    ORDER BY event_time
) TO STDOUT WITH CSV HEADER
"""

NY = ZoneInfo("America/New_York")
BUCKET = 300
MIN_BUCKET_MINUTES = 4
ATR_BUCKET_MINUTES = 5
ATR_LOOKBACK = (ATR_PERIOD + 6) * BUCKET
BIAS_LIFE = 3600
HORIZON = 3600
FORWARD_SLACK = 300
STOP_ATR, TP1_ATR, TP2_ATR = 1.5, 2.0, 3.0
MIN_STOP_TICKS = 8
CONTRACTS = 2
MAX_ENTRIES = 3
DAY_LIMIT_USD = 400.0
COMMISSION = 0.50
NEWS_GUARD = 300
MAX_LOSSES = 3
R_FLOOR = -3.0
DISCOVERY_LAST = date(2026, 10, 13)
REPLAY_DISCOVERY_LAST = date(2026, 10, 2)
RISK_USD = 121.0
CASE_PRODUCTS = ("GC", "NQ")
CASES = (
    ("C1", {}),
    ("C2", {"adds": True, "never_loosen": True, "adds_after_tp1": True}),
    ("C3", {"structure_stop": True}),
    ("C4", {"adds": True, "never_loosen": True, "adds_after_tp1": True, "structure_stop": True}),
    ("C5", {"no_bias": True, "exit_on_flip": False}),
)
CASE_LABELS = {
    "C1": "C1 base",
    "C2": "C2 adds only after TP1, stops never loosen",
    "C3": "C3 structure stop, $121 risk",
    "C4": "C4 C2 and C3",
    "C5": "C5 no-bias control (candle colour, no flip exit)",
}
START_EQUITY = 10_000.0
FORWARD_MIN_SESSIONS = 11
STORED_SOURCE = "the stored runs (`booksmart_data.outlook_runs`)"
EDGE_T = 2.0
SLOT_MIN_ROWS = 5
PERMUTATIONS = 10000
PERMUTATION_SEED = 20261019


@dataclass(frozen=True)
class ProductSpec:
    point_value: float
    tick: float


SPECS = {
    "GC": ProductSpec(10.0, 0.10),
    "ES": ProductSpec(5.0, 0.25),
    "NQ": ProductSpec(2.0, 0.25),
}


@dataclass(frozen=True)
class Bar:
    """A 1m bar; ``epoch`` is its opening edge in seconds."""

    epoch: int
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Bucket:
    start: int
    open: float
    high: float
    low: float
    close: float

    @property
    def end(self) -> int:
        return self.start + BUCKET

    @property
    def color(self) -> str | None:
        if self.close > self.open:
            return "green"
        return "red" if self.close < self.open else None


@dataclass(frozen=True)
class Run:
    generated_at: float
    as_of: float
    status: str
    permission: str | None

    @property
    def side(self) -> str:
        """LONG, SHORT or NONE; a run that isn't answered counts as NONE."""
        if self.status == "answered" and self.permission in ("LONG", "SHORT"):
            return self.permission
        return "NONE"


@dataclass(frozen=True)
class Period:
    start: float
    end: float
    side: str
    run: Run


@dataclass(frozen=True)
class Signal:
    side: str
    index: int
    end: int
    run: Run


@dataclass(frozen=True)
class Leg:
    price: float
    reason: str
    micros: int = 1
    time: int = 0


@dataclass(frozen=True)
class Add:
    """A later entry in an open position; its legs share the position's stop."""

    fill_time: int
    entry: float
    stop_distance: float
    atr: float
    floor_bound: bool
    legs: tuple[Leg, ...]


@dataclass(frozen=True)
class Trade:
    product: str
    side: str
    signal_end: int
    fill_time: int
    entry: float
    stop_distance: float
    atr: float
    floor_bound: bool
    legs: tuple[Leg, Leg]
    exit_time: int
    net: float
    r: float
    session: date
    data_end: bool
    adds: tuple[Add, ...] = ()

    @property
    def all_legs(self) -> tuple[Leg, ...]:
        return (*self.legs, *(leg for add in self.adds for leg in add.legs))

    @property
    def entries(self) -> int:
        return 1 + len(self.adds)

    @property
    def micros(self) -> int:
        return sum(leg.micros for leg in self.all_legs)

    @property
    def tp1_hit(self) -> bool:
        return self.legs[0].reason == "tp1"

    @property
    def tp2_hit(self) -> bool:
        return self.legs[1].reason == "tp2"


@dataclass(frozen=True)
class Simulation:
    trades: list[Trade]
    skips: Counter


@dataclass(frozen=True)
class Outcome:
    product: str
    side: str
    when: float
    session: date
    points: float
    atr_units: float | None


@dataclass(frozen=True)
class Obs:
    when: float
    value: float


@dataclass(frozen=True)
class SlotTest:
    stat: float
    p: float | None
    tested: list[tuple[str, int, float]]
    untested: list[tuple[str, int]]


@dataclass(frozen=True)
class Verdict:
    n: int
    mean: float | None
    t: float | None
    discovery_mean: float | None
    holdout_mean: float | None
    edge: bool
    sessions: int


@dataclass(frozen=True)
class Data:
    runs: dict[str, list[Run]]
    bars: dict[str, list[Bar]]
    events: list[float]
    forward_runs: dict[str, list[Run]] = field(default_factory=dict)


@dataclass(frozen=True)
class Analysis:
    outcomes: dict[str, list[Outcome]]
    base: dict[str, Simulation]
    variant: dict[str, Simulation]
    hold: dict[str, Simulation]
    adds: dict[str, Simulation]
    day_limit: dict[str, Simulation]
    touches: dict[date, int]
    daylimit_on_top: dict[str, Simulation]
    touches_on_top: dict[date, int]
    adds_tight: dict[str, Simulation]
    cases: dict[str, dict[str, Simulation]]
    forward: dict[str, dict[str, Simulation]]
    forward_sessions: list[date]


@dataclass(frozen=True)
class PortfolioStats:
    """A case traded on a $10,000 account, trades settled in exit order."""

    trades: int
    return_pct: float
    max_dd_usd: float
    max_dd_pct: float
    total_r: float
    win_rate: float
    profit_factor: float | None


@dataclass(frozen=True)
class TradeStats:
    n: int
    win_rate: float
    mean_r: float
    total_r: float
    total_usd: float
    profit_factor: float | None
    max_drawdown_r: float
    breakeven_win_rate: float | None
    tp1_rate: float
    tp2_rate: float
    floor_binds: int
    reasons: Counter


# -- clock --------------------------------------------------------------------


def _ceil_minute(t: float) -> int:
    return math.ceil(t / 60) * 60


def _ny(epoch: float) -> datetime:
    return datetime.fromtimestamp(epoch, NY)


def session_date(epoch: float) -> date:
    """The CME session: the New York date six hours after the moment."""
    return _ny(epoch + 6 * 3600).date()


def half_of(session: date, discovery_last: date = DISCOVERY_LAST) -> str:
    return "discovery" if session <= discovery_last else "holdout"


def general_bucket(epoch: float) -> str:
    local = _ny(epoch)
    minute = local.hour * 60 + local.minute
    if 9 * 60 + 30 <= minute < 10 * 60 + 30:
        return "cash open"
    if 10 * 60 + 30 <= minute < 15 * 60:
        return "midday"
    if 15 * 60 <= minute < 16 * 60:
        return "close"
    return "overnight"


def slot_label(epoch: float) -> str:
    local = _ny(epoch)
    return f"{local.hour:02d}:{local.minute // 30 * 30:02d}"


# -- bars and the bias stream -------------------------------------------------


def five_minute_buckets(bars: list[Bar]) -> list[Bucket]:
    """5m buckets on the 300 s grid; one with fewer than 4 of its 5 minutes isn't built."""
    grouped: dict[int, list[Bar]] = defaultdict(list)
    for bar in bars:
        grouped[bar.epoch // BUCKET * BUCKET].append(bar)
    out = []
    for start in sorted(grouped):
        members = sorted(grouped[start], key=lambda b: b.epoch)
        if len(members) < MIN_BUCKET_MINUTES:
            continue
        out.append(
            Bucket(
                start,
                members[0].open,
                max(b.high for b in members),
                min(b.low for b in members),
                members[-1].close,
            )
        )
    return out


def bias_periods(runs: list[Run]) -> list[Period]:
    """Each run holds until the next run or 60 minutes, whichever is first."""
    ordered = sorted(runs, key=lambda r: r.generated_at)
    out = []
    for i, r in enumerate(ordered):
        end = r.generated_at + BIAS_LIFE
        if i + 1 < len(ordered):
            end = min(end, ordered[i + 1].generated_at)
        out.append(Period(r.generated_at, end, r.side, r))
    return out


class Timeline:
    """The permission in force over time, as the moments it changes."""

    def __init__(self, periods: list[Period]) -> None:
        changes: list[tuple[float, str]] = []
        current, prev_end = "NONE", None
        for p in periods:
            if prev_end is not None and prev_end < p.start and current != "NONE":
                changes.append((prev_end, "NONE"))
                current = "NONE"
            if p.side != current:
                changes.append((p.start, p.side))
                current = p.side
            prev_end = p.end
        if prev_end is not None and current != "NONE":
            changes.append((prev_end, "NONE"))
        self.changes = changes
        self._times = [t for t, _ in changes]

    def side_at(self, t: float) -> str:
        i = bisect_right(self._times, t)
        return self.changes[i - 1][1] if i else "NONE"

    def episode_at(self, t: float) -> int:
        return bisect_right(self._times, t)


def candidate_signals(
    buckets: list[Bucket], periods: list[Period], any_side: bool = False
) -> list[Signal]:
    """Two adjacent same-colour closes inside a run's horizon and expiry.

    With ``any_side`` every period matches both colours, whatever it permits.
    """
    by_side = {
        s: periods if any_side else [p for p in periods if p.side == s] for s in ("LONG", "SHORT")
    }
    out = []
    for i in range(1, len(buckets)):
        prev, cur = buckets[i - 1], buckets[i]
        if cur.start - prev.start != BUCKET or prev.color is None or prev.color != cur.color:
            continue
        side = "LONG" if cur.color == "green" else "SHORT"
        matches = [
            p
            for p in by_side[side]
            if p.run.as_of // BUCKET * BUCKET <= prev.end and cur.end <= p.end
        ]
        if matches:
            first = min(matches, key=lambda p: p.run.generated_at)
            out.append(Signal(side, i, cur.end, first.run))
    return out


def _atr(bars: list[Bar], epochs: list[int], now: int) -> float | None:
    window = bars[bisect_left(epochs, now - ATR_LOOKBACK) : bisect_left(epochs, now)]
    return atr_from_minute_bars(
        window,
        now_epoch=now,
        bucket_minutes=ATR_BUCKET_MINUTES,
        min_bucket_bars=MIN_BUCKET_MINUTES,
    )


# -- Part B: the strategy -----------------------------------------------------


def _scheduled_exit(
    tl: Timeline,
    events: list[float],
    side: str,
    fill_time: int,
    fill_start: int,
    exit_on_none: bool,
    exit_on_flip: bool,
) -> tuple[int, str] | None:
    """The earliest market exit the bias or the calendar asks for after the fill."""
    opposite = "SHORT" if side == "LONG" else "LONG"
    found = []
    for t, s in tl.changes:
        if t > fill_time and ((exit_on_flip and s == opposite) or (exit_on_none and s == "NONE")):
            found.append((_ceil_minute(t), "none" if s == "NONE" else "flip"))
            break
    for e in events:
        if e - NEWS_GUARD > fill_start:
            found.append((_ceil_minute(e - NEWS_GUARD), "news"))
            break
    return min(found) if found else None


@dataclass
class _Slot:
    """One target leg of a position, open until its target or an exit closes it."""

    target: float
    reason: str
    micros: int = 1
    leg: Leg | None = None


@dataclass(frozen=True)
class _Order:
    """One entry of a position: its fill bar, ATR, stop distance and contract count."""

    fill_i: int
    atr: float
    stop_distance: float
    micros: int


@dataclass
class _Entry:
    price: float
    slots: list[_Slot]
    armed: bool = False
    tp1_seen: bool = False
    stop: float = 0.0
    stop_reason: str = "stop"

    @property
    def legs(self) -> list[Leg]:
        return [slot.leg for slot in self.slots]


@dataclass
class _Position:
    side: str
    signal_end: int
    session: date
    scheduled: tuple[int, str] | None
    orders: list[_Order]
    runs: list[float]
    flatten_at: int | None = None
    never_loosen: bool = False


def _slots(price: float, sign: int, order: _Order) -> list[_Slot]:
    """TP1 takes the larger half of the contracts and TP2 the smaller; one contract is TP1 alone."""
    slots = [_Slot(price + sign * TP1_ATR * order.atr, "tp1", -(-order.micros // 2))]
    if order.micros // 2:
        slots.append(_Slot(price + sign * TP2_ATR * order.atr, "tp2", order.micros // 2))
    return slots


def _walk(
    bars: list[Bar],
    side: str,
    tick: float,
    orders: list[_Order],
    scheduled: tuple[int, str] | None,
    epochs: list[int],
    flatten_at: int | None = None,
    never_loosen: bool = False,
) -> tuple[list[_Entry], int, bool]:
    """Walk 1m bars from the first fill; returns the entries, exit time and data_end.

    Every open leg shares one stop, the newest entry's; with ``never_loosen`` each
    entry keeps its own stop and an add or breakeven only tightens it. Within a bar:
    the scheduled exit and a gap through a stop at the open, a new entry at the open,
    stops, the account flatten, then targets, then breakeven arming for the next bar.
    """
    sign = 1 if side == "LONG" else -1
    first_i = orders[0].fill_i
    sched_i = None
    if scheduled is not None:
        sched_i = max(bisect_left(epochs, scheduled[0]), first_i + 1)
    entries: list[_Entry] = []
    pending = list(orders)
    shared = 0.0

    def stop_of(e: _Entry) -> tuple[float, str]:
        if never_loosen:
            return e.stop, e.stop_reason
        if e.armed and ((e.price >= shared) if sign == 1 else (e.price <= shared)):
            return e.price, "breakeven"
        return shared, "stop"

    def close_open(e: _Entry, price: float, reason: str, when: int) -> None:
        for slot in e.slots:
            if slot.leg is None:
                slot.leg = Leg(price, reason, slot.micros, when)

    def all_closed() -> bool:
        return bool(entries) and all(s.leg is not None for e in entries for s in e.slots)

    def done(data_end: bool) -> tuple[list[_Entry], int, bool]:
        return entries, max(s.leg.time for e in entries for s in e.slots), data_end

    for i in range(first_i, len(bars)):
        b = bars[i]
        if sched_i == i:
            for e in entries:
                close_open(e, b.open - sign * tick, scheduled[1], b.epoch)
            return done(False)
        for e in entries:
            level, reason = stop_of(e)
            if (b.open <= level) if sign == 1 else (b.open >= level):
                close_open(e, b.open - sign * tick, reason, b.epoch)
        if all_closed():
            return done(False)
        if pending and pending[0].fill_i == i:
            order = pending.pop(0)
            price = b.open + sign * tick
            shared = price - sign * order.stop_distance
            for e in entries:
                if not never_loosen:
                    e.armed = False
                elif (e.stop < shared) if sign == 1 else (e.stop > shared):
                    e.stop, e.stop_reason = shared, "stop"
            entries.append(_Entry(price, _slots(price, sign, order), stop=shared))
        for e in entries:
            level, reason = stop_of(e)
            if (b.low <= level) if sign == 1 else (b.high >= level):
                close_open(e, level - sign * tick, reason, b.epoch + 60)
        if flatten_at is not None and b.epoch >= flatten_at:
            for e in entries:
                close_open(e, (b.low - tick) if sign == 1 else (b.high + tick), "account_limit", b.epoch + 60)
            return done(False)
        for e in entries:
            for slot in e.slots:
                if slot.leg is None and (
                    (b.high >= slot.target) if sign == 1 else (b.low <= slot.target)
                ):
                    slot.leg = Leg(slot.target, slot.reason, slot.micros, b.epoch + 60)
        if all_closed():
            return done(False)
        for e in entries:
            if not e.tp1_seen and e.slots[0].leg is not None and e.slots[0].leg.reason == "tp1":
                e.tp1_seen = e.armed = True
                if never_loosen and ((e.price >= e.stop) if sign == 1 else (e.price <= e.stop)):
                    e.stop, e.stop_reason = e.price, "breakeven"
    for e in entries:
        close_open(e, bars[-1].close, "data_end", bars[-1].epoch + 60)
    return done(True)


def _rearmed(
    buckets: list[Bucket],
    signal: Signal,
    prior: tuple[int | str, int] | None,
    episode: int | str,
) -> bool:
    """After an exit in the same episode, a counter-bias close must come first."""
    if prior is None or prior[0] != episode:
        return True
    counter = "red" if signal.side == "LONG" else "green"
    j = signal.index - 2
    while j >= 0 and buckets[j].end > prior[1]:
        if buckets[j].color == counter:
            return True
        j -= 1
    return False


def _trade_of(
    product: str, pos: _Position, bars: list[Bar], epochs: list[int], spec: ProductSpec
) -> Trade:
    """Walk the position and settle it: net over every leg, R in the first entry's risk."""
    entries, exit_time, data_end = _walk(
        bars, pos.side, spec.tick, pos.orders, pos.scheduled, epochs, pos.flatten_at,
        pos.never_loosen,
    )
    sign = 1 if pos.side == "LONG" else -1
    legs = [(e, leg) for e in entries for leg in e.legs]
    gross = sum(sign * (leg.price - e.price) * spec.point_value * leg.micros for e, leg in legs)
    net = gross - COMMISSION * sum(leg.micros for _, leg in legs) * 2
    floor = MIN_STOP_TICKS * spec.tick
    head, first = pos.orders[0], entries[0]
    adds = tuple(
        Add(
            epochs[o.fill_i], e.price, o.stop_distance, o.atr,
            floor > STOP_ATR * o.atr, tuple(e.legs),
        )
        for o, e in zip(pos.orders[1:], entries[1:], strict=True)
    )
    return Trade(
        product=product,
        side=pos.side,
        signal_end=pos.signal_end,
        fill_time=epochs[head.fill_i],
        entry=first.price,
        stop_distance=head.stop_distance,
        atr=head.atr,
        floor_bound=floor > STOP_ATR * head.atr,
        legs=(first.legs[0], first.legs[1]),
        exit_time=exit_time,
        net=net,
        r=net / (head.stop_distance * spec.point_value * head.micros),
        session=pos.session,
        data_end=data_end,
        adds=adds,
    )


def _add_refusal(
    sig: Signal,
    fill_i: int,
    fill_start: int,
    trade: Trade,
    pos: _Position,
    after_tp1: bool = False,
) -> str | None:
    """Why a signal that finds a position open is not an add, or None.

    With ``after_tp1`` the first entry's TP1 must have filled in a bar that closed
    by the time the add's fill bar opens.
    """
    if sig.side != pos.side:
        return "position_open"
    if sig.run.generated_at in pos.runs:
        return "same_run"
    if len(pos.orders) >= MAX_ENTRIES:
        return "add_cap"
    if fill_i <= pos.orders[-1].fill_i or fill_start >= trade.exit_time:
        return "position_open"
    if after_tp1 and not (trade.legs[0].reason == "tp1" and trade.legs[0].time <= fill_start):
        return "before_tp1"
    return None


def _structure_distance(
    buckets: list[Bucket], sig: Signal, open_: float, cap: float, spec: ProductSpec
) -> float:
    """Fill to one tick beyond the signal's two candles, at least 8 ticks and at most ``cap``."""
    pair = (buckets[sig.index - 1], buckets[sig.index])
    if sig.side == "LONG":
        raw = (open_ + spec.tick) - (min(b.low for b in pair) - spec.tick)
    else:
        raw = (max(b.high for b in pair) + spec.tick) - (open_ - spec.tick)
    return min(max(raw, MIN_STOP_TICKS * spec.tick), cap)


def simulate(
    product: str,
    runs: list[Run],
    bars: list[Bar],
    events: list[float],
    *,
    exit_on_none: bool = False,
    exit_on_flip: bool = True,
    adds: bool = False,
    never_loosen: bool = False,
    adds_after_tp1: bool = False,
    structure_stop: bool = False,
    no_bias: bool = False,
    daily_limit: bool = True,
    blackouts: dict[date, int] | None = None,
) -> Simulation:
    """Run the two-close strategy over one product's tape, one position at a time."""
    spec = SPECS[product]
    periods = bias_periods(runs)
    tl = Timeline(periods)
    buckets = five_minute_buckets(bars)
    epochs = [b.epoch for b in bars]
    events = sorted(events)
    trades: list[Trade] = []
    skips: Counter = Counter()
    prior: tuple[int | str, int] | None = None
    pos: _Position | None = None
    blackouts = blackouts or {}

    for sig in candidate_signals(buckets, periods, any_side=no_bias):
        fill_time = max(sig.end, _ceil_minute(sig.run.generated_at))
        fill_i = bisect_left(epochs, fill_time)
        if fill_i == len(bars):
            skips["no_bar"] += 1
            continue
        fill_start = epochs[fill_i]
        if not no_bias and tl.side_at(fill_time) != sig.side:
            skips["permission"] += 1
            continue
        episode = sig.side if no_bias else tl.episode_at(fill_time)
        is_add = False
        if trades and fill_time < trades[-1].exit_time:
            refusal = (
                _add_refusal(sig, fill_i, fill_start, trades[-1], pos, adds_after_tp1)
                if adds
                else "position_open"
            )
            if refusal:
                skips[refusal] += 1
                continue
            is_add = True
        if not is_add and not _rearmed(buckets, sig, prior, episode):
            continue
        if any(e - NEWS_GUARD <= fill_start <= e + NEWS_GUARD for e in events):
            skips["news"] += 1
            continue
        session = session_date(fill_start)
        today = [t for t in trades if t.session == session]
        if (
            daily_limit
            and not is_add
            and (sum(t.net < 0 for t in today) >= MAX_LOSSES or sum(t.r for t in today) <= R_FLOOR)
        ):
            skips["daily_limit"] += 1
            continue
        if fill_start > blackouts.get(session, fill_start):
            skips["account_limit"] += 1
            continue
        atr = _atr(bars, epochs, sig.end)
        if atr is None:
            skips["no_atr"] += 1
            continue

        stop_distance = max(STOP_ATR * atr, MIN_STOP_TICKS * spec.tick)
        micros = CONTRACTS
        if structure_stop:
            stop_distance = _structure_distance(
                buckets, sig, bars[fill_i].open, stop_distance, spec
            )
            micros = max(
                CONTRACTS, math.floor(RISK_USD / (stop_distance * spec.point_value) + 1e-9)
            )
        if is_add:
            head = pos.orders[0]
            size = math.floor(head.micros * head.stop_distance / stop_distance + 1e-9)
            pos.orders.append(_Order(fill_i, atr, stop_distance, max(1, size)))
            pos.runs.append(sig.run.generated_at)
            trades[-1] = _trade_of(product, pos, bars, epochs, spec)
            prior = (prior[0], trades[-1].exit_time)
            continue
        scheduled = _scheduled_exit(
            tl, events, sig.side, fill_time, fill_start, exit_on_none, exit_on_flip
        )
        pos = _Position(
            sig.side, sig.end, session, scheduled,
            [_Order(fill_i, atr, stop_distance, micros)], [sig.run.generated_at],
            min((v for v in blackouts.values() if v >= fill_start), default=None),
            never_loosen,
        )
        trades.append(_trade_of(product, pos, bars, epochs, spec))
        prior = (episode, trades[-1].exit_time)
    return Simulation(trades, skips)


_STOP_LIKE = ("stop", "breakeven", "account_limit")


def _marks(trade: Trade, b: Bar, spec: ProductSpec) -> tuple[float, float]:
    """The trade's value in one bar: at the adverse extreme, and at the close.

    Commission for every leg is charged from the fill. A leg closed before the bar,
    or inside it on a stop, counts at its own price in the worst case; a target
    filled inside the bar counts at the extreme.
    """
    sign = 1 if trade.side == "LONG" else -1
    extreme = b.low if sign == 1 else b.high
    priced = [(trade.entry, leg) for leg in trade.legs]
    priced += [(add.entry, leg) for add in trade.adds for leg in add.legs]
    worst = close = -COMMISSION * trade.micros * 2
    for entry, leg in priced:
        scale = sign * spec.point_value * leg.micros
        at_leg = leg.time <= b.epoch or (leg.time == b.epoch + 60 and leg.reason in _STOP_LIKE)
        worst += scale * ((leg.price if at_leg else extreme) - entry)
        close += scale * ((leg.price if leg.time <= b.epoch + 60 else b.close) - entry)
    return worst, close


def account_touches(sims: dict[str, Simulation], bars: dict[str, list[Bar]]) -> dict[date, int]:
    """Per CME session, the first minute the account's session P&L is at or below -$400.

    Session P&L is the account's value at the worst price less its value at the close
    just before the session's first minute, so a carried position counts only what it
    lost in the session. Every open leg of every product is taken at its adverse
    extreme in the same minute, which is conservative.
    """
    updates: dict[int, list[tuple[tuple[str, int], float, float]]] = defaultdict(list)
    minutes: set[int] = set()
    for product, sim in sims.items():
        spec, product_bars = SPECS[product], bars.get(product, [])
        epochs = [b.epoch for b in product_bars]
        minutes.update(epochs)
        for k, t in enumerate(sim.trades):
            for j in range(bisect_left(epochs, t.fill_time), len(product_bars)):
                if product_bars[j].epoch >= t.exit_time:
                    break
                updates[epochs[j]].append(((product, k), *_marks(t, product_bars[j], spec)))
            updates[t.exit_time].append(((product, k), t.net, t.net))
    worst: dict[tuple[str, int], float] = defaultdict(float)
    close: dict[tuple[str, int], float] = defaultdict(float)
    worst_sum = close_sum = baseline = 0.0
    current: date | None = None
    touches: dict[date, int] = {}
    for m in sorted(minutes | updates.keys()):
        day = session_date(m)
        if day != current:
            current, baseline = day, close_sum
        for key, w, c in updates.get(m, []):
            worst_sum += w - worst[key]
            close_sum += c - close[key]
            worst[key], close[key] = w, c
        if day not in touches and worst_sum - baseline <= -DAY_LIMIT_USD + 1e-6:
            touches[day] = m
    return touches


def simulate_account(
    runs: dict[str, list[Run]],
    bars: dict[str, list[Bar]],
    events: list[float],
    *,
    daily_limit: bool = False,
) -> tuple[dict[str, Simulation], dict[date, int]]:
    """All products under one $400 account day limit, found as a fixed point.

    The products meet only through the limit, and its only effect is a blackout per
    session. So run them with the blackouts found so far, take the earliest touch not
    yet a blackout, and repeat until every touch is one. The per-product 3 losses /
    -3R limit is off unless ``daily_limit`` asks for it.
    """
    blackouts: dict[date, int] = {}
    while True:
        sims = {
            p: simulate(
                p, runs[p], bars.get(p, []), events, daily_limit=daily_limit, blackouts=blackouts
            )
            for p in SPECS
            if p in runs
        }
        touches = account_touches(sims, bars)
        fresh = [d for d in touches if d not in blackouts]
        if not fresh:
            return sims, touches
        earliest = min(fresh)
        blackouts[earliest] = touches[earliest]


# -- Part A: the bias alone ---------------------------------------------------


def forward_outcomes(product: str, runs: list[Run], bars: list[Bar]) -> list[Outcome]:
    """The 60-minute move after each answered run, signed in favour of its bias."""
    epochs = [b.epoch for b in bars]
    out = []
    for r in sorted(runs, key=lambda r: r.generated_at):
        if r.status != "answered":
            continue
        i = bisect_left(epochs, _ceil_minute(r.generated_at))
        if i == len(bars):
            continue
        ref = bars[i]
        target = ref.epoch + HORIZON - 60
        j = bisect_right(epochs, target) - 1
        if j < 0 or epochs[j] < target - FORWARD_SLACK:
            continue
        move = bars[j].close - ref.open
        points = abs(move) if r.side == "NONE" else (move if r.side == "LONG" else -move)
        atr = _atr(bars, epochs, ref.epoch)
        out.append(
            Outcome(
                product,
                r.side,
                r.generated_at,
                session_date(r.generated_at),
                points,
                points / atr if atr else None,
            )
        )
    return out


# -- statistics ---------------------------------------------------------------


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def clustered_t(values: list[float], clusters: list) -> float | None:
    """Mean over its cluster-robust standard error, clustering by session.

    ``se^2 = G/(G-1) * sum_c (sum of deviations in c)^2 / n^2``. None for fewer
    than two clusters or no spread between them.
    """
    n = len(values)
    if n < 2:
        return None
    mean = sum(values) / n
    sums: dict = defaultdict(float)
    for v, c in zip(values, clusters, strict=True):
        sums[c] += v - mean
    g = len(sums)
    if g < 2:
        return None
    var = g / (g - 1) * sum(s * s for s in sums.values()) / (n * n)
    return mean / math.sqrt(var) if var > 1e-18 else None


def edge_verdict(
    values: list[float], sessions: list[date], discovery_last: date = DISCOVERY_LAST
) -> Verdict:
    """The fixed edge bar: mean > 0, clustered t >= 2.0, and positive in both halves."""
    mean = _mean(values)
    t = clustered_t(values, sessions)
    halves = {"discovery": [], "holdout": []}
    for v, s in zip(values, sessions, strict=True):
        halves[half_of(s, discovery_last)].append(v)
    disc, hold = _mean(halves["discovery"]), _mean(halves["holdout"])
    edge = bool(
        mean is not None
        and mean > 0
        and t is not None
        and t >= EDGE_T
        and disc is not None
        and disc > 0
        and hold is not None
        and hold > 0
    )
    return Verdict(len(values), mean, t, disc, hold, edge, len(set(sessions)))


def slot_test(
    obs: list[Obs],
    *,
    n_perm: int = PERMUTATIONS,
    seed: int = PERMUTATION_SEED,
    min_rows: int = SLOT_MIN_ROWS,
) -> SlotTest:
    """One question over the 30-minute slots: permute outcomes within each session.

    The statistic is the sum over slots with ``min_rows`` rows of
    ``n_s * (mean_s - grand mean)^2``; the grand mean counts every row.
    """
    labels = [slot_label(o.when) for o in obs]
    counts = Counter(labels)
    kept = sorted(label for label, n in counts.items() if n >= min_rows)
    untested = sorted((label, n) for label, n in counts.items() if n < min_rows)
    if not kept:
        return SlotTest(0.0, None, [], untested)

    values = np.array([o.value for o in obs], dtype=float)
    grand = values.mean()
    slot_id = np.array([kept.index(label) if label in kept else -1 for label in labels])
    in_slot = slot_id >= 0
    sizes = np.array([counts[label] for label in kept], dtype=float)

    def statistic(vals: np.ndarray) -> float:
        sums = np.bincount(slot_id[in_slot], weights=vals[in_slot], minlength=len(kept))
        return float((sizes * (sums / sizes - grand) ** 2).sum())

    observed = statistic(values)
    tested = [
        (label, int(sizes[k]), float(values[slot_id == k].mean())) for k, label in enumerate(kept)
    ]
    by_session: dict[date, list[int]] = defaultdict(list)
    for i, o in enumerate(obs):
        by_session[session_date(o.when)].append(i)
    groups = [np.array(ix) for ix in by_session.values()]
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(n_perm):
        shuffled = values.copy()
        for ix in groups:
            shuffled[ix] = values[rng.permutation(ix)]
        if statistic(shuffled) >= observed - 1e-12:
            hits += 1
    return SlotTest(observed, (1 + hits) / (1 + n_perm), tested, untested)


def contract_reasons(trades: list[Trade]) -> Counter:
    """Exit reasons counted per contract."""
    counts: Counter = Counter()
    for t in trades:
        for leg in t.all_legs:
            counts[leg.reason] += leg.micros
    return counts


def trade_stats(trades: list[Trade]) -> TradeStats | None:
    if not trades:
        return None
    n = len(trades)
    wins = [t.r for t in trades if t.net > 0]
    losses = [abs(t.r) for t in trades if t.net <= 0]
    cumulative = peak = drawdown = 0.0
    for t in sorted(trades, key=lambda t: t.exit_time):
        cumulative += t.r
        peak = max(peak, cumulative)
        drawdown = max(drawdown, peak - cumulative)
    breakeven = None
    if wins and losses:
        win_mean, loss_mean = sum(wins) / len(wins), sum(losses) / len(losses)
        breakeven = loss_mean / (win_mean + loss_mean)
    return TradeStats(
        n=n,
        win_rate=len(wins) / n,
        mean_r=sum(t.r for t in trades) / n,
        total_r=sum(t.r for t in trades),
        total_usd=sum(t.net for t in trades),
        profit_factor=sum(wins) / sum(losses) if losses and sum(losses) > 0 else None,
        max_drawdown_r=drawdown,
        breakeven_win_rate=breakeven,
        tp1_rate=sum(t.tp1_hit for t in trades) / n,
        tp2_rate=sum(t.tp2_hit for t in trades) / n,
        floor_binds=sum(t.floor_bound for t in trades),
        reasons=contract_reasons(trades),
    )


def portfolio_stats(trades: list[Trade]) -> PortfolioStats | None:
    """Equity moves by each trade's net at its exit; drawdown falls from the running high."""
    if not trades:
        return None
    equity = peak = START_EQUITY
    drawdown = drawdown_pct = 0.0
    for t in sorted(trades, key=lambda t: t.exit_time):
        equity += t.net
        if equity >= peak:
            peak = equity
        else:
            drawdown = max(drawdown, peak - equity)
            drawdown_pct = max(drawdown_pct, (peak - equity) / peak)
    gross_win = sum(t.net for t in trades if t.net > 0)
    gross_loss = -sum(t.net for t in trades if t.net < 0)
    return PortfolioStats(
        trades=len(trades),
        return_pct=(equity - START_EQUITY) / START_EQUITY,
        max_dd_usd=drawdown,
        max_dd_pct=drawdown_pct,
        total_r=sum(t.r for t in trades),
        win_rate=sum(t.net > 0 for t in trades) / len(trades),
        profit_factor=gross_win / gross_loss if gross_loss else None,
    )


def _pooled(sims: dict[str, Simulation]) -> list[Trade]:
    return [t for sim in sims.values() for t in sim.trades]


def beats(
    a: dict[str, Simulation], b: dict[str, Simulation], discovery_last: date
) -> bool:
    """Case ``a`` has strictly more total R than ``b``, pooled and in each half."""
    ta, tb = _pooled(a), _pooled(b)
    if not sum(t.r for t in ta) > sum(t.r for t in tb):
        return False
    for half in ("discovery", "holdout"):
        ra = sum(t.r for t in ta if half_of(t.session, discovery_last) == half)
        rb = sum(t.r for t in tb if half_of(t.session, discovery_last) == half)
        if not ra > rb:
            return False
    return True


def confirms(
    a: dict[str, Simulation], b: dict[str, Simulation], sessions: list[date]
) -> bool | None:
    """On the forward block: more total R than ``b`` and a mean R above zero; None under 11 sessions."""
    if len(sessions) < FORWARD_MIN_SESSIONS:
        return None
    ta, tb = _pooled(a), _pooled(b)
    if not ta:
        return False
    total = sum(t.r for t in ta)
    return total > sum(t.r for t in tb) and total / len(ta) > 0


# -- analysis and report ------------------------------------------------------


def analyse(data: Data) -> Analysis:
    inside = {session_date(r.generated_at) for runs in data.runs.values() for r in runs}
    ahead = {session_date(r.generated_at) for runs in data.forward_runs.values() for r in runs}
    if inside & ahead:
        shared = ", ".join(d.isoformat() for d in sorted(inside & ahead))
        raise ValueError(f"forward sessions are also in-sample sessions: {shared}")
    products = [p for p in SPECS if p in data.runs]
    outcomes, base, variant, hold, adds, adds_tight = {}, {}, {}, {}, {}, {}
    for p in products:
        runs, bars = data.runs[p], data.bars.get(p, [])
        outcomes[p] = forward_outcomes(p, runs, bars)
        base[p] = simulate(p, runs, bars, data.events)
        variant[p] = simulate(p, runs, bars, data.events, exit_on_none=True)
        hold[p] = simulate(p, runs, bars, data.events, exit_on_flip=False)
        adds[p] = simulate(p, runs, bars, data.events, adds=True)
        adds_tight[p] = simulate(p, runs, bars, data.events, adds=True, never_loosen=True)
    account_runs = {p: data.runs[p] for p in products}
    day_limit, touches = simulate_account(account_runs, data.bars, data.events)
    on_top, touches_on_top = simulate_account(
        account_runs, data.bars, data.events, daily_limit=True
    )
    cases = {
        name: {
            p: simulate(p, data.runs[p], data.bars.get(p, []), data.events, **keywords)
            for p in CASE_PRODUCTS
            if p in data.runs
        }
        for name, keywords in CASES
    }
    forward = {
        name: {
            p: simulate(p, data.forward_runs[p], data.bars.get(p, []), data.events, **keywords)
            for p in CASE_PRODUCTS
            if p in data.forward_runs
        }
        for name, keywords in CASES
    }
    forward_sessions = sorted(
        {session_date(r.generated_at) for p in CASE_PRODUCTS for r in data.forward_runs.get(p, [])}
    )
    return Analysis(
        outcomes, base, variant, hold, adds, day_limit, touches, on_top, touches_on_top, adds_tight,
        cases, forward, forward_sessions,
    )


def _f(value: float | None, places: int = 3) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _md(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return [*lines, ""]


def _directional(outs: list[Outcome]) -> list[Outcome]:
    return [o for o in outs if o.side in ("LONG", "SHORT")]


def _part_a_rows(scope: str, outs: list[Outcome], pooled: bool) -> list[list[str]]:
    rows = []
    for label, subset in (
        ("ALL", _directional(outs)),
        ("LONG", [o for o in outs if o.side == "LONG"]),
        ("SHORT", [o for o in outs if o.side == "SHORT"]),
    ):
        pts = [o.points for o in subset]
        atr = [o for o in subset if o.atr_units is not None]
        units = [o.atr_units for o in atr]
        sample = units if pooled else pts
        rows.append(
            [
                scope,
                label,
                str(len(subset)),
                "-" if pooled else _f(_mean(pts), 2),
                _pct(sum(v > 0 for v in sample) / len(sample)) if sample else "n/a",
                "-" if pooled else _f(clustered_t(pts, [o.session for o in subset]), 2),
                str(len(atr)),
                _f(_mean(units)),
                _f(clustered_t(units, [o.session for o in atr]), 2),
            ]
        )
    return rows


def _timing(title: str, obs: list[Obs], n_perm: int) -> list[str]:
    lines = [f"#### Timing: {title}", ""]
    if not obs:
        return [*lines, "No rows.", ""]

    def table(groups: dict[str, list[float]], order: list[str] | None = None) -> list[list[str]]:
        keys = order or sorted(groups)
        return [
            [k, str(len(groups[k])), _f(_mean(groups[k])), _pct(sum(v > 0 for v in groups[k]) / len(groups[k]))]
            for k in keys
            if k in groups
        ]

    general: dict[str, list[float]] = defaultdict(list)
    weekday: dict[str, list[float]] = defaultdict(list)
    sessions: dict[str, list[float]] = defaultdict(list)
    for o in obs:
        s = session_date(o.when)
        general[general_bucket(o.when)].append(o.value)
        weekday[s.strftime("%a")].append(o.value)
        sessions[s.isoformat()].append(o.value)
    head = ["bucket", "n", "mean", "win rate"]
    lines += _md(
        head, table(general, ["overnight", "cash open", "midday", "close"])
    )
    lines += _md(
        ["weekday of session", *head[1:]],
        table(weekday, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]),
    )
    result = slot_test(obs, n_perm=n_perm)
    if result.p is None:
        lines.append("30-minute slots: no slot has enough rows to test.")
    else:
        verdict = "passes" if result.p < 0.05 else "does not pass"
        lines.append(
            f"30-minute slots, one question ({n_perm} permutations within each session, "
            f"seed {PERMUTATION_SEED}): statistic {result.stat:.3f}, p = {result.p:.4f}, "
            f"which {verdict} at 0.05. A single slot is read only if it passes, and even "
            "then it is a candidate for a new holdout."
        )
        if result.p < 0.05:
            lines += ["", *_md(["slot", "n", "mean"], [[a, str(b), _f(c)] for a, b, c in result.tested])]
    if result.untested:
        lines.append(
            "Not tested (under 5 rows): " + ", ".join(f"{a} (n={b})" for a, b in result.untested)
        )
    lines += ["", *_md(["session", "n", "mean", "win rate"], table(sessions))]
    return lines


def _verdict_line(label: str, v: Verdict) -> str:
    return (
        f"**{label}: {'EDGE' if v.edge else 'NO EDGE'}** by the fixed bar "
        f"(pooled mean {_f(v.mean)}, clustered t {_f(v.t, 2)}, discovery mean "
        f"{_f(v.discovery_mean)}, holdout mean {_f(v.holdout_mean)}, n={v.n}). "
        f"With {v.sessions} sessions this is a smoke test, not proof."
    )


def _part_a(analysis: Analysis, n_perm: int, discovery_last: date) -> list[str]:
    lines = ["## Part A: the bias alone, 60-minute forward return", ""]
    every = [o for outs in analysis.outcomes.values() for o in outs]
    rows = []
    for product, outs in analysis.outcomes.items():
        rows += _part_a_rows(product, outs, pooled=False)
    rows += _part_a_rows("POOLED", every, pooled=True)
    lines += _md(
        ["scope", "side", "n", "mean pts", "hit rate", "t (pts)", "n ATR", "mean ATR", "t (ATR)"],
        rows,
    )
    none_rows = []
    for product, outs in analysis.outcomes.items():
        nones = [o for o in outs if o.side == "NONE"]
        units = [o.atr_units for o in nones if o.atr_units is not None]
        none_rows.append([product, str(len(nones)), _f(_mean([o.points for o in nones]), 2), _f(_mean(units))])
    lines += ["NONE runs, the control for how far the market moved (mean absolute move):", ""]
    lines += _md(["product", "n", "mean abs pts", "mean abs ATR"], none_rows)

    half_rows = []
    for half in ("discovery", "holdout"):
        for product, outs in analysis.outcomes.items():
            sel = [o for o in _directional(outs) if half_of(o.session, discovery_last) == half]
            half_rows.append(
                [product, half, str(len(sel)), _f(_mean([o.points for o in sel]), 2), _f(_mean([o.atr_units for o in sel if o.atr_units is not None]))]
            )
        sel = [
            o for o in _directional(every)
            if half_of(o.session, discovery_last) == half and o.atr_units is not None
        ]
        half_rows.append(["POOLED", half, str(len(sel)), "-", _f(_mean([o.atr_units for o in sel]))])
    if discovery_last == DISCOVERY_LAST:
        lines += ["By half (the holdout coincides with the D646 cadence, bias fired about 29 minutes late, "
                  "so a difference between halves can't be pinned on chance or on the cadence alone):", ""]
    else:
        lines += ["By half:", ""]
    lines += _md(["scope", "half", "n", "mean pts", "mean ATR"], half_rows)

    pooled = [o for o in _directional(every) if o.atr_units is not None]
    verdict = edge_verdict([o.atr_units for o in pooled], [o.session for o in pooled], discovery_last)
    lines += [_verdict_line("Part A", verdict), ""]
    lines += _timing("Part A, signed ATR by run time", [Obs(o.when, o.atr_units) for o in pooled], n_perm)
    return lines


_STATS_HEAD = [
    "trades", "win rate", "mean R", "total R", "total $", "PF (R)", "max DD (R)",
    "break-even win rate", "TP1 / TP2 hit", "floor binds",
]


def _stats_row(scope: str, trades: list[Trade]) -> list[str]:
    s = trade_stats(trades)
    if s is None:
        return [scope, "0"] + ["n/a"] * 9
    return [
        scope,
        str(s.n),
        _pct(s.win_rate),
        _f(s.mean_r),
        _f(s.total_r, 2),
        _f(s.total_usd, 0),
        _f(s.profit_factor, 2),
        _f(s.max_drawdown_r, 2),
        _pct(s.breakeven_win_rate),
        f"{_pct(s.tp1_rate)} / {_pct(s.tp2_rate)}",
        str(s.floor_binds),
    ]


def _part_b_case(
    label: str,
    sims: dict[str, Simulation],
    n_perm: int,
    discovery_last: date,
    part: str = "Part B",
) -> list[str]:
    lines = [f"### {label}", ""]
    every = [t for sim in sims.values() for t in sim.trades]
    rows = [_stats_row(p, sim.trades) for p, sim in sims.items()] + [_stats_row("POOLED", every)]
    lines += _md(["scope", *_STATS_HEAD], rows)
    reasons = sorted(contract_reasons(every))
    reason_rows = []
    for scope, trades in [*((p, s.trades) for p, s in sims.items()), ("POOLED", every)]:
        counts = contract_reasons(trades)
        reason_rows.append([scope, *(str(counts[r]) for r in reasons)])
    lines += ["Exit reasons, counted per contract:", ""]
    lines += _md(["scope", *reasons], reason_rows)
    skip_keys = sorted({k for s in sims.values() for k in s.skips})
    lines += ["Skipped signals by reason:", ""]
    lines += _md(["product", *skip_keys], [[p, *(str(s.skips[k]) for k in skip_keys)] for p, s in sims.items()])

    half_rows = []
    for half in ("discovery", "holdout"):
        for scope, trades in [*((p, s.trades) for p, s in sims.items()), ("POOLED", every)]:
            row = _stats_row(scope, [t for t in trades if half_of(t.session, discovery_last) == half])
            half_rows.append([row[0], half, row[1], row[2], row[3], row[4]])
    lines += ["By half:", ""]
    lines += _md(["scope", "half", "trades", "win rate", "mean R", "total R"], half_rows)
    verdict = edge_verdict([t.r for t in every], [t.session for t in every], discovery_last)
    lines += [_verdict_line(f"{part}, {label}", verdict), ""]
    lines += _timing(f"{part}, {label}, net R by fill time", [Obs(t.fill_time, t.r) for t in every], n_perm)
    return lines


def _add_table(sims: dict[str, Simulation]) -> list[str]:
    """Positions by number of adds, and the adds by contract count."""
    sizes = sorted(
        {sum(leg.micros for leg in a.legs) for s in sims.values() for t in s.trades for a in t.adds}
    )
    rows = []
    for scope, trades in [*((p, s.trades) for p, s in sims.items()), ("POOLED", [t for s in sims.values() for t in s.trades])]:
        by_size = Counter(sum(leg.micros for leg in a.legs) for t in trades for a in t.adds)
        rows.append(
            [
                scope,
                str(len(trades)),
                str(sum(len(t.adds) == 1 for t in trades)),
                str(sum(len(t.adds) == 2 for t in trades)),
                *(str(by_size[n]) for n in sizes),
            ]
        )
    return [
        "Add counts (positions by number of adds, and adds by contract count):",
        "",
        *_md(["scope", "positions", "1 add", "2 adds", *(f"adds of {n}" for n in sizes)], rows),
    ]


def _touch_line(touches: dict[date, int], sessions: set[date]) -> str:
    days = ", ".join(d.isoformat() for d in sorted(touches)) or "none"
    return (
        f"The $400 limit touched {len(touches)} of {len(sessions)} sessions ({days}). "
        "Every open leg of every product is marked at its adverse extreme in the same "
        "minute and commission is charged in full at the fill, so this limit fires at "
        "least as often as it would on a real account."
    )


def _half_span(sessions: list[date]) -> str:
    return f"{min(sessions)} to {max(sessions)}" if sessions else "none"


def _portfolio_table(
    cases: dict[str, dict[str, Simulation]], discovery_last: date | None
) -> list[str]:
    """One row per case on the $10,000 account; the R by half only when a split is given."""
    head = ["case", "trades", "return", "max DD ($)", "max DD (%)", "total R", "win rate", "PF ($)"]
    if discovery_last is not None:
        head += ["R discovery", "R holdout"]
    rows = []
    for name, sims in cases.items():
        every = _pooled(sims)
        stats = portfolio_stats(every)
        if stats is None:
            rows.append([name, "0", *["n/a"] * (len(head) - 2)])
            continue
        row = [
            name, str(stats.trades), _pct(stats.return_pct), _f(stats.max_dd_usd, 0),
            _pct(stats.max_dd_pct), _f(stats.total_r, 2), _pct(stats.win_rate),
            _f(stats.profit_factor, 2),
        ]
        if discovery_last is not None:
            row += [
                _f(sum(t.r for t in every if half_of(t.session, discovery_last) == half), 2)
                for half in ("discovery", "holdout")
            ]
        rows.append(row)
    return _md(head, rows)


def _confirmation(result: bool | None) -> str:
    if result is None:
        return f"not read (fewer than {FORWARD_MIN_SESSIONS} forward sessions)"
    return "confirms" if result else "does not confirm"


def _forward_block(analysis: Analysis, candidates: list[str]) -> list[str]:
    lines = ["### Forward block: confirmation only", ""]
    sessions, forward = analysis.forward_sessions, analysis.forward
    if not sessions:
        return [*lines, "No forward runs were given.", ""]
    lines += [
        f"{len(sessions)} forward sessions, {_half_span(sessions)}. No time buckets, slots or "
        "halves are read here: a confirmation round is not re-sliced.",
        "",
        *_md(
            ["case", *_STATS_HEAD],
            [_stats_row(name, _pooled(sims)) for name, sims in forward.items()],
        ),
        *_portfolio_table(forward, None),
    ]
    t_rows = []
    for name, sims in forward.items():
        every = _pooled(sims)
        t_rows.append(
            [
                name,
                str(len(every)),
                _f(_mean([t.r for t in every])),
                _f(clustered_t([t.r for t in every], [t.session for t in every]), 2),
            ]
        )
    lines += _md(["case", "trades", "mean R", "clustered t of R"], t_rows)
    per_session: dict[date, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for name, sims in forward.items():
        for t in _pooled(sims):
            per_session[t.session][name] += t.r
    days = sorted(set(sessions) | set(per_session))
    lines += ["Total R per session:", ""]
    lines += _md(
        ["session", *forward],
        [[d.isoformat(), *(_f(per_session[d][name], 2) for name in forward)] for d in days],
    )
    for name in candidates:
        result = confirms(forward[name], forward["C1"], sessions)
        lines.append(f"{CASE_LABELS[name]} against C1 on the forward block: {_confirmation(result)}.")
    if not candidates:
        lines.append("No case was a candidate in-sample, so nothing is put to the forward block.")
    control = confirms(forward["C1"], forward["C5"], sessions)
    lines += [f"Control, C1 against C5 on the forward block: {_confirmation(control)}.", ""]
    return lines


def _part_c(analysis: Analysis, n_perm: int, discovery_last: date) -> list[str]:
    lines = ["## Part C: cases C1 to C5 on GC and NQ", ""]
    if not analysis.cases["C1"]:
        return [*lines, "There are no GC or NQ runs, so there is nothing to read.", ""]
    for name, sims in analysis.cases.items():
        lines += _part_b_case(CASE_LABELS[name], sims, n_perm, discovery_last, part="Part C")
        if name in ("C2", "C4"):
            lines += _add_table(sims)
    lines += ["### Portfolio on a $10,000 account", ""]
    lines += _portfolio_table(analysis.cases, discovery_last)
    candidates = [
        name
        for name in ("C2", "C3", "C4")
        if beats(analysis.cases[name], analysis.cases["C1"], discovery_last)
    ]
    lines += [
        "### Candidates and the control",
        "",
        "A case beats another when it has strictly more total R, pooled and in each half. "
        "A case that beats C1 is a candidate; the control holds when C1 beats C5.",
        "",
    ]
    for name in ("C2", "C3", "C4"):
        lines.append(f"- {CASE_LABELS[name]}: {'a candidate' if name in candidates else 'not a candidate'}.")
    held = beats(analysis.cases["C1"], analysis.cases["C5"], discovery_last)
    lines += [
        f"- Control: C1 {'beats' if held else 'does not beat'} C5.",
        "",
        "The candidate rule was written to the plan after its author had seen the in-sample "
        "numbers, so these lines describe the in-sample block and do not test it. Only the "
        "forward block confirms.",
        "",
        *_forward_block(analysis, candidates),
    ]
    return lines


def render(
    analysis: Analysis,
    *,
    n_perm: int = PERMUTATIONS,
    discovery_last: date = DISCOVERY_LAST,
    source: str = STORED_SOURCE,
) -> str:
    """The markdown report: Part A, then one Part B section per case."""
    sessions = {o.session for outs in analysis.outcomes.values() for o in outs}
    discovery = [s for s in sessions if half_of(s, discovery_last) == "discovery"]
    holdout = [s for s in sessions if half_of(s, discovery_last) == "holdout"]
    lines = [
        "# 30m bias: forward-return check and two-close backtest",
        "",
        f"Plan: `tasks/bias-backtest-2026-10-19.md`. Input: {source}. "
        f"Discovery sessions {_half_span(discovery)}, holdout {_half_span(holdout)}. "
        "Edge bar, fixed in advance: pooled mean above zero, "
        "session-clustered t of at least 2.0, and a positive mean in both halves. "
        "Profit factor and drawdown are in R; exit reasons count contracts.",
        "",
        *_part_a(analysis, n_perm, discovery_last),
        "## Part B: the two-close strategy",
        "",
        *_part_b_case("base case (NONE holds)", analysis.base, n_perm, discovery_last),
        *_part_b_case("variant (NONE exits)", analysis.variant, n_perm, discovery_last),
        *_part_b_case("hold through the flip (flip exit off)", analysis.hold, n_perm, discovery_last),
        *_part_b_case("add-ons (up to 2 adds, shared stop)", analysis.adds, n_perm, discovery_last),
        *_add_table(analysis.adds),
        *_part_b_case(
            "$400 account day limit (replaces 3 losses / -3R)", analysis.day_limit, n_perm, discovery_last
        ),
        _touch_line(analysis.touches, sessions),
        "",
        *_part_b_case(
            "$400 account day limit on top of 3 losses / -3R",
            analysis.daylimit_on_top,
            n_perm,
            discovery_last,
        ),
        _touch_line(analysis.touches_on_top, sessions),
        "",
        *_part_b_case("add-ons, stops never loosen", analysis.adds_tight, n_perm, discovery_last),
        *_add_table(analysis.adds_tight),
        "",
        *_part_c(analysis, n_perm, discovery_last),
    ]
    return "\n".join(lines)


# -- the door to Postgres -----------------------------------------------------


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV."""
    result = subprocess.run(
        [*PSQL, "-c", sql],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def read_runs(path: str) -> tuple[dict[str, list[Run]], int]:
    """Read the replay JSONL; returns the runs per product and how many predate BARS_FROM."""
    runs: dict[str, list[Run]] = defaultdict(list)
    dropped = 0
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            product = row["instrument"][:2].upper()
            generated_at = datetime.fromisoformat(row["generated_at"]).timestamp()
            if product not in SPECS:
                continue
            if generated_at < BARS_FROM_EPOCH:
                dropped += 1
                continue
            runs[product].append(
                Run(
                    generated_at=generated_at,
                    as_of=datetime.fromisoformat(row["as_of"]).timestamp(),
                    status=row["status"],
                    permission=row.get("permission") or None,
                )
            )
    for product_runs in runs.values():
        product_runs.sort(key=lambda r: r.generated_at)
    return dict(runs), dropped


def load(runs: dict[str, list[Run]] | None = None) -> Data:
    """Read bars and events from Postgres; the runs too unless ``runs`` is given."""
    if runs is None:
        runs = defaultdict(list)
        for row in query(RUNS_SQL):
            product = row["instrument"][:2].upper()
            if product in SPECS:
                runs[product].append(
                    Run(
                        generated_at=float(row["generated_at"]),
                        as_of=float(row["as_of"]),
                        status=row["status"],
                        permission=row["permission"] or None,
                    )
                )
    bars: dict[str, list[Bar]] = defaultdict(list)
    contracts: dict[str, set[str]] = defaultdict(set)
    for row in query(BARS_SQL):
        product = row["instrument"][:2]
        contracts[product].add(row["instrument"])
        bars[product].append(
            Bar(
                int(row["epoch"]),
                float(row["open"]),
                float(row["high"]),
                float(row["low"]),
                float(row["close"]),
            )
        )
    for product, names in contracts.items():
        if len(names) > 1:
            raise SystemExit(f"{product} has more than one contract on the tape: {sorted(names)}")
    events = sorted({float(row["event_time"]) for row in query(EVENTS_SQL)})
    if not runs or not bars:
        raise SystemExit("no bias runs or no bars")
    return Data(dict(runs), dict(bars), events)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="write the report here instead of printing it")
    parser.add_argument("--permutations", type=int, default=PERMUTATIONS)
    parser.add_argument("--runs", help="read the runs from this replay JSONL, not outlook_runs")
    parser.add_argument("--forward-runs", help="a second replay JSONL, read only by Part C's forward block")
    args = parser.parse_args()
    runs, source, discovery_last = None, STORED_SOURCE, DISCOVERY_LAST
    if args.runs:
        runs, dropped = read_runs(args.runs)
        kept = sum(len(v) for v in runs.values())
        source = (
            f"the replay file `{args.runs}` ({kept + dropped} runs read, {dropped} dropped "
            f"as generated before {BARS_FROM})"
        )
        discovery_last = REPLAY_DISCOVERY_LAST
    data = load(runs)
    if args.forward_runs:
        forward_runs, dropped = read_runs(args.forward_runs)
        kept = sum(len(v) for v in forward_runs.values())
        source += (
            f"; forward block from the replay file `{args.forward_runs}` "
            f"({kept + dropped} runs read, {dropped} dropped as generated before {BARS_FROM})"
        )
        data = replace(data, forward_runs=forward_runs)
    text = render(analyse(data), n_perm=args.permutations, discovery_last=discovery_last, source=source)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
