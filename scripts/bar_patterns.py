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
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

sys.path.insert(0, "src")

from bias_backtest import Verdict  # noqa: E402

from booksmart.feeds.bars.series import Bar  # noqa: E402
from booksmart.indicators.candles.model import (  # noqa: E402
    CLOSE_HIGH_SHARE,
    CLOSE_LOW_SHARE,
    Candle,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402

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


def detect(candles: Sequence[Candle], i: int, unit: float) -> list[tuple[str, str]]:
    return []


def window_of(epoch: float, mh: MarketHoursSpec) -> str:
    return ""


def build_sessions(
    product: str, bars_by_contract: dict[str, list[Bar]], mh: MarketHoursSpec
) -> list[Session]:
    return []


def session_units(sessions: list[Session], timeframe: str) -> dict[date, float]:
    return {}


def forward_candles(series: list[Placed], i: int, h: int) -> list[Candle] | None:
    return []


def signed_excess(fwd_long: float, baseline: float, side: str) -> float:
    return 0.0


def measure(product: str, sessions: list[Session], timeframe: str) -> Measured:
    return Measured([], {}, 0, 0, {})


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
