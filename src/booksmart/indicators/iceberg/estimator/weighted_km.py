"""Weighted discrete Kaplan-Meier estimator using stdlib Decimal only."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, localcontext

from .observation_builder import Observation


class WeightedKMEstimator:
    """Stores weighted observations and exposes survival/PMF lookups."""

    def __init__(self, *, decimal_precision: int = 50) -> None:
        self._precision = decimal_precision
        self._observations: list[Observation] = []
        self._survival_by_volume: dict[int, Decimal] = {}
        self._pmf_by_volume: dict[int, Decimal] = {}
        self._computed = False

    def add(self, obs: Observation) -> None:
        self._observations.append(obs)
        self._computed = False

    def compute(self) -> None:
        self._survival_by_volume = {}
        self._pmf_by_volume = {}

        if not self._observations:
            self._computed = True
            return

        volumes = sorted({obs.volume for obs in self._observations})

        with localcontext() as ctx:
            ctx.prec = self._precision

            d_by_u: dict[int, Decimal] = defaultdict(lambda: Decimal("0"))
            n_by_u: dict[int, Decimal] = defaultdict(lambda: Decimal("0"))

            for u_j in volumes:
                for obs in self._observations:
                    if obs.volume == u_j and obs.is_complete:
                        d_by_u[u_j] += obs.weight
                    if obs.volume >= u_j:
                        n_by_u[u_j] += obs.weight

            s_prev = Decimal("1")
            for u_j in volumes:
                n_j = n_by_u[u_j]
                d_j = d_by_u[u_j]

                if n_j == 0:
                    s_j = s_prev
                else:
                    hazard = d_j / n_j
                    s_j = s_prev * (Decimal("1") - hazard)

                pmf_raw = s_prev - s_j
                self._survival_by_volume[u_j] = s_j
                self._pmf_by_volume[u_j] = pmf_raw if pmf_raw > 0 else Decimal("0")
                s_prev = s_j

            mass = sum(self._pmf_by_volume.values(), Decimal("0"))
            if mass == 0:
                self._pmf_by_volume = {}
                self._computed = True
                return

            normalised: dict[int, Decimal] = {}
            for volume, prob in self._pmf_by_volume.items():
                if prob <= 0:
                    continue
                normalised[volume] = prob / mass

            self._pmf_by_volume = normalised
            self._computed = True

    def survival_at(self, volume: int) -> Decimal:
        self._ensure_computed()
        if not self._survival_by_volume:
            return Decimal("1")

        candidates = [u for u in self._survival_by_volume if u <= volume]
        if not candidates:
            return Decimal("1")

        key = max(candidates)
        return self._survival_by_volume[key]

    def pmf_at(self, volume: int) -> Decimal:
        self._ensure_computed()
        return self._pmf_by_volume.get(volume, Decimal("0"))

    def pmf_table(self) -> tuple[tuple[int, Decimal], ...]:
        self._ensure_computed()
        return tuple(sorted(self._pmf_by_volume.items(), key=lambda item: item[0]))

    def is_normalised(self) -> bool:
        self._ensure_computed()
        if not self._pmf_by_volume:
            return True
        # Sum at the estimator's own precision; the default context (28 digits) would
        # accumulate ~1e-28 rounding error on the 50-digit PMF and exceed the tolerance.
        with localcontext() as ctx:
            ctx.prec = self._precision
            total = sum(self._pmf_by_volume.values(), Decimal("0"))
            return abs(total - Decimal("1")) <= Decimal("1e-30")

    def n_observations(self) -> int:
        return len(self._observations)

    def _ensure_computed(self) -> None:
        if not self._computed:
            self.compute()
