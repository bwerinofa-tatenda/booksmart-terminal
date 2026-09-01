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

from datetime import datetime, timedelta

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

# The aggressor's own direction, in the log's vocabulary. A BUY that price did
# not reward is a long-side claim; the mirror for SELL. The map is total over
# `Side`, which has exactly these two members, so it is subscripted rather than
# looked up with a fallback: a third value here would be a corrupt event and
# swallowing it would drop an episode with no row and no complaint.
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
        self.tracked: list[EpisodeCandidate] = []
        self._held_close: float | None = None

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
        """Feed one `FlowAbsorptionEvent`. Opening writes no row.

        A list rather than one candidate at a time, unlike BREAK_ACCEPT. The
        producer runs FLOW_DELTA and LARGE_TRADE_FT as independent timeframe
        machines and neither knows about the other, so two events inside one
        five-minute window is a state the upstream really can produce. Keeping
        only the newer would delete an opened episode with no row, which is the
        hole in the denominator locked decision 3 exists to prevent.

        The candidate carries everything this pattern needs and no parallel
        state is kept beside it: `level_price` is the reference the move is
        measured from, `side` is the sign of that measurement, and the floor
        rides in the priors because it belongs to the event rather than to the
        detector. Two of these six events have different floors.
        """
        self.tracked.append(
            self.open_candidate(
                instrument=self.instrument,
                side=_SIDE_BY_AGGRESSOR[side],
                level_price=reference_price,
                at=at,
                phase=detection_method,
                instant_regime=instant_regime,
                confirmed_regime=confirmed_regime,
                priors={
                    "returns_floor_points": returns_floor_points,
                    "delta_threshold": delta_threshold,
                    "window_seconds": window_seconds,
                    "early_sample_s": self.EARLY_SAMPLE_S,
                    "verdict_deadline_s": self.VERDICT_DEADLINE_S,
                },
            )
        )
        return []

    def on_bar(self, *, closed_at: datetime, close: float) -> list[EpisodeEvent]:
        """Feed one completed minute bar: the heartbeat and both samples.

        The close is held afterwards rather than before, because a sample point
        the bar has gone PAST is judged on the previous close, and that is the
        close still sitting in `_held_close` while this runs.
        """
        resolved: list[EpisodeEvent] = []
        for candidate in list(self.tracked):
            early_at = self._point(candidate, self.EARLY_SAMPLE_S)
            sampled = self._sample(closed_at, close, early_at)
            if sampled is not None and len(candidate.transitions) == 1:
                moved = self._directional(candidate, sampled)
                phase = "EARLY_WITH" if moved > 0 else "EARLY_AGAINST"
                candidate.observed["early_returns_points"] = moved
                self.advance(candidate, phase, at=early_at)
            deadline = self._point(candidate, self.VERDICT_DEADLINE_S)
            sampled = self._sample(closed_at, close, deadline)
            if sampled is not None:
                candidate.observed["returns_points"] = self._directional(
                    candidate, sampled
                )
                resolved.append(
                    self._close(candidate, self._verdict(candidate, sampled), at=deadline)
                )
        self._held_close = close
        return resolved

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight.

        INVALIDATED because a roll retires the tape the move was being measured
        against, so the episode cannot be judged on its merits any more. The
        stamp is clamped forward for the reason BREAK_ACCEPT's is: a drain can
        land behind a transition already recorded and `resolve` rejects a
        backwards stamp, which would destroy the row rather than close it.

        The held close goes with it. Prices on the new contract are not
        comparable to the old one's, so a close left behind here would be used
        to judge the first candidate opened after the roll.
        """
        resolved = [
            self._close(
                candidate,
                EpisodeVerdict.INVALIDATED,
                at=max(at, candidate.last_transition_at),
            )
            for candidate in list(self.tracked)
        ]
        if new_instrument is not None:
            self.instrument = new_instrument
        self._held_close = None
        return resolved

    def _point(self, candidate: EpisodeCandidate, offset_s: float) -> datetime:
        return candidate.opened_at + timedelta(seconds=offset_s)

    def _sample(
        self, closed_at: datetime, close: float, point: datetime
    ) -> float | None:
        """The last minute close at or before `point`, or None if which close
        that is cannot be known yet.

        A bar closing BEFORE the point settles nothing: a later bar may still
        close at or before it. A bar closing exactly ON it is that close. A bar
        closing past it proves the previous one was the last, which is why the
        held close is the answer and why it has not been overwritten yet.
        """
        if closed_at < point:
            return None
        if closed_at == point:
            return close
        return self._held_close

    def _directional(self, candidate: EpisodeCandidate, close: float) -> float:
        """Signed against the AGGRESSOR: positive means price paid him."""
        sign = 1.0 if candidate.side == "LONG" else -1.0
        return (close - candidate.level_price) * sign

    def _verdict(self, candidate: EpisodeCandidate, close: float) -> EpisodeVerdict:
        """The event's own floor decides, in both directions.

        PROMOTED is the absorption confirmed: flow that was not rewarded went on
        to be paid back on the other side. INVALIDATED is the aggressor getting
        paid after all, which means the flow was early rather than absorbed.
        Neither reaching the floor is EXPIRED, and that is the common case: 239
        of the 302 stored events land there.
        """
        moved = self._directional(candidate, close)
        floor = float(candidate.priors["returns_floor_points"])
        if moved <= -floor:
            return EpisodeVerdict.PROMOTED
        if moved >= floor:
            return EpisodeVerdict.INVALIDATED
        return EpisodeVerdict.EXPIRED

    def _close(
        self, candidate: EpisodeCandidate, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve FIRST, then stop tracking, for the reason `_close` in
        STOP_RUN_RECLAIM spells out: the candidate is the only handle on an
        episode that has not produced its row yet, so dropping it before a
        `resolve` that can raise loses the row for good."""
        event = self.resolve(candidate, verdict, at=at)
        self.tracked.remove(candidate)
        return event
