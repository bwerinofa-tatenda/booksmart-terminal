# Parity

- run at: 2026-09-27T19:19:38.151013+00:00
- commit: d390e13e003a98b3668b93c2e5d0328cc3372a67
- window: 2026-09-01T21:00:00+00:00 to 2026-09-26T21:00:00+00:00, the end exclusive

## Loaded profile config per product

### GC

```json
{
  "heatmap": {
    "absorption_match_grace_refreshes": 5,
    "absorption_proximity_ticks": 3,
    "acceptance_max_beyond_ticks": 30,
    "acceptance_min_volume": 150,
    "acceptance_window_s": 120.0,
    "approach_ticks": 15,
    "block_min_size": 20,
    "buffer_minutes": 60,
    "cluster_ticks": 20,
    "comparison_window_seconds": 60.0,
    "depth_levels": 3000,
    "distance_clip_dollars": 200.0,
    "frame_interval_ms": 100,
    "hilo_daily_days": 10,
    "hilo_enabled": true,
    "hilo_monthly_months": 1,
    "hilo_session_days": 5,
    "hilo_weekly_weeks": 4,
    "level_reaction_wake_debounce_s": 30.0,
    "level_removed_hysteresis": 3,
    "marker_percentile_samples": 200,
    "marker_threshold": 10,
    "marker_window_minutes": 20,
    "max_frames": 36000,
    "medium_max_ticks": 300,
    "membership_smooth_frames": 10,
    "min_cluster_persistence_pct": 0.1,
    "min_cluster_volume": 5,
    "min_persistence_frames": 300,
    "naked_near_max_ticks": 200,
    "near_max_ticks": 100,
    "phantom_pull_min_count": 3,
    "range_symmetry_threshold": 0.7,
    "regime_breakout_shift": 5.0,
    "regime_check_interval_seconds": 5.0,
    "regime_range_max_shift": 2.0,
    "regime_trend_shift": 3.0,
    "retest_grace_windows": 2,
    "s1_flip_min_volume": 20,
    "sub_comparison_seconds": 10.0,
    "test_decay_lookback_min": 45,
    "test_decay_max_tests": 3,
    "tick_size": 0.1,
    "tier_front_run_ticks": 2,
    "tier_min_block_age_s": 60.0,
    "tier_min_t1_distance_ticks": 30,
    "tier_strong_block_multiple": 2.0,
    "tier_strong_front_run_ticks": 3,
    "top_n_per_side": 8,
    "trend_shift_lookback_frames": 12000,
    "verified_band_dollars": 50.0
  },
  "tick_size": 0.1,
  "volume_profile": {
    "acceptance_min_closes": 2,
    "acceptance_min_volume": 150,
    "cluster_ticks": 10,
    "developing_min_coverage_minutes": 30,
    "developing_slice_minutes": 30,
    "developing_va_enabled": true,
    "developing_window_minutes": 120,
    "hvn_prominence_pct": 0.25,
    "lvn_max_pct": 0.4,
    "max_hvns": 9,
    "min_occupied_bins": 16,
    "naked_poc_lookback_sessions": 10,
    "value_area_pct": 0.7
  }
}
```

### ES

```json
{
  "heatmap": {
    "absorption_match_grace_refreshes": 5,
    "absorption_proximity_ticks": 3,
    "acceptance_max_beyond_ticks": 10,
    "acceptance_min_volume": 1250,
    "acceptance_window_s": 120.0,
    "approach_ticks": 5,
    "block_min_size": 300,
    "buffer_minutes": 60,
    "cluster_ticks": 16,
    "comparison_window_seconds": 60.0,
    "depth_levels": 3000,
    "distance_clip_dollars": 175.0,
    "frame_interval_ms": 100,
    "hilo_daily_days": 10,
    "hilo_enabled": true,
    "hilo_monthly_months": 1,
    "hilo_session_days": 5,
    "hilo_weekly_weeks": 4,
    "level_reaction_wake_debounce_s": 30.0,
    "level_removed_hysteresis": 3,
    "marker_percentile_samples": 200,
    "marker_threshold": 90,
    "marker_window_minutes": 20,
    "max_frames": 36000,
    "medium_max_ticks": 100,
    "membership_smooth_frames": 10,
    "min_cluster_persistence_pct": 0.1,
    "min_cluster_volume": 45,
    "min_persistence_frames": 300,
    "naked_near_max_ticks": 70,
    "near_max_ticks": 32,
    "phantom_pull_min_count": 3,
    "range_symmetry_threshold": 0.7,
    "regime_breakout_shift": 5.0,
    "regime_check_interval_seconds": 5.0,
    "regime_range_max_shift": 2.0,
    "regime_trend_shift": 3.0,
    "retest_grace_windows": 2,
    "s1_flip_min_volume": 150,
    "sub_comparison_seconds": 10.0,
    "test_decay_lookback_min": 45,
    "test_decay_max_tests": 3,
    "tick_size": 0.25,
    "tier_front_run_ticks": 1,
    "tier_min_block_age_s": 60.0,
    "tier_min_t1_distance_ticks": 10,
    "tier_strong_block_multiple": 2.0,
    "tier_strong_front_run_ticks": 2,
    "top_n_per_side": 8,
    "trend_shift_lookback_frames": 12000,
    "verified_band_dollars": 40.0
  },
  "tick_size": 0.25,
  "volume_profile": {
    "acceptance_min_closes": 2,
    "acceptance_min_volume": 150,
    "cluster_ticks": 4,
    "developing_min_coverage_minutes": 30,
    "developing_slice_minutes": 30,
    "developing_va_enabled": true,
    "developing_window_minutes": 120,
    "hvn_prominence_pct": 0.25,
    "lvn_max_pct": 0.4,
    "max_hvns": 9,
    "min_occupied_bins": 20,
    "naked_poc_lookback_sessions": 10,
    "value_area_pct": 0.7
  }
}
```

### NQ

```json
{
  "heatmap": {
    "absorption_match_grace_refreshes": 5,
    "absorption_proximity_ticks": 3,
    "acceptance_max_beyond_ticks": 75,
    "acceptance_min_volume": 450,
    "acceptance_window_s": 120.0,
    "approach_ticks": 40,
    "block_min_size": 50,
    "buffer_minutes": 60,
    "cluster_ticks": 60,
    "comparison_window_seconds": 60.0,
    "depth_levels": 3000,
    "distance_clip_dollars": 1250.0,
    "frame_interval_ms": 100,
    "hilo_daily_days": 10,
    "hilo_enabled": true,
    "hilo_monthly_months": 1,
    "hilo_session_days": 5,
    "hilo_weekly_weeks": 4,
    "level_reaction_wake_debounce_s": 30.0,
    "level_removed_hysteresis": 3,
    "marker_percentile_samples": 200,
    "marker_threshold": 30,
    "marker_window_minutes": 20,
    "max_frames": 36000,
    "medium_max_ticks": 750,
    "membership_smooth_frames": 10,
    "min_cluster_persistence_pct": 0.1,
    "min_cluster_volume": 15,
    "min_persistence_frames": 300,
    "naked_near_max_ticks": 500,
    "near_max_ticks": 250,
    "phantom_pull_min_count": 3,
    "range_symmetry_threshold": 0.7,
    "regime_breakout_shift": 5.0,
    "regime_check_interval_seconds": 5.0,
    "regime_range_max_shift": 2.0,
    "regime_trend_shift": 3.0,
    "retest_grace_windows": 2,
    "s1_flip_min_volume": 60,
    "sub_comparison_seconds": 10.0,
    "test_decay_lookback_min": 45,
    "test_decay_max_tests": 3,
    "tick_size": 0.25,
    "tier_front_run_ticks": 4,
    "tier_min_block_age_s": 60.0,
    "tier_min_t1_distance_ticks": 75,
    "tier_strong_block_multiple": 2.0,
    "tier_strong_front_run_ticks": 6,
    "top_n_per_side": 8,
    "trend_shift_lookback_frames": 12000,
    "verified_band_dollars": 300.0
  },
  "tick_size": 0.25,
  "volume_profile": {
    "acceptance_min_closes": 2,
    "acceptance_min_volume": 150,
    "cluster_ticks": 20,
    "developing_min_coverage_minutes": 30,
    "developing_slice_minutes": 30,
    "developing_va_enabled": true,
    "developing_window_minutes": 120,
    "hvn_prominence_pct": 0.25,
    "lvn_max_pct": 0.4,
    "max_hvns": 9,
    "min_occupied_bins": 18,
    "naked_poc_lookback_sessions": 10,
    "value_area_pct": 0.7
  }
}
```

## GC

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 487 | 0 | 535 | 487 | 451 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.926 | 0.926 | 3 | 84 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-04: 5
- 2026-09-08: 2
- 2026-09-09: 3
- 2026-09-10: 9
- 2026-09-11: 3
- 2026-09-14: 1
- 2026-09-18: 5
- 2026-09-25: 8

## ES

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 367 | 5 | 442 | 375 | 347 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.946 | 0.925 | 2 | 95 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-04: 3
- 2026-09-08: 3
- 2026-09-09: 2
- 2026-09-10: 2
- 2026-09-11: 2
- 2026-09-14: 3
- 2026-09-22: 4
- 2026-09-24: 1

## NQ

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 385 | 3 | 454 | 403 | 326 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.847 | 0.809 | 4 | 128 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-02: 5
- 2026-09-03: 1
- 2026-09-04: 10
- 2026-09-08: 4
- 2026-09-09: 2
- 2026-09-10: 2
- 2026-09-11: 2
- 2026-09-14: 1
- 2026-09-15: 1
- 2026-09-16: 1
- 2026-09-21: 1
- 2026-09-22: 4
- 2026-09-23: 5
- 2026-09-24: 5
- 2026-09-25: 15

PARITY: FAIL

