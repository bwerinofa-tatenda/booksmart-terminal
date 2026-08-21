"""MBO order book — tracks individual orders and aggregated levels.

Built from MBO events (order ADD/MODIFY/DELETE). Maintains two views:
1. Order-level: individual order tracking
2. Level-level: aggregated for indicators
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable

from ...core.types import BBO, AggregatedLevel, Order, OrderBookEvent

logger = logging.getLogger(__name__)

_MBP_CLEAR = 1
_MBP_NO_BOOK = 2
_MBP_SNAPSHOT = 3
_MBP_BEGIN = 4
_MBP_MIDDLE = 5
_MBP_END = 6


class SeedState(str, Enum):
    """Whether the book's contents can be trusted as a complete image.

    Three states, not two, because a book that has been reset and is being
    rebuilt from deltas is neither complete nor empty, and a renderer has to
    treat it differently from both.
    """

    SEEDED = "SEEDED"
    UNSEEDED = "UNSEEDED"
    UNCONFIRMED = "UNCONFIRMED"


# How long a reset book waits for a snapshot before it is called UNCONFIRMED
# rather than merely UNSEEDED. Sized from the measured 0.6 s to 23.6 s seed
# latency, clearing the measured worst case by 27 percent. NOT MEASURED AND IT
# MATTERS: that range is a handful of observations, so this is a defensible
# starting value and not a calibrated one.
SEED_WAIT_SECONDS = 30.0


class OrderBook:
    """MBO order book with order-level and aggregated-level views.

    Thread safety: All mutations happen on a single async task (the feed
    processing loop), so no locking is needed.

    MUST be cleared and rebuilt from scratch after reconnection.
    """

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._levels: dict[tuple[float, str], AggregatedLevel] = {}
        self._level_updated_mono: dict[tuple[float, str], float] = {}
        self._bbo: BBO | None = None
        self._sequence: int = 0
        self._mbp_batch_active: bool = False
        self._mbp_batch_bids: dict[float, int] = {}
        self._mbp_batch_asks: dict[float, int] = {}
        # Set by the first MBP message of any kind and never reset, including by
        # clear(). It records that this FEED has an MBP source, which is a
        # property of the feed rather than of the book's current contents, so a
        # reconnect must not reopen the collision window described below.
        self._has_mbp_source: bool = False

        # Seed state. _seeded is the authority on whether a snapshot image has
        # been consumed and nothing has reset the book since. _unseeded_since
        # is the monotonic stamp of the most recent reset, and is None while
        # seeded and on a book that has never been reset at all. That second
        # case is the window between construction and the first subscribe,
        # which issues the explicit mark_unseeded() that starts the clock.
        self._seeded: bool = False
        self._unseeded_since: float | None = None
        # Counts this book's own seeds. It is NOT the connection generation
        # from POC D10's trigger 5, which is not implemented: that needs a new
        # key on the bridge's NormalizedTick DTO and is its own operator
        # decision. Consequence, stated rather than hidden: a bridge-internal
        # Rithmic reconnect leaves the book stamped SEEDED on stale contents
        # until the fresh subscribe's image arrives, measured at about 0.79 s
        # and bounded at 23.6 s.
        self._seed_generation: int = 0

    def process_mbo_event(self, event: OrderBookEvent) -> None:
        """Process a single MBO event. Updates both order and level views.

        The level view is skipped entirely once an MBP source has been seen.
        _update_level applies a DELTA and _set_mbp_level writes an ABSOLUTE, both
        keyed on (price, side) in self._levels, so on a feed carrying both an MBO
        ADD inflates a level MBP owns and an MBO DELETE removes a price that
        still has size resting on it. Simulator feeds emit no MBP at all, so
        there the flag stays False and this path keeps building the book.
        """
        if self._has_mbp_source:
            return

        self._sequence += 1

        if event.action == "ADD":
            order = Order(
                order_id=event.order_id,
                price=event.price,
                size=event.size,
                side=event.side,
                sequence=self._sequence,
                timestamp=event.timestamp,
            )
            self._orders[event.order_id] = order
            self._update_level(event.price, event.side, +event.size, +1)

        elif event.action == "MODIFY":
            old_order = self._orders.get(event.order_id)
            if old_order:
                size_delta = event.size - old_order.size
                old_order.size = event.size
                old_order.sequence = self._sequence
                # No order arrives or leaves on a MODIFY, whichever way the size
                # moved, so the count delta is zero and not the delta's sign.
                self._update_level(old_order.price, old_order.side, size_delta, 0)
            else:
                # Order not found — may have been cleared on reconnect
                logger.debug("MODIFY for unknown order %s, treating as ADD", event.order_id)
                add_event = OrderBookEvent(
                    instrument=event.instrument,
                    timestamp=event.timestamp,
                    order_id=event.order_id,
                    action="ADD",
                    side=event.side,
                    price=event.price,
                    size=event.size,
                )
                self.process_mbo_event(add_event)

        elif event.action == "DELETE":
            old_order = self._orders.pop(event.order_id, None)
            if old_order:
                self._update_level(old_order.price, old_order.side, -old_order.size, -1)

    def _update_level(
        self, price: float, side: str, size_delta: int, order_delta: int
    ) -> None:
        """Apply one order's effect to its aggregated level.

        ``order_delta`` is passed by the caller rather than inferred from the
        sign of ``size_delta``. The two are not the same thing: a MODIFY moves
        size without any order arriving or leaving, so inferring the count from
        the size made a shrinking order look like a cancellation and a growing
        one look like a new arrival.
        """
        key = (price, side)
        level = self._levels.get(key)
        if level is None:
            if size_delta > 0:
                self._levels[key] = AggregatedLevel(
                    price=price,
                    side=side,
                    total_size=size_delta,
                    # A level that holds size holds at least one order, so the
                    # floor of 1 covers a MODIFY that reaches a level the book
                    # has lost track of.
                    order_count=max(order_delta, 1),
                )
                self._level_updated_mono[key] = time.monotonic()
            return
        level.total_size += size_delta
        level.order_count = max(0, level.order_count + order_delta)
        # Clean up empty levels
        if level.total_size <= 0:
            del self._levels[key]
            self._level_updated_mono.pop(key, None)
        else:
            self._level_updated_mono[key] = time.monotonic()

    def update_bbo(self, bbo_event) -> None:
        """Update BBO from a BBOEvent or raw payload."""
        if isinstance(bbo_event, BBO):
            self._bbo = bbo_event
        else:
            self._bbo = BBO(
                bid=bbo_event.bid if hasattr(bbo_event, "bid") else bbo_event.bid_price,
                bid_size=bbo_event.bid_size,
                ask=bbo_event.ask if hasattr(bbo_event, "ask") else bbo_event.ask_price,
                ask_size=bbo_event.ask_size,
                timestamp=bbo_event.timestamp,
            )

    def clear(self) -> None:
        """Clear all state. Called on reconnection."""
        self._orders.clear()
        self._levels.clear()
        self._level_updated_mono.clear()
        self._bbo = None
        self._sequence = 0
        self._mbp_batch_active = False
        self._mbp_batch_bids.clear()
        self._mbp_batch_asks.clear()
        # _has_mbp_source is deliberately NOT reset here. See __init__.
        self.mark_unseeded()
        logger.info("Order book cleared (reconnection)")

    # ── Seed state ──────────────────────────────────────────────────────────

    def is_seeded(self) -> bool:
        """True when a snapshot image has been consumed and nothing reset it."""
        return self._seeded

    def seed_state(self, now_mono: float | None = None) -> SeedState:
        """Which of the three states the book is in right now.

        Derived from the current condition on every call, never latched. A latch
        is what made a book that lost its seed at the daily break stay
        UNCONFIRMED for the rest of the session, because the reopen's snapshot
        could no longer move it back.
        """
        if self._seeded:
            return SeedState.SEEDED
        if self._unseeded_since is None:
            # Nothing has reset this book, so no wait has started and there is
            # nothing to time the escalation from.
            return SeedState.UNSEEDED
        now = time.monotonic() if now_mono is None else now_mono
        if now - self._unseeded_since >= SEED_WAIT_SECONDS:
            return SeedState.UNCONFIRMED
        return SeedState.UNSEEDED

    def mark_unseeded(self) -> None:
        """Record that the book's contents are no longer a confirmed image.

        This moves the flag and NOTHING else. Clearing the shared book would
        blank it for the analytics pipeline for up to the measured 23.6 s and
        emit spurious level-removal events on the live signal path, so the
        triggers that are not themselves a clear must not clear.
        """
        self._seeded = False
        self._unseeded_since = time.monotonic()

    def replace_mbp_levels(
        self,
        bids: list[tuple[float, int]],
        asks: list[tuple[float, int]],
        update_type: int = 0,
    ) -> None:
        """Apply MBP updates to aggregated-level state.

        Rithmic MBP can publish clear/no-book control messages and grouped
        begin/middle/end delta sequences. We apply deltas in-place so one-sided
        updates do not wipe out the opposite side.
        """
        # Any MBP message proves the source, including an empty snapshot or a
        # bare clear, so this is set before the branches rather than inside
        # _set_mbp_level. From here on MBO no longer writes the level view.
        self._has_mbp_source = True
        self._sequence += 1

        if update_type in (_MBP_CLEAR, _MBP_NO_BOOK):
            self._levels.clear()
            self._level_updated_mono.clear()
            self._mbp_batch_active = False
            self._mbp_batch_bids.clear()
            self._mbp_batch_asks.clear()
            # This branch returns without going through clear(), so it carries
            # its own unseed. Rithmic's "book cleared" and "no book exists"
            # control messages both leave contents that are not an image.
            self.mark_unseeded()
            return

        if update_type == _MBP_SNAPSHOT:
            # A snapshot is a COMPLETE book image, measured as one message
            # carrying both sides on two instruments 84x apart in depth. Any
            # price absent from it no longer exists, and a delete needs an
            # explicit size-0 message for that exact price, which will never
            # arrive for a price that is gone. So replace, do not merge. Any
            # batch still open belongs to the pre-reconnect book and is stale.
            self._levels.clear()
            self._level_updated_mono.clear()
            self._mbp_batch_active = False
            self._mbp_batch_bids.clear()
            self._mbp_batch_asks.clear()
            self._apply_mbp_updates(bids, asks)
            # The image is the ONLY thing that seeds the book, which is why the
            # assignment lives inside this branch rather than beside
            # _has_mbp_source above: every other MBP message is a delta and a
            # delta cannot say the book is complete.
            self._seeded = True
            self._unseeded_since = None
            self._seed_generation += 1
            return

        if self._mbp_batch_active and update_type not in (_MBP_BEGIN, _MBP_MIDDLE, _MBP_END):
            self._apply_mbp_updates(self._mbp_batch_bids.items(), self._mbp_batch_asks.items())
            self._mbp_batch_active = False
            self._mbp_batch_bids.clear()
            self._mbp_batch_asks.clear()

        if update_type == _MBP_BEGIN:
            self._mbp_batch_active = True
            self._mbp_batch_bids.clear()
            self._mbp_batch_asks.clear()
            self._merge_mbp_batch(self._mbp_batch_bids, bids)
            self._merge_mbp_batch(self._mbp_batch_asks, asks)
            return

        if update_type == _MBP_MIDDLE:
            if not self._mbp_batch_active:
                self._mbp_batch_active = True
            self._merge_mbp_batch(self._mbp_batch_bids, bids)
            self._merge_mbp_batch(self._mbp_batch_asks, asks)
            return

        if update_type == _MBP_END and self._mbp_batch_active:
            self._merge_mbp_batch(self._mbp_batch_bids, bids)
            self._merge_mbp_batch(self._mbp_batch_asks, asks)
            self._apply_mbp_updates(self._mbp_batch_bids.items(), self._mbp_batch_asks.items())
            self._mbp_batch_active = False
            self._mbp_batch_bids.clear()
            self._mbp_batch_asks.clear()
            return

        if self._mbp_batch_active:
            self._merge_mbp_batch(self._mbp_batch_bids, bids)
            self._merge_mbp_batch(self._mbp_batch_asks, asks)
            return

        self._apply_mbp_updates(bids, asks)

    def _merge_mbp_batch(
        self,
        target: dict[float, int],
        levels: Iterable[tuple[float, int]],
    ) -> None:
        for price, size in levels:
            if price <= 0:
                continue
            target[price] = size

    def _apply_mbp_updates(
        self,
        bids: Iterable[tuple[float, int]],
        asks: Iterable[tuple[float, int]],
    ) -> None:
        for price, size in bids:
            self._set_mbp_level(price, "BUY", size)

        for price, size in asks:
            self._set_mbp_level(price, "SELL", size)

    def _set_mbp_level(self, price: float, side: str, size: int) -> None:
        if price <= 0:
            return

        key = (price, side)
        if size <= 0:
            self._levels.pop(key, None)
            self._level_updated_mono.pop(key, None)
            return

        self._levels[key] = AggregatedLevel(price=price, side=side, total_size=size, order_count=1)
        self._level_updated_mono[key] = time.monotonic()

    # ── Query methods (used by indicators) ──────────────────────────────────

    def get_depth(self, n_levels: int = 10) -> dict:
        """Get top N levels per side, sorted by price."""
        bids = sorted(
            [lv for (p, s), lv in self._levels.items() if s == "BUY"],
            key=lambda x: -x.price,
        )[:n_levels]
        asks = sorted(
            [lv for (p, s), lv in self._levels.items() if s == "SELL"],
            key=lambda x: x.price,
        )[:n_levels]
        return {"bids": bids, "asks": asks}

    def get_resting_levels(self) -> list[tuple[float, str, int, float]]:
        """Return (price, side, size, age_seconds) for every resting level.

        Age is seconds since the level was last written (monotonic). Levels
        without a recorded stamp fall back to ``0.0``.
        """
        now_mono = time.monotonic()
        result: list[tuple[float, str, int, float]] = []
        for (price, side), level in self._levels.items():
            stamp = self._level_updated_mono.get((price, side))
            age = (now_mono - stamp) if stamp is not None else 0.0
            result.append((price, side, level.total_size, age))
        return result

    def get_bbo(self) -> BBO | None:
        return self._bbo

    def best_bid_ask(self) -> tuple[float | None, float | None]:
        """The touch, walked once per side with no sort.

        ``get_depth(1)`` answers the same question by sorting both whole sides
        and taking one level off each, which is O(n log n) for an O(n) question.
        That is fine at the depth cadence it was written for and wrong at the
        heatmap's column cadence, which reads the touch 20 times a second.
        """
        bid = max((price for price, side in self._levels if side == "BUY"), default=None)
        ask = min((price for price, side in self._levels if side == "SELL"), default=None)
        return bid, ask

    def get_level_volume(self, price: float, side: str) -> int:
        level = self._levels.get((price, side))
        return level.total_size if level else 0

    def get_total_depth(self, side: str) -> int:
        return sum(lv.total_size for (_, s), lv in self._levels.items() if s == side)

    def level_count(self) -> int:
        return len(self._levels)

    def order_count(self) -> int:
        return len(self._orders)

    def get_snapshot(self) -> dict:
        """Full snapshot for liquidity marker sliding window."""
        return {
            "timestamp": datetime.now(timezone.utc),
            "bbo": self._bbo,
            "levels": {f"{p}:{s}": lv.total_size for (p, s), lv in self._levels.items()},
        }
