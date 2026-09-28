# Post-deploy checks, 2026-09-28

Written 2026-09-28T07:34:05Z (pasted). Read-only. HEAD when written: `42a752a2`; the brief named
`c4ecb3e3`, and the tree moved while this ran. Deploy: one `scripts/deploy.ps1` run at `c21295ed`,
image `c21295ed-dirty` created 2026-09-28T07:04:52.573949806Z.

**Process-start boundary: 07:05:29Z.** ES and NQ started 07:05:29.2Z. GC ran the new image from
07:05:29Z and was recreated (D592) at 07:08:40.463Z. A row stamped between 07:05:00Z and 07:05:29Z
came from the old image; the 07:05:13Z GC FLOW_ABSORPTION gate row is one of them.

DB reads ran as `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`,
with each SQL file wrapped in `begin transaction read only; ... rollback;`. In-process checks piped
`pc-inproc.py` into `docker compose ... exec -T <svc> python -`. The scratchpad holds both files
(prefix `pc-`).

## FAIL

**Row 5, B7, clause "not handed to the UOA detector": FAIL.** The bridge's reconnect snapshot
frames are skipped on the per-symbol path and in the recorder, but they still reach the UOA
detector through the wildcard path, so every process start re-fires UOA on old prints.

- **Mechanism:** `src/booksmart/options/feeds/nats_options_feed.py:1844-1877`
  (`_on_wildcard_option_trade`) has no `_K_IS_SNAPSHOT` check. It forwards every parseable trade
  on a symbol that isn't per-symbol subscribed straight to `self._trade_callback`, which is the UOA
  detector. The per-symbol path at `:1746-1756` has the check and returns before the callback.
  `recorder/capture.py:494-502` has the check too, which is why storage is clean.
- **Measured** at 07:25:46Z and 07:26:26Z: rows in `public.uoa_events` written by the new image
  (`session_volume is not null`) are ES 7, of which 4 have whole-second stamps and 3 are stamped
  before 07:05:29Z, and GC 11, of which 5 have whole-second stamps and 1 is stamped before 07:05:29Z.
  A whole-second or pre-start stamp is the fingerprint of a restated print.
- **The repeats, paired with the originals:**

  | Symbol | Original print | Repeat on the new image |
  |---|---|---|
  | EWU6 P6400 | 01:47:07.443477Z, 25 lots, old-image UOA row (null session_volume) | 01:47:07Z whole-second, 25 lots, session_volume 25 |
  | OGZ6 P4000 | live print 06:59:07.096558Z, 20 lots, with its UOA row | BLOCK_TRADE 20 lots at 07:05:53Z, again at 07:08:48Z (once per GC process start) |
  | OG2V6 P4050 | no print since 2026-09-24 | BLOCK_TRADE 136 lots at 07:05:50Z, again at 07:08:51Z |
  | E4AU6 P7420 | 05:22:41.954Z, 35 lots | 07:00:00Z whole-second, 35 lots |

  Also whole-second on the new image: E4AU6 P7450 at 07:04:29Z (75 lots) and EWU6 P7150 at
  07:05:52Z (10 lots).
- **Control:** the pre-deploy hour 06:00Z to 07:00Z has 1 whole-second UOA row in 16.
- **Alternative not fully excluded:** the vendor might send some restatements unflagged. Against
  it, the feeds logged snapshot-skip counters at the same instants, and `options_trades` got 0
  whole-second rows in the same window (row 5, B7 storage, below). If the frames were unflagged,
  the recorder would have stored them too.
- **Not fixed**, per the brief. The fix shape is the per-symbol path's guard, copied into
  `_on_wildcard_option_trade` before the callback, pinned by a test that feeds a wildcard frame with
  key 26 set and asserts the UOA callback isn't called.

## Table

| Row | Check | Command | Output (trimmed) | Verdict |
|---|---|---|---|---|
| 1 (D608) FLOW_ABSORPTION arm | derived: gate side of each episode resolved after the process start | `pc-q6.sql` Q29: `pattern_episodes` joined to `ledger_gate_decisions` on `at = resolved_at`, by era (07:29:47Z; detail 07:30:04Z) | GCZ6 FLOW_ABSORPTION INVALIDATED side LONG, resolved 07:08:37.635Z by the new image, gate side SHORT (2 rows). Old image at 07:05:13.844Z: LONG filed LONG. Before the deploy: 7 LONG-on-LONG, 5 SHORT-on-SHORT | PASS |
| 1 (D608) LEVEL_RESOLUTION RESOLVED_HOLD arm | derived: same join | Q29 | no RESOLVED_HOLD episode resolved since 07:05:29Z; before: 3 LONG-on-LONG | NOT YET OBSERVABLE |
| 1 (D608) control | derived | Q30: LOADING_AGGRESSIVE, same join | stays on its own side in both eras | PASS |
| 1 (D608) in-process | derived | `pc-inproc.py` on booksmart (GC) | `_argues_for_the_other_side` present and called; log `episodes.ledger_priors` with `file_break_accept` true | PASS |
| 3 feed-age gate, wiring | derived | `pc-inproc.py` on all three | limit 60.0; `{}` returns None; None returns `age=unmeasured limit=60s`; 12 returns None; 75 returns `age=75s limit=60s`; `EpisodeEmissionService` has `feed_age_hold`: True; `main.py` wiring: True | PASS |
| 3 no-hold case | derived: age under 60, nothing held | Q24 `system_metrics` component `bridge`, metric `feed_age_seconds`; Q23, Q23b `signal_attempts` | latest ES 2.85, GC 0.85, NQ 1.50 (about 07:27Z); max since the deploy ES 6.36, GC 5.99, NQ 7.38. Holds ever (`error_message like '%limit=60s%'`): 0. ES episode emission EP280926LON1 saved at 07:28:00.29Z, not held. No `bridge_feed_stale` or `emission_held_feed_stale` log line | PASS |
| 3 hold arm | derived | Q23b | 0 holds; the age never exceeded 60 | NOT YET OBSERVABLE |
| 4 A1 on the wire | `options-fixes-a-2026-09-18.md:3384-3386` | bridge log, `pc-log2-*.txt` (captured 07:31:12Z) | `subscribe_options_by_underlying` underlying GCZ6 (Z is in GJMQVZ) at 07:05:53.32Z and 07:08:55.51Z, expirations including 20261027 and 20261124; `list_options` option_contracts OGX6, OGZ6 | PASS |
| 4 A1 in `options_trades` | `:3386-3388` | GC roots traded since 07:08:40Z against the prior 24 h | since the deploy: G1MV6, G1TV6, G1WV6, G2RV6, G5TU6, G5WU6, OG1V6, OGX6 (29), OGZ6 (29). Prior 24 h: OGZ6 only (310) | PASS |
| 4 A1 in `oi_daily` | `:3386-3388` | latest `oi_daily` observation for GC | last observation_date 2026-09-25, 95 rows, one expiration 2026-11-24. The cron `record_options_eod_oi` runs at 21:12Z (`main.py:4592-4627`) | NOT YET OBSERVABLE |
| 4 A1 missing-root report | CONTRACT item 1; predicted degraded at `:3467` | GC log | no "Options discovery returned no listings" warning; GC status connected=True at 07:08:55.779Z. Both requested roots (OGX6, OGZ6) came back, so the predicted degraded state did not occur | PASS |
| 4 A2 | CONTRACT item 2 | `options_snapshots.bucket_metrics->'all'->'hedging'` against `public.hedging_pressure` at the same fetch (07:33:55Z) | ES 07:25:37Z (new image): all-bucket oi_shift 0.2971, composite 0.2971; score 0.3686 against 0.3686. ES 05:38Z to 06:58Z (old image, 5 rows): all-bucket 0.0 against composite 0.3353, score about 0.32 against 0.37. GC: 0.0 both sides, before and after (not discriminating) | PASS |
| 4 A3 | CONTRACT item 3 | `pc-inproc.py` on all three | `SHORT_DATED_OTM` maps to `OTM` | PASS |
| 4 A4, A5 frontend | CONTRACT items 4, 5 | served bundle through `docker compose ... exec -T caddy` (07:31:02Z) | `index-7SeZmsjB.js` (mtime 07:04:27Z) contains ``toLocaleTimeString(`en-GB`,{hour12:!1,timeZone:`Africa/Harare`})``; `dist.rollback` lacks it. The A4 marker y wasn't checked in a browser | PASS (A5); A4 not observed live |
| 5 B1, B4 | CONTRACT B1, B4 | `pc-inproc.py` on all three | `trading_dte.py` present; no SKEW_SHIFT or UNUSUAL_RATIO in any `.py`; serializer map `['BLOCK_TRADE','SHORT_DATED_OTM','VOLUME_SPIKE']` | PASS |
| 5 B2 | CONTRACT B2 | GC `options_snapshots` | 07:06:19Z and 07:09:11Z: `pc_ratio` null, narrative "P/C ratio: unavailable (no call volume)". Control: numeric before the deploy (0.945 at 07:00:49Z; 1.25 at 04:00Z to 05:00Z) | PASS |
| 5 B7 storage | CONTRACT B7, burst shape at `options-fixes-b-2026-09-19.md:447`, counters at `:5001-5019` | Q7 whole-second `options_trades` rows 07:05Z to 07:12Z; feed and recorder logs | ES 136 rows, 0 whole-second; GC 29, 0; NQ 3, 0. Feed "Skipped option snapshot frame" GC (1) 07:08:55.853Z, (100) 07:08:55.896Z; ES (1) 07:05:53.591Z, (100) 07:05:53.616Z; NQ (1) 07:05:45.970Z. GC recorder (1) 07:08:56.574Z, (100) 07:08:57.513Z. ES and NQ recorders connected after their bursts (07:05:55.5Z, 07:05:46.65Z), so they logged no skip. Controls: GC restart 2026-09-18 19:04Z 173 of 173 whole-second; Sunday open 2026-09-27 22:00Z to 22:10Z ES 40 of 562 | PASS |
| 5 B7 UOA | CONTRACT B7 | Q12 to Q17 (`pc-q3.sql`, `pc-q4.sql`) | see FAIL above | **FAIL** |
| 5 B8 | CONTRACT B8, trigger at `:5049` | `uoa_events` since 07:05:29Z; trigger count; `alembic_version` | every new row carries `session_volume`: ES BLOCK_TRADE 2, SHORT_DATED_OTM 1, VOLUME_SPIKE 1; GC BLOCK_TRADE 8. Zero-OI rows: ratio null 7 of 7, `zero_oi_ratio_set` 0. D-B8d count 156621, all legacy rows, as expected. alembic 0048 (07:23:28Z) | PASS |
| 6 (D603) in-process | derived | `pc-inproc.py` | `STOP_SOURCE_MIN_SIZE` = `min_size`; `_EPS_TICKS` = 1e-06 | PASS |
| 6 (D603) live | CONTRACT anti-goal: constructed count must not fall | Q32, Q33 | no constructed signal since 07:05:29Z. Baseline: see the follow-ups below | NOT YET OBSERVABLE |
| 8 (D610) code live | derived | `pc-inproc.py`; Q21 `staging_mech_directives` | `_DIVERGENCE_WINDOWS` = ('5m','10m','15m','30m','1h'); SynthInputs field present; R3b in source. Panels since the deploy: ES COILING 1, GC BALANCE 2, NQ BALANCE 1; 4 of 4 carry `delta_divergent_timeframes`. Control, hour before: 3 panels, 0 carry it | PASS |
| 8 (D610) R3b, continuation count | `divergence-gate-2026-09-22.md:36-59`, `:600-624` | Q21, Q22 | `r3b_fired` 0; no continuation panel since the deploy | NOT YET OBSERVABLE |
| 9 (D611) | `placement-path-parse-plan.md:14-29`, criteria 5 and 6 | Q25, Q26 | only post-deploy LONG/SHORT is id 682 ESZ6 LONG 07:28:00.27Z, an episode emission (BREAK_ACCEPT, no `entry_price`), outside the placement path's scope. Criterion 6: 0. `archetype_construction` = `shadow` on all three, so the observer is active. Control: 0 of 50 constructed signals in the past week had a path | NOT YET OBSERVABLE (criterion 6 PASS) |
| 10 (D613) | derived | `build_hello` in-process on all three; served bundle | `market_hours` `{'tz': 'America/New_York', 'open': '18:00', 'close': '17:00', 'holidays': [9 dates, 2026-01-01 to 2026-12-25]}`, product_id GC, ES, NQ. `index-7SeZmsjB.js` contains `market_hours` twice, `dist.rollback` 0; caddy (started 07:05:33Z) serves `index.html` referencing it | PASS |
| D615 | derived | `pc-inproc.py` | `emission_decision` = `enforce` on ES, NQ and GC | PASS |
| all | derived | logs recaptured 07:31:12Z (GC 345 lines, ES 376, NQ 270) | 0 ERROR, 0 tracebacks. Warnings: calendar HTTP 429, and GC's startup snapshot-queue overflow, both present before the deploy | PASS |

Candles S3 isn't part of this check. Row 11 didn't ship.

## NOT YET OBSERVABLE: the later query and what healthy looks like

- **Row 4, A1 `oi_daily`, after 21:12Z today.**
  `select observation_date, count(*), min(expiration)::date, max(expiration)::date, count(distinct expiration) from booksmart_data.oi_daily where underlying like 'GC%' and observation_date >= '2026-09-28' group by 1;`
  Healthy: a 2026-09-28 row set with more than one expiration, including 2026-10-27 and the
  October weeklies, not only the single 2026-11-24 root the 2026-09-25 set carries. A zero means
  the cron hasn't run or the chain didn't reach it; check the GC log for `record_options_eod_oi`
  first.
- **Row 1, LEVEL_RESOLUTION RESOLVED_HOLD arm.** Re-run Q29 from `pc-q6.sql` with the era boundary
  moved to `resolved_at >= '2026-09-28 07:05:29+00'`. Healthy: a held LEVEL_RESOLUTION with episode
  side LONG has gate side SHORT (and the reverse), and the ledger changelog line reads
  "(LONG, counted for SHORT)". A LEVEL_RESOLUTION that didn't end on RESOLVED_HOLD stays on its own
  side.
- **Row 3, hold arm.**
  `select instrument, created_at, error_message from booksmart_data.signal_attempts where error_message like '%limit=60s%' order by created_at;`
  read beside
  `select instrument, time, value from public.system_metrics where component='bridge' and metric_name='feed_age_seconds' and value > 60 and time >= '2026-09-28 07:05:29+00' order by time;`
  Healthy: a hold row for each slot that ran while the age was above 60, and none while it was at or
  below 60. Both empty is healthy only while the second query is empty.
- **Row 6 (D603).** On constructed signals (`signal_type in ('LONG','SHORT') and payload ? 'entry_price'`)
  since 07:05:29Z: group by `payload->>'stop_source'`, and count `failed_gate = 'H4_RISK_UNDER_MIN_T1'`
  in `signal_attempts` per week. Healthy: `min_size` may appear, `atr` never appears on a signal
  without an ATR, GC's H4 refusals fall below the baseline of 20 in 7 days, and constructed signals
  per day don't fall below baseline. Baseline, constructed per day: 09-14 19, 09-15 4, 09-16 7,
  09-17 4, 09-18 3, 09-21 6, 09-22 10, 09-23 6, 09-24 6, 09-25 15, 09-27 4, 09-28 4 (before the
  deploy). Baseline `stop_source` over 7 days: `structure` ES 13, GC 14, NQ 23.
- **Row 8 (D610).** R3b:
  `select instrument, regime, generated_at, rules_fired from booksmart_data.staging_mech_directives where generated_at >= '2026-09-28 07:05:29+00' and regime in ('CONTINUATION_UP','CONTINUATION_DOWN') and inputs_json not like '%"delta_divergent_timeframes": []%' order by generated_at;`
  Healthy: continuation panels with non-empty divergence carry `R3b` in `rules_fired`. Forward
  test: continuation panels from 2026-09-28T07:05:29Z to 2026-10-05T07:05:29Z number at least 31
  (Q22 shape). Baseline per day: 09-14 3, 09-15 2, 09-16 6, 09-17 4, 09-18 3, 09-21 8, 09-22 9,
  09-23 8, 09-24 4, 09-25 13, 09-27 2, 09-28 5.
- **Row 9 (D611).** Q25 from `pc-q5.sql` with `and payload ? 'entry_price'` added and the boundary at
  07:05:29Z. Healthy: `has_path` true on each constructed signal, the path's low and high both equal
  the entry price, and `state` leaves `PENDING_ENTRY` within 60 minutes. Criterion 6 (Q26) stays 0.
- **Row 4, A4 marker.** Needs a browser on the options ladder: the zero-gamma marker sits between
  the two rows bracketing the zero-gamma price, or on an end row when the price is outside them.

## Writes this check needed and didn't run

- The deploy time into `tasks/options-reversal-2026-09-24.md` STATUS, which
  `tasks/options-fixes-b-2026-09-19.md` lines 158 and 205 ask for.
- A `docs/work-inventory.md` row for the B7 wildcard-path defect, and any D-row updates recording
  the verdicts above.
- The fix for the FAIL: out of scope for a read-only check.
