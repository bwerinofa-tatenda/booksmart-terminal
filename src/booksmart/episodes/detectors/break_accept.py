"""BREAK_ACCEPT: price left the value area and stayed out (Q-VP.1, DE-7).

The pattern is acceptance rather than a poke. Price closes outside one edge of
the settled value area, and the question the episode answers is whether the run
held long enough and traded enough size to count as value migrating, or whether
it came back inside like most of them do.

**The detector owns none of that geometry.** `ValueAreaAcceptanceTracker`
already counts the closes and the volume against the per-product prior, and it
is the one bound to the settled, session-anchored value area (VP.2). Giving this
detector its own copy of the rule would put two answers to one question in the
log, and they would disagree the first time the prior moved. So the tracker
publishes the three moments it already knows about, this consumes them, and the
prior in force rides on the row rather than being re-derived here.

**The level is the edge the run anchored to, not the edge as it stands.** The
value area moves minute by minute, so the price the start and the end of one run
can agree on is the one taken at the first close outside. The tracker holds that
anchor; this records it as `level_price` so the row can be joined back to where
the run actually began.

**The expiry is the dead-tape case and it is stamped at the deadline.** A run
that neither accepts nor rejects has usually gone quiet: the tracker only speaks
when a minute closes, so no news is no trading. The detector holds no clock, so
expiry is noticed on the next event fed to it, and the row is stamped at the
deadline rather than at that event. Stamping the arrival would make every expiry
duration a function of feed cadence, which is the one thing a prior fitted from
these rows must not depend on.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

# Above the value area is value migrating up, which is the long side of the
# continuation; below it is the mirror. The tracker's vocabulary is positional
# and the log's is directional, so the map is stated once here.
_SIDE_BY_EDGE = {"above": "LONG", "below": "SHORT"}


class BreakAcceptDetector(EpisodeDetector):
    """Track one value-area excursion at a time and resolve it.

    One at a time rather than a list, because the tracker holds exactly one run:
    a side flip ends the old run before it starts the new one, so two live
    excursions on one instrument is not a state the upstream can produce.
    """

    episode_type = "BREAK_ACCEPT"

    ACCEPTANCE_DEADLINE_S = 1800.0
    """How long a run gets to resolve itself before it is called dead tape.

    Thirty minutes is a stated guess and rides on every row for DE-7 to fit,
    like the penetration prior in STOP_RUN_RECLAIM. It is deliberately far
    longer than the acceptance prior needs (three to five closes), because what
    it is bounding is not a slow acceptance but a run whose tape stopped
    printing: the tracker speaks per minute closed, so a quiet instrument simply
    goes silent with the run still open.
    """

    def __init__(self, *, instrument: str) -> None:
        self.instrument = instrument
        self.tracked: EpisodeCandidate | None = None

    def on_excursion(
        self,
        *,
        at: datetime,
        kind: str,
        side: str,
        edge_price: float,
        closes: int,
        volume_outside: int,
        min_closes: int,
        min_volume: int,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one `ValueAreaExcursionEvent`: a run starting or failing.

        A START's own pair is deliberately not taken. It is one close and one
        minute of volume by construction, so recording it would report that the
        run reached a bar it has not yet had the time to test.

        A REJECTION's pair is taken, and it is the half of DE-7 that the
        acceptance cannot supply: a sample in which every run cleared the prior
        can only ever argue for raising it. These are how far this run got
        before it died, off the event for the reason the prior is, because the
        tracker owns the acceptance rule.
        """
        resolved = self._expire(at)
        candidate = self.tracked
        if kind == "REJECTED":
            if candidate is not None:
                candidate.observed = {
                    "acceptance_closes": closes,
                    "acceptance_volume": volume_outside,
                }
                resolved.append(self._close(candidate, EpisodeVerdict.INVALIDATED, at=at))
            return resolved
        if kind != "STARTED":
            return resolved
        direction = _SIDE_BY_EDGE.get(side)
        if direction is None:
            return resolved
        if candidate is not None:
            # The tracker ends a run before it starts the next one, so reaching
            # here means an end went missing rather than that two runs are
            # live. Resolving is the conservative reading: the old candidate
            # lands in the denominator, which can never inflate the base rate,
            # and clearing it silently would delete an opened episode with no
            # row at all.
            resolved.append(self._close(candidate, EpisodeVerdict.INVALIDATED, at=at))
        self.tracked = self.open_candidate(
            instrument=self.instrument,
            side=direction,
            level_price=edge_price,
            at=at,
            phase="EXCURSION",
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors={
                "acceptance_min_closes": min_closes,
                "acceptance_min_volume": min_volume,
                "acceptance_deadline_s": self.ACCEPTANCE_DEADLINE_S,
            },
        )
        return resolved

    def on_acceptance(
        self,
        *,
        at: datetime,
        side: str,
        consecutive_closes: int,
        volume_outside: int,
    ) -> list[EpisodeEvent]:
        """Feed one `ValueAreaAcceptanceEvent`. The run met the prior.

        The side has to agree with the run in flight. Both events come from the
        same tracker under the same vocabulary, so a mismatch means they belong
        to different runs, and promoting on it would credit an acceptance above
        the value area to a run that started below it.

        The closes and the volume are what the run actually did, taken off the
        event for the reason the prior is: the tracker owns the acceptance rule
        and a second reader would agree with it until the day it moved. They are
        the observed half of DE-7, so the fit can see how far past the bar an
        acceptance typically sits rather than only that it cleared it.
        """
        resolved = self._expire(at)
        candidate = self.tracked
        if candidate is None or _SIDE_BY_EDGE.get(side) != candidate.side:
            return resolved
        candidate.observed = {
            "acceptance_closes": consecutive_closes,
            "acceptance_volume": volume_outside,
        }
        self.advance(candidate, "ACCEPTED", at=at)
        resolved.append(self._close(candidate, EpisodeVerdict.PROMOTED, at=at))
        return resolved

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        """Feed one completed minute bar. Nothing here judges the close; this is
        the heartbeat that lets a dead run reach its deadline."""
        return self._expire(closed_at)

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight rather than
        dropping it: an opened episode with no row is a hole in the denominator
        (locked decision 3).

        A roll retires the contract whose value area the run was measured
        against, so the run cannot still be judged on its merits. INVALIDATED is
        the conservative reading of that. The stamp is clamped forward because a
        roll can land behind a transition already recorded, and `resolve`
        rejects a backwards stamp.
        """
        candidate = self.tracked
        resolved = (
            []
            if candidate is None
            else [
                self._close(
                    candidate,
                    EpisodeVerdict.INVALIDATED,
                    at=max(at, candidate.last_transition_at),
                )
            ]
        )
        if new_instrument is not None:
            self.instrument = new_instrument
        return resolved

    def _expire(self, at: datetime) -> list[EpisodeEvent]:
        """Resolve a run past its deadline, stamped at the deadline."""
        candidate = self.tracked
        if candidate is None:
            return []
        deadline = self._deadline(candidate)
        if at < deadline:
            return []
        return [self._close(candidate, EpisodeVerdict.EXPIRED, at=deadline)]

    def _close(
        self, candidate: EpisodeCandidate, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve FIRST, then stop tracking, for the reason `_close` in
        STOP_RUN_RECLAIM spells out: the candidate is the only handle on an
        episode that has not produced its row yet, so dropping it before a
        `resolve` that can raise loses the row for good."""
        event = self.resolve(candidate, verdict, at=at)
        self.tracked = None
        return event

    def _deadline(self, candidate: EpisodeCandidate) -> datetime:
        return candidate.opened_at + timedelta(seconds=self.ACCEPTANCE_DEADLINE_S)
