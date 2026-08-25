"""FLOW_ABSORPTION: one-sided flow that price did not reward (ABS.4, DE-3).

The producer in `indicators/absorption/flow_absorption.py` already publishes the
event this consumes, and it is worth being precise about what that event does
and does not say, because the two questions are easy to collapse.
`FlowAbsorptionDetector` fires when the directional return over its own trailing
`window_seconds` sits below the floor: every row it writes satisfies that by
construction, so the column cannot be re-read to ask what happened next. It is a
BACKWARD measure, taken at the moment of detection.

This episode asks the FORWARD question, which is the only one a prior can be
fitted from: over the five minutes AFTER the event, did price go on to move
against the aggressor, which is what absorption means, or did the aggressor
eventually get paid, which means the flow was simply early.

**The reference is the last print, not a bar close.** It arrives as an argument
because the runner is what holds it. Measured against the six-episode fixture,
the close of the bar containing the event is out by 31.25 points on one of them,
whose own `returns_floor_points` is 30, so the substitution alone would move an
episode a full verdict. A bar close is also not what the pattern is about: the
event is a claim about the price the aggression was paying, and that is a print.

**Both samples are read off minute closes, and the detector holds no clock.**
Locked decision 8 allows two horizons and no others, so this takes one early
sample at 60 s and the verdict at 300 s. Each is judged on the last minute close
at or before the point, which the detector learns only when a later bar arrives;
the row is then stamped AT the point rather than at the arriving bar, so no
duration in the log is a function of feed cadence.

**A flat move counts as AGAINST the aggressor.** The design gives two early
phases and no third, so zero falls on one side of the line. It falls on AGAINST
because the event is itself the claim that flow went unrewarded, and a move of
exactly nothing is the aggressor still not being rewarded.
"""

from __future__ import annotations

from datetime import datetime

from ..base import EpisodeDetector
from ..events import EpisodeEvent

# The aggressor's own direction, in the log's vocabulary. A BUY that price did
# not reward is a long-side claim; the mirror for SELL.
_SIDE_BY_AGGRESSOR = {"BUY": "LONG", "SELL": "SHORT"}


class FlowAbsorptionEpisodeDetector(EpisodeDetector):
    """Track flow-absorption events and judge each against the tape that
    followed it.

    Named for the episode rather than the pattern, because
    `indicators.absorption.flow_absorption.FlowAbsorptionDetector` is the
    producer this consumes and the runner holds a reference to neither by
    accident.
    """

    episode_type = "FLOW_ABSORPTION"

    EARLY_SAMPLE_S = 60.0
    VERDICT_DEADLINE_S = 300.0

    def __init__(self, *, instrument: str) -> None:
        self.instrument = instrument

    def on_flow_absorption(
        self,
        *,
        at: datetime,
        detection_method: str,
        side: str,
        reference_price: float,
        window_seconds: int,
        delta_threshold: int,
        returns_floor_points: float,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one `FlowAbsorptionEvent`. Opening writes no row."""
        return []

    def on_bar(self, *, closed_at: datetime, close: float) -> list[EpisodeEvent]:
        """Feed one completed minute bar: the heartbeat and both samples."""
        return []

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight."""
        return []
