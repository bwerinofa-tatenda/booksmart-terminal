"""SVI indicator configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SVIConfig:
    """Parameters for Signed Volume Imbalance calculation.

    Toggling ema_enabled mid-run is not supported.
    Regime thresholds were calibrated 2026-06 against a 1,072-bucket prod
    svi_metrics sample, and that sample was gold only: the pressure gate sits
    near p95 of |signed_pressure_short|, the divergence gate below the observed
    |spl| max of 0.074, and the chop gate above the ~0.5 iid sign-flip baseline.
    Those are the GOLD figures and they remain the defaults here. ES and NQ set
    their own regime_pressure_threshold in their templates, because one number
    cannot sit at p95 on three products (T9); the rest of the ladder is still
    gold-derived on all three and has not been re-measured.
    The TRENDING gate is pressure + SNR + aligned: the lag-1 persistence
    conjunct was removed 2026-06-11 because demeaned-residual autocorrelation
    collapses on steady trends (constant-mean imbalance -> lag1 ~ 0), so the
    old gate selected waviness rather than trend strength. lag-1 keeps its
    CHOPPY anti-persistence role only. The ABSORBING divergence floor is now
    volatility-scaled (max of divergence_min_price_move and
    divergence_vol_scale * realized span sd) so a fixed 1-tick floor no longer
    false-fires against ordinary span noise.
    """

    bucket_volume: int = 400
    """Re-derived 2026-08-14 from 500 (D234 follow-on), to land the RTH median
    close-to-close interval on the ruled ~300 s target: replaying GCZ6 over
    08-06 to 08-13 (323,791 trades) gives 350.7 s at 500 and 297.7 s at 400, and
    no neighbouring value is close (450 -> 326.2 s, 350 -> 249.2 s).
    ``regime_pressure_threshold`` moves with it and is not independent of it;
    see that field."""
    short_window: int = 10
    long_window: int = 50
    snr_window: int = 30
    ema_enabled: bool = True
    ema_span: int = 12
    """Span in buckets, so it means the same thing on every product even though
    bucket volume does not. ``ema_enabled`` was False until T8, which left
    ``signed_pressure_ema`` NULL on 1,503 of 1,503 buckets across all three
    products over seven days: the panel field was never low, it had never once
    been computed. This default is the shipped value on every product and there
    is no config surface above it, by decision D-T8; ``SVITemplate`` has no such
    field and ``_section`` rejects unknown template keys, so a per-product
    override would have to be added deliberately rather than assumed."""
    k_persistence: int = 5
    k_lead: int = 3
    warm_up_buckets: int = 20
    directional_min_buckets: int = 5
    """Buckets below which the regime is WARMING_UP; at or above it
    NEUTRAL/DRIFT_* become reachable (CHOPPY/TRENDING need
    warm_up_buckets, ABSORBING needs snr_window)."""
    regime_pressure_threshold: float = 0.145
    """The TRENDING gate, conjoined with regime_snr_threshold and alignment
    (``tracker.py:511-527``). This default is the GOLD value and is not a
    cross-product one. It is also not independent of ``bucket_volume``: pressure
    is a per-bucket statistic, so a smaller bucket widens its dispersion and a
    gate calibrated at one bucket size is simply wrong at another.

    Was 0.13, which sat at GC's p95 of |signed_pressure_short| at a bucket
    volume of 500 (0.1316, n=698, re-measured 2026-08-13 over 7 days of
    svi_metrics). When ``bucket_volume`` moved to 400 the gate was re-derived
    from the RATIO rather than from an absolute p95: measured over three windows
    the 400/500 p95 ratio is 1.128 / 1.114 / 1.121 against a theoretical
    sqrt(500/400) = 1.118, while the absolute p95 at 500 moves 0.1136 to 0.1272
    across those same windows. The level of any one window is therefore not
    stable enough to re-derive from, and only 12 days of GCZ6 tape exist. So
    0.13 * sqrt(500/400) = 0.1453, taken as 0.145, which keeps the original
    calibration's provenance rather than substituting a quieter window for it;
    the direct measurement on the widest window, 0.1435, agrees to within 1.3%.
    Leaving the gate at 0.13 against 400-lot buckets would have trebled the
    closes clearing it, which is why D234 called the re-derivation forced.

    The same 0.13 sat beyond ES's
    p99 (p95 0.0647, p99 0.1059) and between NQ's p95 and p99 (0.0753, 0.1412),
    so it passed 1 of 353 ES buckets and 9 of 553 NQ ones against 36 of 698 on
    GC, and TRENDING was effectively unreachable on ES. ES and NQ now carry
    their own value; see tests/test_svi_pressure_calibration.py. This gate is
    the binding conjunct of the three: over the same sample the SNR conjunct
    passed 15.8% to 39.4%, so moving regime_snr_threshold would not have
    restored TRENDING."""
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
