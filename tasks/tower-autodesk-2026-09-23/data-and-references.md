# Leg 4: data inventory and existing reference docs

## STATUS

- **STATUS:** complete (re-dispatch 3, 2026-09-23T18:07Z to 18:34Z)
- **LAST UPDATED:** 2026-09-23T18:34:27.2741799Z
- **Base commit:** `1f868eb3`. The measurement sections below were cited against `cf56b9b4`;
  `git diff --name-only cf56b9b4 1f868eb3` lists only `tasks/` files (5 commits), so every
  `src`/`config`/`skills`/`alembic`/`scripts` anchor holds unchanged at `1f868eb3` (**measured**).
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
  - Part 2 written (re-dispatch 3): "Part 2: existing reference docs" at the end of this file,
    sections 2.1 to 2.4.
  - Part 1 written (re-dispatch 3): "Part 1: data inventory", sections 1.1 to 1.5, above the
    measurement sections, including the new findings query (1.3, run 18:30:38Z).
  - Summary written below this block (368 words) and returned to the parent.
- **NEXT:** none. The parent reads "Summary", then Part 1 and Part 2.
- **OPEN:** the weekly plain-table prune did not run at Sun 2026-09-20 02:15Z, most likely because
  no product process was up (see "Writers, retention and the weekly prune"). Refuting check after
  Sun 09-27 02:15Z: `select count(*) from booksmart_data.staging_signals` returns 0.

Brief: `tasks/tower-autodesk-2026-09-23/briefs.md`, "Leg 4" plus the Re-dispatch 2 and 3 Leg 4
addenda (the latest wins). Evidence labels: **measured** (a command I ran, output quoted),
**mechanism** (read from code at a cited line), **observed** (read from a document, not re-run).

## Summary

**Part 1, data inventory** (1.1 to 1.5, measured 2026-09-23)

- 1.1: 29 tables in 22 rows (what a row is, ES/GC/NQ counts and ranges, writer, caveat); 1.5
  lists the other 57 relations by schema.
- New query, leg 3's open item: all 15,528 mech findings (08-05 07:24Z to now) have a null
  `trajectory`, and none of the 5,139 LLM findings do. `ai/mech_dimensions.py:94` and `:121` set
  it to None, so no STRENGTHENING or FADING value has been stored since 08-05.
- The six caveats hold (1.2): `minute_bars.source` names the writer (89% to 92% of `history` bars
  were written within 3 minutes); `trades` has RTH holes (ESU6 08-06: 168 of 390 minutes) and
  synthetic `backfill_vp` rows; `event_time` is 4 hours late (FOMC stored 22:00Z); a dotted
  `metric_name` returns 0 rows; `sample_count` has three eras; `active_contract` still names U6
  for ES and NQ.
- For the design: the 92 EP signals have no stop, targets or events, so outcomes exist only for
  mech/AI signals (538 events on 294 of 538); `pattern_episodes` starts 08-25; `delta_metrics`
  keeps 120 days; `news_items` has 73 rows and GC was last fetched 09-19; NQ options are RTH only;
  `signals.instrument` is spelled two ways.
- OPEN: the weekly prune did not run at 09-20 02:15Z (no heartbeat for at least 14 hours around
  it); the refuting check is in STATUS.

**Part 2, reference docs** (2.1 to 2.4)

- `docs/documentation/` (dm 41 files, ug 21) is LLM-generated, last committed 08-22. The 2026-08-21
  "stays as written" ruling is in `tasks/todo.md:1924-1925` and AGENTS.md, not in
  `tasks/operator-rulings.md`.
- Of 12 code-facing spot-checks, 6 are stale (VPIN, "dormant" WebSocket, env-var thread map,
  SQLite options, trader C-037 and C-049), 3 hold with drifted anchors, 3 hold as written. Nothing
  in `tests/` or `scripts/` reads these docs.
- The manuals carry no code facts by contract. The ledger (195 entries) and the VP register are
  hand-written; 5 of the 9 VP concepts checked have no code.
- 2.3 holds the evidence for one reference against three. 2.4 names with anchors the typed sources
  a generator would read (templates, template and config dataclasses, enums, the delivery registry,
  `STATE_ENUMS`, the fusion registry, prompt tokens, the catalog), with the golden-snapshot test as
  precedent. The recommendation is the parent's.

## Part 1: data inventory

Evidence is the three measurement sections below (**measured** 2026-09-23, 13:05Z to 13:40Z) plus
the query in 1.3 (18:30Z). Counts are exact for regular tables and for compressed hypertable chunks
(chunk metadata); heap chunks are `reltuples` lower bounds. ES = ESU6 then ESZ6; GC = GCM6, GCQ6,
GCZ6; NQ = NQU6 then NQZ6. "A row is" is **measured** where a probe grouped by it (B2, B4, brief
types, news kinds, the volume-profile and options-snapshot keys) and otherwise read from the table
and writer names (**observed**). Writers are **mechanism**; the anchors hold at `1f868eb3` (STATUS)
and at HEAD `4954f99e` (`git diff --stat 1f868eb3 HEAD -- src config skills alembic` prints nothing,
**measured** about 18:30Z).

### 1.1 The tables a setup screen, per-setup performance or the AI chat would read

| table | a row is | ES / GC / NQ rows (first to last) | writer | caveat |
|---|---|---|---|---|
| `booksmart_data.signals` | one emitted signal; families EP (`payload ? 'episode_type'`, 92) and mech/AI (538) | 125 / 372 / 133 (GC from 04-23, ES 07-20, NQ 07-29; to 09-23) | `signals/repository.py:41` `save_signal`, from `main.py:892` (mech/AI) and `signals/episode_emission.py:302` (EP) | EP rows carry no entry, stop or targets and have 0 events (D3); `instrument` is bare on 12 rows 08-28 to 09-01 (`ESU6` 3, `GCZ6` 4, `NQU6` 5) and suffixed on the rest (`GCZ6:COMEX`); 730-day prune |
| `booksmart_data.signal_events` | one outcome: STOP_HIT, or TARGET_HIT with `target_index` (B4) | 141 / 203 / 194 (GC from 07-08) | `main.py:1687-1701` | 538 events on 294 of the 538 mech/AI signals; join product-scoped as `signals/outcomes.py:48-129` does |
| `booksmart_data.signal_attempts` | one pipeline attempt and its outcome (NO_SIGNAL, PIPELINE_ERROR, SKIPPED, EMITTED, GATED, VETOED) | 5,909 / 10,940 / 5,927 (GC from 05-18, ES 07-19) | `signals/attempts.py:192` | `context_payload` on every row (D5); blob stripped at 180 days, row deleted at 365 |
| `booksmart_data.staging_specialist_findings` | one specialist's finding in one panel cycle | 6,600 / 7,173 / 6,636 at 18:30Z (1.3), plus 258 with NULL instrument (07-19 to 07-24); GC from 06-29, ES 07-19 | `signals/repository.py:613` | LLM rows 06-29 to 08-05, mech since; every mech row has a null `trajectory` (1.3) and a JSON-null `raw`; volume_profile was degraded on 2,573 of 2,573 mech rows at 13:18Z; 90-day staging prune |
| `public.delta_metrics` | one delta snapshot for one of 7 timeframes (5m to 8h) per update (B2) | compressed 8.58M / 7.67M / 9.83M (GC from 06-11, ES and NQ 07-19; to 09-16); heap about 2.69M from 09-17 | `main.py:1677-1685` | 120-day retention, so depth rolls; 1,919 to 2,517 updates per product in the last hour (B2) |
| `public.absorption_events` | one absorption detection | 565 / 1,063 / 398 (GC from 06-08, ES 07-20; to 09-23) | `main.py:1662-1665` | in `public`, not `booksmart_data`; `booksmart_data.flow_absorption_events` (82 / 491 / 148) is a separate detector; 365-day prune |
| `public.pattern_episodes` | one closed episode; every row ended promoted, invalidated or expired | 2,792 / 1,384 / 1,159 (08-25 to 09-23) | `episodes/store.py:19-64` | nothing before 08-25; never pruned; the emit decision is in `public.ledger_gate_decisions` (292 emits against 92 EP signals, B5) |
| `booksmart_data.uoa_alerts` | one unusual-options alert (BLOCK_TRADE, SHORT_DATED_OTM, VOLUME_SPIKE) on `underlying` | 62,238 / 10,092 / 10,188 (GC from 07-08) | `main.py:1574-1594` | product key, not contract; ES and NQ options come from CBOE index chains (`provider = cboe`), NQ's in RTH only (`products/nq.py:87` `rth_only=True`; ES `products/es.py:89` `False`); 365-day prune |
| `booksmart_data.options_snapshots`, `options_strike_data` | one chain snapshot (`symbol`, `provider`); one strike per snapshot | snapshots 2,185 / 2,492 / 477 (GC from 06-04, ES and NQ 07-20); strikes about 15.4M, 06-18 to now | `options/repository.py:101`, `:151` | `provider` is `cboe` for ES and NQ, `nats` for GC; strike rows keep 90 days, uncompressed (C3) |
| `booksmart_data.oi_daily` | open interest per option per day | 166,026 / 17,115 / 58,725 (ES 07-21 to 09-22, GC 07-08 to 09-21) | `main.py:4524`, nightly 21:12 | keyed by `observation_date`; 730-day prune |
| `public.options_trades`, `uoa_events`, `hedging_pressure` | one options print; one UOA detection; one hedging-pressure reading | prints 3.38M / 688K / 518K compressed, plus 6,887 with an empty underlying (to 07-13); UOA 91,441 / 15,937 / 21,872; hedging 2,151 / 2,268 / 477 | `recorder/capture.py:333`; `main.py:1636-1639`; `main.py:1628-1634` | `hedging_pressure` keys on `symbol`, not `instrument` (known, left alone per AGENTS.md); 730, 365 and 365 days |
| `public.minute_bars` | one 1-minute bar per contract | compressed 103,726 / 207,584 over three contracts / 101,860 (ES from 02-12, NQ 02-13, GC 03-04; to 09-02); heap about 56K from 09-03 | `feeds/bars/repository.py:139-170` `upsert_many`: `live` from `feeds/bars/feed.py:181`, `:233-235`; `history` from `backfill/orchestrator.py:559-571` | `source` names the writer, not the timing (caveat 1); no retention; `minute_bars_pre0037` is the pre-migration copy |
| `public.trades` | one print, or one synthetic `vp:` row per minute | compressed 18.3M / 4.15M / 10.7M (GC from 06-12, ES and NQ 07-16; to 09-08); heap about 7.36M from 09-09 | `recorder/capture.py:294`; synthetic `backfill/orchestrator.py:584-635` | RTH holes and synthetic `backfill_vp` rows (caveat 2); 730-day retention |
| `booksmart_data.level_reactions` | one reaction at a level | 2,901 / 6,443 / 1,769 (GC from 06-08) | `signals/level_reactions.py:62` | 730-day prune |
| `public.liquidity_key_levels`, `liquidity_regimes` | one key-level record; one regime reading | levels 196,658 / 560,037 / 302,374 (GC from 06-15); regimes 2,865 / 3,969 / 4,683 | `main.py:1612-1618` (snapshot `:5444`); `main.py:1620-1626` | 365-day prune |
| `public.liquidity_dynamics` | one book-dynamics sample | 6,533 / 94,475 / 14,711 (GC from 06-15) | `main.py:1596-1602` | `sample_count` means three things by era (caveat 5); 365-day prune |
| `public.refill_episodes`, `sweep_events` | one refill episode; one sweep | refills 66,128 / 5,172 / 38,095 (from 08-23, GC 08-24); sweeps 543 / 971 / 390 | `main.py:1604-1610`; `main.py:1667-1670` | refills never pruned; sweeps 365 days |
| `public.volume_profile_snapshots` | one profile per date per contract | 45 / 60 / 44 (GC from 06-05, ES 07-20) | `indicators/volume_profile/repository.py:68`, `:75`, nightly 21:00 UTC | never pruned |
| `booksmart_data.market_briefs` | one brief (`daily`, `market`, `weekly`) keyed by bare product | 1,142 / 1,387 / 1,142 (GC from 06-15, ES and NQ 07-19; to 09-23) | `briefs/repository.py:65` | product key (`ES`), not contract; 365-day prune |
| `booksmart_data.brief_failures`, `staging_market_briefs` | one failed brief; one staged brief | failures 951 / 1,754 / 946 (last 09-18 12:00 for all three); staged 1,092 / 1,159 / 1,094, plus 37 NULL | `signals/brief_failures.py:76`; `signals/repository.py:948` | both keep 90 days |
| `booksmart_data.news_items` | one calendar event or headline | 73 rows: GC 66 (61 events, 5 headlines), NQ 6, ES 1 | `news/store.py:167` `upsert_news_item`, insert wins on `natural_key` | `event_time` late by the ET offset (caveat 3); thin: GC events 07-29 to 09-18, last GC fetch 09-19 05:13 (A5/A6); never pruned |
| `public.system_metrics` | one sample of (`component`, `metric_name`, `instrument`) | 22,229,018 compressed plus about 3.02M heap; ES, GC, NQ; 12 components | `monitoring/service.py:1128` `_metric_row` | a dotted key is two columns (caveat 4); 90-day retention |

### 1.2 The six caveats, each with its evidence

1. **`minute_bars.source` names the writer that ran, not whether the bar arrived live.** A1:
   `history` rows written within 3 minutes of their bar, ESU6 12,773 of 14,336, GCZ6 17,113 of
   18,675, NQU6 12,562 of 14,190; `live` rows start 09-23 09:49, after the 09:48 recreate (210 of
   210 each on ESZ6, GCZ6, NQZ6), and the only earlier `live` row is one NQU6 bar on 09-07 06:29.
   Writers: `feeds/bars/feed.py:181`, `:233-235` (`live`) and `backfill/orchestrator.py:559-571`
   (`history`).
2. **`public.trades` has RTH holes, and `backfill_vp` rows are synthetic.** A4: GCZ6 08-19 02:00 to
   03:00Z holds 1,501 rows, all `backfill_vp`, null aggressor, `vp:` ids, mean volume 3.13, one
   timestamp per minute. D7: ESU6 RTH minutes with any trade 08-06 168 of 390, 08-11 141 of 390 (22
   synthetic only), 08-27 390; on 09-21 and 09-22 every Z6 contract has 390 of 390, all live.
   Writer `backfill/orchestrator.py:584-635`. Readers that include synthetic rows:
   `backfill/seeder.py:38` (`_TRADE_SOURCES = ("live", "backfill_vp")`) and
   `backfill/orchestrator.py:676-681` (selects by instrument and time only).
3. **`news_items.event_time` is late by the ET offset.** A5/A6: FOMC 09-16 stored 22:00Z (true
   18:00Z); NFP 08-07 and 09-04 stored 16:30Z (true 12:30Z); `natural_key` carries the same wrong
   time (`2026-09-16|22:00|USD|fomc statement`).
4. **A dotted `system_metrics.metric_name` is two columns.** B3/C1: `metric_name =
   'feed.last_tick_age_seconds'` returns 0 rows; `component = 'feed' AND metric_name =
   'last_tick_age_seconds'` returns 42 over 10 minutes. `db` metric names are dotted themselves
   (`hypertable_size.<table>`), so split at the first dot only.
5. **`liquidity_dynamics.sample_count` changed meaning twice.** A7: 0 on 48,719 rows (06-15 to
   08-11 03:02), an MBO tally above 0 on 14,119 (08-10 04:57 to 08-21 07:28), NULL (retired) on
   52,892 (08-21 07:31 to now). The first two ranges overlap from 08-10 04:57 to 08-11 03:02.
6. **Contracts roll inside one product's history.** A8/C4/C5: `research.front_month` has 5 rows,
   with a gold gap 07-29 to 08-01 and no Z6 row for ES or NQ; `public.active_contract` still maps
   ES to ESU6:CME and NQ to NQU6:CME (confirmed 08-19). Last ESU6 trade 09-18 14:18:56Z; ESZ6 and
   NQZ6 trades start 09-20 22:00Z (backfill), apart from stray prints on 08-12 and 08-13; ESU6
   daily bar volume was 1.26M to 1.51M on 09-08 to 09-11 and 7K on 09-18; GCM6 and GCQ6 bars both
   span 03-04 to 06-03.

### 1.3 New query: specialist findings and `trajectory` (leg 3's open item, `feature-inventory.md:63` at `1f868eb3`)

Catalog first: the table is `booksmart_data.staging_specialist_findings` (22 columns; `trajectory`
is `Text, nullable=True` at `core/booksmart_data_models.py:211`). Piped on stdin through the psql
route, **measured** at `now()` = 2026-09-23 18:30:38Z (a first run at about 18:24Z gave identical
counts):

```sql
select coalesce(instrument, '(NULL)') as instrument,
       to_char(date_trunc('month', generated_at at time zone 'UTC'), 'YYYY-MM') as month,
       count(*) as rows,
       count(*) filter (where trajectory is null) as null_traj,
       count(*) filter (where provider = 'mech') as mech_rows,
       count(*) filter (where provider = 'mech' and trajectory is null) as mech_null,
       count(*) filter (where degraded) as degraded
from booksmart_data.staging_specialist_findings
group by 1, 2 order by 1, 2;
select provider, count(*) as rows, count(*) filter (where trajectory is null) as null_traj,
       count(distinct specialist_key) as keys, min(generated_at) as first, max(generated_at) as last
from booksmart_data.staging_specialist_findings group by 1 order by 1;
```

| instrument | month | rows | null trajectory | mech rows | mech null | degraded |
|---|---|---:|---:|---:|---:|---:|
| (NULL) | 2026-07 | 258 | 0 | 0 | 0 | 123 |
| ESU6:CME | 2026-07 | 1,284 | 0 | 0 | 0 | 371 |
| ESU6:CME | 2026-08 | 3,084 | 2,928 | 2,928 | 2,928 | 1,269 |
| ESU6:CME | 2026-09 | 1,800 | 1,800 | 1,800 | 1,800 | 670 |
| ESZ6:CME | 2026-09 | 432 | 432 | 432 | 432 | 135 |
| GCQ6:COMEX | 2026-06 | 144 | 0 | 0 | 0 | 48 |
| GCQ6:COMEX | 2026-07 | 1,683 | 0 | 0 | 0 | 418 |
| GCZ6:COMEX | 2026-08 | 3,108 | 2,952 | 2,952 | 2,952 | 1,174 |
| GCZ6:COMEX | 2026-09 | 2,238 | 2,238 | 2,238 | 2,238 | 693 |
| NQU6:CME | 2026-07 | 1,290 | 0 | 0 | 0 | 430 |
| NQU6:CME | 2026-08 | 3,114 | 2,946 | 2,946 | 2,946 | 1,447 |
| NQU6:CME | 2026-09 | 1,800 | 1,800 | 1,800 | 1,800 | 796 |
| NQZ6:CME | 2026-09 | 432 | 432 | 432 | 432 | 164 |

By provider (second query): mech 15,528 rows, 15,528 null, 6 keys, 08-05 07:24:26Z to 09-23
18:00:00Z; deepseek 5,107, 0 null, 8 keys, 06-29 12:36:07Z to 08-05 07:16:40Z; openrouter 32, 0
null, 8 keys, 06-29 07:36:48Z to 12:33:37Z. **A null `trajectory` is exactly a mech row**: all
15,528 mech rows and none of the 5,139 LLM rows, so no finding after 08-05 07:16:40Z carries one.
Mechanism: `ai/mech_dimensions.py:86-94` and `:121` set `trajectory=None`, and
`signals/repository.py:651` writes it as given.

### 1.4 Raw feeds and depth of history (from the tables below; retention from C3)

`trades` GC from 06-12, ES and NQ from 07-16, kept 730 days. `bbo_quotes` GC from 07-08, ES and NQ
from 07-19, kept 90 days. `mbp_snapshots` GCQ6 07-08 12:21 to 13:07 only (2,045 rows).
`options_trades` GC from 06-15, ES and NQ from 07-19, kept 730 days. `heatmap_columns` kept 7 days
(09-16 to 09-22 at measurement). `minute_bars` ES from 02-12, NQ 02-13, GC 03-04, never dropped.
`session_cvd` and `svi_metrics` from 08-20, kept 30 days. `delta_metrics` kept 120 days.
`public.daily_bars` is empty.

### 1.5 Everything else, by schema (names only; all 86 are under "Catalog, 86 relations")

- `booksmart_data`: ingest_loss_events, journal_deals, journal_positions, journal_symbol_map,
  regime_transitions, staging_fusion_panels, staging_mech_directives, staging_signal_attempts,
  staging_signals, user_settings (flow_absorption_events is in the absorption row).
- `public`: active_contract, alembic_version, bbo_quotes, clusterer_checkpoints, daily_bars,
  data_coverage, heatmap_columns, large_trade_alerts, large_trade_followthroughs,
  ledger_gate_decisions, mbp_snapshots, minute_bars_pre0037, session_cvd, svi_alerts, svi_metrics,
  uoa_adv_state.
- `research`: all 31 (two views), listed in the catalog below.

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

## Part 2: existing reference docs

Base `1f868eb3`; **measured** 2026-09-23 unless labelled. Family dates: `git log 1f868eb3
--format=%cs -- <paths>` (first and last commit). File dates: `git log -1 1f868eb3 --format=%cI --
<path>`. Files: tracked at base (`git ls-tree -r --name-only 1f868eb3 -- <path>`) against on disk
(`Get-ChildItem -Recurse -File`).

### 2.1 Families

| family | files tracked / on disk | coverage | commits, first to last | ruling that governs it |
|---|---|---|---|---|
| `docs/documentation/developer-manual/` (dm-*) | 41 / 41 | 39 sections in Parts I to XIV (`table-of-contents.md`). LLM-generated from `developer-manual/prompt.txt:1-5` ("write Section [N]"); `AUDIT-REPORT.md:3-6` dates it 2026-04-27 and names the sibling repo and `client/src/` as its sources (**observed**) | 6, 07-26 (`93c82dbc`, "track ... the generated documentation set") to 08-22 (`e99b578a`) | operator ruling 2026-08-21: `docs/documentation/` stays as written (`tasks/todo.md:1924-1925`; AGENTS.md SVI bullet). **Not in `tasks/operator-rulings.md`**: greps for its subject terms (`docs/documentation`, `developer manual`, `dm-N`, `stays as written`, `VPIN`, `user guide`, `ug-N`) return one unrelated hit, a grep exclusion list at `:3870` |
| `docs/documentation/user-guide/` (ug-*) | 21 / 21 | 5 sections plus the legacy index (TOC) | 1, 07-26 only | same ruling |
| `docs/documentation/` top level | 2 / 2 | `table-of-contents.md`, `AUDIT-REPORT.md` | 2, 07-26 to 08-13 | same ruling |
| trader manual, `docs/trader-manual/` | 105 / 107 | README: third draft 2026-08-18, 13 chapters, "nothing in it requires you to look at code"; PLAN-v3 is the authority (**observed**) | 64, 08-05 to 09-11 | manual writing contract (AGENTS.md; `PLAN-v2-restructure.md`) over the Google base layer; forward-only, nothing written is a work list |
| trader claims register, `claims-register.md` | 1 | 119 `### C-` entries; provenance CODE 7, MEASUREMENT 29, OPERATOR 29, THIRD-PARTY 27, MODEL 24, OWN 3 | 28, 08-05 to 08-11 (last `2026-08-11T17:12:44+02:00`) | same |
| risk manual, `docs/risk-manual/` | 55 / 57 (`figures/` untracked) | README: v4 2026-08-10, 19 chapters, refers to nothing in the code (**observed**) | 79, 08-07 to 08-22 | same contract (`PLAN-v2.md`) |
| risk claims register, `claims-register.md` | 1 | 66 `RM-` entries; evidence classes at `:11-30` | 21, 08-07 to 08-11 (last `2026-08-11T06:23:26+02:00`) | same |
| `docs/market-dynamics-ledger.md` | 1 | 8,148 lines, 195 numbered entries under 8 section headers (`:42`, `:1353`, `:2804`, `:3825`, `:3900`, `:4049`, `:4347`, `:4998`); entries are added, never rewritten (`:20-38`) | 137, 08-13 to `2026-09-23T11:01:10+02:00` | AGENTS.md "Market dynamics ledger", operator instruction 2026-08-13 |
| `tasks/vp-concept-register-2026-09-21.md` | 1 | v2, 351 lines; concepts from a posts corpus in families A to I, all convention; profile structure D1 to D15 at `:112-130`; the harvest tooling is in `D:\vpx-work\`, outside the repo | 6, 09-21 to `2026-09-22T22:37:44+02:00` | none of its own; `operator-rulings.md:7349` names "concept register v2" only as a work item. Input to the VP specialist upgrade plans (`briefs.md:130-131`) |
| glossaries, `docs/{trader,risk}-manual/glossary.md` | 2 | term lists (not read in this leg) | 11, 08-09 to 08-18 | manual contract |
| `docs/signal-review/2026-09-05/pipeline-reference.md`, `2026-09-13/pipeline-reference-delta.md` | 2 | the signal pipeline as of each weekly review | `2026-09-05T08:11:23+02:00`, `2026-09-14T02:05:52+02:00` | weekly signal review, D506 (`docs/work-inventory.md:536`) |
| `docs/indicator-suites-reference.md` | 0 / 1 | indicator reference, 89,594 bytes, last write 08-20; a copy sits in the sibling repo | never tracked (`.gitignore:93` `docs/*`, no exception) | none; `tasks/todo.md:2378-2380` and `:2454-2461` record it as untracked (**observed**) |
| `docs/rev1-part-a-reference.md` | 0 / 1 | 30,906 bytes, last write 08-14 | never tracked | none |

The glob `docs/**/*{reference,catalog,glossary}*` also matched six vendor `*reference_data.proto`
files under `docs/RProtocolAPI.0.89.0.0/` and two render helpers under `docs/booksmart terminal
textbook/preflight/`, which are not reference docs. It matched no `*catalog*` file; the same glob
over `tasks/` matched only this report.

### 2.2 Spot-checks against code at `1f868eb3` (mechanism unless labelled)

| doc, location | claim | code at base | verdict |
|---|---|---|---|
| TOC `:143` (dm 10.7); dm-11 `:9,33,79,85-89` | `for_gold()` presets; a VPIN calculator at `indicators/vpin/` with `for_es()`/`for_nq()` and thresholds 0.60 and 0.85 | no `for_gold` in `src/` (grep, **measured**); `indicators/` has seven subdirectories, none `vpin` (`Get-ChildItem -Directory`, **measured**); no `alert_threshold` or `critical_threshold` under `indicators/` (grep, **measured**); SVI's gate is `regime_pressure_threshold` 0.145 (`svi/config.py:58`) | stale |
| TOC `:230` (dm-22) | the WebSocket server is "legacy / dormant" | `main.py:3125` constructs `WebSocketServer(`; `:6311` `await ws_server.start()` | stale |
| TOC `:16-29`; dm-34 `:131-144` | threads routed by 14 `TELEGRAM_*_THREAD_ID` env values (signals 4, briefs 3, news 2353, ...) | routing is in the profiles: `config/profiles/gc.yaml:13-18` briefs 12, signals 14, news 6, monitoring 1, monitoring_critical 24088; an unknown category raises (`products/profiles.py:248`); the inbound handler defaults 1037, 2350, 1039 (`telegram/bot.py:56,57,65`) match no topic | stale |
| dm-30 `:7,14,38,42,85`; dm-34 `:39,208` | options data lives in SQLite `options.db` | `options/repository.py:11` uses `get_bd_session`, Postgres `booksmart_data` in production (a `bd_is_sqlite()` branch at `:143` serves tests); per-strike rows are in `booksmart_data.options_strike_data` (Part 1 catalog) | stale |
| dm-34 `:95` | `OPTIONS_PROVIDER` is `rithmic` or `cboe`, resolved from the product's arm | `config.py:31` `class OptionsProvider`; OIC was swept out of this manual by `7681feb3` (2026-08-13) | holds |
| trader C-037 `:562-568` (TESTED, CODE, verified 08-11) | developing VA disabled on all products: `developing_va_enabled: false` in five templates, default `False` at `volume_profile/config.py:22` | `true` at `gc-default.yaml:66`, `es-draft.yaml:83`, `nq-draft.yaml:83`; default `True` at `volume_profile/config.py:46`; two of the five templates it names were deleted (D246) | stale (F8a, 2026-08-21, ten days after verification) |
| trader C-049 `:701-709` | the LLM runs unconditionally in signal generation (`orchestrator.py:1581`); veto on (`config.py:243`) | mech candidate path with no LLM at `orchestrator.py:1410-1424`; the LLM call (`generation_type="Signal"`, `:1438`) is the else branch `:1425-1441`; the veto at `:1475` requires `not mech_produced`; `signal_veto_enabled: bool = True` is now `config.py:216` | stale |
| trader C-048 `:689-699` | five votable dimensions; `_FLOW_LEGS = ("svi", "cumulative_delta")` at `fusion.py:41-84` | same tuple at `ai/specialists/fusion.py:28`; `_DIM_OF_KEY` at `:33` | holds, anchor drifted |
| trader C-051 `:724-731` | `VALUE_ACCEPT` is a price-outside-value test (`bias_tracker.py:606-625`; `mech_inputs.py:80-82`) | `_eval_value_accept` at `bias_tracker.py:601`; the VALUE_REJECT comment at `mech_inputs.py:117` | holds, anchors drifted |
| risk RM-001 `:50-63` | control: long win rates reproduce `research.day_base` on ES (44.0) and GC (45.5); NQ 43.96 | `research.day_base` ES 44.01 over 30 days to 08-04, GC 45.54 over 86 days, NQ 43.96 over 31 days to 07-30 (**measured**, psql) | holds |
| risk B3 `:36-38,97` | 3% daily limit, 6% static total limit, day-one distance "exactly 2.000 daily limits" | 6 / 3 = 1,500 / 750 (`:95`) = 2.000 (**measured**, by hand); the chapter cites no code by design | holds |
| ledger `:3666-3667` | `_TRADE_SOURCES = ("live", "backfill_vp")` | `backfill/seeder.py:38` | holds |
| ledger `:3880-3884` | SVI gate 0.145 on GC; `{{svi_gate}}` per product, 0.145 / 0.065 / 0.075 | `svi/config.py:58`; `gc-default.yaml:38`, `es-draft.yaml:41`, `nq-draft.yaml:41`; filled at `prompt_builder.py:292` | holds |
| ledger `:3664-3666` | the coverage query at `backfill/orchestrator.py:735-743` counts any row, synthetic included | those lines are now `data_coverage` end-stamp upkeep; the source-blind read is `_uncovered_trade_windows` (`:648-684`), selecting `TradeModel.ts` by instrument and time only (`:676-681`) | holds, anchor drifted |
| VP register D1, D3, D4, D14 (`:116-129`) | VPOC; naked and stacked VPOCs; HVN and LVN; prior day and week value | `analytics.py:22` `compute_poc`, `:38` `compute_value_area`; naked prior POCs `tracker.py:280`, `:595`, lookback 10 sessions `config.py:19`; `analytics.py:85` `compute_hvns`, `:137` `compute_lvns`; prior DAY value only, `tracker.py:261` `set_prior_day`, read by `signals/construction.py:57,62-63` and `liquidity/clustering.py:739-744` | computed, except stacked VPOCs and prior-week value |
| VP register D2, D5, D8, D9, D13 | 5/20/90-day VPOC; single prints; poor high and low; excess; composite profiles | no match in `indicators/volume_profile/` for `composite`, `weekly`, `multi-day`, `stacked` (one hit, a composite KEY at `repository.py:52`); none in `src/` for single prints, poor high or low, or excess outside prompt text | not computed (a grep zero, not proof of absence) |

Name collision: "single print" in `prompt_builder.py:1202,1216,2179,2191` means one large trade;
register D5 (`:120`) means a price touched in only one period of a profile.

### 2.3 Evidence for one reference against three (brief `:116-118`)

- **One value belongs to all three subjects.** The SVI gate is an indicator parameter
  (`svi/config.py:58`, the three templates) and a specialist prompt value (`{{svi_gate}}`,
  `prompt_builder.py:292`). While it had copies they diverged: ES and NQ `-default.yaml` copies
  against the templates, and a hardcoded 0.13 in the shared prompt (ledger `:3880-3885`,
  **observed**).
- **The existing audience split already copies facts, and each copy went stale on its own.** The
  thread map sits in the TOC (`:16-29`), ug-02 and dm-34 (`:131-144`) against one source
  (`gc.yaml:13-18`); VPIN in dm-11 against `svi/`; developing VA in C-037 against three templates.
- **Tables and features share keys.** Part 1's tables are named for the features that write them
  (`absorption_events`, `svi_metrics`, `staging_specialist_findings`, whose states come from
  `ai/specialists/contract.py:96`), so a data reference kept apart from the feature reference
  repeats every join key on both sides.
- **The manuals hold no code facts by contract** (both READMEs), so a reference sits beside them.
  Their code-dependent part is the 7 CODE claims in the trader register; 2 of the 4 checked are
  stale.
- **An indicator-only reference was tried**: `docs/indicator-suites-reference.md`, 89,594 bytes,
  never tracked, last written 08-20.

### 2.4 Evidence for generated against hand-written

Typed sources a generator would read (mechanism, anchors at base):

| source | anchor | yields |
|---|---|---|
| product templates | `config/templates/gc-default.yaml`, `es-draft.yaml`, `nq-draft.yaml`; derivation key `[family; GC anchor; confidence H/M/L]` at `es-draft.yaml:7` | every tuned value per product; the derivation tag is on 31 of 81 ES fields, 30 of 82 NQ, 3 of 61 GC (**measured**, earlier in this leg) |
| template dataclasses | `products/templates.py:44-113` (`AbsorptionTemplate` `:45`, `FlowAbsorptionTemplate` `:56`, `ConcentrationTemplate` `:69`, `SVITemplate` `:79`, `LargeTradesTemplate` `:103`, `HeatmapTemplate` `:113`); optional `regime_pressure_threshold` at `:89` | field names, types, what a product may override |
| indicator config dataclasses | `svi/config.py:58`; `volume_profile/config.py:10-19,46`; `liquidity/config.py:9` `HeatmapConfig` | defaults, which are the GC values |
| settings and enums | `config.py:25` `FeedMode`, `:31` `OptionsProvider`, `:216`, `:762`; precedence env, then template, then default | env names, modes, switches |
| delivery registry | `products/profiles.py:73` `DELIVERY_CATEGORIES` (unknown raises, `:248`); `config/profiles/*.yaml` `delivery.threads` | the live thread map per product |
| specialist contract | `ai/specialists/contract.py:96` `STATE_ENUMS` | every state a specialist may emit |
| fusion registry | `ai/specialists/fusion.py:28` `_FLOW_LEGS`, `:33` `_DIM_OF_KEY` | panel dimensions and which keys vote |
| prompt tokens | `prompt_builder.py:292` | which config values reach prompts |
| database catalog | Part 1 catalog query; compressed-chunk metadata | tables, columns, per-product counts and ranges |
| precedent | `tests/test_config_golden_snapshot.py:24` against `tests/fixtures/golden_config_gc.json`, drift message at `:246` | a rendered reference pinned by a test that fails on drift |

Only a person can write (observed across the families): why a value is what it is (ledger
`:3875-3879` for 0.145; GC carries 3 derivation tags); caveats learned by measurement (the six in
Part 1, none derivable from a type); edge results and doctrine (the ledger, both claims registers,
the chapters); market concepts (the VP register, where 5 of the 9 concepts checked have no code).

Drift of hand-written copies, from 2.2: of 12 code-facing checks, 6 are stale, 3 hold only with
drifted anchors and 3 hold as written. C-037 went stale ten days after verification. dm-10 took
five corrections when one change falsified them (`6aedcfc1`, 2026-08-20; `tasks/todo.md:2378`,
**observed**). Nothing under `tests/` or `scripts/` reads any 2.1 doc: the four hits for their
paths are comments citing the ledger (grep, **measured**). The golden snapshot, by contrast, is a
rendered reference that a test compares on every run (`tests/test_config_golden_snapshot.py:24,246`).
