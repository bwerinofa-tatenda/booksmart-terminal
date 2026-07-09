"""Absorption indicator configuration.

Detection model (2026-06 redesign): a burst of aggressive volume at a price
level opens a PENDING candidate when it crosses ``trigger_volume`` (or the
adaptive floor once history is warm). The candidate is held open for
``confirmation_window_ms`` and resolves by OUTCOME:

- HELD     — one-sided flow RETURNED to within ``hold_band_ticks`` of the anchor
             by the deadline with the level refilling; emitted as an
             AbsorptionEvent. Transient excursions within
             (``hold_band_ticks``, ``break_band_ticks``] are tolerated and
             exposed via ``peak_displacement_ticks``.
- BROKEN    — price displaced beyond ``break_band_ticks`` (IMPACT sweep) or
             one-sided flow overwhelmed the level (RATIO sweep); emitted as a
             SweepEvent before the window closes.
- REJECTED  — one-sided flow displaced the mid ADVERSELY beyond
             ``break_band_ticks`` (the level pushed price back against the
             aggressor); emitted as an AbsorptionEvent with outcome="REJECTED".
- (fizzle)  — balanced or sub-band bursts emit nothing.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AbsorptionConfig:
    """Absorption detection thresholds. Defaults are for GC (gold futures)."""

    trigger_volume: int = 50  # opens a PENDING candidate (not an emission threshold)
    confirmation_window_ms: int = 45000  # hold a candidate open this long before finalising
    accumulation_max_age_ms: int = 45000  # max age of a pre-candidate accumulation
    # window; older accumulations restart from the current trade
    sd_multiplier: float = 2.0
    tick_size: float = 0.10
    break_band_ticks: float = 5.0  # |displacement| beyond this = IMPACT sweep
    hold_band_ticks: float = 3.0  # HELD requires |final displacement| within this
    min_one_sided_ratio: float = 0.60  # aggressor share required to call absorption
    volume_history_warm: int = 60  # bursts before the adaptive trigger floor engages
    cooldown_ms: int = 30000

    measurement_windows_minutes: tuple[int, ...] = (5, 10, 15)

    # Sweep detection
    sweep_ratio_threshold: float = 0.70
    sweep_min_volume: int = 100

    @classmethod
    def for_gold(cls) -> "AbsorptionConfig":
        """GC: thin book, 45s confirmation window."""
        return cls(
            trigger_volume=50,
            confirmation_window_ms=45000,
            tick_size=0.10,
            cooldown_ms=30000,
        )

    @classmethod
    def for_es(cls) -> "AbsorptionConfig":
        """ES: deep book, higher thresholds."""
        return cls(
            trigger_volume=250,
            confirmation_window_ms=45000,
            tick_size=0.25,
            cooldown_ms=30000,
            sweep_min_volume=250,
        )

    @classmethod
    def for_nq(cls) -> "AbsorptionConfig":
        """NQ: medium-depth book."""
        return cls(
            trigger_volume=200,
            confirmation_window_ms=45000,
            tick_size=0.25,
            cooldown_ms=30000,
            sweep_min_volume=200,
        )


@dataclass
class FlowAbsorptionConfig:
    """Flow-absorption thresholds: high one-sided flow with low directional reward.

    Two detection paths share these knobs:

    - FLOW_DELTA — a window's signed delta crosses ``delta_threshold_*`` while the
      directional return stays below ``returns_floor_*_points`` (10m thresholds are
      exactly double 5m). Latched per (instrument, timeframe) until the delta
      re-arms; a per-timeframe cooldown (one window length) suppresses repeats.
    - LARGE_TRADE_FT — a large-trade 5m follow-through that completed without the
      directional 5m return reaching ``ft_returns_floor_points``.

    Defaults are for GC (gold futures).
    """

    delta_threshold_5m: int = 200
    returns_floor_5m_points: float = 5.0
    delta_threshold_10m: int = 400  # exactly double 5m (spec)
    returns_floor_10m_points: float = 10.0
    ft_returns_floor_points: float = 5.0
    min_window_fill_pct: float = 0.5
    ft_resolve_grace_s: float = 60.0
    cooldown_5m_s: float = 300.0  # one window length
    cooldown_10m_s: float = 600.0

    def __post_init__(self) -> None:
        numeric = (
            self.delta_threshold_5m,
            self.returns_floor_5m_points,
            self.delta_threshold_10m,
            self.returns_floor_10m_points,
            self.ft_returns_floor_points,
            self.min_window_fill_pct,
            self.ft_resolve_grace_s,
            self.cooldown_5m_s,
            self.cooldown_10m_s,
        )
        if any(v <= 0 for v in numeric):
            raise ValueError("FlowAbsorptionConfig numeric fields must be positive")
        if not 0 < self.min_window_fill_pct <= 1:
            raise ValueError("min_window_fill_pct must be in (0, 1]")
