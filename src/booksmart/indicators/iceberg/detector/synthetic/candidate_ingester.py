"""Synthetic tranche candidate ingestion and recent-delete pooling."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .....core.types import Side
from ...types import MatchEvent, OrderActionType
from .price_level_monitor import PriceLevelMonitor, TrancheCandidateState


@dataclass
class RecentDeleteCandidate:
    instrument: str
    order_id: int
    side: Side
    price: Decimal
    volume: int
    delete_timestamp_ns: int
    has_child: bool = False


@dataclass(frozen=True)
class DeleteOutcome:
    instrument: str
    order_id: int
    timestamp_ns: int
    cancelled: bool


class RecentDeletePool:
    """Stores recently deleted/fully-traded tranche candidates for parent linking."""

    def __init__(self) -> None:
        self._by_key: dict[tuple[str, Decimal, int, Side], list[RecentDeleteCandidate]] = {}

    def add(self, candidate: RecentDeleteCandidate) -> None:
        key = (candidate.instrument, candidate.price, candidate.volume, candidate.side)
        self._by_key.setdefault(key, []).append(candidate)

    def query(
        self,
        *,
        instrument: str,
        price: Decimal,
        volume: int,
        side: Side,
        child_timestamp_ns: int,
        dt_ns: int,
    ) -> tuple[RecentDeleteCandidate, ...]:
        key = (instrument, price, volume, side)
        rows = self._by_key.get(key, [])
        eligible = [
            row
            for row in rows
            if not row.has_child and 0 <= child_timestamp_ns - row.delete_timestamp_ns <= dt_ns
        ]
        return tuple(eligible)

    def reset(self) -> None:
        self._by_key.clear()

    def drop_instrument(self, instrument: str) -> None:
        stale = [key for key in self._by_key if key[0] == instrument]
        for key in stale:
            self._by_key.pop(key, None)

    def trim(self, cutoff_timestamp_ns: int) -> None:
        for key, rows in list(self._by_key.items()):
            rows[:] = [row for row in rows if row.delete_timestamp_ns >= cutoff_timestamp_ns]
            if not rows:
                self._by_key.pop(key, None)


class CandidateIngester:
    """Converts match events into synthetic new/delete candidate updates."""

    def __init__(self, *, monitor: PriceLevelMonitor, recent_delete_pool: RecentDeletePool) -> None:
        self._monitor = monitor
        self._recent_delete_pool = recent_delete_pool
        self._delete_outcomes: list[DeleteOutcome] = []

    def ingest(self, event: MatchEvent) -> tuple[TrancheCandidateState, ...]:
        new_candidates: list[TrancheCandidateState] = []

        for action in event.actions:
            if action.order_id == 0:
                continue

            state = self._monitor.on_action(event.instrument, action)
            if action.action == OrderActionType.NEW and state is not None and not state.modified:
                new_candidates.append(state)

            if action.action == OrderActionType.DELETE:
                final = self._monitor.finalize(event.instrument, action.order_id)
                if final is None:
                    continue

                self._delete_outcomes.append(
                    DeleteOutcome(
                        instrument=event.instrument,
                        order_id=final.order_id,
                        timestamp_ns=action.timestamp_ns,
                        cancelled=final.remaining_visible_qty > 0,
                    )
                )

                if final.modified:
                    continue
                if final.side is None:
                    continue

                self._recent_delete_pool.add(
                    RecentDeleteCandidate(
                        instrument=event.instrument,
                        order_id=final.order_id,
                        side=final.side,
                        price=final.price,
                        volume=final.initial_visible_qty,
                        delete_timestamp_ns=action.timestamp_ns,
                    )
                )

        return tuple(new_candidates)

    def reset(self) -> None:
        self._delete_outcomes.clear()

    def drop_pending_outcomes(self, instrument: str) -> None:
        self._delete_outcomes = [o for o in self._delete_outcomes if o.instrument != instrument]

    def drain_delete_outcomes(self) -> tuple[DeleteOutcome, ...]:
        outcomes = tuple(self._delete_outcomes)
        self._delete_outcomes.clear()
        return outcomes
