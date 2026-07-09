"""Per-method metric accumulation for dormant evaluation reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from ..types import IcebergType, PerMethodPair


@dataclass
class MetricAccumulator:
    iceberg_type: IcebergType
    prediction_method: str
    count: int = 0
    absolute_error_sum: Decimal = Decimal("0")
    squared_error_sum: Decimal = Decimal("0")
    actual_volume_sum: Decimal = Decimal("0")
    tp: int = 0
    fp: int = 0
    tn: int = 0
    fn: int = 0
    unique_iceberg_ids: set[str] = field(default_factory=set)

    def add(self, pair: PerMethodPair) -> None:
        error = Decimal(pair.v_hat) - Decimal(pair.v_actual)
        abs_error = abs(error)
        squared_error = error * error

        self.count += 1
        self.absolute_error_sum += abs_error
        self.squared_error_sum += squared_error
        self.actual_volume_sum += Decimal(pair.v_actual)
        self.unique_iceberg_ids.add(pair.iceberg_id)

        pred_continues = pair.v_hat > pair.v_current_visible
        actual_continues = pair.v_actual > pair.v_current_visible

        if pred_continues and actual_continues:
            self.tp += 1
        elif pred_continues and not actual_continues:
            self.fp += 1
        elif not pred_continues and not actual_continues:
            self.tn += 1
        else:
            self.fn += 1
