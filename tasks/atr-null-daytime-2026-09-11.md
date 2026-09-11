# Null `atr_points`: the daytime group is the heal, not a second cause

**STATUS:** DIAGNOSED, root cause confirmed, fix BLOCKED on the `src/` hold.
**LAST UPDATED:** 2026-09-11
**DONE:** this file (diagnosis only; no code change, none is permitted yet).
**NEXT:** nothing runs until the `bias-ledger-accumulator` hold on `src/` is
released. When it is, the fix is item 12's fix and it is already shaped: stop
`feeds/bars/feed.py:334-336` stamping `source="history"` on bars the heal never
verified against the plant. That one change closes this item too.
**DECIDED:** the daytime group is NOT a separate defect and gets no separate
fix. See DECIDED below.
**OPEN:** the overnight group (a real, structural 3h45m dead window after every
CME break) and the 23 reasonless nulls. Both below.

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

The heal rewrites that same in-memory series, stamping `history` on every closed
bar under `floor(now)` (`feed.py:334-336`), including bars the live path
delivered and the heal never verified against the plant. Those bars stop
matching the live-only filter and vanish from the ATR's window. The window is
then rebuilt one live bar at a time, and it needs 15 whole buckets, so the ATR
returns nothing for **3h45m** after every heal. The heal fires on
`FeedReconnected` 1-2 times a day, which is 4 to 7.5 hours of dead ATR daily
against a measured daytime residue of about 4.75 hours.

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

## DECIDED

- **The daytime group gets no fix of its own.** It is item 12's forged-marker
  defect, measured from the other end. The fix already shaped there removes it.
- **This is the second cost of that defect and it is the larger one.** The first
  was that `_present_minute_markers` will not count a forged minute as a gap, so
  the backfill never re-fetches it. This one is that the ATR goes blind for
  3h45m per heal, and `atr_points` feeds the stop floor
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
2. **23 nulls carry no reason at all** (8 ES, 8 GC, 7 NQ), spread 09-08 04:00 to
   09-10 22:00, so they are not a D559 deploy-boundary artifact. They appear as
   0-10 minute singletons, unlike every THIN run. A null with no reason defeats
   the column D559 added. Small, and unexamined.
3. **09-08 22:00 to 09-09 08:50 is 650 minutes**, not 220. Consistent with a heal
   landing during the overnight recovery and restarting its clock, but not
   measured.
