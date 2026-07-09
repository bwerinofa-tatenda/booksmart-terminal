"""Synthetic iceberg emitter from terminal component state."""

from __future__ import annotations

from ...types import IcebergStatus, SyntheticIceberg, SyntheticInFlightSnapshot
from .chain_enumerator import ChainEnumerator
from .tranche_dag_builder import ComponentState, TrancheDAGBuilder


class SyntheticIcebergEmitter:
    """Builds immutable synthetic iceberg records from DAG components."""

    def __init__(self, *, dag_builder: TrancheDAGBuilder, chain_enumerator: ChainEnumerator) -> None:
        self._dag_builder = dag_builder
        self._chain_enumerator = chain_enumerator

    def emit(self, component: ComponentState, *, status: IcebergStatus, dt_ns: int) -> SyntheticIceberg | None:
        tree = self._dag_builder.build_tree(component)
        chains = self._chain_enumerator.enumerate_chains(tree)
        if not chains:
            return None

        aggregated = self._chain_enumerator.aggregate_totals(tree, component.peak_size)
        if not aggregated:
            return None

        start_timestamp_ns = min(node.arrival_timestamp_ns for node in tree.nodes.values())
        end_timestamp_ns = max(
            (node.delete_timestamp_ns or node.arrival_timestamp_ns) for node in tree.nodes.values()
        )

        iceberg_id = component.iceberg_id or (
            f"{component.instrument}:synth:{tree.root_order_ids[0] if tree.root_order_ids else 0}"
        )

        return SyntheticIceberg(
            iceberg_id=iceberg_id,
            instrument=component.instrument,
            side=component.side,
            price=component.price,
            peak_size=component.peak_size,
            tranche_tree=tree,
            aggregated_totals=aggregated,
            status=status,
            dt_parameter_ns=dt_ns,
            start_timestamp_ns=start_timestamp_ns,
            end_timestamp_ns=end_timestamp_ns,
        )

    def snapshot(self, component: ComponentState) -> SyntheticInFlightSnapshot:
        tree = self._dag_builder.build_tree(component)
        chains = self._chain_enumerator.enumerate_chains(tree)
        longest = max((len(chain) for chain in chains), default=0)
        observed = len(tree.nodes)

        current_visible = component.peak_size * observed
        start_timestamp_ns = min(node.arrival_timestamp_ns for node in tree.nodes.values())
        last_timestamp_ns = max(
            (node.delete_timestamp_ns or node.arrival_timestamp_ns) for node in tree.nodes.values()
        )

        iceberg_id = component.iceberg_id or (
            f"{component.instrument}:synth:{tree.root_order_ids[0] if tree.root_order_ids else 0}"
        )

        return SyntheticInFlightSnapshot(
            iceberg_id=iceberg_id,
            instrument=component.instrument,
            side=component.side,
            price=component.price,
            peak_size=component.peak_size,
            tranche_tree=tree,
            observed_tranche_count=observed,
            longest_chain_length=longest,
            current_tranche_index=observed,
            current_visible_volume=current_visible,
            first_timestamp_ns=start_timestamp_ns,
            last_timestamp_ns=last_timestamp_ns,
        )
