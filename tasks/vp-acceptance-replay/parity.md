# Parity

- run at: 2026-10-05T07:50:39.423561+00:00
- commit: 7caf110c8ffb6032e4a9633c84fc5bcfb7191735
- window: 2026-09-01T21:00:00+00:00 to 2026-10-04T21:00:00+00:00, the end exclusive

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

Parity is judged on the episodes outside the live feed's queue overflow spans (D626). A span opens at the minute of the last sample before `feed.queue_overflow_drops` rises, and runs to the next process start or the end of the CME day. Keys inside a span leave both sides. The mark is 0.900 for every product.

## GC

cross-check: zero mismatches for every kind and rule

Overflow exclusion (D626): 7 spans; 2278 of 27651 live minutes, 42 stored keys, and 41 replayed keys excluded; universe kept 623 of 665 (0.937).

On every key, before the exclusion: recall 0.922, precision 0.923 (613 matched of 665 stored in the universe, 664 eligible).

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 623 | 18 | 671 | 632 | 597 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.958 | 0.945 | 6 | 74 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-08: 2
- 2026-09-09: 3
- 2026-09-11: 3
- 2026-09-14: 1
- 2026-09-18: 5
- 2026-09-25: 8
- 2026-09-29: 3
- 2026-10-02: 1

Unmatched replayed episodes per CME day:

- 2026-09-07: 13
- 2026-09-08: 5
- 2026-09-09: 14
- 2026-09-11: 8
- 2026-09-14: 7
- 2026-09-15: 4
- 2026-09-18: 7
- 2026-09-22: 2
- 2026-09-25: 8
- 2026-09-29: 5
- 2026-10-02: 1

## ES

cross-check: zero mismatches for every kind and rule

Overflow exclusion (D626): 18 spans; 3565 of 26011 live minutes, 78 stored keys, and 90 replayed keys excluded; universe kept 471 of 549 (0.858).

On every key, before the exclusion: recall 0.953, precision 0.941 (523 matched of 549 stored in the universe, 556 eligible).

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 471 | 11 | 533 | 478 | 458 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.972 | 0.958 | 2 | 75 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-04: 3
- 2026-09-08: 3
- 2026-09-11: 2
- 2026-09-14: 3
- 2026-09-22: 2

Unmatched replayed episodes per CME day:

- 2026-09-08: 10
- 2026-09-10: 1
- 2026-09-11: 4
- 2026-09-14: 17
- 2026-09-16: 2
- 2026-09-18: 30
- 2026-09-22: 10
- 2026-09-25: 1

## NQ

cross-check: zero mismatches for every kind and rule

Overflow exclusion (D626): 30 spans; 11007 of 25927 live minutes, 201 stored keys, and 273 replayed keys excluded; universe kept 332 of 533 (0.623).

On every key, before the exclusion: recall 0.856, precision 0.770 (456 matched of 533 stored in the universe, 592 eligible).

| stored in universe | stored out | replayed | eligible | matched |
| --- | --- | --- | --- | --- |
| 332 | 12 | 373 | 339 | 330 |

| recall | precision | near matches | unmatched replayed | profile-only minutes |
| --- | --- | --- | --- | --- |
| 0.994 | 0.973 | 0 | 43 | 0 |

Unmatched stored episodes per CME day:

- 2026-09-04: 1
- 2026-09-08: 1

Unmatched replayed episodes per CME day:

- 2026-09-04: 1
- 2026-09-07: 8
- 2026-09-08: 3
- 2026-09-09: 4
- 2026-09-10: 1
- 2026-09-14: 7
- 2026-09-18: 16
- 2026-09-21: 1
- 2026-10-02: 2

PARITY: PASS

