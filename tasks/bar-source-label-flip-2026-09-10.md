# Bar `source` label flip at persist time

**STATUS:** CLOSED, and the surviving defect is no longer theoretical. The `source` flip is the
DESIGNED repair working correctly, not a defect, and the control proves the tape is not revised.
One genuine defect survives next to it, in `_persist_closed`, and it is the only thing here that
needs a fix. **Its consequence was measured on 2026-09-11 and it is expensive:** the flip is what
blinds the live-only ATR for 3h45m after every bar heal, which is about 40% of all signal attempts
carrying no `atr_points`. See `tasks/atr-null-daytime-2026-09-11.md` (committed `150df465`), which
owns that half and does not re-derive this one.
**LAST UPDATED:** 2026-09-11T02:24Z (DB `now()`, pasted; the host runs UTC+2 so local reads 04:24)
**OWNER:** session 01. Carried over from `tasks/absence-checks-2026-09-06.md:28` and
`docs/signal-review/2026-09-06/diagnosis-bar-source.md:88-91`, which left it as the last unpinned
step and asked for a weekday probe. This is that probe.

## DONE

- Weekday probe run 2026-09-10 ~22:06Z, six minutes past the 22:00Z session open, market live.
- Root cause found and confirmed by three independent measurements. Nothing committed but this file.
- 2026-09-11: the cost of the surviving `_persist_closed` defect is now measured, in
  `tasks/atr-null-daytime-2026-09-11.md`. GC `minute_bars` holds 2641 `history` rows against 119
  `live` over 09-09 and 09-10, with `created_at` proving nearly all were written in real time and
  relabelled. `seed_from_db_and_heal` then loads that range into the warm series **ungated**
  (`feeds/bars/feed.py:255-271`, before the `gap > heal_gap_seconds` test at `:284`), so every heal
  empties the ATR's `sources=(SOURCE_LIVE,)` window and it rebuilds for 3h45m. Four heals over
  three days, each predicting its blackout to the exact 15-minute bucket.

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

🔑 **AND IT IS DELIBERATE. `source='history'` DOES NOT MEAN "THIS BAR ARRIVED ON THE HISTORY TAPE".
It means "this minute has been verified against the plant and is visible to research".**
`backfill/orchestrator.py:747-754`, `_present_minute_markers`, states the rule and its reason:

> From `_HISTORY_SOURCE_CUTOVER` only a `source='history'` row counts: the research harnesses all
> read `where source = 'history'`, so a live-covered minute has to keep producing a gap until its
> history replay has run. Before the cutover any row counts, which is the forward-only half of the
> repair.

So the chain is intended end to end: research reads `source='history'`, therefore a live-captured
minute must keep registering as a gap until the backfill has re-fetched it, therefore the backfill
fetches it, therefore the upsert relabels it, therefore research can finally see it. **This is the
fix for live-covered sessions being invisible to research, and the 1-3 minute lag on a `history`
row is that repair's signature rather than an anomaly.** Nothing is wrong with the backfill.

⚠️ **So the column's NAME is the trap, not its behaviour.** `source` reads as provenance and is
actually a verification marker. Anyone reasoning "these bars are labelled history, so the live feed
was down" is making the 2026-09-06 error again, which is the one this whole diagnosis chain started
from.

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
| **The backfill silently replaces live bars with plant bars and nothing decided it should** (my own claim, 2026-09-11 ~02:1xZ) | Two independent refutations. `orchestrator.py:747-754` documents the relabel as the research-visibility repair, so it WAS decided. And the control shows 20 of 21 hours byte-identical, so nothing is replaced. **I called a working repair a data-integrity risk on a mechanism I had read but not finished reading.** |

## OPEN

- ✅ **CLOSED 2026-09-11T02:24Z: do the plant's values differ from the live-captured ones? NO.**
  See CONTROL RESULT above. 20 of 21 GC hours byte-identical; the only hour that moved was the
  incomplete one, which gained its two missing bars. Nothing is revised.
- ✅ **CLOSED: is re-fetching covered ground intended? YES**, `orchestrator.py:747-754`. It is how a
  live-covered minute becomes visible to research. Not a defect.
- 🔑 **THE ONE REAL DEFECT, and the design finding above SHARPENS it rather than shrinking it.**
  `feeds/bars/feed.py:181` defaults `source="live"` and `:199` applies that one scalar to the whole
  batch via `upsert_many(closed, ..., source=source)`, discarding each `Bar.source`. Now that
  `source='history'` is known to be the **research-visibility marker** rather than a provenance
  label, the two directions have different costs and one of them is serious:
  - The heal (`:334-336`) passes `source="history"` for **every** closed bar under `floor(now)`,
    not only the ones it fetched. A live-arrived minute the heal never verified against the plant
    gets the verified marker anyway. **That forges the marker**, and the consequence is precise:
    `_present_minute_markers` will not count that minute as a gap, so the backfill will never
    re-fetch it, so research reads a minute that was never verified and no gap detector will ever
    notice. It is silent and it is permanent for that minute.
  - The routine path (`:173`) passes nothing, so plant-fetched healed bars get stamped `live` and
    stay invisible to research until a backfill re-fetches them. Wasteful, self-correcting, safe.
  Both contradict `series.py:33-38`, which makes `Bar.source` required with no default precisely so
  the two tapes stay distinguishable. Frequency is low (`FeedReconnected` fires 1-2 times a day),
  which is why this has not shown up as a visible fault. **Low frequency, not low severity.**
- **How many minutes carry a forged marker today.** Not measured. The heal's batch is bounded by
  `self._persisted_through < e < newest_epoch`, so the exposure is whatever was pending at each
  reconnect. The 09-09 05:00 hour's 1,129 backfill-timed rows are the backfill's own work and are
  NOT this; the forged set would be live-timed `history` rows written at a reconnect minute rather
  than at a `data_coverage` run hour. Separable with the run-hour list above.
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

### CONTROL RESULT, run 2026-09-11T02:24Z: THE PLANT DOES NOT REVISE THE TAPE

The precondition was met on its own within four hours - `max(end_ts)` moved to
`2026-09-10 21:00:00+00`, so the backfill re-fetched the whole snapshot window. Re-run over GCZ6:

- **20 of the 21 hours are byte-identical** to the snapshot taken before the backfill ran.
- **Hour 07 changed, and changed in the right direction:** `d67e0027` at **58 bars** became
  `178a0fb7` at **60 bars**. That hour was the one incomplete hour in the snapshot. The backfill
  added the two missing minutes and altered nothing else.

**So the overwrite is not a revision.** Where the live tape already had a minute, the plant returns
the same OHLCV, to the byte. Where the live tape had a hole, the plant fills it. That is the
behaviour the gap detector is written to produce, and it is what it produced.

## NEXT

For a cold reader, the one command that reproduces the whole finding:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select date_trunc('hour', created_at) as write_hour, count(*) filter (where created_at - timestamp < interval '3 minutes') as live_timed, count(*) filter (where created_at - timestamp >= interval '3 minutes') as backfill_timed from public.minute_bars where source='history' and timestamp >= '2026-09-08' and timestamp < '2026-09-10' group by 1 order by 1;"
```

Then size the forged-marker exposure, which is the last OPEN item and the only one that still
bears on a fix.

## DECIDED

- **Nothing about the backfill is to be changed.** It is doing what it was written to do, the
  control proves it does not revise the tape, and altering what it re-fetches would break the
  research-visibility repair that `_present_minute_markers` exists to provide.
- **The `_persist_closed` fix shape is to carry `Bar.source` per row**, not to correct either
  caller's argument. Both call sites are defensible; the defect is a per-bar field collapsed to a
  per-batch one at `:199`. Passing `source="history"` from the heal is not a fix, because the heal
  legitimately writes some history bars and some live ones in the same batch. The per-row field is
  already correct at every construction site; only the persist boundary discards it.
- **No fix written, deliberately.** Red-before-green is binding, the green edit lands in `src/`, and
  `src/` carries an orphaned hold from the departed `bias-ledger-accumulator` session with no release
  condition. Diagnosis reads; the fix writes.
- **The name `source` stays.** Renaming it to something like `verified_against` would describe the
  behaviour better, but it is a column in a live hypertable read by every research harness, so the
  rename is a migration and a sweep, not a tidy-up. Recorded here so the next reader does not
  rediscover the mismatch and act on it; the docstring at `orchestrator.py:747-754` is the
  authority on what the column means.
- No `Dnnn` allocated: none is due until a call is taken on the operator's behalf.
