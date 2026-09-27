"""The four detectors of the first edge screen (P7 of ``tasks/first-screen-2026-09-25.md``).

Each detector is written for one side and run again on the mirrored session, so both sides are the
same rule (P3). A firing reads no bar at or after its trigger end.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace

from scripts.first_screen_data import MinuteBar
from scripts.first_screen_features import (
    SLOT_MINUTES,
    Features,
    Grid,
    Norms,
    Session,
    candle,
    features_of,
    flow,
    mirror,
    references,
    shape,
    trend_side,
)

F1_K = 3.0
LEVEL_REACH_T3 = 0.25
GIVE_BACK_PARTS = 3
A4_SHAPES = ("BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW")
OTHER = {"LONG": "SHORT", "SHORT": "LONG"}


@dataclass(frozen=True)
class Firing:
    """One trigger; ``target`` is a price level, or None for 2 R."""

    arm: str
    side: str
    trigger_end: int
    stop_level: float
    target: float | None
    key: int


@dataclass(frozen=True)
class ArmParams:
    """One variant's tunable numbers; a Context without one reads the module constants."""

    f1_k: float
    level_reach_t3: float
    give_back_parts: int
    stop_floor_t3: float
    target_r: float


@dataclass(frozen=True)
class Context:
    """Everything a detector may read for one session."""

    session: Session
    features: Features
    norms: Norms
    prior: Session | None
    cash_open: int
    tick: float
    t3: float
    params: ArmParams | None = None


def mirrored(ctx: Context) -> Context:
    session = mirror(ctx.session)
    prior = None if ctx.prior is None else mirror(ctx.prior)
    return replace(ctx, session=session, features=features_of(session), prior=prior)


def _present(bars: Grid, start: int, end: int) -> list[tuple[int, MinuteBar]]:
    """The present bars of minutes ``[start, end)``, clipped to the session."""
    return [(m, bars[m]) for m in range(max(start, 0), min(end, len(bars))) if bars[m] is not None]


def _median(ctx: Context, metric: str, minute: int) -> float | None:
    return ctx.norms.median[metric][minute // SLOT_MINUTES]


def _near_level(ctx: Context, t0: int, low: float, close: float) -> bool:
    """A reference known at ``t0``, below ``close`` and within 0.25 T3 of ``low`` (P7)."""
    reach = LEVEL_REACH_T3 if ctx.params is None else ctx.params.level_reach_t3
    return any(
        level < close and abs(low - level) <= reach * ctx.t3
        for level in references(ctx.session, ctx.prior, t0, ctx.cash_open)
    )


def _f1_origin(bars: Grid, x: int) -> int | None:
    """The minute of the lowest low of ``[x - 240, x - 120]`` when nothing after it goes lower."""
    lows = _present(bars, x - 240, x - 119)
    if not lows:
        return None
    o, origin = min(lows, key=lambda item: (item[1].low, item[0]))
    if any(bar.low < origin.low for _, bar in _present(bars, o + 1, x + 1)):
        return None
    return o


def _sigma(bars: Grid, x: int) -> float | None:
    """The hourly standard deviation of one-minute close changes over ``(x - 240, x]``."""
    changes = [
        bars[m].close - bars[m - 1].close
        for m in range(x - 239, x + 1)
        if bars[m] is not None and bars[m - 1] is not None
    ]
    if len(changes) < 2:
        return None
    return statistics.pstdev(changes) * math.sqrt(60)


def _paid_less(bars: Grid, o: int, x: int) -> bool:
    """The second half of the move bought with more delta per point than the first (P7)."""
    mid = (o + x) // 2
    middle = bars[mid]
    if middle is None:
        return False
    first = sum(bar.delta for _, bar in _present(bars, o + 1, mid + 1))
    second = sum(bar.delta for _, bar in _present(bars, mid + 1, x + 1))
    gained = middle.close - bars[o].low
    rest = bars[x].high - middle.close
    return first > 0 and second > 0 and rest * first < gained * second


def _paused(ctx: Context, minute: int) -> bool:
    """A narrow hour whose delta is small or disagrees with its move, read at ``minute``."""
    if minute >= len(ctx.session.bars):
        return False
    feats = ctx.features
    rng, delta, ret = feats.rng60[minute], feats.d60[minute], feats.r60[minute]
    rng_norm, delta_norm = _median(ctx, "rng60", minute), _median(ctx, "d60", minute)
    if rng is None or delta is None or ret is None or rng_norm is None or delta_norm is None:
        return False
    return rng < rng_norm and (abs(delta) <= delta_norm or delta * ret <= 0)


def _f1_trigger(bars: Grid, x: int) -> int | None:
    """The first 15-minute candle in ``[x + 61, x + 105]`` held by sellers who also hit bids."""
    for s in range((x + 61 + 14) // 15 * 15, x + 106, 15):
        c = candle(bars, s, 15)
        if c is not None and shape(c) == "SELLERS_IN_CONTROL" and flow(c, "SHORT") == "WITH":
            return s
    return None


def _f1(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    k = F1_K if ctx.params is None else ctx.params.f1_k
    for x in range(240, len(bars)):
        top = bars[x]
        if top is None or any(bar.high >= top.high for _, bar in _present(bars, x - 120, x)):
            continue
        o = _f1_origin(bars, x)
        if o is None:
            continue
        sigma = _sigma(bars, x)
        if sigma is None or top.high - bars[o].low < k * sigma:
            continue
        if not _paid_less(bars, o, x) or not _paused(ctx, x + 60):
            continue
        s = _f1_trigger(bars, x)
        if s is None or any(bar.high > top.high for _, bar in _present(bars, x + 1, s + 15)):
            continue
        yield Firing("F1", "SHORT", s + 15, top.high + ctx.tick, bars[o].low, x)


def _f4_starts(ctx: Context, m: int) -> bool:
    d15, r15 = ctx.features.d15[m], ctx.features.r15[m]
    p90 = ctx.norms.p90["d15"][m // SLOT_MINUTES]
    return d15 is not None and r15 is not None and p90 is not None and d15 > p90 and r15 > 0


def _f4_ends(ctx: Context, m: int) -> bool:
    d15, median = ctx.features.d15[m], _median(ctx, "d15", m)
    return d15 is not None and (d15 <= 0 or (median is not None and d15 < median))


def _f4_trigger(bars: Grid, e: int) -> int | None:
    """The first 5-minute candle in ``[e + 15, e + 55]`` whose high is below the one before it."""
    for s in range((e + 15 + 4) // 5 * 5, e + 56, 5):
        now, before = candle(bars, s, 5), candle(bars, s - 5, 5)
        if now is not None and before is not None and now.high < before.high:
            return s
    return None


def _f4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    parts = GIVE_BACK_PARTS if ctx.params is None else ctx.params.give_back_parts
    m = 0
    while m < len(bars):
        if not _f4_starts(ctx, m):
            m += 1
            continue
        b = m
        e = next((n for n in range(b + 1, len(bars)) if _f4_ends(ctx, n)), None)
        if e is None:
            return
        m = e
        s = _f4_trigger(bars, e)
        if s is None or any(_f4_starts(ctx, n) for n in range(e, min(s + 5, len(bars)))):
            continue
        top = max(bar.high for _, bar in _present(bars, b, e))
        move = top - bars[b - 14].open
        stop = max(bar.high for _, bar in _present(bars, b, s + 5))
        yield Firing("F4", "SHORT", s + 5, stop + ctx.tick, top - move / parts, b)


def _a4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    for s in range(0, len(bars), 15):
        c = candle(bars, s, 15)
        if c is None or shape(c) not in A4_SHAPES or flow(c, "LONG") != "AGAINST":
            continue
        if _near_level(ctx, s, c.low, c.close):
            yield Firing("A4", "LONG", s + 15, c.low - ctx.tick, None, s)


def _a5(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    fired: set[int] = set()
    for s in range(5, len(bars), 5):
        now, before = candle(bars, s, 5), candle(bars, s - 5, 5)
        if now is None or before is None:
            continue
        if not (now.delta > 0 and now.close > now.open and before.delta < 0):
            continue
        highs = _present(bars, s - 60, s)
        if not highs:
            continue
        p, _ = max(highs, key=lambda item: item[1].high)
        if not (5 <= s - p <= 30) or p in fired:
            continue
        if trend_side(ctx.features, ctx.norms, p) != "LONG":
            continue
        pullback = sum(bar.delta for _, bar in _present(bars, p + 1, s))
        size = _median(ctx, "d15", s)
        if size is None or pullback >= 0 or abs(pullback) < size:
            continue
        low = min(bar.low for _, bar in _present(bars, p + 1, s + 5))
        if _near_level(ctx, p + 1, low, now.close):
            fired.add(p)
            yield Firing("A5", "LONG", s + 5, low - ctx.tick, None, p)


def _both_sides(core: Callable[[Context], Iterator[Firing]], ctx: Context) -> list[Firing]:
    """``core`` on the session and on its mirror, the mirror's side and levels turned back."""
    firings = list(core(ctx))
    for firing in core(mirrored(ctx)):
        target = None if firing.target is None else -firing.target
        firings.append(
            replace(firing, side=OTHER[firing.side], stop_level=-firing.stop_level, target=target)
        )
    return sorted(firings, key=lambda f: (f.trigger_end, f.side, f.key))


def detect_f1(ctx: Context) -> list[Firing]:
    return _both_sides(_f1, ctx)


def detect_f4(ctx: Context) -> list[Firing]:
    return _both_sides(_f4, ctx)


def detect_a4(ctx: Context) -> list[Firing]:
    return _both_sides(_a4, ctx)


def detect_a5(ctx: Context) -> list[Firing]:
    return _both_sides(_a5, ctx)


DETECTORS = {"F1": detect_f1, "F4": detect_f4, "A4": detect_a4, "A5": detect_a5}
