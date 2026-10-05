# Holdout

- run at: 2026-10-05T07:23:04.253355+00:00
- commit: 0fb09101b4d4bbc5b12d7560e8b7a7841857e8a8
- window: 2026-09-16T21:00:00+00:00 to 2026-10-04T21:00:00+00:00, the end exclusive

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

fit.json commit: 720ecceee99a4f73f88e2605c91d774326817506

Scored on CME days from 2026-09-18, replayed from the session before it so the first day has its priors.

## GC

cross-check: zero mismatches for every kind and rule

### session: beyond verdict fail

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/5 closes/138 | fitted | 63/109 = 0.578 | 132/213 = 0.620 | -0.042 | 0.513 | 0 | fail | n/a |
| beyond | beyond/absolute/5 closes/138 | fitted | 63/108 = 0.583 | 132/214 = 0.617 | -0.033 | 0.513 | 0 | fail | n/a |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | -0.042 | -0.079 and -0.044 | beats both |
| minute: share vs absolute | -0.036 | -0.042 | share wins |
| beyond: fitted absolute vs minute and beyond at 2/150 | -0.033 | -0.079 and -0.044 | beats both |
| beyond: share vs absolute | -0.042 | -0.033 | absolute wins |
| minute: fitted vs beyond at 2/150 | -0.042 | -0.044 | minute wins |
| minute: fitted vs beyond: fitted | -0.042 | -0.033 | beyond wins |
| minute at 2/150 vs beyond at 2/150 | -0.079 | -0.044 | beyond wins |

### prior_va: beyond verdict fail

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/8 closes/276 | fitted | 26/54 = 0.481 | 55/106 = 0.519 | -0.037 | 0.501 | 0 | fail | 36/70 = 0.514 |
| beyond | beyond/absolute/8 closes/552 | fitted | 24/49 = 0.490 | 56/110 = 0.509 | -0.019 | 0.511 | 0 | fail | 35/68 = 0.515 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | -0.037 | 0.128 and 0.106 | does not beat both |
| minute: share vs absolute | -0.053 | -0.037 | absolute wins |
| beyond: fitted absolute vs minute and beyond at 2/150 | -0.019 | 0.128 and 0.106 | does not beat both |
| beyond: share vs absolute | -0.053 | -0.019 | absolute wins |
| minute: fitted vs beyond at 2/150 | -0.037 | 0.106 | beyond wins |
| minute: fitted vs beyond: fitted | -0.037 | -0.019 | beyond wins |
| minute at 2/150 vs beyond at 2/150 | 0.128 | 0.106 | minute wins |

### prior_extremes: beyond verdict fail, read at 2/150 with no fitted cell

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/2 closes/150 | 2/150, no fitted cell | 36/68 = 0.529 | 13/25 = 0.520 | 0.009 | 0.506 | 0 | pass | 26/46 = 0.565 |
| beyond | beyond/absolute/2 closes/150 | 2/150, no fitted cell | 32/65 = 0.492 | 14/27 = 0.519 | -0.026 | 0.508 | 0 | fail | 26/45 = 0.578 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | n/a | 0.009 and -0.026 | no fitted cell |
| minute: share vs absolute | n/a | 0.009 | no fitted share cell |
| beyond: fitted absolute vs minute and beyond at 2/150 | n/a | 0.009 and -0.026 | no fitted cell |
| beyond: share vs absolute | n/a | -0.026 | no fitted share cell |
| minute: fitted vs beyond at 2/150 | 0.009 | -0.026 | minute wins |
| minute: fitted vs beyond: fitted | 0.009 | -0.026 | minute wins |
| minute at 2/150 vs beyond at 2/150 | 0.009 | -0.026 | minute wins |

## ES

cross-check: zero mismatches for every kind and rule

### session: beyond verdict fail

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/1 closes/1696 | fitted | 109/175 = 0.623 | 79/131 = 0.603 | 0.020 | 0.503 | 0 | pass | n/a |
| beyond | beyond/absolute/6 closes/1696 | fitted | 42/85 = 0.494 | 135/220 = 0.614 | -0.120 | 0.512 | 0 | fail | n/a |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | 0.020 | -0.055 and -0.063 | beats both |
| minute: share vs absolute | -0.085 | 0.020 | absolute wins |
| beyond: fitted absolute vs minute and beyond at 2/150 | -0.120 | -0.055 and -0.063 | does not beat both |
| beyond: share vs absolute | -0.085 | -0.120 | share wins |
| minute: fitted vs beyond at 2/150 | 0.020 | -0.063 | minute wins |
| minute: fitted vs beyond: fitted | 0.020 | -0.120 | minute wins |
| minute at 2/150 vs beyond at 2/150 | -0.055 | -0.063 | minute wins |

### prior_va: beyond verdict pass, read at 2/150 with no fitted cell

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/2 closes/150 | 2/150, no fitted cell | 41/71 = 0.577 | 15/27 = 0.556 | 0.022 | 0.502 | 0 | pass | 19/43 = 0.442 |
| beyond | beyond/absolute/2 closes/150 | 2/150, no fitted cell | 41/71 = 0.577 | 16/28 = 0.571 | 0.006 | 0.507 | 0 | pass | 19/42 = 0.452 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | n/a | 0.022 and 0.006 | no fitted cell |
| minute: share vs absolute | n/a | 0.022 | no fitted share cell |
| beyond: fitted absolute vs minute and beyond at 2/150 | n/a | 0.022 and 0.006 | no fitted cell |
| beyond: share vs absolute | n/a | 0.006 | no fitted share cell |
| minute: fitted vs beyond at 2/150 | 0.022 | 0.006 | minute wins |
| minute: fitted vs beyond: fitted | 0.022 | 0.006 | minute wins |
| minute at 2/150 vs beyond at 2/150 | 0.022 | 0.006 | minute wins |

### prior_extremes: beyond verdict pass, read at 2/150 with no fitted cell

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/2 closes/150 | 2/150, no fitted cell | 32/51 = 0.627 | 13/21 = 0.619 | 0.008 | 0.461 | 0 | pass | 18/30 = 0.600 |
| beyond | beyond/absolute/2 closes/150 | 2/150, no fitted cell | 32/51 = 0.627 | 13/21 = 0.619 | 0.008 | 0.461 | 0 | pass | 18/29 = 0.621 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | n/a | 0.008 and 0.008 | no fitted cell |
| minute: share vs absolute | n/a | 0.008 | no fitted share cell |
| beyond: fitted absolute vs minute and beyond at 2/150 | n/a | 0.008 and 0.008 | no fitted cell |
| beyond: share vs absolute | n/a | 0.008 | no fitted share cell |
| minute: fitted vs beyond at 2/150 | 0.008 | 0.008 | tie |
| minute: fitted vs beyond: fitted | 0.008 | 0.008 | tie |
| minute at 2/150 vs beyond at 2/150 | 0.008 | 0.008 | tie |

## NQ

cross-check: zero mismatches for every kind and rule

### session: beyond verdict fail

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/10 closes/1040 | fitted | 44/80 = 0.550 | 160/255 = 0.627 | -0.077 | 0.509 | 0 | fail | n/a |
| beyond | beyond/absolute/10 closes/1040 | fitted | 42/76 = 0.553 | 162/259 = 0.625 | -0.073 | 0.507 | 0 | fail | n/a |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | -0.077 | 0.025 and -0.013 | does not beat both |
| minute: share vs absolute | -0.042 | -0.077 | share wins |
| beyond: fitted absolute vs minute and beyond at 2/150 | -0.073 | 0.025 and -0.013 | does not beat both |
| beyond: share vs absolute | -0.062 | -0.073 | share wins |
| minute: fitted vs beyond at 2/150 | -0.077 | -0.013 | beyond wins |
| minute: fitted vs beyond: fitted | -0.077 | -0.073 | beyond wins |
| minute at 2/150 vs beyond at 2/150 | 0.025 | -0.013 | minute wins |

NQ sensitivity at 20.5 instead of 20.0: accepted 43/75 = 0.573, rejected 162/259 = 0.625, verdict fail, base 0.507 over 0 events

### prior_va: beyond verdict pass

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/6 closes/520 | fitted | 21/36 = 0.583 | 35/63 = 0.556 | 0.028 | 0.519 | 0 | pass | 26/47 = 0.553 |
| beyond | beyond/absolute/6 closes/520 | fitted | 20/35 = 0.571 | 35/63 = 0.556 | 0.016 | 0.517 | 0 | pass | 25/43 = 0.581 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | 0.028 | 0.060 and 0.033 | does not beat both |
| minute: share vs absolute | 0.014 | 0.028 | absolute wins |
| beyond: fitted absolute vs minute and beyond at 2/150 | 0.016 | 0.060 and 0.033 | does not beat both |
| beyond: share vs absolute | 0.014 | 0.016 | absolute wins |
| minute: fitted vs beyond at 2/150 | 0.028 | 0.033 | beyond wins |
| minute: fitted vs beyond: fitted | 0.028 | 0.016 | minute wins |
| minute at 2/150 vs beyond at 2/150 | 0.060 | 0.033 | minute wins |

NQ sensitivity at 20.5 instead of 20.0: accepted 21/36 = 0.583, rejected 35/62 = 0.565, verdict pass, base 0.517 over 0 events

### prior_extremes: beyond verdict insufficient, read at 2/150 with no fitted cell

| rule | cell | cell source | accepted | rejected | spread | base rate | events the base left out | product verdict | reclaims at 2/150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minute | minute/absolute/2 closes/150 | 2/150, no fitted cell | 16/34 = 0.471 | 5/6 = 0.833 | -0.363 | 0.492 | 0 | insufficient | 17/25 = 0.680 |
| beyond | beyond/absolute/2 closes/150 | 2/150, no fitted cell | 16/33 = 0.485 | 5/7 = 0.714 | -0.229 | 0.486 | 0 | insufficient | 16/24 = 0.667 |

I15's replacement tests, report-only:

| comparison | spread | against | outcome |
| --- | --- | --- | --- |
| minute: fitted absolute vs minute and beyond at 2/150 | n/a | -0.363 and -0.229 | no fitted cell |
| minute: share vs absolute | n/a | -0.363 | no fitted share cell |
| beyond: fitted absolute vs minute and beyond at 2/150 | n/a | -0.363 and -0.229 | no fitted cell |
| beyond: share vs absolute | n/a | -0.229 | no fitted share cell |
| minute: fitted vs beyond at 2/150 | -0.363 | -0.229 | beyond wins |
| minute: fitted vs beyond: fitted | -0.363 | -0.229 | beyond wins |
| minute at 2/150 vs beyond at 2/150 | -0.363 | -0.229 | beyond wins |

NQ sensitivity at 20.5 instead of 20.0: accepted 15/33 = 0.455, rejected 5/7 = 0.714, verdict insufficient, base 0.486 over 0 events

## Kind verdicts

| kind | GC | ES | NQ | kind verdict | kind verdict, unfitted read as insufficient |
| --- | --- | --- | --- | --- | --- |
| session | fail | fail | fail | fail | fail |
| prior_va | fail | pass (2/150) | pass | fail | fail |
| prior_extremes | fail (2/150) | pass (2/150) | insufficient (2/150) | fail | insufficient |

A verdict marked (2/150) was read at the live gates, 2 closes and 150 contracts, because the fit chose no cell for that kind under the `beyond` rule. Decision I15 names no verdict for that case. The first kind verdict counts such a product as read. The second counts it as insufficient.

