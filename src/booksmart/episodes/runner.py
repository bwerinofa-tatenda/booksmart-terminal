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

Seeding drops the INPUT rather than the row. Suppressing at the store alone
would leave a candidate opened from replayed tape in flight, to resolve into a
live row once seeding ended; the seeder replays a bounded recent window on every
restart, so that row would double-count the same base rate.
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
        if runtime_flags.SEEDING_ACTIVE:
            return
        if event.event_type == "LEVEL_REMOVED":
            self.levels.pop(event.price_zone, None)
            return
        self.levels[event.price_zone] = (event.role, event.zone_width_ticks)

    def on_svi_update(self, event: SVIUpdate) -> None:
        if runtime_flags.SEEDING_ACTIVE:
            return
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
        minute = int(event.exchange_timestamp.timestamp()) // _SECONDS_PER_MINUTE
        if self.open_minute is None:
            self.open_minute = minute
        elif minute > self.open_minute:
            self._close_minute()
            self.open_minute = minute
        elif minute < self.open_minute:
            # A late or replayed print from a minute already judged. Counting it
            # would move a close the detector has acted on.
            return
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
