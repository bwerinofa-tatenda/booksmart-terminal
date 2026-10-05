# R8 overlap

- run at: 2026-10-05T08:16:39.689219+00:00
- commit: 6e118c726550e06d770c7b4522dd0c43c2c65744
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

Report-only. An acceptance stands at a WAIT when its accepting minute had closed by the WAIT and the minute that ended its run had not. A run left open at its session end stands to the end of that session. The accepted-at column is the start of the accepting minute. A WAIT reads `no` under replayed when no session was replayed for its contract on its CME day, and then nothing is counted for it. WAITs and signals are grouped by product root, since both tables may name a contract with or without its exchange.

21 WAITs since 2026-09-01 on all products. The plan's premise 12 counted 15 at 2026-09-22T22:08:00Z: 15 of these had fired by then and 6 fired after it.

## GC

cross-check: zero mismatches for every kind and rule

1 WAITs

| wait | contract | replayed | session/minute | session/beyond | prior_va/minute | prior_va/beyond | prior_extremes/minute | prior_extremes/beyond |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-09-24T01:00:00.505022+00:00 | GCZ6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |

### acceptances standing at a WAIT

| wait | arm | side | edge | accepted at |
| --- | --- | --- | --- | --- |
| 2026-09-24T01:00:00.505022+00:00 | session/minute | above | 4326.00 | 2026-09-24T00:58:00+00:00 |
| 2026-09-24T01:00:00.505022+00:00 | session/beyond | above | 4326.00 | 2026-09-24T00:58:00+00:00 |

### signals within 30 minutes either side, of 101 read

| wait | signal | t1 |
| --- | --- | --- |

## ES

cross-check: zero mismatches for every kind and rule

4 WAITs

| wait | contract | replayed | session/minute | session/beyond | prior_va/minute | prior_va/beyond | prior_extremes/minute | prior_extremes/beyond |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-09-16T20:00:10.375827+00:00 | ESU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-18T05:00:10.224095+00:00 | ESU6 | no | n/a | n/a | n/a | n/a | n/a | n/a |
| 2026-10-01T05:00:00.347911+00:00 | ESZ6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |
| 2026-10-05T04:00:00.189925+00:00 | ESZ6 | no | n/a | n/a | n/a | n/a | n/a | n/a |

### acceptances standing at a WAIT

| wait | arm | side | edge | accepted at |
| --- | --- | --- | --- | --- |
| 2026-09-16T20:00:10.375827+00:00 | session/minute | below | 7602.00 | 2026-09-16T18:47:00+00:00 |
| 2026-09-16T20:00:10.375827+00:00 | session/beyond | below | 7602.00 | 2026-09-16T18:47:00+00:00 |
| 2026-09-16T20:00:10.375827+00:00 | prior_va/minute | below | 7581.00 | 2026-09-16T18:53:00+00:00 |
| 2026-09-16T20:00:10.375827+00:00 | prior_va/beyond | below | 7581.00 | 2026-09-16T18:53:00+00:00 |
| 2026-09-16T20:00:10.375827+00:00 | prior_extremes/minute | below | 7576.75 | 2026-09-16T18:54:00+00:00 |
| 2026-09-16T20:00:10.375827+00:00 | prior_extremes/beyond | below | 7576.75 | 2026-09-16T18:54:00+00:00 |
| 2026-10-01T05:00:00.347911+00:00 | session/minute | above | 7744.00 | 2026-10-01T03:51:00+00:00 |
| 2026-10-01T05:00:00.347911+00:00 | session/beyond | above | 7744.00 | 2026-10-01T03:51:00+00:00 |

### signals within 30 minutes either side, of 133 read

| wait | signal | t1 |
| --- | --- | --- |

## NQ

cross-check: zero mismatches for every kind and rule

16 WAITs

| wait | contract | replayed | session/minute | session/beyond | prior_va/minute | prior_va/beyond | prior_extremes/minute | prior_extremes/beyond |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-09-09T11:00:00.227789+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-09T12:00:00.828983+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-11T07:00:00.418213+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 0 | 0 |
| 2026-09-11T08:00:00.822379+00:00 | NQU6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |
| 2026-09-11T10:00:00.704168+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 0 | 0 |
| 2026-09-14T08:00:00.336901+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-14T09:00:00.423904+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-14T10:00:00.476534+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-14T11:00:00.324809+00:00 | NQU6 | yes | 1 | 1 | 1 | 1 | 1 | 1 |
| 2026-09-15T05:00:09.946581+00:00 | NQU6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |
| 2026-09-16T04:00:07.399732+00:00 | NQU6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |
| 2026-09-18T04:00:17.359651+00:00 | NQU6 | no | n/a | n/a | n/a | n/a | n/a | n/a |
| 2026-09-18T05:00:23.899532+00:00 | NQU6 | no | n/a | n/a | n/a | n/a | n/a | n/a |
| 2026-09-23T12:00:00.689600+00:00 | NQZ6 | yes | 1 | 1 | 0 | 0 | 0 | 0 |
| 2026-10-02T09:00:02.796612+00:00 | NQZ6 | yes | 1 | 1 | 1 | 1 | 0 | 0 |
| 2026-10-02T14:00:05.809813+00:00 | NQZ6 | yes | 0 | 0 | 1 | 1 | 1 | 1 |

### acceptances standing at a WAIT

| wait | arm | side | edge | accepted at |
| --- | --- | --- | --- | --- |
| 2026-09-09T11:00:00.227789+00:00 | session/minute | below | 29550.00 | 2026-09-09T09:17:00+00:00 |
| 2026-09-09T11:00:00.227789+00:00 | session/beyond | below | 29550.00 | 2026-09-09T09:19:00+00:00 |
| 2026-09-09T11:00:00.227789+00:00 | prior_va/minute | below | 29505.00 | 2026-09-09T09:34:00+00:00 |
| 2026-09-09T11:00:00.227789+00:00 | prior_va/beyond | below | 29505.00 | 2026-09-09T09:34:00+00:00 |
| 2026-09-09T11:00:00.227789+00:00 | prior_extremes/minute | below | 29424.75 | 2026-09-09T10:40:00+00:00 |
| 2026-09-09T11:00:00.227789+00:00 | prior_extremes/beyond | below | 29424.75 | 2026-09-09T10:40:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | session/minute | below | 29550.00 | 2026-09-09T09:17:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | session/beyond | below | 29550.00 | 2026-09-09T09:19:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | prior_va/minute | below | 29505.00 | 2026-09-09T09:34:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | prior_va/beyond | below | 29505.00 | 2026-09-09T09:34:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | prior_extremes/minute | below | 29424.75 | 2026-09-09T11:53:00+00:00 |
| 2026-09-09T12:00:00.828983+00:00 | prior_extremes/beyond | below | 29424.75 | 2026-09-09T11:53:00+00:00 |
| 2026-09-11T07:00:00.418213+00:00 | session/minute | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T07:00:00.418213+00:00 | session/beyond | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T07:00:00.418213+00:00 | prior_va/minute | above | 29250.00 | 2026-09-11T06:59:00+00:00 |
| 2026-09-11T07:00:00.418213+00:00 | prior_va/beyond | above | 29250.00 | 2026-09-11T06:59:00+00:00 |
| 2026-09-11T08:00:00.822379+00:00 | session/minute | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T08:00:00.822379+00:00 | session/beyond | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T10:00:00.704168+00:00 | session/minute | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T10:00:00.704168+00:00 | session/beyond | above | 29150.00 | 2026-09-11T05:34:00+00:00 |
| 2026-09-11T10:00:00.704168+00:00 | prior_va/minute | above | 29250.00 | 2026-09-11T08:17:00+00:00 |
| 2026-09-11T10:00:00.704168+00:00 | prior_va/beyond | above | 29250.00 | 2026-09-11T08:17:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | session/minute | below | 29005.00 | 2026-09-14T06:50:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | session/beyond | below | 29005.00 | 2026-09-14T06:51:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | prior_va/minute | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | prior_va/beyond | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | prior_extremes/minute | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T08:00:00.336901+00:00 | prior_extremes/beyond | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | session/minute | below | 29005.00 | 2026-09-14T06:50:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | session/beyond | below | 29005.00 | 2026-09-14T06:51:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | prior_va/minute | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | prior_va/beyond | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | prior_extremes/minute | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T09:00:00.423904+00:00 | prior_extremes/beyond | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | session/minute | below | 29005.00 | 2026-09-14T06:50:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | session/beyond | below | 29005.00 | 2026-09-14T06:51:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | prior_va/minute | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | prior_va/beyond | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | prior_extremes/minute | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T10:00:00.476534+00:00 | prior_extremes/beyond | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | session/minute | below | 29005.00 | 2026-09-14T06:50:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | session/beyond | below | 29005.00 | 2026-09-14T06:51:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | prior_va/minute | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | prior_va/beyond | below | 29365.00 | 2026-09-13T22:01:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | prior_extremes/minute | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-14T11:00:00.324809+00:00 | prior_extremes/beyond | below | 29040.50 | 2026-09-14T03:12:00+00:00 |
| 2026-09-15T05:00:09.946581+00:00 | session/minute | below | 29155.00 | 2026-09-15T04:09:00+00:00 |
| 2026-09-15T05:00:09.946581+00:00 | session/beyond | below | 29155.00 | 2026-09-15T04:09:00+00:00 |
| 2026-09-16T04:00:07.399732+00:00 | session/minute | above | 28990.00 | 2026-09-16T03:17:00+00:00 |
| 2026-09-16T04:00:07.399732+00:00 | session/beyond | above | 28990.00 | 2026-09-16T03:17:00+00:00 |
| 2026-09-23T12:00:00.689600+00:00 | session/minute | below | 31015.00 | 2026-09-23T11:03:00+00:00 |
| 2026-09-23T12:00:00.689600+00:00 | session/beyond | below | 31015.00 | 2026-09-23T11:03:00+00:00 |
| 2026-10-02T09:00:02.796612+00:00 | session/minute | above | 30900.00 | 2026-10-02T07:36:00+00:00 |
| 2026-10-02T09:00:02.796612+00:00 | session/beyond | above | 30900.00 | 2026-10-02T07:37:00+00:00 |
| 2026-10-02T09:00:02.796612+00:00 | prior_va/minute | above | 30880.00 | 2026-10-02T07:30:00+00:00 |
| 2026-10-02T09:00:02.796612+00:00 | prior_va/beyond | above | 30880.00 | 2026-10-02T07:31:00+00:00 |
| 2026-10-02T14:00:05.809813+00:00 | prior_va/minute | above | 30880.00 | 2026-10-02T07:30:00+00:00 |
| 2026-10-02T14:00:05.809813+00:00 | prior_va/beyond | above | 30880.00 | 2026-10-02T07:31:00+00:00 |
| 2026-10-02T14:00:05.809813+00:00 | prior_extremes/minute | above | 31151.50 | 2026-10-02T13:58:00+00:00 |
| 2026-10-02T14:00:05.809813+00:00 | prior_extremes/beyond | above | 31151.50 | 2026-10-02T13:58:00+00:00 |

### signals within 30 minutes either side, of 130 read

| wait | signal | t1 |
| --- | --- | --- |

