"""Price-level monitor for synthetic iceberg tranche candidacy."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .....core.types import Side
from ...types import OrderAction, OrderActionType


@dataclass
class TrancheCandidateState:
    instrument: str
    order_id: int
    side: Side
    price: Decimal
    initial_visible_qty: int
    remaining_visible_qty: int
    arrival_timestamp_ns: int
    first_trade_timestamp_ns: int | None = None
    delete_timestamp_ns: int | None = None
    modified: bool = False


class PriceLevelMonitor:
    """Tracks per-order visible quantity and synthetic eligibility lifecycle."""

    def __init__(self) -> None:
        self._orders: dict[tuple[str, int], TrancheCandidateState] = {}

    def on_action(self, instrument: str, action: OrderAction) -> TrancheCandidateState | None:
        key = (instrument, action.order_id)

        if action.action == OrderActionType.NEW:
            if action.side is None:
                return None
            self._orders[key] = TrancheCandidateState(
                instrument=instrument,
                order_id=action.order_id,
                side=action.side,
                price=action.price,
                initial_visible_qty=action.volume,
                remaining_visible_qty=action.volume,
                arrival_timestamp_ns=action.timestamp_ns,
            )
            return self._orders[key]

        state = self._orders.get(key)
        if state is None:
            return None

        if action.action == OrderActionType.TRADE:
            if action.volume > 0:
                state.remaining_visible_qty = max(0, state.remaining_visible_qty - action.volume)
                if state.first_trade_timestamp_ns is None:
                    state.first_trade_timestamp_ns = action.timestamp_ns
            return state

        if action.action == OrderActionType.MODIFY:
            state.modified = True
            state.remaining_visible_qty = action.volume
            return state

        if action.action == OrderActionType.DELETE:
            state.delete_timestamp_ns = action.timestamp_ns
            return state

        return state

    def finalize(self, instrument: str, order_id: int) -> TrancheCandidateState | None:
        return self._orders.pop((instrument, order_id), None)

    def get(self, instrument: str, order_id: int) -> TrancheCandidateState | None:
        return self._orders.get((instrument, order_id))

    def reset(self) -> None:
        self._orders.clear()

    def drop_instrument(self, instrument: str) -> None:
        stale = [key for key in self._orders if key[0] == instrument]
        for key in stale:
            self._orders.pop(key, None)
