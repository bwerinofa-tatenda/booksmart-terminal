"""Dormant iceberg contracts shared across assembly, detection, prediction, and evaluation."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum

from ...core.types import Side


class OrderActionType(str, Enum):
    NEW = "NEW"
    MODIFY = "MODIFY"
    DELETE = "DELETE"
    TRADE = "TRADE"


class IcebergType(str, Enum):
    NATIVE = "NATIVE"
    SYNTHETIC = "SYNTHETIC"


class IcebergStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COMPLETE = "COMPLETE"
    CANCELLED = "CANCELLED"


class AggressorSide(str, Enum):
    NONE = "NONE"
    BID = "BID"
    ASK = "ASK"


class SyntheticAggregation(str, Enum):
    ALL = "ALL"
    UNIQUE = "UNIQUE"
    LONGEST = "LONGEST"


class NativeFSMState(str, Enum):
    START = "START"
    INITIAL_TRADE = "INITIAL_TRADE"
    FIRST_TRANCHE = "FIRST_TRANCHE"
    FIRST_TRANCHE_PARTIALLY_TRADED = "FIRST_TRANCHE_PARTIALLY_TRADED"
    FIRST_TRANCHE_TRADED = "FIRST_TRANCHE_TRADED"
    NEXT_TRANCHE = "NEXT_TRANCHE"
    NEXT_TRANCHE_PARTIALLY_TRADED = "NEXT_TRANCHE_PARTIALLY_TRADED"
    NEXT_TRANCHE_TRADED = "NEXT_TRANCHE_TRADED"
    ORDINARY = "ORDINARY"
    COMPLETE = "COMPLETE"
    CANCELLED = "CANCELLED"


class SequenceGapReason(str, Enum):
    FORWARD_GAP = "FORWARD_GAP"
    DUPLICATE_OR_OUT_OF_ORDER = "DUPLICATE_OR_OUT_OF_ORDER"


@dataclass(frozen=True)
class OrderAction:
    timestamp_ns: int
    order_id: int
    side: Side | None
    action: OrderActionType
    price: Decimal
    volume: int
    affected_order_id: int | None = None
    aggressor_side: AggressorSide | None = None
    md_trade_entry_id: int | None = None
    rpt_seq: int = 0
    event_id: int = 0


@dataclass(frozen=True)
class MatchEvent:
    event_id: int
    instrument: str
    start_timestamp_ns: int
    end_timestamp_ns: int
    actions: tuple[OrderAction, ...]
    match_event_indicator: int = 0
    rpt_seq_range: tuple[int, int] = (0, 0)


@dataclass(frozen=True)
class NativeIceberg:
    iceberg_id: str
    instrument: str
    order_id: int
    side: Side
    price: Decimal
    display_quantity: int
    candidate_peak_sizes: frozenset[int]
    tranche_peak_sizes: tuple[int, ...]
    total_volume: int
    traded_volume: int
    deleted_volume: int
    status: IcebergStatus
    start_timestamp_ns: int
    end_timestamp_ns: int
    rpt_seq_start: int
    rpt_seq_end: int


@dataclass(frozen=True)
class TrancheTreeNode:
    order_id: int
    volume: int
    arrival_timestamp_ns: int
    first_trade_timestamp_ns: int | None
    delete_timestamp_ns: int | None
    parent_order_ids: tuple[int, ...] = ()
    child_order_ids: tuple[int, ...] = ()


@dataclass(frozen=True)
class TrancheTree:
    root_order_ids: tuple[int, ...]
    nodes: Mapping[int, TrancheTreeNode]
    edges: frozenset[tuple[int, int]]


@dataclass(frozen=True)
class SyntheticIceberg:
    iceberg_id: str
    instrument: str
    side: Side
    price: Decimal
    peak_size: int
    tranche_tree: TrancheTree
    aggregated_totals: Mapping[SyntheticAggregation, int]
    status: IcebergStatus
    dt_parameter_ns: int
    start_timestamp_ns: int
    end_timestamp_ns: int


@dataclass(frozen=True)
class NativeIcebergObservation:
    iceberg_id: str
    peak_size: int
    total_volume: int
    is_complete: bool
    start_timestamp_ns: int
    end_timestamp_ns: int


@dataclass(frozen=True)
class SyntheticIcebergChainObservation:
    iceberg_id: str
    chain_index: int
    peak_size: int
    chain_total_volume: int
    weight: Decimal
    is_complete: bool
    start_timestamp_ns: int
    end_timestamp_ns: int


@dataclass(frozen=True)
class NativeIcebergPrediction:
    iceberg_id: str
    peak_size: int
    current_tranche_index: int
    accumulated_volume_before_current: int
    current_tranche_observed_qty: int
    predicted_total_mean: int
    predicted_total_median: int
    predicted_total_modes: tuple[int, ...]
    timestamp_ns: int
    diagnostic_flags: Mapping[str, bool] = field(default_factory=dict)


@dataclass(frozen=True)
class SyntheticIcebergPrediction:
    iceberg_id: str
    peak_size: int
    current_tranche_index: int
    current_visible_volume: int
    predictions: Mapping[SyntheticAggregation, int]
    timestamp_ns: int
    diagnostic_flags: Mapping[str, bool] = field(default_factory=dict)


@dataclass(frozen=True)
class ClassificationMetrics:
    accuracy: Decimal
    precision_score: Decimal
    recall: Decimal
    f1: Decimal
    confusion_matrix: Mapping[str, int]


@dataclass(frozen=True)
class RegressionMetrics:
    mae: Decimal
    rmse: Decimal
    mae_pct_of_mean_total: Decimal
    rmse_pct_of_mean_total: Decimal


@dataclass(frozen=True)
class EvaluationReport:
    iceberg_type: IcebergType
    prediction_method: str
    classification: ClassificationMetrics
    regression: RegressionMetrics
    n_icebergs: int
    n_tranches_evaluated: int
    training_window_start_ns: int
    training_window_end_ns: int
    test_window_start_ns: int
    test_window_end_ns: int


@dataclass(frozen=True)
class NativeInFlightSnapshot:
    iceberg_id: str
    instrument: str
    order_id: int
    side: Side
    price: Decimal
    peak_size: int
    candidate_peak_sizes: frozenset[int]
    tranche_index: int
    accumulated_volume_before_current: int
    current_tranche_observed_qty: int
    state: NativeFSMState
    first_timestamp_ns: int
    last_timestamp_ns: int


@dataclass(frozen=True)
class SyntheticInFlightSnapshot:
    iceberg_id: str
    instrument: str
    side: Side
    price: Decimal
    peak_size: int
    tranche_tree: TrancheTree
    observed_tranche_count: int
    longest_chain_length: int
    current_tranche_index: int
    current_visible_volume: int
    first_timestamp_ns: int
    last_timestamp_ns: int


@dataclass(frozen=True)
class SequenceGapSignal:
    instrument: str
    start_rpt_seq: int
    end_rpt_seq: int
    observed_rpt_seq: int
    timestamp_ns: int
    reason: SequenceGapReason = SequenceGapReason.FORWARD_GAP


@dataclass(frozen=True)
class PredictionEvent:
    iceberg_id: str
    iceberg_type: IcebergType
    timestamp_ns: int
    native_prediction: NativeIcebergPrediction | None = None
    synthetic_prediction: SyntheticIcebergPrediction | None = None


@dataclass(frozen=True)
class TerminalOutcome:
    iceberg_id: str
    iceberg_type: IcebergType
    status: IcebergStatus
    terminal_volume: int
    peak_size: int
    timestamp_ns: int


@dataclass(frozen=True)
class PerMethodPair:
    iceberg_id: str
    iceberg_type: IcebergType
    prediction_method: str
    v_hat: int
    v_actual: int
    v_current_visible: int
    prediction_timestamp_ns: int
    terminal_timestamp_ns: int
