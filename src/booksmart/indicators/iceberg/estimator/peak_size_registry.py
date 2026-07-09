"""Per-peak-size weighted K-M estimator registry."""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal

from .observation_builder import Observation
from .weighted_km import WeightedKMEstimator


class PeakSizeRegistry:
    """Maintains one weighted K-M estimator per peak size."""

    def __init__(self, *, decimal_precision: int = 50) -> None:
        self._precision = decimal_precision
        self._estimators: dict[int, WeightedKMEstimator] = {}

    def ingest(self, obs: Observation) -> None:
        estimator = self._estimators.get(obs.peak_size)
        if estimator is None:
            estimator = WeightedKMEstimator(decimal_precision=self._precision)
            self._estimators[obs.peak_size] = estimator
        estimator.add(obs)

    def ingest_many(self, observations: Iterable[Observation]) -> int:
        count = 0
        for obs in observations:
            self.ingest(obs)
            count += 1
        return count

    def get(self, peak_size: int) -> WeightedKMEstimator | None:
        return self._estimators.get(peak_size)

    def peak_sizes(self) -> tuple[int, ...]:
        return tuple(sorted(self._estimators))

    def pmf_table(self, peak_size: int) -> tuple[tuple[int, Decimal], ...]:
        estimator = self._estimators.get(peak_size)
        if estimator is None:
            return ()
        return estimator.pmf_table()
