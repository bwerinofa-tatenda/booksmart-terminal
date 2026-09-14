# Null `atr_points`: the daytime group is the heal, not a second cause

**STATUS:** DIAGNOSED. Mechanism and trigger both confirmed, the trigger on its
second attempt: my first answer was refuted, and the refutation then turned out
to rest on a premise I had not measured either. Read RETRACTED AND RE-ESTABLISHED
before citing anything here.
**LAST UPDATED:** 2026-09-11
**DONE:** this file (diagnosis only; no code change, none is permitted yet).
**NEXT:** superseded in part by the 2026-09-14 correction below: item 12 is not shown to end the
blackouts, and their fix waits on the operator. Nothing measurable is left on this question. The fix belongs to item 12
(`_persist_closed` stamping `history` on bars the live path delivered) and is
blocked on the `src/` hold. When that lifts, the red test is an ATR that survives
a `seed_from_db_and_heal` call. ⏸️ **PARKED 2026-09-14** under the usage close-out
(`tasks/usage-close-2026-09-14.md`). **Trigger:** the next weekend deploy window,
after the 09-19/20 weekly review, because a mid-week deploy would split the week
that review scores. Nothing was started, so there is nothing to resume but this.
⛔ **CORRECTED 2026-09-14 15:41:21Z, by 7b: the trigger named below is wrong, so "Item 12 IS the fix"
in DECIDED is withdrawn.** Checked because the operator asked whether item 12 was implemented. It is
not: `git log` over `src/booksmart/feeds/bars/feed.py` ends at `463fdc23` (08-26), and
`_persist_closed` still hands `upsert_many` one `source` for the whole batch (`:198-200`).
- **Measured:** the coverage rows the Root cause table reads as reconnect heals (GC 09-09 05:15:59,
  05:16:04, 10:33:17, 15:57:08) all carry `source='backfill'`. So does every one of the 19
  `minute_bar` rows created in the window that opens 09-09 00:00Z and closes 09-10 03:00Z.
- **Mechanism:** only the backfill orchestrator writes that row (`backfill/orchestrator.py:722-727`).
  Nothing under `src/booksmart/feeds/` touches `data_coverage` (grep for `DataCoverage|data_coverage`
  over `src/booksmart`), so a reconnect heal writes no coverage row, and the premise that "a heal's
  history fetch writes its own `data_coverage` row" is false.
- **Measured:** GC's `feed`/`reconnects` metric has no row on 09-09 before 05:17:52, and two gaps, one
  opening 10:27:48 and closing 10:35:22, one opening 15:39:40 and closing 15:58:16. Each coverage row sits inside or at the end of
  one.
- **Inference, not verified:** those are process restarts, each followed by the startup recovery
  backfill (`main.py`, `compute_gaps` then `fill` in startup recovery), which relabels the recent tape
  `history` before the new process seeds its warm series. Container start times for 09-09 were not
  recovered.
- **What follows:** the relabel that emptied the ATR's live window is the backfill's designed one.
  `tasks/bar-source-label-flip-2026-09-10.md` DECIDED that the backfill doesn't change, because
  `source='history'` is research's verified marker. Carrying `Bar.source` per row in `_persist_closed`
  is still a real and small fix, for the forged marker that file names. It is not shown to end the
  3h45m blackouts. The blackout arithmetic in Root cause still holds, because it runs off each
  coverage row's `end_ts`, whoever wrote it.
- **Ending the blackouts is a decision about what the ATR may read after a relabel**, the #153
  question, so it is the operator's. It isn't item 12's code change.
**DECIDED:** the daytime group is NOT a separate group from the overnight one.
They share one mechanism, the 15-bucket rebuild. The trigger is the bar heal, and
the reason most reconnects are free is the `gap <= heal_gap_seconds` guard at
`feeds/bars/feed.py:284`.
**OPEN:** the overnight CME-break window (with the operator); the daily 02:00Z
backfill, which is what leaves the DB with no live rows for a heal to restore.

---

## What was asked

Item 7, the daytime null-`atr_points` group. `tasks/step2-d377-d378-2026-08-24.md:376-382`
already predicted a structural nightly group and was carried as a competing
hypothesis per `diagnose` Phase 0. The daytime residue was the part nothing
explained.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| `atr_points` and `atr_reason` live in `booksmart_data.signal_attempts` | measured | `information_schema.tables` | 2026-09-11 |
| `atr_reason` is populated only from 2026-09-08 (D559 shipped) | measured | reason breakdown, all nulls before it are `(null reason)` | 2026-09-11 |
| The ATR window spans `(period + 3) * bucket` = 17 buckets = 4h15m | mechanism | `signals/geometry.py:332` | 2026-09-11 |
| It needs `period + 1` = 15 buckets, each with >= 12 of its 15 minute bars | mechanism | `geometry.py:260`, `:32-37` | 2026-09-11 |
| `THIN` means too few buckets exist; `GAP` means enough exist but the run is broken | mechanism | `geometry.py:262` | 2026-09-11 |
| The ATR provider is LIVE TAPE ONLY | mechanism | `main.py:2547-2550`, `sources=(SOURCE_LIVE,)`, comment at `:2542-2544` cites #153 | 2026-09-11 |
| The heal stamps `source="history"` on every closed bar under `floor(now)` | mechanism | `feeds/bars/feed.py:334-336` | 2026-09-10 |
| `_UPSERT_COLUMNS` refreshes `source` but NOT `created_at` | mechanism | `feeds/bars/repository.py:70-81` | 2026-09-10 |
| Nulls run 39.3% (GC) / 41.0% (NQ) / 41.2% (ES) since 09-08, with THIN = 139 on all three | measured | per-product query | 2026-09-11 |
| GC tape over the retained window is 4138 of a possible 4140 minutes | measured | `minute_bars` count vs 3 days less 3 break hours | 2026-09-11 |
| Through both 09-09 daytime null runs the tape was 60/60 bars an hour, 55-60 written within 3 min of the minute they cover | measured | `created_at - timestamp` query | 2026-09-11 |
| GC `minute_bars` over 09-09 and 09-10 holds 2641 `history` rows against 119 `live`, and 09-09 has zero `live` in any hour | measured | per-hour source counts | 2026-09-11 |
| Nearly every `history` row was written in real time (`created_at - timestamp < 3 min`), so it was relabelled and not backfilled | measured | same query, `relabelled` column, 60/60 in most hours | 2026-09-11 |
| The DB seed at `feed.py:255-271` is ungated and runs before the gap test on every heal call | mechanism | `feeds/bars/feed.py:255-285` | 2026-09-11 |
| The history replay and the `history` relabel are gated on `gap > heal_gap_seconds`, default 120 s | mechanism | `feed.py:284`, `feeds/bars/config.py:18` | 2026-09-11 |
| A heal's history fetch writes a `data_coverage` row with `data_type = 'minute_bar'`, so heals are countable | measured | 6 rows over the window | 2026-09-11 |
| Four of those six are reconnect heals, all on 09-09; two are a daily scheduled 02:00Z backfill | measured | `created_at` ordering | 2026-09-11 |
| Each reconnect heal predicts its blackout's end to the exact 15-minute bucket, from constants only | measured | table in Root cause, three independent events | 2026-09-11 |
| 09-10 had zero reconnect heals and zero daytime blackouts, against about 17 live coverage boundaries | measured | the control for the whole claim | 2026-09-11 |

Two identifier traps cost a query each and are worth carrying:

- **`minute_bars.instrument` is `GCZ6`; `signal_attempts.instrument` is `GCZ6:COMEX`.**
  A join across the two silently returns zero matched buckets, which reads as a
  total tape absence. Caught only because "no bucket anywhere has 12 bars" is
  impossible for a live product.
- **`isnull` is reserved in Postgres** and fails the parse in a `group by`.

## Measurements

Hourly, since 09-08, all products, by reason:

| hour | att | nulls | THIN | GAP | STALE | no reason |
|---|---|---|---|---|---|---|
| 22, 23, 0 | 126 | 126 | 117 | 0 | 0 | 9 |
| 1 | 36 | 30 | 30 | 0 | 0 | 0 |
| 2, 3, 9, 15 | 153 | 0 | 0 | 0 | 0 | 0 |
| 4-8 | 246 | 146 | 132 | 0 | 0 | 14 |
| 10-19 | 534 | 138 | 138 | 0 | 0 | 0 |
| 20 | 48 | 12 | 0 | 6 | 6 | 0 |
| 21 | ABSENT | | | | | |

Hour 21 carries no attempts at all and 2 bars: that is the CME break, and it
confirms the premise the 08-24 prediction was built on.

Contiguous null runs, GC, since 09-08:

| run start | run end | attempts | span | reasons |
|---|---|---|---|---|
| 09-08 04:00 | 09-08 07:40 | 23 | **220 min** | (none), THIN |
| 09-08 22:00 | 09-09 08:50 | 28 | 650 min | (none), THIN |
| 09-09 10:40 | 09-09 14:20 | 23 | **220 min** | THIN |
| 09-09 16:00 | 09-09 19:40 | 23 | **220 min** | THIN |
| 09-09 22:00 | 09-10 01:40 | 23 | **220 min** | (none), THIN |
| 09-10 05:40 | 09-10 06:40 | 4 | 0-10 min | (none) |
| 09-10 22:00 | 09-11 01:40 | 23 | **220 min** | (none), THIN |

**220 minutes is the signature.** 15 buckets of 15 minutes is 225 min of tape;
attempts run every 5 to 10 min, so the span from first null to last null is
225 less one cadence. Every substantive run is that number. The daytime runs and
the overnight runs are the same length because they are the same mechanism.

## Root cause

The ATR reads the warm in-memory series and keeps only bars whose `source` is
`live` (`geometry.py:333-337`, `main.py:2549`). That is deliberate and correct:
#153 made it live-only because it is the one consumer whose output reaches a
live stop, so a replayed history bar must never size one.

Something empties the live-labelled window, and once it is empty the window is
rebuilt one live bar at a time. It needs 15 whole buckets, so the ATR returns
nothing for **3h45m** afterwards. That is the 220-minute signature, and it is
the settled half.

**What does the emptying is `seed_from_db_and_heal()`, and it is confirmed.** The
two candidates carried here earlier were not two candidates. They are the two
halves of one function, and only the second half is gated.

1. `feed.py:255-271` loads the DB range with `sources=(SOURCE_LIVE,
   SOURCE_HISTORY)` and upserts every row into the warm series. This is
   **ungated**: it runs on every call, before any gap test.
2. `feed.py:284` returns early when `gap <= heal_gap_seconds` (120 s by default,
   `feeds/bars/config.py:18`). Only past that does the history replay at
   `:298-324` run, stamping `SOURCE_HISTORY` at `:322`, and only then does
   `_persist_closed(..., source="history")` at `:334-336` write that label back
   over bars the live path delivered.

So half 2 poisons the DB and half 1 carries the poison into memory. The warm
series holds correctly-labelled live bars right up until any heal, at which point
the ungated DB load overwrites them with whatever the DB says. **The DB says
`history` for effectively everything**: over 09-09 and 09-10, GC holds 2,641
`history` bars against 119 `live`, and 09-09 has zero live rows in any hour. So
the load does not merely dilute the live window, it empties it outright, and the
ATR's `sources=(SOURCE_LIVE,)` filter then has nothing to read for 3h45m.

**The trigger count is 4 over three days, not 41, and it is directly measurable
rather than inferred.** A heal's history fetch writes its own `data_coverage` row
with `data_type = 'minute_bar'`. There are six in the window. Two are a daily
scheduled backfill at 02:00Z. The other four are reconnect-driven heals, all on
09-09, and their `created_at` stamps are the blackout starts.

| Heal `created_at` | Fetch `end_ts`, so live resumes | First bucket with >= 12 live bars | +15 buckets | First non-null measured |
|---|---|---|---|---|
| 09-09 05:15:59 and 05:16:04 | 05:15, live from 05:16 | 05:15 (14 bars) | 09:00 | **09:00** |
| 09-09 10:33:17 | 10:33, live from 10:34 | 10:45 (10:30 gets 11 bars) | 14:30 | **14:30** |
| 09-09 15:57:08 | 15:56, live from 15:57 | 16:00 (15:45 gets 3 bars) | 19:45 | **19:50**, next attempt |

Nothing here is fitted. `ATR_MIN_BUCKET_BARS = 12`, `ATR_PERIOD = 14` and
`ATR_BUCKET_MINUTES = 15` are constants already in `geometry.py:32-37`, the
history cutoff is each coverage row's own `end_ts`, and the attempt cadence is 10
minutes. The 12-bar rule is what decides whether the heal's own partial bucket
counts, and it decides correctly in all three cases, including the two where it
throws the bucket away.

**The competing explanation was a feed outage, and it is refuted.** An outage
would null a live-only ATR for the same 3h45m and would be correct to. Through
both of 09-09's daytime null runs the tape carried 60 of 60 bars an hour with
55-60 of each hour written within two minutes of the minute they cover, so the
live feed was flowing the whole time the ATR returned nothing. `created_at` is
the right witness precisely because `_UPSERT_COLUMNS` excludes it, so the live
writer's stamp survives the relabel that later moved every one of those bars to
`history`.

**The 08-24 prediction had the right times and the wrong mechanism.** It said
`_trailing_contiguous` would break the run, which is the `GAP` branch. GAP
appears 6 times in the whole window. The overnight nulls are `THIN`, because a
60-minute break removes 4 of the window's 17 buckets and 13 is below the 15 the
window needs, so the count fails before contiguity is ever tested. Its timing
was exact: 22:00Z plus 3h45m is 01:45Z, and hour 1 measures 83% null against
hour 2 at 0%.

## RETRACTED AND RE-ESTABLISHED

Read this section as a record of two errors, not one. The original claim was
wrong about the rate. The measurement that refuted it was right about the rate
and wrong about what it was counting, so it retired a true mechanism. Both are
below, in the order they happened, because the second is the more instructive.

**Where it landed:** the heal IS the trigger. The arithmetic that supported it in
`24b4de33` was still fitted and is still withdrawn; what stands it up now is the
`minute_bar` coverage table in Root cause, which counts the heals directly and
predicts three blackout boundaries from constants.

**The error in the refutation, and it is the one worth carrying: I counted 41
live `data_coverage` sessions and read them as 41 heals.** They are not. A live
coverage row records the tape, and a heal is gated behind `gap >
heal_gap_seconds` at `feed.py:284`, so a reconnect whose bar tail is under two
minutes stale returns before fetching anything and writes no row. 41 boundaries
and 4 heals are both true and were never in tension. I treated a count of the
wrong table as a refutation of a mechanism I had not yet looked up, and the code
that settles it was two greps away the whole time.

🔑 **An absence is not a finding, and neither is a PRESENCE you have not
identified.** The standing rule here says a zero from any instrument proves
nothing. This is its mirror: 41 non-zero rows proved nothing either, because I
never established what one row meant. The refuting query was correct SQL, it ran,
its output was true, and the conclusion drawn from it was false, which is exactly
the shape the 2026-09-06 instruction was written about.

## The original claim, as refuted

**Claim:** "the heal fires on `FeedReconnected` 1-2 times a day, which is 4 to
7.5 hours of dead ATR daily against a measured daytime residue of about 4.75
hours." Committed in `24b4de33`. It is wrong and the arithmetic that made it
look right was fitted to a frequency I never measured.

**The refuting query**, which is the one this claim should have carried:
`select data_type, start_ts, end_ts from public.data_coverage where instrument
= 'GCZ6' and source = 'live' and data_type = 'trade' and start_ts >=
'2026-09-08' order by start_ts;`

**Result: GC has 41 live sessions over 3 days, about 17 of them on 09-10 alone.**
The feed drops and reconnects constantly, not 1-2 times a day. And 09-10, the day
carrying the most boundaries, has **no daytime null run at all** and the best ATR
coverage of the window at 328 of 412 attempts. If every reconnect-driven heal
blinded the ATR for 3h45m, 09-10 is the day that could least look like that.

**So most session boundaries cost nothing, and about four cost 3h45m each.** That
observation was correct and is still correct. What was wrong was the next step:
treating "which boundaries are expensive" as a question to be answered by finding
a pattern across the 41, when the boundaries were never the population. The
answer is that a boundary is expensive exactly when it triggers a heal, the heal
writes its own row, and there are four of them.

I refused at this point to back-fit a trigger to 3 of 41 boundaries, and that
refusal was right. The fix for it was not a better fit; it was counting a
different table.

**What survives unchanged**, because it rests on measurement rather than on the
trigger:

- The 220-minute signature, on every substantive run.
- `ATR_THIN` being a bucket COUNT failure, not the contiguity break the 08-24
  prediction named.
- The window holding 30 minutes of slack against a 4h15m lookback.
- The tape running 60 of 60 bars an hour, 55-60 of them written within two
  minutes, through both of 09-09's daytime blackouts. Whatever empties the
  window, it is not missing tape.
- The overnight group, which is the CME break and is separately explained.

## The 650-minute run, answered

09-08 22:00 to 09-09 08:50 is a genuine feed outage, not the same event.
Measured: from 23:00Z on 09-08 through 04:00Z on 09-09, **zero of 360 GC bars
were written in real time**, and `max(created_at - timestamp)` falls monotonically
from 06:16:04 to 01:16:04 across those hours, which is one backfill writing all
six hours at a single moment. `data_coverage` row 542417 is that backfill,
`minute_bar` over exactly `2026-09-08 22:00` to `2026-09-09 05:15`, created
05:16:04. The live `trade` and `bbo` rows resume at 05:15:54 and 05:15:51.

So the live tape was down from 22:00Z, returned at 05:15, and the ATR then took
its usual rebuild. A live-only ATR returning nothing during a genuine outage is
correct. **The thing worth carrying is that the rebuild cost applies on top of
every outage**: an interruption of any length costs 3h45m of ATR beyond itself.
That is a property of the design, not a defect, and it bears on OPEN 1.

## The 23 reasonless nulls, answered

`main.py:925` `_record_specialist_live_pipeline_skip` calls `record_attempt`
(`:965-978`) passing neither `atr_points` nor `atr_reason`, so both take the
`None` defaults at `attempts.py:168-169`. It records skips that happen BEFORE
generation, so no ATR was ever read.

Two things confirm it is this path and not another: every one of the 23 rows is
`outcome = SKIPPED`, and every one lands exactly on the whole minute, because the
call passes `created_at=slot_at`. Every THIN row carries fractional seconds.

`_atr_reading` cannot produce this state: each of its None-points branches
returns a reason (`orchestrator.py:3900` NO_PROVIDER, `:3908` ERROR, `:3909`
UNATTRIBUTED, or the provider's own), so a null reason proves the row never went
through it.

**This is a real gap.** `attempts.py:179` says the column exists so a null is
"rather than an omission", and `geometry.py:57-58` says the vocabulary is closed
"so a count over the column keeps its meaning". 23 unexplained nulls in 3 days
defeat both.

**Fix, unwritten because it is a `src/` change:** give the pre-generation skip an
explicit reason rather than letting it default. I would add a tenth member rather
than reuse `ATR_UNATTRIBUTED`, because that member means "the older method
returned None and we cannot say why", and conflating "never read" with "read and
unexplained" is precisely the collapse the closed vocabulary exists to prevent.
Red test: assert a pre-generation skip row persists a non-null `atr_reason`.

## DECIDED

- **The daytime and overnight groups are ONE mechanism, the 15-bucket rebuild.**
  That is settled and does not depend on the trigger. Item 7 needs no separate
  investigation from here; what is left is one question, not two.
- ⛔ **WITHDRAWN 2026-09-14, see the correction in STATUS: the rows it counts are backfill runs, not
  heals.** **Item 12 IS the fix, and this file now funds it.** This bullet said the
  opposite for one revision; the reversal is on the `minute_bar` coverage count,
  not on a re-reading of the same evidence. `_persist_closed(..., source=
  "history")` at `feed.py:334-336` is what strips the live label from bars the
  live path delivered, and the ungated DB seed at `:255-271` is what carries that
  into the warm series. Fixing the relabel fixes the blackouts.
- **The fix shape is NOT mine to restate, and it is already decided.**
  `tasks/bar-source-label-flip-2026-09-10.md:227-231` owns this surface and is
  more precise than the sentence that stood here for one revision. The repair is
  to **carry `Bar.source` per row** through the persist boundary; the defect is a
  per-bar field collapsed to a per-batch one at `:199`. ⚠️ **Passing a different
  `source` from the heal is explicitly NOT the fix**, because the heal
  legitimately writes some history bars and some live ones in the same batch, so
  correcting the caller's argument just moves the collapse. My earlier wording,
  "the repair belongs at the write, not the read", is compatible but loose enough
  to be read as exactly the fix that file rules out.
- **The fix is NOT to gate the DB seed either.** Half 1 is correct: a warm series
  reseeded after a reconnect should get whatever the DB holds. The defect is that
  the DB holds a false label. Widening the ATR's `sources` would be worse still -
  it would hand a live stop the replayed bars #153 excluded on purpose.
- **Neither file re-derives the other.** This one owns the consequence (the ATR
  blackout, its 3h45m clock, and the heal count); that one owns the label flip,
  the backfill control and the fix shape. Read them together before writing code.
- **The cost is worth stating whatever the trigger turns out to be**: about 40%
  of all signal attempts carry no ATR, and `atr_points` feeds the stop floor
  (`ATR_STOP_FLOOR_MULTIPLE`, `geometry.py:46`) and the ATR stop fallback.
- **The overnight group is NOT part of that fix and must not be folded into it.**
  A live-only ATR having no live tape during a genuine exchange break is correct
  behaviour, not a defect.

## OPEN

1. **The overnight dead window, 22:00Z to 01:45Z daily, on all three products.**
   Real, structural, and it survives item 12's fix. The window has only 2 buckets
   of slack (30 min) against a 4h15m lookback, and the `+3` at `geometry.py:332`
   was sized for boundary alignment, not for absorbing a session break: its own
   comment says "so the oldest needed bucket is whole even when the window
   boundary lands mid-bucket". Whether to widen the span so the break falls
   outside it, or to accept a nightly dead window, is a decision about what a
   stop may be sized from. **It is the operator's, not mine** - it changes what
   tape reaches a live stop, which is the exact question #153 ruled on.
2. **The daily 02:00Z backfill.** Answered as a trigger, open as a cause. It is
   not what empties the warm series, but it is a large part of why the DB has no
   live rows left for a heal to restore: two of the six `minute_bar` coverage
   rows are this job, and they span 1380 and 303 minutes. Whether it should be
   relabelling rows the live path already wrote is the same question as item 12
   and probably has the same answer, but it is a different writer and was not
   examined here.
3. ~~What empties the live-labelled window~~, ~~the 650-minute run~~ and ~~the 23
   reasonless nulls~~ are all answered above.
4. **Two discriminators tried and refuted**, recorded so they are not retried.
   `bbo` and `trade` open together at 41 of 42 live boundaries, so pairing does
   not separate restarts from reconnects. And `start_ts <> prev_end` on all 83
   live rows, so there are no stitched continuations and the whole-second stamps
   are not a bookkeeping artifact. The fractional-second stamps looked like a
   signature and are not one: 09-09 15:07:15.090307 is fractional and produced no
   null run at all.
