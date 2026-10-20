"""Follow-through of the second candle on the first, on GC, ES and NQ candles.

Reads ``public.minute_bars`` for the front-month contracts of the bar-pattern run, builds the
live indicator's candles with their flow, scores each consecutive pair of one session on how far
bar 2 carried or gave back bar 1's push, reads the move after bar 2 in units of the prior five
sessions' mean candle range net of the drift, and prints a markdown report (or writes it with
``--out``). Writes nothing to the database. Every parameter is fixed in
``tasks/follow-through-plan-2026-10-20.md``.

Run from the host: ``docker compose exec`` is the only route to Postgres here. The sessions,
unit, split and drift come from ``bar_patterns``, the statistics helpers from
``bias_backtest``, both imported.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from datetime import date

sys.path.insert(0, "src")

from bar_patterns import CHANCE, BucketFamily, Session  # noqa: E402

from booksmart.indicators.candles.model import Candle  # noqa: E402

TIMEFRAMES = ("15m", "30m", "1h")
PRIMARY_TF = "30m"
F_CAP = 3.0
CARRY = 0.25
FLOW_COVERAGE_FLOOR = 0.90
FLOW_MISSING = "FLOW_MISSING"
READINGS = ("CONTINUATION", "PAUSE", "REVERSAL", "FAILED_PUSH")
EXPECTED_SIGN = {"CONTINUATION": "+", "PAUSE": "none", "REVERSAL": "-", "FAILED_PUSH": "-"}
F_BINS = (
    ("< -1", -math.inf, -1.0),
    ("-1 to -0.25", -1.0, -0.25),
    ("-0.25 to 0.25", -0.25, 0.25),
    ("0.25 to 1", 0.25, 1.0),
    (">= 1", 1.0, math.inf),
)
TWO_SIDED = 2 * CHANCE

Key = tuple[str, str, str, str]


@dataclass(frozen=True)
class Pair:
    product: str
    timeframe: str
    when: int
    session: date
    half: str
    f_raw: float
    f: float
    past_open: bool
    flow1: str
    flow2: str
    reading: str | None
    y: float
    raw: dict[int, float | None]


@dataclass(frozen=True)
class PairSet:
    pairs: list[Pair]
    baseline: dict[str, float]
    doji: int
    no_unit: int
    no_forward: int
    clipped: int
    missing_flow: int


@dataclass(frozen=True)
class Row:
    x: float
    y: float
    session: date
    when: int


@dataclass(frozen=True)
class Member:
    family: str
    key: Key
    kind: str
    product: str
    rows: list[Row]


@dataclass(frozen=True)
class MemberVerdict:
    tested: bool
    estimate: float | None
    t: float | None
    discovery_estimate: float | None
    discovery_t: float | None
    holdout_estimate: float | None
    holdout_t: float | None
    consistent: bool
    candidate: bool
    direction: int
    passed: bool


@dataclass(frozen=True)
class FamilyVerdict:
    verdicts: dict[Key, MemberVerdict]
    tested: int
    candidates: int
    line: float | None
    expected_candidates: float
    passes: list[Key]


# -- the pair and its scores ----------------------------------------------------


def follow_through(b1: Candle, b2: Candle) -> float:
    return 0.0


def capped(f: float) -> float:
    return 0.0


def past_open(b1: Candle, b2: Candle) -> bool:
    return False


def coverage(candle: Candle, minutes: dict[int, int]) -> float | None:
    return None


def flow_of(candle: Candle, minutes: dict[int, int]) -> str:
    return ""


def strong_push(candle: Candle, unit: float) -> bool:
    return False


def reading_of(b1: Candle, b2: Candle, unit: float, flow1: str, flow2: str) -> str | None:
    return None


def measure_pairs(
    product: str,
    sessions: list[Session],
    timeframe: str,
    minutes: dict[str, dict[int, int]],
) -> PairSet:
    return PairSet([], {}, 0, 0, 0, 0, 0)


def flow_contrast_rows(pairs: list[Pair]) -> list[Row]:
    return []


# -- statistics, families and timing --------------------------------------------


def clustered_slope(
    x: list[float], y: list[float], clusters: list
) -> tuple[float, float | None] | None:
    return None


def slope_contributions(x: list[float], y: list[float]) -> list[float]:
    return []


def judge_family(members: list[Member]) -> FamilyVerdict:
    return FamilyVerdict({}, 0, 0, None, 0.0, [])


def timing_values(member: Member) -> list[float]:
    return []


def timing_buckets(members: list[Member], verdicts: dict) -> BucketFamily:
    return BucketFamily([], 0, None, 0, 0.0, [])


def slot_pass(members: list[Member], verdicts: dict, n_perm: int) -> dict:
    return {}


# -- the study, the report and the door to Postgres -----------------------------


def analyse(*args, **kwargs):
    raise NotImplementedError


def render(*args, **kwargs):
    raise NotImplementedError


def load(*args, **kwargs):
    raise NotImplementedError


def main() -> None:
    raise NotImplementedError


if __name__ == "__main__":
    main()
