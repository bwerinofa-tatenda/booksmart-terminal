"""Score the two trades that follow a stop: the opposite, and the re-entry.

Pure arithmetic over ``Bar``, the same shape as ``signal_capture``, whose
``ladder_score`` runs every race here, so the touch convention is identical by
construction rather than by resemblance.

The one new piece of geometry is the reversal. It is entered at the price the
original stop just paid, so its own stop sits one original risk distance away
on the far side, which for a well-formed row is the original entry itself.
``StopRule`` keeps the two rules as two rules so the page can report both.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from .episode_outcomes import Bar
from .signal_capture import LadderScore
from .signal_outcomes import check_side, risk_points, target_touched

OPPOSITE_SIDE = {"LONG": "SHORT", "SHORT": "LONG"}

TARGET_MULTIPLES = (1.0, 2.0, 3.0)
"""The reversal's ladder, in R, as plain multiples. The shipped
``_target_prices`` floors T1 at the product's minimum distance, and a
hypothetical trade has no reason to inherit a floor that would move its rungs
off the multiples the question is asked in."""

PLACES = 4
"""Decimal places the reversed prices are rounded to. The subtraction that
builds them carries floating error around 1e-12 points, which is a thousand
times finer than any tick here and reads as noise in a printed table."""

NOT_ENTERED = "NOT ENTERED"
STOPPED = "STOP"
UNDECIDED = "UNDECIDED"


class StopRule(str, Enum):
    """Where the opposite trade's stop goes."""

    MIRROR_RISK = "risk mirrored"
    ORIGINAL_ENTRY = "stop at the original entry"


@dataclass(frozen=True)
class Geometry:
    """A trade plan: side, fill, stop, and the ladder in printed order."""

    side: str
    entry: float
    stop: float
    targets: tuple[float, ...]

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop)


def reverse_geometry(
    side: str,
    entry: float,
    stop: float,
    rule: StopRule = StopRule.MIRROR_RISK,
    multiples: Sequence[float] = TARGET_MULTIPLES,
) -> Geometry:
    """The opposite trade, entered at the stop the original just paid.

    Args:
        side: the original signal's side, LONG or SHORT.
        entry, stop: the original printed geometry.
        rule: MIRROR_RISK puts the new stop one original risk distance from the
            new entry, on the side a stop belongs for the reversed direction.
            ORIGINAL_ENTRY puts it on the original entry price. The two agree
            on every row whose stop sits on the correct side of its entry.
        multiples: the ladder, in units of the reversed risk.

    Raises:
        ValueError: on an unknown side or a stop sitting on the entry.
    """
    check_side(side)
    risk = risk_points(entry, stop)
    reversed_side = OPPOSITE_SIDE[side]
    reversed_entry = round(stop, PLACES)
    if rule is StopRule.ORIGINAL_ENTRY:
        reversed_stop = round(entry, PLACES)
    elif reversed_side == "SHORT":
        reversed_stop = round(stop + risk, PLACES)
    else:
        reversed_stop = round(stop - risk, PLACES)
    reversed_risk = abs(reversed_entry - reversed_stop)
    sign = 1.0 if reversed_side == "LONG" else -1.0
    return Geometry(
        side=reversed_side,
        entry=reversed_entry,
        stop=reversed_stop,
        targets=tuple(
            round(reversed_entry + sign * m * reversed_risk, PLACES)
            for m in multiples
        ),
    )


def first_return(side: str, entry: float, bars: Sequence[Bar]) -> Bar | None:
    """The first bar trading back through ``entry`` on the trade's own side.

    A stopped LONG is below its entry, so it comes back when a high reaches the
    entry again; a stopped SHORT mirrors that. This is the same predicate a
    target touch uses, so the boundary belongs to the return.

    Raises:
        ValueError: on an unknown side.
    """
    check_side(side)
    for bar in sorted(bars, key=lambda b: b.at):
        if target_touched(side, bar, entry):
            return bar
    return None


def outcome_label(ladder: LadderScore | None) -> str:
    """The one word the report prints for a hypothetical trade.

    ``None`` is a trade that was never entered, which is counted and never
    scored as a loss. A ladder that reached a rung is named by that rung, a
    ladder the stop won is STOP, and a ladder nothing decided is UNDECIDED.
    """
    if ladder is None:
        return NOT_ENTERED
    if ladder.last_index >= 0:
        return f"T{ladder.last_index + 1}"
    if ladder.r is None:
        return UNDECIDED
    return STOPPED
