"""JSON-safe serializers for dormant iceberg dataclasses."""

from __future__ import annotations

from decimal import Decimal
from enum import Enum

from .types import (
    EvaluationReport,
    NativeIceberg,
    NativeIcebergPrediction,
    SyntheticIceberg,
    SyntheticIcebergPrediction,
    TrancheTree,
    TrancheTreeNode,
)


def serialize_native_iceberg(record: NativeIceberg) -> dict:
    return {
        "iceberg_id": record.iceberg_id,
        "instrument": record.instrument,
        "order_id": record.order_id,
        "side": record.side.value,
        "price": _decimal_str(record.price),
        "display_quantity": record.display_quantity,
        "candidate_peak_sizes": sorted(record.candidate_peak_sizes),
        "tranche_peak_sizes": list(record.tranche_peak_sizes),
        "total_volume": record.total_volume,
        "traded_volume": record.traded_volume,
        "deleted_volume": record.deleted_volume,
        "status": record.status.value,
        "start_timestamp_ns": record.start_timestamp_ns,
        "end_timestamp_ns": record.end_timestamp_ns,
        "rpt_seq_start": record.rpt_seq_start,
        "rpt_seq_end": record.rpt_seq_end,
    }



def serialize_synthetic_iceberg(record: SyntheticIceberg) -> dict:
    return {
        "iceberg_id": record.iceberg_id,
        "instrument": record.instrument,
        "side": record.side.value,
        "price": _decimal_str(record.price),
        "peak_size": record.peak_size,
        "tranche_tree": _serialize_tranche_tree(record.tranche_tree),
        "aggregated_totals": {
            key.value if isinstance(key, Enum) else str(key): value
            for key, value in sorted(
                record.aggregated_totals.items(),
                key=lambda item: item[0].value if isinstance(item[0], Enum) else str(item[0]),
            )
        },
        "status": record.status.value,
        "dt_parameter_ns": record.dt_parameter_ns,
        "start_timestamp_ns": record.start_timestamp_ns,
        "end_timestamp_ns": record.end_timestamp_ns,
    }



def serialize_native_prediction(record: NativeIcebergPrediction) -> dict:
    return {
        "iceberg_id": record.iceberg_id,
        "peak_size": record.peak_size,
        "current_tranche_index": record.current_tranche_index,
        "accumulated_volume_before_current": record.accumulated_volume_before_current,
        "current_tranche_observed_qty": record.current_tranche_observed_qty,
        "predicted_total_mean": record.predicted_total_mean,
        "predicted_total_median": record.predicted_total_median,
        "predicted_total_modes": list(record.predicted_total_modes),
        "timestamp_ns": record.timestamp_ns,
        "diagnostic_flags": dict(sorted(record.diagnostic_flags.items())),
    }



def serialize_synthetic_prediction(record: SyntheticIcebergPrediction) -> dict:
    return {
        "iceberg_id": record.iceberg_id,
        "peak_size": record.peak_size,
        "current_tranche_index": record.current_tranche_index,
        "current_visible_volume": record.current_visible_volume,
        "predictions": {
            key.value if isinstance(key, Enum) else str(key): value
            for key, value in sorted(
                record.predictions.items(),
                key=lambda item: item[0].value if isinstance(item[0], Enum) else str(item[0]),
            )
        },
        "timestamp_ns": record.timestamp_ns,
        "diagnostic_flags": dict(sorted(record.diagnostic_flags.items())),
    }



def serialize_evaluation_report(record: EvaluationReport) -> dict:
    return {
        "iceberg_type": record.iceberg_type.value,
        "prediction_method": record.prediction_method,
        "classification": {
            "accuracy": _decimal_str(record.classification.accuracy),
            "precision_score": _decimal_str(record.classification.precision_score),
            "recall": _decimal_str(record.classification.recall),
            "f1": _decimal_str(record.classification.f1),
            "confusion_matrix": dict(sorted(record.classification.confusion_matrix.items())),
        },
        "regression": {
            "mae": _decimal_str(record.regression.mae),
            "rmse": _decimal_str(record.regression.rmse),
            "mae_pct_of_mean_total": _decimal_str(record.regression.mae_pct_of_mean_total),
            "rmse_pct_of_mean_total": _decimal_str(record.regression.rmse_pct_of_mean_total),
        },
        "n_icebergs": record.n_icebergs,
        "n_tranches_evaluated": record.n_tranches_evaluated,
        "training_window_start_ns": record.training_window_start_ns,
        "training_window_end_ns": record.training_window_end_ns,
        "test_window_start_ns": record.test_window_start_ns,
        "test_window_end_ns": record.test_window_end_ns,
    }



def _serialize_tranche_tree(tree: TrancheTree) -> dict:
    ordered_nodes = sorted(tree.nodes.items(), key=lambda item: item[0])
    ordered_edges = sorted(tree.edges, key=lambda edge: (edge[0], edge[1]))

    return {
        "root_order_ids": sorted(tree.root_order_ids),
        "nodes": {
            str(order_id): _serialize_tranche_node(node)
            for order_id, node in ordered_nodes
        },
        "edges": [[parent, child] for parent, child in ordered_edges],
    }



def _serialize_tranche_node(node: TrancheTreeNode) -> dict:
    return {
        "order_id": node.order_id,
        "volume": node.volume,
        "arrival_timestamp_ns": node.arrival_timestamp_ns,
        "first_trade_timestamp_ns": node.first_trade_timestamp_ns,
        "delete_timestamp_ns": node.delete_timestamp_ns,
        "parent_order_ids": sorted(node.parent_order_ids),
        "child_order_ids": sorted(node.child_order_ids),
    }



def _decimal_str(value: Decimal) -> str:
    return str(value)
