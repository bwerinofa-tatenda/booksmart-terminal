"""Dormant prediction controller for active iceberg snapshots."""

from __future__ import annotations

from ..config import IcebergConfig
from ..estimator.peak_size_registry import PeakSizeRegistry
from ..types import (
    NativeIcebergPrediction,
    NativeInFlightSnapshot,
    SyntheticIcebergPrediction,
    SyntheticInFlightSnapshot,
)
from .active_inspector import ActiveIcebergInspector
from .native_predictor import NativeIcebergPredictor
from .synthetic_predictor import SyntheticIcebergPredictor


class PredictionController:
    """Coordinates native and synthetic in-flight predictions."""

    def __init__(
        self,
        *,
        registry: PeakSizeRegistry,
        inspector: ActiveIcebergInspector,
        config: IcebergConfig | None = None,
        native_predictor: NativeIcebergPredictor | None = None,
        synthetic_predictor: SyntheticIcebergPredictor | None = None,
    ) -> None:
        self._registry = registry
        self._inspector = inspector
        self._config = config or IcebergConfig()
        self._native_predictor = native_predictor or NativeIcebergPredictor()
        self._synthetic_predictor = synthetic_predictor or SyntheticIcebergPredictor()

    def predict_native(
        self,
        snapshot: NativeInFlightSnapshot,
        timestamp_ns: int,
    ) -> NativeIcebergPrediction | None:
        if snapshot.tranche_index <= 1:
            return None

        estimator = self._registry.get(snapshot.peak_size)
        if estimator is None:
            return None

        pmf_table = estimator.pmf_table()
        if not pmf_table:
            return None

        return self._native_predictor.predict(
            snapshot,
            pmf_table,
            timestamp_ns,
            k_modes=self._config.k_modes_native,
        )

    def predict_synthetic(
        self,
        snapshot: SyntheticInFlightSnapshot,
        timestamp_ns: int,
    ) -> SyntheticIcebergPrediction | None:
        if snapshot.observed_tranche_count < self._config.min_tranches_synthetic:
            return None

        estimator = self._registry.get(snapshot.peak_size)
        if estimator is None:
            return None

        pmf_table = estimator.pmf_table()
        if not pmf_table:
            return None

        return self._synthetic_predictor.predict(snapshot, pmf_table, timestamp_ns)

    def predict_all(
        self,
        timestamp_ns: int,
    ) -> tuple[NativeIcebergPrediction | SyntheticIcebergPrediction, ...]:
        predictions: list[NativeIcebergPrediction | SyntheticIcebergPrediction] = []

        for snapshot in self._inspector.active_natives():
            prediction = self.predict_native(snapshot, timestamp_ns)
            if prediction is not None:
                predictions.append(prediction)

        for snapshot in self._inspector.active_synthetics():
            prediction = self.predict_synthetic(snapshot, timestamp_ns)
            if prediction is not None:
                predictions.append(prediction)

        return tuple(predictions)
