"""Synthetic DAG chain enumeration and aggregation helpers."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from decimal import Decimal, ROUND_HALF_EVEN

from ...types import SyntheticAggregation, TrancheTree


class ChainEnumerator:
    """Enumerates root-to-leaf chains from a tranche DAG."""

    def __init__(self, *, max_chains: int = 1000) -> None:
        self._max_chains = max_chains

    def enumerate_chains(self, tree: TrancheTree) -> tuple[tuple[int, ...], ...]:
        chains: list[tuple[int, ...]] = []

        roots = sorted(tree.root_order_ids)
        for root_order_id in roots:
            node = tree.nodes.get(root_order_id)
            if node is None:
                continue
            self._dfs(tree, node.order_id, (), chains)
            if len(chains) >= self._max_chains:
                return tuple(chains[: self._max_chains])

        return tuple(chains)

    def unique_by_length(self, chains: tuple[tuple[int, ...], ...]) -> tuple[tuple[int, ...], ...]:
        grouped: dict[int, list[tuple[int, ...]]] = defaultdict(list)
        for chain in chains:
            grouped[len(chain)].append(chain)

        representatives: list[tuple[int, ...]] = []
        for length in sorted(grouped):
            representatives.append(min(grouped[length]))

        representatives.sort(key=lambda chain: (len(chain), chain))
        return tuple(representatives)

    def aggregate_totals(self, tree: TrancheTree, peak_size: int) -> Mapping[SyntheticAggregation, int]:
        chains = self.enumerate_chains(tree)
        if not chains:
            return {}

        unique = self.unique_by_length(chains)
        longest_len = max(len(chain) for chain in chains)
        longest_candidates = [chain for chain in chains if len(chain) == longest_len]
        longest_chain = min(longest_candidates)

        all_values = [len(chain) * peak_size for chain in chains]
        unique_values = [len(chain) * peak_size for chain in unique]

        all_value = _round_half_even_mean(all_values)
        unique_value = _round_half_even_mean(unique_values)
        longest_value = len(longest_chain) * peak_size

        return {
            SyntheticAggregation.ALL: all_value,
            SyntheticAggregation.UNIQUE: unique_value,
            SyntheticAggregation.LONGEST: longest_value,
        }

    def _dfs(
        self,
        tree: TrancheTree,
        order_id: int,
        path: tuple[int, ...],
        chains: list[tuple[int, ...]],
    ) -> None:
        if len(chains) >= self._max_chains:
            return

        node = tree.nodes.get(order_id)
        if node is None:
            return

        path2 = (*path, node.order_id)
        if not node.child_order_ids:
            chains.append(path2)
            return

        for child_order_id in sorted(node.child_order_ids):
            self._dfs(tree, child_order_id, path2, chains)
            if len(chains) >= self._max_chains:
                return


def _round_half_even_mean(values: list[int]) -> int:
    if not values:
        return 0
    total = sum(Decimal(value) for value in values)
    mean = total / Decimal(len(values))
    return int(mean.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))
