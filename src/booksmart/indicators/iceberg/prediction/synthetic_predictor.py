"""Dormant synthetic iceberg predictor."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_EVEN

from ..detector.synthetic.chain_enumerator import ChainEnumerator
from ..types import SyntheticAggregation, SyntheticIcebergPrediction, SyntheticInFlightSnapshot


class SyntheticIcebergPredictor:
    """Computes synthetic aggregation predictions from per-chain conditional modes."""

    def __init__(self, *, chain_enumerator: ChainEnumerator | None = None) -> None:
        self._chain_enumerator = chain_enumerator or ChainEnumerator()

    def predict(
        self,
        snapshot: SyntheticInFlightSnapshot,
        pmf_table: tuple[tuple[int, Decimal], ...],
        timestamp_ns: int,
    ) -> SyntheticIcebergPrediction | None:
        chains = self._chain_enumerator.enumerate_chains(snapshot.tranche_tree)
        if not chains:
            return None

        per_chain_modes: dict[tuple[int, ...], int] = {}
        out_of_distribution = False

        for chain in chains:
            v_prime = len(chain) * snapshot.peak_size
            vp_prime = self._build_vp_prime(pmf_table, v_prime)
            mass = sum(prob for _, prob in vp_prime)
            if mass == 0 or not vp_prime:
                per_chain_modes[chain] = v_prime
                out_of_distribution = True
                continue

            conditional = tuple((u_j, p_j / mass) for u_j, p_j in vp_prime)
            best_volume = min(
                conditional,
                key=lambda item: (-item[1], item[0]),
            )[0]
            per_chain_modes[chain] = best_volume

        all_modes = [per_chain_modes[chain] for chain in chains]
        unique_chains = self._chain_enumerator.unique_by_length(chains)
        unique_modes = [per_chain_modes[chain] for chain in unique_chains]

        max_len = max(len(chain) for chain in chains)
        longest_chain = min(chain for chain in chains if len(chain) == max_len)

        predictions = {
            SyntheticAggregation.ALL: _round_half_even_int(_mean_decimal(all_modes)),
            SyntheticAggregation.UNIQUE: _round_half_even_int(_mean_decimal(unique_modes)),
            SyntheticAggregation.LONGEST: per_chain_modes[longest_chain],
        }

        return SyntheticIcebergPrediction(
            iceberg_id=snapshot.iceberg_id,
            peak_size=snapshot.peak_size,
            current_tranche_index=snapshot.current_tranche_index,
            current_visible_volume=snapshot.current_visible_volume,
            predictions=predictions,
            timestamp_ns=timestamp_ns,
            diagnostic_flags={"out_of_distribution": out_of_distribution},
        )

    def _build_vp_prime(
        self,
        pmf_table: tuple[tuple[int, Decimal], ...],
        v_prime: int,
    ) -> tuple[tuple[int, Decimal], ...]:
        return tuple((u_j, p_j) for u_j, p_j in pmf_table if u_j >= v_prime)



def _mean_decimal(values: list[int]) -> Decimal:
    if not values:
        return Decimal("0")
    total = sum(Decimal(value) for value in values)
    return total / Decimal(len(values))



def _round_half_even_int(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))
