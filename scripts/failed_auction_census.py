"""Count failed auctions at named session references, read-only (BOOK-1).

The specification is ``tasks/book1-census-brief.md``, which makes section 6 of
``tasks/book1-screen-2026-09-24.md`` exact. Run from the host: ``docker compose
exec`` is the only route to Postgres, and every statement is a ``SELECT``.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import random
import subprocess
import sys
import time as clock
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone

sys.path.insert(0, "src")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tape_coverage import expected_open_minutes  # noqa: E402

from booksmart.episodes.detectors.stop_run_reclaim import (  # noqa: E402
    StopRunReclaimDetector,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    favourable_excursion,
    forward_window,
    t3_distance,
)
from booksmart.research.signal_capture import (  # noqa: E402
    CASH_CLOSE,
    CASH_OPEN,
    ET_TZ,
    Extremes,
    prior_cash_session_extremes,
)

PRODUCTS = ("ES", "NQ", "GC")
START = {"ES": date(2026, 6, 1), "NQ": date(2026, 6, 1), "GC": date(2026, 4, 1)}  # P1-P3
SYSTEM_ERA = date(2026, 8, 25)                     # P16: episodes and panels exist from here
GATE_TICKS = {"ES": 1.6, "GC": 5.0, "NQ": 12.5}    # P39: STOP_RUN_RECLAIM min_penetration_ticks
BREAK_BAND_TICKS = {"ES": 18, "GC": 40, "NQ": 95}  # P36
ZONE_TICKS = {"ES": 16, "GC": 20, "NQ": 60}        # P39: median stored confirmation_band_ticks
EPISODE_MATCH_TICKS = 4
EPISODE_MATCH_S = 15 * 60
JOIN_S = 60 * 60
SCAN_BARS = 30                                     # how far bars_to_reclaim is followed
PIT_WINDOW = (time(8, 20), time(13, 30))           # GC only
COVERAGE_MIN = 0.95
FIRST_MIN_N = 10                                   # bucket rule and slot test
Z_99 = 2.5758                                      # 0.05 shared across five buckets
PERMUTATIONS = 10_000
SEED = 20260925

RECLAIM_WINDOW_BARS = StopRunReclaimDetector.RECLAIM_WINDOW_BARS
RECLAIM_WINDOW_S = StopRunReclaimDetector.RECLAIM_WINDOW_S
CONFIRMATION_DEADLINE_S = StopRunReclaimDetector.CONFIRMATION_DEADLINE_S

BUCKETS = ("overnight", "cash_open", "midday", "cash_close", "after_close")
UTC = timezone.utc
EPS = 1e-9
SESSION_START = time(18, 0)
SESSION_END = time(17, 0)
LOOKBACK_DAYS = 10

PSQL = ["docker", "compose", "--env-file", ".env.prod", "-p", "booksmart", "exec", "-T",
        "-e", "PGOPTIONS=-c statement_timeout=120s",
        "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart"]


@dataclass(frozen=True)
class MinuteRow:
    """One row of ``public.minute_bars``; ``at`` is the bar's start in UTC."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    bid_volume: float | None
    ask_volume: float | None

    def bar(self) -> Bar:
        return Bar(at=self.at, high=self.high, low=self.low, close=self.close)


@dataclass(frozen=True)
class Ref:
    """One reference price and the span in which a probe of it counts."""

    name: str
    price: float
    kind: str
    live_from: datetime
    live_until: datetime

    @property
    def fade_side(self) -> str:
        return "SHORT" if self.kind == "high" else "LONG"


@dataclass(frozen=True)
class Probe:
    """A push through a reference, and whether it failed back inside."""

    ref: Ref
    probe_at: datetime
    reclaim_at: datetime | None
    bars_to_reclaim: int | None
    failed: bool
    depth_ticks: float
    delta: float | None

    @property
    def fade_side(self) -> str:
        return self.ref.fade_side

    @property
    def event_at(self) -> datetime | None:
        return None if self.reclaim_at is None else self.reclaim_at + timedelta(seconds=60)


@dataclass(frozen=True)
class Outcome:
    exc15_t3: float | None
    exc60_t3: float | None
    move60_t3: float | None


@dataclass(frozen=True)
class Episode:
    episode_type: str
    instrument: str
    side: str
    level_price: float
    verdict: str
    opened_at: datetime
    states: tuple[str, ...]


@dataclass(frozen=True)
class Signal:
    instrument: str
    side: str
    code: str
    generated_at: datetime


@dataclass(frozen=True)
class Finding:
    specialist_key: str
    instrument: str
    state: str
    bias: str
    degraded: bool
    generated_at: datetime


@dataclass(frozen=True)
class Absorption:
    instrument: str
    at: datetime
    price: float
    side: str


@dataclass(frozen=True)
class BucketRow:
    n: int
    mean: float | None
    se: float | None
    lo: float | None
    hi: float | None
    verdict: str


# ---------------------------------------------------------------- time


def _et(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=ET_TZ).astimezone(UTC)


def trading_day(at: datetime) -> date:
    """The trading day a bar belongs to: 18:00 ET opens the next day."""
    return (at.astimezone(ET_TZ) + timedelta(hours=6)).date()


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """``[18:00 ET on day - 1, 17:00 ET on day)`` in UTC."""
    return _et(day - timedelta(days=1), SESSION_START), _et(day, SESSION_END)


def in_window(rows: Sequence[MinuteRow], start: datetime, end: datetime) -> list[MinuteRow]:
    return [row for row in rows if start <= row.at < end]


def group_by_day(rows: Sequence[MinuteRow]) -> dict[date, list[MinuteRow]]:
    grouped: dict[date, list[MinuteRow]] = defaultdict(list)
    for row in sorted(rows, key=lambda r: (r.at, r.instrument)):
        grouped[trading_day(row.at)].append(row)
    return dict(grouped)


def contract_for(rows: Sequence[MinuteRow]) -> str:
    """The instrument with the most summed volume; a tie goes to the higher name."""
    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        totals[row.instrument] += row.volume
    return max(totals, key=lambda inst: (totals[inst], inst))


def expected_minutes(hours: MarketHoursSpec, start: datetime, end: datetime) -> int:
    return expected_open_minutes(hours, start, end)


def _covered(rows: Sequence[MinuteRow], hours: MarketHoursSpec, start: datetime,
             end: datetime) -> bool:
    expected = expected_minutes(hours, start, end)
    return expected > 0 and len(in_window(rows, start, end)) / expected >= COVERAGE_MIN


# ---------------------------------------------------------------- references


def prior_window_extremes(
    bars: Sequence[Bar], at: datetime, open_: time, close: time
) -> Extremes | None:
    """The most recent ``[open_, close)`` New York window that had closed by ``at``."""
    inside = [
        bar
        for bar in bars
        if bar.at < at
        and open_ <= bar.at.astimezone(ET_TZ).time() < close
        and datetime.combine(bar.at.astimezone(ET_TZ).date(), close, tzinfo=ET_TZ) <= at
    ]
    if not inside:
        return None
    day = max(bar.at.astimezone(ET_TZ).date() for bar in inside)
    members = [bar for bar in inside if bar.at.astimezone(ET_TZ).date() == day]
    return Extremes(
        high=max(bar.high for bar in members),
        low=min(bar.low for bar in members),
        session_date=day,
    )


def _prior_cash_date(day: date, hours: MarketHoursSpec) -> date | None:
    for back in range(1, LOOKBACK_DAYS + 1):
        candidate = day - timedelta(days=back)
        if expected_minutes(hours, _et(candidate, CASH_OPEN), _et(candidate, CASH_CLOSE)):
            return candidate
    return None


def _pair(
    name: str, high: float | None, low: float | None, live_from: datetime, live_until: datetime
) -> dict[str, Ref | None]:
    return {
        f"{name}_high": None if high is None else Ref(f"{name}_high", high, "high",
                                                      live_from, live_until),
        f"{name}_low": None if low is None else Ref(f"{name}_low", low, "low",
                                                    live_from, live_until),
    }


def _session_pair(
    name: str,
    extremes: Extremes | None,
    session: date | None,
    window: tuple[time, time],
    rows: Sequence[MinuteRow],
    hours: MarketHoursSpec,
    live: tuple[datetime, datetime],
) -> dict[str, Ref | None]:
    # A whole missing session makes the helper return an older one; that is
    # a stale level, not a reference, so the date must be the calendar's.
    if extremes is None or session is None or extremes.session_date != session:
        return _pair(name, None, None, *live)
    if not _covered(rows, hours, _et(session, window[0]), _et(session, window[1])):
        return _pair(name, None, None, *live)
    return _pair(name, extremes.high, extremes.low, *live)


def _rows_pair(
    name: str, rows: Sequence[MinuteRow], covered: bool, live: tuple[datetime, datetime]
) -> dict[str, Ref | None]:
    if not covered or not rows:
        return _pair(name, None, None, *live)
    return _pair(name, max(r.high for r in rows), min(r.low for r in rows), *live)


def references(
    day: date,
    contract: str,
    rows_by_day: Mapping[date, Sequence[MinuteRow]],
    hours: MarketHoursSpec,
    *,
    pit: bool,
) -> dict[str, Ref | None]:
    """Every reference for ``day``, read from ``contract``'s bars only."""
    start, end = day_bounds(day)
    live = (start, end)

    def own(d: date) -> list[MinuteRow]:
        return [r for r in rows_by_day.get(d, ()) if r.instrument == contract]

    history = [
        r for back in range(LOOKBACK_DAYS, 0, -1) for r in own(day - timedelta(days=back))
    ]
    history_bars = [r.bar() for r in history]
    session = _prior_cash_date(day, hours)
    refs = _session_pair(
        "prior_rth", prior_cash_session_extremes(history_bars, start), session,
        (CASH_OPEN, CASH_CLOSE), history, hours, live,
    )
    if pit:
        refs |= _session_pair(
            "pit", prior_window_extremes(history_bars, start, *PIT_WINDOW), session,
            PIT_WINDOW, history, hours, live,
        )

    cash_open = _et(day, CASH_OPEN)
    overnight = in_window(own(day), start, cash_open)
    refs |= _rows_pair(
        "overnight", overnight, _covered(overnight, hours, start, cash_open), (cash_open, end)
    )

    prior = max((d for d, rows in rows_by_day.items() if d < day and rows), default=None)
    if prior is None:
        refs |= _pair("prior_day", None, None, *live)
    else:
        lo, hi = day_bounds(prior)
        rows = in_window(own(prior), lo, hi)
        refs |= _rows_pair("prior_day", rows, _covered(rows, hours, lo, hi), live)

    monday = day - timedelta(days=day.weekday() + 7)
    week = [monday + timedelta(days=k) for k in range(5)]
    rows, expected = [], 0
    for d in week:
        lo, hi = day_bounds(d)
        rows += in_window(own(d), lo, hi)
        expected += expected_minutes(hours, lo, hi)
    week_covered = expected > 0 and len(rows) / expected >= COVERAGE_MIN
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs


# ---------------------------------------------------------------- events


def probe_events(
    bars: Sequence[MinuteRow],
    ref: Ref,
    *,
    tick: float,
    penetration_ticks: float,
    window_bars: int,
    window_s: float,
    scan_bars: int,
) -> list[Probe]:
    """Every probe of ``ref`` by one contract's bars, in order."""
    high = ref.kind == "high"

    def depth(bar: MinuteRow) -> float:
        return (bar.high - ref.price if high else ref.price - bar.low) / tick

    def inside(price: float) -> bool:
        return price < ref.price if high else price > ref.price

    before = [b for b in bars if b.at < ref.live_from]
    live = [b for b in bars if ref.live_from <= b.at < ref.live_until]
    if not live:
        return []
    state_inside = inside(before[-1].close) if before else inside(live[0].open)
    probes = []
    for i, bar in enumerate(live):
        if state_inside and depth(bar) >= penetration_ticks - EPS:
            follow = live[i : i + scan_bars]
            k = next((n for n, b in enumerate(follow) if inside(b.close)), None)
            span = follow if k is None else follow[: k + 1]
            reclaim = None if k is None else follow[k]
            failed = (
                reclaim is not None
                and k + 1 <= window_bars
                and (reclaim.at + timedelta(seconds=60) - bar.at).total_seconds() <= window_s
            )
            if any(b.ask_volume is None or b.bid_volume is None for b in span):
                delta = None
            else:
                sign = 1.0 if high else -1.0
                delta = sign * sum(b.ask_volume - b.bid_volume for b in span)
            probes.append(Probe(
                ref=ref,
                probe_at=bar.at,
                reclaim_at=None if reclaim is None else reclaim.at,
                bars_to_reclaim=None if k is None else k + 1,
                failed=failed,
                depth_ticks=max(depth(b) for b in span),
                delta=delta,
            ))
        state_inside = inside(bar.close)
    return probes


# ---------------------------------------------------------------- timing


def _minutes(at: time) -> int:
    return at.hour * 60 + at.minute


def bucket(at: datetime, market_hours: MarketHoursSpec) -> str:
    open_, close = market_hours.cash_session
    local = at.astimezone(market_hours.tz)
    now, cash_open, cash_close = _minutes(local.time()), _minutes(open_), _minutes(close)
    if now >= _minutes(SESSION_START) or now < cash_open:
        return "overnight"
    if now < cash_open + 60:
        return "cash_open"
    if now < cash_close - 60:
        return "midday"
    if now < cash_close:
        return "cash_close"
    return "after_close"


def slot(at: datetime, tz) -> int:
    """Half hours since 18:00 on the exchange clock, 0 to 45."""
    local = at.astimezone(tz).replace(tzinfo=None)
    base = datetime.combine(local.date(), SESSION_START)
    if local.time() < SESSION_START:
        base -= timedelta(days=1)
    return int((local - base).total_seconds() // 60) // 30


# ---------------------------------------------------------------- outcomes


def outcomes(
    side: str,
    reclaim_at: datetime,
    series: list[Bar],
    stamps: list[datetime],
    hours: MarketHoursSpec,
    product: str,
) -> Outcome:
    t3 = t3_distance(product)
    excursions = {}
    move = None
    for horizon in (15, 60):
        ref_close, window, complete = forward_window(
            series, stamps, reclaim_at, timedelta(minutes=horizon), hours=hours
        )
        if not complete or ref_close is None:
            excursions[horizon] = None
            continue
        excursions[horizon] = favourable_excursion(side, ref_close, window) / t3
        if horizon == 60:
            points = window[-1].close - ref_close
            move = (points if side == "LONG" else -points) / t3
    return Outcome(excursions[15], excursions[60], move)


# ---------------------------------------------------------------- joins


def episode_match(
    episodes: Sequence[Episode],
    *,
    episode_type: str,
    contract: str,
    ref_price: float,
    probe_at: datetime,
    tick: float,
) -> str | None:
    """The nearest matching episode's verdict, or ``None``."""
    matches = [
        ep
        for ep in episodes
        if ep.episode_type == episode_type
        and ep.instrument == contract
        and abs(ep.level_price - ref_price) <= EPISODE_MATCH_TICKS * tick + EPS
        and abs((ep.opened_at - probe_at).total_seconds()) <= EPISODE_MATCH_S
    ]
    if not matches:
        return None
    nearest = min(
        matches,
        key=lambda ep: (abs((ep.opened_at - probe_at).total_seconds()),
                        abs(ep.level_price - ref_price)),
    )
    return nearest.verdict


def liquidity_join(
    findings: Sequence[Finding], *, contract: str, event_at: datetime
) -> Finding | None:
    reach = event_at + timedelta(seconds=JOIN_S)
    joined = [
        f
        for f in findings
        if f.specialist_key == "liquidity"
        and f.instrument.startswith(f"{contract}:")
        and not f.degraded
        and event_at < f.generated_at <= reach
    ]
    return min(joined, key=lambda f: f.generated_at, default=None)


def signal_join(
    signals: Sequence[Signal], *, contract: str, event_at: datetime, fade_side: str
) -> tuple[bool, bool, bool]:
    """Whether any signal, any on the fade side, and any episode emission followed."""
    reach = event_at + timedelta(seconds=JOIN_S)
    joined = [
        s
        for s in signals
        if s.instrument.startswith(f"{contract}:") and event_at <= s.generated_at <= reach
    ]
    return (
        bool(joined),
        any(s.side == fade_side for s in joined),
        any(s.code.startswith("EP") for s in joined),
    )


def absorption_defending(
    absorptions: Sequence[Absorption],
    *,
    contract: str,
    fade_side: str,
    ref_price: float,
    probe_at: datetime,
    reclaim_at: datetime,
    tick: float,
    zone_ticks: float,
) -> bool:
    side = "BUY" if fade_side == "LONG" else "SELL"
    deadline = reclaim_at + timedelta(seconds=60 + CONFIRMATION_DEADLINE_S)
    return any(
        a.instrument == contract
        and a.side == side
        and abs(a.price - ref_price) <= zone_ticks * tick + EPS
        and probe_at <= a.at <= deadline
        for a in absorptions
    )


# ---------------------------------------------------------------- statistics


def clustered_mean(
    values_by_date: Mapping[date, Sequence[float]],
) -> tuple[int, float | None, float | None]:
    """The mean and its CR1 standard error clustered by trading day."""
    values = [v for group in values_by_date.values() for v in group]
    n = len(values)
    if n == 0:
        return 0, None, None
    mean = sum(values) / n
    clusters = [g for g in values_by_date.values() if g]
    if len(clusters) < 2:
        return n, mean, None
    g = len(clusters)
    total = sum(sum(v - mean for v in group) ** 2 for group in clusters)
    return n, mean, math.sqrt(g / (g - 1) * total) / n


def _by_date(events: Sequence[tuple[date, object, float]]) -> dict[date, list[float]]:
    grouped: dict[date, list[float]] = defaultdict(list)
    for day, _, value in events:
        grouped[day].append(value)
    return grouped


def firing_hours(first_events: Sequence[tuple[date, str, float]]) -> dict[str, BucketRow]:
    rows = {}
    for name in BUCKETS:
        n, mean, se = clustered_mean(_by_date([e for e in first_events if e[1] == name]))
        lo = hi = None
        if se is not None:
            lo, hi = mean - Z_99 * se, mean + Z_99 * se
        if n < FIRST_MIN_N:
            verdict = f"in (n<{FIRST_MIN_N})"
        elif hi is not None and hi < 0:
            verdict = "out"
        else:
            verdict = "in"
        rows[name] = BucketRow(n, mean, se, lo, hi, verdict)
    return rows


def _slot_statistic(slots: Sequence[int], values: Sequence[float]) -> float:
    sums: dict[int, list[float]] = defaultdict(list)
    for s, v in zip(slots, values, strict=True):
        sums[s].append(v)
    means = [sum(vs) / len(vs) for vs in sums.values()]
    centre = sum(means) / len(means)
    return sum((m - centre) ** 2 for m in means) / len(means)


def slot_test(
    first_events: Sequence[tuple[date, int, float]], rng
) -> tuple[list[int], float | None, float | None]:
    """Permutation test of slot means, shuffling outcomes within each trading day."""
    counts: dict[int, int] = defaultdict(int)
    for _, s, _ in first_events:
        counts[s] += 1
    tested = sorted(s for s, n in counts.items() if n >= FIRST_MIN_N)
    if len(tested) < 2:
        return tested, None, None
    kept = [e for e in first_events if e[1] in tested]
    slots = [e[1] for e in kept]
    values = [e[2] for e in kept]
    observed = _slot_statistic(slots, values)
    days: dict[date, list[int]] = defaultdict(list)
    for index, event in enumerate(kept):
        days[event[0]].append(index)
    hits = 0
    shuffled = list(values)
    for _ in range(PERMUTATIONS):
        for indices in days.values():
            pool = [values[i] for i in indices]
            rng.shuffle(pool)
            for i, v in zip(indices, pool, strict=True):
                shuffled[i] = v
        if _slot_statistic(slots, shuffled) >= observed - EPS:
            hits += 1
    return tested, observed, (1 + hits) / (1 + PERMUTATIONS)


def gc_reference_choice(first_events: Sequence[tuple[date, str, float]]) -> dict[str, object]:
    """``prior_rth`` against ``pit`` on first-of-session ``exc60_t3``; ``pit`` unless beaten."""
    result: dict[str, object] = {}
    for family in ("prior_rth", "pit"):
        chosen = [e for e in first_events if e[1].startswith(f"{family}_")]
        result[family] = clustered_mean(_by_date(chosen))
    (_, m1, se1), (_, m2, se2) = result["prior_rth"], result["pit"]
    result["pick"] = "pit"
    if None in (m1, m2, se1, se2):
        result["difference"] = result["combined_se"] = None
        return result
    difference, combined = m1 - m2, math.sqrt(se1**2 + se2**2)
    result["difference"], result["combined_se"] = difference, combined
    if abs(difference) > combined:
        result["pick"] = "prior_rth" if m1 > m2 else "pit"
    return result


# ---------------------------------------------------------------- database


def query(sql: str) -> list[dict[str, str]]:
    """Run one ``COPY (SELECT ...)`` through the container and parse its CSV."""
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


def _copy(select: str) -> str:
    return f"COPY ({select}) TO STDOUT WITH CSV HEADER"


def _ts(raw: str) -> datetime:
    at = datetime.fromisoformat(raw)
    return (at if at.tzinfo else at.replace(tzinfo=UTC)).astimezone(UTC)


def _num(raw: str | None) -> float | None:
    return None if raw in (None, "") else float(raw)


def load_bars(product: str, lo: datetime, hi: datetime) -> list[MinuteRow]:
    sql = _copy(
        "SELECT timestamp, instrument, open, high, low, close, volume, bid_volume, ask_volume "
        f"FROM public.minute_bars WHERE instrument LIKE '{product}%' "
        f"AND timestamp >= '{lo.isoformat()}' AND timestamp < '{hi.isoformat()}' "
        "ORDER BY timestamp"
    )
    return [
        MinuteRow(
            at=_ts(r["timestamp"]), instrument=r["instrument"], open=float(r["open"]),
            high=float(r["high"]), low=float(r["low"]), close=float(r["close"]),
            volume=float(r["volume"] or 0), bid_volume=_num(r["bid_volume"]),
            ask_volume=_num(r["ask_volume"]),
        )
        for r in query(sql)
    ]


def load_system(since: datetime) -> tuple[list, list, list, list]:
    stamp = since.isoformat()
    episodes = [
        Episode(
            r["episode_type"], r["instrument"], r["side"], float(r["level_price"]), r["verdict"],
            _ts(r["opened_at"]), tuple(step[0] for step in json.loads(r["transitions"] or "[]")),
        )
        for r in query(_copy(
            "SELECT episode_type, instrument, side, level_price, verdict, opened_at, "
            "transitions::text AS transitions FROM public.pattern_episodes "
            "WHERE episode_type IN ('STOP_RUN_RECLAIM', 'BREAK_ACCEPT') "
            f"AND opened_at >= '{stamp}'"
        ))
    ]
    signals = [
        Signal(r["instrument"], r["signal_type"], r["signal_code"] or "", _ts(r["generated_at"]))
        for r in query(_copy(
            "SELECT instrument, signal_type, signal_code, generated_at "
            f"FROM booksmart_data.signals WHERE generated_at >= '{stamp}'"
        ))
    ]
    findings = [
        Finding(r["specialist_key"], r["instrument"], r["state"] or "", r["bias"] or "",
                r["degraded"] in ("t", "true", "True"), _ts(r["generated_at"]))
        for r in query(_copy(
            "SELECT specialist_key, instrument, state, bias, degraded, generated_at "
            "FROM booksmart_data.staging_specialist_findings "
            f"WHERE specialist_key = 'liquidity' AND generated_at >= '{stamp}'"
        ))
    ]
    absorptions = [
        Absorption(r["instrument"], _ts(r["timestamp"]), float(r["price_level"]),
                   r["absorbing_side"])
        for r in query(_copy(
            "SELECT instrument, timestamp, price_level, absorbing_side "
            f"FROM public.absorption_events WHERE timestamp >= '{stamp}'"
        ))
    ]
    return episodes, signals, findings, absorptions


# ---------------------------------------------------------------- the census


@dataclass
class Record:
    product: str
    day: date
    contract: str
    level: str
    level_ticks: float
    probe: Probe
    first: bool = False
    bucket: str | None = None
    slot: int | None = None
    outcome: Outcome | None = None
    system: dict[str, object] = field(default_factory=dict)

    @property
    def gate_event(self) -> bool:
        return self.level == "gate" and self.probe.failed


@dataclass
class DayInfo:
    day: date
    contract: str
    rth_bars: int
    rth_expected: int
    overnight_bars: int
    refs: dict[str, Ref | None]

    @property
    def short(self) -> bool | None:
        if not self.rth_expected:
            return None
        return self.rth_bars / self.rth_expected < COVERAGE_MIN


@dataclass
class ProductCensus:
    product: str
    days: list[DayInfo]
    records: list[Record]


def _levels(product: str) -> list[tuple[str, float]]:
    return [
        ("one_tick", 1.0),
        ("gate", GATE_TICKS[product]),
        ("double_gate", 2 * GATE_TICKS[product]),
        ("break_band", float(BREAK_BAND_TICKS[product])),
    ]


def run_product(product: str, rows: list[MinuteRow], until: date, system) -> ProductCensus:
    spec = get_product(product)
    hours, tick = spec.market_hours, spec.tick_size
    rows_by_day = group_by_day(rows)
    series: dict[str, list[Bar]] = defaultdict(list)
    for row in sorted(rows, key=lambda r: r.at):
        series[row.instrument].append(row.bar())
    stamps = {inst: [b.at for b in bars] for inst, bars in series.items()}
    days, records = [], []
    ordered = sorted(d for d in rows_by_day if START[product] <= d <= until)
    for day in ordered:
        contract = contract_for(rows_by_day[day])
        start, end = day_bounds(day)
        own = [r for r in rows_by_day[day] if r.instrument == contract]
        refs = references(day, contract, rows_by_day, hours, pit=product == "GC")
        cash = (_et(day, CASH_OPEN), _et(day, CASH_CLOSE))
        days.append(DayInfo(
            day, contract, len(in_window(own, *cash)), expected_minutes(hours, *cash),
            len(in_window(own, start, cash[0])), refs,
        ))
        lead = next(
            (held[-1:] for d in sorted((d for d in rows_by_day if d < day), reverse=True)
             if (held := [r for r in rows_by_day[d] if r.instrument == contract])),
            [],
        )
        walk = lead + in_window(own, start, end)
        for ref in (r for r in refs.values() if r is not None):
            for label, ticks in _levels(product):
                for probe in probe_events(
                    walk, ref, tick=tick, penetration_ticks=ticks,
                    window_bars=RECLAIM_WINDOW_BARS, window_s=RECLAIM_WINDOW_S,
                    scan_bars=SCAN_BARS,
                ):
                    records.append(Record(product, day, contract, label, ticks, probe))
    seen = set()
    for rec in records:
        if not rec.probe.failed:
            continue
        key = (rec.level, rec.day, rec.probe.ref.name)
        rec.first = key not in seen
        seen.add(key)
        rec.bucket = bucket(rec.probe.reclaim_at, hours)
        rec.slot = slot(rec.probe.reclaim_at, hours.tz)
        if rec.level == "gate":
            rec.outcome = outcomes(rec.probe.fade_side, rec.probe.reclaim_at,
                                   series[rec.contract], stamps[rec.contract], hours, product)
            if rec.probe.event_at >= _era():
                rec.system = system_fields(rec, tick, system)
    return ProductCensus(product, days, records)


def _era() -> datetime:
    return datetime.combine(SYSTEM_ERA, time(0), tzinfo=UTC)


def system_fields(rec: Record, tick: float, system) -> dict[str, object]:
    episodes, signals, findings, absorptions = system
    probe, contract = rec.probe, rec.contract
    common = {"contract": contract, "ref_price": probe.ref.price, "probe_at": probe.probe_at,
              "tick": tick}
    liq = liquidity_join(findings, contract=contract, event_at=probe.event_at)
    any_, fade, ep = signal_join(signals, contract=contract, event_at=probe.event_at,
                                 fade_side=probe.fade_side)
    opposite = "LONG" if probe.fade_side == "SHORT" else "SHORT"
    return {
        "srr_match": episode_match(episodes, episode_type="STOP_RUN_RECLAIM", **common),
        "ba_match": episode_match(episodes, episode_type="BREAK_ACCEPT", **common),
        "liq_state": None if liq is None else liq.state,
        "liq_bias": None if liq is None else liq.bias,
        "liq_against": None if liq is None else liq.bias == opposite,
        "signal_any": any_,
        "signal_fade": fade,
        "signal_ep": ep,
        "absorption_defending": absorption_defending(
            absorptions, contract=contract, fade_side=probe.fade_side,
            ref_price=probe.ref.price, probe_at=probe.probe_at, reclaim_at=probe.reclaim_at,
            tick=tick, zone_ticks=ZONE_TICKS[rec.product],
        ),
    }


def stored_episode_shares(episodes: Sequence[Episode], product: str | None) -> dict[str, int]:
    chosen = [
        ep for ep in episodes
        if ep.episode_type == "STOP_RUN_RECLAIM" and ep.opened_at >= _era()
        and (product is None or ep.instrument.startswith(product))
    ]
    reclaimed = [ep for ep in chosen if "RECLAIMED" in ep.states]
    promoted = [ep for ep in reclaimed if ep.verdict == "PROMOTED"]
    return {
        "reclaimed": len(reclaimed),
        "promoted": len(promoted),
        "through_absorption": sum("CONFIRMED_ABSORPTION" in ep.states for ep in promoted),
    }


# ---------------------------------------------------------------- output

CSV_FIELDS = (
    "product", "trading_day", "contract", "reference", "ref_price", "fade_side", "penetration",
    "penetration_ticks", "probe_at", "failed", "reclaim_at", "bars_to_reclaim", "depth_ticks",
    "delta", "bucket", "slot", "first_of_session", "exc15_t3", "exc60_t3", "move60_t3",
    "srr_match", "ba_match", "liq_state", "liq_bias", "liq_against", "signal_any",
    "signal_fade", "signal_ep", "absorption_defending",
)


def _cell(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def csv_row(rec: Record) -> dict[str, str]:
    probe, outcome = rec.probe, rec.outcome or Outcome(None, None, None)
    row = {
        "product": rec.product, "trading_day": rec.day, "contract": rec.contract,
        "reference": probe.ref.name, "ref_price": probe.ref.price,
        "fade_side": probe.fade_side, "penetration": rec.level,
        "penetration_ticks": rec.level_ticks, "probe_at": probe.probe_at,
        "failed": probe.failed, "reclaim_at": probe.reclaim_at,
        "bars_to_reclaim": probe.bars_to_reclaim, "depth_ticks": probe.depth_ticks,
        "delta": probe.delta, "bucket": rec.bucket, "slot": rec.slot,
        "first_of_session": rec.first if probe.failed else None,
        "exc15_t3": outcome.exc15_t3, "exc60_t3": outcome.exc60_t3,
        "move60_t3": outcome.move60_t3, **rec.system,
    }
    return {name: _cell(row.get(name)) for name in CSV_FIELDS}


def _fmt(value: float | None, places: int = 3) -> str:
    return "-" if value is None else f"{value:.{places}f}"


def _share(part: int, whole: int) -> str:
    return "-" if whole == 0 else f"{part / whole:.3f}"


def _table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def _mean(values: Sequence[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _ref_names(census: ProductCensus) -> list[str]:
    return list(census.days[0].refs) if census.days else []


def _events(census: ProductCensus, *, first: bool = False) -> list[Record]:
    return [r for r in census.records if r.gate_event and (r.first or not first)]


def _contract_changes(census: ProductCensus) -> list[tuple[date, str, str]]:
    return [
        (b.day, a.contract, b.contract)
        for a, b in zip(census.days, census.days[1:], strict=False)
        if a.contract != b.contract
    ]


def render_days(census: ProductCensus) -> str:
    short = [d.day.isoformat() for d in census.days if d.short]
    changes = _contract_changes(census)
    out = [f"### {census.product}\n", f"Trading days: {len(census.days)}.\n"]
    out.append("Contract changes: " + (", ".join(f"{d} {a} to {b}" for d, a, b in changes)
                                       or "none") + ".\n")
    out.append(f"Short days (RTH coverage under {COVERAGE_MIN}), n={len(short)}: "
               + (", ".join(short) or "none") + ".\n")
    return "\n".join(out)


def render_references(census: ProductCensus) -> str:
    rows = []
    for name in _ref_names(census):
        missing = [d.day.isoformat() for d in census.days if d.refs.get(name) is None]
        listed = ", ".join(missing) if len(missing) < 10 else "(ten or more)"
        rows.append((name, len(census.days) - len(missing), len(missing), listed or "-"))
    out = f"### {census.product}\n\n" + _table(("reference", "days live", "days None",
                                                 "None days"), rows)
    index = {d.day: i for i, d in enumerate(census.days)}
    around = []
    for day, _, _ in _contract_changes(census):
        i = index[day]
        for info in census.days[max(0, i - 1) : i + 2]:
            none = [n for n, r in info.refs.items() if r is None]
            around.append((info.day, info.contract, ", ".join(none) or "-"))
    if around:
        out += "\nAround each contract change:\n\n" + _table(
            ("trading day", "contract", "references None"), around)
    return out


def render_penetration(census: ProductCensus) -> str:
    sessions = len(census.days)
    rows = []
    for name in _ref_names(census):
        for label, _ in _levels(census.product):
            chosen = [r for r in census.records if r.probe.ref.name == name and r.level == label]
            failed = [r for r in chosen if r.probe.failed]
            first = [r for r in failed if r.first]
            rows.append((name, label, len(chosen), len(failed), len(first),
                         _share(len(first), sessions)))
    return f"### {census.product} (sessions={sessions})\n\n" + _table(
        ("reference", "level", "probes", "failed", "first failed", "first per session"), rows)


RECLAIM_BINS = (("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4 to 5", 4, 5), ("6 to 10", 6, 10),
                ("11 to 30", 11, 30))


def render_reclaim(census: ProductCensus) -> str:
    gate = [r.probe for r in census.records if r.level == "gate"]
    rows = [(label, sum(p.bars_to_reclaim is not None and lo <= p.bars_to_reclaim <= hi
                        for p in gate)) for label, lo, hi in RECLAIM_BINS]
    rows.append(("none within 30", sum(p.bars_to_reclaim is None for p in gate)))
    wall = sum(p.bars_to_reclaim is not None and p.bars_to_reclaim <= RECLAIM_WINDOW_BARS
               and not p.failed for p in gate)
    return (f"### {census.product} (gate probes n={len(gate)})\n\n"
            + _table(("bars_to_reclaim", "probes"), rows)
            + f"\nWithin {RECLAIM_WINDOW_BARS} bars but past {RECLAIM_WINDOW_S:.0f} s: {wall}.\n")


def _system_events(census: ProductCensus) -> list[Record]:
    return [r for r in _events(census) if r.system]


def render_check2(results: Sequence[ProductCensus]) -> str:
    rows = []
    for census in results:
        sessions = len(census.days)
        first = len(_events(census, first=True))
        era = _system_events(census)
        covered = sum(bool(r.system["srr_match"]) or bool(r.system["signal_fade"]) for r in era)
        per = first / sessions if sessions else None
        share = covered / len(era) if era else None
        decides = census.product == "ES"
        rows.append((
            census.product, f"{first}/{sessions}", _fmt(per),
            ("PASS" if per >= 0.5 else "FAIL") if decides and per is not None else "information",
            f"{covered}/{len(era)}", _fmt(share),
            ("PASS" if share < 0.5 else "FAIL") if decides and share is not None
            else "information",
        ))
    return _table(("product", "first events / sessions", "per session", "bar 0.5",
                   "srr or fade signal / system-era events", "share", "bar under 0.5"), rows)


def render_ships(census: ProductCensus) -> str:
    sessions = len(census.days)
    rows = []
    for name in _ref_names(census):
        n = sum(r.probe.ref.name == name for r in _events(census, first=True))
        per = n / sessions if sessions else None
        rows.append((name, n, sessions, _fmt(per),
                     "ships" if per is not None and per >= 0.1 else "-"))
    return _table(("reference", "first events", "sessions", "per session", "0.1 or more"), rows)


SYSTEM_FLAGS = ("srr_match", "ba_match", "liq_against", "signal_any", "signal_fade",
                "signal_ep", "absorption_defending")


def render_system(census: ProductCensus) -> str:
    era = _system_events(census)
    n = len(era)
    rows = [(flag, sum(bool(r.system[flag]) for r in era), n,
             _share(sum(bool(r.system[flag]) for r in era), n)) for flag in SYSTEM_FLAGS]
    found = sum(r.system["liq_state"] is not None for r in era)
    rows.append(("liquidity finding joined", found, n, _share(found, n)))
    cross: dict[tuple[str, str, str], int] = defaultdict(int)
    for r in era:
        if r.system["liq_state"] is not None:
            cross[(r.probe.fade_side, r.system["liq_state"], r.system["liq_bias"])] += 1
    out = f"### {census.product}\n\n" + _table(("field", "count", "n", "share"), rows)
    if cross:
        out += "\n" + _table(("fade side", "liquidity state", "liquidity bias", "count"),
                             [(*k, v) for k, v in sorted(cross.items())])
    return out


def render_b_or_a(results: Sequence[ProductCensus], episodes: Sequence[Episode]) -> str:
    rows = []
    groups = [(c.product, [c]) for c in results] + [("pooled", list(results))]
    for name, members in groups:
        era = [r for c in members for r in _system_events(c)]
        defended = sum(bool(r.system["absorption_defending"]) for r in era)
        stored = stored_episode_shares(episodes, None if name == "pooled" else name)
        census_share = defended / len(era) if era else None
        promoted = (stored["promoted"] / stored["reclaimed"]) if stored["reclaimed"] else None
        answer = "-"
        if name in ("ES", "pooled"):
            answer = ("no reading" if census_share is None or promoted is None
                      else "B" if census_share >= promoted else "A")
        rows.append((
            name, f"{defended}/{len(era)}", _fmt(census_share),
            f"{stored['promoted']}/{stored['reclaimed']}", _fmt(promoted),
            f"{stored['through_absorption']}/{stored['reclaimed']}",
            _share(stored["through_absorption"], stored["reclaimed"]), answer,
        ))
    return _table(("product", "defending absorption / events", "census share",
                   "stored promoted / reclaimed", "promoted share",
                   "through absorption / reclaimed", "absorption share", "rule"), rows)


def render_excursion(census: ProductCensus) -> str:
    rows = []
    for name in _ref_names(census):
        for scope, first in (("first", True), ("all", False)):
            chosen = [r for r in _events(census, first=first) if r.probe.ref.name == name]
            e15 = [r.outcome.exc15_t3 for r in chosen if r.outcome.exc15_t3 is not None]
            e60 = [r.outcome.exc60_t3 for r in chosen if r.outcome.exc60_t3 is not None]
            rows.append((name, scope, len(e15), _fmt(_mean(e15)), len(e60), _fmt(_mean(e60))))
    return f"### {census.product}\n\n" + _table(
        ("reference", "events", "exc15 n", "exc15 mean", "exc60 n", "exc60 mean"), rows)


def _gc_inputs(census: ProductCensus) -> list[tuple[date, str, float]]:
    return [(r.day, r.probe.ref.name, r.outcome.exc60_t3) for r in _events(census, first=True)
            if r.outcome.exc60_t3 is not None]


def render_gc_choice(census: ProductCensus) -> str:
    choice = gc_reference_choice(_gc_inputs(census))
    rows = [(family, choice[family][0], _fmt(choice[family][1]), _fmt(choice[family][2]))
            for family in ("prior_rth", "pit")]
    return (_table(("window", "n", "mean exc60_t3", "clustered se"), rows)
            + f"\nDifference {_fmt(choice['difference'])}, combined SE "
            f"{_fmt(choice['combined_se'])}. Pick: `{choice['pick']}`.\n")


def _move_events(census: ProductCensus) -> list[Record]:
    return [r for r in _events(census, first=True) if r.outcome.move60_t3 is not None]


def render_firing(census: ProductCensus) -> str:
    moves = _move_events(census)
    table = firing_hours([(r.day, r.bucket, r.outcome.move60_t3) for r in moves])
    rows = [(name, row.n, _fmt(row.mean), _fmt(row.se), _fmt(row.lo), _fmt(row.hi),
             row.verdict) for name, row in table.items()]
    out = f"### {census.product}\n\n" + _table(
        ("bucket", "n", "mean move60_t3", "clustered se", "lo", "hi", "verdict"), rows)
    by_weekday: dict[int, list[float]] = defaultdict(list)
    by_week: dict[tuple[int, int], list[float]] = defaultdict(list)
    for r in moves:
        by_weekday[r.day.weekday()].append(r.outcome.move60_t3)
        by_week[r.day.isocalendar()[:2]].append(r.outcome.move60_t3)
    names = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
    out += "\nDay of the week (information):\n\n" + _table(
        ("day", "n", "mean"),
        [(names[k], len(v), _fmt(_mean(v))) for k, v in sorted(by_weekday.items())])
    out += "\nISO week (information):\n\n" + _table(
        ("week", "n", "mean", "share positive"),
        [(f"{y}-W{w:02d}", len(v), _fmt(_mean(v)), _share(sum(x > 0 for x in v), len(v)))
         for (y, w), v in sorted(by_week.items())])
    return out


def render_slots(census: ProductCensus) -> str:
    moves = _move_events(census)
    events = [(r.day, r.slot, r.outcome.move60_t3) for r in moves]
    by_slot: dict[int, list[float]] = defaultdict(list)
    for _, s, v in events:
        by_slot[s].append(v)
    tested, statistic, p = slot_test(events, random.Random(SEED))
    out = f"### {census.product}\n\n" + _table(
        ("slot", "n", "mean move60_t3"),
        [(s, len(by_slot[s]), _fmt(_mean(by_slot[s]))) for s in range(46)])
    out += (f"\nTested slots (n >= {FIRST_MIN_N}): {tested or 'none'}. Statistic "
            f"{_fmt(statistic, 5)}, p {_fmt(p, 4)}.\n")
    if p is not None and p < 0.05:
        out += "\n" + _table(
            ("slot", "n", "mean", "reading"),
            [(s, len(by_slot[s]), _fmt(_mean(by_slot[s])), "candidate, needs its own holdout")
             for s in tested])
    return out


def render_author(results: Sequence[ProductCensus], path: str) -> str:
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_product = {c.product: c for c in results}
    out = []
    for row in rows:
        census = by_product.get(row["product"])
        if census is None:
            continue
        day = date.fromisoformat(row["date"])
        tick = get_product(census.product).tick_size
        hits = [r for r in _events(census) if r.day == day
                and r.probe.ref.name == row["reference"] and r.probe.fade_side == row["side"]]
        info = next((d for d in census.days if d.day == day), None)
        ours = None if info is None else info.refs.get(row["reference"])
        author_price = _num(row.get("price"))
        diff = None
        if ours is not None and author_price is not None:
            diff = (ours.price - author_price) / tick
        out.append((row["date"], row["product"], row["reference"], row["side"],
                    row.get("price") or "-", len(hits),
                    "-" if ours is None else ours.price, _fmt(diff, 1)))
    return _table(("date", "product", "reference", "side", "author price",
                   "census failed probes", "our price", "difference ticks"), out)


def render_appendix(census: ProductCensus) -> str:
    rows = [(d.day, d.contract, d.rth_bars, d.overnight_bars,
             "-" if d.short is None else ("short" if d.short else "")) for d in census.days]
    return f"### {census.product}\n\n" + _table(
        ("trading day", "contract", "RTH bars", "overnight bars", "short"), rows)


def render(results: Sequence[ProductCensus], episodes: Sequence[Episode], run: dict,
           author: str | None) -> str:
    each = {
        "Days": render_days, "References": render_references,
        "Penetration counts": render_penetration, "Reclaim window": render_reclaim,
    }
    out = ["# BOOK-1 failed-auction census\n", "## 1. Run\n"]
    out.append(_table(("item", "value"), list(run.items())))
    number = 2
    for title, fn in each.items():
        out.append(f"## {number}. {title}\n")
        out += [fn(c) for c in results]
        number += 1
    out.append("## 6. Check 2\n\nES decides; GC and NQ are information.\n")
    out.append(render_check2(results))
    es = next((c for c in results if c.product == "ES"), None)
    out.append("## 7. Which references ship (ES)\n")
    out.append(render_ships(es) if es else "ES not in this run.\n")
    out.append("## 8. The system at each event\n")
    out += [render_system(c) for c in results]
    out.append("## 9. B or A\n")
    out.append(render_b_or_a(results, episodes))
    out.append("## 10. Excursion\n")
    out += [render_excursion(c) for c in results]
    gc = next((c for c in results if c.product == "GC"), None)
    out.append("## 11. GC's reference window\n")
    out.append(render_gc_choice(gc) if gc else "GC not in this run.\n")
    out.append("## 12. Firing hours\n")
    out += [render_firing(c) for c in results]
    out.append("## 13. Slots\n")
    out += [render_slots(c) for c in results]
    if author:
        out.append("## 14. Author fidelity\n")
        out.append(render_author(results, author))
    out.append("## Appendix: every trading day\n")
    out += [render_appendix(c) for c in results]
    return "\n".join(out)


def _default_until(now: datetime) -> date:
    day = trading_day(now)
    return day if day_bounds(day)[1] < now else day - timedelta(days=1)


def _git_head() -> str:
    result = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=False)
    return result.stdout.strip() or "unknown"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Count failed auctions at session references.")
    parser.add_argument("--out-md", default="tasks/book1-census-results.md")
    parser.add_argument("--out-csv", default="tasks/book1-census-events.csv")
    parser.add_argument("--author", default="tasks/book1-author-events-2026.csv")
    parser.add_argument("--products", default=",".join(PRODUCTS))
    parser.add_argument("--until", type=date.fromisoformat)
    args = parser.parse_args(argv)
    products = [p.strip() for p in args.products.split(",") if p.strip()]

    for product in products:
        if get_product(product).market_hours.cash_session != (CASH_OPEN, CASH_CLOSE):
            print(f"{product}: cash_session differs from {CASH_OPEN}-{CASH_CLOSE} (P34)",
                  file=sys.stderr)
            return 2

    started, wall = datetime.now(UTC), clock.monotonic()
    until = args.until or _default_until(started)
    timeout = query(_copy("SELECT current_setting('statement_timeout') AS t"))[0]["t"]
    system = load_system(_era() - timedelta(days=1))
    results = []
    for product in products:
        lo = _et(START[product] - timedelta(days=14), SESSION_START)
        hi = day_bounds(until)[1] + timedelta(hours=2)
        results.append(run_product(product, load_bars(product, lo, hi), until, system))

    with open(args.out_csv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for census in results:
            writer.writerows(csv_row(r) for r in census.records)

    constants = {name: globals()[name] for name in (
        "START", "SYSTEM_ERA", "GATE_TICKS", "BREAK_BAND_TICKS", "ZONE_TICKS",
        "EPISODE_MATCH_TICKS", "EPISODE_MATCH_S", "JOIN_S", "SCAN_BARS", "PIT_WINDOW",
        "COVERAGE_MIN", "FIRST_MIN_N", "Z_99", "PERMUTATIONS", "SEED", "RECLAIM_WINDOW_BARS",
        "RECLAIM_WINDOW_S", "CONFIRMATION_DEADLINE_S")}
    run = {"commit": _git_head(), "started (UTC)": started.isoformat(timespec="seconds"),
           "ended (UTC)": datetime.now(UTC).isoformat(timespec="seconds"),
           "wall seconds": f"{clock.monotonic() - wall:.0f}", "statement_timeout": timeout}
    for census in results:
        span = f"{census.days[0].day} to {census.days[-1].day}" if census.days else "no days"
        run[f"span {census.product}"] = span
    run |= {name: str(value).replace("|", "/") for name, value in constants.items()}
    author = args.author if os.path.exists(args.author) else None
    page = render(results, system[0], run, author)
    with open(args.out_md, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(page)
    print(f"wrote {args.out_md} and {args.out_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
