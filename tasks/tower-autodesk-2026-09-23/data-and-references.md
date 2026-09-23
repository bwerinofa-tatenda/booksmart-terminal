# Leg 4: data inventory and existing reference docs

## STATUS

- **STATUS:** in progress
- **LAST UPDATED:** 2026-09-23T13:40:32.8468699Z
- **Base commit:** `cf56b9b4` (line citations are against it unless a command says otherwise)
- **DONE:**
  - Report file created; `from-signal-diagnosis-session.md` read.
  - Catalog query (86 relations) and hypertable census run; results in "Working measurements" below.
  - Exact per-instrument counts and ranges for the regular (non-hypertable) signal, findings, brief,
    level, liquidity, options and episode tables; results below.
  - Per-instrument counts and ranges for every compressed hypertable, from the compressed chunks'
    own metadata (`_ts_meta_count`, `_ts_meta_min_1`, `_ts_meta_max_1`), which reads no raw row.
    Script: scratchpad `compressed_counts.sql`, run via `Get-Content -Raw <file> | docker compose
    --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.
  - Heap-chunk counts, the six caveat probes, outcome census, retention and compression policies,
    roll evidence and signal payload keys (scratchpad `probe_a.sql`, `probe_b.sql`, `probe_c.sql`,
    same route); results under "Continuation measurements" below.
  - Writer greps, caveat code anchors, both retention layers, `probe_d.sql` (D1 to D7), the
    `pg_stat_user_tables` delete counters and the heartbeat control; results under "Writers,
    retention and the weekly prune" below.
- **NEXT:** write Part 1 (full rows for the tables the addendum names, names-only lists by schema,
  the six caveats, raw feeds and depth) from the measurement sections, inserting it above
  "Working measurements"; then Part 2 (glob the reference docs, date each with
  `git log -1 --format=%cI -- <path>`, spot-check claims, grep `tasks/operator-rulings.md` for the
  2026-08-21 `docs/documentation/` ruling).
- **OPEN:** the weekly plain-table prune did not run at Sun 2026-09-20 02:15Z, most likely because
  no product process was up (see "Writers, retention and the weekly prune"). Refuting check after
  Sun 09-27 02:15Z: `select count(*) from booksmart_data.staging_signals` returns 0.

Brief: `tasks/tower-autodesk-2026-09-23/briefs.md`, "Leg 4" plus "Re-dispatch 2" (Common and Leg 4
addendum; the addendum wins). Evidence labels: **measured** (a command I ran, output quoted),
**mechanism** (read from code at a cited line), **observed** (read from a document, not re-run).

## Working measurements (to be folded into Part 1)

All measured 2026-09-23 between about 13:05Z and 13:18Z through the psql route above.

### Catalog, 86 relations

- `booksmart_data` (24): brief_failures, flow_absorption_events, ingest_loss_events, journal_deals,
  journal_positions, journal_symbol_map, level_reactions, market_briefs, news_items, oi_daily,
  options_snapshots, options_strike_data, regime_transitions, signal_attempts, signal_events,
  signals, staging_fusion_panels, staging_market_briefs, staging_mech_directives,
  staging_signal_attempts, staging_signals, staging_specialist_findings, uoa_alerts, user_settings.
- `public` (31): absorption_events, active_contract, alembic_version, bbo_quotes,
  clusterer_checkpoints, daily_bars, data_coverage, delta_metrics, heatmap_columns,
  hedging_pressure, large_trade_alerts, large_trade_followthroughs, ledger_gate_decisions,
  liquidity_dynamics, liquidity_key_levels, liquidity_regimes, mbp_snapshots, minute_bars,
  minute_bars_pre0037, options_trades, pattern_episodes, refill_episodes, session_cvd, svi_alerts,
  svi_metrics, sweep_events, system_metrics, trades, uoa_adv_state, uoa_events,
  volume_profile_snapshots.
- `research` (31, two of them views): bar5, bar5f, bar5g, day_base, day_base_t, dt_anchor,
  dt_sample, esnq, fm_bars (VIEW), forward_paths, front_month, ft_exit, ft_gcm6, ft_ls, ft_sample,
  ladder, ladder_long, ladder_wk, mae, marker_trades, thrust, thrust_tw, va_defs, va_fade,
  va_fade_x, va_ord, va_x (VIEW), value_areas, value_areas_x, wk_ls, wk_ret.

### Compressed hypertables: rows inside compressed chunks, per segment

| hypertable | segment | rows | first | last |
|---|---|---:|---|---|
| trades | ESU6 | 18,342,047 | 07-16 23:09 | 09-08 23:59 |
| trades | GCQ6 | 1,576,807 | 06-12 14:44 | 08-04 01:41 |
| trades | GCZ6 | 2,578,101 | 08-02 22:00 | 09-08 23:59 |
| trades | NQU6 | 10,694,708 | 07-16 23:09 | 09-08 23:59 |
| trades | ESZ6, NQZ6, GCG7, GCJ7, GCM7, GCZ7, GCZ8 | 1 to 130 each | 08-12 | 08-13 |
| minute_bars | ESU6 | 103,726 | 02-12 19:58 | 09-02 23:59 |
| minute_bars | GCM6 | 76,609 | 03-04 21:10 | 06-03 23:24 |
| minute_bars | GCQ6 | 99,149 | 03-04 21:10 | 08-03 22:17 |
| minute_bars | GCZ6 | 31,826 | 08-02 22:00 | 09-02 23:59 |
| minute_bars | NQU6 | 101,860 | 02-13 13:32 | 09-02 23:59 |
| minute_bars_pre0037 | ESU6 / GCM6 / GCQ6 / GCZ6 / NQU6 | 90,811 / 76,609 / 99,149 / 18,773 / 88,944 | 02-12 to 03-04 | 08-20 12:24 (GCM6 06-03) |
| delta_metrics | ESU6 / GCQ6 / GCZ6 / NQU6 | 8,583,057 / 2,670,052 / 5,000,758 / 9,828,329 | 07-19 (GCQ6 06-11, GCZ6 08-03) | 09-16 23:59 (GCQ6 08-03) |
| session_cvd | ESU6 / GCZ6 / NQU6 | 655,717 / 513,745 / 708,025 | 08-20 12:26 | 09-16 23:59 |
| bbo_quotes | ESU6 / GCQ6 / GCZ6 / NQU6 | 149,174,742 / 11,604,919 / 55,987,276 / 266,493,627 | 07-19 (GCQ6 07-08, GCZ6 08-03) | 09-18 (GCQ6 08-04) |
| bbo_quotes | ESZ6, NQZ6, GCG7, GCJ7, GCM7, GCQ7, GCZ7, GCZ8, GCZ9 | 6,303 to 208,919 each | 08-12 | 08-13 |
| heatmap_columns | ESU6 / ESZ6 / GCZ6 / NQU6 / NQZ6 | 447,504 / 222,878 / 670,375 / 447,520 / 222,662 | 09-16 06:00 (Z6 09-20 23:26) | 09-22 23:59 (U6 09-20 23:26) |
| options_trades | ES / GC / NQ / (empty underlying) | 3,381,748 / 687,966 / 517,754 / 6,887 | 07-19 (GC 06-15) | 09-18 20:59 (empty: 07-13) |
| uoa_events | ES / GC / NQ | 91,441 / 15,937 / 21,872 | 07-19 (GC 06-15) | 09-09 |
| large_trade_alerts | ESU6 / GCQ6 / GCZ6 / NQU6 | 7,808 / 577 / 1,155 / 5,001 | 07-20 (GCQ6 06-15) | 09-09 |
| large_trade_followthroughs | ESU6 / GCQ6 / GCZ6 / NQU6 | 119 / 43 / 151 / 142 | 07-20 (GCQ6 06-15) | 09-09 |
| svi_alerts | ESU6 / GCQ6 / GCZ6 / NQU6 | 377 / 197 / 570 / 431 | 07-20 (GCQ6 06-15) | 09-09 |
| svi_metrics | ESU6 / GCZ6 / NQU6 | 3,719 / 6,297 / 3,870 | 08-20 12:26 | 09-16 |
| mbp_snapshots | GCQ6 | 2,045 | 07-08 12:21 | 07-08 13:07 |

Hypertable chunk census (chunks / compressed; heap rows are `reltuples` lower bounds because many
recent chunks were never analyzed): trades 86/73, heap about 7.36M, 2,057 MB; bbo_quotes 62/58,
heap about 31.7M, 8,582 MB; delta_metrics 15/14, heap about 2.69M, 771 MB; system_metrics 14/13,
22,229,018 compressed plus about 3.02M heap, 686 MB; minute_bars 32/29, heap about 56K, 29 MB;
minute_bars_pre0037 28/28, 13 MB; heatmap_columns 30/27, 1,695 MB; options_trades 74/70, 177 MB;
`booksmart_data.options_strike_data` 14/0, about 15.4M rows, 3,267 MB.

### Regular tables, exact per-instrument counts (count(*) grouped, first to last, 2026)

- signals: ESU6 3 (09-01); ESU6:CME 102 (07-20 to 09-16); ESZ6:CME 20 (09-21 to 09-22);
  GCM6:COMEX 77 (04-23 to 05-22); GCQ6:COMEX 174 (05-04 to 07-30); GCZ6 4 (08-28 to 09-01);
  GCZ6:COMEX 117 (08-14 to 09-23); NQU6 5 (08-28 to 09-01); NQU6:CME 114 (07-29 to 09-16);
  NQZ6:CME 14 (09-21 to 09-23). Two families: 92 EP-coded rows (`payload ? 'episode_type'`,
  08-28 to 09-23) and the day-coded mech/AI rows.
- signal_events: ESU6:CME 125 (07-20 to 09-14); ESZ6 16; GCQ6 30 (07-08 to 07-30); GCZ6 173 (08-14
  to 09-23); NQU6 176 (07-29 to 09-14); NQZ6 18.
- signal_attempts: ESU6 5,552 (07-19 to 09-20); ESZ6 357; GCM6 451 (05-18 to 05-26); GCQ6 5,894
  (06-04 to 08-03); GCZ6 4,595 (08-03 to 09-23); NQU6 5,570; NQZ6 357.
- staging_signals: GCQ6 32 and staging_signal_attempts: GCQ6 146, both 06-18 to 06-19 only.
- staging_specialist_findings: NULL instrument 258 (07-19 to 07-24); ESU6 6,168 (07-19 to 09-20);
  ESZ6 402; GCQ6 1,827 (06-29 to 07-30); GCZ6 5,316 (08-04 to 09-23); NQU6 6,204; NQZ6 402.
  Providers: deepseek 832 per key for the six current keys (06-29 to 08-05), retired keys
  buysell_program 94 and flow_analyst 29, openrouter 4 per key; mech 2,573 per key (08-05 to
  09-23). Mech degraded: cumulative_delta 433, large_trades 458, liquidity 562, options 1,085,
  svi 979, volume_profile 2,573 of 2,573. `raw` is JSON null on all 6 x 2,573 mech rows.
- staging_fusion_panels: NULL 38; ESU6 1,026; ESZ6 67; GCQ6 284; GCZ6 885; NQU6 1,029; NQZ6 67.
- staging_mech_directives: ESU6 1,026 (07-19 to 09-20); ESZ6 67; GCQ6 186 (07-20 to 07-30);
  GCZ6 884; NQU6 1,029; NQZ6 67.
- staging_market_briefs: NULL 37; ESU6 1,025; ESZ6 67; GCQ6 276; GCZ6 883; NQU6 1,027; NQZ6 67.
- market_briefs (bare product): ES daily 40, market 1,093, weekly 9 (07-19 to 09-23); GC daily 42,
  market 1,331 (from 06-15), weekly 14; NQ daily 39, market 1,094, weekly 9.
- brief_failures: ES 951, GC 1,754 (06-24 to 09-18), NQ 946; last failure for all three 09-18 12:00.
- absorption_events: ESU6 537 (07-20 to 09-16); ESZ6 28; GCQ6 470 (06-08 to 07-30); GCZ6 593
  (08-04 to 09-23); NQU6 358; NQZ6 40.
- flow_absorption_events: ESU6 56; ESZ6 26; GCQ6 43 (07-08 to 07-28); GCZ6 448; NQU6 115; NQZ6 33.
- sweep_events: ESU6 542 (07-20 to 09-03); ESZ6 1; GCQ6 483; GCZ6 488 (08-04 to 09-22); NQU6 388
  (07-20 to 09-01); NQZ6 2.
- pattern_episodes: ESU6 2,340 (08-25 to 09-18); ESZ6 452; GCZ6 1,384 (08-25 to 09-23); NQU6 955;
  NQZ6 204. By type, n (promoted/invalidated/expired): BREAK_ACCEPT ES 484 (291/192/1), GC 636
  (351/285/0), NQ 491 (279/211/1); FLOW_ABSORPTION ES 56 (13/5/38), GC 261 (30/21/210), NQ 79
  (3/4/72); LEVEL_RESOLUTION ES 25 (6/0/19), GC 3 (1/0/2), NQ 18 (5/0/13); LOADING_AGGRESSIVE ES
  2,143 (1,122/994/27), GC 320 (133/137/50), NQ 506 (247/214/45); LOADING_PASSIVE ES 77 (18/3/56),
  GC 118 (7/2/109), NQ 63 (2/4/57); STOP_RUN_RECLAIM ES 7 (3/2/2), GC 46 (16/16/14), NQ 2 (1/1/0).
- ledger_gate_decisions: ESU6 1,311 (09-02 to 09-18); ESZ6 448; GCZ6 936 (09-01 to 09-23); NQU6
  545; NQZ6 203.
- level_reactions: ESU6 2,251; ESZ6 650; GCQ6 4,425 (06-08 to 07-29); GCZ6 2,018; NQU6 1,629;
  NQZ6 140.
- regime_transitions: ESU6 3,112 (07-20 to 09-18); ESZ6 129; GCQ6 337 (07-20 to 07-30); GCZ6
  4,726; NQU6 2,880; NQZ6 94.
- liquidity_key_levels: ESU6 182,558; ESZ6 14,100; GCQ6 202,098 (06-15 to 08-03); GCZ6 357,939;
  NQU6 283,463; NQZ6 18,911.
- liquidity_dynamics: ESU6 5,980; ESZ6 553; GCQ6 37,776 (06-15 to 08-03); GCZ6 56,699; NQU6
  13,308; NQZ6 1,403.
- liquidity_regimes: ESU6 2,713; ESZ6 152; GCQ6 1,376; GCZ6 2,593; NQU6 4,410; NQZ6 273.
- refill_episodes: ESU6 57,992 (08-23 to 09-18); ESZ6 8,136; GCZ6 5,172 (from 08-24); NQU6 30,646;
  NQZ6 7,449.
- hedging_pressure (`symbol`): ES 2,151 (07-20 to 09-23); GC 2,268 (06-15 to 09-23); NQ 477 (07-20
  to 09-22).
- volume_profile_snapshots (one row per date per contract): ESU6 43 (07-20 to 09-18); ESZ6 2;
  GCQ6 26 (06-05 to 08-03); GCZ6 34 (08-04 to 09-22); NQU6 42; NQZ6 2.
- options_snapshots (`symbol`/`provider`): ES/cboe 2,185 (07-20 to 09-23); GC/nats 2,492 (06-04 to
  09-23); NQ/cboe 477 (07-20 to 09-22).
- oi_daily: ES 166,026 (07-21 to 09-22); GC 17,115 (07-08 to 09-21); NQ 58,725.
- uoa_alerts (`underlying`, by signal_type): ES BLOCK_TRADE 4,454, SHORT_DATED_OTM 37,833,
  VOLUME_SPIKE 19,951; GC 3,835 / 5,684 / 573 (from 07-08); NQ 603 / 4,011 / 5,574.
- uoa_adv_state keys on the options ROOT: CME ES/NQ roots (E1A to E5D, EW1 to EWU, ESU, NQU, QN1
  to QN4) and GC roots (G1M to G5W, OG1 to OG5, OGQ, OGV).

### Continuation measurements (2026-09-23, about 13:18Z to 13:23Z)

Scripts in the session scratchpad: `probe_a.sql` (A1 to A8), `probe_b.sql` (B1 to B5),
`probe_c.sql` (C1 to C9), each piped on stdin through the psql route.

- **Heap chunks (`reltuples`, lower bounds):** trades daily heap chunks 09-09 810,945; 09-10
  818,720; 09-11 911,642; 09-13 34,653; 09-14 613,559; 09-15 356,770; 09-16 343,364; 09-17 252,850;
  09-18 189,914; 09-20 11,753; 09-21 1,414,046; 09-22 1,366,354; 09-23 236,319 (no Saturday
  chunk). minute_bars weekly heap 16,892 / 20,517 / 18,982 (weeks from 09-03, 09-10, 09-17);
  delta_metrics heap 2,685,692 (09-17 on); system_metrics heap 3,018,475; session_cvd 382,949;
  bbo_quotes 09-21 12.3M, 09-22 15.4M; options_trades 94K (09-21), 71K (09-22); uoa_events 15,558
  + 10,182; large_trade_alerts 1,493 + 1,531; svi_alerts 201 + 235; svi_metrics 2,704.
- **A1 `minute_bars.source`, heap chunks from 09-03** (rows / written within 3 min of the bar):
  ESU6 history 14,336 / 12,773 (09-03 to 09-18 13:29); ESZ6 history 4,721 / 3,224 (09-17 23:26 to
  09-23 09:48); ESZ6 live 210 / 210 (09-23 09:49 to 13:18); GCZ6 history 18,675 / 17,113; GCZ6 live
  210 / 210; NQU6 history 14,190 / 12,562; NQU6 live 1 / 0 (09-07 06:29); NQZ6 history 4,720 /
  3,223; NQZ6 live 210 / 210. Bars written in real time read `history`; `live` starts at the
  09-23 09:48 recreate.
- **A2 `data_coverage`:** sources `live` for trade, bbo, mbp and options_trade; `backfill` for
  minute_bar and trade. options_trade live `*`: 966 windows, 06-15 to 07-13 (matches the 6,887
  options_trades rows with an empty underlying).
- **A3 trades, last 2 hours:** all `live`, 0 null aggressor, 0 `vp:` ids. ESZ6 44,268; GCZ6
  16,213; NQZ6 21,606.
- **A4 trades GCZ6 2026-08-19 02:00 to 03:00Z (the D310 window):** 1,501 rows, all `backfill_vp`,
  all null aggressor, all `vp:` ids, average volume 3.13, 60 distinct timestamps (one per minute).
- **C2 trade/backfill coverage windows since 09-15:** still being written; latest 09-22 08:02 to
  09:00 and 10:20 to 11:24 for all three products (created 09-22 11:38). Others: 09-14 23:13 to
  09-15 03:52; 09-16 18:41 to 19:31; many short windows 09-17 and 09-18; ESU6/NQU6 09-18 13:29:58
  to 20:15; ESZ6/NQZ6 09-17 23:26 to 09-18 20:15 (created 09-20 23:27); ES/NQ Z6 09-20 22:00 to
  23:26.
- **A5/A6 `news_items`:** 73 rows. econ_event/forexfactory_xml GC 61 (events 07-29 to 09-18,
  fetched to 09-19 05:13), NQ 6, ES 1 (event 09-25, fetched 09-23 09:52); headline/forexfactory_news
  GC 5. FOMC 09-16 stored 22:00Z (true 18:00Z); NFP 08-07 and 09-04 stored 16:30Z (true 12:30Z).
  `natural_key` carries the wrong time too (`2026-09-16|22:00|USD|fomc statement`).
- **B3/B3b/C1 `system_metrics`, last 10 minutes:** 12 components (backfill 6 names, bridge 9, db 19,
  event_loop 1, feed 5, heartbeat 1, mbo_sequence 7, options 2, process 3, recorder 25, seed 4,
  specialist 5); instruments ES, GC, NQ. `metric_name = 'feed.last_tick_age_seconds'` returns 0
  rows; `component = 'feed' AND metric_name = 'last_tick_age_seconds'` returns 42. `db` metric names
  are dotted themselves (`hypertable_size.<table>`, 9 tables), so a dotted key splits at the FIRST
  dot.
- **A7 `liquidity_dynamics.sample_count`:** zero 48,719 rows (written 06-15 to 08-11 03:02, all
  `marker_state` NULL); MBO tally > 0 14,119 (08-10 04:57 to 08-21 07:28, 6,209 `marker_state`
  NULL); NULL (retired) 52,892 (08-21 07:31 to now, none NULL). No row equals stacking+pulling; no
  row fell to "other".
- **A8/C8 roll state:** `research.front_month` 5 rows: ESU6 06-15 to 12-31; GCM6 03-23 to 05-26;
  GCQ6 05-27 to 07-28; GCZ6 08-02 to 12-31; NQU6 06-15 to 12-31 (no Z6 row for ES or NQ; gold gap
  07-29 to 08-01). `public.active_contract`: ES -> ESU6:CME and NQ -> NQU6:CME, source resolved,
  confirmed 08-19. `daily_bars` is empty.
- **C4/C5 roll evidence:** last ESU6 trade 09-18 14:18:56Z, last NQU6 09-18 14:19:16Z; first
  ESZ6/NQZ6 trade after 09-20 at 22:00Z (backfill). minute_bars daily volume: ESU6 1.26M to 1.51M
  (09-08 to 09-11), 714K 09-14, 256K 09-15, 160K 09-16, 100K 09-17, 7K 09-18; NQU6 470K to 543K
  falling to 2,783 on 09-18; ESZ6 1.26M 09-18 (backfilled), 1.28M 09-21, 1.25M 09-22; NQZ6 480K,
  517K, 492K. minute_bars GCM6 and GCQ6 both span 03-04 to 06-03 (contracts overlap).
- **B2 `delta_metrics`:** 7 timeframes (5m, 10m, 15m, 30m, 1h, 4h, 8h), one row per timeframe per
  update; updates in the last hour ESZ6 2,073, GCZ6 1,919, NQZ6 2,517.
- **B4 outcomes:** signal_events STOP_HIT 255; TARGET_HIT by target_index 0: 126, 1: 83, 2: 67, 3:
  6, 4: 1 (538 total). signals LONG 271, SHORT 359 (630). signal_attempts NO_SIGNAL 18,079;
  PIPELINE_ERROR 2,997 (last 09-22); SKIPPED 846 (from 08-05); EMITTED 606; GATED 186 (from
  07-21); VETOED 65 (06-16 to 06-18).
- **B5 `ledger_gate_decisions`:** `enabled` true on every row; emit true/false ESU6 169/1,142, ESZ6
  63/385, GCZ6 22/914, NQU6 33/512, NQZ6 5/198 (292 emits against 92 EP signals).
- **C3 policies (retention / compress after):** trades 730d / 14d; minute_bars none / 14d;
  minute_bars_pre0037 none / 14d; bbo_quotes 90d / 3d; mbp_snapshots 90d / 3d; heatmap_columns 7d /
  12h; delta_metrics 120d / 3d; session_cvd 30d / 3d; svi_metrics 30d / 3d; system_metrics 90d /
  1d; options_trades 730d / 3d; options_strike_data 90d / none; large_trade_alerts,
  large_trade_followthroughs, svi_alerts, uoa_events 365d / 7d. Regular tables carry no policy.
- **C6 `ingest_loss_events`:** bbo flush_failure 246 events (166,774 rows) and overflow 77,457
  events (last 09-22); trade flush_failure 70 events (1,917 rows, last 08-24); delta_metrics 16
  (140 rows); heatmap_columns 51 (158 rows); others small. Kinds: flush_failure and overflow only.
- **C7:** options_strike_data first row 06-18 00:00:19, last row now, 14 chunks.
- **C9 signal payload keys.** EP rows: bias_reasoning, confidence, confirming_at, confirming_side,
  conviction, conviction_threshold, episode_emission, episode_type, id, instrument, level_price,
  signal_type, timestamp, trigger (no entry, stop or targets). Mech/AI rows add ai_model,
  ai_provider, atr_points, atr_reason, entry_price, stop_loss, targets, risk_ticks, stop_source,
  stop_floor_ticks, stop_cap_ticks, stop_cap_exceeded, failed_gate, emission_decision,
  specialist_panel_id, specialist_cycle_id, specialist_live, specialist_bias_generated_at,
  specialist_source_killzone, uoa_bias, uoa_confidence, macro_* and reemission_* fields,
  raw_response, status and token counts.
- **B1 ranges** (first to last, where the regular-table list above lacks them): findings, fusion
  panels, mech directives and staging briefs run U6 to 09-20 23:00 and Z6 from 09-20 23:27; GCZ6
  08-04 to 09-23. market_briefs ES 07-19 to 09-23, GC 06-15 to 09-23, NQ 07-19 to 09-23.
  brief_failures ES/NQ 07-19 to 09-18 12:00, GC 06-24 to 09-18 12:00. oi_daily is written nightly
  at 21:12; volume_profile_snapshots nightly at 21:00 UTC.

### Writers, retention and the weekly prune (2026-09-23, about 13:24Z to 13:40Z)

Code anchors hold at HEAD too: `git diff --stat cf56b9b4 HEAD -- src config skills alembic` printed
nothing and `git status --short` over the same paths was empty (**measured**, HEAD `c166e03c`).

- **Writer map (mechanism).** Batch-queued tables go through `recorder/batch_writer.py:84-115`
  (`add`, `:211`; `write_immediately`, `:375`). `main.py` persist handlers, each skipping while
  `runtime_flags.SEEDING_ACTIVE`: uoa_alerts `:1574-1594`, liquidity_dynamics `:1596-1602`,
  refill_episodes `:1604-1610`, liquidity_key_levels `:1612-1618` (plus a snapshot write at
  `:5444`), liquidity_regimes `:1620-1626`, hedging_pressure `:1628-1634`, uoa_events `:1636-1639`,
  large_trade_alerts and followthroughs `:1641-1655`, svi_alerts `:1657-1660`, absorption_events
  `:1662-1665`, sweep_events `:1667-1670`, svi_metrics `:1672-1675`, delta_metrics and session_cvd
  `:1677-1685`, signal_events `:1687-1701`, flow_absorption_events `:1703-`, regime_transitions
  `:786`, oi_daily `:4524`, heatmap_columns `:2017`. Tick capture: `recorder/capture.py` trades
  `:294`, bbo_quotes `:306`, options_trades `:333`. Synthetic trades: `backfill/orchestrator.py:635`
  (`_write_synthetic_trades`, `:584-635`). minute_bars: `feeds/bars/repository.py:139-170`
  (`upsert_many`), called with `live` by `feeds/bars/feed.py:181` and `:233-235` and with
  `history` by `backfill/orchestrator.py:559-571`. Episodes and gate decisions:
  `episodes/store.py:19-64`. ORM writers: signals `signals/repository.py:41` (`save_signal`, called
  by `main.py:892` for mech/AI signals and by `signals/episode_emission.py:302` for EP signals);
  staging_signals `:448`; staging_specialist_findings `:613`; staging_fusion_panels `:682`;
  staging_market_briefs `:948`; staging_mech_directives `:988`; signal_attempts
  `signals/attempts.py:192`; staging_signal_attempts `:485`; market_briefs `briefs/repository.py:65`;
  brief_failures `signals/brief_failures.py:76`; level_reactions `signals/level_reactions.py:62`;
  options_snapshots `options/repository.py:101`; options_strike_data `:151`; news_items
  `news/store.py:167` (`upsert_news_item`, insert-wins on `natural_key`); system_metrics
  `monitoring/service.py:1128` (`_metric_row`); volume_profile_snapshots
  `indicators/volume_profile/repository.py:68` and `:75` (`merge`).
- **Retention layer 1, TimescaleDB policies (mechanism plus measured).** `main.py:1193-1214` lists
  the hypertable targets; settings win over the in-code defaults (`config.py:473-489`), which is why
  bbo and mbp measure 90 days and delta_metrics 120 (C3). **D6, measured:** every
  `policy_retention` and `policy_compression` job reads `last_run_status` Success, latest retention
  runs 09-22 22:23Z to 09-23 09:00Z, total failures 0 to 2 per job. This layer runs inside the
  database, so it does not depend on any product process being up.
- **Retention layer 2, the app's weekly batched DELETE (mechanism).** `_plain_table_prune_targets`
  (`main.py:1267-1297`): 365 days for public absorption_events, sweep_events, liquidity_dynamics,
  liquidity_regimes, liquidity_key_levels, hedging_pressure; 730 days for signals,
  level_reactions, signal_events, oi_daily (`observation_date`); 365 for market_briefs,
  flow_absorption_events, uoa_alerts, options_snapshots; 180 for ingest_loss_events; 90 for
  brief_failures; `retention_staging_days` (90) for staging_signals, staging_signal_attempts,
  staging_specialist_findings, staging_fusion_panels, staging_market_briefs.
  `prune_plain_tables` (`:1314-1362`) also strips the signal_attempts context blob at 180 days and
  deletes attempt rows at 365, all inside ONE session, and `get_pg_session`
  (`core/database.py:97-110`) rolls the whole session back on any exception, so one failing
  statement voids that week's prune on every table. Scheduled Sundays 02:15 UTC
  (`main.py:4849-4855`) on a scheduler with `coalesce=True, misfire_grace_time=60`
  (`core/scheduler.py:38-44`): a slot missed by more than a minute is skipped, not caught up. No
  prune at all: staging_mech_directives, pattern_episodes, ledger_gate_decisions, refill_episodes,
  regime_transitions, volume_profile_snapshots, news_items (`booksmart_data_models.py:660-693`,
  "no prune target"), minute_bars (no policy either).
- **D1 (measured):** all 23 columns the prune names exist, so it cannot fail on schema.
- **D2, oldest row per prune target (measured):** staging_signals 06-18 11:01:48Z (32 rows, all
  06-18 to 06-19), staging_signal_attempts 06-18 10:05:58Z (146), staging_specialist_findings and
  staging_fusion_panels 06-29 07:36:48Z, staging_market_briefs 06-29 12:44:26Z,
  staging_mech_directives 07-19 23:11:06Z (not a target), brief_failures 06-24 00:14:46Z,
  ingest_loss_events 07-20 04:16:41Z, options_snapshots 06-04 04:46:59Z, oi_daily 07-08.
- **The 2026-09-20 prune did not run (measured, cause not diagnosed).** At the 09-20 02:15Z slot
  the 90-day cutoff was 06-22, so all 32 staging_signals and 146 staging_signal_attempts rows were
  due, and all are still present. `pg_stat_user_tables.n_tup_del` is 0 on signals,
  signal_attempts, brief_failures and every staging table; the counters only cover the time since
  `pg_postmaster_start_time()` 2026-09-19 05:05:59Z (`n_live_tup` on signals reads 39 against 630
  rows, so the statistics were reset at that start), and 09-20 02:15Z is the only Sunday slot in
  that span. Control, heartbeat rows in `public.system_metrics` (`component = 'heartbeat'`, one
  literal window per query): Sun 09-13 02:05-02:25Z 101 rows (ES, GC, NQ); Sat 09-19
  12:00-12:20Z 90; **Sun 09-20 02:05-02:25Z 0**; Sun 09-20 22:30-22:50Z 90; Tue 09-22
  02:05-02:25Z 98. Hourly over 09-19 18:00Z to 09-20 23:00Z the first hour with any heartbeat is
  09-20 08:00Z (260 rows), then 281 to 299 per hour. So no product process wrote a heartbeat for at
  least 14 hours around the slot, and a healthy weekend writes about 90 per 20 minutes: the prune
  most likely never started (inference from the gap, not a log; the product containers were
  recreated 09-23 09:48Z, so their earlier logs are gone). **Refuting check:** after Sun 09-27
  02:15Z, `select count(*) from booksmart_data.staging_signals` returns 0, if a product process is
  up at that slot.
- **Consequence for history depth (mechanism, from the dates above).** When the prune runs, the
  staging findings, fusion panels and staging briefs keep a rolling 90 days: the first
  findings and panels (06-29) go at the 10-04 run (cutoff 07-06), and the last LLM-era findings
  (to 08-05) by the 11-08 run. staging_mech_directives keep everything. brief_failures lose
  06-24 to 06-29 at the 09-27 run. The signal_attempts blob strip first bites at the 11-15 run
  (oldest blob 05-18; D5 below).
- **D3, signal families (measured, product-scoped join as `signals/outcomes.py:48-129` does):**
  EP family (`payload ? 'episode_type'`) 92 signals, 0 with stop and targets, 0 events,
  08-28 14:09Z to 09-23 08:20Z. Mech/AI 538 signals, 442 with geometry, 538 events on 294 signals,
  04-23 18:36Z to 09-23 08:10Z. **D4:** EP by type, emission all true: BREAK_ACCEPT 42 (08-28 to
  09-23), LOADING_AGGRESSIVE 44 (08-28 to 09-22), FLOW_ABSORPTION 3, LEVEL_RESOLUTION 2 (09-01),
  STOP_RUN_RECLAIM 1 (09-21).
- **D5 (measured):** all 22,782 signal_attempts rows still carry `context_payload`; the oldest is
  05-18 00:48Z.
- **D7, RTH coverage 13:30 to 20:00Z (measured):** 09-21 and 09-22, ESZ6, GCZ6 and NQZ6 each have
  390 of 390 minutes with live trades, 0 synthetic-only minutes and 390 of 390 bar minutes. ESU6 on
  earlier days, one literal window per day: 08-06 168 of 390 minutes with any trade (all live, 0
  synthetic); 08-11 141 (119 live, 22 synthetic only); 08-27 390 (all live).
