"""Synthetic tranche DAG construction with component merge support."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .....core.types import Side
from ...types import TrancheTree, TrancheTreeNode
from .candidate_ingester import RecentDeleteCandidate, RecentDeletePool
from .price_level_monitor import TrancheCandidateState


@dataclass
class ComponentState:
    component_id: str
    instrument: str
    side: Side
    price: Decimal
    peak_size: int
    # Stable identity assigned at creation and preserved across merges so that
    # predictions and the terminal record share an iceberg_id (the min-root id can
    # change when components merge, which would orphan pre-merge predictions).
    iceberg_id: str = ""
    node_states: dict[int, TrancheTreeNode] = field(default_factory=dict)
    root_order_ids: set[int] = field(default_factory=set)
    last_delete_timestamp_ns: int = 0
    cancelled: bool = False
    truncated: bool = False


class ComponentMerger:
    """Maintains DAG connected components and merges parent-linked nodes."""

    def __init__(self) -> None:
        self._component_by_order_id: dict[tuple[str, int], str] = {}

    def component_for(self, instrument: str, order_id: int) -> str | None:
        return self._component_by_order_id.get((instrument, order_id))

    def assign(self, instrument: str, order_id: int, component_id: str) -> None:
        self._component_by_order_id[(instrument, order_id)] = component_id

    def reset(self) -> None:
        self._component_by_order_id.clear()

    def remove(self, instrument: str, order_id: int) -> None:
        self._component_by_order_id.pop((instrument, order_id), None)

    def drop_instrument(self, instrument: str) -> None:
        stale = [key for key in self._component_by_order_id if key[0] == instrument]
        for key in stale:
            self._component_by_order_id.pop(key, None)

    def merge(
        self,
        *,
        instrument: str,
        target_component_id: str,
        source_component_ids: set[str],
    ) -> dict[str, str]:
        mapping: dict[str, str] = {}
        for key, component_id in list(self._component_by_order_id.items()):
            key_instrument, _ = key
            if key_instrument != instrument:
                continue
            if component_id in source_component_ids and component_id != target_component_id:
                self._component_by_order_id[key] = target_component_id
                mapping[component_id] = target_component_id
        return mapping


class TrancheDAGBuilder:
    """Links new tranche candidates to recent delete parents under synthetic rules."""

    def __init__(self, *, dt_ns: int, recent_delete_pool: RecentDeletePool) -> None:
        self._dt_ns = dt_ns
        self._recent_delete_pool = recent_delete_pool
        self._component_merger = ComponentMerger()
        self._components: dict[str, ComponentState] = {}
        self._next_component_id = 1

    def ingest_candidate(self, candidate: TrancheCandidateState) -> str:
        parents = self._select_parents(candidate)

        if not parents:
            component = self._create_component(candidate)
            return component.component_id

        parent_component_ids: set[str] = set()
        for parent in parents:
            cid = self._component_merger.component_for(candidate.instrument, parent.order_id)
            if cid is not None:
                parent_component_ids.add(cid)

        if parent_component_ids:
            component_id = sorted(parent_component_ids)[0]
            component = self._components[component_id]
        else:
            component = self._create_component(candidate)
            component_id = component.component_id

        if parent_component_ids:
            rewrite = self._component_merger.merge(
                instrument=candidate.instrument,
                target_component_id=component_id,
                source_component_ids=parent_component_ids,
            )
            for source_id, target_id in rewrite.items():
                if source_id == target_id:
                    continue
                source = self._components.pop(source_id, None)
                target = self._components.get(target_id)
                if source is None or target is None:
                    continue
                self._merge_components(target, source)

        self._insert_child(component, candidate, parents)
        return component_id

    def mark_delete(self, instrument: str, order_id: int, timestamp_ns: int, cancelled: bool) -> None:
        component_id = self._component_merger.component_for(instrument, order_id)
        if component_id is None:
            return
        component = self._components.get(component_id)
        if component is None:
            return

        node = component.node_states.get(order_id)
        if node is None:
            return

        component.node_states[order_id] = TrancheTreeNode(
            order_id=node.order_id,
            volume=node.volume,
            arrival_timestamp_ns=node.arrival_timestamp_ns,
            first_trade_timestamp_ns=node.first_trade_timestamp_ns,
            delete_timestamp_ns=timestamp_ns,
            parent_order_ids=node.parent_order_ids,
            child_order_ids=node.child_order_ids,
        )
        component.last_delete_timestamp_ns = max(component.last_delete_timestamp_ns, timestamp_ns)
        if cancelled:
            component.cancelled = True

    def active_components(self) -> tuple[ComponentState, ...]:
        ordered = sorted(self._components.values(), key=lambda item: item.component_id)
        return tuple(ordered)

    def pop_component(self, component_id: str) -> ComponentState | None:
        component = self._components.pop(component_id, None)
        if component is None:
            return None

        for order_id in list(component.node_states.keys()):
            self._component_merger.remove(component.instrument, order_id)
        return component

    def reset(self) -> None:
        self._component_merger.reset()
        self._components.clear()
        self._next_component_id = 1

    def drop_instrument(self, instrument: str) -> None:
        stale = [cid for cid, comp in self._components.items() if comp.instrument == instrument]
        for cid in stale:
            self._components.pop(cid, None)
        self._component_merger.drop_instrument(instrument)

    def get_component(self, component_id: str) -> ComponentState | None:
        return self._components.get(component_id)

    def build_tree(self, component: ComponentState) -> TrancheTree:
        edges: set[tuple[int, int]] = set()
        for node in component.node_states.values():
            for child_order_id in node.child_order_ids:
                edges.add((node.order_id, child_order_id))

        nodes = {order_id: node for order_id, node in component.node_states.items()}
        roots = tuple(sorted(component.root_order_ids))
        return TrancheTree(root_order_ids=roots, nodes=nodes, edges=frozenset(edges))

    def _create_component(self, candidate: TrancheCandidateState) -> ComponentState:
        component_id = f"cmp-{self._next_component_id}"
        self._next_component_id += 1

        node = TrancheTreeNode(
            order_id=candidate.order_id,
            volume=candidate.initial_visible_qty,
            arrival_timestamp_ns=candidate.arrival_timestamp_ns,
            first_trade_timestamp_ns=candidate.first_trade_timestamp_ns,
            delete_timestamp_ns=candidate.delete_timestamp_ns,
            parent_order_ids=(),
            child_order_ids=(),
        )

        component = ComponentState(
            component_id=component_id,
            instrument=candidate.instrument,
            side=candidate.side,
            price=candidate.price,
            peak_size=candidate.initial_visible_qty,
            iceberg_id=f"{candidate.instrument}:synth:{candidate.order_id}",
            node_states={candidate.order_id: node},
            root_order_ids={candidate.order_id},
        )
        self._components[component_id] = component
        self._component_merger.assign(candidate.instrument, candidate.order_id, component_id)
        return component

    def _insert_child(
        self,
        component: ComponentState,
        candidate: TrancheCandidateState,
        parents: tuple[RecentDeleteCandidate, ...],
    ) -> None:
        parent_ids = tuple(parent.order_id for parent in parents)
        child = TrancheTreeNode(
            order_id=candidate.order_id,
            volume=candidate.initial_visible_qty,
            arrival_timestamp_ns=candidate.arrival_timestamp_ns,
            first_trade_timestamp_ns=candidate.first_trade_timestamp_ns,
            delete_timestamp_ns=candidate.delete_timestamp_ns,
            parent_order_ids=parent_ids,
            child_order_ids=(),
        )
        component.node_states[candidate.order_id] = child
        self._component_merger.assign(candidate.instrument, candidate.order_id, component.component_id)

        if not parents:
            component.root_order_ids.add(candidate.order_id)
        else:
            for parent in parents:
                parent_node = component.node_states.get(parent.order_id)
                if parent_node is None:
                    continue
                updated_children = tuple(sorted((*parent_node.child_order_ids, candidate.order_id)))
                component.node_states[parent.order_id] = TrancheTreeNode(
                    order_id=parent_node.order_id,
                    volume=parent_node.volume,
                    arrival_timestamp_ns=parent_node.arrival_timestamp_ns,
                    first_trade_timestamp_ns=parent_node.first_trade_timestamp_ns,
                    delete_timestamp_ns=parent_node.delete_timestamp_ns,
                    parent_order_ids=parent_node.parent_order_ids,
                    child_order_ids=updated_children,
                )
                parent.has_child = True

            component.root_order_ids.discard(candidate.order_id)

    def _merge_components(self, target: ComponentState, source: ComponentState) -> None:
        target.node_states.update(source.node_states)
        target.root_order_ids.update(source.root_order_ids)
        target.last_delete_timestamp_ns = max(target.last_delete_timestamp_ns, source.last_delete_timestamp_ns)
        target.cancelled = target.cancelled or source.cancelled
        target.truncated = target.truncated or source.truncated

    def _select_parents(self, candidate: TrancheCandidateState) -> tuple[RecentDeleteCandidate, ...]:
        eligible = self._recent_delete_pool.query(
            instrument=candidate.instrument,
            price=candidate.price,
            volume=candidate.initial_visible_qty,
            side=candidate.side,
            child_timestamp_ns=candidate.arrival_timestamp_ns,
            dt_ns=self._dt_ns,
        )
        if not eligible:
            return ()

        t_max = max(parent.delete_timestamp_ns for parent in eligible)
        chosen = [parent for parent in eligible if parent.delete_timestamp_ns == t_max]
        chosen.sort(key=lambda parent: parent.order_id)
        return tuple(chosen)
