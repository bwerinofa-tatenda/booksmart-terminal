"""Builds quantised evaluation reports from metric accumulators."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_EVEN, localcontext

from ..types import ClassificationMetrics, EvaluationReport, RegressionMetrics
from .accumulator import MetricAccumulator


class EvaluationReportBuilder:
    """Converts an accumulator into an immutable `EvaluationReport`."""

    def __init__(self) -> None:
        self._classification_quant = Decimal("0.0001")
        self._regression_quant = Decimal("0.01")

    def build(
        self,
        accumulator: MetricAccumulator,
        *,
        training_window_start_ns: int,
        training_window_end_ns: int,
        test_window_start_ns: int,
        test_window_end_ns: int,
    ) -> EvaluationReport:
        n = accumulator.count
        tp = accumulator.tp
        fp = accumulator.fp
        tn = accumulator.tn
        fn = accumulator.fn

        precision = _safe_div(Decimal(tp), Decimal(tp + fp))
        recall = _safe_div(Decimal(tp), Decimal(tp + fn))

        accuracy = _safe_div(Decimal(tp + tn), Decimal(tp + fp + tn + fn))
        f1 = _safe_div(Decimal("2") * precision * recall, precision + recall)

        mae = _safe_div(accumulator.absolute_error_sum, Decimal(n))
        mse = _safe_div(accumulator.squared_error_sum, Decimal(n))
        with localcontext() as ctx:
            ctx.prec = 50
            rmse = mse.sqrt() if mse > 0 else Decimal("0")

        mean_actual = _safe_div(accumulator.actual_volume_sum, Decimal(n))
        mae_pct_of_mean_total = _safe_div(mae, mean_actual)
        rmse_pct_of_mean_total = _safe_div(rmse, mean_actual)

        classification = ClassificationMetrics(
            accuracy=_q(accuracy, self._classification_quant),
            precision_score=_q(precision, self._classification_quant),
            recall=_q(recall, self._classification_quant),
            f1=_q(f1, self._classification_quant),
            confusion_matrix={
                "tp": tp,
                "fp": fp,
                "tn": tn,
                "fn": fn,
            },
        )
        regression = RegressionMetrics(
            mae=_q(mae, self._regression_quant),
            rmse=_q(rmse, self._regression_quant),
            mae_pct_of_mean_total=_q(mae_pct_of_mean_total, self._classification_quant),
            rmse_pct_of_mean_total=_q(rmse_pct_of_mean_total, self._classification_quant),
        )

        return EvaluationReport(
            iceberg_type=accumulator.iceberg_type,
            prediction_method=accumulator.prediction_method,
            classification=classification,
            regression=regression,
            n_icebergs=len(accumulator.unique_iceberg_ids),
            n_tranches_evaluated=n,
            training_window_start_ns=training_window_start_ns,
            training_window_end_ns=training_window_end_ns,
            test_window_start_ns=test_window_start_ns,
            test_window_end_ns=test_window_end_ns,
        )



def _safe_div(a: Decimal, b: Decimal) -> Decimal:
    if b == 0:
        return Decimal("0")
    return Decimal(a) / Decimal(b)



def _q(value: Decimal, quant: Decimal) -> Decimal:
    return value.quantize(quant, rounding=ROUND_HALF_EVEN)
