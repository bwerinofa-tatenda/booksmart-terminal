"""STOP_RUN_RECLAIM: the level breaks, price closes back through it, and
something defends the reclaim (worked example 5.6).

The pattern is a stop run that failed. A tracked level gives way, the break runs
far enough to have taken the stops behind it, and then price closes back on the
original side and a bid or an offer stands there. The trade is the reclaim, so
the episode's job is to say how often that shape follows through and how often
it does not.

Four rules here came out of the tape rather than out of the pattern's
description, and each one is load-bearing.

**The reclaim is a completed minute bar, not a trade tick.** 5.6 says price
closes back above the level, and read as a tick that reads as a trade back
through it. Measured on the stored tape, every one of the seven candidates
probed had a trade back through its level within 20 ms to 15 s of its first tick
across: price oscillates tick by tick across a level it is testing. A tick rule
would invalidate every candidate almost at once and promote nothing, ever.

**The candidate opens at the BREAK, not at the level.** One candidate per
tracked support per session would be almost entirely expiries and would poison
the base rate exactly as Q-LOAD.1 warns. Opening at the break is also what keeps
"opened implies logged" honest, since a break either reclaims or does not.

**The penetration prior is an entry gate, checked once.** A candidate that never
met the depth bar is not an episode of this pattern and must not appear in the
denominator, so this is not a condition re-tested at the reclaim. It reads the
sweep's own displacement taken abs(), because the stored column is signed and is
occasionally positive for a SELL sweep.

**The confirmation window opens at the break, not at the reclaim.** The
confirming stack often lands seconds before the reclaim bar closes, so requiring
it strictly after the reclaim rejects real ones on an artifact of minute
quantisation. What the window excludes is the pre-break state, which is the
thing that would actually be wrong to count.

The detector holds no clock. Expiry is evaluated on the stamp of the next event
fed to it, which is the SVI-flip doctrine (8.1: event, not clock) applied
mechanically rather than merely respected. It also makes a replay deterministic,
since nothing here can consult the hour the replay happens to run at.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

# A support gives way downward and is reclaimed upward, so the trade is long;
# a resistance is the mirror. The sweep's own side is not consulted: the level's
# role is what decides the direction, and it is what the caller already has.
_SIDE_BY_ROLE = {"support": "LONG", "resistance": "SHORT"}

# Which side has to be doing the defending for a stack to confirm the reclaim.
# A seller absorbing at a reclaimed support is not confirming a long.
_DEFENDING_SIDE = {"LONG": "BUY", "SHORT": "SELL"}


@dataclass
class TrackedBreak:
    """A candidate in flight plus the state this pattern needs and the base
    class deliberately does not have. Phase names belong to the pattern, and so
    do the counters that drive them."""

    candidate: EpisodeCandidate
    zone_width_ticks: int
    bars_left: int
    confirmed: bool = False
    """A flag rather than the confirming stamp, because nothing reads the
    stamp: a confirmation before the reclaim resolves at the reclaim, and one
    after it resolves at itself, so the arrival time is already the resolution
    time in the only case where it differs from the phase log."""
    deadline: datetime | None = None
    """Set when the reclaim lands, so a non-None deadline IS the reclaimed
    state; there is no second flag that could disagree with it."""


class StopRunReclaimDetector(EpisodeDetector):
    """Track breaks of key levels and resolve each one as promoted, invalidated
    or expired.

    Several candidates can be in flight at once. Episodes here last at most
    about eight minutes, but two levels giving way inside that is ordinary, and
    dropping the second would silently bias the base rate toward quiet tape.
    """

    episode_type = "STOP_RUN_RECLAIM"

    PENETRATION_FRACTION = 0.05
    """Of ``near_max_ticks``, which is the per-product proxy for median
    half-hour travel (Q-LIQ.2). GC 5.0 ticks, ES 1.6, NQ 12.5. This is the
    prior DE-2 fits from the episode log, so it ships as a stated guess and
    rides on every row rather than being got right up front."""

    RECLAIM_WINDOW_BARS = 3
    """Completed minute bars, counted from the sweep bar inclusive. The sweep
    bar itself closing back through the level is the classic hammer reclaim, so
    excluding it would drop a real shape."""

    RECLAIM_WINDOW_S = 600.0
    """The same window in wall-clock, and BOTH bounds apply.

    A bar reaches this detector only when the tape printed one, so the bar count
    alone measures minutes that traded rather than minutes that passed. Across a
    session halt a break can still hold three unspent bars an hour later, and
    the row would carry ``reclaim_window_bars: 3`` while having been given sixty
    minutes to reclaim. More wall-clock is strictly more chance to reclaim, so
    that biases the numerator, and it does so hardest at session edges where the
    gaps are.

    Bounding it by synthesising the empty minutes was the obvious wrong fix:
    ``minute_bars`` is sparse and the replay fixture reads it, so inventing bars
    the table does not hold would break the agreement step 3 was built on. This
    is generous against ordinary sparse tape (ten minutes for a three-bar
    window) because its job is to catch the halt, not to tighten the pattern."""

    LEVEL_IDENTITY_BAND_TICKS = 4
    """How far apart two breaks have to be to be two levels rather than one.

    The grid republishes a shelf at a moved bin before removing the old one, so
    an exact price comparison treats one logical level as two, opens two
    candidates, and lets one confirmation promote both. That double-counts the
    numerator, which is the specific failure this log exists to avoid. The band
    is deliberately much tighter than the confirmation band: it answers "is this
    the same shelf", not "is this near the shelf"."""

    CONFIRMATION_DEADLINE_S = 300.0
    VACUUM_LOOKBACK_S = 120.0
    CONFIRMING_MARKERS = frozenset({"DEFENDED_LEVEL", "ABSORPTION"})

    def __init__(self, *, instrument: str, tick_size: float, near_max_ticks: int) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        # One tick is the floor. A product whose near cut is small enough to
        # round this to zero would otherwise admit every break as an episode.
        self.min_penetration_ticks = max(1.0, near_max_ticks * self.PENETRATION_FRACTION)
        self.tracked: list[TrackedBreak] = []
        self.recent_pulls: list[tuple[datetime, float]] = []

    def on_sweep(
        self,
        *,
        at: datetime,
        level_price: float,
        level_role: str,
        zone_width_ticks: int,
        match_band_ticks: float,
        displacement_ticks: float,
        outcome: str,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Open a candidate on a break that ran deep enough to have taken stops."""
        resolved = self._expire(at)
        side = _SIDE_BY_ROLE.get(level_role)
        if (
            outcome != "BROKEN"
            or side is None
            or abs(displacement_ticks) < self.min_penetration_ticks
            or self._already_tracked(level_price, side)
        ):
            return resolved
        candidate = self.open_candidate(
            instrument=self.instrument,
            side=side,
            level_price=level_price,
            at=at,
            phase=self._break_phase(at, level_price),
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors={
                "min_penetration_ticks": self.min_penetration_ticks,
                "reclaim_window_bars": self.RECLAIM_WINDOW_BARS,
                "reclaim_window_s": self.RECLAIM_WINDOW_S,
                "confirmation_deadline_s": self.CONFIRMATION_DEADLINE_S,
                # Both bands ride on the row because they answer different
                # questions and are deliberately unequal. Matching asks "was this
                # break at this level" and wants to be tight; confirming asks "is
                # there defensive size near this level" and can be looser,
                # because resting size sits in a shelf rather than at a point.
                # Recording only the second is what made the asymmetry
                # unmeasurable from the log, so the ruling on it could only be
                # argued rather than revisited on evidence.
                "confirmation_band_ticks": zone_width_ticks,
                "match_band_ticks": match_band_ticks,
                "vacuum_lookback_s": self.VACUUM_LOOKBACK_S,
                "level_identity_band_ticks": self.LEVEL_IDENTITY_BAND_TICKS,
            },
            # How deep the sweep actually ran, beside the bar it had to clear.
            # Without it DE-2 can see that every logged break passed the gate
            # and not where it sat, so no fit can move the gate.
            observed={"penetration_ticks": abs(displacement_ticks)},
        )
        self.tracked.append(
            TrackedBreak(
                candidate=candidate,
                zone_width_ticks=zone_width_ticks,
                bars_left=self.RECLAIM_WINDOW_BARS,
            )
        )
        return resolved

    def on_marker(
        self, *, at: datetime, state: str, price_level: float, side: str
    ) -> list[EpisodeEvent]:
        """Feed one liquidity marker: a pull that may characterise a later
        break, or a stack that may confirm a live reclaim."""
        resolved = self._expire(at)
        if state == "PULL_UNFILLED":
            self._remember_pull(at, price_level)
        if state in self.CONFIRMING_MARKERS:
            resolved.extend(
                self._confirm(
                    at=at,
                    price_level=price_level,
                    side=side,
                    route="CONFIRMED_MARKER",
                )
            )
        return resolved

    def on_absorption(
        self, *, at: datetime, price_level: float, absorbing_side: str
    ) -> list[EpisodeEvent]:
        """5.6 names the confirming absorption and the DEFENDED_LEVEL stack in
        one breath, so both routes confirm. The absorbing side is the defending
        one."""
        resolved = self._expire(at)
        resolved.extend(
            self._confirm(
                at=at,
                price_level=price_level,
                side=absorbing_side,
                route="CONFIRMED_ABSORPTION",
            )
        )
        return resolved

    def on_bar(self, *, closed_at: datetime, close: float) -> list[EpisodeEvent]:
        """Feed one completed minute bar, stamped at the close rather than the
        open. This is the only input that can reclaim or invalidate."""
        resolved = self._expire(closed_at)
        for tracked in list(self.tracked):
            candidate = tracked.candidate
            if tracked.deadline is not None or closed_at <= candidate.opened_at:
                continue
            tracked.bars_left -= 1
            if self._is_reclaim(candidate, close):
                # The transition is clamped and the deadline is NOT, and the
                # split is the point. `_require_forward` measures every later
                # event against `last_transition_at`, which a confirmation
                # delivered early can already have moved past this close, so an
                # unclamped advance raises inside the handler and the episode
                # leaves no row. The deadline is a different quantity: a wall
                # clock window measured from when the reclaim actually
                # happened, so clamping it too would silently lengthen the
                # confirmation window rather than fix an ordering problem.
                self.advance(
                    candidate, "RECLAIMED", at=max(closed_at, candidate.last_transition_at)
                )
                tracked.deadline = closed_at + timedelta(seconds=self.CONFIRMATION_DEADLINE_S)
                if tracked.confirmed:
                    # Clamped for the same reason the advance above is, and it
                    # is the SAME condition that makes it necessary: reaching
                    # here means a route was already recorded, and that is the
                    # only transition the bus can deliver ahead of this close.
                    resolved.append(
                        self._close(
                            tracked,
                            EpisodeVerdict.PROMOTED,
                            at=max(closed_at, candidate.last_transition_at),
                        )
                    )
            elif tracked.bars_left <= 0:
                # And here too, because `confirmed` can be true on this branch:
                # a confirmation that arrived before any reclaim records its
                # route and then the window runs out without one.
                resolved.append(
                    self._close(
                        tracked,
                        EpisodeVerdict.INVALIDATED,
                        at=max(closed_at, candidate.last_transition_at),
                    )
                )
        return resolved

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving everything in flight rather than
        dropping it.

        A roll destroys the level grid these candidates were opened against, so
        none of them can still be judged on its merits, but that is not the same
        as never having opened. Locked decision 3 says every verdict produces a
        row, and clearing ``tracked`` would delete opened episodes with no row at
        all: the same denominator hole ``_close`` was hardened against, reached
        by a different route.

        INVALIDATED is the conservative reading of an abandoned candidate. The
        reclaim did not arrive, so it lands in the denominator and can never
        inflate the base rate the log exists to measure. The stamp is clamped
        forward for the same reason ``_confirm`` clamps: a roll can land behind a
        transition already recorded, and ``resolve`` rejects that.

        ``recent_pulls`` goes with them. They are prices on the retired contract,
        and a stale one would label a break on the new contract as
        ``BROKEN_VACUUM`` off tape from a different instrument.
        """
        resolved = [
            self._close(
                tracked,
                EpisodeVerdict.INVALIDATED,
                at=max(at, tracked.candidate.last_transition_at),
            )
            for tracked in list(self.tracked)
        ]
        self.recent_pulls.clear()
        if new_instrument is not None:
            self.instrument = new_instrument
        return resolved

    def _confirm(
        self, *, at: datetime, price_level: float, side: str, route: str
    ) -> list[EpisodeEvent]:
        """Confirm any tracked break this event defends, recording WHICH route did it.

        ``side`` means two different things depending on the caller and that is
        the whole of M7. ``on_absorption`` passes a genuine defending side, taken
        from who absorbed. ``on_marker`` passes a geometric position label, which
        is decided by whether the marker sits above or below the mid rather than
        by who is defending. The gate is right to accept both, for a reason that
        has nothing to do with who defends: size resting on the far side of a
        reclaimed level is what makes the reclaim hold, however it got there. But
        a row that cannot say which of the two confirmed it cannot be audited,
        so ``route`` is recorded as its own transition and the caller names it.

        The clamp is the same one the resolution below already applies, and it is
        needed for the same reason: ``advance`` runs ``_require_forward`` exactly
        as ``resolve`` does, the bus promises no order, and a marker stamped
        inside the window can arrive after the bar that reclaimed. Recording the
        route at its own stamp would raise, the bus would swallow it, and the
        episode would leave no row at all, which is B1 reached by a new path.
        """
        resolved = []
        for tracked in list(self.tracked):
            candidate = tracked.candidate
            if at < candidate.opened_at or side != _DEFENDING_SIDE[candidate.side]:
                continue
            distance_ticks = abs(price_level - candidate.level_price) / self.tick_size
            if distance_ticks > tracked.zone_width_ticks:
                continue
            if not tracked.confirmed:
                # Once only, on the FIRST confirmation. Two reasons, and the
                # second is a correctness one rather than tidiness. A level is
                # defended repeatedly while a reclaim holds, so 1714 alone takes
                # four confirming markers, and recording each would bury the
                # route that actually did the work in three duplicates of
                # itself. More importantly `advance` moves `last_transition_at`,
                # and `_require_forward` measures every later event against it,
                # so a confirmation recorded at 06:45:51 makes the close of the
                # minute it sits inside arrive BEHIND the clock and raise. That
                # is B1 again, manufactured by the fix for it.
                tracked.confirmed = True
                self.advance(candidate, route, at=max(at, candidate.last_transition_at))
            if tracked.deadline is not None:
                # The bus does not promise order, so a marker stamped inside the
                # window can arrive after the bar that reclaimed. It is a real
                # confirmation and it promotes; what it must not do is stamp the
                # resolution behind the RECLAIMED transition, which `resolve`
                # rejects. The episode resolved when the reclaim completed, so
                # that is the stamp: the same rule the `confirmed` flag already
                # records, that a confirmation before the reclaim resolves at
                # the reclaim.
                resolved.append(
                    self._close(
                        tracked,
                        EpisodeVerdict.PROMOTED,
                        at=max(at, tracked.candidate.last_transition_at),
                    )
                )
        return resolved

    def _expire(self, at: datetime) -> list[EpisodeEvent]:
        """Resolve anything past a deadline, stamped at the DEADLINE rather than
        at the arriving event. The episode ran out when the deadline passed; the
        detector merely notices on the next event. Stamping the arrival would
        make every such duration a function of feed cadence, which is the one
        thing a fitted prior must not depend on.

        There are two deadlines and which one applies is decided by the same
        field that records the reclaim. A reclaimed candidate is waiting for a
        confirmation and EXPIRES without one. An un-reclaimed candidate is
        waiting for the reclaim itself and is INVALIDATED when the wall-clock
        window lapses, which is the same verdict it gets from running out of
        bars, because both mean the reclaim did not come.
        """
        resolved = []
        for tracked in list(self.tracked):
            if tracked.deadline is not None:
                if at >= tracked.deadline:
                    resolved.append(
                        self._close(tracked, EpisodeVerdict.EXPIRED, at=tracked.deadline)
                    )
                continue
            lapsed = tracked.candidate.opened_at + timedelta(seconds=self.RECLAIM_WINDOW_S)
            if at >= lapsed:
                resolved.append(self._close(tracked, EpisodeVerdict.INVALIDATED, at=lapsed))
        return resolved

    def _close(
        self, tracked: TrackedBreak, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve FIRST, then stop tracking. The order is the whole guard: the
        candidate is the only handle on an episode that has not produced its row
        yet, so dropping it before a `resolve` that can raise loses the row for
        good, and the bus swallows the exception on the way past. Resolving
        first turns any such failure into a row that arrives later, by expiry,
        rather than one that never arrives.

        The forward clamp is deliberately NOT here, and that is worth stating
        because moving it here is the obvious tidy-up and it costs two things.
        `_require_forward` is loud on purpose: a backwards stamp usually means a
        replay harness fed events out of tape order, and clamping every
        resolution would convert that from a crash into a silently wrong
        duration on every fitted row. And the ordering this method exists to
        guarantee is pinned by a test that reaches it through exactly the raise
        a central clamp would remove, so the clamp would quietly unpin the
        guard it is sitting inside. Callers clamp where out-of-order delivery is
        EXPECTED, which is anywhere the bus can reorder against a recorded
        transition; everywhere else the raise is the feature."""
        event = self.resolve(tracked.candidate, verdict, at=at)
        self.tracked.remove(tracked)
        return event

    def _already_tracked(self, level_price: float, side: str) -> bool:
        """One logical level, one candidate. The comparison is a band rather
        than an equality because the grid republishes a shelf at a moved bin
        before removing the old one, so the same level arrives at two prices."""
        band = self.LEVEL_IDENTITY_BAND_TICKS * self.tick_size
        return any(
            abs(tracked.candidate.level_price - level_price) <= band
            and tracked.candidate.side == side
            for tracked in self.tracked
        )

    def _is_reclaim(self, candidate: EpisodeCandidate, close: float) -> bool:
        if candidate.side == "LONG":
            return close > candidate.level_price
        return close < candidate.level_price

    def _break_phase(self, at: datetime, level_price: float) -> str:
        """A pull that went unfilled at the level leaves the break running into
        vacuum, which 5.6 says makes the reclaim MORE meaningful, not less. It
        rides as a phase name rather than a column, so it is queryable in
        transitions without giving every other pattern a field it has no use
        for."""
        horizon = at - timedelta(seconds=self.VACUUM_LOOKBACK_S)
        at_level = self.tick_size
        return next(
            (
                "BROKEN_VACUUM"
                for pulled_at, price in self.recent_pulls
                if pulled_at >= horizon and abs(price - level_price) <= at_level
            ),
            "BROKEN",
        )

    def _remember_pull(self, at: datetime, price_level: float) -> None:
        """The prune is a memory bound, not a guard. What decides the break
        character is the horizon in ``_break_phase``, which has to be measured
        from the BREAK rather than from the last marker to arrive; pruning here
        only keeps the list from growing across a session."""
        horizon = at - timedelta(seconds=self.VACUUM_LOOKBACK_S)
        self.recent_pulls = [pull for pull in self.recent_pulls if pull[0] >= horizon]
        self.recent_pulls.append((at, price_level))
