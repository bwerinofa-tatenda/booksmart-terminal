"""Dormant synthetic iceberg detector controller."""

from __future__ import annotations

from ...config import IcebergConfig
from ...types import (
    IcebergStatus,
    MatchEvent,
    OrderActionType,
    SyntheticIceberg,
    SyntheticInFlightSnapshot,
)
from .candidate_ingester import CandidateIngester, RecentDeletePool
from .chain_enumerator import ChainEnumerator
from .dag_lifecycle_controller import CompletionDetector
from .price_level_monitor import PriceLevelMonitor
from .synthetic_iceberg_emitter import SyntheticIcebergEmitter
from .tranche_dag_builder import TrancheDAGBuilder


class SyntheticIcebergDetectorController:
    """Coordinates synthetic candidate ingestion, DAG linking, and terminal emission."""

    def __init__(self, *, config: IcebergConfig | None = None) -> None:
        self._config = config or IcebergConfig()
        self._monitor = PriceLevelMonitor()
        self._recent_delete_pool = RecentDeletePool()
        self._ingester = CandidateIngester(
            monitor=self._monitor,
            recent_delete_pool=self._recent_delete_pool,
        )
        self._dag_builder = TrancheDAGBuilder(
            dt_ns=self._config.dt_ns,
            recent_delete_pool=self._recent_delete_pool,
        )
        self._chain_enumerator = ChainEnumerator(max_chains=self._config.synthetic_max_chains)
        self._completion = CompletionDetector(dt_ns=self._config.dt_ns)
        self._emitter = SyntheticIcebergEmitter(
            dag_builder=self._dag_builder,
            chain_enumerator=self._chain_enumerator,
        )

    def on_match_event(self, event: MatchEvent) -> tuple[SyntheticIceberg, ...]:
        emitted: list[SyntheticIceberg] = []

        candidates = self._ingester.ingest(event)
        for candidate in candidates:
            self._dag_builder.ingest_candidate(candidate)

        for outcome in self._ingester.drain_delete_outcomes():
            self._dag_builder.mark_delete(
                outcome.instrument,
                outcome.order_id,
                outcome.timestamp_ns,
                cancelled=outcome.cancelled,
            )

        for action in event.actions:
            if action.action != OrderActionType.MODIFY or action.order_id == 0:
                continue
            self._dag_builder.mark_delete(
                event.instrument,
                action.order_id,
                action.timestamp_ns,
                cancelled=True,
            )

        emitted.extend(self._tick_lifecycle(event.end_timestamp_ns))
        self._recent_delete_pool.trim(event.end_timestamp_ns - self._config.dt_ns)
        return tuple(emitted)

    def reset(self) -> None:
        self._monitor.reset()
        self._recent_delete_pool.reset()
        self._ingester.reset()
        self._dag_builder.reset()

    def drop_instrument(self, instrument: str) -> None:
        # Invalidate all in-flight synthetic state for an instrument (e.g. on a sequence gap).
        self._monitor.drop_instrument(instrument)
        self._recent_delete_pool.drop_instrument(instrument)
        self._ingester.drop_pending_outcomes(instrument)
        self._dag_builder.drop_instrument(instrument)

    def flush(self, timestamp_ns: int) -> tuple[SyntheticIceberg, ...]:
        return tuple(self._tick_lifecycle(timestamp_ns))

    def active_snapshots(self) -> tuple[SyntheticInFlightSnapshot, ...]:
        snapshots = [
            self._emitter.snapshot(component)
            for component in self._dag_builder.active_components()
            if component.node_states
        ]
        snapshots.sort(key=lambda item: item.iceberg_id)
        return tuple(snapshots)

    def _tick_lifecycle(self, timestamp_ns: int) -> list[SyntheticIceberg]:
        emitted: list[SyntheticIceberg] = []
        to_remove: list[str] = []

        for component in self._dag_builder.active_components():
            decision = self._completion.evaluate(component, timestamp_ns)

            if decision.cancelled:
                record = self._emitter.emit(
                    component,
                    status=IcebergStatus.CANCELLED,
                    dt_ns=self._config.dt_ns,
                )
                if record is not None:
                    emitted.append(record)
                to_remove.append(component.component_id)
                continue

            if decision.complete:
                record = self._emitter.emit(
                    component,
                    status=IcebergStatus.COMPLETE,
                    dt_ns=self._config.dt_ns,
                )
                if record is not None:
                    emitted.append(record)
                to_remove.append(component.component_id)

        for component_id in to_remove:
            self._dag_builder.pop_component(component_id)

        return emitted
