"""Score one emitted signal against the tape, for the weekly signal review.

Pure arithmetic over ``Bar``. Nothing here reads a database or a clock;
``scripts/score_week_signals.py`` does the I/O and slices the windows.

Two conventions differ from ``episode_outcomes`` and both are deliberate. MFE
and MAE are signed rather than floored at zero, so a negative MAE reports that
the low never reached the entry, which is a fact about the fill that flooring
would erase. And each target races the stop on its own, so one signal can carry
HIT_BEFORE_STOP on T1 and AMBIGUOUS on T2 out of the same minute.

What is shared is the asymmetry ``score_episode`` and ``first_touch_race``
already use: a touch stands whatever the missing tail holds, and an untouched
open horizon is UNSCORABLE rather than a miss.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from .episode_outcomes import Bar, RaceVerdict, first_touch_race

_SIDES = ("LONG", "SHORT")


class TargetVerdict(str, Enum):
    """One target's race against the stop."""

    HIT_BEFORE_STOP = "HIT_BEFORE_STOP"
    STOP_FIRST = "STOP_FIRST"
    AMBIGUOUS = "AMBIGUOUS"
    """One minute holds both, with the target not yet touched."""
    NEITHER = "NEITHER"
    """A complete window that touched neither level."""
    UNSCORABLE = "UNSCORABLE"
    """No forward tape, or nothing touched with the horizon still open."""


@dataclass(frozen=True)
class Excursion:
    """Maximum favourable and adverse excursion in R, signed, or None."""

    mfe_r: float | None
    mae_r: float | None


@dataclass(frozen=True)
class ConstructedScore:
    """One constructed signal: its risk, its three races and its excursions."""

    r_points: float
    targets: tuple[TargetVerdict, ...]
    target_hit_at: tuple[datetime | None, ...]
    stop_hit_at: datetime | None
    excursion: Excursion


@dataclass(frozen=True)
class EmissionScore:
    """One EP emission: the race verdict and the excursions in points."""

    verdict: RaceVerdict
    mfe_points: float | None
    mae_points: float | None


def check_side(side: str) -> None:
    if side not in _SIDES:
        raise ValueError(f"side must be LONG or SHORT, got {side!r}")


def risk_points(entry: float, stop: float) -> float:
    """The R of the printed geometry, in points.

    Raises ``ValueError`` at zero. Everything downstream divides by it, so a
    signal whose stop sits on its entry would print infinite excursions rather
    than being refused.
    """
    risk = abs(entry - stop)
    if risk <= 0:
        raise ValueError(f"R must be positive, got entry {entry!r} stop {stop!r}")
    return risk


def stop_touched(side: str, bar: Bar, stop: float) -> bool:
    """Whether this bar reached the stop. The boundary belongs to the touch."""
    return bar.low <= stop if side == "LONG" else bar.high >= stop


def target_touched(side: str, bar: Bar, target: float) -> bool:
    """Whether this bar reached a level ahead of the trade. Boundary included."""
    return bar.high >= target if side == "LONG" else bar.low <= target


def _first_touch(
    bars: Sequence[Bar], touched: Callable[[Bar], bool]
) -> datetime | None:
    """The stamp of the first bar reaching a level, ignoring every other level.

    Independent of the race on purpose: the verdict says which level came
    first, this says when a level was reached at all, and a target reached
    after the stop is exactly what a live TARGET_HIT following a STOP_HIT is.
    """
    for bar in bars:
        if touched(bar):
            return bar.at
    return None


def _race_target(
    side: str,
    stop: float,
    target: float,
    bars: Sequence[Bar],
    *,
    window_complete: bool,
) -> TargetVerdict:
    """Whether this one target was reached before the stop."""
    for bar in bars:
        hit_target = target_touched(side, bar, target)
        hit_stop = stop_touched(side, bar, stop)
        if hit_target and hit_stop:
            return TargetVerdict.AMBIGUOUS
        if hit_target:
            return TargetVerdict.HIT_BEFORE_STOP
        if hit_stop:
            return TargetVerdict.STOP_FIRST
    if not bars or not window_complete:
        return TargetVerdict.UNSCORABLE
    return TargetVerdict.NEITHER


def excursion_r(
    side: str, entry: float, stop: float, bars: Sequence[Bar]
) -> Excursion:
    """MFE and MAE over ``bars``, in R units.

    Args:
        side: LONG or SHORT.
        entry: the printed fill, which both excursions are measured from.
        stop: the printed stop, which sets R.
        bars: the window to measure. The caller slices it, so this is how the
            driver reports 60, 240 and 1440 minutes from one signal.

    Returns:
        Both figures, or ``Excursion(None, None)`` on an empty window.

    Raises:
        ValueError: on an unknown side or a zero R.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    if not bars:
        return Excursion(None, None)
    high = max(bar.high for bar in bars)
    low = min(bar.low for bar in bars)
    if side == "LONG":
        return Excursion((high - entry) / risk, (entry - low) / risk)
    return Excursion((entry - low) / risk, (high - entry) / risk)


def score_constructed(
    side: str,
    entry: float,
    stop: float,
    targets: Sequence[float],
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> ConstructedScore:
    """Race every target against the stop and measure the excursions.

    Args:
        side: LONG or SHORT.
        entry, stop: the printed geometry, filled with no slippage.
        targets: the target ladder, in the order it was printed.
        bars: the forward window, in any order; this reads them by ``at``.
        window_complete: False when the horizon runs past the stored tape.

    Returns:
        A verdict per target, the plain first-touch stamps, and the excursions.

    Raises:
        ValueError: on an unknown side or a zero R.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    ordered = sorted(bars, key=lambda bar: bar.at)
    verdicts = tuple(
        _race_target(side, stop, target, ordered, window_complete=window_complete)
        for target in targets
    )
    hit_at = tuple(
        _first_touch(ordered, lambda bar, t=target: target_touched(side, bar, t))
        for target in targets
    )
    return ConstructedScore(
        r_points=risk,
        targets=verdicts,
        target_hit_at=hit_at,
        stop_hit_at=_first_touch(ordered, lambda bar: stop_touched(side, bar, stop)),
        excursion=excursion_r(side, entry, stop, ordered),
    )


def score_emission(
    side: str,
    reference: float,
    distance: float,
    bars: Sequence[Bar],
    *,
    window_complete: bool = True,
) -> EmissionScore:
    """Race ``reference +/- distance`` and measure the named side's excursions.

    An EP row has a side and a level and no geometry, so there is no R and the
    excursions stay in points. The caller maps LONG to UP and SHORT to DOWN.

    Args:
        side: LONG or SHORT, the side the emission named.
        reference: the close of the bar containing the emission.
        distance: half-width of the race, in points.
        bars: the forward window.
        window_complete: False when the horizon runs past the stored tape.

    Raises:
        ValueError: on an unknown side, or a non-positive distance.
    """
    check_side(side)
    verdict = first_touch_race(
        reference, distance, bars, window_complete=window_complete
    )
    if not bars:
        return EmissionScore(verdict, None, None)
    high = max(bar.high for bar in bars)
    low = min(bar.low for bar in bars)
    if side == "LONG":
        return EmissionScore(verdict, high - reference, reference - low)
    return EmissionScore(verdict, reference - low, high - reference)
