"""Dormant native iceberg predictor."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal

from ..types import NativeIcebergPrediction, NativeInFlightSnapshot


class NativeIcebergPredictor:
    """Computes native mean/median/mode predictions from a conditional PMF."""

    def predict(
        self,
        snapshot: NativeInFlightSnapshot,
        pmf_table: tuple[tuple[int, Decimal], ...],
        timestamp_ns: int,
        k_modes: int = 3,
    ) -> NativeIcebergPrediction | None:
        vp = self._build_vp(pmf_table, snapshot.accumulated_volume_before_current)
        if not vp:
            return None

        mass = sum(prob for _, prob in vp)
        if mass == 0:
            return None

        conditional = tuple((volume, prob / mass) for volume, prob in vp)

        mean_raw = sum(Decimal(volume) * prob for volume, prob in conditional)
        mean_prediction = _round_half_even_int(mean_raw)

        cumulative = Decimal("0")
        median_prediction = conditional[-1][0]
        for volume, prob in conditional:
            cumulative += prob
            if cumulative >= Decimal("0.5"):
                median_prediction = volume
                break

        ranked_modes = sorted(conditional, key=lambda item: (-item[1], item[0]))
        mode_values = [volume for volume, _ in ranked_modes[:k_modes]]
        while mode_values and len(mode_values) < k_modes:
            mode_values.append(mode_values[-1])

        if not mode_values:
            fallback = snapshot.accumulated_volume_before_current + snapshot.current_tranche_observed_qty
            mode_values = [fallback] * k_modes

        return NativeIcebergPrediction(
            iceberg_id=snapshot.iceberg_id,
            peak_size=snapshot.peak_size,
            current_tranche_index=snapshot.tranche_index,
            accumulated_volume_before_current=snapshot.accumulated_volume_before_current,
            current_tranche_observed_qty=snapshot.current_tranche_observed_qty,
            predicted_total_mean=mean_prediction,
            predicted_total_median=median_prediction,
            predicted_total_modes=tuple(mode_values),
            timestamp_ns=timestamp_ns,
            diagnostic_flags={"out_of_distribution": False},
        )

    def _build_vp(
        self,
        pmf_table: tuple[tuple[int, Decimal], ...],
        v_r: int,
    ) -> tuple[tuple[int, Decimal], ...]:
        return tuple((u_j, p_j) for u_j, p_j in pmf_table if u_j > v_r)



def _round_half_even_int(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))
