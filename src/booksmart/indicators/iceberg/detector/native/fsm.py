"""Native iceberg finite-state machine for dormant detection."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .....core.types import Side
from ...types import (
    IcebergStatus,
    NativeFSMState,
    NativeIceberg,
    NativeInFlightSnapshot,
    OrderAction,
    OrderActionType,
)


@dataclass
class NativeIcebergFSMStateData:
    order_id: int
    instrument: str
    state: NativeFSMState = NativeFSMState.START
    side: Side | None = None
    price: Decimal = Decimal("0")
    v_l: int = 0
    v_t_accum: int = 0
    v_r: int = 0
    current_tranche_qty: int = 0
    accumulated_before_current: int = 0
    v_total: int = 0
    v_traded: int = 0
    v_deleted: int = 0
    v_overshoot: int = 0
    candidate_peaks: set[int] = field(default_factory=set)
    peak: int = 0
    tranche_peak_sizes: list[int] = field(default_factory=list)
    first_timestamp_ns: int = 0
    last_timestamp_ns: int = 0
    first_rpt_seq: int = 0
    last_rpt_seq: int = 0
    has_confirmation: bool = False


class NativeIcebergFSM:
    """Per-order native iceberg state machine."""

    def __init__(self, order_id: int, instrument: str) -> None:
        self._data = NativeIcebergFSMStateData(order_id=order_id, instrument=instrument)

    @property
    def state(self) -> NativeFSMState:
        return self._data.state

    def on_action(self, action: OrderAction) -> NativeIceberg | None:
        self._touch(action)

        if action.action == OrderActionType.TRADE:
            return self._on_trade(action)
        if action.action == OrderActionType.NEW:
            return self._on_new(action)
        if action.action == OrderActionType.MODIFY:
            return self._on_modify(action)
        if action.action == OrderActionType.DELETE:
            return self._on_delete(action)
        return None

    def active_snapshot(self) -> NativeInFlightSnapshot:
        peak = self._data.peak if self._data.peak > 0 else self._data.v_l
        # current_tranche_index is the 1-based index r of the in-flight tranche.
        # tranche_peak_sizes records one peak per *completed* tranche, so r = len + 1.
        tranche_index = len(self._data.tranche_peak_sizes) + 1
        # accumulated_volume_before_current is the cumulative trade total captured at
        # entry to the current tranche; it stays fixed as the tranche trades or overshoots,
        # so overshoot bleed into the next tranche is never double-counted here.
        # current_tranche_observed_qty is V_M, the current tranche's display.
        accumulated = max(self._data.accumulated_before_current, 0)
        current_tranche_qty = (
            self._data.current_tranche_qty if self._data.current_tranche_qty > 0 else self._data.v_r
        )

        return NativeInFlightSnapshot(
            iceberg_id=self._iceberg_id,
            instrument=self._data.instrument,
            order_id=self._data.order_id,
            side=self._data.side or Side.BUY,
            price=self._data.price,
            peak_size=peak,
            candidate_peak_sizes=frozenset(self._data.candidate_peaks),
            tranche_index=tranche_index,
            accumulated_volume_before_current=accumulated,
            current_tranche_observed_qty=current_tranche_qty,
            state=self._data.state,
            first_timestamp_ns=self._data.first_timestamp_ns,
            last_timestamp_ns=self._data.last_timestamp_ns,
        )

    def _on_new(self, action: OrderAction) -> NativeIceberg | None:
        if action.order_id == 0:
            self._transition_ordinary()
            return None

        if action.volume <= 0:
            self._transition_ordinary()
            return None

        if self._data.state == NativeFSMState.INITIAL_TRADE:
            self._data.v_l = action.volume
            self._data.v_r = action.volume
            self._data.current_tranche_qty = action.volume
            self._data.accumulated_before_current = self._data.v_traded
            self._data.price = action.price
            self._data.side = action.side or self._data.side

            v_sum = self._data.v_t_accum + self._data.v_l
            self._data.candidate_peaks = _candidate_divisors(v_sum, self._data.v_l)
            if not self._data.candidate_peaks:
                self._transition_ordinary()
                return None

            self._data.peak = min(self._data.candidate_peaks)
            self._data.state = NativeFSMState.FIRST_TRANCHE
            return None

        if self._data.state == NativeFSMState.START:
            self._data.v_l = action.volume
            self._data.v_r = action.volume
            self._data.current_tranche_qty = action.volume
            self._data.accumulated_before_current = self._data.v_traded
            self._data.price = action.price
            self._data.side = action.side
            self._data.candidate_peaks = {action.volume}
            self._data.peak = action.volume
            self._data.state = NativeFSMState.FIRST_TRANCHE
            return None

        # A repeated NEW for the same order id is not native-iceberg behavior.
        self._transition_ordinary()
        return None

    def _on_trade(self, action: OrderAction) -> NativeIceberg | None:
        if action.volume < 0:
            self._transition_ordinary()
            return None

        if self._data.state == NativeFSMState.START:
            self._data.state = NativeFSMState.INITIAL_TRADE

        if self._data.state == NativeFSMState.INITIAL_TRADE:
            self._data.v_t_accum += action.volume
            self._data.v_total += action.volume
            self._data.v_traded += action.volume
            return None

        if self._data.state in {
            NativeFSMState.FIRST_TRANCHE,
            NativeFSMState.FIRST_TRANCHE_PARTIALLY_TRADED,
            NativeFSMState.NEXT_TRANCHE,
            NativeFSMState.NEXT_TRANCHE_PARTIALLY_TRADED,
        }:
            before = self._data.v_r
            trade = action.volume
            self._data.v_total += trade
            self._data.v_traded += trade

            if trade < before:
                self._data.v_r = before - trade
                self._data.v_overshoot = 0
                if self._data.state in {
                    NativeFSMState.FIRST_TRANCHE,
                    NativeFSMState.FIRST_TRANCHE_PARTIALLY_TRADED,
                }:
                    self._data.state = NativeFSMState.FIRST_TRANCHE_PARTIALLY_TRADED
                else:
                    self._data.state = NativeFSMState.NEXT_TRANCHE_PARTIALLY_TRADED
                return None

            if trade == before:
                self._data.v_r = 0
                self._data.v_overshoot = 0
            else:
                self._data.v_r = 0
                self._data.v_overshoot = trade - before

            if self._data.state in {
                NativeFSMState.FIRST_TRANCHE,
                NativeFSMState.FIRST_TRANCHE_PARTIALLY_TRADED,
            }:
                self._data.state = NativeFSMState.FIRST_TRANCHE_TRADED
            else:
                self._data.state = NativeFSMState.NEXT_TRANCHE_TRADED
            return None

        return None

    def _on_modify(self, action: OrderAction) -> NativeIceberg | None:
        if self._data.state in {NativeFSMState.START, NativeFSMState.INITIAL_TRADE}:
            self._transition_ordinary()
            return None

        if action.price != self._data.price:
            if self._data.has_confirmation:
                return self._emit_terminal(IcebergStatus.CANCELLED)
            self._transition_ordinary()
            return None

        if self._data.state == NativeFSMState.FIRST_TRANCHE_TRADED:
            narrowed = self._narrow_first_refresh(action.volume)
            if not narrowed:
                if self._data.has_confirmation:
                    return self._emit_terminal(IcebergStatus.CANCELLED)
                self._transition_ordinary()
                return None

            self._data.candidate_peaks = narrowed
            self._data.peak = min(narrowed)
            self._data.tranche_peak_sizes.append(self._data.peak)
            self._data.has_confirmation = True
            self._data.v_r = action.volume
            self._data.current_tranche_qty = action.volume
            # Capture cumulative trade total at entry to this tranche (= v_r per
            # research doc line ~2261); stays fixed while the tranche trades/overshoots.
            self._data.accumulated_before_current = self._data.v_traded
            self._data.state = NativeFSMState.NEXT_TRANCHE
            return None

        if self._data.state == NativeFSMState.NEXT_TRANCHE_TRADED:
            if not self._data.candidate_peaks:
                return self._emit_terminal(IcebergStatus.CANCELLED)

            if len(self._data.candidate_peaks) > 1:
                narrowed = {
                    peak
                    for peak in self._data.candidate_peaks
                    if peak == action.volume + (self._data.v_overshoot % peak)
                }
                if not narrowed:
                    return self._emit_terminal(IcebergStatus.CANCELLED)
                self._data.candidate_peaks = narrowed
                self._data.peak = min(narrowed)
            else:
                peak_old = next(iter(self._data.candidate_peaks))
                new_peak = action.volume + (self._data.v_overshoot % peak_old)
                if new_peak <= 0:
                    return self._emit_terminal(IcebergStatus.CANCELLED)
                self._data.candidate_peaks = {new_peak}
                self._data.peak = new_peak

            self._data.tranche_peak_sizes.append(self._data.peak)
            self._data.v_r = action.volume
            self._data.current_tranche_qty = action.volume
            # Capture cumulative trade total at entry to this tranche (= v_r per
            # research doc line ~2261); stays fixed while the tranche trades/overshoots.
            self._data.accumulated_before_current = self._data.v_traded
            self._data.state = NativeFSMState.NEXT_TRANCHE
            return None

        # Preserve active-order modifies without forcing terminal states.
        if self._data.state in {
            NativeFSMState.FIRST_TRANCHE,
            NativeFSMState.FIRST_TRANCHE_PARTIALLY_TRADED,
            NativeFSMState.NEXT_TRANCHE,
            NativeFSMState.NEXT_TRANCHE_PARTIALLY_TRADED,
        }:
            self._data.v_r = action.volume
            self._data.current_tranche_qty = action.volume
            return None

        return None

    def _on_delete(self, action: OrderAction) -> NativeIceberg | None:
        delete_qty = max(action.volume, 0)

        if not self._data.has_confirmation:
            self._transition_ordinary()
            return None

        self._data.v_total += delete_qty
        self._data.v_deleted += delete_qty

        if self._data.v_r > 0:
            return self._emit_terminal(IcebergStatus.CANCELLED)
        return self._emit_terminal(IcebergStatus.COMPLETE)

    def _narrow_first_refresh(self, modify_qty: int) -> set[int]:
        if self._data.v_overshoot == 0:
            # A refresh to a non-positive display is not a valid tranche peak.
            return {modify_qty} if modify_qty > 0 else set()
        return {
            peak
            for peak in self._data.candidate_peaks
            if peak == modify_qty + (self._data.v_overshoot % peak)
        }

    def _emit_terminal(self, status: IcebergStatus) -> NativeIceberg:
        self._data.state = (
            NativeFSMState.COMPLETE if status == IcebergStatus.COMPLETE else NativeFSMState.CANCELLED
        )

        tranche_sizes = tuple(self._data.tranche_peak_sizes)
        if not tranche_sizes:
            fallback_peak = self._data.peak if self._data.peak > 0 else self._data.v_l
            if fallback_peak > 0:
                tranche_sizes = (fallback_peak,)

        display_quantity = max(tranche_sizes) if tranche_sizes else max(self._data.v_l, self._data.peak, 0)

        return NativeIceberg(
            iceberg_id=self._iceberg_id,
            instrument=self._data.instrument,
            order_id=self._data.order_id,
            side=self._data.side or Side.BUY,
            price=self._data.price,
            display_quantity=display_quantity,
            candidate_peak_sizes=frozenset(self._data.candidate_peaks),
            tranche_peak_sizes=tranche_sizes,
            total_volume=self._data.v_total,
            traded_volume=self._data.v_traded,
            deleted_volume=self._data.v_deleted,
            status=status,
            start_timestamp_ns=self._data.first_timestamp_ns,
            end_timestamp_ns=self._data.last_timestamp_ns,
            rpt_seq_start=self._data.first_rpt_seq,
            rpt_seq_end=self._data.last_rpt_seq,
        )

    def _transition_ordinary(self) -> None:
        self._data.state = NativeFSMState.ORDINARY

    def _touch(self, action: OrderAction) -> None:
        if self._data.first_timestamp_ns == 0:
            self._data.first_timestamp_ns = action.timestamp_ns
        if self._data.first_rpt_seq == 0:
            self._data.first_rpt_seq = action.rpt_seq
        self._data.last_timestamp_ns = action.timestamp_ns
        self._data.last_rpt_seq = action.rpt_seq

    @property
    def _iceberg_id(self) -> str:
        return f"{self._data.instrument}:{self._data.order_id}"



def _candidate_divisors(v_sum: int, v_l: int) -> set[int]:
    if v_sum <= 0:
        return set()

    divisors: set[int] = set()
    d = 1
    while d * d <= v_sum:
        if v_sum % d == 0:
            divisors.add(d)
            divisors.add(v_sum // d)
        d += 1
    return {candidate for candidate in divisors if candidate >= v_l}
