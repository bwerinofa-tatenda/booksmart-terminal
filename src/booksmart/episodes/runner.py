"""Live events in, episode-log rows out, and nothing else (P2.4).

The detectors are written against the pattern rather than against the bus: they
take a level price, a role, a zone width and a regime pair, and none of those
four is on the event that opens an episode. Assembling them is this module's
whole job, and it is a separate concern from deciding what a break means, so it
is a separate module.

Three of the four come from somewhere other than the sweep.

**The level.** ``SweepEvent`` carries the traded price the break printed at, not
the level it broke. The grid publishes the level itself as
``LiquidityKeyLevelEvent``, so the runner keeps the live grid and matches a
break to the nearest level whose band it falls inside. The band is half the
level's own ``zone_width_ticks``, which is the rule OPT.2 already matches a wall
on, and the nearest level wins because one break has to be one episode: two rows
for one break would double-count the base rate the log exists to measure.

**The regime pair.** SVI.2 says the instant read stamps the episode and the
confirmed one is what the ledger reads, so both ride on the row and neither
substitutes for the other. Both come off the last ``SVIUpdate``.

**The minute close.** There is no live bar-close callback here: ``RithmicBarFeed``
has no close hook and ``seed_bar`` has no live caller, which is the finding that
made the trade tape the clock for ``ValueAreaAcceptanceTracker`` too. So the
close price is the last print of the minute and the stamp is the minute
BOUNDARY, which is what ``minute_bars`` holds and what the replay fixture feeds.
The stamp is not a detail: a break detected after that minute's last print would
be later than a last-print stamp, and ``on_bar`` would skip the very bar that
closed back through the level, losing the hammer reclaim the reclaim window
counts from.

Seeding drops the INPUT rather than the row, and it drops only the inputs that
can OPEN or RESOLVE a candidate. Suppressing at the store alone would leave a
candidate opened from replayed tape in flight, to resolve into a live row once
seeding ended; the seeder replays a bounded recent window on every restart, so
that row would double-count the same base rate.

The level grid and SVI are not those inputs. Neither reaches a detector call,
and dropping them is a hole rather than caution: the grid publishes a level once
and only once, as a delta against what it has already announced, so a level
dropped here is never offered again and the break that follows matches nothing.
SVI republishes only when a volume bucket closes, so a dropped pair leaves both
regimes empty across however long that takes, and SVI.2 puts both on every row.
Warming that reference state is what replaying a recent window is FOR.

Two things clear it again, mirroring the heatmap the level half mirrors.
``reset`` is the contract roll: it rebinds the instrument that stamps the row,
drops the retired contract's levels, and resolves anything in flight, because
the roll destroys the grid a candidate was opened against but not the fact that
it opened. ``reset_daily`` is the CME session boundary, which clears the same
level structures on the heatmap and does not reset SVI, so it drops the levels
alone.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps

import structlog

from booksmart.core import runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    FlowAbsorptionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
    ValueAreaAcceptanceEvent,
    ValueAreaExcursionEvent,
)
from booksmart.indicators.concentration import ConcentrationConfig
from booksmart.indicators.liquidity.session_references import Ref

from .detectors.break_accept import BreakAcceptDetector
from .detectors.failed_auction import ClosedBar, FailedAuctionDetector
from .detectors.flow_absorption import FlowAbsorptionEpisodeDetector
from .detectors.level_resolution import LevelResolutionDetector
from .detectors.loading import LARGE_PRINT_MIN_CONTRACTS, LoadingDetector
from .detectors.stop_run_reclaim import StopRunReclaimDetector
from .events import EpisodeEvent
from .ledger import BiasLedger, EmissionDecision, EpisodeArmed
from .store import _BatchWriter, record_episode, record_gate_decision

_SECONDS_PER_MINUTE = 60

logger = structlog.get_logger(__name__)


def _one_ledger_cycle(method: Callable[..., None]) -> Callable[..., None]:
    """Make a handler's whole body one ledger evaluation. C1 in D454.

    Applied to every entry point that reaches ``_record``, including the ones
    that call it once and would already be covered by ``_record``'s own cycle.
    The property is per INBOUND EVENT, so a handler growing a second call must
    not silently reopen the hole.
    """

    @wraps(method)
    def wrapper(self: EpisodeRunner, *args: object, **kwargs: object) -> None:
        with self._ledger_cycle():
            method(self, *args, **kwargs)

    return wrapper


class EpisodeRunner:
    """Assemble the live streams into detector calls and record every verdict.

    One instance per product process, constructed with the instrument the
    process runs, which follows ``LevelReactionMonitor`` rather than reading the
    instrument off each event.
    """

    def __init__(
        self,
        *,
        instrument: str,
        tick_size: float,
        near_max_ticks: int,
        concentration_config: ConcentrationConfig,
        batch_writer: _BatchWriter | None,
        ledger: BiasLedger | None = None,
        emission_enabled: Callable[[], bool] | None = None,
    ) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self._batch_writer = batch_writer
        # P4. Optional so the episode log stays droppable on its own, and so
        # every existing construction site keeps working unchanged.
        self.ledger = ledger
        # A CALLABLE, not a bool. DE-24 landed the breaker on the product
        # template (P7.4a), but its no-restart `runtime_triggers` tier stays on
        # the row, and a flag snapshotted here could not honour that home.
        self._emission_enabled = emission_enabled or (lambda: False)
        # P6. Set by `subscribe`, which is what ties the broadcast to the
        # episode log's own gate. None means this runner was never wired to a
        # bus, so there is nothing to broadcast to.
        self._event_bus: EventBus | None = None
        # C1 (D454). The gate is decided once per cycle rather than once per
        # event, so evidence sharing a stamp is complete before it is scored.
        self._ledger_cycle_depth = 0
        self._ledger_pending: dict[str, datetime] = {}
        self.stop_run_reclaim = StopRunReclaimDetector(
            instrument=instrument, tick_size=tick_size, near_max_ticks=near_max_ticks
        )
        self.break_accept = BreakAcceptDetector(instrument=instrument)
        # The SAME config object the live `LargeTradeTracker` runs on, passed in
        # rather than loaded here. Two loads of one template agree today and
        # would keep agreeing right up until somebody moved the burst timeout for
        # one caller, at which point the log would describe a burst definition
        # nothing in production uses.
        self.loading = LoadingDetector(
            instrument=instrument, config=concentration_config
        )
        # No size floor and no band of its own: both are the runner's, and they
        # cross on the call that opens a contest so the row records the gate it
        # was written under rather than a second copy of it.
        self.level_resolution = LevelResolutionDetector(
            instrument=instrument, tick_size=tick_size
        )
        # No tick size and no config: this one holds no geometry at all. Its
        # thresholds arrive on the event that opens each candidate, because they
        # belong to the producer, and two of the six events in its own fixture
        # carry different ones.
        self.flow_absorption = FlowAbsorptionEpisodeDetector(instrument=instrument)
        # The stop-run gate, so a probe here is the probe the census counted.
        self.failed_auction = FailedAuctionDetector(
            instrument=instrument,
            tick_size=tick_size,
            min_penetration_ticks=self.stop_run_reclaim.min_penetration_ticks,
        )
        # Named attributes for the handlers, which route to one detector each,
        # and a list for the three lifecycle calls, which mean the same thing to
        # every detector. A detector added to one and not the other is the
        # failure this pairing exists to make hard: a handler with no roll is a
        # candidate stamped on a retired contract, and a roll with no handler is
        # a detector that never opens anything.
        self._detectors = (
            self.stop_run_reclaim,
            self.break_accept,
            self.loading,
            self.level_resolution,
            self.flow_absorption,
            self.failed_auction,
        )
        # price_zone -> (role, zone_width_ticks). Keyed on the price because the
        # grid itself is: the heatmap holds `_known_resting_roles` the same way,
        # and a price_zone is a snapped bin rather than a raw quote.
        self.levels: dict[float, tuple[str, int]] = {}
        self.instant_regime = ""
        self.confirmed_regime = ""
        # The open minute as an epoch-minute, public so "seeding leaves the
        # layer inert" can be asserted on the state rather than on the absence
        # of a row, plus the last price printed in it.
        self.open_minute: int | None = None
        self._open_price: float = 0.0
        self._high_price: float = 0.0
        self._low_price: float = 0.0
        self._close_price: float = 0.0
        self._close_at: datetime | None = None

    @_one_ledger_cycle
    def reset(self, new_instrument: str | None = None, *, at: datetime | None = None) -> None:
        """Contract roll, called from the same listener that resets the heatmap.

        The runner mirrors the level grid, and ``heatmap.reset`` drops
        ``_known_resting_prices`` outright without publishing a ``LEVEL_REMOVED``
        for any of them, so a mirror left alone matches a break on the new
        contract against a shelf that belonged to the retired one. The instrument
        is stamped on the row, so the rebind is load-bearing too.
        """
        rolled_at = at or datetime.now(timezone.utc)
        for detector in self._detectors:
            self._record(detector.reset(at=rolled_at, new_instrument=new_instrument))
        if new_instrument is not None:
            self.instrument = new_instrument
            # The ledger holds the same label and is rebound with it, AFTER the
            # in-flight resolutions above so those still file under the retired
            # contract. Its two CASES are deliberately not cleared: the roll
            # destroys the grid a candidate was opened against, but not which
            # way the market is going, and the decay already covers staleness on
            # a far shorter timescale than a roll.
            if self.ledger is not None:
                self.ledger.instrument = new_instrument
        self.levels.clear()
        self.instant_regime = ""
        self.confirmed_regime = ""
        self.open_minute = None
        self._close_price = 0.0
        self._close_at = None

    @_one_ledger_cycle
    def reset_daily(self) -> None:
        """CME session boundary, called from the same place as
        ``heatmap.reset_daily``, which clears the level structures with no
        removal published for any of them.

        The levels, and BREAK_ACCEPT, and the asymmetry is deliberate. The
        boundary does not reset SVI, so the regime pair carries across it, and a
        STOP_RUN_RECLAIM candidate holds its own level price, so its reclaim can
        still legitimately arrive inside the window. LOADING is left alone for
        the same reason and one more: nothing upstream of it is cleared here, so
        a campaign open across the break is still measurable against exactly the
        prints and the level it was measured against before it. The break itself
        needs no special handling, because an hour of no tape is what EXPIRED
        already means. LEVEL_RESOLUTION is left alone as well, and it is the
        least exposed of the five: a contest carries its own level price and its
        own band, so clearing the grid takes nothing away from it, and its
        deadline is fifteen minutes rather than an hour. FLOW_ABSORPTION is left
        alone for a sharper version of the same reason: it holds a reference
        price and a held close, neither of which this boundary touches, and the
        break is longer than its five-minute deadline, so a candidate open at the
        bell is judged on the last close before the break, which is the last
        close there was. An acceptance run cannot:
        the same block calls ``volume_profile.reset_session()``, which drops the
        run inside ``ValueAreaAcceptanceTracker`` without publishing anything,
        so a candidate left here is waiting for a rejection its own upstream has
        already forgotten how to send. Resolving it now is what keeps the row's
        duration the run's, rather than the thirty minutes it would otherwise
        take to expire.

        The stamp is the last print the runner saw rather than a wall clock,
        which is the same event-not-clock rule the detectors hold to; the
        detector clamps it forward if a transition already sits past it. The
        fallback is only for a boundary that arrives before any trade, where
        nothing is in flight to resolve anyway.

        One route is deliberately not covered: ``VolumeProfileTracker._rebin``
        drops the run too and nothing calls in here. That leaves an orphan the
        deadline resolves as EXPIRED, or the next run's start resolves as
        INVALIDATED. Both produce a row, which is the property that matters, and
        wiring a fourth reset path through the runner to relabel a rebin is more
        machinery than the distinction is worth.
        """
        self.levels.clear()
        self._record(
            self.break_accept.reset(at=self._close_at or datetime.now(timezone.utc))
        )

    @_one_ledger_cycle
    def drain(self, *, at: datetime | None = None) -> None:
        """Resolve everything still in flight at process shutdown.

        Without this a candidate open when the process stops leaves no row at
        all, which is the denominator hole locked decision 3 rules against,
        reached by the one route no later event can repair: a roll resolves what
        it finds and a deadline expires on the next event, but a shutdown has no
        next event. INVALIDATED is the same conservative reading ``reset`` takes,
        for the same reason: the reclaim did not arrive, so the episode belongs
        in the denominator and can never inflate the base rate.

        ``detector.reset`` already clamps each stamp forward, which matters more
        here than anywhere else, because ``at`` is a wall clock while the
        transitions are exchange stamps. A shutdown landing behind a transition
        would make ``resolve`` raise at exactly the moment nothing can recover
        the row.

        The instrument is deliberately not rebound and the level grid is
        deliberately not cleared. The process is going away; the only thing that
        has to happen is that the rows reach the writer before it flushes.
        """
        drained_at = at or datetime.now(timezone.utc)
        for detector in self._detectors:
            self._record(detector.reset(at=drained_at))

    def set_references(self, refs: list[Ref], *, at: datetime) -> bool:
        """Install FAILED_AUCTION's references; False while seeding, so main retries.

        Each replayed stamp is its own ledger cycle, as the live path would
        have filed it bar by bar (tasks/book1-route-a-plan-2026-09-27.md, D7b).
        """
        if runtime_flags.SEEDING_ACTIVE:
            return False
        events = self.failed_auction.set_references(refs, at=self._close_at or at)
        for stamp in sorted({event.resolved_at for event in events}):
            self._record([event for event in events if event.resolved_at == stamp])
        return True

    def subscribe(self, event_bus: EventBus) -> None:
        """Wire every stream a break needs, and keep the bus for the broadcast.

        P6. The bus is kept rather than passed to the constructor so that the
        broadcast inherits the log's own gate instead of needing a second flag:
        ``main.py`` calls this only under ``episodes.log_enabled``, so a runner
        that was never subscribed holds no bus and can reach no client.

        This layer still emits nothing that DECIDES anything. It publishes the
        resolved episode and a serializer reads it; the WS bridge is read-only,
        which is the shape ``RegimeTransition`` already has. The AST guard on
        this package is untouched and stays that way.
        """
        self._event_bus = event_bus
        event_bus.subscribe(LiquidityKeyLevelEvent, self.on_key_level)
        event_bus.subscribe(SVIUpdate, self.on_svi_update)
        event_bus.subscribe(SweepEvent, self.on_sweep)
        event_bus.subscribe(LiquidityMarkerEvent, self.on_marker)
        event_bus.subscribe(AbsorptionEvent, self.on_absorption)
        event_bus.subscribe(TradeEvent, self.on_trade)
        event_bus.subscribe(ValueAreaExcursionEvent, self.on_value_area_excursion)
        event_bus.subscribe(ValueAreaAcceptanceEvent, self.on_value_area_acceptance)
        event_bus.subscribe(FlowAbsorptionEvent, self.on_flow_absorption)

    def on_key_level(self, event: LiquidityKeyLevelEvent) -> None:
        # Not gated on seeding: see the module docstring. This opens no candidate
        # and reaches no detector call, and the grid announces a level once.
        if event.event_type == "LEVEL_REMOVED":
            self.levels.pop(event.price_zone, None)
            return
        self.levels[event.price_zone] = (event.role, event.zone_width_ticks)

    def on_svi_update(self, event: SVIUpdate) -> None:
        # Not gated on seeding, for the same reason.
        self.instant_regime = event.instant_regime
        self.confirmed_regime = event.flow_regime

    @_one_ledger_cycle
    def on_sweep(self, event: SweepEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        # LOADING_PASSIVE takes the sweep's own price, NOT the matched grid
        # level, and it is routed above the match rather than below it. A passive
        # campaign opens on an `AbsorptionEvent`, so its level is a traded price;
        # matching to the grid first would hand the detector a level its
        # candidate was never opened at, and a sweep matching no grid level at
        # all returns below, which would leave a campaign surviving the very
        # thing that contradicts it. The detector applies its own band.
        self._record(
            self.loading.on_sweep(
                at=event.timestamp,
                level_price=event.price_level,
                outcome=event.outcome,
            )
        )
        # LEVEL_RESOLUTION is routed above the match for the same reason, and
        # the reason is stronger here: this is the event that ANSWERS a contest,
        # so a sweep that matches no grid level would leave the question open
        # through the very break that settled it. Its contest holds the band the
        # grid gave it at the open, which is what "at this level" means for it.
        self._record(
            self.level_resolution.on_sweep(
                at=event.timestamp,
                level_price=event.price_level,
                outcome=event.outcome,
            )
        )
        matched = self._match_level(event.price_level)
        if matched is None:
            return
        level_price, (role, zone_width_ticks) = matched
        self._record(
            self.stop_run_reclaim.on_sweep(
                at=event.timestamp,
                level_price=level_price,
                level_role=role,
                zone_width_ticks=zone_width_ticks,
                # `_match_level` admits a break inside HALF the zone, so that
                # half is the band the row was matched on. It is passed rather
                # than re-derived in the detector because this is the only place
                # that knows it: change the rule there and the recorded prior
                # has to move with it or the log starts describing a match rule
                # that is no longer the one being applied.
                match_band_ticks=zone_width_ticks / 2,
                displacement_ticks=event.displacement_ticks,
                outcome=event.outcome,
                instant_regime=self.instant_regime,
                confirmed_regime=self.confirmed_regime,
            )
        )

    @_one_ledger_cycle
    def on_marker(self, event: LiquidityMarkerEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        self._record(
            self.stop_run_reclaim.on_marker(
                at=event.timestamp,
                state=event.marker_state,
                price_level=event.price_level,
                side=event.side,
            )
        )
        # The marker's side is not passed on. A defence of a contested level is
        # counted by the fact that the level was defended, and the contest
        # already knows which side is attacking it from the trend it opened in.
        self._record(
            self.level_resolution.on_marker(
                at=event.timestamp,
                state=event.marker_state,
                price_level=event.price_level,
            )
        )

    @_one_ledger_cycle
    def on_absorption(self, event: AbsorptionEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        # `absorbing_side` is nullable on the event and on the stored row, and a
        # side that is not known cannot be the defending one.
        side = event.absorbing_side.value if event.absorbing_side is not None else ""
        self._record(
            self.stop_run_reclaim.on_absorption(
                at=event.timestamp, price_level=event.price_level, absorbing_side=side
            )
        )
        self._record(
            self.loading.on_absorption(
                at=event.timestamp,
                level_price=event.price_level,
                outcome=event.outcome,
                absorbing_side=side,
                instant_regime=self.instant_regime,
                confirmed_regime=self.confirmed_regime,
            )
        )
        self._record(
            self.level_resolution.on_absorption(
                at=event.timestamp,
                price_level=event.price_level,
                outcome=event.outcome,
            )
        )

    @_one_ledger_cycle
    def on_value_area_excursion(self, event: ValueAreaExcursionEvent) -> None:
        """A run outside the value area starting or failing. Gated on seeding
        because both kinds reach a detector call: one opens a candidate and the
        other resolves it."""
        if runtime_flags.SEEDING_ACTIVE:
            return
        self._record(
            self.break_accept.on_excursion(
                at=event.timestamp,
                kind=event.kind,
                side=event.side,
                edge_price=event.edge_price,
                closes=event.closes,
                volume_outside=event.volume_outside,
                # The prior the tracker judged this run against, taken off the
                # event rather than from config read here. There is one owner of
                # the acceptance rule, and a second reader of the same config
                # would keep agreeing with it right up until the day it moved.
                min_closes=event.min_closes,
                min_volume=event.min_volume,
                instant_regime=self.instant_regime,
                confirmed_regime=self.confirmed_regime,
            )
        )

    @_one_ledger_cycle
    def on_value_area_acceptance(self, event: ValueAreaAcceptanceEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        self._record(
            self.break_accept.on_acceptance(
                at=event.timestamp,
                side=event.side,
                # What the run did, off the event for the same reason the prior
                # is: one owner of the acceptance rule, no second reader here.
                consecutive_closes=event.consecutive_closes,
                volume_outside=event.volume_outside,
            )
        )

    @_one_ledger_cycle
    def on_flow_absorption(self, event: FlowAbsorptionEvent) -> None:
        """Route the producer's event, with the reference price it does not carry.

        Everything else on the row comes off the event. The reference does not,
        and cannot: the event says that flow went unrewarded over a window that
        has already closed, while the episode asks what the tape did next, and
        the price that question is measured from is the last print. That is the
        runner's to supply, because it is the only thing here that reads the
        trade stream.
        """
        if runtime_flags.SEEDING_ACTIVE:
            return
        if self.open_minute is None:
            # No print yet, so `_close_price` is still its initial 0.0 and a
            # candidate opened on it would measure the whole move from zero and
            # resolve PROMOTED against any tape at all. Losing the episode is the
            # smaller error: a row that is missing is visible as a gap, and one
            # that is false is not.
            return
        self._record(
            self.flow_absorption.on_flow_absorption(
                at=event.timestamp,
                detection_method=event.detection_method,
                side=event.side.value,
                reference_price=self._close_price,
                window_seconds=event.window_seconds,
                delta_threshold=event.delta_threshold,
                returns_floor_points=event.returns_floor_points,
                instant_regime=self.instant_regime,
                confirmed_regime=self.confirmed_regime,
            )
        )

    @_one_ledger_cycle
    def on_trade(self, event: TradeEvent) -> None:
        """Track the open minute and close it when the tape rolls past it."""
        if runtime_flags.SEEDING_ACTIVE:
            return
        at = event.exchange_timestamp
        minute = int(at.timestamp()) // _SECONDS_PER_MINUTE
        if self.open_minute is None:
            self.open_minute = minute
            self._open_price = self._high_price = self._low_price = event.price
        elif minute > self.open_minute:
            self._close_minute()
            self.open_minute = minute
            self._open_price = self._high_price = self._low_price = event.price
        elif minute < self.open_minute:
            # A late or replayed print from a minute already judged. Counting it
            # would move a close the detector has acted on.
            return
        # An out-of-order print inside the open minute still traded in it, so it
        # moves the high and low; only the close is the last print by stamp.
        self._high_price = max(self._high_price, event.price)
        self._low_price = min(self._low_price, event.price)
        if self._close_at is not None and at < self._close_at:
            # The same rule one level finer, and the minute check above cannot
            # reach it: this print belongs to the OPEN minute and is merely out
            # of order inside it. The close is the last print by STAMP, not the
            # last to arrive, because the bus promises no order and taking the
            # arrival closes the minute at a price it did not finish at.
            return
        self._close_at = at
        self._close_price = event.price
        # Routed here, at the BOTTOM, so the two guards above have already
        # dropped anything out of tape order. LOADING is the one detector fed by
        # the raw trade stream, and both of the things it holds refuse a
        # backwards stamp: the clusterer would read a late print as extending the
        # wrong burst, and `resolve` raises outright on one. Everything reaching
        # this line has a stamp at or after the last print judged.
        if event.volume >= LARGE_PRINT_MIN_CONTRACTS:
            self._record(
                self.loading.on_trade(
                    at=at,
                    side=event.side.value,
                    price=event.price,
                    volume=event.volume,
                    instant_regime=self.instant_regime,
                    confirmed_regime=self.confirmed_regime,
                )
            )
            # BELOW the match, unlike LOADING above it and unlike every other
            # LEVEL_RESOLUTION route. A contest is a question about a LEVEL, so a
            # print matching no level has nothing to ask about and there is
            # nothing to lose by dropping it; the routes that RESOLVE a contest
            # go above their matches, because there a miss loses an answer.
            matched = self._match_level(event.price)
            if matched is not None:
                level_price, (role, zone_width_ticks) = matched
                self._record(
                    self.level_resolution.on_trade(
                        at=at,
                        side=event.side.value,
                        level_price=level_price,
                        level_role=role,
                        match_band_ticks=zone_width_ticks / 2,
                        min_contracts=LARGE_PRINT_MIN_CONTRACTS,
                        instant_regime=self.instant_regime,
                        confirmed_regime=self.confirmed_regime,
                    )
                )

    def _close_minute(self) -> None:
        assert self.open_minute is not None
        closed_at = datetime.fromtimestamp(
            (self.open_minute + 1) * _SECONDS_PER_MINUTE, tz=timezone.utc
        )
        self._record(
            self.stop_run_reclaim.on_bar(closed_at=closed_at, close=self._close_price)
        )
        # The close price is not passed on: BREAK_ACCEPT judges no close of its
        # own, because the tracker upstream already judged this one against the
        # value area as it stood. What the detector needs from a bar is the
        # stamp, so a run whose tape went quiet can still reach its deadline.
        self._record(self.break_accept.on_bar(closed_at=closed_at))
        # Same reason, one pattern along: a campaign nobody is adding to has no
        # next print to notice its deadline on, and an hour of silence is exactly
        # what EXPIRED is supposed to record.
        self._record(self.loading.on_bar(closed_at=closed_at))
        # And again: a level nobody answers has no next event of its own, and
        # fifteen quiet minutes is what EXPIRED is there to record.
        self._record(self.level_resolution.on_bar(closed_at=closed_at))
        # The only one of the five that needs the CLOSE as well as the stamp.
        # Both of its samples are minute closes, so the bar is not a heartbeat
        # here: it is the measurement, and the stamp on the row is the sample
        # point rather than this bar.
        self._record(
            self.flow_absorption.on_bar(closed_at=closed_at, close=self._close_price)
        )
        self._record(
            self.failed_auction.on_bar(
                ClosedBar(
                    at=datetime.fromtimestamp(
                        self.open_minute * _SECONDS_PER_MINUTE, tz=timezone.utc
                    ),
                    open=self._open_price,
                    high=self._high_price,
                    low=self._low_price,
                    close=self._close_price,
                    instant_regime=self.instant_regime,
                    confirmed_regime=self.confirmed_regime,
                )
            )
        )

    def _match_level(self, price: float) -> tuple[float, tuple[str, int]] | None:
        """The nearest level whose half-zone the break printed inside."""
        candidates = [
            (abs(price - level_price), level_price, meta)
            for level_price, meta in self.levels.items()
            if abs(price - level_price) <= meta[1] / 2 * self.tick_size
        ]
        if not candidates:
            return None
        _, level_price, meta = min(candidates, key=lambda item: (item[0], item[1]))
        return level_price, meta

    def _record(self, events: list[EpisodeEvent]) -> None:
        """Fan one detector's resolutions out to the row, the case and the tape.

        Gated as a whole rather than at ``record_episode`` alone. Every tape
        handler returns early while the seeder runs, so the gate looks total
        from outside; ``reset``, ``reset_daily`` and ``drain`` reach here past
        all of them, on candidates opened from live tape before the flag went
        up, and ``reseed_svi`` sets that flag on a WARM system after the daily
        session reset. Under the old split the store dropped the row while the
        other two consumers did not, which moved a case on tape the next
        restart replays - the exact double-count the store refuses the row to
        avoid - and wrote an ``episodes.emission_check`` line with no row to
        join it back to, into the shadow record P5 fits its threshold against.
        The gate sitting here rather than at the three call sites is also what
        makes a fourth lifecycle path inherit it instead of remembering it.
        ``record_episode`` keeps its own gate: it is the seam, and a second
        caller is not this function's to assume away.

        The row write is contained for the reason ``_feed_ledger`` gives for
        containing itself, one step upstream. An escape here costs every
        REMAINING event in the list its row, its case and its frame, which is a
        strictly worse failure than the one row that could not be queued.
        """
        if runtime_flags.SEEDING_ACTIVE:
            return
        with self._ledger_cycle():
            for event in events:
                try:
                    record_episode(event, batch_writer=self._batch_writer)
                except Exception:
                    logger.exception(
                        "episodes.record_failed",
                        instrument=self.instrument,
                        episode_type=event.episode_type,
                        side=event.side,
                    )
                self._feed_ledger(event)
                self._broadcast(event)

    def _broadcast(self, event: EpisodeEvent) -> None:
        """Put the resolved episode on the bus for the dashboard tape (P6).

        Last of the three, because it is the least durable: the row is the
        artifact, the ledger is the state, and this is a frame a client may or
        may not be connected to receive. Outside ``_feed_ledger``'s try/except
        on purpose, so a ledger fault cannot also take the tape down; the tape
        is what a misfiring detector gets diagnosed on.

        ``publish_sync`` because this is called from synchronous handlers. It
        drops the event with a warning when no loop is running, which is the
        right behaviour: the only caller with no loop is a test harness.
        """
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(event)

    @contextmanager
    def _ledger_cycle(self) -> Iterator[None]:
        """One inbound event, one ledger evaluation. C1 in D454.

        Re-entrant, so ``_record`` can hold one unconditionally and a handler
        making several calls still flushes once, at the outermost exit.
        """
        self._ledger_cycle_depth += 1
        try:
            yield
        finally:
            self._ledger_cycle_depth -= 1
            if self._ledger_cycle_depth == 0:
                self._flush_ledger()

    def _feed_ledger(self, event: EpisodeEvent) -> None:
        """Move the case and mark its side for the flush at the end of the cycle.

        Strictly AFTER the row, and contained. The row is the durable artifact
        and P3's whole product; the ledger is new and raises by design on an
        unknown episode type or an unknown side, and on a prior outside its
        range. ``EventBus`` catches a handler exception and calls
        ``logger.exception``, so an escape here WOULD leave a traceback - what
        it would also do is cost every remaining event in the same ``_record``
        list its row, and that is the failure shape this layer must not have.
        The bus's own logging does not give that property back.

        The side marked is the case ``filing_side`` names (D565), stamped with
        the NEWEST resolution seen in the cycle, the instant it is asked about.
        """
        if self.ledger is None:
            return
        try:
            self.ledger.observe(event)
            side = self.ledger.filing_side(event)
        except Exception:
            logger.exception(
                "episodes.ledger_failed",
                instrument=self.instrument,
                episode_type=event.episode_type,
                side=event.side,
            )
            return
        seen = self._ledger_pending.get(side)
        if seen is None or event.resolved_at > seen:
            self._ledger_pending[side] = event.resolved_at

    def _flush_ledger(self) -> None:
        """Log what moved and evaluate the gate, once per side per cycle.

        Separated from the observe above because an arm is irreversible and
        the evidence for it is not complete until the cycle is. C1 in D454.

        The two lines below are labelled with the LEDGER's instrument rather
        than the runner's, because they report the ledger's state and a line
        naming a retired contract is how a failed rebind becomes visible.

        The gate is evaluated and logged even though it is off. Without the log
        the shipped-and-off state is indistinguishable from not built, and P5
        has no shadow record to fit the threshold against.
        """
        pending, self._ledger_pending = self._ledger_pending, {}
        if self.ledger is None:
            return
        for side, at in pending.items():
            try:
                line = self.ledger.changelog(side, at)
                if line is not None:
                    logger.info(
                        "episodes.ledger_changed",
                        instrument=self.ledger.instrument,
                        change=line,
                    )
                decision = self.ledger.emission_check(
                    side, at, enabled=self._emission_enabled()
                )
                fresh = decision.fresh_confirmation
                logger.info(
                    "episodes.emission_check",
                    instrument=self.ledger.instrument,
                    side=decision.side,
                    emit=decision.emit,
                    enabled=decision.enabled,
                    conviction=round(decision.conviction, 4),
                    reason=decision.reason,
                    # The counterfactual. `emit`, `enabled` and `reason` are
                    # constants while the breaker is pulled, so without these a
                    # line says the gate ran and nothing about what it decided.
                    conviction_met=decision.conviction_met,
                    raw_conviction=round(decision.raw_conviction, 4),
                    threshold=decision.threshold,
                    fresh_type=fresh.episode_type if fresh is not None else None,
                    # The exchange stamp the decision was computed at, not the wall
                    # clock the processor stamps on the line. A line carries no
                    # episode id, so this is what joins it back to its row.
                    at=decision.at.isoformat(),
                )
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
            except Exception:
                logger.exception(
                    "episodes.ledger_failed",
                    instrument=self.instrument,
                    side=side,
                    at=at.isoformat(),
                )

    def _store_gate_decision(self, decision: EmissionDecision) -> None:
        """Queue the evaluation for the table beside the log line. EI-5b.

        Its own guard rather than the one wrapping the flush above, for two
        reasons the outer handler cannot give: a fault here would be labelled
        ``episodes.ledger_failed``, pointing a diagnosis at the ledger over a
        batch-writer fault, and it would skip ``_arm``, which is a diagnostic
        write costing a live emission.
        """
        ledger = self.ledger
        if ledger is None:
            return
        try:
            record_gate_decision(
                decision,
                instrument=ledger.instrument,
                decay_half_life_s=ledger.config.decay_half_life_s,
                batch_writer=self._batch_writer,
            )
        except Exception:
            logger.exception(
                "episodes.gate_record_failed",
                instrument=ledger.instrument,
                side=decision.side,
                at=decision.at.isoformat(),
            )

    def _arm(
        self, instrument: str, decision: EmissionDecision, changelog: str | None
    ) -> None:
        """Hand an armed decision to the delivery path. P7.

        Gated on ``emit``, which already folds the breaker in with both limbs;
        reading the breaker separately is how this becomes a firehose the first
        time somebody moves one of the other two. Inside ``_feed_ledger``'s
        try/except, unlike ``_broadcast``: an emission derived from a ledger
        that just faulted is nothing worth sending.
        """
        if not decision.emit or self._event_bus is None:
            return
        self._event_bus.publish_sync(
            EpisodeArmed(instrument=instrument, decision=decision, changelog=changelog)
        )
