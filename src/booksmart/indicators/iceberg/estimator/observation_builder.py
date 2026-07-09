"""Observation construction for dormant weighted Kaplan-Meier training."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..detector.synthetic.chain_enumerator import ChainEnumerator
from ..types import (
    IcebergStatus,
    NativeIceberg,
    SyntheticIceberg,
)


@dataclass(frozen=True)
class Observation:
    peak_size: int
    volume: int
    is_complete: bool
    weight: Decimal


class ObservationBuilder:
    """Builds weighted observations from terminal native/synthetic icebergs."""

    def __init__(self, *, chain_enumerator: ChainEnumerator | None = None) -> None:
        self._chain_enumerator = chain_enumerator or ChainEnumerator()

    def from_native(self, native: NativeIceberg) -> tuple[Observation, ...]:
        return (
            Observation(
                peak_size=native.display_quantity,
                volume=native.total_volume,
                is_complete=native.status == IcebergStatus.COMPLETE,
                weight=Decimal("1"),
            ),
        )

    def from_synthetic(self, synth: SyntheticIceberg) -> tuple[Observation, ...]:
        chains = self._chain_enumerator.enumerate_chains(synth.tranche_tree)
        unique = self._chain_enumerator.unique_by_length(chains)
        h_i = len(unique)
        if h_i == 0:
            return ()

        weight = Decimal("1") / Decimal(h_i)
        observations: list[Observation] = []
        for chain in unique:
            observations.append(
                Observation(
                    peak_size=synth.peak_size,
                    volume=len(chain) * synth.peak_size,
                    is_complete=synth.status == IcebergStatus.COMPLETE,
                    weight=weight,
                )
            )
        return tuple(observations)

    def from_terminal(self, iceberg: NativeIceberg | SyntheticIceberg) -> tuple[Observation, ...]:
        if isinstance(iceberg, NativeIceberg):
            return self.from_native(iceberg)
        return self.from_synthetic(iceberg)
