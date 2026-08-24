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

from datetime import datetime, timezone

from booksmart.core import runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)

from .detectors.stop_run_reclaim import StopRunReclaimDetector
from .events import EpisodeEvent
from .store import _BatchWriter, record_episode

_SECONDS_PER_MINUTE = 60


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
        batch_writer: _BatchWriter | None,
    ) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self._batch_writer = batch_writer
        self.detector = StopRunReclaimDetector(
            instrument=instrument, tick_size=tick_size, near_max_ticks=near_max_ticks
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
        self._close_price: float = 0.0
        self._close_at: datetime | None = None

    def reset(self, new_instrument: str | None = None, *, at: datetime | None = None) -> None:
        """Contract roll, called from the same listener that resets the heatmap.

        The runner mirrors the level grid, and ``heatmap.reset`` drops
        ``_known_resting_prices`` outright without publishing a ``LEVEL_REMOVED``
        for any of them, so a mirror left alone matches a break on the new
        contract against a shelf that belonged to the retired one. The instrument
        is stamped on the row, so the rebind is load-bearing too.
        """
        self._record(
            self.detector.reset(
                at=at or datetime.now(timezone.utc), new_instrument=new_instrument
            )
        )
        if new_instrument is not None:
            self.instrument = new_instrument
        self.levels.clear()
        self.instant_regime = ""
        self.confirmed_regime = ""
        self.open_minute = None
        self._close_price = 0.0
        self._close_at = None

    def reset_daily(self) -> None:
        """CME session boundary, called from the same place as
        ``heatmap.reset_daily``, which clears the level structures with no
        removal published for any of them.

        Only the levels. The boundary does not reset SVI, so the regime pair
        carries across it, and a candidate holds its own level price, so its
        reclaim can still legitimately arrive inside the window.
        """
        self.levels.clear()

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
        self._record(self.detector.reset(at=at or datetime.now(timezone.utc)))

    def subscribe(self, event_bus: EventBus) -> None:
        """Wire every stream a break needs. Nothing is published back: the only
        thing this layer emits is the row."""
        event_bus.subscribe(LiquidityKeyLevelEvent, self.on_key_level)
        event_bus.subscribe(SVIUpdate, self.on_svi_update)
        event_bus.subscribe(SweepEvent, self.on_sweep)
        event_bus.subscribe(LiquidityMarkerEvent, self.on_marker)
        event_bus.subscribe(AbsorptionEvent, self.on_absorption)
        event_bus.subscribe(TradeEvent, self.on_trade)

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

    def on_sweep(self, event: SweepEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        matched = self._match_level(event.price_level)
        if matched is None:
            return
        level_price, (role, zone_width_ticks) = matched
        self._record(
            self.detector.on_sweep(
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

    def on_marker(self, event: LiquidityMarkerEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        self._record(
            self.detector.on_marker(
                at=event.timestamp,
                state=event.marker_state,
                price_level=event.price_level,
                side=event.side,
            )
        )

    def on_absorption(self, event: AbsorptionEvent) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
        # `absorbing_side` is nullable on the event and on the stored row, and a
        # side that is not known cannot be the defending one.
        side = event.absorbing_side.value if event.absorbing_side is not None else ""
        self._record(
            self.detector.on_absorption(
                at=event.timestamp, price_level=event.price_level, absorbing_side=side
            )
        )

    def on_trade(self, event: TradeEvent) -> None:
        """Track the open minute and close it when the tape rolls past it."""
        if runtime_flags.SEEDING_ACTIVE:
            return
        at = event.exchange_timestamp
        minute = int(at.timestamp()) // _SECONDS_PER_MINUTE
        if self.open_minute is None:
            self.open_minute = minute
        elif minute > self.open_minute:
            self._close_minute()
            self.open_minute = minute
        elif minute < self.open_minute:
            # A late or replayed print from a minute already judged. Counting it
            # would move a close the detector has acted on.
            return
        if self._close_at is not None and at < self._close_at:
            # The same rule one level finer, and the minute check above cannot
            # reach it: this print belongs to the OPEN minute and is merely out
            # of order inside it. The close is the last print by STAMP, not the
            # last to arrive, because the bus promises no order and taking the
            # arrival closes the minute at a price it did not finish at.
            return
        self._close_at = at
        self._close_price = event.price

    def _close_minute(self) -> None:
        assert self.open_minute is not None
        closed_at = datetime.fromtimestamp(
            (self.open_minute + 1) * _SECONDS_PER_MINUTE, tz=timezone.utc
        )
        self._record(self.detector.on_bar(closed_at=closed_at, close=self._close_price))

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
        for event in events:
            record_episode(event, batch_writer=self._batch_writer)
