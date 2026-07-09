"""Buy/sell program configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BuySellConfig:
    """Threshold parameters for program detection. Defaults are for GC."""

    zscore_threshold: float = 1.75  # OFI z-score threshold
    consecutive_intervals: int = 30  # detection window length (s) for the M-of-N trigger
    min_active_fraction: float = (
        0.5  # fraction of the window that must breach ±threshold to trigger
    )
    neutral_threshold: float = 0.5  # z-score below this = neutral
    termination_intervals: int = 20  # M-of-N: sub-neutral seconds in the window to terminate
    lambda_hazard: float = 30.0  # BOCPD hazard rate (seconds)
    bocpd_prior_beta: float = 1.0  # Normal-Gamma prior β — must match input scale (z-scored ≈ 1.0)
    warm_up_seconds: int = 60  # Warm-up before producing signals
    min_regime_duration_seconds: int = 240  # 4-minute persistence floor
    bocpd_max_run_length_seconds: int = 600  # 10-minute BOCPD max run
    ofi_smoothing_window: int = 3  # rolling average over OFI z-score fed to BOCPD
    ofi_baseline_seconds: int = 300  # 5-minute baseline for z-score computation
    baseline_lag_seconds: int = (
        180  # exclude the most recent N seconds from the OFI z-score baseline
    )
    reconfirmation_interval_seconds: int = 180  # refractory between same-side re-confirmations
    bocpd_direction_min_zscore: float = 1.0  # |smoothed z| floor for BOCPD direction assignment
    tape_window_seconds: int = 60  # signed trade-tape corroboration window
    tape_min_ratio: float = 0.1  # |net|/gross tape dominance below this = indeterminate
    confidence_gate: float = 0.6  # minimum confidence to emit (THRESHOLD/HYBRID/NEUTRAL)
    confidence_gate_bocpd: float = 0.7  # minimum confidence to emit (BOCPD-only)
    bocpd_threshold: float = 0.5  # BOCPD change-point probability to signal
    # Flow-concentration confidence modifier — maps in-window meta-order HHI
    # (single dominant burst vs. diffuse flow) onto a symmetric confidence
    # adjustment. HHI at/below ``concentration_low`` dampens, at/above
    # ``concentration_high`` boosts, by up to ``concentration_weight``.
    concentration_low: float = 0.2
    concentration_high: float = 0.5
    concentration_weight: float = 0.15
    cusum_drift_k: float = 0.35
    cusum_z_clip: float = 1.5
    cusum_trigger_h: float = 5.0
    cusum_min_seconds: int = 120

    def __post_init__(self) -> None:
        if self.zscore_threshold <= 0:
            raise ValueError("zscore_threshold must be > 0")
        if self.consecutive_intervals < 1:
            raise ValueError("consecutive_intervals must be >= 1")
        if not 0.0 < self.min_active_fraction <= 1.0:
            raise ValueError("min_active_fraction must be in (0, 1]")
        if self.neutral_threshold < 0:
            raise ValueError("neutral_threshold must be >= 0")
        if self.termination_intervals < 1:
            raise ValueError("termination_intervals must be >= 1")
        if self.lambda_hazard <= 0:
            raise ValueError("lambda_hazard must be > 0")
        if self.bocpd_prior_beta <= 0:
            raise ValueError("bocpd_prior_beta must be > 0")
        if self.warm_up_seconds < 0:
            raise ValueError("warm_up_seconds must be >= 0")
        if self.min_regime_duration_seconds < 0:
            raise ValueError("min_regime_duration_seconds must be >= 0")
        if self.bocpd_max_run_length_seconds < 1:
            raise ValueError("bocpd_max_run_length_seconds must be >= 1")
        if self.ofi_smoothing_window < 1:
            raise ValueError("ofi_smoothing_window must be >= 1")
        if self.ofi_baseline_seconds < 1:
            raise ValueError("ofi_baseline_seconds must be >= 1")
        if self.baseline_lag_seconds < 0:
            raise ValueError("baseline_lag_seconds must be >= 0")
        if self.bocpd_direction_min_zscore < 0:
            raise ValueError("bocpd_direction_min_zscore must be >= 0")
        if self.tape_window_seconds <= 0:
            raise ValueError("tape_window_seconds must be > 0")
        if not 0.0 <= self.tape_min_ratio <= 1.0:
            raise ValueError("tape_min_ratio must be in [0, 1]")
        if not 0.0 < self.bocpd_threshold <= 1.0:
            raise ValueError("bocpd_threshold must be in (0, 1]")
        if not self.concentration_low < self.concentration_high:
            raise ValueError("concentration_low must be < concentration_high")
        if not 0.0 <= self.concentration_low <= 1.0:
            raise ValueError("concentration_low must be in [0, 1]")
        if not 0.0 <= self.concentration_high <= 1.0:
            raise ValueError("concentration_high must be in [0, 1]")
        if not 0.0 <= self.concentration_weight <= 1.0:
            raise ValueError("concentration_weight must be in [0, 1]")
        if not 0.0 <= self.confidence_gate <= 1.0:
            raise ValueError("confidence_gate must be in [0, 1]")
        if not 0.0 <= self.confidence_gate_bocpd <= 1.0:
            raise ValueError("confidence_gate_bocpd must be in [0, 1]")
        if self.reconfirmation_interval_seconds <= 0:
            raise ValueError("reconfirmation_interval_seconds must be > 0")
        if self.cusum_z_clip <= 0:
            raise ValueError("cusum_z_clip must be > 0")
        if not 0.0 <= self.cusum_drift_k < self.cusum_z_clip:
            raise ValueError("cusum_drift_k must be >= 0 and < cusum_z_clip")
        if self.cusum_trigger_h <= 0:
            raise ValueError("cusum_trigger_h must be > 0")
        if self.cusum_min_seconds < 0:
            raise ValueError("cusum_min_seconds must be >= 0")
        # The breach category (|z| > zscore_threshold) and the sub-neutral
        # category (|z| < neutral_threshold) must be disjoint, or a single
        # window could both re-confirm and terminate; that disjointness is the
        # premise of the termination invariant below.
        if self.neutral_threshold > self.zscore_threshold:
            raise ValueError(
                f"neutral_threshold ({self.neutral_threshold}) must be <= "
                f"zscore_threshold ({self.zscore_threshold})"
            )
        # M-of-N termination counts sub-neutral seconds in the detection window;
        # requiring more than the window holds makes termination unreachable, so
        # an active regime could only end via an opposite-side flip or reset.
        if self.termination_intervals > self.consecutive_intervals:
            raise ValueError(
                f"termination_intervals ({self.termination_intervals}) must be <= "
                f"consecutive_intervals ({self.consecutive_intervals})"
            )
        # Mirror the detector's max(1, ...) clamp (detection_manager._trigger_count)
        # so the invariant is checked against the count the detector actually uses.
        trigger_count = max(1, round(self.consecutive_intervals * self.min_active_fraction))
        if trigger_count + self.termination_intervals <= self.consecutive_intervals:
            raise ValueError(
                f"termination invariant violated: trigger_count ({trigger_count}) + "
                f"termination_intervals ({self.termination_intervals}) must exceed "
                f"consecutive_intervals ({self.consecutive_intervals}); otherwise one "
                "window can simultaneously confirm and terminate a regime, risking "
                "regime flapping or zombie regimes"
            )

    @classmethod
    def for_gold(cls) -> "BuySellConfig":
        """GC: 30s detection window, 4-min confirmation."""
        return cls(
            zscore_threshold=1.75,
            consecutive_intervals=30,
            min_active_fraction=0.5,
            termination_intervals=20,
            baseline_lag_seconds=180,
            min_regime_duration_seconds=240,
            bocpd_max_run_length_seconds=600,
            ofi_smoothing_window=3,
            ofi_baseline_seconds=300,
            reconfirmation_interval_seconds=180,
            bocpd_direction_min_zscore=1.0,
            tape_window_seconds=60,
            tape_min_ratio=0.1,
            confidence_gate=0.6,
            confidence_gate_bocpd=0.7,
            bocpd_threshold=0.5,
            concentration_low=0.2,
            concentration_high=0.5,
            concentration_weight=0.15,
            cusum_drift_k=0.35,
            cusum_z_clip=1.5,
            cusum_trigger_h=5.0,
            cusum_min_seconds=120,
        )

    @classmethod
    def for_es(cls) -> "BuySellConfig":
        """ES: deeper book, less sensitive to avoid false positives."""
        return cls(zscore_threshold=2.5, consecutive_intervals=30)

    @classmethod
    def for_nq(cls) -> "BuySellConfig":
        """NQ: similar to ES."""
        return cls(zscore_threshold=2.5, consecutive_intervals=30)
