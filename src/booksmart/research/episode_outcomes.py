"""Score a resolved episode against a T3-scale target (P5, workspace plan 5.5).

This is a measurement instrument, not a live component. Nothing under
``main.py`` imports it; ``scripts/score_episode_outcomes.py`` drives it over
``public.pattern_episodes`` and the result is a table recorded in a document.

It lives here rather than under ``episodes`` because the episode package is the
live detection layer and is guarded by AST against importing ``signals``, which
this module must do to read the shipped target ladder. See ``research``'s own
docstring: the guard was right and the file was in the wrong package.

Three definitions are worth reading before the code, because each one is a
decision that could reasonably have gone the other way:

**T3-scale is three times the shipped minimum-T1 distance, and that is a
yardstick defined here rather than a distance the live ladder produces.** An
episode has no stop, so it has no R, so none of the shipped targets can be
computed for one. Using ``3 * min_t1_ticks * tick`` as a fixed per-product bar
is what makes every episode of a product comparable, and it borrows a shipped
constant instead of introducing a new prior.

The earlier wording here said the live ladder's own T3 **is** three of those
floors. It is not, and P5 review finding P5-10 is right about the arithmetic.
``_target_prices`` (``signals/geometry.py``) walks
``max(nR, previous + R)`` from a first rung floored at ``floor``, so with
``R >= floor`` the ladder is ``R, 2R, 3R`` and with ``R <= floor`` it is
``floor, floor + R, floor + 2R``. Those coincide with ``3 * floor`` only at
``R == floor`` exactly. For gold the floor is 3.00 points and a real stop is
usually well inside it, so the shipped T3 for a small-R signal is nearer 3
points than 9.

What that costs, stated plainly: nothing on any **lift**, because episodes and
their controls are measured against the same yardstick. It does mean the
absolute hit rates are taken against a bar that can be more than twice the
shipped T3 of a tight-stop signal, so they understate what the live ladder
would have reached.

**The statistic is maximum favourable excursion, not the close.** A target is
hit on touch. Scoring the close would call a move that reached T3 and retraced
the whole way a miss, which is not what a target ladder means.

**UNSCORABLE is not MISS.** An episode with no forward bars did not fail to
move; nothing is known about it. Pooling the two would drag every hit rate
toward zero by however much of the window sits past the end of the data. The
same applies to an episode whose horizon is only partly stored, which is every
episode resolved inside the last hour.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Sequence

from ..products.base import MarketHoursSpec
from ..signals.construction import LOCKED_PRODUCT_PARAMS
from ..signals.geometry import TARGET_R_MULTIPLES

_UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Bar:
    """One minute of tape, as ``public.minute_bars`` stores it."""

    at: datetime
    high: float
    low: float
    close: float


class OutcomeVerdict(str, Enum):
    HIT = "HIT"
    MISS = "MISS"
    UNSCORABLE = "UNSCORABLE"
    """No forward bars, so the episode has no outcome. Distinct from MISS."""


@dataclass(frozen=True)
class EpisodeScore:
    excursion: float | None
    outcome: OutcomeVerdict


class RaceVerdict(str, Enum):
    """Which of two equidistant bars the tape reached first (D504 item 3)."""

    UP = "UP"
    DOWN = "DOWN"
    NEITHER = "NEITHER"
    AMBIGUOUS = "AMBIGUOUS"
    """Both bars inside one minute. Minute resolution cannot order them."""
    UNSCORABLE = "UNSCORABLE"
    """No forward tape, or none touched with the horizon still open."""


def t3_distance(instrument_or_product: str) -> float:
    """The T3-scale distance in points, for an instrument or a bare product.

    Raises ``KeyError`` on anything unrecognised. Returning a default here
    would score an unknown product against gold's distance and report the
    result as measured, which is the one failure this module cannot have.
    """
    product = _product_of(instrument_or_product)
    params = LOCKED_PRODUCT_PARAMS[product]
    return TARGET_R_MULTIPLES[-1] * params["min_t1_ticks"] * params["tick"]


def _product_of(instrument_or_product: str) -> str:
    """``GCZ6`` to ``GC``; a bare ``GC`` passes through.

    The month and year codes are the trailing two characters, so the product is
    the leading two. Anything else is left alone and fails at the lookup, which
    is where the error belongs.
    """
    symbol = instrument_or_product.split(":", 1)[0].strip().upper()
    if symbol in LOCKED_PRODUCT_PARAMS:
        return symbol
    return symbol[:2]


def favourable_excursion(
    side: str, reference: float, bars: Sequence[Bar]
) -> float | None:
    """How far the move went the episode's way, in points, floored at zero.

    ``None`` when there are no bars. Zero when the move only went the other
    way: the excursion is favourable by definition, and letting it go negative
    would make a mean over it stop meaning "how far it got".
    """
    if side not in ("LONG", "SHORT"):
        raise ValueError(f"side must be LONG or SHORT, got {side!r}")
    if not bars:
        return None
    if side == "LONG":
        return max(0.0, max(bar.high for bar in bars) - reference)
    return max(0.0, reference - min(bar.low for bar in bars))


BAR = timedelta(minutes=1)
"""The tape's bar interval. ``public.minute_bars`` is one row a minute.

Named rather than inferred from the series, because the completeness rule below
counts bars against elapsed time and the series it is handed is exactly the one
suspected of having holes in it.
"""


# budget: moved verbatim from scripts/score_episode_outcomes.py, no new prose.
def _window_complete(window: list[Bar], at: datetime, horizon: timedelta) -> bool:
    """Whether ``window`` really covers the interval ``(at, at + horizon]``.

    Three things have to hold, and the rule this replaces tested none of them.
    It asked whether the LAST stamp of the whole series reached the horizon,
    which is a fact about the end of the data and says nothing about the hour
    in question. On tape with interior holes, and that is the tape the
    published run scored, a window opens, steps over a missing hour and comes
    back with a handful of bars an hour later. ``series[start:end]`` returns
    those bars silently and the episode is scored MISS, which is absent tape
    read as flat tape.

    The three: the bars are consecutive, the first one arrives immediately
    after ``at`` rather than on the far side of a gap, and the window holds as
    many bars as the interval can contain.

    That third clause COUNTS rather than comparing a slack-adjusted stamp, and
    the difference is the whole of P5 review finding P5-1. It used to read
    ``last + BAR >= at + horizon``, whose slack is there because an episode
    resolves BETWEEN stamps: at ``at = T+00:30`` the last bar the window should
    hold is ``T+60``, half a minute short of ``at + horizon``. A control minute
    sits exactly ON a stamp, so at ``s = 0`` that slack is worth a whole bar and
    a window missing its final bar was admitted. Every control minute sits at
    ``s = 0`` and almost no episode does, so the control's rule was one bar
    laxer than the episodes' on every row it was the baseline for. Counting
    agrees at every ``s``.
    """
    if not window:
        return False
    first, last = window[0].at, window[-1].at
    contiguous = last - first == (len(window) - 1) * BAR
    starts_immediately = first - at <= BAR
    expected = int((at + horizon - first) / BAR) + 1
    return contiguous and starts_immediately and len(window) == expected


def _open_minutes_covered(
    window: list[Bar], at: datetime, horizon: timedelta, hours: MarketHoursSpec
) -> bool:
    """Whether ``window`` holds a bar for every open minute in ``(at, at + horizon]``.

    ``_window_complete`` counts wall-clock minutes, so a window crossing a
    scheduled halt reads incomplete (D567). A bar in a closed minute is
    allowed; an interval with no open minute measured nothing and is not.
    """
    held = {bar.at for bar in window}
    minute = at.replace(second=0, microsecond=0) + BAR
    end = at + horizon
    any_open = False
    while minute <= end:
        if hours.is_open(minute):
            if minute not in held:
                return False
            any_open = True
        minute += BAR
    return any_open


def forward_window(
    series: list[Bar],
    stamps: list[datetime],
    at: datetime,
    horizon: timedelta,
    *,
    hours: MarketHoursSpec | None = None,
) -> tuple[float | None, list[Bar], bool]:
    """The reference price, the bars ahead of it, and whether they cover it.

    The reference is the close of the bar containing ``at``. The window is
    strictly after it, so the bar the episode resolved inside cannot be scored
    as its own outcome, and it runs to the horizon inclusive: the interval is
    the half-open ``(at, at + horizon]``, which is the same interval
    ``control_window`` uses.

    With ``hours``, completeness counts the product's open minutes instead
    (``_open_minutes_covered``).
    """
    prior = bisect_right(stamps, at) - 1
    if prior < 0:
        return None, [], False
    start = bisect_right(stamps, at)
    window = series[start : bisect_right(stamps, at + horizon)]
    if hours is None:
        complete = _window_complete(window, at, horizon)
    else:
        complete = _open_minutes_covered(window, at, horizon, hours)
    return series[prior].close, window, complete


def first_touch_race(
    reference: float,
    distance: float,
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> RaceVerdict:
    """Which of ``reference +/- distance`` the tape touched first.

    Args:
        reference: the price the directive was written at.
        distance: half-width of the race, in points. Must be positive.
        bars: the forward horizon, in any order; this reads them by ``at``.
        window_complete: False when the horizon runs past the stored tape.

    Returns:
        UP or DOWN for a decided race, AMBIGUOUS when one minute holds both,
        NEITHER when a complete window touched neither, else UNSCORABLE.

    Raises:
        ValueError: on a non-positive distance, where every row is AMBIGUOUS.
    """
    if distance <= 0:
        raise ValueError(f"distance must be positive, got {distance!r}")
    up, down = reference + distance, reference - distance
    for bar in sorted(bars, key=lambda b: b.at):
        hit_up, hit_down = bar.high >= up, bar.low <= down
        if hit_up and hit_down:
            return RaceVerdict.AMBIGUOUS
        if hit_up:
            return RaceVerdict.UP
        if hit_down:
            return RaceVerdict.DOWN
    # Same asymmetry as ``score_episode``: a touch stands whatever the missing
    # tail holds, an untouched open horizon is not a measurement.
    if not bars or not window_complete:
        return RaceVerdict.UNSCORABLE
    return RaceVerdict.NEITHER


def score_episode(
    instrument: str,
    side: str,
    reference: float,
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> EpisodeScore:
    """Score one episode. Touching T3 is a HIT, so the boundary belongs to HIT.

    ``window_complete`` is False when the forward horizon runs past the end of
    the stored tape, which is true of every episode resolved inside the last
    hour. The asymmetry is deliberate: a HIT stands, because nothing the
    missing tail could contain takes a touch back, but a not-yet-hit episode is
    UNSCORABLE rather than MISS. Calling it a MISS would score the clock rather
    than the market, and it would bias downward exactly the cells the newest
    tape fills.
    """
    t3 = t3_distance(instrument)
    excursion = favourable_excursion(side, reference, bars)
    if excursion is None:
        return EpisodeScore(None, OutcomeVerdict.UNSCORABLE)
    if excursion >= t3:
        return EpisodeScore(excursion, OutcomeVerdict.HIT)
    if not window_complete:
        return EpisodeScore(excursion, OutcomeVerdict.UNSCORABLE)
    return EpisodeScore(excursion, OutcomeVerdict.MISS)


def local_rate(
    samples: Sequence[tuple[datetime, bool]],
    at: datetime,
    window: timedelta,
) -> float | None:
    """The control's hit rate in the minutes around ``at``, or None.

    ``samples`` is one entry per minute of tape, each saying whether a
    hypothetical episode opened there would have reached its target. The mean
    over a neighbourhood of ``at`` is what an episode resolving there had to
    beat.

    The window is why this exists rather than a single rate per product.
    Episodes cluster in time, and so does volatility, so a session-wide
    baseline is dominated by whatever the quiet hours did. Measured on the
    first 104 episodes: 18 of the 19 gold short episodes sat inside the one
    two-hour fall of the session, and against the session baseline that bucket
    reads +37 points of lift. That number is the move, not the detector.

    Returns ``None`` on an empty neighbourhood. Zero would assert the market
    could not travel there, which is a measurement; the absence of control
    minutes is not one, and an episode with no control must not be scored.
    """
    inside = [hit for at_, hit in samples if abs(at_ - at) <= window]
    if not inside:
        return None
    return sum(inside) / len(inside)


def local_span(
    samples: Sequence[tuple[datetime, bool]],
    at: datetime,
    window: timedelta,
) -> tuple[timedelta, timedelta] | None:
    """How far the neighbourhood behind ``local_rate`` actually reached.

    Offsets from ``at``, earliest first, so a full neighbourhood is
    ``(-window, +window)`` and one that ran out of tape on the forward side is
    ``(-window, 0)``. None on an empty neighbourhood, on the same terms and for
    the same reason as ``local_rate``.

    P5 review finding P5-4. F4 closed the artificial form of the one-sided
    neighbourhood by padding the minutes sampled. The real bound is that a
    control minute survives only if its own forward window is complete, so the
    last usable one sits about a horizon before the tape ends and no amount of
    padding reaches past it. An episode resolving in that last hour is scored
    against minutes drawn entirely from before it, at half the intended width,
    and ``local_rate`` returns a number that looks like any other.

    Offsets rather than one width because the two cost the same and answer
    different questions: the width says how much was lost, the signs say which
    side lost it, and which side it is decides the direction of the bias.
    """
    inside = sorted(at_ - at for at_, _ in samples if abs(at_ - at) <= window)
    if not inside:
        return None
    return inside[0], inside[-1]


def cell_key(
    *,
    episode_type: str,
    confirmed_regime: str | None,
    session_bucket: str | None,
    value_position: str | None,
) -> tuple[str, str, str, str]:
    """One cell of 5.5's matrix: type by regime by session by position in value.

    A missing axis maps to UNKNOWN rather than None. ``None`` would collapse
    into whatever the aggregation does with nulls; UNKNOWN stays its own cell
    and can be counted, which is what makes a coverage gap visible instead of
    silently pooled. That defaulting is the whole of what this function is for.

    A plain tuple rather than a dataclass, which is P5 review finding P5-12: the
    frozen ``CellKey`` had one caller and was destructured back into this exact
    tuple on the line after it was built, so the type pinned a wrapper and the
    defaulting above went untested through it.
    """
    return (
        episode_type,
        confirmed_regime or _UNKNOWN,
        session_bucket or _UNKNOWN,
        value_position or _UNKNOWN,
    )
