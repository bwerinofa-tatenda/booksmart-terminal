"""SVI indicator configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SVIConfig:
    """Parameters for Signed Volume Imbalance calculation.

    Toggling ema_enabled mid-run is not supported.
    Regime thresholds were calibrated 2026-06 against a 1,072-bucket prod
    svi_metrics sample: the pressure gate sits near p95 of
    |signed_pressure_short|, the divergence gate below the observed |spl| max
    of 0.074, and the chop gate above the ~0.5 iid sign-flip baseline.
    The TRENDING gate is pressure + SNR + aligned: the lag-1 persistence
    conjunct was removed 2026-06-11 because demeaned-residual autocorrelation
    collapses on steady trends (constant-mean imbalance -> lag1 ~ 0), so the
    old gate selected waviness rather than trend strength. lag-1 keeps its
    CHOPPY anti-persistence role only. The ABSORBING divergence floor is now
    volatility-scaled (max of divergence_min_price_move and
    divergence_vol_scale * realized span sd) so a fixed 1-tick floor no longer
    false-fires against ordinary span noise.
    """

    bucket_volume: int = 500
    short_window: int = 10
    long_window: int = 50
    snr_window: int = 30
    ema_enabled: bool = False
    ema_span: int = 12
    k_persistence: int = 5
    k_lead: int = 3
    warm_up_buckets: int = 20
    directional_min_buckets: int = 10
    """Buckets below which the regime is WARMING_UP; at or above it
    NEUTRAL/DRIFT_* become reachable (CHOPPY/TRENDING need
    warm_up_buckets, ABSORBING needs snr_window)."""
    regime_pressure_threshold: float = 0.13
    regime_snr_threshold: float = 0.40
    snr_drift_threshold: float = 1.0
    """Minimum absolute SNR for consistency-driven DRIFT classification."""
    neutral_threshold: float = 0.05
    chop_threshold: float = 0.55
    divergence_threshold: float = 0.05
    divergence_min_price_move: float = 0.10
    """Minimum counter-move in price units for divergence (1 GC tick)."""
    divergence_vol_scale: float = 0.25
    """Multiplier on the window's realized span sd; the divergence counter-move
    floor is max(divergence_min_price_move, this * span sd); 0.0 disables
    scaling."""
    persistence_chop_threshold: float = -0.15
    cooldown_seconds: int = 120
    confirmation_buckets_escalation: int = 2
    """Consecutive closes a pending regime must hold to confirm when it
    escalates rank vs the confirmed regime."""
    confirmation_buckets_default: int = 3
    """Consecutive closes a pending regime must hold to confirm otherwise."""

    def __post_init__(self) -> None:
        if self.bucket_volume <= 0:
            raise ValueError("bucket_volume must be positive")
        if self.short_window <= 0:
            raise ValueError("short_window must be positive")
        if self.short_window >= self.long_window:
            raise ValueError("short_window must be less than long_window")
        if self.snr_window <= 0:
            raise ValueError("snr_window must be positive")
        if self.snr_window > self.long_window:
            raise ValueError("snr_window must be <= long_window")
        if self.warm_up_buckets < 2 * self.k_persistence:
            raise ValueError("warm_up_buckets must be at least 2 * k_persistence")
        if not 0 < self.directional_min_buckets <= self.warm_up_buckets:
            raise ValueError("directional_min_buckets must be in (0, warm_up_buckets]")
        thresholds = (
            self.regime_pressure_threshold,
            self.neutral_threshold,
            self.chop_threshold,
            self.divergence_threshold,
        )
        if any(value < 0.0 or value > 1.0 for value in thresholds):
            raise ValueError("thresholds must be in [0, 1]")
        if self.neutral_threshold >= self.regime_pressure_threshold:
            raise ValueError("neutral_threshold must be less than regime_pressure_threshold")
        if not -1.0 <= self.persistence_chop_threshold <= 0.0:
            raise ValueError("persistence_chop_threshold must be in [-1, 0]")
        if self.regime_snr_threshold < 0.0:
            raise ValueError("regime_snr_threshold must be non-negative")
        if self.snr_drift_threshold <= 0.0:
            raise ValueError("snr_drift_threshold must be positive")
        if self.divergence_min_price_move < 0.0:
            raise ValueError("divergence_min_price_move must be non-negative")
        if self.divergence_vol_scale < 0.0:
            raise ValueError("divergence_vol_scale must be non-negative")
        if not 1 <= self.confirmation_buckets_escalation <= self.confirmation_buckets_default:
            raise ValueError(
                "confirmation_buckets_escalation must be in [1, confirmation_buckets_default]"
            )
        if self.cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be non-negative")
        if self.ema_enabled and self.ema_span < 2:
            raise ValueError("ema_span must be at least 2 when ema_enabled is True")
        if self.k_persistence <= 0:
            raise ValueError("k_persistence must be positive")
        if self.k_lead <= 0:
            raise ValueError("k_lead must be positive")

    @classmethod
    def for_gold(cls) -> "SVIConfig":
        return cls(
            bucket_volume=500,
            short_window=10,
            long_window=50,
            warm_up_buckets=20,
            directional_min_buckets=5,
        )

    @classmethod
    def for_es(cls) -> "SVIConfig":
        return cls(
            bucket_volume=5000,
            short_window=10,
            long_window=50,
            warm_up_buckets=20,
            divergence_min_price_move=0.25,
        )

    @classmethod
    def for_nq(cls) -> "SVIConfig":
        return cls(
            bucket_volume=3000,
            short_window=10,
            long_window=50,
            warm_up_buckets=20,
            divergence_min_price_move=0.25,
        )
