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

from bar_patterns import (  # noqa: E402
    CHANCE,
    DISCOVERY_LAST,
    FLOOR,
    HORIZONS,
    PRIMARY,
    SMALL,
    BucketFamily,
    Placed,
    Session,
    forward_candles,
    measure,
    session_units,
    signed_excess,
)
from bias_backtest import half_of  # noqa: E402

from booksmart.indicators.candles.model import (  # noqa: E402
    Candle,
    classify_candle,
    flow_state,
    shape_of,
)

TIMEFRAMES = ("15m", "30m", "1h")
PRIMARY_TF = "30m"
F_CAP = 3.0
CARRY = 0.25
FLOW_COVERAGE_FLOOR = 0.90
FLOW_WITH = "FLOW_WITH"
FLOW_AGAINST = "FLOW_AGAINST"
FLOW_FLAT = "FLOW_FLAT"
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
_IN_CONTROL = {1: "BUYERS_IN_CONTROL", -1: "SELLERS_IN_CONTROL"}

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


def _range(c: Candle) -> float:
    return c.high - c.low


def _push(c: Candle) -> int:
    return (c.close > c.open) - (c.close < c.open)


def follow_through(b1: Candle, b2: Candle) -> float:
    """How far bar 2 closed from bar 1's close, in bar 1's range, signed by bar 1's push."""
    r1 = _range(b1)
    return _push(b1) * (b2.close - b1.close) / r1 if r1 > 0 else 0.0


def capped(f: float) -> float:
    return max(-F_CAP, min(F_CAP, f))


def past_open(b1: Candle, b2: Candle) -> bool:
    """Bar 2 closed beyond bar 1's open, against the push."""
    r1 = _range(b1)
    return r1 > 0 and follow_through(b1, b2) < -abs(b1.close - b1.open) / r1


def coverage(candle: Candle, minutes: dict[int, int]) -> float | None:
    """Share of the candle's volume whose aggressor side is known."""
    if candle.volume <= 0:
        return None
    known = sum(minutes.get(e, 0) for e in range(candle.start_epoch, candle.end_epoch, 60))
    return known / candle.volume


def flow_of(candle: Candle, minutes: dict[int, int]) -> str:
    cover = coverage(candle, minutes)
    if cover is None or cover < FLOW_COVERAGE_FLOOR:
        return FLOW_MISSING
    return flow_state(candle, shape_of(candle))


def strong_push(candle: Candle, unit: float) -> bool:
    state = classify_candle(shape_of(candle))
    return state in _IN_CONTROL.values() and _range(candle) >= FLOOR * unit


def reading_of(b1: Candle, b2: Candle, unit: float, flow1: str, flow2: str) -> str | None:
    """The one of four readings the pair matches, or None."""
    d1 = _push(b1)
    if d1 == 0 or _range(b1) <= 0:
        return None
    f = follow_through(b1, b2)
    strong1 = strong_push(b1, unit)
    answer = (
        past_open(b1, b2)
        and classify_candle(shape_of(b2)) == _IN_CONTROL[-d1]
        and _range(b2) >= FLOOR * unit
    )
    stall = abs(f) < CARRY and _range(b2) <= SMALL * _range(b1)
    if strong1 and flow1 == FLOW_WITH and f >= CARRY:
        return "CONTINUATION"
    if strong1 and stall:
        return "PAUSE"
    if (not strong1 or flow1 == FLOW_AGAINST) and answer and flow2 == FLOW_WITH:
        return "REVERSAL"
    if strong1 and flow1 in (FLOW_WITH, FLOW_FLAT) and answer:
        return "FAILED_PUSH"
    return None


def measure_pairs(
    product: str,
    sessions: list[Session],
    timeframe: str,
    minutes: dict[str, dict[int, int]],
) -> PairSet:
    """Every scored pair of consecutive candles of one product and timeframe."""
    ordered = sorted(sessions, key=lambda s: s.day)
    units = session_units(ordered, timeframe)
    baseline = measure(product, ordered, timeframe).baseline
    split = DISCOVERY_LAST[product]
    series: list[Placed] = []
    offset: dict[date, int] = {}
    for s in ordered:
        offset[s.day] = len(series)
        series += [Placed(c, s.day, s.contract) for c in s.candles.get(timeframe, [])]

    pairs: list[Pair] = []
    doji = no_unit = no_forward = clipped = missing_flow = 0
    for s in ordered:
        candles = s.candles.get(timeframe, [])
        unit = units.get(s.day)
        if unit is None:
            no_unit += len(candles)
            continue
        half = half_of(s.day, split)
        contract_minutes = minutes.get(s.contract, {})
        for k in range(1, len(candles)):
            b1, b2 = candles[k - 1], candles[k]
            if b1.end_epoch != b2.start_epoch:
                continue
            d1 = _push(b1)
            if d1 == 0:
                doji += 1
                continue
            ahead = {h: forward_candles(series, offset[s.day] + k, h) for h in HORIZONS}
            if ahead[PRIMARY] is None:
                no_forward += 1
                continue
            f_raw = follow_through(b1, b2)
            clipped += abs(f_raw) > F_CAP
            flow1, flow2 = flow_of(b1, contract_minutes), flow_of(b2, contract_minutes)
            missing_flow += FLOW_MISSING in (flow1, flow2)
            long_move = (ahead[PRIMARY][-1].close - b2.close) / unit
            raw = {
                h: None if a is None else d1 * (a[-1].close - b2.close) / unit
                for h, a in ahead.items()
            }
            pairs.append(
                Pair(
                    product,
                    timeframe,
                    b2.end_epoch,
                    s.day,
                    half,
                    f_raw,
                    capped(f_raw),
                    past_open(b1, b2),
                    flow1,
                    flow2,
                    reading_of(b1, b2, unit, flow1, flow2),
                    signed_excess(long_move, baseline[half], "LONG" if d1 > 0 else "SHORT"),
                    raw,
                )
            )
    return PairSet(pairs, baseline, doji, no_unit, no_forward, clipped, missing_flow)


def flow_contrast_rows(pairs: list[Pair]) -> list[Row]:
    """The 30m answers past bar 1's open with both flows known, x = 1 for against-then-with."""
    return [
        Row(
            1.0 if p.flow1 == FLOW_AGAINST and p.flow2 == FLOW_WITH else 0.0,
            p.y,
            p.session,
            p.when,
        )
        for p in pairs
        if p.timeframe == PRIMARY_TF and p.past_open and FLOW_MISSING not in (p.flow1, p.flow2)
    ]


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
