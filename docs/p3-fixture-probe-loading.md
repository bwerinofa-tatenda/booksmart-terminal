# P3 fixture probe: LOADING and LEVEL_RESOLUTION

Captured 2026-08-25 against the production TimescaleDB (`public` schema, `docker compose exec
timescaledb psql`). Scope: extract replay-fixture tape for two not-yet-built episode detectors,
LOADING and LEVEL_RESOLUTION, following the shape of `scripts/extract_stop_run_fixture.py` /
`tests/fixtures/stop_run_reclaim_tape.json` (P2.3). This document is the probe record; the
fixtures are `tests/fixtures/loading_tape.json` and `tests/fixtures/level_resolution_tape.json`,
built by `scripts/extract_loading_fixture.py` and `scripts/extract_level_resolution_fixture.py`.

All timestamps are UTC. GC tick size is 0.10 (`ProductSpec`, `products/gc.py`); a level's band is
its own `zone_width_ticks * 0.10 / 2` (every level touched below carries `zone_width_ticks = 20`,
so every band is +/-1.0 point).

## 1. Schema

Column lists via `information_schema.columns`, `table_schema = 'public'`.

**`trades`**: `ts` (timestamptz), `instrument` (text), `price` (double precision), `volume`
(integer), `side` (smallint, 1=BUY/2=SELL per `feeds/nats_feed.py`), `aggressor_raw` (smallint),
`trade_id` (text), `source` (text - `'live'` or `'backfill_vp'`).

**`svi_metrics`**: `timestamp`, `instrument`, `bucket_volume`, `buckets_completed`,
`bucket_duration_seconds`, `signed_imbalance`, `signed_pressure_short`, `signed_pressure_long`,
`signed_pressure_ema`, `cum_signed_volume`, `persistence_lag1`, `persistence_lag_k` (jsonb),
`run_length`, `sign_flip_rate`, `imbalance_dispersion`, `lead_corr_k`, `pressure_price_divergence`
(boolean), `flow_regime`, `snr`, `instant_regime`, `regime_age_seconds`, `composition_buy_pct`.

**`liquidity_key_levels`**: `id`, `timestamp`, `instrument`, `price_zone`, `zone_width_ticks`,
`avg_volume`, `max_volume`, `role`, `event_type`, `persistence_pct`, `distance_ticks`, `score`,
`trend`, `created_at`, `bucket_start`, `bucket_end`, `signal_horizon`, `window_seconds`,
`sample_count`, `snapshot_ts`.

**`absorption_events`**: `id`, `instrument`, `timestamp`, `price_level`, `volume`, `side`,
`time_window_ms`, `aggressor_trades`, `first_trade_time`, `last_trade_time`, `detection_method`,
`threshold_used`, `price_impact`, `created_at`, `volume_delta_ratio`, `signal_horizon`,
`window_seconds`, `sample_count`, `age_seconds`, `window_fill_pct`,
`measurement_windows_minutes` (jsonb), `outcome`, `displacement_ticks`, `refill_ratio`,
`one_sided` (boolean), `confirmation_window_s`, `aggressor_side`, `absorbing_side`,
`peak_displacement_ticks`, `prior_fizzles_at_level`.

**`sweep_events`**: `id`, `instrument`, `timestamp`, `price_level`, `volume`, `side`,
`time_window_ms`, `aggressor_trades`, `first_trade_time`, `last_trade_time`, `detection_method`,
`price_impact`, `volume_delta_ratio`, `displacement_ticks`, `outcome`, `one_sided` (boolean),
`confirmation_window_s`, `threshold_used`, `created_at`.

**`liquidity_dynamics`**: `id`, `timestamp`, `instrument`, `event_type`, `price_level`, `side`,
`volume_delta`, `volume_before`, `volume_after`, `at_key_level` (boolean), `created_at`,
`order_count`, `stacking_count`, `pulling_count`, `dominant`, `implication`, `bucket_start`,
`bucket_end`, `mbo_add_count`, `mbo_delete_count`, `mbo_modify_count`, `size_bucket`,
`signal_horizon`, `window_seconds`, `sample_count`, `mid_price`, `trade_count`, `traded_volume`,
`marker_state`, `distance_ticks`, `near_max_ticks`.

Everything the task's own spec asked for has a column: `trades.side`/`.volume`/`.price`/`.ts`,
`svi_metrics.instant_regime`/`.flow_regime`, `absorption_events.outcome`/`.absorbing_side`,
`sweep_events.outcome`/`.one_sided`/`.displacement_ticks`, `liquidity_key_levels.zone_width_ticks`,
`liquidity_dynamics.marker_state`/`.side`. No described fact was missing a column.

## 2. The `source` bug, found and fixed before any candidate was locked in

The first pass dumped every GCZ6 trade with `volume >= 20` over 14 days with no `source` filter:
2,115 rows. `source` splits `live|390` vs `backfill_vp|1,725` - 82% of that dump was synthetic
volume-profile reconstruction, not tape. The tell was the `trade_id` shape: real ticks are
`{instrument}:{unix_epoch}:{seq}` (for example `GCZ6:1787600533:411770`); the synthetic rows are
`vp:{epoch}:{price}:{side}` and multiple "large prints" shared one `vp:...` id at the identical
to-the-second timestamp. The single-burst candidate first picked for L2 was entirely synthetic.
Every query below, and every episode in both fixtures, filters `trades.source = 'live'`.
Re-filtered, the 14-day GCZ6 large-print count is 392 rows (documented as ~390 pre-compaction;
the gap is a few more rows accruing between measurements).

## 3. LOADING candidates (Task 1, L1-L4)

Method: chain-cluster same-side `volume >= 20` GCZ6 live trades (cluster = consecutive same-side
prints within 120s and 1.0pt of each other), then classify each cluster by what follows within 60
minutes. 392 live large prints over 14 days -> 46 clusters (12 L1, 27 L2, 7 L3).

GCZ6's `svi_metrics` has a genuine 35-hour gap, 2026-08-19T01:15Z to 2026-08-20T12:00Z (checked by
hourly row count - zero rows in that span). Several otherwise-strong clusters fall inside it; they
are excluded from the ranked lists below because "regime at window start" would be up to 34 hours
stale, and are not carried into either fixture.

### L1 - two-burst (>=1 same-side follower cluster within 60 min, no opposite-side cluster first)

Ranked by total volume (anchor + same-side followers in the 60-minute window), top candidates:

| Anchor start | Side | Prints | Vol | Price | Followers | Next follower | Combined vol | Regime (instant/flow) |
|---|---|---|---|---|---|---|---|---|
| 2026-08-24T20:11:58.631610 | SELL | 2 | 548 | 4709.5 | 4 | 20:11:58.651623 | 1036 | NEUTRAL/NEUTRAL |
| **2026-08-24T19:42:13.533086** | **SELL** | 2 | 44 | 4705.8 | 4 | 19:48:35.962515 | **1006** | **NEUTRAL/DRIFT_SHORT** |
| 2026-08-24T19:48:35.962515 | SELL | 2 | 46 | 4709.2 | 3 | 20:11:58.631610 | 962 | NEUTRAL/NEUTRAL |
| 2026-08-24T20:11:58.651623 | SELL | 2 | 40 | 4708.0 | 3 | 20:19:42.201240 | 488 | NEUTRAL/NEUTRAL |
| 2026-08-24T20:19:42.201240 | SELL | 2 | 328 | 4708.1 | 2 | 20:50:19.696017 | 448 | NEUTRAL/NEUTRAL |
| 2026-08-24T15:48:23.068124 | SELL | 2 | 139 | 4711.1 | 2 | 15:50:13.043455 | 325 | DRIFT_SHORT/DRIFT_SHORT |
| 2026-08-21T13:44:02.292845 | BUY | 2 | 91 | 4644.0-4645.0 | 1 | 13:48:20.633537 | 230 | CHOPPY/CHOPPY |
| 2026-08-25T01:14:35.483218 | SELL | 4 | 140 | 4734.0 | 1 | 01:21:02.219509 | 219 | NEUTRAL/NEUTRAL |
| 2026-08-14T00:26:20.357571 | SELL | 2 | 97 | 4400.1 | 1 | 00:48:55.192200 | 195 | NEUTRAL/DRIFT_SHORT |
| 2026-08-24T15:50:13.043455 | SELL | 3 | 145 | 4709.2-4709.9 | 1 | 16:04:10.578205 | 186 | DRIFT_SHORT/DRIFT_SHORT |
| 2026-08-14T12:24:11.996978 | SELL | 2 | 61 | 4436.0 | 1 | 12:31:25.419087 | 130 | CHOPPY/DRIFT_LONG |
| 2026-08-24T20:50:19.696017 | SELL | 2 | 60 | 4706.5 | 1 | 20:55:06.867421 | 120 | NEUTRAL/NEUTRAL |

**Chosen: episode 1, the 19:42:13.533086 anchor**, not the top-ranked 20:11:58 one. The 20:11:58
cluster and its followers sit inside the same hour as (and 30 minutes after) the 19:42 campaign,
so taking the top-ranked one would double-count the same afternoon's selling as two "independent"
LOADING episodes; 19:42 is the cleaner, earlier, self-contained campaign and the fresher regime
read (DRIFT_SHORT vs. the 20:11 anchor's flat NEUTRAL/NEUTRAL).

### L2 - single burst then quiet (no follower, same or opposite side, within 60 min)

| Start | Side | Prints | Vol | Price | Regime (instant/flow) |
|---|---|---|---|---|---|
| **2026-08-21T12:32:49.196584** | **BUY** | 4 | **358** | 4634.0 | **CHOPPY/CHOPPY** |
| 2026-08-24T08:29:41.305669 | BUY | 2 | 178 | 4687.0 | DRIFT_SHORT/NEUTRAL |
| 2026-08-11T14:55:03.830497 | BUY | 2 | 158 | 4456.1-4457.0 | NEUTRAL/DRIFT_SHORT |
| 2026-08-21T13:48:20.633537 | BUY | 2 | 139 | 4649.0-4650.0 | DRIFT_LONG/CHOPPY |
| 2026-08-18T14:01:16.133257 | SELL | 2 | 134 | 4454.5 | CHOPPY/NEUTRAL |
| 2026-08-21T09:08:52.117188 | SELL | 2 | 126 | 4650.0 | DRIFT_LONG/DRIFT_LONG |
| 2026-08-24T17:08:52.116908 | SELL | 3 | 119 | 4710.7-4710.8 | NEUTRAL/NEUTRAL |
| 2026-08-13T16:10:32.767284 | BUY | 2 | 106 | 4413.5-4413.8 | NEUTRAL/NEUTRAL |
| 2026-08-20T14:03:17.411407 | SELL | 3 | 100 | 4541.1 | DRIFT_SHORT/DRIFT_SHORT |
| 2026-08-13T14:02:49.713927 | SELL | 2 | 98 | 4431.1 | NEUTRAL/NEUTRAL |

(15 candidates surfaced; showing the top 10 by volume. Full list of 27 available in the probe
transcript, not reproduced here since none past the top 10 approached the chosen episode's
volume.)

`08:29:41.305669` is not double-counted as an independent L2: it is also the L3 flip target below
and correctly belongs to that pair, not to this list, since a same-anchor 07:47:58 SELL cluster
precedes it inside 60 minutes.

**Chosen: episode 2, the 2026-08-21T12:32:49.196584 anchor** - the top-ranked L2 by volume, in
CHOPPY/CHOPPY (the task's preferred regime for L2), and it is the episode whose first pick failed
the `source='live'` check (the original single-burst candidate at 2026-08-20T18:51:00 was 100%
synthetic). This replacement was independently re-verified live via direct `trade_id` lookup.

### L3 - flipped (opposite-side cluster within 60 min of the anchor, before any same-side one)

| Anchor start | Side | Vol | Price | Flip start | Flip side | Flip vol | Flip price | Regime at anchor |
|---|---|---|---|---|---|---|---|---|
| **2026-08-24T08:25:04.085716** | **SELL** | **318** | 4695.0 | 08:29:41.305669 | BUY | 178 | 4687.0 | **NEUTRAL/NEUTRAL** |
| 2026-08-21T08:17:47.096813 | BUY | 182 | 4626.9-4627.3 | 09:08:52.117188 | SELL | 126 | 4650.0 | NEUTRAL/DRIFT_SHORT |
| 2026-08-24T07:47:58.346500 | SELL | 83 | 4689.3-4689.9 | 08:29:41.305669 | BUY | 178 | 4687.0 | NEUTRAL/NEUTRAL |
| 2026-08-21T08:24:05.647599 | BUY | 100 | 4634.9 | 09:08:52.117188 | SELL | 126 | 4650.0 | DRIFT_LONG/DRIFT_LONG |
| 2026-08-18T13:54:49.628613 | BUY | 67 | 4447.0 | 14:01:16.133257 | SELL | 134 | 4454.5 | NEUTRAL/NEUTRAL |
| 2026-08-21T08:27:53.524144 | BUY | 62 | 4637.9 | 09:08:52.117188 | SELL | 126 | 4650.0 | DRIFT_LONG/DRIFT_LONG |
| 2026-08-21T06:34:04.680354 | BUY | 45 | 4618.6-4619.5 | 06:42:29.685242 | SELL | 66 | 4620.0 | DRIFT_LONG/DRIFT_LONG |

**Chosen: episode 3, the 2026-08-24T08:25:04.085716 anchor** - top-ranked by combined volume, in
flat NEUTRAL/NEUTRAL (the task's preferred regime), and cleanly self-contained (the flip target
178@4687.0 is shared with the second- and third-ranked rows above, which are earlier/smaller
sub-clusters of the same SELL campaign rather than independent episodes).

### L4 - passive loading (>=2 HELD absorptions, same instrument/side, <=0.4pt, <=60min)

GC 10-day HELD-absorption count: 19 (confirms the audit's GC HELD=19). None pair: the closest
same-side, <=0.4pt, <=60min match over 30 days is two rows at the identical timestamp
(`2026-08-14T13:41:08.968478`, 4449.9 and 4450.0) - one detection spanning two adjacent price
buckets, not two separate absorptions. **GC yields zero L4 candidates.**

Widened to ES/NQ, 14 days:

| Instrument | 14d HELD rows | Qualifying pairs |
|---|---|---|
| GCZ6 | 19 | 0 |
| ESU6 | 159 | 17 |
| NQU6 | 52 | 2 |

ES pairs (side, first row -> second row, gap):

| First at | Price | Vol | Side | Second at | Price | Vol | Gap |
|---|---|---|---|---|---|---|---|
| 2026-08-13T13:46:27.697378 | 7805.75 | 798 | BUY | 13:50:48.317041 | 7806.0 | 813 | 261s |
| 2026-08-13T19:57:58.556683 | 7820.25 | 801 | BUY | 19:57:58.556683 | 7820.0 | 1224 | 0s |
| 2026-08-14T13:32:58.066581 | 7823.0 | 635 | BUY | 13:34:28.195455 | 7822.75 | 552 | 90s |
| 2026-08-14T19:59:47.589356 | 7803.0 | 776 | SELL | 20:02:27.668032 | 7803.25 | 1149 | 160s |
| 2026-08-14T19:59:47.589356 | 7803.0 | 776 | SELL | 20:03:07.679662 | 7803.0 | 1083 | 200s |
| 2026-08-14T20:01:47.629122 | 7805.5 | 1192 | BUY | 20:01:57.630760 | 7805.75 | 1906 | 10s |
| 2026-08-14T20:02:27.668032 | 7803.25 | 1149 | SELL | 20:03:07.679662 | 7803.0 | 1083 | 40s |
| 2026-08-17T17:25:24.211085 | 7781.0 | 1019 | SELL | 17:25:34.261039 | 7781.25 | 691 | 10s |
| 2026-08-18T19:55:29.532668 | 7716.75 | 844 | SELL | 20:04:40.913146 | 7717.0 | 1756 | 551s |
| 2026-08-18T20:02:50.457039 | 7714.5 | 800 | SELL | 20:03:00.492372 | 7714.75 | 971 | 10s |
| **2026-08-20T18:28:39.581028** | **7674.5** | **515** | **SELL** | **18:54:40.230616** | **7674.25** | **530** | **1561s** |
| 2026-08-20T20:45:44.416500 | 7663.75 | 533 | BUY | 20:46:54.466991 | 7664.0 | 667 | 70s |
| 2026-08-20T20:46:14.435680 | 7664.75 | 652 | SELL | 20:47:44.466279 | 7665.0 | 834 | 90s |
| 2026-08-20T20:47:44.466279 | 7665.0 | 834 | SELL | 20:47:54.468385 | 7665.25 | 549 | 10s |
| 2026-08-21T14:03:13.694111 | 7684.75 | 506 | SELL | 14:03:13.694111 | 7685.0 | 816 | 0s |
| 2026-08-24T15:59:29.846305 | 7678.75 | 664 | SELL | 15:59:39.849445 | 7679.0 | 598 | 10s |
| 2026-08-24T19:10:04.670592 | 7669.0 | 520 | SELL | 19:36:55.985609 | 7668.75 | 532 | 1611s |

NQ pairs: `2026-08-14T20:01:57.581969` SELL 135@30146.75 -> `20:02:17.583289` 104@30147.0 (20s);
`2026-08-24T13:48:39.689990` SELL 156@28992.0 -> `14:23:11.258423` 102@28991.75 (2072s).

**Chosen: episode 4, the ES 2026-08-20T18:28:39.581028 pair** - the widest time-separated pair
that is not a same-timestamp duplicate-detection artifact (0s and 10s pairs are almost certainly
one absorption reported twice at adjacent price buckets, not two independent detections), with
one of the larger combined volumes, and it is the only ES pair confirmed to have zero
`sweep_events` rows in its band during the capture window - nothing in the tape kills the passive
candidate before it is even captured.

## 4. LEVEL_RESOLUTION candidates (Task 1, R1-R3)

`flow_regime` is TRENDING_LONG/SHORT on only 29 of roughly 3,000 GCZ6 `svi_metrics` rows in the
trailing 30 days. Within the last 14 days there are exactly two windows where it holds:
2026-08-21T06:35:07-06:42:29 (TRENDING_LONG) and 2026-08-25T02:06:00-02:56:55, in two sub-bursts
02:06-02:14 and 02:47-02:56 (TRENDING_SHORT). Every >=20-lot GCZ6 live print inside a tracked
level's band (+/-1.0pt) during those windows, with its resolution in the following 15 minutes:

| Print at | Side | Vol | Price | Level | Role (nearest-match) | Resolution within 15 min |
|---|---|---|---|---|---|---|
| 06:34:04.680354 | BUY | 25 | 4619.5 | 4620.0 | resistance | BROKEN sweep 06:34:17 (+5.5t); DEFENDED_LEVEL/ABSORPTION markers; REJECTED absorption |
| 06:35:02.161240 | BUY | 20 | 4618.6 | 4618.0 | support | one marker (ABSORPTION, 06:40:49); no sweep, no second signal |
| 06:35:36.656176 | BUY | 35 | 4621.0 | 4620.0 | support | BROKEN sweep 06:35:39 (+6.0t) |
| **06:42:29.685242** | **SELL** | **21** | **4620.0** | **4620.0** | resistance (nearest); **support (pinned, see below)** | REJECTED absorption 06:42:29.705; DEFENDED_LEVEL 06:42:50; **BROKEN sweep 06:44:55 (-6.0t)** |
| **06:42:29.686495** | **SELL** | **45** | **4620.0** | **4620.0** | resistance (nearest); **support (pinned)** | same as above - **R1 break, chosen episode 1** |
| 06:44:55.249641 | SELL | 64 | 4620.0 | 4620.0 | resistance (nearest) | BROKEN sweep 06:44:55.536 (-6.0t, effectively concurrent) |
| 02:42:10.308518 | SELL | 20 | 4701.6 | 4702.0 | resistance | one marker (PULL_UNFILLED); no sweep, no second signal |
| 02:44:17.724958 | SELL | 156 | 4698.0 | 4698.0 | support | BROKEN sweep 02:44:17.926 (-6.5t) |
| **02:47:40.992354** | **SELL** | **24** | **4690.0** | **4690.0** | support | REJECTED absorption 02:47:43; **one** DEFENDED_LEVEL marker 02:47:54; no sweep - **R2 candidate, chosen episode 3 (see caveat below)** |
| **02:50:20.907468** | **BUY** | **84** | **4692.0** | **4692.0** | support | REJECTED absorption 02:50:21; one DEFENDED_LEVEL marker (02:48:54, before the print - zero qualifying markers strictly after); no sweep - **R3, chosen episode 4** |
| 02:51:29.663796 | BUY | 112 | 4685.2 | 4686.0 | support | REJECTED absorption 02:51:32; one marker (ABSORPTION, 03:00:55, outside 15min) |
| **02:53:00.139679** | **BUY** | **33** | **4680.3** | **4680.0** | support | REJECTED absorptions x2; DEFENDED_LEVEL/ABSORPTION markers; **BROKEN sweeps 03:04:02 (-6.5t, -9.0t)** - **R1 break, chosen episode 2** |
| 02:56:05.657311 | BUY | 197 | 4682.0 | 4682.0 | support | BROKEN sweep 02:56:05.681 (+6.0t, concurrent) |

**Every sweep in both windows resolved BROKEN and every absorption resolved REJECTED - zero
exceptions across all thirteen in-band prints.** This matches the general GC pattern in
`docs/absorption-sweep-audit-2026-08-25.md` (91% one-sided sweeps, 88-vs-19 REJECTED-vs-HELD).

**Role flickers at the exact level under test and must be pinned, not derived by nearest-match.**
`liquidity_key_levels` for price 4620.0 alternates support/resistance repeatedly through
06:34-06:44 as price crosses it (for example support at 06:40:31.396014 persistence 0.0, resistance 4
seconds later at 06:40:35.740811 persistence 0.970). A blind nearest-timestamp lookup for the
06:42:29 print resolves resistance; the already-committed `stop_run_reclaim_tape.json` resolved
this exact level (sweep_id 1714, same instrument/price/timestamp family) as **support** for the
same episode, so `extract_level_resolution_fixture.py` pins `role='support'` explicitly per
episode rather than deriving it. The 4692.0 level (episode 4) flickers the same way in the
02:47:39-02:48:29 span (resistance persistence 0.973/0.000, then support 0.971) and is pinned
support for the same reason - directional consistency with the trend, not the row nearest the
print.

**R2 does not cleanly exist in this data, and the chosen episode 3 does not satisfy the task's own
letter of R2.** The task defines R2 as an opening print followed within 15 minutes by *two*
defensive signals (HELD absorption or a DEFENDED_LEVEL/ABSORPTION marker). The best candidate,
02:47:40.992354 SELL 24@4690.0, has exactly **one** qualifying signal in that window (the
DEFENDED_LEVEL marker at 02:47:54) - its absorption at 02:47:43 is REJECTED, which does not count
as a defensive signal by the task's own definition, and it argues the other way. No other in-band
print in either trending window comes closer to a hold: everything else resolves BROKEN inside 15
minutes or has zero qualifying signals. Episode 3 is included in the fixture as the best-available
hold-shaped candidate, with every fact (including the ones past 15 minutes, for context only)
carried in the JSON; whether it counts as a genuine R2 is a call for the operator, not made here.
The script's docstring originally overstated this as "two DEFENDED_LEVEL markers, no break" -
corrected in `scripts/extract_level_resolution_fixture.py` as part of writing this report, since a
strict 15-minute re-check found only one.

**R3 (neither) is real and clean.** 02:50:20.907468 BUY 84@4692.0 has one REJECTED absorption and
no marker strictly after the print inside the window (the one DEFENDED_LEVEL at 02:48:54 predates
the opening print by 86 seconds), and no sweep. This is genuinely "opening print, no break, no
qualifying defensive signal" - the cleanest of the three non-R1 outcomes.

## 5. Fixture row counts

`tests/fixtures/loading_tape.json` (4 episodes, both scripts re-run clean via `cmd /c` redirection
to avoid the UTF-8 BOM PowerShell's `>` adds - see section 6):

| Episode | large_prints | absorptions | sweeps |
|---|---|---|---|
| gcz6-loading-l1-two-burst-sell | 14 | 0 | 0 |
| gcz6-loading-l2-single-burst-buy | 16 | 3 | 3 |
| gcz6-loading-l3-flipped-sell | 7 | 1 | 2 |
| esu6-loading-l4-passive-sell | 77 | 2 | 0 |

`tests/fixtures/level_resolution_tape.json` (4 episodes):

| Episode | sweeps | absorptions | markers |
|---|---|---|---|
| gcz6-levelres-r1-break-sell-support | 5 | 3 | 14 |
| gcz6-levelres-r1-break-buy-support | 2 | 2 | 5 |
| gcz6-levelres-r2-hold-sell-support | 0 | 1 | 5 |
| gcz6-levelres-r3-neither-buy-support | 0 | 1 | 2 |

## 6. Surprises and defects found and fixed during the probe

1. **82% of the unfiltered GC large-print dump was synthetic** (`source='backfill_vp'`), and it
   silently invalidated the first L2 candidate before it was locked in. Fixed by filtering
   `source='live'` everywhere; documented in `scripts/extract_loading_fixture.py`'s docstring and
   re-verified per-episode by direct `trade_id` lookup.
2. **GCZ6 `svi_metrics` has a real 35-hour gap**, 2026-08-19T01:15Z-2026-08-20T12:00Z, zero rows.
   Excluded from both ranked shortlists; documented in the docstring.
3. **`liquidity_key_levels.role` flickers at the exact price under test**, so nearest-timestamp
   role resolution is wrong at least twice in this data (4620.0 and 4692.0). Both fixture scripts
   take `role` as an explicit per-episode parameter.
4. **Every `large_prints` entry in the loading fixture appears twice** - not a query bug. Checked
   by direct `trade_id` lookup for two of the pairs (2026-08-24T19:42:13.533086 SELL 22@4705.8 and
   2026-08-24T20:11:58.63161 SELL 274@4709.5): both are two genuinely distinct trade rows with
   different `trade_id`s (`GCZ6:1787600533:411770` / `:418886`, `GCZ6:1787602318:414221` /
   `:421337`) sharing an identical timestamp, price and volume - consistent with a single match
   event reported as two fills. Genuine tape behaviour, left in the fixture as captured.
5. **R2 does not cleanly exist** in either trending window - see section 4. The chosen episode 3
   is the best available candidate, not a clean pass of the task's own definition, and the
   script's docstring was corrected to say so (it previously claimed two defensive markers where
   there is one).
6. **UTF-8 BOM.** PowerShell's `>` redirection (used to run both extract scripts the first time)
   writes a UTF-8-with-BOM file, unlike the existing `stop_run_reclaim_tape.json` (no BOM) and
   unlike what `json.load`/`Path.read_text(encoding="utf-8")` expect - a future test mirroring
   `tests/episodes/test_stop_run_reclaim.py`'s loader would crash on
   `json.decoder.JSONDecodeError: Unexpected UTF-8 BOM`. Both fixtures were regenerated via
   `cmd /c "python ... > file"` instead, which writes no BOM (confirmed by reading the first 4
   bytes of both files: `b'{\r\n '`, matching the existing fixture).

## 7. Reconciliation against `docs/absorption-sweep-audit-2026-08-25.md`

Re-measured over the same 10-day window used in that audit:

| Metric | Audit | This probe | Agree? |
|---|---|---|---|
| GC absorption HELD | 19 | 19 | yes |
| GC absorption REJECTED | 88 | 90 | close (2 rows accrued since the audit ran) |
| ES absorption HELD | 105 | 105 | yes |
| ES absorption REJECTED | 21 | 21 | yes |
| NQ absorption HELD | 31 | 31 | yes |
| NQ absorption REJECTED | 41 | 41 | yes |
| GC sweeps one-sided | 91% (n=159) | 91.25% (n=160) | yes, within 1 new row |
| ES sweeps one-sided | 19% (n=165) | 19.4% (n=165) | yes |
| NQ sweeps one-sided | 63% (n=131) | 62.6% (n=131) | yes |

No disagreement worth flagging. The two-row GC absorption drift is new data between when the
audit ran and when this probe ran, not a methodology difference.

## 8. Unsettled question for the operator

Whether episode 3 (`gcz6-levelres-r2-hold-sell-support`) should be kept as an R2 fixture at all,
given it carries only one defensive signal inside the 15-minute window rather than the two the
task's own definition asks for, plus a REJECTED absorption at the same instant that argues for a
break rather than a hold. The fixture keeps every fact either way (nothing is trimmed to make the
case one way or the other); the call is whether "best available in a data set with no clean R2" is
worth having in the fixture, or whether LEVEL_RESOLUTION's hold path should stay untested until a
cleaner tape sample exists.
