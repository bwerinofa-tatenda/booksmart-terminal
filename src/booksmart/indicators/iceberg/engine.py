"""Dormant orchestration facade for iceberg assembly, detection, prediction, and evaluation."""

from __future__ import annotations

from dataclasses import dataclass, replace

from .assembler import MatchEventAssembler
from .config import IcebergConfig
from .detector.native import NativeIcebergDetectorController
from .detector.synthetic import SyntheticIcebergDetectorController
from .estimator import ObservationBuilder, PeakSizeRegistry
from .evaluation.accumulator import MetricAccumulator
from .evaluation.outcome_log import PredictionOutcomeLog
from .evaluation.registry import EvaluationReportRegistry
from .prediction import ActiveIcebergInspector, PredictionController
from .types import (
    EvaluationReport,
    MatchEvent,
    NativeIceberg,
    NativeIcebergPrediction,
    SequenceGapSignal,
    SyntheticIceberg,
    SyntheticIcebergPrediction,
)


@dataclass(frozen=True)
class IcebergEngineResult:
    match_events: tuple[MatchEvent, ...] = ()
    native_icebergs: tuple[NativeIceberg, ...] = ()
    synthetic_icebergs: tuple[SyntheticIceberg, ...] = ()
    native_predictions: tuple[NativeIcebergPrediction, ...] = ()
    synthetic_predictions: tuple[SyntheticIcebergPrediction, ...] = ()
    evaluation_reports: tuple[EvaluationReport, ...] = ()
    sequence_gaps: tuple[SequenceGapSignal, ...] = ()


class IcebergEngine:
    """Import-safe facade that returns records only (no publishing/persistence)."""

    def __init__(
        self,
        *,
        config: IcebergConfig | None = None,
        assembler: MatchEventAssembler | None = None,
        native_controller: NativeIcebergDetectorController | None = None,
        synthetic_controller: SyntheticIcebergDetectorController | None = None,
        observation_builder: ObservationBuilder | None = None,
        peak_size_registry: PeakSizeRegistry | None = None,
        prediction_controller: PredictionController | None = None,
        outcome_log: PredictionOutcomeLog | None = None,
        evaluation_registry: EvaluationReportRegistry | None = None,
    ) -> None:
        self.config = config or IcebergConfig()
        self.assembler = assembler or MatchEventAssembler()
        self.native_controller = native_controller or NativeIcebergDetectorController()
        self.synthetic_controller = synthetic_controller or SyntheticIcebergDetectorController(
            config=self.config
        )
        self.observation_builder = observation_builder or ObservationBuilder()
        self.peak_size_registry = peak_size_registry or PeakSizeRegistry(
            decimal_precision=self.config.km_decimal_precision
        )

        inspector = ActiveIcebergInspector(
            native_controller=self.native_controller,
            synthetic_controller=self.synthetic_controller,
        )
        self.prediction_controller = prediction_controller or PredictionController(
            registry=self.peak_size_registry,
            inspector=inspector,
            config=self.config,
        )
        self.outcome_log = outcome_log or PredictionOutcomeLog()
        self.evaluation_registry = evaluation_registry or EvaluationReportRegistry()
        self._accumulators: dict[tuple[str, str], MetricAccumulator] = {}

    def reset_session(self) -> None:
        self.assembler.reset()
        self.native_controller.reset()
        self.synthetic_controller.reset()
        self.outcome_log.reset()

    def ingest(self, raw) -> IcebergEngineResult:
        match_events = tuple(self.assembler.ingest(raw))
        # Invalidate per-instrument detector state on any sequence gap *before* the
        # post-gap match events are processed, so corrupt in-flight state cannot fuse
        # with the fresh stream.
        sequence_gaps = self._invalidate_on_sequence_gaps()
        result = self._process_match_events(match_events)
        if sequence_gaps:
            result = replace(result, sequence_gaps=sequence_gaps)
        return result

    def ingest_match_event(self, event: MatchEvent) -> IcebergEngineResult:
        return self._process_match_events((event,))

    def flush(self, timestamp_ns: int) -> IcebergEngineResult:
        match_events = tuple(self.assembler.flush())
        sequence_gaps = self._invalidate_on_sequence_gaps()
        processed = self._process_match_events(match_events)

        native_flushed = self.native_controller.flush()
        synthetic_flushed = self.synthetic_controller.flush(timestamp_ns)

        for native in native_flushed:
            self._ingest_terminal(native)
        for synthetic in synthetic_flushed:
            self._ingest_terminal(synthetic)

        return IcebergEngineResult(
            match_events=processed.match_events,
            native_icebergs=processed.native_icebergs + native_flushed,
            synthetic_icebergs=processed.synthetic_icebergs + synthetic_flushed,
            native_predictions=processed.native_predictions,
            synthetic_predictions=processed.synthetic_predictions,
            sequence_gaps=sequence_gaps,
        )

    def _invalidate_on_sequence_gaps(self) -> tuple[SequenceGapSignal, ...]:
        sequence_gaps = self.assembler.drain_sequence_gaps()
        for gap in sequence_gaps:
            self.native_controller.drop_instrument(gap.instrument)
            self.synthetic_controller.drop_instrument(gap.instrument)
        return sequence_gaps

    def ingest_terminal_for_training(self, record: NativeIceberg | SyntheticIceberg) -> int:
        observations = self.observation_builder.from_terminal(record)
        return self.peak_size_registry.ingest_many(observations)

    def build_evaluation_reports(
        self,
        *,
        training_window_start_ns: int,
        training_window_end_ns: int,
        test_window_start_ns: int,
        test_window_end_ns: int,
    ) -> tuple[EvaluationReport, ...]:
        reports = self.evaluation_registry.rebuild_all(
            self._accumulators.values(),
            training_window_start_ns=training_window_start_ns,
            training_window_end_ns=training_window_end_ns,
            test_window_start_ns=test_window_start_ns,
            test_window_end_ns=test_window_end_ns,
        )
        return reports

    def _process_match_events(self, match_events: tuple[MatchEvent, ...]) -> IcebergEngineResult:
        native_records: list[NativeIceberg] = []
        synthetic_records: list[SyntheticIceberg] = []
        native_predictions: list[NativeIcebergPrediction] = []
        synthetic_predictions: list[SyntheticIcebergPrediction] = []

        for event in match_events:
            native_emitted = self.native_controller.on_match_event(event)
            synthetic_emitted = self.synthetic_controller.on_match_event(event)

            native_records.extend(native_emitted)
            synthetic_records.extend(synthetic_emitted)

            all_predictions = self.prediction_controller.predict_all(event.end_timestamp_ns)
            for prediction in all_predictions:
                if isinstance(prediction, NativeIcebergPrediction):
                    native_predictions.append(prediction)
                    self.outcome_log.add_native_prediction(prediction)
                else:
                    synthetic_predictions.append(prediction)
                    self.outcome_log.add_synthetic_prediction(prediction)

            for native in native_emitted:
                self._ingest_terminal(native)
            for synthetic in synthetic_emitted:
                self._ingest_terminal(synthetic)

        # Sequence-gap draining + per-instrument invalidation is handled by
        # _invalidate_on_sequence_gaps in ingest()/flush() before this runs.
        return IcebergEngineResult(
            match_events=match_events,
            native_icebergs=tuple(native_records),
            synthetic_icebergs=tuple(synthetic_records),
            native_predictions=tuple(native_predictions),
            synthetic_predictions=tuple(synthetic_predictions),
        )

    def _ingest_terminal(self, terminal: NativeIceberg | SyntheticIceberg) -> None:
        pairs = self.outcome_log.resolve_terminal(terminal)
        for pair in pairs:
            key = (pair.iceberg_type.value, pair.prediction_method)
            accumulator = self._accumulators.get(key)
            if accumulator is None:
                accumulator = MetricAccumulator(
                    iceberg_type=pair.iceberg_type,
                    prediction_method=pair.prediction_method,
                )
                self._accumulators[key] = accumulator
            accumulator.add(pair)
