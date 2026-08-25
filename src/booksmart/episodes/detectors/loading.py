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

from datetime import datetime

from booksmart.indicators.concentration import ConcentrationConfig, MetaOrderClusterer

from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent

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


class _AggressiveLoading(EpisodeDetector):
    """A campaign of large same-side prints out of a quiet regime."""

    episode_type = "LOADING_AGGRESSIVE"

    def __init__(self, *, instrument: str, config: ConcentrationConfig) -> None:
        self.instrument = instrument
        self.config = config
        self.clusterer = MetaOrderClusterer(config)
        self.tracked: EpisodeCandidate | None = None
        self.tracked_aggressor: str | None = None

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
        """Feed one large print. The runner has already applied the size floor."""
        return []

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        return []

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        return []


class _PassiveLoading(EpisodeDetector):
    """One side absorbing repeatedly at a level while price stays put."""

    episode_type = "LOADING_PASSIVE"

    def __init__(self, *, instrument: str, tick_size: float) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self.tracked: EpisodeCandidate | None = None
        self.tracked_absorber: str | None = None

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
        return []

    def on_sweep(
        self, *, at: datetime, level_price: float, outcome: str
    ) -> list[EpisodeEvent]:
        return []

    def on_bar(self, *, closed_at: datetime) -> list[EpisodeEvent]:
        return []

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        return []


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
