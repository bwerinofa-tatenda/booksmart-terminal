# P3 fixture probe: BREAK_ACCEPT and FLOW_ABSORPTION

Probe and capture report for the two new episode-detector fixtures. Companion
to `scripts/extract_stop_run_fixture.py` / `tests/fixtures/stop_run_reclaim_tape.json`.
Captured 2026-08-25 against production timescaledb (`docker compose --env-file
.env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`).

No verdicts are assigned anywhere in this document or in the fixtures. Every
table below is raw fact for the operator to judge.

## 1. Schema

```sql
SELECT table_schema, table_name FROM information_schema.tables
WHERE table_name IN ('flow_absorption_events','volume_profile_snapshots','minute_bars');
```

| table | schema |
|---|---|
| `minute_bars` | `public` |
| `volume_profile_snapshots` | `public` |
| `flow_absorption_events` | `booksmart_data` |

### `public.minute_bars`

| column | type |
|---|---|
| timestamp | timestamp with time zone |
| instrument | text |
| exchange | text |
| open, high, low, close | numeric |
| volume, bid_volume, ask_volume, num_trades | bigint |
| source | text |
| created_at | timestamp with time zone |

### `public.volume_profile_snapshots`

| column | type |
|---|---|
| date | date |
| instrument | text |
| poc_price | numeric |
| value_area_high | numeric |
| value_area_low | numeric |
| session_high, session_low | numeric |
| total_volume | bigint |
| price_buckets | jsonb |
| created_at | timestamp with time zone |

**Finding, stated plainly because the task described something this table does
not have.** There is no timestamp column and no intraday granularity at all—one
row per `(instrument, date)`. It is not "the value area published across
the session" in the sense of a series; it is the single value computed once,
at end of session. Traced into `src/booksmart/indicators/volume_profile/tracker.py`
and `src/booksmart/main.py:4688` (`reset_delta_session`): the row is written
by `volume_profile.snapshot(date=now.date(), instrument=...)` at the daily
session-reset trigger (21:00 UTC during DST, confirmed active for the whole
2026-08-04..08-24 sample), immediately before the tracker's bins are cleared
for the next session. So `date=D` covers trades from `D-1` 21:00 UTC through
`D` 21:00 UTC—the session that just ended, not calendar date `D`.

**Second finding, and the more important one.** The value area actually
judged against by the shipped `ValueAreaAcceptanceTracker`
(`indicators/volume_profile/acceptance.py`, wired in `tracker.py:91-93`) is
`_settled_value_area()`—the SAME session's bins, recomputed continuously as
of each minute close, gated by `min_occupied_bins=16`. That live, moving
quantity is never persisted; only the end-of-session settlement lands in this
table. `snapshot()` (tracker.py:393-414) also does **not** apply the
`min_occupied_bins` floor that `get_state()`/`_settled_value_area()` do, so a
session whose bin accumulator barely populated still persists a non-null,
sometimes degenerate, value area. See §3.3—this is not a hypothetical, it
happened twice in the 14-session sample.

### `booksmart_data.flow_absorption_events`

| column | type |
|---|---|
| id | bigint |
| ts | timestamp with time zone |
| instrument | text |
| detection_method | text |
| timeframe | text |
| window_seconds | double precision |
| side | text |
| returns_points | double precision |
| directional_return_points | double precision |
| returns_floor_points | double precision |
| delta | double precision |
| delta_threshold | double precision |
| ft_volume_total | double precision |
| originating_trade_id | text |
| signal_horizon | text |
| created_at | timestamp with time zone |

**Row count: 302. Date range: 2026-07-08 14:17:59 UTC to 2026-08-25 05:19:51
UTC.** Not empty—the fixture can exist.

Breakdown (instrument, detection_method, timeframe, side, count):

| instrument | method | timeframe | side | n |
|---|---|---|---|---|
| ESU6 | FLOW_DELTA | 10m | BUY | 1 |
| ESU6 | FLOW_DELTA | 10m | SELL | 4 |
| ESU6 | FLOW_DELTA | 5m | BUY | 9 |
| ESU6 | FLOW_DELTA | 5m | SELL | 8 |
| GCQ6 | FLOW_DELTA | 10m | BUY | 3 |
| GCQ6 | FLOW_DELTA | 10m | SELL | 4 |
| GCQ6 | FLOW_DELTA | 5m | BUY | 14 |
| GCQ6 | FLOW_DELTA | 5m | SELL | 22 |
| GCZ6 | FLOW_DELTA | 10m | BUY | 13 |
| GCZ6 | FLOW_DELTA | 10m | SELL | 20 |
| GCZ6 | FLOW_DELTA | 5m | BUY | 56 |
| GCZ6 | FLOW_DELTA | 5m | SELL | 73 |
| GCZ6 | LARGE_TRADE_FT | 5m | BUY | 6 |
| GCZ6 | LARGE_TRADE_FT | 5m | SELL | 6 |
| NQU6 | FLOW_DELTA | 10m | BUY | 5 |
| NQU6 | FLOW_DELTA | 10m | SELL | 2 |
| NQU6 | FLOW_DELTA | 5m | BUY | 24 |
| NQU6 | FLOW_DELTA | 5m | SELL | 16 |
| NQU6 | LARGE_TRADE_FT | 5m | BUY | 10 |
| NQU6 | LARGE_TRADE_FT | 5m | SELL | 6 |

Two independent `detection_method`s exist and both are populated:
`FLOW_DELTA` (263 rows, all four instruments) and `LARGE_TRADE_FT` (28 rows,
GCZ6 and NQU6 only—ESU6 and GCQ6 never triggered a large-trade
follow-through absorption in this sample). `side` is the aggressor's own
direction (traced in `indicators/absorption/flow_absorption.py`): `BUY` means
net buying pressure the market did not reward with an up move, `SELL` the
mirror. There is no separate `aggressor_side` column—unlike the
`sweep_events` model in the stop-run fixture, this table has one side field
and it already means aggressor.

## 2. BREAK_ACCEPT probe

### 2.1 Method

GC front month over the sample window is `GCZ6` throughout (its
`volume_profile_snapshots` rows run 2026-08-04 to 2026-08-24, 14 sessions;
`GCQ6` is the pre-roll contract and stops 2026-08-03). Session window for
date `D`: `[D-1 21:00 UTC, D 21:00 UTC)`, per §1. For each session, every
minute bar's close was classified `above` / `below` / inside against that
session's own persisted `value_area_low`/`value_area_high`, and consecutive
same-side closes were grouped into runs (gaps-and-islands over `LAG(side)`).
Thresholds used to judge promotion: `acceptance_min_closes=2`,
`acceptance_min_volume=150`—the `VolumeProfileConfig` dataclass defaults
(`indicators/volume_profile/config.py:33-34`); gold carries no
`for_gold()` override any more, so these are gold's live values.

```sql
-- session value areas
SELECT instrument, date, value_area_low AS val, value_area_high AS vah
FROM public.volume_profile_snapshots WHERE instrument = 'GCZ6';

-- runs (gaps-and-islands over close-vs-VA classification, per session)
WITH sess AS (...), bars AS (...), flags AS (...), lagged AS (...), grouped AS (...)
SELECT session_date, side, n_closes, run_volume, run_start, run_end, val, vah
FROM runs ORDER BY session_date, run_start;
```
(Full query in `scripts/extract_break_accept_fixture.py`'s history—the
grouping CTEs, not carried into the extraction script itself, which only
needs the four chosen windows.)

### 2.2 Session-level sanity: value-area width, volume, bucket count

| date | poc | VAL | VAH | VA width | session_high | session_low | total_volume (snapshot) | n_buckets |
|---|---|---|---|---|---|---|---|---|
| 2026-08-04 | 4120.0 | 4104.0 | 4132.0 | 28.0 | 4151.5 | 4098.2 | 50,188 | 28 |
| 2026-08-05 | 4224.0 | 4164.0 | 4298.0 | 134.0 | 4323.8 | 4121.6 | 81,394 | 77 |
| 2026-08-06 | 4302.0 | 4296.0 | 4304.0 | **8.0** | 4308.2 | 4293.6 | **1,676** | **8** |
| 2026-08-07 | 4400.0 | 4350.0 | 4432.0 | 82.0 | 4432.2 | 4288.0 | 109,370 | 73 |
| 2026-08-10 | 4406.0 | 4382.0 | 4410.0 | 28.0 | 4453.8 | 4373.9 | 62,977 | 39 |
| 2026-08-12 | 4468.0 | 4460.0 | 4494.0 | 34.0 | 4502.7 | 4421.4 | 101,988 | 41 |
| 2026-08-13 | 4406.0 | 4406.0 | 4406.0 | **0.0** | 4408.4 | 4403.9 | **1,093** | **3** |
| 2026-08-14 | 4430.0 | 4398.0 | 4450.0 | 52.0 | 4451.7 | 4365.5 | 100,885 | 44 |
| 2026-08-17 | 4452.0 | 4440.0 | 4472.0 | 32.0 | 4486.5 | 4422.3 | 88,471 | 33 |
| 2026-08-18 | 4450.0 | 4423.0 | 4492.0 | 69.0 | 4493.1 | 4383.3 | 108,978 | 111 |
| 2026-08-19 | 4410.0 | 4378.0 | 4480.0 | 102.0 | 4524.0 | 4378.0 | 115,524 | 147 |
| 2026-08-20 | 4550.0 | 4518.0 | 4558.0 | 40.0 | 4593.7 | 4506.0 | 102,058 | 89 |
| 2026-08-21 | 4640.0 | 4602.0 | 4665.0 | 63.0 | 4685.0 | 4565.5 | 126,233 | 120 |
| 2026-08-24 | 4700.0 | 4687.0 | 4722.0 | 35.0 | 4738.5 | 4651.8 | 176,699 | 87 |

2026-08-06 and 2026-08-13 stand out immediately: 3-8 occupied buckets against
28-147 everywhere else, and 2026-08-13's value area is a single price
(VAL == VAH == POC == 4406.0). Both are below the live `min_occupied_bins=16`
floor that would null them out in `get_state()`, but `snapshot()` does not
apply that floor, so both persisted anyway.

### 2.3 Finding: `volume_profile_snapshots.total_volume` never matches the session's actual bar volume

Checked by summing `public.minute_bars.volume` over each session's own
window and comparing to the persisted `total_volume`:

```sql
WITH sess AS (SELECT instrument, date, total_volume AS snap_total_volume, value_area_low, value_area_high
              FROM public.volume_profile_snapshots WHERE instrument = 'GCZ6'),
     bar_totals AS (SELECT s.date, sum(b.volume) AS bar_total_volume, count(*) AS n_bars,
                            count(*) FILTER (WHERE b.source='live') AS n_live,
                            count(*) FILTER (WHERE b.source='history') AS n_history
                     FROM sess s JOIN public.minute_bars b
                       ON b.instrument = s.instrument
                      AND b.timestamp >= (s.date::timestamp - interval '3 hours') AT TIME ZONE 'UTC'
                      AND b.timestamp <  (s.date::timestamp + interval '21 hours') AT TIME ZONE 'UTC'
                     GROUP BY s.date)
SELECT s.date, s.snap_total_volume, bt.bar_total_volume, bt.n_bars, bt.n_live, bt.n_history,
       round((s.snap_total_volume::numeric / NULLIF(bt.bar_total_volume,0)) * 100, 2) AS pct_of_bar_volume
FROM sess s JOIN bar_totals bt ON bt.date = s.date ORDER BY s.date;
```

| date | snapshot total_volume | minute_bars total volume | n_bars | n_live | n_history | snapshot as % of bar volume |
|---|---|---|---|---|---|---|
| 2026-08-04 | 50,188 | 107,692 | 1367 | 1087 | 280 | 46.60% |
| 2026-08-05 | 81,394 | 193,647 | 1378 | 1256 | 122 | 42.03% |
| 2026-08-06 | 1,676 | 151,887 | 1380 | 1380 | 0 | **1.10%** |
| 2026-08-07 | 109,370 | 167,173 | 1373 | 1184 | 189 | 65.42% |
| 2026-08-10 | 62,977 | 107,486 | 1379 | 1379 | 0 | 58.59% |
| 2026-08-12 | 101,988 | 134,856 | 1377 | 770 | 607 | 75.63% |
| 2026-08-13 | 1,093 | 122,238 | 1380 | 1227 | 153 | **0.89%** |
| 2026-08-14 | 100,885 | 118,229 | 1379 | 0 | 1379 | 85.33% |
| 2026-08-17 | 88,471 | 111,462 | 1380 | 0 | 1380 | 79.37% |
| 2026-08-18 | 108,978 | 121,518 | 1380 | 0 | 1380 | 89.68% |
| 2026-08-19 | 115,524 | 222,854 | 1379 | 0 | 1379 | 51.84% |
| 2026-08-20 | 102,058 | 166,239 | 1380 | 0 | 1380 | 61.39% |
| 2026-08-21 | 126,233 | 176,930 | 1380 | 0 | 1380 | 71.35% |
| 2026-08-24 | 176,699 | 182,760 | 1379 | 0 | 1379 | 96.68% |

**No session reaches 100%.** Coverage ranges 0.89% to 96.68%, with no
apparent relationship to `source` mix (2026-08-06 is 100% `live` bars and
still only 1.10%; 2026-08-14/17/18 are 100% `history` bars and reach
79-90%). The most plausible mechanism, from reading the tracker: `_bins`
(`VolumeProfileTracker`) is pure in-process state fed by `on_trade`, cleared
only by `reset_session`, with no backfill or replay path. A mid-session
process restart would silently truncate it to whatever traded after the
restart while `minute_bars`—populated on a separate, evidently more durable
path—keeps the full session. This is not fixed here: it is a
runtime defect in `src/booksmart/indicators/volume_profile/tracker.py`, out
of this task's file-scope (`config/`, `skills/`, and `src/` were not
touched, per the task's own constraint), and is flagged here as a finding
for follow-up, not resolved. **Practical consequence for this fixture:**
`2026-08-17` (79.37%) and `2026-08-24` (96.68%) are the best-covered
well-formed sessions available in the 14-session sample and are what the
chosen episodes use; treat the value area even in those two as "the closest
available to what actually traded," not as a guarantee.

### 2.4 Full run table (V1 acceptance + V2 rejection candidates, all 14 sessions)

Every contiguous run of same-side outside closes, all 14 GCZ6 sessions.
`n_closes >= 2` **and** `run_volume >= 150` is what the production thresholds
would promote; a single-close run followed by a side change is what would
invalidate before promotion. 2026-08-06 and 2026-08-13 are included for
completeness but excluded from consideration as V1/V2 sources (§2.2-2.3).

| session date | side | n_closes | run_volume | run_start (UTC) | run_end (UTC) | VAL | VAH |
|---|---|---|---|---|---|---|---|
| 2026-08-04 | below | 1 | 282 | 01:00 | 01:00 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 13 | 690 | 01:02 | 01:14 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 1 | 15 | 01:16 | 01:16 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 1 | 10 | 01:22 | 01:22 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 6 | 229 | 09:35 | 09:40 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 2 | 27 | 09:54 | 09:55 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 3 | 69 | 10:08 | 10:10 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 5 | 294 | 10:16 | 10:20 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 1 | 8 | 10:23 | 10:23 | 4104.0 | 4132.0 |
| 2026-08-04 | below | 2 | 59 | 10:42 | 10:43 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 7 | 2781 | 11:48 | 11:54 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 1 | 227 | 11:59 | 11:59 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 18 | 3722 | 12:34 | 12:51 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 1 | 51 | 12:55 | 12:55 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 419 | 50259 | 13:22 | 20:21 | 4104.0 | 4132.0 |
| 2026-08-04 | above | 35 | 435 | 20:25 | 20:59 | 4104.0 | 4132.0 |
| 2026-08-05 | below | 264 | 13090 | (08-04)22:00 | 02:24 | 4164.0 | 4298.0 |
| 2026-08-05 | below | 6 | 706 | 02:26 | 02:31 | 4164.0 | 4298.0 |
| 2026-08-05 | above | 1 | 240 | 14:28 | 14:28 | 4164.0 | 4298.0 |
| 2026-08-05 | above | 2 | 1079 | 14:30 | 14:31 | 4164.0 | 4298.0 |
| 2026-08-05 | above | 10 | 3193 | 14:43 | 14:52 | 4164.0 | 4298.0 |
| 2026-08-05 | above | 61 | 16606 | 14:55 | 15:55 | 4164.0 | 4298.0 |
| 2026-08-05 | above | 277 | 26339 | 16:23 | 20:59 | 4164.0 | 4298.0 |
| 2026-08-06 (degenerate, see §2.2) | above | 906 | 82599 | (08-05)22:00 | 13:05 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 3 | 3142 | 13:09 | 13:11 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 3 | 673 | 13:20 | 13:22 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 146 | 32743 | 13:27 | 15:52 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 8 | 3082 | 15:54 | 16:01 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 2 | 758 | 16:03 | 16:04 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 44 | 7717 | 16:11 | 16:54 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 10 | 970 | 17:52 | 18:01 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 28 | 926 | 18:04 | 18:31 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 18 | 961 | 19:01 | 19:18 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 2 | 140 | 19:20 | 19:21 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 1 | 197 | 19:28 | 19:28 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 1 | 61 | 19:30 | 19:30 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 1 | 23 | 19:33 | 19:33 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 6 | 283 | 19:40 | 19:45 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 20 | 1582 | 19:53 | 20:12 | 4296.0 | 4304.0 |
| 2026-08-06 | above | 1 | 53 | 20:15 | 20:15 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 4 | 221 | 20:42 | 20:45 | 4296.0 | 4304.0 |
| 2026-08-06 | below | 2 | 9 | 20:48 | 20:49 | 4296.0 | 4304.0 |
| 2026-08-07 | below | 514 | 31497 | (08-06)22:00 | 06:36 | 4350.0 | 4432.0 |
| 2026-08-07 | below | 2 | 437 | 06:49 | 06:50 | 4350.0 | 4432.0 |
| 2026-08-07 | below | 1 | 55 | 07:13 | 07:13 | 4350.0 | 4432.0 |
| 2026-08-07 | below | 1 | 84 | 07:16 | 07:16 | 4350.0 | 4432.0 |
| 2026-08-07 | below | 39 | 2848 | 07:22 | 08:00 | 4350.0 | 4432.0 |
| 2026-08-10 | below | 21 | 1967 | 01:29 | 01:49 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 7 | 300 | 01:52 | 01:58 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 2 | 79 | 02:01 | 02:02 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 2 | 84 | 02:05 | 02:06 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 4 | 255 | 02:53 | 02:56 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 19 | 547 | 02:58 | 03:16 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 1 | 170 | 03:18 | 03:18 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 3 | 539 | 05:51 | 05:53 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 30 | 1946 | 06:43 | 07:12 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 79 | 4496 | 07:14 | 08:32 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 5 | 1352 | 13:56 | 14:00 | 4382.0 | 4410.0 |
| 2026-08-10 | below | 2 | 281 | 14:04 | 14:05 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 247 | 14:45 | 14:45 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 442 | 15:07 | 15:07 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 136 | 15:18 | 15:18 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 2 | 179 | 15:20 | 15:21 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 97 | 15:28 | 15:28 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 82 | 15:31 | 15:31 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 2 | 185 | 15:35 | 15:36 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 80 | 15:38 | 15:38 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 1 | 93 | 15:40 | 15:40 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 2 | 90 | 15:42 | 15:43 | 4382.0 | 4410.0 |
| 2026-08-10 | above | 313 | 27305 | 15:47 | 20:59 | 4382.0 | 4410.0 |
| 2026-08-12 | below | 250 | 14693 | (08-11)22:00 | 02:12 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 1 | 148 | 02:15 | 02:15 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 9 | 622 | 02:31 | 02:39 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 27 | 998 | 04:10 | 04:36 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 6 | 318 | 04:38 | 04:43 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 3 | 125 | 04:54 | 04:56 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 95 | 6970 | 05:15 | 06:49 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 10 | 542 | 07:15 | 07:24 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 1 | 56 | 07:26 | 07:26 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 1 | 2903 | 12:30 | 12:30 | 4460.0 | 4494.0 |
| 2026-08-12 | above | 1 | 2550 | 12:43 | 12:43 | 4460.0 | 4494.0 |
| 2026-08-12 | above | 2 | 990 | 12:58 | 12:59 | 4460.0 | 4494.0 |
| 2026-08-12 | above | 1 | 257 | 14:12 | 14:12 | 4460.0 | 4494.0 |
| 2026-08-12 | above | 9 | 1670 | 14:16 | 14:24 | 4460.0 | 4494.0 |
| 2026-08-12 | above | 3 | 439 | 14:26 | 14:28 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 1 | 764 | 16:56 | 16:56 | 4460.0 | 4494.0 |
| 2026-08-12 | below | 8 | 717 | 17:58 | 18:05 | 4460.0 | 4494.0 |
| 2026-08-13 (degenerate, see §2.2) | above | 1273 | 117056 | (08-12)22:00 | 19:12 | 4406.0 | 4406.0 |
| 2026-08-13 | plus 24 more sub-minute-scale flip runs 19:13-20:59, all against VAL=VAH=4406.0 (omitted—see §2.2, this session is not a candidate) | | | | | | |
| 2026-08-14 | below | 3 | 419 | 00:29 | 00:31 | 4398.0 | 4450.0 |
| 2026-08-14 | below | 432 | 31239 | 00:37 | 07:48 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 5 | 1723 | 13:36 | 13:40 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 4 | 844 | 13:42 | 13:45 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 1 | 367 | 14:12 | 14:12 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 1 | 222 | 14:25 | 14:25 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 1 | 425 | 15:13 | 15:13 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 2 | 244 | 15:47 | 15:48 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 1 | 43 | 15:51 | 15:51 | 4398.0 | 4450.0 |
| 2026-08-14 | above | 3 | 736 | 16:00 | 16:02 | 4398.0 | 4450.0 |
| 2026-08-17 | below | 56 | 2197 | (08-16)22:00 | 22:55 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 2 | 210 | 23:00 | 23:01 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 73 | 3242 | 23:04 | 00:16 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 1 | 67 | 00:19 | 00:19 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 16 | 2855 | 12:36 | 12:51 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 1 | 121 | 12:53 | 12:53 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 1 | 123 | 13:02 | 13:02 | 4440.0 | 4472.0 |
| 2026-08-17 | below | 2 | 233 | 13:15 | 13:16 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 190 | 23476 | 14:17 | 17:26 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 2 | 1035 | 17:29 | 17:30 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 7 | 916 | 17:32 | 17:38 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 15 | 882 | 17:42 | 17:56 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 4 | 457 | 18:16 | 18:19 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 5 | 205 | 19:23 | 19:27 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 2 | 102 | 19:34 | 19:35 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 4 | 95 | 19:37 | 19:40 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 45 | 1850 | 19:42 | 20:26 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 1 | 20 | 20:42 | 20:42 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 4 | 50 | 20:44 | 20:47 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 2 | 30 | 20:50 | 20:51 | 4440.0 | 4472.0 |
| 2026-08-17 | above | 6 | 121 | 20:54 | 20:59 | 4440.0 | 4472.0 |
| 2026-08-18 | below | 1 | 1591 | 14:59 | 14:59 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 54 | 13270 | 15:09 | 16:02 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 1 | 56 | 16:06 | 16:06 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 5 | 414 | 16:15 | 16:19 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 15 | 1091 | 16:26 | 16:40 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 12 | 767 | 16:42 | 16:53 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 20 | 1171 | 16:55 | 17:14 | 4423.0 | 4492.0 |
| 2026-08-18 | below | 224 | 16139 | 17:16 | 20:59 | 4423.0 | 4492.0 |
| 2026-08-19 | above | 486 | 140933 | 12:53 | 20:59 | 4378.0 | 4480.0 |
| 2026-08-20 | above | 181 | 9621 | (08-19)22:00 | 01:00 | 4518.0 | 4558.0 |
| 2026-08-20 | above | 5 | 655 | 01:20 | 01:24 | 4518.0 | 4558.0 |
| 2026-08-20 | above | 3 | 368 | 01:28 | 01:30 | 4518.0 | 4558.0 |
| 2026-08-20 | below | 12 | 5722 | 12:00 | 12:11 | 4518.0 | 4558.0 |
| 2026-08-20 | below | 1 | 366 | 12:20 | 12:20 | 4518.0 | 4558.0 |
| 2026-08-20 | below | 14 | 3587 | 12:25 | 12:38 | 4518.0 | 4558.0 |
| 2026-08-20 | below | 1 | 236 | 12:42 | 12:42 | 4518.0 | 4558.0 |
| 2026-08-20 | above | 374 | 57618 | 14:46 | 20:59 | 4518.0 | 4558.0 |
| 2026-08-21 | below | 386 | 25036 | (08-20)22:00 | 04:25 | 4602.0 | 4665.0 |
| 2026-08-21 | below | 77 | 4715 | 04:32 | 05:48 | 4602.0 | 4665.0 |
| 2026-08-21 | below | 1 | 82 | 05:50 | 05:50 | 4602.0 | 4665.0 |
| 2026-08-21 | above | 306 | 36513 | 15:41 | 20:46 | 4602.0 | 4665.0 |
| 2026-08-24 | below | 125 | 7392 | (08-23)22:00 | 00:04 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 42 | 6022 | 00:19 | 01:00 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 54 | 6288 | 01:02 | 01:55 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 1 | 326 | 02:00 | 02:00 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 2 | 558 | 02:48 | 02:49 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 1 | 255 | 08:29 | 08:29 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 2 | 1632 | 11:37 | 11:38 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 1 | 526 | 12:41 | 12:41 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 6 | 885 | 12:51 | 12:56 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 43 | 10186 | 13:01 | 13:43 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 6 | 2018 | 13:46 | 13:51 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 3 | 1004 | 13:54 | 13:56 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 1 | 293 | 14:01 | 14:01 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 6 | 1367 | 14:05 | 14:10 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 2 | 494 | 14:13 | 14:14 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 31 | 5537 | 14:19 | 14:49 | 4687.0 | 4722.0 |
| 2026-08-24 | above | 48 | 9009 | 14:53 | 15:40 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 1 | 681 | 18:08 | 18:08 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 2 | 246 | 18:18 | 18:19 | 4687.0 | 4722.0 |
| 2026-08-24 | below | 3 | 405 | 18:37 | 18:39 | 4687.0 | 4722.0 |

**V3 (NULL/absent value area):** zero rows in `volume_profile_snapshots` have
a NULL `value_area_low`/`value_area_high`—14/14 non-null. The related
phenomenon that does exist and is arguably worse (§2.2-2.3) is a
non-null-but-degenerate value area on 2 of 14 sessions.

### 2.5 Chosen episodes

Four, two sessions, both sides, both verdicts the task defines (this
detector has no EXPIRED path per the task description—only PROMOTED and
INVALIDATED are asked for):

| name | session | side | window (UTC) | shape |
|---|---|---|---|---|
| `gcz6-2026-08-24-below-open` | 2026-08-24 (VAL 4687 / VAH 4722, 96.68% coverage) | below | 2026-08-23 21:58 - 22:30 | session opens outside at the first bar (22:00 close 4682.6), 2nd close (22:01, 4669.3) crosses both thresholds (2 closes, cumulative volume 579 >= 150); no "inside" lead-in exists because the excursion is present from bar 1 of the session |
| `gcz6-2026-08-24-below-reject` | 2026-08-24 | below | 2026-08-24 01:57 - 02:05 | inside 01:57-01:59, single outside close 02:00 (4686.2, vol 326), back inside 02:01 (4688.4)—never reaches a 2nd close |
| `gcz6-2026-08-17-above-open` | 2026-08-17 (VAL 4440 / VAH 4472, 79.37% coverage) | above | 2026-08-17 14:10 - 14:45 | inside 14:10-14:16 (7 bars), breaks out 14:17 (4473.1), 2nd close 14:18 (4474.2, cumulative volume 2015 >= 150) promotes, stays above through 14:45 |
| `gcz6-2026-08-17-below-reject` | 2026-08-17 | below | 2026-08-17 00:17 - 00:25 | inside 00:17-00:18, single outside close 00:19 (4439.9, vol 67), back inside 00:20 (4443.2)—never reaches a 2nd close |

Per-minute detail for all four (closes, volume, source) is what
`scripts/extract_break_accept_fixture.py` captured verbatim into
`tests/fixtures/break_accept_tape.json`—see §4 for bar counts. All 85
captured bars carry `source = 'history'`.

## 3. FLOW_ABSORPTION probe

### 3.1 Method

`directional_return_points` on the stored row is a TRAILING measure (over
the event's own `window_seconds`, ending at `ts`) and every row satisfies
`directional_return_points < returns_floor_points` by construction—that is
the detector's own firing condition, traced in
`indicators/absorption/flow_absorption.py:129-132` (FLOW_DELTA) and `:220-223`
(LARGE_TRADE_FT). It cannot be reused to judge follow-through; a new,
FORWARD measure was computed from `public.minute_bars`:

```sql
WITH ev AS (SELECT id, ts, instrument, detection_method, timeframe, side,
                   returns_floor_points, date_trunc('minute', ts) AS m0
            FROM booksmart_data.flow_absorption_events),
     b0 AS (... bar at m0 ...), b5 AS (... bar at m0 + 5 minutes ...)
SELECT ..., round(((b5.close_5 - b0.close_0) * (CASE WHEN side='BUY' THEN 1 ELSE -1 END))::numeric, 4) AS fwd5_directional
FROM ev JOIN b0 ... JOIN b5 ...;
```

`fwd5_directional = (close at event-minute+5 - close at event-minute) *
(+1 if side=BUY else -1)`, classified against each event's own
`returns_floor_points`:

- **F1 (against the aggressor):** `fwd5_directional <= -returns_floor_points`
- **F2 (with the aggressor):** `fwd5_directional >= +returns_floor_points`
- **F3 (neither):** otherwise

Zero of the 302 events were missing a bar at 0/+1/+5 minutes — `minute_bars`
has no gap around any of these dates. `public.trades` was not touched.

### 3.2 Bucket population

| bucket | FLOW_DELTA | LARGE_TRADE_FT | total |
|---|---|---|---|
| F1 (against) | 35 | 5 | 40 |
| F2 (with) | 21 | 2 | 23 |
| F3 (neither) | 218 | 21 | 239 |
| **total** | **274** | **28** | **302** |

### 3.3 F1—against the aggressor (all 40)

| id | ts (UTC) | instrument | method | tf | side | floor | close@0 | close@+1 | close@+5 | fwd5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 65 | 2026-07-31 14:16:11 | NQU6 | FLOW_DELTA | 5m | SELL | 30 | 28111.50 | 28136.75 | 28203.75 | -92.25 |
| 197 | 2026-08-13 13:30:02 | NQU6 | FLOW_DELTA | 5m | SELL | 30 | 29893.00 | 29872.00 | 29980.00 | -87.00 |
| 67 | 2026-07-31 14:45:46 | NQU6 | FLOW_DELTA | 5m | SELL | 30 | 28250.50 | 28274.75 | 28327.00 | -76.50 |
| 187 | 2026-08-12 13:30:43 | NQU6 | FLOW_DELTA | 10m | BUY | 60 | 29975.00 | 29929.50 | 29898.75 | -76.25 |
| 186 | 2026-08-12 13:28:54 | NQU6 | FLOW_DELTA | 5m | BUY | 30 | 29984.50 | 29991.25 | 29908.50 | -76.00 |
| 71 | 2026-07-31 17:37:07 | NQU6 | FLOW_DELTA | 5m | BUY | 30 | 28498.50 | 28479.00 | 28447.50 | -51.00 |
| 118 | 2026-08-07 12:29:47 | GCZ6 | FLOW_DELTA | 10m | SELL | 10 | 4370.80 | 4414.40 | 4419.80 | -49.00 |
| 117 | 2026-08-07 12:28:29 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4374.40 | 4370.80 | 4416.50 | -42.10 |
| 43 | 2026-07-24 11:58:52 | NQU6 | FLOW_DELTA | 5m | BUY | 30 | 28674.25 | 28680.50 | 28641.00 | -33.25 |
| 361 | 2026-08-25 03:04:55 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4679.50 | 4684.80 | 4690.90 | -11.40 |
| 178 | 2026-08-12 12:38:09 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4484.50 | 4489.20 | 4494.60 | -10.10 |
| 319 | 2026-08-21 09:18:02 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4654.00 | 4650.70 | 4643.90 | -10.10 |
| 345 | 2026-08-24 13:44:58 | ESU6 | FLOW_DELTA | 10m | SELL | 8 | 7656.00 | 7658.00 | 7665.75 | -9.75 |
| 350 | 2026-08-25 00:00:26 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4745.90 | 4742.40 | 4736.20 | -9.70 |
| 57 | 2026-07-29 14:57:35 | ESU6 | FLOW_DELTA | 10m | SELL | 8 | 7399.50 | 7402.50 | 7408.75 | -9.25 |
| 326 | 2026-08-21 12:32:49 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4635.90 | 4635.40 | 4626.70 | -9.20 |
| 230 | 2026-08-17 10:26:33 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4449.70 | 4449.20 | 4458.50 | -8.80 |
| 9 | 2026-07-09 06:00:14 | GCQ6 | FLOW_DELTA | 5m | BUY | 5 | 4108.50 | 4103.60 | 4100.10 | -8.40 |
| 213 | 2026-08-14 12:31:23 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4443.70 | 4440.00 | 4435.60 | -8.10 |
| 119 | 2026-08-07 12:36:48 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4419.40 | 4416.40 | 4427.30 | -7.90 |
| 23 | 2026-07-21 12:43:42 | GCQ6 | FLOW_DELTA | 5m | SELL | 5 | 4056.50 | 4058.00 | 4064.30 | -7.80 |
| 332 | 2026-08-21 12:57:15 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4633.00 | 4633.70 | 4640.70 | -7.70 |
| 99 | 2026-08-06 13:25:00 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4299.70 | 4302.90 | 4307.20 | -7.50 |
| 101 | 2026-08-07 05:06:25 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4321.90 | 4321.00 | 4329.00 | -7.10 |
| 180 | 2026-08-12 12:44:59 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4488.30 | 4482.90 | 4481.30 | -7.00 |
| 244 | 2026-08-17 17:40:01 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4469.50 | 4470.30 | 4476.30 | -6.80 |
| 93 | 2026-08-05 12:11:20 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4257.50 | 4258.90 | 4263.90 | -6.40 |
| 305 | 2026-08-21 05:58:27 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4611.20 | 4610.10 | 4605.00 | -6.20 |
| 108 | 2026-08-07 08:33:52 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4370.50 | 4373.20 | 4364.60 | -5.90 |
| 55 | 2026-07-28 15:26:16 | ESU6 | FLOW_DELTA | 5m | BUY | 4 | 7475.25 | 7470.75 | 7469.50 | -5.75 |
| 342 | 2026-08-24 13:25:40 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4728.00 | 4729.50 | 4733.50 | -5.50 |
| 89 | 2026-08-05 11:33:01 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4240.30 | 4240.30 | 4245.50 | -5.20 |
| 217 | 2026-08-14 15:13:39 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4450.60 | 4449.90 | 4445.40 | -5.20 |
| 253 | 2026-08-18 07:34:54 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4453.00 | 4454.90 | 4458.00 | -5.00 |
| 310 | 2026-08-21 06:44:55 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4619.50 | 4620.10 | 4624.50 | -5.00 |
| 72 | 2026-08-03 13:53:57 | NQU6 | LARGE_TRADE_FT | 5m | SELL | 30 | 28522.00 | 28523.50 | 28604.25 | -82.25 |
| 334 | 2026-08-21 13:31:04 | NQU6 | LARGE_TRADE_FT | 5m | BUY | 30 | 29401.75 | 29376.50 | 29345.00 | -56.75 |
| 98 | 2026-08-05 20:09:57 | NQU6 | LARGE_TRADE_FT | 5m | SELL | 30 | 29563.75 | 29590.00 | 29604.75 | -41.00 |
| 247 | 2026-08-17 18:29:08 | GCZ6 | LARGE_TRADE_FT | 5m | BUY | 5 | 4463.20 | 4462.00 | 4456.60 | -6.60 |
| 88 | 2026-08-05 11:32:15 | GCZ6 | LARGE_TRADE_FT | 5m | SELL | 5 | 4239.70 | 4240.30 | 4245.80 | -6.10 |

Note id 310 (2026-08-21 06:44:55, GCZ6, SELL) is the same second, same
instrument, as sweep 1714 in the stop-run fixture
(`2026-08-21T06:44:55.536189`)—very likely the same underlying market event
seen by two different detectors.

### 3.4 F2—with the aggressor (all 23)

| id | ts (UTC) | instrument | method | tf | side | floor | close@0 | close@+1 | close@+5 | fwd5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 353 | 2026-08-25 01:48:54 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4730.20 | 4731.60 | 4725.00 | 5.20 |
| 163 | 2026-08-10 04:16:09 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4391.60 | 4391.70 | 4396.90 | 5.30 |
| 314 | 2026-08-21 08:17:22 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4627.20 | 4626.50 | 4632.70 | 5.50 |
| 165 | 2026-08-10 05:47:17 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4405.40 | 4406.40 | 4411.20 | 5.80 |
| 56 | 2026-07-29 14:52:29 | ESU6 | FLOW_DELTA | 5m | SELL | 4 | 7405.50 | 7407.00 | 7399.50 | 6.00 |
| 336 | 2026-08-24 00:05:09 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4688.00 | 4691.50 | 4694.30 | 6.30 |
| 96 | 2026-08-05 12:36:03 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4263.40 | 4261.30 | 4256.60 | 6.80 |
| 208 | 2026-08-14 01:06:58 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4388.10 | 4386.70 | 4381.00 | 7.10 |
| 166 | 2026-08-10 06:38:15 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4406.20 | 4408.20 | 4413.80 | 7.60 |
| 38 | 2026-07-23 13:04:05 | GCQ6 | FLOW_DELTA | 5m | SELL | 5 | 4058.30 | 4055.30 | 4049.60 | 8.70 |
| 354 | 2026-08-25 01:49:14 | GCZ6 | FLOW_DELTA | 10m | SELL | 10 | 4731.60 | 4724.40 | 4721.40 | 10.20 |
| 329 | 2026-08-21 12:40:38 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4623.30 | 4628.00 | 4633.60 | 10.30 |
| 2 | 2026-07-08 14:40:59 | GCQ6 | FLOW_DELTA | 5m | SELL | 5 | 4059.50 | 4059.00 | 4048.40 | 11.10 |
| 3 | 2026-07-08 14:41:55 | GCQ6 | FLOW_DELTA | 10m | SELL | 10 | 4059.00 | 4054.60 | 4046.70 | 12.30 |
| 176 | 2026-08-12 12:31:40 | GCZ6 | FLOW_DELTA | 10m | BUY | 10 | 4468.20 | 4476.90 | 4480.90 | 12.70 |
| 175 | 2026-08-12 12:31:22 | GCZ6 | FLOW_DELTA | 5m | BUY | 5 | 4468.20 | 4476.90 | 4480.90 | 12.70 |
| 170 | 2026-08-11 05:26:12 | GCZ6 | FLOW_DELTA | 5m | SELL | 5 | 4452.30 | 4452.80 | 4437.20 | 15.10 |
| 294 | 2026-08-18 18:16:04 | NQU6 | FLOW_DELTA | 5m | BUY | 30 | 29579.75 | 29584.50 | 29611.50 | 31.75 |
| 68 | 2026-07-31 14:58:03 | NQU6 | FLOW_DELTA | 5m | SELL | 30 | 28321.50 | 28307.50 | 28288.25 | 33.25 |
| 44 | 2026-07-24 15:19:52 | NQU6 | FLOW_DELTA | 5m | BUY | 30 | 28463.75 | 28499.25 | 28501.25 | 37.50 |
| 200 | 2026-08-13 15:27:42 | NQU6 | FLOW_DELTA | 5m | SELL | 30 | 30208.50 | 30184.00 | 30170.00 | 38.50 |
| 355 | 2026-08-25 01:51:38 | GCZ6 | LARGE_TRADE_FT | 5m | SELL | 5 | 4725.70 | 4726.50 | 4719.00 | 6.70 |
| 177 | 2026-08-12 12:35:03 | GCZ6 | LARGE_TRADE_FT | 5m | BUY | 5 | 4476.00 | 4480.90 | 4489.10 | 13.10 |

### 3.5 F3—neither (sample: all 21 LARGE_TRADE_FT + 41 of 218 FLOW_DELTA; full count 239)

All 21 LARGE_TRADE_FT F3 rows:

| id | ts (UTC) | instrument | side | floor | close@0 | close@+1 | close@+5 | fwd5 |
|---|---|---|---|---|---|---|---|---|
| 63 | 2026-07-30 14:06:51 | NQU6 | BUY | 30 | 28131.00 | 28106.00 | 28104.75 | -26.25 |
| 344 | 2026-08-24 13:33:19 | NQU6 | BUY | 30 | 29099.25 | 29112.75 | 29075.50 | -23.75 |
| 301 | 2026-08-19 00:06:40 | NQU6 | BUY | 30 | 29483.75 | 29493.25 | 29461.75 | -22.00 |
| 222 | 2026-08-14 20:00:57 | NQU6 | BUY | 30 | 30150.00 | 30145.75 | 30139.50 | -10.50 |
| 191 | 2026-08-12 19:47:31 | NQU6 | BUY | 30 | 29857.00 | 29864.25 | 29852.00 | -5.00 |
| 311 | 2026-08-21 06:47:35 | GCZ6 | SELL | 5 | 4620.50 | 4623.20 | 4623.40 | -2.90 |
| 121 | 2026-08-07 12:45:20 | GCZ6 | BUY | 5 | 4430.80 | 4431.20 | 4429.00 | -1.80 |
| 77 | 2026-08-04 08:08:46 | GCZ6 | BUY | 5 | 4126.30 | 4126.00 | 4125.40 | -0.90 |
| 70 | 2026-07-31 15:03:04 | NQU6 | SELL | 30 | 28288.25 | 28321.75 | 28289.00 | 0.75 |
| 79 | 2026-08-04 12:45:30 | GCZ6 | SELL | 5 | 4133.90 | 4134.30 | 4133.60 | 0.30 |
| 114 | 2026-08-07 12:04:50 | GCZ6 | SELL | 5 | 4378.70 | 4376.40 | 4378.00 | 0.70 |
| 328 | 2026-08-21 12:37:57 | GCZ6 | BUY | 5 | 4626.70 | 4625.00 | 4629.40 | 2.70 |
| 341 | 2026-08-24 08:34:42 | GCZ6 | BUY | 5 | 4689.80 | 4689.50 | 4693.10 | 3.30 |
| 61 | 2026-07-30 13:13:23 | NQU6 | SELL | 30 | 27854.50 | 27840.00 | 27851.00 | 3.50 |
| 348 | 2026-08-24 16:03:09 | GCZ6 | SELL | 5 | 4716.80 | 4715.80 | 4712.40 | 4.40 |
| 258 | 2026-08-18 13:29:58 | NQU6 | SELL | 30 | 29690.75 | 29714.25 | 29685.25 | 5.50 |
| 347 | 2026-08-24 15:40:15 | NQU6 | BUY | 30 | 29176.00 | 29178.75 | 29184.75 | 8.75 |
| 221 | 2026-08-14 19:54:37 | NQU6 | BUY | 30 | 30126.25 | 30117.75 | 30144.50 | 18.25 |
| 346 | 2026-08-24 13:49:29 | NQU6 | BUY | 30 | 28990.75 | 28990.50 | 29009.00 | 18.25 |
| 252 | 2026-08-18 01:58:24 | NQU6 | BUY | 30 | 29989.00 | 30011.50 | 30010.25 | 21.25 |
| 58 | 2026-07-30 13:06:43 | NQU6 | SELL | 30 | 27854.25 | 27851.25 | 27832.00 | 22.25 |

FLOW_DELTA F3 (41 of 218—the query in §3.1 is reproducible for the rest):

| id | ts (UTC) | instrument | tf | side | floor | close@0 | close@+1 | close@+5 | fwd5 |
|---|---|---|---|---|---|---|---|---|---|
| 300 | 2026-08-19 00:06:39 | NQU6 | 5m | BUY | 30 | 29483.75 | 29493.25 | 29461.75 | -22.00 |
| 29 | 2026-07-22 12:57:18 | NQU6 | 5m | SELL | 30 | 29015.25 | 29017.25 | 29034.00 | -18.75 |
| 296 | 2026-08-18 19:46:18 | NQU6 | 5m | BUY | 30 | 29602.75 | 29592.25 | 29584.25 | -18.50 |
| 232 | 2026-08-17 13:23:06 | NQU6 | 5m | SELL | 30 | 30206.00 | 30209.75 | 30221.75 | -15.75 |
| 69 | 2026-07-31 14:59:38 | NQU6 | 10m | SELL | 60 | 28307.50 | 28285.75 | 28321.75 | -14.25 |
| 299 | 2026-08-19 00:01:39 | NQU6 | 5m | SELL | 30 | 29470.00 | 29488.00 | 29483.75 | -13.75 |
| 64 | 2026-07-31 13:50:36 | NQU6 | 5m | SELL | 30 | 28348.00 | 28390.75 | 28361.75 | -13.75 |
| 66 | 2026-07-31 14:29:07 | NQU6 | 5m | BUY | 30 | 28249.75 | 28255.75 | 28237.00 | -12.75 |
| 188 | 2026-08-12 14:31:10 | NQU6 | 5m | SELL | 30 | 29886.75 | 29884.25 | 29898.75 | -12.00 |
| 223 | 2026-08-14 20:00:06 | NQU6 | 10m | BUY | 60 | 30150.00 | 30145.75 | 30139.50 | -10.50 |
| 105 | 2026-08-07 06:29:44 | NQU6 | 5m | BUY | 30 | 29580.50 | 29575.75 | 29570.75 | -9.75 |
| 236 | 2026-08-17 15:04:24 | NQU6 | 10m | BUY | 60 | 30269.00 | 30273.25 | 30259.25 | -9.75 |
| 235 | 2026-08-17 15:04:22 | NQU6 | 5m | BUY | 30 | 30269.00 | 30273.25 | 30259.25 | -9.75 |
| 239 | 2026-08-17 15:43:15 | NQU6 | 5m | SELL | 30 | 30216.25 | 30227.50 | 30225.50 | -9.25 |
| 327 | 2026-08-21 12:32:49 | GCZ6 | 10m | BUY | 10 | 4635.90 | 4635.40 | 4626.70 | -9.20 |
| 292 | 2026-08-18 16:38:31 | NQU6 | 5m | BUY | 30 | 29631.25 | 29633.75 | 29623.00 | -8.25 |
| 199 | 2026-08-13 14:12:22 | GCZ6 | 10m | SELL | 10 | 4426.90 | 4428.50 | 4434.00 | -7.10 |
| 224 | 2026-08-14 20:01:17 | NQU6 | 5m | BUY | 30 | 30145.75 | 30141.00 | 30139.50 | -6.25 |
| 24 | 2026-07-21 12:44:00 | GCQ6 | 10m | SELL | 10 | 4058.00 | 4059.70 | 4064.20 | -6.20 |
| 102 | 2026-08-07 05:08:52 | NQU6 | 5m | BUY | 30 | 29554.25 | 29541.75 | 29548.25 | -6.00 |
| 220 | 2026-08-14 19:50:06 | NQU6 | 10m | BUY | 60 | 30123.50 | 30125.25 | 30117.75 | -5.75 |
| 80 | 2026-08-04 20:05:26 | ESU6 | 10m | BUY | 8 | 7779.75 | 7778.50 | 7774.50 | -5.25 |
| 190 | 2026-08-12 19:47:16 | NQU6 | 5m | BUY | 30 | 29857.00 | 29864.25 | 29852.00 | -5.00 |
| 196 | 2026-08-13 12:35:23 | GCZ6 | 5m | BUY | 5 | 4447.70 | 4445.00 | 4443.10 | -4.60 |
| 298 | 2026-08-18 19:57:17 | GCZ6 | 10m | SELL | 10 | 4395.90 | 4398.80 | 4400.40 | -4.50 |
| 53 | 2026-07-28 09:57:42 | GCQ6 | 5m | SELL | 5 | 4020.60 | 4022.90 | 4025.00 | -4.40 |
| 54 | 2026-07-28 09:57:42 | GCQ6 | 10m | SELL | 10 | 4020.60 | 4022.90 | 4025.00 | -4.40 |
| 351 | 2026-08-25 01:23:15 | GCZ6 | 5m | SELL | 5 | 4724.30 | 4723.50 | 4728.60 | -4.30 |
| 169 | 2026-08-11 01:01:48 | GCZ6 | 5m | SELL | 5 | 4458.80 | 4454.40 | 4463.10 | -4.30 |
| 359 | 2026-08-25 02:51:36 | GCZ6 | 5m | SELL | 5 | 4678.40 | 4680.90 | 4682.20 | -3.80 |
| 349 | 2026-08-24 23:50:42 | GCZ6 | 5m | BUY | 5 | 4738.90 | 4735.60 | 4735.20 | -3.70 |
| 245 | 2026-08-17 18:24:34 | GCZ6 | 5m | BUY | 5 | 4466.80 | 4465.60 | 4463.20 | -3.60 |
| 161 | 2026-08-10 01:29:55 | GCZ6 | 5m | SELL | 5 | 4376.90 | 4376.70 | 4380.50 | -3.60 |
| 246 | 2026-08-17 18:25:25 | GCZ6 | 10m | BUY | 10 | 4465.60 | 4466.80 | 4462.00 | -3.60 |
| 48 | 2026-07-26 22:06:48 | GCQ6 | 5m | BUY | 5 | 4093.90 | 4093.10 | 4090.40 | -3.50 |
| 7 | 2026-07-09 01:54:06 | GCQ6 | 5m | SELL | 5 | 4078.30 | 4079.90 | 4081.80 | -3.50 |
| 28 | 2026-07-22 03:07:16 | GCQ6 | 10m | BUY | 10 | 4144.20 | 4142.60 | 4140.70 | -3.50 |
| 254 | 2026-08-18 13:16:43 | GCZ6 | 5m | SELL | 5 | 4445.20 | 4446.60 | 4448.60 | -3.40 |
| 12 | 2026-07-13 03:13:56 | GCQ6 | 5m | SELL | 5 | 4063.90 | 4065.80 | 4067.20 | -3.30 |
| 116 | 2026-08-07 12:09:52 | GCZ6 | 5m | BUY | 5 | 4378.00 | 4380.10 | 4374.70 | -3.30 |
| 233 | 2026-08-17 14:54:41 | ESU6 | 5m | SELL | 4 | 7790.75 | 7791.50 | 7794.00 | -3.25 |

### 3.6 Chosen episodes

Six, both detection methods represented in every bucket:

| id | ts (UTC) | instrument | method | side | bucket | floor | fwd5 |
|---|---|---|---|---|---|---|---|
| 326 | 2026-08-21 12:32:49 | GCZ6 | FLOW_DELTA | BUY | F1 | 5 | -9.20 |
| 72 | 2026-08-03 13:53:57 | NQU6 | LARGE_TRADE_FT | SELL | F1 | 30 | -82.25 |
| 170 | 2026-08-11 05:26:12 | GCZ6 | FLOW_DELTA | SELL | F2 | 5 | 15.10 |
| 177 | 2026-08-12 12:35:03 | GCZ6 | LARGE_TRADE_FT | BUY | F2 | 5 | 13.10 |
| 196 | 2026-08-13 12:35:23 | GCZ6 | FLOW_DELTA | BUY | F3 | 5 | -4.60 |
| 77 | 2026-08-04 08:08:46 | GCZ6 | LARGE_TRADE_FT | BUY | F3 | 5 | -0.90 |

Full event rows (all stored columns) plus minute bars from -2 to +8 minutes
around each are what `scripts/extract_flow_absorption_fixture.py` captured
into `tests/fixtures/flow_absorption_tape.json`—see §4. Note id 196 sits on
2026-08-13, the same session flagged degenerate in §2.2 for the volume-profile
indicator; that defect is specific to `VolumeProfileTracker`'s own bin
accumulator and does not touch `flow_absorption_events` or `minute_bars`,
which are populated independently—confirmed by the bars around id 196
showing a normal, populated session (523, 317, 124, 184, 252, 146, 152, 335,
172, 124, 59 contracts across the 11 captured bars).

### 3.7 The buckets are a SELECTION heuristic, and the `reference` field that replaced them

Added 2026-08-25, after §3.6 was written, and it changes what §5's first bullet
says.

**F1/F2/F3 are not the replay's expected verdicts.** They read the reference off
`close` at `date_trunc('minute', ts)`, which is the close of the bar
*containing* the event and therefore lands up to a minute after it. That is fine
for choosing six episodes that span the outcome space. It is not available to a
detector, which fixes its reference at the moment the event arrives. Expectations
are derived per episode from the design, and they are expected to disagree with
these buckets.

**So each captured episode also carries a `reference`:** the last stored print at
or before the event, which is what the runner holds in `_close_price` when the
event reaches it. That is a `public.trades` read, so this script does now query
that table, and `main` refuses the capture when the lookup comes back empty
(AGENTS.md: permanent RTH holes). Measured 2026-08-25, all six resolve, five to a
print inside 50 ms of the event and id 77 at 5.2 s, all six `source='live'`.

**The reference matters more than its size suggests.** Against the previous bar's
close, the stand-in a bar-only fixture would have to use, the true print differs
by 5.7 points on id 326 and by 31.25 on id 72. Id 72's own
`returns_floor_points` is 30, so the stand-in alone would have moved it a full
bucket.

## 4. Fixture capture results

```
python scripts/extract_break_accept_fixture.py > tests/fixtures/break_accept_tape.json
python scripts/extract_flow_absorption_fixture.py > tests/fixtures/flow_absorption_tape.json
```

Both ran clean (exit 0). One thing found and fixed in the capture step
itself, not a probe finding: PowerShell's `>` redirection wrote a UTF-8 BOM
at the start of both files (`ScriptBlock`/console-encoding default, not a
Python or SQL artifact—the model fixture `stop_run_reclaim_tape.json` has
none). Left in place, a plain `open(path).read()` / `json.load` without
`encoding='utf-8-sig'` fails on the file. Stripped from both in place;
content is otherwise unchanged.

### BREAK_ACCEPT (`tests/fixtures/break_accept_tape.json`)

| episode | bars | source values present |
|---|---|---|
| `gcz6-2026-08-24-below-open` | 31 | history |
| `gcz6-2026-08-24-below-reject` | 9 | history |
| `gcz6-2026-08-17-above-open` | 36 | history |
| `gcz6-2026-08-17-below-reject` | 9 | history |

4 episodes, 85 bars total.

### FLOW_ABSORPTION (`tests/fixtures/flow_absorption_tape.json`)

| episode | bars | source values present |
|---|---|---|
| `flow-absorption-326` | 11 | history |
| `flow-absorption-72` | 11 | live |
| `flow-absorption-170` | 11 | live |
| `flow-absorption-177` | 11 | live |
| `flow-absorption-196` | 11 | live |
| `flow-absorption-77` | 11 | live |

6 episodes, 66 bars total.

Both `live` and `history` appear across the two fixtures combined—the
BREAK_ACCEPT windows (all in the Aug 17/24 sessions) happen to land entirely
on `history`-sourced bars, while five of six FLOW_ABSORPTION windows land on
`live`. Per AGENTS.md, `source` records which writer ran, not provenance—this
is not evidence about data quality either way, just what is present.

## 5. Hazards checked

- **`public.trades`** was not queried by any probe query in this document, nor
  by `extract_break_accept_fixture.py`, so its permanent RTH holes never entered
  into the probe work. ⚠️ **Corrected 2026-08-27**: this bullet used to say
  neither extraction script queried it. `extract_flow_absorption_fixture.py`
  does, for the per-episode `reference` print added after this document was
  written, and it refuses the capture on an empty lookup. See §3.7.
- **`minute_bars` source mix**, reported above per window and per session
  (§2.3, §4).
- **Contiguity**: every BREAK_ACCEPT window is a straight timestamp range
  query against `minute_bars` with no gaps found in the captured spans (all
  bars present at 1-minute spacing, verified by row counts matching the
  window length). Every FLOW_ABSORPTION window is complete at -2..+8 minutes
  (11/11 bars) for all six chosen episodes, and zero of the full 302-event
  population were missing a bar at 0/+1/+5 minutes (§3.1).

## 6. Not settled

- **Root cause of the `volume_profile_snapshots` volume undercount (§2.3)**
  was not pinned down beyond "most plausible mechanism"—confirming it would
  need reading `VolumeProfileTracker`'s wiring against actual process-restart
  timestamps for these 14 sessions (deploy log, autoheal log), which is
  outside this task's scope and file allowance.
- **Why NO session reaches 100% coverage**, not just the two degenerate
  ones—even the best (2026-08-24, 96.68%) is short by over 6,000 contracts.
  Whether that residual gap has the same cause as the two collapses, or is a
  smaller, separate effect (for example, trades the tracker's bin router
  legitimately excludes), was not determined.
