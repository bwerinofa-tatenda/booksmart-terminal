"""Generates synthetic MBO events for development and testing.

Produces realistic-looking gold futures data:
- Random walk price with configurable volatility
- Order book with configurable depth
- Trade events with configurable frequency and size distribution
- Periodic absorption events (large resting orders getting hit)
- Occasional liquidity sweeps

This lets you develop and test ALL downstream indicators end-to-end
before the Rithmic account is approved.
"""

from __future__ import annotations

import asyncio
import logging
import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import AsyncIterator

from ...core.active_instrument import get_active_instrument
from ...core.types import BBOEvent, OrderBookEvent, Side, TradeEvent
from ...products.registry import get_active_product
from ..base import BaseFeed

logger = logging.getLogger(__name__)


def _default_base_price() -> float:
    """Synthetic random-walk base = the active product's reference price (Δ2)."""
    return get_active_product().reference_price


def _default_tick_size() -> float:
    """Synthetic tick size = the active product's minimum price increment."""
    return get_active_product().tick_size


@dataclass
class SyntheticConfig:
    """Configuration for synthetic data generation."""

    # Instrument facts resolved at construction time from the active ProductSpec
    # (Δ2) so synthetic mode tracks the active product rather than a hardcoded
    # gold anchor. Callers may still pass explicit values to override.
    base_price: float = field(default_factory=_default_base_price)
    tick_size: float = field(default_factory=_default_tick_size)
    volatility: float = 0.5  # Price movement per second in ticks
    trade_frequency: float = 5.0  # Trades per second
    depth_levels: int = 10
    orders_per_level: int = 5
    absorption_probability: float = 0.02  # Per-second chance
    min_trade_size: int = 1
    max_trade_size: int = 20
    # Resolved at construction time via the active-instrument singleton so
    # synthetic mode tracks the same contract the rest of the runtime uses.
    # The provider's fallback chain (override → env → calendar) ensures a
    # value is always available — no bridge required.
    instrument: str = field(default_factory=get_active_instrument)


class SyntheticFeed(BaseFeed):
    """Generates synthetic gold futures MBO data through the BaseFeed interface.

    Simulates:
    - Continuous trade stream at configurable frequency
    - Order book with adds/mods/deletes to maintain depth
    - BBO updates on every price change
    - Occasional large-volume absorption events
    - Random walk price movement with mean-reversion tendency
    """

    def __init__(self, config: SyntheticConfig | None = None) -> None:
        self.config = config or SyntheticConfig()
        self._running = False
        self._connected = False
        self._subscribed_instruments: set[str] = set()
        self._price: float = self.config.base_price
        self._bid: float = self.config.base_price - self.config.tick_size
        self._ask: float = self.config.base_price
        self._order_counter: int = 0
        self._active_orders: dict[str, dict] = {}
        self._trade_count: int = 0

    async def connect(self) -> None:
        self._connected = True
        self._running = True
        # Seed the order book with initial depth
        logger.info("SyntheticFeed connected (base_price=%.2f)", self.config.base_price)

    async def disconnect(self) -> None:
        self._running = False
        self._connected = False
        logger.info("SyntheticFeed disconnected (trades_generated=%d)", self._trade_count)

    async def subscribe(self, instruments: list[str]) -> None:
        for inst in instruments:
            self._subscribed_instruments.add(inst)
            logger.info("SyntheticFeed subscribed: %s", inst)

    async def unsubscribe(self, instruments: list[str]) -> None:
        for inst in instruments:
            self._subscribed_instruments.discard(inst)

    async def stream(self) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent]:
        """Main generator: yields synthetic market events."""

        instrument = self.config.instrument

        # Seed initial order book
        async for event in self._seed_order_book(instrument):
            yield event

        interval = 1.0 / max(self.config.trade_frequency, 0.1)
        absorption_check_counter = 0

        while self._running:
            now = datetime.now(timezone.utc)

            # 1. Generate trade
            trade = self._generate_trade(instrument, now)
            yield trade
            self._trade_count += 1

            # 2. Update price & BBO
            self._update_price(trade)
            yield BBOEvent(
                instrument=instrument,
                timestamp=now,
                bid=self._bid,
                bid_size=random.randint(5, 50),
                ask=self._ask,
                ask_size=random.randint(5, 50),
            )

            # 3. Generate order book churn (random add/modify/delete)
            for ob_event in self._generate_ob_churn(instrument, now):
                yield ob_event

            # 4. Occasional absorption event (large trades at a level)
            absorption_check_counter += 1
            if absorption_check_counter >= self.config.trade_frequency:
                absorption_check_counter = 0
                if random.random() < self.config.absorption_probability:
                    async for abs_event in self._generate_absorption(instrument, now):
                        yield abs_event

            await asyncio.sleep(interval)

    def is_connected(self) -> bool:
        return self._connected and self._running

    def get_status(self) -> dict:
        return {
            "state": "STREAMING" if self.is_connected() else "DISCONNECTED",
            "connected": self.is_connected(),
            "warming_up": False,
            "feed_type": "synthetic",
            "base_price": self.config.base_price,
            "current_price": self._price,
            "trade_count": self._trade_count,
            "active_orders": len(self._active_orders),
            "subscribed": list(self._subscribed_instruments),
        }

    # ── Private generation methods ──────────────────────────────────────────

    def _next_order_id(self) -> str:
        self._order_counter += 1
        return f"SYN-{self._order_counter}"

    def _generate_trade(self, instrument: str, now: datetime) -> TradeEvent:
        """Generate a single trade event."""
        side = Side.BUY if random.random() > 0.5 else Side.SELL
        size = random.randint(self.config.min_trade_size, self.config.max_trade_size)

        # Weighted random: larger trades are rarer
        if random.random() < 0.1:
            size = random.randint(self.config.max_trade_size, self.config.max_trade_size * 3)

        price = self._ask if side == Side.BUY else self._bid

        return TradeEvent(
            instrument=instrument,
            exchange_timestamp=now,
            price=price,
            volume=size,
            side=side,
            trade_id=str(uuid.uuid4())[:8],
        )

    def _update_price(self, trade: TradeEvent) -> None:
        """Random walk price movement after a trade."""
        tick = self.config.tick_size
        # Price tends to move in direction of trade with some randomness
        direction = 1 if trade.side == Side.BUY else -1
        move_prob = 0.3 + (0.2 * direction * (1 if trade.volume > 10 else 0))
        if random.random() < abs(move_prob):
            self._price += direction * tick
        # Occasional larger moves
        if random.random() < 0.05:
            self._price += random.choice([-1, 1]) * tick * random.randint(1, 3)

        self._bid = self._price - tick
        self._ask = self._price

    def _generate_ob_churn(self, instrument: str, now: datetime) -> list[OrderBookEvent]:
        """Generate 1-3 random order book events (add/modify/delete)."""
        events = []
        n_events = random.randint(1, 3)

        for _ in range(n_events):
            action_roll = random.random()

            if action_roll < 0.4 or len(self._active_orders) < 20:
                # ADD new order
                oid = self._next_order_id()
                side = random.choice(["BUY", "SELL"])
                offset = random.randint(1, self.config.depth_levels)
                tick = self.config.tick_size
                if side == "BUY":
                    price = self._bid - offset * tick
                else:
                    price = self._ask + offset * tick
                size = random.randint(1, 30)
                self._active_orders[oid] = {
                    "price": price,
                    "side": side,
                    "size": size,
                }
                events.append(
                    OrderBookEvent(
                        instrument=instrument,
                        timestamp=now,
                        order_id=oid,
                        action="ADD",
                        side=side,
                        price=round(price, 2),
                        size=size,
                    )
                )

            elif action_roll < 0.7 and self._active_orders:
                # MODIFY existing order
                oid = random.choice(list(self._active_orders.keys()))
                order = self._active_orders[oid]
                new_size = max(1, order["size"] + random.randint(-5, 10))
                order["size"] = new_size
                events.append(
                    OrderBookEvent(
                        instrument=instrument,
                        timestamp=now,
                        order_id=oid,
                        action="MODIFY",
                        side=order["side"],
                        price=round(order["price"], 2),
                        size=new_size,
                    )
                )

            elif self._active_orders:
                # DELETE existing order
                oid = random.choice(list(self._active_orders.keys()))
                order = self._active_orders.pop(oid)
                events.append(
                    OrderBookEvent(
                        instrument=instrument,
                        timestamp=now,
                        order_id=oid,
                        action="DELETE",
                        side=order["side"],
                        price=round(order["price"], 2),
                        size=order["size"],
                    )
                )

        return events

    async def _generate_absorption(
        self, instrument: str, now: datetime
    ) -> AsyncIterator[TradeEvent]:
        """Generate a burst of trades at a single level (simulating absorption)."""
        side = random.choice([Side.BUY, Side.SELL])
        price = self._ask if side == Side.BUY else self._bid
        n_trades = random.randint(5, 15)
        logger.debug(
            "SyntheticFeed: absorption event (%s, %d trades at %.2f)",
            side.value,
            n_trades,
            price,
        )
        for _ in range(n_trades):
            size = random.randint(10, 50)
            yield TradeEvent(
                instrument=instrument,
                exchange_timestamp=now,
                price=price,
                volume=size,
                side=side,
                trade_id=str(uuid.uuid4())[:8],
            )
            await asyncio.sleep(0.01)  # Small gap between burst trades

    async def _seed_order_book(self, instrument: str) -> AsyncIterator[OrderBookEvent]:
        """Create initial order book depth."""
        now = datetime.now(timezone.utc)
        tick = self.config.tick_size

        for level in range(1, self.config.depth_levels + 1):
            for _ in range(self.config.orders_per_level):
                # Bid side
                oid = self._next_order_id()
                price = self._bid - (level - 1) * tick
                size = random.randint(5, 30)
                self._active_orders[oid] = {"price": price, "side": "BUY", "size": size}
                yield OrderBookEvent(
                    instrument=instrument,
                    timestamp=now,
                    order_id=oid,
                    action="ADD",
                    side="BUY",
                    price=round(price, 2),
                    size=size,
                )

                # Ask side
                oid = self._next_order_id()
                price = self._ask + (level - 1) * tick
                size = random.randint(5, 30)
                self._active_orders[oid] = {"price": price, "side": "SELL", "size": size}
                yield OrderBookEvent(
                    instrument=instrument,
                    timestamp=now,
                    order_id=oid,
                    action="ADD",
                    side="SELL",
                    price=round(price, 2),
                    size=size,
                )
