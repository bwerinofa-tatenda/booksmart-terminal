"""Regression tests for the dormant iceberg stack.

These lock in the audit fixes (snapshot accumulated-volume / tranche-index math,
sequence-gap invalidation, synthetic id stability, and the zero-peak guard) using
the worked examples from docs/archive/iceberg-sprint-plan.md as oracles. The stack stays
dormant: nothing here wires it to a live feed.
"""

from __future__ import annotations

from decimal import Decimal

from booksmart.core.types import Side
from booksmart.indicators.iceberg.detector.native.fsm import NativeIcebergFSM
from booksmart.indicators.iceberg.detector.synthetic.candidate_ingester import (
    RecentDeleteCandidate,
    RecentDeletePool,
)
from booksmart.indicators.iceberg.detector.synthetic.chain_enumerator import ChainEnumerator
from booksmart.indicators.iceberg.detector.synthetic.price_level_monitor import (
    TrancheCandidateState,
)
from booksmart.indicators.iceberg.detector.synthetic.synthetic_iceberg_emitter import (
    SyntheticIcebergEmitter,
)
from booksmart.indicators.iceberg.detector.synthetic.tranche_dag_builder import TrancheDAGBuilder
from booksmart.indicators.iceberg.engine import IcebergEngine
from booksmart.indicators.iceberg.estimator.observation_builder import Observation
from booksmart.indicators.iceberg.estimator.weighted_km import WeightedKMEstimator
from booksmart.indicators.iceberg.prediction.native_predictor import NativeIcebergPredictor
from booksmart.indicators.iceberg.types import (
    IcebergStatus,
    MatchEvent,
    NativeFSMState,
    NativeInFlightSnapshot,
    OrderAction,
    OrderActionType,
)

# ── helpers ──────────────────────────────────────────────────────────────────


def _oa(
    action: OrderActionType,
    volume: int,
    *,
    ts: int,
    oid: int = 5,
    price: str = "100",
    side: Side = Side.BUY,
    affected_order_id: int | None = None,
) -> OrderAction:
    return OrderAction(
        timestamp_ns=ts,
        order_id=oid,
        side=side,
        action=action,
        price=Decimal(price),
        volume=volume,
        affected_order_id=affected_order_id,
    )


def _match_event(action: OrderAction, *, instrument: str = "GC", event_id: int = 1) -> MatchEvent:
    return MatchEvent(
        event_id=event_id,
        instrument=instrument,
        start_timestamp_ns=action.timestamp_ns,
        end_timestamp_ns=action.timestamp_ns,
        actions=(action,),
    )


def _candidate(oid: int, ts: int, *, vol: int = 5, price: str = "100", side: Side = Side.BUY,
               instrument: str = "GC") -> TrancheCandidateState:
    return TrancheCandidateState(
        instrument=instrument,
        order_id=oid,
        side=side,
        price=Decimal(price),
        initial_visible_qty=vol,
        remaining_visible_qty=vol,
        arrival_timestamp_ns=ts,
    )


# ── Finding #1 + #2: native snapshot accumulated volume and tranche index ─────


def test_native_snapshot_accumulated_excludes_only_current_tranche():
    """v_r == cumulative trade total; r == 1-based current tranche (doc lines 2261/2333)."""
    fsm = NativeIcebergFSM(order_id=5, instrument="GC")

    fsm.on_action(_oa(OrderActionType.NEW, 10, ts=1))
    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=2))
    fsm.on_action(_oa(OrderActionType.MODIFY, 10, ts=3))  # refresh into tranche 2

    snap = fsm.active_snapshot()
    # One completed tranche (10) traded; now in tranche 2.
    assert snap.tranche_index == 2
    assert snap.accumulated_volume_before_current == 10
    assert snap.current_tranche_observed_qty == 10

    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=4))
    fsm.on_action(_oa(OrderActionType.MODIFY, 10, ts=5))  # refresh into tranche 3

    snap = fsm.active_snapshot()
    # Two completed tranches (10 + 10) traded; now in tranche 3.
    assert snap.tranche_index == 3
    assert snap.accumulated_volume_before_current == 20
    assert snap.current_tranche_observed_qty == 10


def test_native_snapshot_partial_fill_does_not_inflate_accumulated():
    """Mid-tranche partial fills must not change accumulated_volume_before_current."""
    fsm = NativeIcebergFSM(order_id=5, instrument="GC")
    fsm.on_action(_oa(OrderActionType.NEW, 10, ts=1))
    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=2))
    fsm.on_action(_oa(OrderActionType.MODIFY, 10, ts=3))  # tranche 2, v_r=10

    before = fsm.active_snapshot().accumulated_volume_before_current
    fsm.on_action(_oa(OrderActionType.TRADE, 4, ts=4))  # partial fill of current tranche
    after = fsm.active_snapshot().accumulated_volume_before_current

    assert before == 10
    assert after == 10  # unchanged by a current-tranche partial fill


def test_native_snapshot_overshoot_does_not_inflate_accumulated():
    """Overshoot bleeding into the next tranche must not be counted as prior volume.

    Reproduces the paper's [PAPER] 3.1 style trace (12-unit preamble, ambiguous peak,
    overshoots). At a NEXT_TRANCHE_TRADED prediction point reached via overshoot, the
    cumulative-at-entry value must hold (27), not v_traded minus the display (29).
    """
    fsm = NativeIcebergFSM(order_id=5, instrument="GC")
    fsm.on_action(_oa(OrderActionType.TRADE, 2, ts=1))  # preamble
    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=2))  # preamble -> 12
    fsm.on_action(_oa(OrderActionType.NEW, 6, ts=3))  # rests; candidate peaks {6,9,18}
    fsm.on_action(_oa(OrderActionType.TRADE, 8, ts=4))  # overshoot 2 -> FIRST_TRANCHE_TRADED

    fsm.on_action(_oa(OrderActionType.MODIFY, 7, ts=5))  # refresh -> tranche 2 (peak 9)
    snap2 = fsm.active_snapshot()
    assert snap2.tranche_index == 2
    assert snap2.accumulated_volume_before_current == 20  # cumulative trade total at entry

    fsm.on_action(_oa(OrderActionType.TRADE, 7, ts=6))  # exact -> NEXT_TRANCHE_TRADED (v_traded 27)
    fsm.on_action(_oa(OrderActionType.MODIFY, 9, ts=7))  # refresh -> tranche 3, accumulated=27
    fsm.on_action(_oa(OrderActionType.TRADE, 4, ts=8))  # partial (v_r 9->5)
    fsm.on_action(_oa(OrderActionType.TRADE, 7, ts=9))  # overshoot 2 -> NEXT_TRANCHE_TRADED

    snap3 = fsm.active_snapshot()
    assert snap3.tranche_index == 3
    # Must stay 27 (entry to tranche 3); the buggy v_traded - display formula gives 29.
    assert snap3.accumulated_volume_before_current == 27


# ── Finding #1 propagation: predictor conditioning lower bound ────────────────


def _snapshot(accumulated: int, *, tranche_index: int = 2, peak: int = 10) -> NativeInFlightSnapshot:
    return NativeInFlightSnapshot(
        iceberg_id="GC:5",
        instrument="GC",
        order_id=5,
        side=Side.BUY,
        price=Decimal("100"),
        peak_size=peak,
        candidate_peak_sizes=frozenset({peak}),
        tranche_index=tranche_index,
        accumulated_volume_before_current=accumulated,
        current_tranche_observed_qty=peak,
        state=NativeFSMState.NEXT_TRANCHE,
        first_timestamp_ns=1,
        last_timestamp_ns=10,
    )


def test_native_predictor_conditions_strictly_above_accumulated():
    predictor = NativeIcebergPredictor()
    pmf_table = (
        (10, Decimal("0.20")),
        (20, Decimal("0.50")),
        (30, Decimal("0.30")),
    )
    # Strict u_j > v_r: with v_r=20 only the 30 bucket survives.
    pred = predictor.predict(_snapshot(20), pmf_table, timestamp_ns=10, k_modes=3)
    assert pred is not None
    assert pred.predicted_total_mean == 30
    assert pred.predicted_total_median == 30
    # The already-traded 20 bucket is excluded from the conditional support.
    assert 20 not in pred.predicted_total_modes


# ── Finding #2: prediction gate fires from the second tranche, end to end ─────


def test_engine_emits_prediction_on_second_tranche():
    engine = IcebergEngine()
    # Train a PMF for peak size 10 (volumes 10..40, all complete).
    for volume in (10, 20, 30, 40):
        engine.peak_size_registry.ingest(
            Observation(peak_size=10, volume=volume, is_complete=True, weight=Decimal("1"))
        )

    predictions = []
    for action in (
        _oa(OrderActionType.NEW, 10, ts=1),
        _oa(OrderActionType.TRADE, 10, ts=2),
        _oa(OrderActionType.MODIFY, 10, ts=3),  # refresh into tranche 2
    ):
        result = engine.ingest_match_event(_match_event(action))
        predictions.extend(result.native_predictions)

    assert predictions, "a native prediction must be emitted entering the 2nd tranche"
    first = predictions[0]
    assert first.current_tranche_index == 2
    assert first.accumulated_volume_before_current == 10
    assert first.current_tranche_observed_qty == 10
    assert first.predicted_total_mean == 30  # mean of {20,30,40} conditional support


# ── KM estimator: lock the research-doc worked example ────────────────────────


def test_weighted_km_matches_paper_worked_example():
    est = WeightedKMEstimator(decimal_precision=50)
    for volume, complete in ((9, True), (18, True), (27, True), (36, False)):
        est.add(Observation(peak_size=9, volume=volume, is_complete=complete, weight=Decimal("1")))

    table = dict(est.pmf_table())
    third = Decimal("1") / Decimal("3")
    assert set(table) == {9, 18, 27}  # censored 36 carries zero mass
    # Each bucket equals 1/3; tolerance well inside the default Decimal context.
    for volume in (9, 18, 27):
        assert abs(table[volume] - third) < Decimal("1e-20")
    assert abs(sum(table.values(), Decimal("0")) - Decimal("1")) < Decimal("1e-20")
    assert est.is_normalised()  # 50-digit PMF must report normalised (default-context bug)


# ── Finding #4: synthetic iceberg_id stays stable across a DAG merge ──────────


def test_synthetic_iceberg_id_stable_across_merge():
    pool = RecentDeletePool()
    builder = TrancheDAGBuilder(dt_ns=1000, recent_delete_pool=pool)
    emitter = SyntheticIcebergEmitter(dag_builder=builder, chain_enumerator=ChainEnumerator())

    # Component created first (larger oid 20) becomes the merge target ("cmp-1").
    builder.ingest_candidate(_candidate(oid=20, ts=1))
    builder.ingest_candidate(_candidate(oid=10, ts=2))

    target = next(c for c in builder.active_components() if 20 in c.root_order_ids)
    assert emitter.snapshot(target).iceberg_id == "GC:synth:20"

    # Delete both roots so a later same-price/size child links to both -> merge.
    for oid in (20, 10):
        pool.add(
            RecentDeleteCandidate(
                instrument="GC",
                order_id=oid,
                side=Side.BUY,
                price=Decimal("100"),
                volume=5,
                delete_timestamp_ns=100,
            )
        )
        builder.mark_delete("GC", oid, 100, cancelled=False)

    builder.ingest_candidate(_candidate(oid=30, ts=150))

    merged = builder.get_component("cmp-1")
    assert merged is not None
    # The min root drifted to 10, but the stable id must not follow it.
    assert min(merged.root_order_ids) == 10
    record = emitter.emit(merged, status=IcebergStatus.COMPLETE, dt_ns=1000)
    assert record is not None
    assert record.iceberg_id == "GC:synth:20"


# ── Finding #3: a sequence gap invalidates in-flight detector state ───────────


def _book(oid: int, rpt_seq: int, ts: int, *, action: str = "NEW") -> dict:
    return {
        "instrument": "GC",
        "order_id": oid,
        "side": "BUY",
        "price": "100",
        "volume": 10,
        "rpt_seq": rpt_seq,
        "timestamp_ns": ts,
        "update_type": action,
    }


def test_sequence_gap_drops_inflight_fsm_state():
    engine = IcebergEngine()

    engine.ingest(_book(oid=5, rpt_seq=1, ts=1))
    active = {snap.order_id for snap in engine.native_controller.active_snapshots()}
    assert 5 in active

    # rpt_seq jumps 1 -> 10 (expected 2): forward gap on GC.
    result = engine.ingest(_book(oid=6, rpt_seq=10, ts=2))
    assert result.sequence_gaps, "a forward sequence gap must be reported"

    active = {snap.order_id for snap in engine.native_controller.active_snapshots()}
    assert 5 not in active  # pre-gap FSM invalidated
    assert 6 in active  # post-gap order starts fresh


# ── Finding #6: a zero-volume refresh must not crash on modulo-by-peak ────────


def test_zero_volume_refresh_after_confirmation_cancels_without_crashing():
    fsm = NativeIcebergFSM(order_id=5, instrument="GC")
    fsm.on_action(_oa(OrderActionType.NEW, 10, ts=1))
    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=2))
    fsm.on_action(_oa(OrderActionType.MODIFY, 10, ts=3))  # confirm tranche 2
    fsm.on_action(_oa(OrderActionType.TRADE, 10, ts=4))
    terminal = fsm.on_action(_oa(OrderActionType.MODIFY, 0, ts=5))  # refresh to zero

    assert terminal is not None
    assert terminal.status == IcebergStatus.CANCELLED
    assert fsm.state == NativeFSMState.CANCELLED
