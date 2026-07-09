"""Registry for latest evaluation reports by iceberg type and method."""

from __future__ import annotations

from collections.abc import Iterable

from ..types import EvaluationReport, IcebergType
from .accumulator import MetricAccumulator
from .report_builder import EvaluationReportBuilder


class EvaluationReportRegistry:
    """Stores and rebuilds dormant evaluation reports."""

    def __init__(self, *, report_builder: EvaluationReportBuilder | None = None) -> None:
        self._report_builder = report_builder or EvaluationReportBuilder()
        self._latest: dict[tuple[IcebergType, str], EvaluationReport] = {}

    def upsert(self, report: EvaluationReport) -> None:
        self._latest[(report.iceberg_type, report.prediction_method)] = report

    def rebuild_all(
        self,
        accumulators: Iterable[MetricAccumulator],
        *,
        training_window_start_ns: int,
        training_window_end_ns: int,
        test_window_start_ns: int,
        test_window_end_ns: int,
    ) -> tuple[EvaluationReport, ...]:
        reports: list[EvaluationReport] = []
        for accumulator in accumulators:
            report = self._report_builder.build(
                accumulator,
                training_window_start_ns=training_window_start_ns,
                training_window_end_ns=training_window_end_ns,
                test_window_start_ns=test_window_start_ns,
                test_window_end_ns=test_window_end_ns,
            )
            self.upsert(report)
            reports.append(report)
        reports.sort(key=lambda item: (item.iceberg_type.value, item.prediction_method))
        return tuple(reports)

    def all_reports(self) -> tuple[EvaluationReport, ...]:
        reports = list(self._latest.values())
        reports.sort(key=lambda item: (item.iceberg_type.value, item.prediction_method))
        return tuple(reports)
