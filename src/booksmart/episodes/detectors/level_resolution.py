"""LEVEL_RESOLUTION: the trend arrives at a level and the level answers (8(e)).

Section 8(e) is explicit that this is not a setup: "large prints in trend
arriving at a level with heavy resting orders is not one setup, it is a
question, and the answer is the level's outcome." A break with a real sweep is
continuation; a level that holds repeatedly while the aggression is absorbed
means "the trend side is being inventoried against", which is reversal risk.

**Both answers are PROMOTED, and the answer itself rides in the terminal phase**
(`RESOLVED_BREAK` or `RESOLVED_HOLD`, planning decision 4). PROMOTED here means
the question got an answer, which is what `events.py` documents INVALIDATED as
not being: a rule saying no. The only rules that say no to this pattern are the
roll and the shutdown drain.

**The aggressor has to be the TREND SIDE.** That is the clause section 8(e)
turns on, because "the trend side is being inventoried against" presupposes that
the trend side is the one doing the aggression. So a large BUY at resistance in
TRENDING_LONG opens a candidate, a large SELL at support in TRENDING_SHORT
opens one, and nothing else does. A large BUY at support in an uptrend is the
trend being defended rather than a level being asked a question, and it belongs
to LOADING rather than here.

**That gate is narrow against real GC tape, and it is narrow on purpose.**
Measured 2026-08-25: `flow_regime` is trending on about 1% of GCZ6 `svi_metrics`
rows over 30 days, in two windows across 14 days, and exactly one of the
thirteen large in-band prints inside those windows passes the gate. The
temptation is to widen it so the log fills up. The rate IS the finding, and this
layer is log-only precisely so a rate that low can be measured rather than
guessed at.

**The level's role flickers, so it is recorded rather than merely read.**
`liquidity_key_levels` alternates support and resistance at one price about once
a minute while price crosses it: 4620.0 flipped four times in ninety seconds on
2026-08-21. The runner's grid is last-writer-wins, so which side of a flicker a
print lands on can decide whether a candidate opens at all. The role goes on the
row so a later re-cut can ask how many opens turned on that, the same
re-labelability rule planning decision 2 applies to the break class.

**The resolving event's own fields are deliberately not copied onto the row.**
The row carries its stamps and its instrument, so the sweep or the absorption
that answered it is one join away in `sweep_events` or `absorption_events`.
Copying `displacement_ticks` here would put a second copy of a fact in the log
and give it somewhere to disagree with the first.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

# The trend side, and the role that stands against it. A long trend attacks
# resistance and a short trend attacks support; the pairing is the whole of what
# "attacking" means here, so it is stated once as data rather than as branches.
_ATTACK_BY_TREND: dict[str, tuple[str, str]] = {
    "TRENDING_LONG": ("resistance", "BUY"),
    "TRENDING_SHORT": ("support", "SELL"),
}

_SIDE_BY_TREND = {"TRENDING_LONG": "LONG", "TRENDING_SHORT": "SHORT"}


@dataclass
class _Contest:
    """One level under question, and the three things the candidate cannot hold.

    The deadline is precomputed rather than re-derived per bar so that the stamp
    a row EXPIRES at is fixed at the open; recomputing it would make it depend on
    the arithmetic running the same way every minute. The band is the runner's
    own half-zone for this level, carried here because it is what "at the level"
    means for THIS contest and different levels have different zones. The hold
    count is the one piece of per-pattern state with nowhere else to live.
    """

    candidate: EpisodeCandidate
    deadline: datetime
    band: float
    holds: int = 0


class LevelResolutionDetector(EpisodeDetector):
    """Track contested levels and resolve each one to a break or a hold."""

    episode_type = "LEVEL_RESOLUTION"

    RESOLUTION_DEADLINE_S = 900.0
    CONFIRMING_MARKERS = frozenset({"DEFENDED_LEVEL", "ABSORPTION"})
    HOLD_SIGNALS_REQUIRED = 2

    def __init__(self, *, instrument: str, tick_size: float) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self.tracked: list[_Contest] = []

    def on_trade(
        self,
        *,
        at: datetime,
        side: str,
        level_price: float,
        level_role: str,
        match_band_ticks: float,
        min_contracts: int,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one large print the runner has matched to a level.

        No volume and no traded price. The runner has already applied both, the
        size floor and the match, and re-applying either here would put a second
        copy of a rule one file along from its owner. What comes across instead
        is what those rules WERE, as `min_contracts` and `match_band_ticks`, so
        the row can say which gate wrote it.

        Opening writes no row. Every verdict this detector reaches is written by
        something later: a sweep, a defence, a deadline or a roll.
        """
        attack = _ATTACK_BY_TREND.get(confirmed_regime)
        if attack is None:
            return []
        role, aggressor = attack
        if level_role != role or side != aggressor:
            return []
        band = match_band_ticks * self.tick_size
        if any(
            abs(contest.candidate.level_price - level_price) <= contest.band
            for contest in self.tracked
        ):
            # A trend arrives at a level in prints rather than in one print, so
            # without this the levels worth logging produce a row per print and
            # every base rate off the log ends up weighted by print count.
            return []
        candidate = self.open_candidate(
            instrument=self.instrument,
            side=_SIDE_BY_TREND[confirmed_regime],
            level_price=level_price,
            at=at,
            phase="CONTESTED",
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors={
                "resolution_deadline_s": self.RESOLUTION_DEADLINE_S,
                "hold_signals_required": self.HOLD_SIGNALS_REQUIRED,
                "match_band_ticks": match_band_ticks,
                "min_contracts": min_contracts,
                "level_role": level_role,
            },
        )
        self.tracked.append(
            _Contest(
                candidate=candidate,
                deadline=at + timedelta(seconds=self.RESOLUTION_DEADLINE_S),
                band=band,
            )
        )
        return []

    def on_sweep(
        self, *, at: datetime, level_price: float, outcome: str
    ) -> list[EpisodeEvent]:
        """Feed one `SweepEvent`. A BROKEN one at the level is the answer.

        Planning decision 2: BROKEN on this event is the bus-visible realized
        break, because section 8(e)'s own `level_swept` rides an internal heatmap
        enrichment dict that never reaches the bus.
        """
        resolved = self._expire(at)
        if outcome != "BROKEN":
            return resolved
        for contest in list(self.tracked):
            if not self._at_level(contest, level_price):
                continue
            self.advance(contest.candidate, "RESOLVED_BREAK", at=at)
            resolved.append(self._close(contest, EpisodeVerdict.PROMOTED, at=at))
        return resolved

    def on_absorption(
        self, *, at: datetime, price_level: float, outcome: str
    ) -> list[EpisodeEvent]:
        """Feed one `AbsorptionEvent`. A HELD one at the level is a defence."""
        resolved = self._expire(at)
        if outcome != "HELD":
            return resolved
        return resolved + self._defended(at=at, price_level=price_level)

    def on_marker(
        self, *, at: datetime, state: str, price_level: float
    ) -> list[EpisodeEvent]:
        """Feed one liquidity marker. A stack at the level is a defence."""
        resolved = self._expire(at)
        if state not in self.CONFIRMING_MARKERS:
            return resolved
        return resolved + self._defended(at=at, price_level=price_level)

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        """Feed one completed minute bar.

        A level nobody answers has no next event to notice its deadline on, and
        fifteen minutes of nothing is exactly what EXPIRED is meant to record.
        This is the only clock a contest that nothing touches ever gets, but it
        is no longer the only place the deadline is applied: see `_expire`.
        """
        return self._expire(closed_at)

    def _expire(self, at: datetime) -> list[EpisodeEvent]:
        """Retire every contest the clock has passed, before anything answers.

        Every handler runs this first, which the three answering handlers did
        not do until the P3 phase review. The bar clock alone is not enough,
        because it advances only when a trade arrives in a later minute, while
        a sweep, an absorption and a marker all come off the book without a
        print. So between a deadline and the next minute's first print a
        contest was reachable by three handlers and unreachable by its own
        clock, and on quiet tape that window has no upper bound.

        Two defects, one cause. A late answer wrote PROMOTED on a row carrying
        its own `resolution_deadline_s` and a duration longer than it, moving
        the break-versus-hold split by exactly the population that should have
        expired. And a late FIRST defence recorded `DEFENDED_ONCE` past the
        deadline, after which the next bar tried to resolve the contest AT the
        deadline and `resolve` refused to run time backwards; `_close` resolves
        before removing, so that raise repeated on every minute close and took
        the runner's own bar clock down with it.

        The stamp needs no forward clamp, and that is a property of this method
        rather than an omission: nothing can record a transition at or past a
        deadline once every handler expires first, so `deadline` is always at or
        after `last_transition_at` here. Add a clamp and no test can kill it.
        """
        return [
            self._close(contest, EpisodeVerdict.EXPIRED, at=contest.deadline)
            for contest in list(self.tracked)
            if at >= contest.deadline
        ]

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight.

        The stamp is the later of the reset and the candidate's last transition,
        because a drain can be called with a stamp behind the tape it is draining
        and `resolve` refuses to run time backwards.
        """
        resolved = [
            self._close(
                contest,
                EpisodeVerdict.INVALIDATED,
                at=max(at, contest.candidate.last_transition_at),
            )
            for contest in list(self.tracked)
        ]
        if new_instrument is not None:
            self.instrument = new_instrument
        return resolved

    def _defended(self, *, at: datetime, price_level: float) -> list[EpisodeEvent]:
        """One defence of a contested level, whichever producer saw it.

        The rule counts defences rather than counting either producer, which is
        what "holds repeatedly with the aggression absorbed" says: an absorption
        and a marker are the same evidence arriving by different routes.

        Both stamps are clamped forward, and that follows from the same sentence:
        the two routes are `runner.on_absorption` and `runner.on_marker`, and
        nothing sequences them against each other the way the trade path
        sequences prints, so either can arrive carrying a stamp behind the other
        or behind the print that opened the contest. `holds` is incremented
        before the `advance`, so an unclamped raise leaves the contest holding an
        answer it never recorded, which is worse than losing the row.
        `stop_run_reclaim` clamps the same call for the same reason.
        """
        resolved: list[EpisodeEvent] = []
        for contest in list(self.tracked):
            if not self._at_level(contest, price_level):
                continue
            contest.holds += 1
            stamp = max(at, contest.candidate.last_transition_at)
            if contest.holds >= self.HOLD_SIGNALS_REQUIRED:
                self.advance(contest.candidate, "RESOLVED_HOLD", at=stamp)
                resolved.append(self._close(contest, EpisodeVerdict.PROMOTED, at=stamp))
            elif contest.holds == 1:
                self.advance(contest.candidate, "DEFENDED_ONCE", at=stamp)
        return resolved

    @staticmethod
    def _at_level(contest: _Contest, price: float) -> bool:
        """One definition of "at this level", and it is the runner's own.

        The contest opened on a grid level whose half-zone the runner already
        used to decide the print was there, so reusing that band is what stops a
        sweep counting as at the level for the purpose of opening and not at it
        for the purpose of answering.
        """
        return abs(price - contest.candidate.level_price) <= contest.band

    def _close(
        self, contest: _Contest, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve FIRST, then stop tracking: the contest is the only handle on
        an episode that has not produced its row yet, so dropping it before a
        `resolve` that can raise loses the row for good.

        The hold count is written on every exit, zero included, because this
        detector counts defences itself and watched the whole window: a zero here
        is a reading rather than the absent one BREAK_ACCEPT's empty dict means.
        """
        contest.candidate.observed["hold_signals"] = contest.holds
        event = self.resolve(contest.candidate, verdict, at=at)
        self.tracked.remove(contest)
        return event
