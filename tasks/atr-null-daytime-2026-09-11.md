# Null `atr_points`: the daytime group is the heal, not a second cause

**STATUS:** PARTLY DIAGNOSED. The mechanism is confirmed; the TRIGGER is not,
and my first answer for it was refuted by my own later measurement. Read the
REFUTED section before acting on anything here.
**LAST UPDATED:** 2026-09-11
**DONE:** this file (diagnosis only; no code change, none is permitted yet).
**NEXT:** identify what empties the live-labelled warm window. The next probe is
to find the discriminator between a feed-session boundary that starts a 220-min
blackout and one that does not: GC has 41 live sessions over 3 days and only
about 4 blackouts, so most boundaries cost nothing. Do NOT resume from the claim
that the heal causes this; see REFUTED.
**DECIDED:** the daytime group is NOT a separate group from the overnight one.
They share one mechanism, the 15-bucket rebuild. That part is settled.
**OPEN:** the trigger; the overnight CME-break window; the 23 reasonless nulls.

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

**What does the emptying is NOT established.** Two candidates, both of which
would produce exactly this and neither of which is confirmed:

1. The heal rewriting the same in-memory series, stamping `history` on every
   closed bar under `floor(now)` (`feed.py:334-336`), including bars the live
   path delivered and it never verified against the plant. Those bars stop
   matching the live-only filter.
2. A process restart re-seeding the warm series from the DB
   (`seed_from_db_and_heal()`), where rows past the backfill cutover are already
   `history`-labelled, so the reseeded series carries no live bars at all.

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

## REFUTED, by my own later measurement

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

**So most session boundaries cost nothing, and about four cost 3h45m each.** What
separates them is the open question. I can back-calculate each blackout's end
minus 3h45m to within minutes of a particular session start, but there are 41
starts and 4 blackouts, so that fit means very little and I am not carrying it as
a finding. It is the shape of the coincidence reasoning that has already been
corrected here twice.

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
- **Do NOT fund item 12's fix on this evidence.** It may well be the trigger, and
  it is a real defect on its own terms, but this file no longer supports the
  claim that it causes the blackouts. If it is fixed for its own reasons, treat
  any improvement here as a hypothesis to measure afterwards, not as the
  expected result.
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
2. **What empties the live-labelled window.** The one question left, and the
   sharp form of it is: GC has 41 live sessions over 3 days and about 4
   blackouts, so what separates a boundary that costs 3h45m from the 37 that cost
   nothing? Worth checking first, and cheap: whether the expensive ones are
   process restarts rather than reconnects. A restart reseeds the warm series
   from a DB whose rows are already `history`-labelled, which empties the
   live-only window completely, where a reconnect need not. `data_coverage` opens
   a `bbo` AND a `trade` live row together at a restart, which is a usable
   discriminator and is visible at 09-09 05:15:51 and 05:15:54.
3. ~~The 650-minute run~~ and ~~the 23 reasonless nulls~~ are answered above.
