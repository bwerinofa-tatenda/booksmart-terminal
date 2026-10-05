"""Value-area acceptance: price left value and stayed (Q-VP.1).

A separate concern from the profile itself, so a separate module. The tracker
owns one piece of state, the current run of minute closes outside one edge, and
emits ValueAreaAcceptanceEvent the moment that run satisfies both halves of the
prior.

Why the minute clock rather than the trade clock: the prior is written in
closes, and a close is what separates acceptance from a wick through the edge.
The last trade of a minute is that minute's close for this instrument, and it
comes off the same tape that built the value area it is judged against, which
the bar feed's own aggregation does not guarantee.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime

from ...core.event_bus import EventBus
from ...core.types import TradeEvent, ValueAreaAcceptanceEvent, ValueAreaExcursionEvent
from .config import VolumeProfileConfig

logger = logging.getLogger(__name__)

_ValueArea = Callable[[], "tuple[float | None, float | None]"]

COUNT_RULES = ("minute", "beyond")


class ValueAreaAcceptanceTracker:
    """Counts consecutive minute closes outside one value-area edge."""

    def __init__(
        self,
        config: VolumeProfileConfig,
        event_bus: EventBus | None = None,
        *,
        value_area: _ValueArea,
        count_rule: str = "minute",
    ) -> None:
        if count_rule not in COUNT_RULES:
            raise ValueError(f"unknown count rule {count_rule!r}")
        self._count_rule = count_rule
        self._config = config
        self._event_bus = event_bus
        # Resolved once per minute close rather than once per trade, which is
        # the only reason this is a callable and not two arguments:
        # compute_value_area walks every occupied bin, and this tracker sits on
        # the live trade fan-out.
        self._value_area = value_area

        # The open minute, as an epoch-minute plus its running close and the
        # volume printed in it. None until the first trade. The close timestamp
        # is the print that turned out to be the close, rather than the minute
        # boundary it is arithmetic on, so the event is stamped at something
        # that actually happened on the tape.
        self._minute: int | None = None
        self._close_price: float = 0.0
        self._close_ts: datetime | None = None
        self._minute_volume: int = 0
        self._minute_prices: dict[float, int] = {}

        # The run: which edge it is outside, how many closes it holds, and the
        # volume built over those closes. Side is carried because a flip is a
        # new run, not a continuation of the old one at a different price.
        self._side: str | None = None
        self._closes: int = 0
        self._volume_outside: int = 0
        self._emitted: bool = False
        # The edge the run anchored to at its first close outside. The value
        # area moves minute to minute, so this is the only price the start and
        # the end of one run can agree on, and it is what the episode records as
        # its level. It also survives the boundary going away, which is the one
        # case where there is no current edge to fall back on.
        self._edge: float = 0.0

    def on_trade(self, trade: TradeEvent) -> None:
        minute = int(trade.exchange_timestamp.timestamp()) // 60
        if self._minute is None:
            self._minute = minute
        elif minute > self._minute:
            self._close_minute(trade.instrument)
            self._minute = minute
            self._close_price = 0.0
            self._close_ts = None
            self._minute_volume = 0
            self._minute_prices.clear()
        elif minute < self._minute:
            # Late or replayed print from a minute already closed. Counting it
            # would move a close that has been judged, so drop it.
            return

        volume = max(0, int(trade.volume))
        self._close_price = trade.price
        self._close_ts = trade.exchange_timestamp
        self._minute_volume += volume
        if self._count_rule == "beyond":
            self._minute_prices[trade.price] = self._minute_prices.get(trade.price, 0) + volume

    def reset_session(self) -> None:
        self._minute = None
        self._close_price = 0.0
        self._close_ts = None
        self._minute_volume = 0
        self._minute_prices.clear()
        self._clear_run()

    def _clear_run(self) -> None:
        """Drop the run silently. This is the SESSION boundary's route, and it
        is deliberately not the one the market's own routes take: a reset is not
        a verdict on the excursion, and publishing one would put a rejection in
        the log at the same time every day whatever the tape did."""
        self._side = None
        self._closes = 0
        self._volume_outside = 0
        self._emitted = False
        self._edge = 0.0

    def _end_run(self, instrument: str, val: float | None, vah: float | None) -> None:
        """End the run the way the MARKET ended it, publishing the failure.

        Only a run that never reached the prior is a rejection. One that was
        accepted and then came back inside has already produced its event, and a
        second one under the opposite name would make the column unreadable; its
        end is a decay question and belongs to the ledger.
        """
        if self._side is not None and not self._emitted:
            self._publish_excursion("REJECTED", instrument, self._side, val, vah)
        self._clear_run()

    def _close_minute(self, instrument: str) -> None:
        """Judge the minute that just ended against the settled value area."""
        try:
            val, vah = self._value_area()
        except Exception:  # pragma: no cover - defensive
            logger.debug("value area lookup failed", exc_info=True)
            return
        if val is None or vah is None:
            # No boundary means no inside and no outside. Drop the run rather
            # than carrying it across the gap: a value area that goes away and
            # comes back somewhere else did not keep this run alive.
            self._end_run(instrument, None, None)
            return

        close = self._close_price
        if close > vah:
            side, edge = "above", vah
        elif close < val:
            side, edge = "below", val
        else:
            self._end_run(instrument, val, vah)
            return

        started = side != self._side
        if started:
            # The old run dies before the new one is anchored, so the rejection
            # is published against the edge and the totals it actually held. A
            # flip is two events and they are not interchangeable.
            self._end_run(instrument, val, vah)
            self._side = side
            self._edge = edge
        self._closes += 1
        self._volume_outside += self._counted_volume(side, self._edge)
        if started:
            # After the counters, because the first close IS one close and some
            # volume, and a start reporting zero of each would describe a run
            # that has not happened yet.
            self._publish_excursion("STARTED", instrument, side, val, vah)

        if self._emitted:
            return
        if self._closes < self._config.acceptance_min_closes:
            return
        if self._volume_outside < self._config.acceptance_min_volume:
            return

        self._emitted = True
        self._publish(instrument, side, edge, close, val, vah)

    def _counted_volume(self, side: str, edge: float) -> int:
        """The minute's volume that counts toward the run's floor."""
        if self._count_rule == "minute":
            return self._minute_volume
        if side == "above":
            return sum(v for p, v in self._minute_prices.items() if p > edge)
        return sum(v for p, v in self._minute_prices.items() if p < edge)

    def _publish_excursion(
        self,
        kind: str,
        instrument: str,
        side: str,
        val: float | None,
        vah: float | None,
    ) -> None:
        if self._event_bus is None or self._close_ts is None:
            return
        self._event_bus.publish_sync(
            ValueAreaExcursionEvent(
                instrument=instrument,
                timestamp=self._close_ts,
                kind=kind,
                side=side,
                edge_price=self._edge,
                close_price=self._close_price,
                closes=self._closes,
                volume_outside=self._volume_outside,
                value_area_low=val,
                value_area_high=vah,
                min_closes=self._config.acceptance_min_closes,
                min_volume=self._config.acceptance_min_volume,
            )
        )

    def _publish(
        self,
        instrument: str,
        side: str,
        edge: float,
        close: float,
        val: float,
        vah: float,
    ) -> None:
        if self._event_bus is None or self._close_ts is None:
            return
        self._event_bus.publish_sync(
            ValueAreaAcceptanceEvent(
                instrument=instrument,
                timestamp=self._close_ts,
                side=side,
                edge_price=edge,
                close_price=close,
                consecutive_closes=self._closes,
                volume_outside=self._volume_outside,
                value_area_low=val,
                value_area_high=vah,
                min_closes=self._config.acceptance_min_closes,
                min_volume=self._config.acceptance_min_volume,
            )
        )
