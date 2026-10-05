# Fit

- run at: 2026-10-05T08:02:37.617578+00:00
- commit: dc12dbf837e6cceeea62db470c620c6d05c042ab
- window: 2026-09-01T21:00:00+00:00 to 2026-09-17T21:00:00+00:00, the end exclusive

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

# The top 5 cells per kind, and the gates the live tracker runs under

## GC

cross-check: zero mismatches for every kind and rule

fit window 2026-09-01T21:00:00Z to 2026-09-17T21:00:00Z, the end exclusive, contract every contract

median judged-minute volume 69.0, over 1381 New York minutes of day

### session

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |
| minute/absolute/5 closes/150 | 61/103 = 0.592 | 107/221 = 0.484 | 0.108 |
| minute/absolute/5 closes/138 | 61/103 = 0.592 | 107/221 = 0.484 | 0.108 |
| beyond/absolute/5 closes/138 | 61/103 = 0.592 | 107/221 = 0.484 | 0.108 |
| beyond/absolute/5 closes/150 | 60/102 = 0.588 | 108/222 = 0.486 | 0.102 |
| beyond/share/5 closes/q=2 | 61/104 = 0.587 | 107/220 = 0.486 | 0.100 |

### prior_va

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |
| minute/share/8 closes/q=8 | 23/38 = 0.605 | 28/83 = 0.337 | 0.268 |
| beyond/share/8 closes/q=8 | 23/38 = 0.605 | 28/83 = 0.337 | 0.268 |
| beyond/share/6 closes/q=8 | 24/40 = 0.600 | 27/81 = 0.333 | 0.267 |
| minute/share/6 closes/q=8 | 24/41 = 0.585 | 27/80 = 0.338 | 0.248 |
| beyond/share/1 closes/q=2 | 39/71 = 0.549 | 16/52 = 0.308 | 0.242 |

### prior_extremes

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |

### the live gates, 2 closes and 150 contracts, under each count rule

| kind | rule | accepted | rejected | spread |
| --- | --- | --- | --- | --- |
| session | minute | 88/181 = 0.486 | 72/151 = 0.477 | 0.009 |
| session | beyond | 75/159 = 0.472 | 85/173 = 0.491 | -0.020 |
| prior_va | minute | 38/77 = 0.494 | 17/46 = 0.370 | 0.124 |
| prior_va | beyond | 36/73 = 0.493 | 19/50 = 0.380 | 0.113 |
| prior_extremes | minute | 13/33 = 0.394 | 10/19 = 0.526 | -0.132 |
| prior_extremes | beyond | 13/33 = 0.394 | 10/19 = 0.526 | -0.132 |

## ES

cross-check: zero mismatches for every kind and rule

fit window 2026-09-01T21:00:00Z to 2026-09-11T21:00:00Z, the end exclusive, contract U6

median judged-minute volume 212.0, over 1366 New York minutes of day

### session

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |
| minute/absolute/1 closes/1696 | 40/72 = 0.556 | 18/52 = 0.346 | 0.209 |
| beyond/absolute/6 closes/1696 | 21/33 = 0.636 | 44/90 = 0.489 | 0.147 |
| beyond/absolute/1 closes/424 | 44/84 = 0.524 | 15/39 = 0.385 | 0.139 |
| minute/absolute/1 closes/848 | 45/85 = 0.529 | 15/38 = 0.395 | 0.135 |
| minute/absolute/6 closes/1696 | 21/34 = 0.618 | 44/89 = 0.494 | 0.123 |

### prior_va

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |

### prior_extremes

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |

### the live gates, 2 closes and 150 contracts, under each count rule

| kind | rule | accepted | rejected | spread |
| --- | --- | --- | --- | --- |
| session | minute | 37/78 = 0.474 | 25/46 = 0.543 | -0.069 |
| session | beyond | 37/78 = 0.474 | 25/46 = 0.543 | -0.069 |
| prior_va | minute | 10/23 = 0.435 | 7/12 = 0.583 | -0.149 |
| prior_va | beyond | 10/22 = 0.455 | 7/12 = 0.583 | -0.129 |
| prior_extremes | minute | 13/23 = 0.565 | 6/16 = 0.375 | 0.190 |
| prior_extremes | beyond | 13/23 = 0.565 | 6/16 = 0.375 | 0.190 |

## NQ

cross-check: zero mismatches for every kind and rule

fit window 2026-09-01T21:00:00Z to 2026-09-11T21:00:00Z, the end exclusive, contract U6

median judged-minute volume 130.0, over 1366 New York minutes of day

### session

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |
| beyond/absolute/10 closes/1040 | 26/43 = 0.605 | 92/150 = 0.613 | -0.009 |
| beyond/share/6 closes/q=4 | 38/67 = 0.567 | 76/127 = 0.598 | -0.031 |
| minute/absolute/10 closes/1040 | 25/43 = 0.581 | 92/150 = 0.613 | -0.032 |
| minute/share/1 closes/q=4 | 52/91 = 0.571 | 62/102 = 0.608 | -0.036 |
| beyond/absolute/8 closes/1040 | 26/45 = 0.578 | 90/146 = 0.616 | -0.039 |

### prior_va

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |
| minute/absolute/6 closes/520 | 22/43 = 0.512 | 28/63 = 0.444 | 0.067 |
| beyond/absolute/6 closes/520 | 22/43 = 0.512 | 28/63 = 0.444 | 0.067 |
| minute/absolute/6 closes/0 | 22/44 = 0.500 | 27/62 = 0.435 | 0.065 |
| beyond/absolute/6 closes/0 | 22/44 = 0.500 | 27/62 = 0.435 | 0.065 |
| minute/absolute/6 closes/150 | 22/44 = 0.500 | 27/62 = 0.435 | 0.065 |

### prior_extremes

| cell | accepted | rejected | spread |
| --- | --- | --- | --- |

### the live gates, 2 closes and 150 contracts, under each count rule

| kind | rule | accepted | rejected | spread |
| --- | --- | --- | --- | --- |
| session | minute | 62/118 = 0.525 | 45/74 = 0.608 | -0.083 |
| session | beyond | 61/116 = 0.526 | 47/76 = 0.618 | -0.093 |
| prior_va | minute | 30/70 = 0.429 | 16/36 = 0.444 | -0.016 |
| prior_va | beyond | 29/65 = 0.446 | 17/41 = 0.415 | 0.032 |
| prior_extremes | minute | 24/36 = 0.667 | 5/10 = 0.500 | 0.167 |
| prior_extremes | beyond | 24/36 = 0.667 | 5/10 = 0.500 | 0.167 |

