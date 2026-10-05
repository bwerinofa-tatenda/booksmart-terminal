# Bar tier

- run at: 2026-10-05T08:03:38.270368+00:00
- commit: b480e9f0565333a3a2855ad3e829bd9f1638a994
- window: 2026-06-30T21:00:00+00:00 to 2026-10-04T21:00:00+00:00, the end exclusive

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

## Bar minute coverage per CME day

### GC

| CME day | contract | bar minutes |
| --- | --- | --- |
| 2026-07-01 | GCQ6 | 1378 |
| 2026-07-02 | GCQ6 | 1380 |
| 2026-07-03 | GCQ6 | 1135 |
| 2026-07-06 | GCQ6 | 1376 |
| 2026-07-07 | GCQ6 | 1370 |
| 2026-07-08 | GCQ6 | 1377 |
| 2026-07-09 | GCQ6 | 1378 |
| 2026-07-10 | GCQ6 | 1369 |
| 2026-07-13 | GCQ6 | 674 |
| 2026-07-14 | GCQ6 | 39 |
| 2026-07-15 | GCQ6 | 1380 |
| 2026-07-16 | GCQ6 | 1379 |
| 2026-07-17 | GCQ6 | 1378 |
| 2026-07-20 | GCQ6 | 1373 |
| 2026-07-21 | GCQ6 | 1374 |
| 2026-07-22 | GCQ6 | 1371 |
| 2026-07-23 | GCQ6 | 1374 |
| 2026-07-24 | GCQ6 | 1366 |
| 2026-07-27 | GCQ6 | 1377 |
| 2026-07-28 | GCQ6 | 1376 |
| 2026-07-29 | GCQ6 | 1299 |
| 2026-07-30 | GCQ6 | 622 |
| 2026-07-31 | GCQ6 | 45 |
| 2026-08-03 | GCZ6 | 1378 |
| 2026-08-04 | GCZ6 | 1367 |
| 2026-08-05 | GCZ6 | 1378 |
| 2026-08-06 | GCZ6 | 1380 |
| 2026-08-07 | GCZ6 | 1373 |
| 2026-08-10 | GCZ6 | 1379 |
| 2026-08-11 | GCZ6 | 1379 |
| 2026-08-12 | GCZ6 | 1377 |
| 2026-08-13 | GCZ6 | 1380 |
| 2026-08-14 | GCZ6 | 1379 |
| 2026-08-17 | GCZ6 | 1380 |
| 2026-08-18 | GCZ6 | 1380 |
| 2026-08-19 | GCZ6 | 1379 |
| 2026-08-20 | GCZ6 | 1380 |
| 2026-08-21 | GCZ6 | 1380 |
| 2026-08-24 | GCZ6 | 1379 |
| 2026-08-25 | GCZ6 | 1380 |
| 2026-08-26 | GCZ6 | 1380 |
| 2026-08-27 | GCZ6 | 1380 |
| 2026-08-28 | GCZ6 | 1379 |
| 2026-08-31 | GCZ6 | 1380 |
| 2026-09-01 | GCZ6 | 1379 |
| 2026-09-02 | GCZ6 | 1380 |
| 2026-09-03 | GCZ6 | 1380 |
| 2026-09-04 | GCZ6 | 1380 |
| 2026-09-07 | GCZ6 | 506 |
| 2026-09-08 | GCZ6 | 1020 |
| 2026-09-09 | GCZ6 | 1381 |
| 2026-09-10 | GCZ6 | 1381 |
| 2026-09-11 | GCZ6 | 1379 |
| 2026-09-14 | GCZ6 | 1380 |
| 2026-09-15 | GCZ6 | 1380 |
| 2026-09-16 | GCZ6 | 1380 |
| 2026-09-17 | GCZ6 | 1380 |
| 2026-09-18 | GCZ6 | 1380 |
| 2026-09-21 | GCZ6 | 1379 |
| 2026-09-22 | GCZ6 | 1380 |
| 2026-09-23 | GCZ6 | 1380 |
| 2026-09-24 | GCZ6 | 1379 |
| 2026-09-25 | GCZ6 | 1379 |
| 2026-09-28 | GCZ6 | 1380 |
| 2026-09-29 | GCZ6 | 1380 |
| 2026-09-30 | GCZ6 | 1379 |
| 2026-10-01 | GCZ6 | 1377 |
| 2026-10-02 | GCZ6 | 1380 |

## Agreement with the exact tier over the exact window

window 2026-09-01T21:00:00Z to 2026-10-04T21:00:00Z, the end exclusive

### GC

trades: cross-check: zero mismatches for every kind and rule

bars: cross-check: zero mismatches for every kind and rule

runs accepted at 2 closes and 150 contracts, matched on (kind, rule, side, first-close minute): 1312 from trades, 1298 from bars, 977 shared. The shared runs are 0.745 of the trade tier's and 0.753 of the bar tier's; the smaller is the agreement, 0.745

Below 0.900, so no re-score. Report-only.

# Bar tier

- run at: 2026-10-05T08:10:15.782664+00:00
- commit: b480e9f0565333a3a2855ad3e829bd9f1638a994
- window: 2026-06-30T21:00:00+00:00 to 2026-10-04T21:00:00+00:00, the end exclusive

## Loaded profile config per product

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

## Bar minute coverage per CME day

### ES

| CME day | contract | bar minutes |
| --- | --- | --- |
| 2026-07-01 | ESU6 | 1380 |
| 2026-07-02 | ESU6 | 1380 |
| 2026-07-03 | ESU6 | 1140 |
| 2026-07-06 | ESU6 | 1380 |
| 2026-07-07 | ESU6 | 1380 |
| 2026-07-08 | ESU6 | 1380 |
| 2026-07-09 | ESU6 | 1380 |
| 2026-07-10 | ESU6 | 1380 |
| 2026-07-13 | ESU6 | 1380 |
| 2026-07-14 | ESU6 | 1380 |
| 2026-07-15 | ESU6 | 47 |
| 2026-07-17 | ESU6 | 1297 |
| 2026-07-20 | ESU6 | 1360 |
| 2026-07-21 | ESU6 | 1365 |
| 2026-07-22 | ESU6 | 1376 |
| 2026-07-23 | ESU6 | 1380 |
| 2026-07-24 | ESU6 | 1371 |
| 2026-07-27 | ESU6 | 1358 |
| 2026-07-28 | ESU6 | 1357 |
| 2026-07-29 | ESU6 | 1361 |
| 2026-07-30 | ESU6 | 1363 |
| 2026-07-31 | ESU6 | 1134 |
| 2026-08-03 | ESU6 | 1380 |
| 2026-08-04 | ESU6 | 1363 |
| 2026-08-05 | ESU6 | 1379 |
| 2026-08-06 | ESU6 | 1380 |
| 2026-08-07 | ESU6 | 1362 |
| 2026-08-10 | ESU6 | 1380 |
| 2026-08-11 | ESU6 | 1380 |
| 2026-08-12 | ESU6 | 1379 |
| 2026-08-13 | ESU6 | 1366 |
| 2026-08-14 | ESU6 | 1366 |
| 2026-08-17 | ESU6 | 1366 |
| 2026-08-18 | ESU6 | 1365 |
| 2026-08-19 | ESU6 | 1365 |
| 2026-08-20 | ESU6 | 1366 |
| 2026-08-21 | ESU6 | 1366 |
| 2026-08-24 | ESU6 | 1366 |
| 2026-08-25 | ESU6 | 1366 |
| 2026-08-26 | ESU6 | 1366 |
| 2026-08-27 | ESU6 | 1366 |
| 2026-08-28 | ESU6 | 1366 |
| 2026-08-31 | ESU6 | 1366 |
| 2026-09-01 | ESU6 | 1366 |
| 2026-09-02 | ESU6 | 1366 |
| 2026-09-03 | ESU6 | 1365 |
| 2026-09-04 | ESU6 | 1365 |
| 2026-09-07 | ESU6 | 509 |
| 2026-09-08 | ESU6 | 1006 |
| 2026-09-09 | ESU6 | 1365 |
| 2026-09-10 | ESU6 | 1365 |
| 2026-09-11 | ESU6 | 1366 |
| 2026-09-14 | ESU6 | 1366 |
| 2026-09-15 | ESU6 | 1365 |
| 2026-09-16 | ESU6 | 1359 |
| 2026-09-17 | ESU6 | 1355 |
| 2026-09-18 | ESZ6 | 1280 |
| 2026-09-21 | ESZ6 | 1366 |
| 2026-09-22 | ESZ6 | 1366 |
| 2026-09-23 | ESZ6 | 1366 |
| 2026-09-24 | ESZ6 | 1366 |
| 2026-09-25 | ESZ6 | 1366 |
| 2026-09-28 | ESZ6 | 1366 |
| 2026-09-29 | ESZ6 | 1366 |
| 2026-09-30 | ESZ6 | 1366 |
| 2026-10-01 | ESZ6 | 1367 |
| 2026-10-02 | ESZ6 | 1366 |

## Agreement with the exact tier over the exact window

window 2026-09-01T21:00:00Z to 2026-10-04T21:00:00Z, the end exclusive

### ES

trades: cross-check: zero mismatches for every kind and rule

bars: cross-check: zero mismatches for every kind and rule

runs accepted at 2 closes and 150 contracts, matched on (kind, rule, side, first-close minute): 1154 from trades, 1181 from bars, 893 shared. The shared runs are 0.774 of the trade tier's and 0.756 of the bar tier's; the smaller is the agreement, 0.756

Below 0.900, so no re-score. Report-only.

# Bar tier

- run at: 2026-10-05T08:13:44.211746+00:00
- commit: b480e9f0565333a3a2855ad3e829bd9f1638a994
- window: 2026-06-30T21:00:00+00:00 to 2026-10-04T21:00:00+00:00, the end exclusive

## Loaded profile config per product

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

## Bar minute coverage per CME day

### NQ

| CME day | contract | bar minutes |
| --- | --- | --- |
| 2026-07-01 | NQU6 | 1380 |
| 2026-07-02 | NQU6 | 1380 |
| 2026-07-03 | NQU6 | 1139 |
| 2026-07-06 | NQU6 | 1380 |
| 2026-07-07 | NQU6 | 1380 |
| 2026-07-08 | NQU6 | 1380 |
| 2026-07-09 | NQU6 | 1380 |
| 2026-07-10 | NQU6 | 1380 |
| 2026-07-13 | NQU6 | 1380 |
| 2026-07-14 | NQU6 | 1380 |
| 2026-07-15 | NQU6 | 47 |
| 2026-07-17 | NQU6 | 1297 |
| 2026-07-20 | NQU6 | 1362 |
| 2026-07-21 | NQU6 | 1374 |
| 2026-07-22 | NQU6 | 1378 |
| 2026-07-23 | NQU6 | 1380 |
| 2026-07-24 | NQU6 | 1371 |
| 2026-07-27 | NQU6 | 1376 |
| 2026-07-28 | NQU6 | 1365 |
| 2026-07-29 | NQU6 | 1362 |
| 2026-07-30 | NQU6 | 1362 |
| 2026-07-31 | NQU6 | 1358 |
| 2026-08-03 | NQU6 | 1380 |
| 2026-08-04 | NQU6 | 1380 |
| 2026-08-05 | NQU6 | 1380 |
| 2026-08-06 | NQU6 | 1380 |
| 2026-08-07 | NQU6 | 1363 |
| 2026-08-10 | NQU6 | 1380 |
| 2026-08-11 | NQU6 | 1380 |
| 2026-08-12 | NQU6 | 1380 |
| 2026-08-13 | NQU6 | 1380 |
| 2026-08-14 | NQU6 | 1366 |
| 2026-08-17 | NQU6 | 1366 |
| 2026-08-18 | NQU6 | 1366 |
| 2026-08-19 | NQU6 | 1365 |
| 2026-08-20 | NQU6 | 1366 |
| 2026-08-21 | NQU6 | 1366 |
| 2026-08-24 | NQU6 | 1366 |
| 2026-08-25 | NQU6 | 1366 |
| 2026-08-26 | NQU6 | 1366 |
| 2026-08-27 | NQU6 | 1366 |
| 2026-08-28 | NQU6 | 1366 |
| 2026-08-31 | NQU6 | 1366 |
| 2026-09-01 | NQU6 | 1366 |
| 2026-09-02 | NQU6 | 1366 |
| 2026-09-03 | NQU6 | 1366 |
| 2026-09-04 | NQU6 | 1366 |
| 2026-09-07 | NQU6 | 510 |
| 2026-09-08 | NQU6 | 1006 |
| 2026-09-09 | NQU6 | 1366 |
| 2026-09-10 | NQU6 | 1366 |
| 2026-09-11 | NQU6 | 1366 |
| 2026-09-14 | NQU6 | 1366 |
| 2026-09-15 | NQU6 | 1357 |
| 2026-09-16 | NQU6 | 1348 |
| 2026-09-17 | NQU6 | 1297 |
| 2026-09-18 | NQZ6 | 1280 |
| 2026-09-21 | NQZ6 | 1366 |
| 2026-09-22 | NQZ6 | 1366 |
| 2026-09-23 | NQZ6 | 1366 |
| 2026-09-24 | NQZ6 | 1366 |
| 2026-09-25 | NQZ6 | 1366 |
| 2026-09-28 | NQZ6 | 1366 |
| 2026-09-29 | NQZ6 | 1366 |
| 2026-09-30 | NQZ6 | 1366 |
| 2026-10-01 | NQZ6 | 1366 |
| 2026-10-02 | NQZ6 | 1366 |

## Agreement with the exact tier over the exact window

window 2026-09-01T21:00:00Z to 2026-10-04T21:00:00Z, the end exclusive

### NQ

trades: cross-check: zero mismatches for every kind and rule

bars: cross-check: zero mismatches for every kind and rule

runs accepted at 2 closes and 150 contracts, matched on (kind, rule, side, first-close minute): 1225 from trades, 1291 from bars, 959 shared. The shared runs are 0.783 of the trade tier's and 0.743 of the bar tier's; the smaller is the agreement, 0.743

Below 0.900, so no re-score. Report-only.

