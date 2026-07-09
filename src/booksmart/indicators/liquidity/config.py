"""Liquidity indicator configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class HeatmapConfig:
    """Liquidity heatmap analytics configuration.

    Controls frame capture, clustering, marker detection, and regime
    classification. Use the class methods to get instrument-appropriate defaults.
    """

    # Frame capture
    frame_interval_ms: int = 100
    buffer_minutes: int = 60
    max_frames: int = 36000  # 60min * 60s * 10fps at 100ms interval

    # Instrument parameters
    tick_size: float = 0.10
    depth_levels: int = 20

    # Clustering — persistent liquidity zone detection
    cluster_ticks: int = 20  # Bin width: N ticks per cluster zone
    min_cluster_persistence_pct: float = 0.30
    min_cluster_volume: int = 80
    min_persistence_frames: int = 300
    membership_smooth_frames: int = 10
    level_removed_hysteresis: int = 3
    top_n_per_side: int = 5  # Max key levels kept per side (above/below mid)
    block_min_size: int = 20  # Single resting level >= this flags a block
    verified_band_dollars: float = 50.0  # Blocks beyond this from mid are unverified
    near_max_ticks: int = 100
    medium_max_ticks: int = 300

    # Target tiering — resting-liquidity preference and front-run placement
    tier_min_block_age_s: float = 60.0  # Below this a block demotes A->B (when age known)
    tier_min_t1_distance_ticks: int = 30  # Nearest a block may claim T1 (qualifies_t1)
    tier_front_run_ticks: int = 2  # Default ticks in front of a block to place a target
    tier_strong_front_run_ticks: int = 3  # Front-run ticks for strong (large) blocks
    tier_strong_block_multiple: float = 2.0  # Block >= block_min_size * this is "strong"

    # Level-reaction monitor — touch classification state machine
    approach_ticks: int = 15  # Mid within this of a tracked level enters APPROACH
    acceptance_window_s: float = 120.0  # BREAK_TEST acceptance clock duration
    acceptance_min_volume: int = 150  # Contracts traded beyond level to accept S2
    acceptance_max_beyond_ticks: int = 30  # Max distance beyond level that feeds S2
    s1_flip_min_volume: int = 20  # Since-watch opposing flow needed for S1
    retest_grace_windows: int = 2  # Marker windows to await re-stack (S3 vs S2b)
    test_decay_lookback_min: int = 45  # S5 repeated-test counter window
    test_decay_max_tests: int = 3  # Fades disabled at a level beyond this test count
    level_reaction_wake_debounce_s: float = 30.0  # WakeGate debounce between wakes
    phantom_pull_min_count: int = 3  # Pull-on-approach count that flags S6 phantom
    naked_near_max_ticks: int = 100  # Max distance a naked hi/lo level may track

    # Distance clip — resting-window and historical-candidate dollar half-width
    distance_clip_dollars: float = 0.0  # 0 disables clipping

    # Historical hi/lo reference levels (multi-horizon)
    hilo_enabled: bool = False
    hilo_session_days: int = 5  # Session-group lookback (trading days)
    hilo_daily_days: int = 10  # Daily hi/lo lookback (trading days)
    hilo_weekly_weeks: int = 4  # Weekly hi/lo lookback (weeks)
    hilo_monthly_months: int = 1  # Monthly hi/lo lookback (months)

    # Liquidity marker detection
    marker_threshold: int = 30  # Volume delta to qualify as marker event
    comparison_window_seconds: float = 60.0  # Observation window
    sub_comparison_seconds: float = 10.0  # Internal sub-comparison interval
    marker_window_minutes: int = 20  # Recent-event buffer for get_summary()
    marker_percentile_samples: int = 200  # Rolling sample for SMALL/MEDIUM/LARGE

    # Regime detection
    range_symmetry_threshold: float = 0.7
    trend_shift_lookback_frames: int = 12000  # 20 minutes at 100ms cadence
    regime_check_interval_seconds: float = 5.0
    regime_range_max_shift: float = 2.0
    regime_breakout_shift: float = 5.0
    regime_trend_shift: float = 3.0

    # Cross-referencing with absorption events
    absorption_proximity_ticks: int = 3
    absorption_match_grace_refreshes: int = 5

    @classmethod
    def for_gold(cls) -> "HeatmapConfig":
        """GC: thin book, $0.10 ticks, 20-tick ($2.00) cluster zones."""
        return cls(
            tick_size=0.10,
            depth_levels=3000,
            cluster_ticks=20,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=5,
            marker_threshold=10,
            distance_clip_dollars=200.0,
            top_n_per_side=8,
            hilo_enabled=True,
            naked_near_max_ticks=200,
        )

    @classmethod
    def for_es(cls) -> "HeatmapConfig":
        """ES: deep book, $0.25 ticks, 6-tick ($1.50) cluster zones."""
        return cls(
            tick_size=0.25,
            depth_levels=30,
            cluster_ticks=6,
            min_cluster_volume=200,
            marker_threshold=80,
        )

    @classmethod
    def for_nq(cls) -> "HeatmapConfig":
        """NQ: medium-depth book, $0.25 ticks, 6-tick ($1.50) cluster zones."""
        return cls(
            tick_size=0.25,
            depth_levels=25,
            cluster_ticks=6,
            min_cluster_volume=150,
            marker_threshold=60,
        )
