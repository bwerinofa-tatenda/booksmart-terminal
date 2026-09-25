"""Count failed auctions at named session references, read-only (BOOK-1).

The specification is ``tasks/book1-census-brief.md``, which makes section 6 of
``tasks/book1-screen-2026-09-24.md`` exact. Run from the host: ``docker compose
exec`` is the only route to Postgres, and every statement is a ``SELECT``.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

sys.path.insert(0, "src")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from booksmart.episodes.detectors.stop_run_reclaim import (  # noqa: E402
    StopRunReclaimDetector,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402, F401
from booksmart.research.episode_outcomes import Bar  # noqa: E402
from booksmart.research.signal_capture import Extremes  # noqa: E402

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


def trading_day(at: datetime) -> date:
    raise NotImplementedError


def day_bounds(day: date) -> tuple[datetime, datetime]:
    raise NotImplementedError


def in_window(rows: Sequence[MinuteRow], start: datetime, end: datetime) -> list[MinuteRow]:
    raise NotImplementedError


def group_by_day(rows: Sequence[MinuteRow]) -> dict[date, list[MinuteRow]]:
    raise NotImplementedError


def contract_for(rows: Sequence[MinuteRow]) -> str:
    raise NotImplementedError


def expected_minutes(hours: MarketHoursSpec, start: datetime, end: datetime) -> int:
    raise NotImplementedError


def prior_window_extremes(
    bars: Sequence[Bar], at: datetime, open_: time, close: time
) -> Extremes | None:
    raise NotImplementedError


def references(
    day: date,
    contract: str,
    rows_by_day: Mapping[date, Sequence[MinuteRow]],
    hours: MarketHoursSpec,
    *,
    pit: bool,
) -> dict[str, Ref | None]:
    raise NotImplementedError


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
    raise NotImplementedError


def bucket(at: datetime, market_hours: MarketHoursSpec) -> str:
    raise NotImplementedError


def slot(at: datetime, tz) -> int:
    raise NotImplementedError


def outcomes(
    side: str,
    reclaim_at: datetime,
    series: list[Bar],
    stamps: list[datetime],
    hours: MarketHoursSpec,
    product: str,
) -> Outcome:
    raise NotImplementedError


def episode_match(
    episodes: Sequence[Episode],
    *,
    episode_type: str,
    contract: str,
    ref_price: float,
    probe_at: datetime,
    tick: float,
) -> str | None:
    raise NotImplementedError


def liquidity_join(
    findings: Sequence[Finding], *, contract: str, event_at: datetime
) -> Finding | None:
    raise NotImplementedError


def signal_join(
    signals: Sequence[Signal], *, contract: str, event_at: datetime, fade_side: str
) -> tuple[bool, bool, bool]:
    raise NotImplementedError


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
    raise NotImplementedError


def clustered_mean(
    values_by_date: Mapping[date, Sequence[float]],
) -> tuple[int, float | None, float | None]:
    raise NotImplementedError


def firing_hours(first_events: Sequence[tuple[date, str, float]]) -> dict[str, BucketRow]:
    raise NotImplementedError


def slot_test(
    first_events: Sequence[tuple[date, int, float]], rng
) -> tuple[list[int], float | None, float | None]:
    raise NotImplementedError


def gc_reference_choice(first_events: Sequence[tuple[date, str, float]]) -> dict[str, object]:
    raise NotImplementedError


def query(sql: str) -> list[dict[str, str]]:
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
