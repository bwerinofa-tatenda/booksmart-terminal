"""Demultiplexes prediction records into per-method evaluation pairs."""

from __future__ import annotations

from ..types import (
    IcebergType,
    NativeIcebergPrediction,
    PerMethodPair,
    SyntheticAggregation,
    SyntheticIcebergPrediction,
)


class MethodDemultiplexer:
    """Expands prediction records into one `PerMethodPair` per prediction method."""

    def from_native(
        self,
        prediction: NativeIcebergPrediction,
        *,
        v_actual: int,
        terminal_timestamp_ns: int,
    ) -> tuple[PerMethodPair, ...]:
        current_visible = (
            prediction.accumulated_volume_before_current + prediction.current_tranche_observed_qty
        )

        mode_1 = prediction.predicted_total_modes[0] if prediction.predicted_total_modes else v_actual
        mode_2 = (
            prediction.predicted_total_modes[1]
            if len(prediction.predicted_total_modes) > 1
            else mode_1
        )
        mode_3 = (
            prediction.predicted_total_modes[2]
            if len(prediction.predicted_total_modes) > 2
            else mode_2
        )

        rows = (
            ("mean", prediction.predicted_total_mean),
            ("median", prediction.predicted_total_median),
            ("mode_1", mode_1),
            ("mode_2", mode_2),
            ("mode_3", mode_3),
        )
        return tuple(
            PerMethodPair(
                iceberg_id=prediction.iceberg_id,
                iceberg_type=IcebergType.NATIVE,
                prediction_method=method,
                v_hat=value,
                v_actual=v_actual,
                v_current_visible=current_visible,
                prediction_timestamp_ns=prediction.timestamp_ns,
                terminal_timestamp_ns=terminal_timestamp_ns,
            )
            for method, value in rows
        )

    def from_synthetic(
        self,
        prediction: SyntheticIcebergPrediction,
        *,
        v_actual: int,
        terminal_timestamp_ns: int,
    ) -> tuple[PerMethodPair, ...]:
        rows = (
            ("all", prediction.predictions.get(SyntheticAggregation.ALL, v_actual)),
            ("unique", prediction.predictions.get(SyntheticAggregation.UNIQUE, v_actual)),
            ("longest", prediction.predictions.get(SyntheticAggregation.LONGEST, v_actual)),
        )

        return tuple(
            PerMethodPair(
                iceberg_id=prediction.iceberg_id,
                iceberg_type=IcebergType.SYNTHETIC,
                prediction_method=method,
                v_hat=value,
                v_actual=v_actual,
                v_current_visible=prediction.current_visible_volume,
                prediction_timestamp_ns=prediction.timestamp_ns,
                terminal_timestamp_ns=terminal_timestamp_ns,
            )
            for method, value in rows
        )
