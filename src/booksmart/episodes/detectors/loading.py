"""LOADING: someone is building a position, aggressively or passively (Q-LOAD.1, DE-8).

Two modes, two episode types, one file. Section 8(c) of the workspace plan names
them as one pattern seen from two sides. Aggressive loading is a string of large
same-side prints arriving out of a quiet regime. Passive loading is one side
holding a level while the other keeps hitting it. They share a campaign window
and nothing else: their inputs, their arming conditions and their invalidations
are all different, so each gets its own class here and the public detector fans
out to both.

**The burst is a START, not a completed burst, and that is a departure from the
written plan.** The plan said to poll `completed_bursts(side)` after each
observe. Three measurements say that cannot work against the production
clusterer configuration:

1. `observe()` evicts bursts older than `window_seconds` (300) at the end of the
   same call that closed them, so a burst whose last print is more than five
   minutes before the arriving print is closed and evicted invisibly. That is
   exactly the loading case, where bursts are minutes apart by definition.
2. `close_on_opposite=False` is what production runs, so an opposite-side print
   never closes the open burst and a campaign's LAST burst never closes at all.
   A single-burst campaign would produce no completed burst, ever.
3. Together those make "open on the first completed burst, promote on the
   second" need THREE large-print events rather than two, which is not the
   arming condition Q-LOAD.1 states.

A start has neither problem: after observing a print, the side's open burst
reads `prints == 1` exactly when that print began a new burst. The clusterer is
still the authority on what a burst IS, which is the point of reusing it rather
than re-deriving the 5s-and-2-ticks rule here.

**The quiet gate is on the CONFIRMED regime and it binds at the open only.**
Section 8(c) enumerates it: "arriving out of a quiet regime (NEUTRAL or CHOPPY
on the confirmed-regime machine)". A campaign that drives the regime out of
quiet while it runs is still the campaign that opened, so the gate is not
re-checked on the arming burst. Measured on 21 days of GCZ6 tape, the gate is
load-bearing rather than decorative: sustained one-sided large prints move the
confirmed regime to DRIFT within minutes, so the regime at the first burst and
the regime at the third are routinely different.

**The verdict structure IS the DE-8 answer.** Q-LOAD.1 asks whether one burst or
two should arm a loading read. The two-burst definition is the count of PROMOTED
rows; the single-burst definition is the count of all opens. One log, two
queries, no extra column. Over the 21-day GCZ6 selection run those were 81 and
186.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from booksmart.core.types import Side
from booksmart.indicators.concentration import ConcentrationConfig, MetaOrderClusterer

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict

LARGE_PRINT_MIN_CONTRACTS = 20
"""The print size that counts as large (locked decision 8).

The runner filters on this, not the detector: the live `LargeTradeTracker` feeds
its own clusterer every trade, so this diet is a choice this pattern makes and
the number rides on every row for DE-8 to move.
"""

CAMPAIGN_WINDOW_S = 3600.0
"""How long a campaign has to produce its second burst.

An hour is a stated prior, not a fitted one, and it is logged per row for
exactly that reason.
"""

LEVEL_IDENTITY_BAND_TICKS = 4
"""How far apart two absorptions can be and still be the same level.

Mirrors STOP_RUN_RECLAIM's band so a level means one thing across the log.
"""

QUIET_REGIMES = frozenset({"NEUTRAL", "CHOPPY"})
"""Section 8(c)'s quiet set, literal."""

_SIDE_BY_AGGRESSOR = {"BUY": "LONG", "SELL": "SHORT"}
"""Trade vocabulary to log vocabulary, stated once.

It reads both roles. An aggressor buying is building a long, and a resting side
absorbing sells is doing the same thing from the other side of the book, so the
same map serves the passive mode. `Side` is a `str` enum, so a caller holding
the enum and a caller holding its value both land here.
"""


class _CampaignDetector(EpisodeDetector):
    """What both modes do identically: hold one campaign and time it out.

    A campaign is a window with a deadline, and the two modes disagree about
    everything else - what opens one, what arms it, what kills it. So this holds
    the deadline and the two guards around resolving, and neither mode inherits
    a single entry condition from the other.
    """

    def __init__(self, *, instrument: str) -> None:
        self.instrument = instrument
        self.tracked: EpisodeCandidate | None = None

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        """Feed one completed minute bar.

        The detector holds no clock, so this is what lets a campaign nobody is
        adding to reach its deadline. Without it an abandoned campaign waits for
        the next unrelated print, which on a quiet instrument can be hours.
        """
        return self._expire(closed_at)

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Rebind to a new contract, resolving what is in flight.

        A roll retires the prints and the level the campaign was measured
        against, so it can no longer be judged on its merits; INVALIDATED is the
        conservative reading, and it keeps the episode in the denominator
        instead of dropping it with no row (locked decision 3). The stamp is
        clamped forward because a roll can land behind a transition already
        recorded and `resolve` rejects a backwards stamp.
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
        """Resolve a campaign past its window, stamped AT THE DEADLINE.

        Stamping the arriving event instead would make every expiry duration a
        function of how busy the tape happened to be next, which is the one
        thing a window fitted from these rows must not depend on.
        """
        candidate = self.tracked
        if candidate is None:
            return []
        deadline = candidate.opened_at + timedelta(seconds=CAMPAIGN_WINDOW_S)
        if at < deadline:
            return []
        return [self._close(candidate, EpisodeVerdict.EXPIRED, at=deadline)]

    def _close(
        self, candidate: EpisodeCandidate, verdict: EpisodeVerdict, *, at: datetime
    ) -> EpisodeEvent:
        """Resolve first, then stop tracking. The candidate is the only handle
        on an episode that has not produced its row yet, so clearing it before a
        `resolve` that can raise loses the row for good."""
        event = self.resolve(candidate, verdict, at=at)
        self.tracked = None
        return event


class _AggressiveLoading(_CampaignDetector):
    """A campaign of large same-side prints out of a quiet regime."""

    episode_type = "LOADING_AGGRESSIVE"

    def __init__(self, *, instrument: str, config: ConcentrationConfig) -> None:
        super().__init__(instrument=instrument)
        self.config = config
        self.clusterer = MetaOrderClusterer(config)

    def on_trade(
        self,
        *,
        at: datetime,
        side: str,
        price: float,
        volume: int,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one large print. The runner has already applied the size floor.

        Every print goes into the clusterer, including the ones that change
        nothing here: a burst is defined by the prints around it, so feeding the
        clusterer selectively would redefine what a burst is.
        """
        direction = _SIDE_BY_AGGRESSOR.get(side)
        if direction is None:
            return self._expire(at)
        aggressor = Side(side)
        self.clusterer.observe(
            side=aggressor, price=price, volume=volume, timestamp=at
        )
        resolved = self._expire(at)
        if not self._began_a_burst(aggressor):
            return resolved

        candidate = self.tracked
        if candidate is not None:
            # The start is CONSUMED by whichever verdict it produces. A second
            # same-side burst is the campaign arming, not the first burst of the
            # next one, and an opposite burst is this campaign being contradicted
            # rather than a fresh campaign the other way. Letting either one fall
            # through to open would count one print twice.
            verdict = (
                EpisodeVerdict.PROMOTED
                if direction == candidate.side
                else EpisodeVerdict.INVALIDATED
            )
            candidate.observed["second_burst_contracts"] = volume
            if verdict is EpisodeVerdict.PROMOTED:
                self.advance(candidate, "ARMED", at=at)
            resolved.append(self._close(candidate, verdict, at=at))
            return resolved

        # An EXPIRED campaign is cleared above, so a start that arrives past the
        # deadline resolves the old campaign and then opens the next one here.
        if confirmed_regime not in QUIET_REGIMES:
            return resolved
        self.tracked = self.open_candidate(
            instrument=self.instrument,
            side=direction,
            level_price=price,
            at=at,
            phase="BURST_ONE",
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors={
                "burst_timeout_seconds": self.config.burst_timeout_seconds,
                "price_tolerance_ticks": self.config.price_tolerance_ticks,
                "large_print_min_contracts": LARGE_PRINT_MIN_CONTRACTS,
                "campaign_window_s": CAMPAIGN_WINDOW_S,
                "arming_burst_count": 2,
            },
            # The size floor's other half. A campaign that never armed keeps this
            # key alone rather than a zero second burst, so the absence is the
            # reading and no print that did not happen enters the distribution.
            observed={"first_burst_contracts": volume},
        )
        return resolved

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Also clear the clusterer, which holds the retired contract's prints.

        Keeping them would let a burst span the roll, so the first print on the
        new contract could read as extending a burst on the old one.
        """
        resolved = super().reset(at=at, new_instrument=new_instrument)
        self.clusterer.reset()
        return resolved

    def _began_a_burst(self, aggressor: Side) -> bool:
        """Did the print just observed START a burst?

        This is the departure the module docstring argues for. The open burst
        holding exactly one print means the arriving print did not extend
        anything, so the clusterer closed whatever came before and began here.
        """
        active = self.clusterer.active_meta_order(aggressor)
        return active is not None and active["prints"] == 1


class _PassiveLoading(_CampaignDetector):
    """One side absorbing repeatedly at a level while price stays put.

    There is no regime gate on this mode. Section 8(c) puts the quiet condition
    on the aggressive arrival, which is what makes a string of large prints read
    as accumulation rather than as a trend running; a level being defended is
    the same event whatever the tape around it is doing.
    """

    episode_type = "LOADING_PASSIVE"

    def __init__(self, *, instrument: str, tick_size: float) -> None:
        super().__init__(instrument=instrument)
        self.tick_size = tick_size

    def on_absorption(
        self,
        *,
        at: datetime,
        level_price: float,
        outcome: str,
        absorbing_side: str | None,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        """Feed one `AbsorptionEvent`.

        A null `absorbing_side` is skipped rather than guessed at: the event
        says a level held and does not say who held it, and a campaign with no
        direction cannot be armed or contradicted.
        """
        resolved = self._expire(at)
        direction = _SIDE_BY_AGGRESSOR.get(absorbing_side or "")
        if outcome != "HELD" or direction is None:
            return resolved

        candidate = self.tracked
        if candidate is not None:
            if direction == candidate.side and self._same_level(
                candidate, level_price
            ):
                self.advance(candidate, "ARMED_PASSIVE", at=at)
                resolved.append(
                    self._close(candidate, EpisodeVerdict.PROMOTED, at=at)
                )
            return resolved

        self.tracked = self.open_candidate(
            instrument=self.instrument,
            side=direction,
            level_price=level_price,
            at=at,
            phase="ABSORB_ONE",
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
            priors={
                "level_identity_band_ticks": LEVEL_IDENTITY_BAND_TICKS,
                "campaign_window_s": CAMPAIGN_WINDOW_S,
            },
        )
        return resolved

    def on_sweep(
        self, *, at: datetime, level_price: float, outcome: str
    ) -> list[EpisodeEvent]:
        """Feed one `SweepEvent`. A BROKEN one in the band is the level giving
        way, which is this pattern's contradiction (planning decision 2).

        A sweep never opens anything. It says a level failed, which is not
        evidence that anyone was holding it.
        """
        resolved = self._expire(at)
        candidate = self.tracked
        if (
            candidate is not None
            and outcome == "BROKEN"
            and self._same_level(candidate, level_price)
        ):
            resolved.append(
                self._close(candidate, EpisodeVerdict.INVALIDATED, at=at)
            )
        return resolved

    def _same_level(self, candidate: EpisodeCandidate, level_price: float) -> bool:
        """Is this the level the campaign opened on?

        Absorption prices are bucketed and a defended level drifts a tick or two
        as the book refills, so an exact match would read one level as several.
        """
        band = LEVEL_IDENTITY_BAND_TICKS * self.tick_size
        return abs(level_price - candidate.level_price) <= band


class LoadingDetector:
    """Both loading modes for one instrument.

    Not an `EpisodeDetector` itself: the base binds one `episode_type` per
    instance and this pattern logs two. Composition keeps the base untouched for
    the detectors that do fit it.
    """

    def __init__(self, *, instrument: str, config: ConcentrationConfig) -> None:
        self.aggressive = _AggressiveLoading(instrument=instrument, config=config)
        self.passive = _PassiveLoading(instrument=instrument, tick_size=config.tick_size)

    def on_trade(
        self,
        *,
        at: datetime,
        side: str,
        price: float,
        volume: int,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        return self.aggressive.on_trade(
            at=at,
            side=side,
            price=price,
            volume=volume,
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
        )

    def on_absorption(
        self,
        *,
        at: datetime,
        level_price: float,
        outcome: str,
        absorbing_side: str | None,
        instant_regime: str,
        confirmed_regime: str,
    ) -> list[EpisodeEvent]:
        return self.passive.on_absorption(
            at=at,
            level_price=level_price,
            outcome=outcome,
            absorbing_side=absorbing_side,
            instant_regime=instant_regime,
            confirmed_regime=confirmed_regime,
        )

    def on_sweep(
        self, *, at: datetime, level_price: float, outcome: str
    ) -> list[EpisodeEvent]:
        return self.passive.on_sweep(at=at, level_price=level_price, outcome=outcome)

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        return self.aggressive.on_bar(closed_at=closed_at) + self.passive.on_bar(
            closed_at=closed_at
        )

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        return self.aggressive.reset(
            at=at, new_instrument=new_instrument
        ) + self.passive.reset(at=at, new_instrument=new_instrument)
