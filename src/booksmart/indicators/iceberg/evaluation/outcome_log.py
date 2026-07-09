"""In-memory pairing of prediction events and terminal outcomes."""

from __future__ import annotations

from ..types import (
    NativeIceberg,
    NativeIcebergPrediction,
    PerMethodPair,
    SyntheticAggregation,
    SyntheticIceberg,
    SyntheticIcebergPrediction,
)
from .demultiplexer import MethodDemultiplexer


class PredictionOutcomeLog:
    """Buffers predictions and emits per-method pairs at terminal time."""

    def __init__(self, *, demultiplexer: MethodDemultiplexer | None = None) -> None:
        self._demultiplexer = demultiplexer or MethodDemultiplexer()
        self._native_predictions: dict[str, list[NativeIcebergPrediction]] = {}
        self._synthetic_predictions: dict[str, list[SyntheticIcebergPrediction]] = {}
        self.unmatched_predictions: dict[str, int] = {}
        self.unmatched_terminals: dict[str, int] = {}

    def add_native_prediction(self, prediction: NativeIcebergPrediction) -> None:
        self._native_predictions.setdefault(prediction.iceberg_id, []).append(prediction)
        self.unmatched_predictions[prediction.iceberg_id] = (
            self.unmatched_predictions.get(prediction.iceberg_id, 0) + 1
        )

    def add_synthetic_prediction(self, prediction: SyntheticIcebergPrediction) -> None:
        self._synthetic_predictions.setdefault(prediction.iceberg_id, []).append(prediction)
        self.unmatched_predictions[prediction.iceberg_id] = (
            self.unmatched_predictions.get(prediction.iceberg_id, 0) + 1
        )

    def resolve_native_terminal(self, native: NativeIceberg) -> tuple[PerMethodPair, ...]:
        predictions = self._native_predictions.pop(native.iceberg_id, [])
        if not predictions:
            self.unmatched_terminals[native.iceberg_id] = (
                self.unmatched_terminals.get(native.iceberg_id, 0) + 1
            )
            return ()

        pairs: list[PerMethodPair] = []
        for prediction in predictions:
            pairs.extend(
                self._demultiplexer.from_native(
                    prediction,
                    v_actual=native.total_volume,
                    terminal_timestamp_ns=native.end_timestamp_ns,
                )
            )
            self.unmatched_predictions[native.iceberg_id] = max(
                0,
                self.unmatched_predictions.get(native.iceberg_id, 0) - 1,
            )

        return tuple(pairs)

    def resolve_synthetic_terminal(self, synth: SyntheticIceberg) -> tuple[PerMethodPair, ...]:
        predictions = self._synthetic_predictions.pop(synth.iceberg_id, [])
        if not predictions:
            self.unmatched_terminals[synth.iceberg_id] = (
                self.unmatched_terminals.get(synth.iceberg_id, 0) + 1
            )
            return ()

        v_actual = synth.aggregated_totals.get(SyntheticAggregation.LONGEST, 0)
        pairs: list[PerMethodPair] = []
        for prediction in predictions:
            pairs.extend(
                self._demultiplexer.from_synthetic(
                    prediction,
                    v_actual=v_actual,
                    terminal_timestamp_ns=synth.end_timestamp_ns,
                )
            )
            self.unmatched_predictions[synth.iceberg_id] = max(
                0,
                self.unmatched_predictions.get(synth.iceberg_id, 0) - 1,
            )

        return tuple(pairs)

    def reset(self) -> None:
        self._native_predictions.clear()
        self._synthetic_predictions.clear()
        self.unmatched_predictions.clear()
        self.unmatched_terminals.clear()

    def resolve_terminal(self, terminal: NativeIceberg | SyntheticIceberg) -> tuple[PerMethodPair, ...]:
        if isinstance(terminal, NativeIceberg):
            return self.resolve_native_terminal(terminal)
        return self.resolve_synthetic_terminal(terminal)
