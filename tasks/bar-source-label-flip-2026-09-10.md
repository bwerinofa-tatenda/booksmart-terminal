# Bar `source` label flip at persist time

**STATUS:** ROOT CAUSE FOUND. It is the scheduled backfill, not the heal. No fix written.
**LAST UPDATED:** 2026-09-10T22:2xZ (host UTC; local date is 2026-09-11, the host runs UTC+2)
**OWNER:** session 01. Carried over from `tasks/absence-checks-2026-09-06.md:28` and
`docs/signal-review/2026-09-06/diagnosis-bar-source.md:88-91`, which left it as the last unpinned
step and asked for a weekday probe. This is that probe.

## DONE

- Weekday probe run 2026-09-10 ~22:06Z, six minutes past the 22:00Z session open, market live.
- Root cause found and confirmed by three independent measurements. Nothing committed but this file.

## ROOT CAUSE (measured, plus the code path that produces it)

**The scheduled backfill re-fetches windows the live tape has already persisted, and its upsert
overwrites those rows. `source` is refreshed; `created_at` is not.**

The chain, each link with its evidence:

1. **`backfill/orchestrator.py:539-582` `_write_minute_bars`** upserts fetched bars into
   `public.minute_bars` with `source="history"`, and builds each `Bar` with `source=SOURCE_HISTORY`
   too. It is self-consistent. It is not the mislabeller in the sense I first assumed.
2. **`feeds/bars/repository.py:70-81` `_UPSERT_COLUMNS`** lists what `ON CONFLICT DO UPDATE`
   refreshes: `exchange`, all six OHLCV columns, `num_trades`, and **`source`**. It **excludes
   `created_at`** (`:66`, `default=lambda: datetime.now(timezone.utc)`, set at INSERT only).
3. So a minute the live feed already wrote keeps its original `created_at` while its `source` and
   **its OHLCV values** are replaced with the history plant's.

**That is why the anomaly looks impossible.** A row labelled `history` whose `created_at` is 1-3
minutes after the minute it covers has the live path's write timestamp and the backfill's label.
No single writer could produce it; two writers and a partial upsert can.

🔑 **The label is not lying, and this is the part that matters more than the label.** After the
upsert the row's OHLCV genuinely IS history-plant data, so `source='history'` is honest. The defect
is one level up: **the backfill silently replaces live-captured bars with plant bars over ground the
live tape already had**, and nothing decided that it should.

## MEASURED

**(a) The backfill ran four times, and its last window ends exactly where the label stops.**
`public.data_coverage`, `data_type='minute_bar'`, created 09-09 to 09-10:

| write hour | rows | covers from | covers to |
|---|---|---|---|
| 2026-09-09 05:00 | 8 | 2026-09-08 04:00 | 2026-09-09 05:15 |
| 2026-09-09 10:00 | 3 | 2026-09-09 05:15 | 2026-09-09 10:33 |
| 2026-09-09 15:00 | 3 | 2026-09-09 10:32 | 2026-09-09 15:56 |
| 2026-09-10 02:00 | 5 | 2026-09-09 15:56 | **2026-09-09 21:00** |

The newest `history`-labelled row in the table is `2026-09-09 21:00:00+00`. Same timestamp. Each run
starts where the previous stopped, so this is a rolling gap-filler, not a one-off repair.

**(b) Genuine backfill writes cluster at those hours; the relabelled ones do not.** `history` rows
for `timestamp` in 09-08/09-09, split by write hour (full table in the probe output):

| write hour | live-timed (<3 min) | backfill-timed (>=3 min) |
|---|---|---|
| every hour 09-08 04:00 through 09-09 20:00 | ~180 | **0** |
| 2026-09-09 05:00 | 126 | **1129** |
| 2026-09-09 10:00 | 164 | **18** |
| 2026-09-09 15:00 | 132 | **52** |
| 2026-09-09 22:00 | 0 | **3** |
| 2026-09-10 02:00 | 0 | **7** |

180/hour is 3 instruments x 60 minutes, which is the live feed's own persist rate. The
backfill-timed column is zero everywhere except the run hours. That is the discriminator: the
"~180 rows/hour continuous history writer" I could not explain does not exist.

**(c) Cross-tab, 48h window to 2026-09-10T22:06Z.** `live` rows are 99.8-99.9% live-timed;
`history` rows are 70.3-70.7% live-timed (2,880 of 4,088), with the live-timed group's lag in a
tight 00:01:04 to 00:02:59 band and the other 1,208 running out to 10:04:07.

**(d) No bars are missing.** `scripts/tape_coverage.py --days 3` reads row TIMING rather than the
label: 09-08 94% live-written, 09-09 75%, 09-10 100%, with coverage 99.7-100.1% every day. That
confirms the 2026-09-06 finding that O4, O6 and O10 are not contaminated.

**Why 09-10 reads 100% live:** the last backfill covered only to 09-09 21:00. 09-10 has not been
re-fetched yet. It is not a fix and it will flip on the next run.

## REFUTED

| hypothesis | how it died |
|---|---|
| **`_persist_closed`'s blanket batch `source` causes the flip** (my own claim, 2026-09-10 ~22:1xZ) | The heal is driven by `FeedReconnected` (`main.py:5250`, `:5265`), which fired 1-2 times a day. The flip tracks `data_coverage` run hours exactly. **The defect is real and stays in OPEN below, but it did not produce this.** |
| The heal fires routinely because the feed reconnects constantly | `system_metrics`, `component='feed'`, `metric_name='reconnects'`: 1-2 per day per instrument, 09-07 to 09-10. |
| Feed connectivity explains why 09-09 was bad and 09-10 clean | `metric_name='connected'` averages 0.926-0.942 on 09-09 and 0.937-0.952 on 09-10. Indistinguishable. |
| A dataclass default lets live bars inherit `history` | `Bar` is frozen with `source` required and no default (`series.py:29-50`). |

## OPEN

- 🔑 **Do the plant's values differ from the live-captured ones?** NOT MEASURED, and it decides how
  much this matters. If they agree, the overwrite is wasted work with a cosmetic label effect. If
  they differ, the tape has been silently revised under every consumer. The live values are gone
  where the backfill ran, so the control has to be built forward: snapshot 09-10's rows (still
  `live`, not yet re-fetched) and compare after the next backfill run. `public.trades` is NOT a
  clean control - it has permanent RTH holes and `backfill_vp` writes synthetic rows.
- **A second, latent defect in `_persist_closed`, worth fixing on its own terms.**
  `feeds/bars/feed.py:181` defaults `source="live"` and `:199` applies that one scalar to the whole
  batch via `upsert_many(closed, ..., source=source)`, discarding each `Bar.source`. The routine
  path (`:173`) passes nothing, so it stamps `live` on healed bars; the heal (`:334-336`) passes
  `history`, so it stamps `history` on live-arrived ones. This contradicts `series.py:33-38`, which
  makes `Bar.source` required with no default precisely so the two tapes stay distinguishable.
  Latent because the heal runs 1-2 times a day, not because it is harmless.
- **What schedules the backfill, and whether re-fetching covered ground is intended.** The five-hour
  cadence and the roll-forward window come from `data_coverage`, not yet from the scheduler code.
- **Whether anything but the ATR reads the label.** Unchanged from 09-06:
  `websocket/history_api.py:1357` asks for both tapes and `server.py` uses `_CHART_TAPES`, so the
  chart is unaffected, but that is two call sites read, not a census.

## CONTROL, taken 2026-09-10T22:2xZ, EXPIRES ON THE NEXT BACKFILL RUN

The first OPEN item needs a before-and-after, and 09-10 is the only day whose bars the backfill has
not re-fetched yet. Fingerprints of every `source='live'` row on 09-10, per instrument per hour,
`left(md5(string_agg(open|high|low|close|volume|num_trades ordered by timestamp)), 8)`:

| hour (UTC) | ESU6 | GCZ6 | NQU6 |
|---|---|---|---|
| 00 | b2a030fd | 759da563 | 7972a3f8 |
| 01 | ed2092d2 | 60aaa171 | 46625698 |
| 02 | 9127db92 | 3973f064 | 51ce465c |
| 03 | 6adffe67 | 45c10d09 | df67da6d |
| 04 | c6e1623d | 5c11bbed | 09d5d750 |
| 05 | a3ea62ab | 186518d2 | 27ab162e |
| 06 | 206b2e99 | 820fa8c5 | c85467c8 |
| 07 | a1184ef0 | d67e0027 | 7a7cfe5c |
| 08 | 30b1c8dd | cea8d4fd | 2c2c4031 |
| 09 | bfef3e93 | 6b3b2fb2 | 9b39ab77 |
| 10 | c27a7c5a | 0bbac44c | e59ef285 |
| 11 | be8d344b | f5d43d2e | c6ef72e2 |
| 12 | e59a8971 | f622abc9 | 9bd33491 |
| 13 | 97de7c37 | c90d3b18 | fc0e9b9e |
| 14 | e617cea3 | a0c27647 | 99904f45 |
| 15 | 5f143766 | 1561af73 | fac61f12 |
| 16 | b100592e | 836efb91 | 339da9ce |
| 17 | 5d6fbb62 | 0915a0ed | 3102c430 |
| 18 | 5146f76f | 8a560466 | 6486f5e5 |
| 19 | 8cadbc83 | 22fcdf70 | c4dfac9c |
| 20 | 39b00533 | b3abe832 | 20e293d4 |

Every hour holds 60 bars except: hour 07 has 58 on all three, hour 20 has 45 on ES and NQ against
GC's 60, hour 21 is absent entirely (the CME break), and hour 22 was mid-flight at 17 bars.
**Hours 21 and 22 are excluded from the table on purpose** - 22 was still filling when this was
taken, so it will change for a legitimate reason and proves nothing.

⚠️ **The comparison query is NOT the snapshot query, and two differences matter.** Drop the
`source='live'` filter, because after the backfill runs these very rows will read `history` and a
filtered re-run returns nothing, which looks like a clean pass. And add an upper bound, because the
snapshot was taken when "now" was inside 09-10 and an unbounded re-run would pull in later days:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, date_trunc('hour', timestamp) as hr, count(*) as bars, left(md5(string_agg(open||'|'||high||'|'||low||'|'||close||'|'||volume||'|'||num_trades, ',' order by timestamp)), 8) as fp from public.minute_bars where timestamp >= '2026-09-10 00:00:00+00' and timestamp < '2026-09-10 21:00:00+00' group by 1,2 order by 1,2;"
```

**Reading the result.** Every fingerprint matching means the plant returns what the live tape
already had, so the overwrite is wasted work and the defect is cosmetic. Any fingerprint differing
means the tape is being silently revised under the ATR, the research harnesses and the chart, and
the defect is a data-integrity one. Confirm the backfill has actually run before concluding
anything, or the control passes vacuously:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select max(end_ts) from public.data_coverage where data_type='minute_bar';"
```

That must read past `2026-09-10 21:00:00+00` for the comparison to mean anything. While it still
says `2026-09-09 21:00:00+00`, nothing has been re-fetched and a match is guaranteed.

## NEXT

For a cold reader, the one command that reproduces the whole finding:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select date_trunc('hour', created_at) as write_hour, count(*) filter (where created_at - timestamp < interval '3 minutes') as live_timed, count(*) filter (where created_at - timestamp >= interval '3 minutes') as backfill_timed from public.minute_bars where source='history' and timestamp >= '2026-09-08' and timestamp < '2026-09-10' group by 1 order by 1;"
```

Then take the first OPEN item, because it decides whether the fix is "stop re-fetching covered
ground" or "leave it, and fix only the label".

## DECIDED

- **The `_persist_closed` fix shape is to carry `Bar.source` per row**, not to correct either
  caller's argument. Both call sites are defensible; the defect is a per-bar field collapsed to a
  per-batch one at `:199`.
- **No fix written, deliberately.** Red-before-green is binding, the green edit lands in `src/`, and
  `src/` carries an orphaned hold from the departed `bias-ledger-accumulator` session with no release
  condition. Diagnosis reads; the fix writes.
- **The first OPEN item gates the backfill fix.** Changing what the backfill overwrites changes what
  every research harness reads, so it is not a fix to take alone on a measurement I have not run.
- No `Dnnn` allocated: none is due until a call is taken on the operator's behalf.
