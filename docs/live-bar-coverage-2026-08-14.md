# Live bar coverage in RTH is 70 to 90 percent, and the backfill hides it

**Status: measured, chronic, root cause NOT established, nothing changed.** This is a measurement
and a set of open questions, not a diagnosis. No code was touched.

## The instrument, because the obvious one cannot see this

Gap detection on `minute_bars.timestamp` **structurally cannot find these outages**, because a
30-day history replay runs on every startup and fills the holes. Wedge #32 took the stack down for
an hour on 2026-08-14 and leaves no `timestamp` gap at all today.

`source` cannot find them either; it records which writer ran and is re-stamped wholesale by the
replay, which is already recorded in `tasks/lessons.md` and the `minute-bars-pools-history-and-live`
memory.

Lag on `created_at - timestamp` is **also** not enough, and this is the trap that caught me first: a
backfill batch that happens to run 60 s behind the last bar in its range is indistinguishable from a
live write by lag alone.

What works is **batch structure**. The two writers have different shapes and it is not a threshold:

- the **live writer** emits exactly one row per write-second, at timestamp + 60 s
- a **replay** emits many bar-minutes sharing a single `created_at`, to the microsecond, across all
  three instruments at once

```sql
SELECT instrument, timestamp,
       count(*) OVER (PARTITION BY instrument, date_trunc('second', created_at)) AS n
FROM public.minute_bars
```

`n = 1` is a live write, `n > 1` is backfill. Single missing minutes repaired by a one-row backfill
are counted as live, so **every percentage below is an upper bound** on true live coverage.

## Measured: RTH live coverage, 13:30 to 20:00 UTC

| day | ESU6 | GCZ6 |
|---|---|---|
| 2026-07-20 | 26.9 % | |
| 2026-07-21 | 14.4 % | |
| 2026-07-22 | 75.4 % | |
| 2026-07-23 | 66.7 % | |
| 2026-07-24 | 33.9 % | |
| 2026-07-27 | 78.9 % | |
| 2026-07-28 | 70.1 % | |
| 2026-07-29 | **90.7 %** | |
| 2026-07-30 | 44.2 % | |
| 2026-07-31 | **0.0 %** | |
| 2026-08-03 | 72.8 % | 0.0 % |
| 2026-08-04 | 33.2 % | 31.9 % |
| 2026-08-05 | 66.2 % | 66.2 % |
| 2026-08-06 | 82.3 % | 82.3 % |
| 2026-08-07 | 75.4 % | 75.4 % |
| 2026-08-10 | 87.4 % | 87.4 % |
| 2026-08-11 | 52.3 % | 51.8 % |
| 2026-08-12 | 85.4 % | 85.9 % |
| 2026-08-13 | 90.0 % | 90.5 % |
| 2026-08-14 (to 18:53) | 70.3 % | 70.5 % |

Days absent from the table had no RTH bars at all. `2026-07-13`, `07-14` and `07-17` also read
0.0 %, and GCZ6 reads 0.0 % on 08-03 because it was not yet the front month, so its rows are
historical by construction.

**Two readings that matter more than the individual numbers.**

**It is chronic, not a regression.** Coverage has bounced between 0 % and 90.7 % for a month. The
last four full trading days (87.4, 52.3, 85.4, 90.0 on ES) are among the *better* ones, so nothing
recent broke this and no recent change is implicated.

**ES and GC track each other to within half a point on every single day they overlap.** 82.3/82.3,
75.4/75.4, 87.4/87.4, 52.3/51.8, 85.4/85.9, 90.0/90.5, 70.3/70.5. Independent per-product bar
handling cannot produce that. The cause is **upstream and shared**: the bridge, NATS, or the single
HISTORY_PLANT session that `history-plant-is-one-session` already documents as admitting one login.

## Stall events, and how they line up with things already known

For GCZ6, batches of 3 or more bar-minutes, over four days. `lag` is write time minus the newest bar
in the batch, so a lag near zero means a catch-up that ran right up to "now".

| written at | bar-minutes | covering | known as |
|---|---|---|---|
| 08-12 06:30:03/07/09 | 3 + 167 + 507 | 08-11 14:42 to 08-12 06:30 | overnight, three batches |
| 08-12 18:42:58 | 338 | 08-12 06:42 to 18:42 | scattered across the whole day |
| 08-13 05:22:40 | 295 | 08-12 06:31 to 08-13 05:21 | overnight |
| 08-13 12:32:58 | 21 | 12:09 to 12:32 | matches autoheal recovery 12:32:36Z |
| 08-13 15:14:29/32 | 20 + 9 | 12:33 to 15:14 | matches the 08-13 wedge |
| 08-14 13:53:19 | 25 | 13:29 to 13:53 | **the 13:28 RTH-open stall** |
| 08-14 16:16:28 | 61 | 14:20 to 16:16 | **wedge #32** |
| 08-14 17:58:00 | 12 | 17:44 to 17:57 | **wedge #33** |

So the faults already written up are real and correctly identified, and they are a **minority** of
the stall population. The 13:28 RTH-open stall in `docs/rth-open-bar-outage-2026-08-14.md` remains
distinctive for its fixed clock time; it is not distinctive for existing.

## What this does and does not do to the signal path

The replay repairs **Postgres**. It does not, by itself, repair live decisioning, and the question
is what the signal path reads.

`signals/geometry.py` states a purity contract of no I/O and no DB (`:40-44`); its only edge is
`MinuteBarATR`, a reader over the warm in-memory `BarSeries` that `main.py` keeps. So ATR is
computed from an in-memory series, not from the repaired table.

**The geometry code is defensively built and this is worth saying plainly, because it bounds the
damage.** A stall does not corrupt ATR, it withholds it:

- a bucket carrying fewer than `min_bucket_bars` minute bars is dropped (`:163-164`)
- `_trailing_contiguous` requires the newest 14 buckets to be unbroken at 15-minute step, and a gap
  yields fewer and the caller returns `None` (`:177-186`)
- the tape's own newest bar is staleness-checked at `staleness_s`, default **180 s** (`:268`,
  `:305-306`), with a comment recording that this exists precisely so a heal writing a bar at `now`
  cannot certify an hour-old tape
- the whole read is wrapped so it can never break the signal path (`:314-316`)

**Established:** any stall longer than 3 minutes makes ATR-based geometry return `None` for its
duration, from the staleness check alone. That is a loss of signal *availability*, not a wrong stop
distance, and withholding is the safe direction.

**Settled: heal bars are excluded, deliberately, and this was already known.** `main.py:2068-2072`
constructs the provider with `sources=(SOURCE_LIVE,)`, so replayed and healed minutes never enter
the ATR window and contiguity can only be restored by the live tape. The comment immediately above
it (`main.py:2059-2065`) records both the intent and a prior measurement:

> it is the one that must not average replayed minutes into the range it charges a trader for. This
> is a real behaviour change and it can remove an ATR rather than adjust one: measured 2026-08-10,
> NQ held 138 live bars against 195 healed, and the live tape alone is short of the 15 buckets the
> calculation needs. The ATR is the last of three stop sources, so a slot with no recipe and no
> structural stop now gets none at all.

So the coverage numbers in this document are the input to a tradeoff the codebase already made on
purpose, and the 2026-08-10 spot check (138 live against 195 healed, about 41 % live) sits squarely
inside the range measured here. **Nothing in this document is a newly discovered defect in the
signal path.**

**And the blast radius is bounded, which is the other half of the answer.**
`ai/orchestrator.py:588-592` records that the ATR provider supplies the **fallback** stop only:
"None ... simply removes the ATR FALLBACK stop, structural stops are unaffected." Combined with
"the ATR is the last of three stop sources", a stall costs a stop only on a slot that has neither a
recipe stop nor a structural one. It does not silently widen or narrow a stop that does exist.

What this document adds is therefore **frequency, not mechanism**: the tradeoff was accepted against
one day's spot check, and the live tape is short far more often than that single sample suggests.

## Open questions, ranked

1. **What is the root cause of the stalls?** Untested. The shared ES/GC signature points upstream of
   the products. `rithmic.heartbeat_unanswered` firing every ~55 s from 13:30:48Z on 2026-08-14 is
   an unchased lead recorded in `docs/rth-open-bar-outage-2026-08-14.md`.
2. **How often is ATR actually `None` in production, and how often does that leave a slot with no
   stop at all?** Not measured. It is the outcome variable, and measuring it directly beats
   inferring it from bar coverage. This is now the highest-leverage open question, because the
   mechanism is settled and only the frequency is unknown.
3. **Is 70 to 90 % live coverage acceptable?** An operator judgement, not a technical one. It is
   plainly not new, so it has been the operating condition for every measurement taken off this
   system in the last month.

Question 2 in an earlier revision asked which `sources` the provider receives. It is answered above:
`(SOURCE_LIVE,)`, deliberately.

## Related

`docs/rth-open-bar-outage-2026-08-14.md` (the 13:28 fault),
`docs/autoheal-detection-latency-2026-08-14.md` (wedges #31 to #33 and the retraction that produced
this instrument), `tasks/lessons.md` 2026-08-14 entries, and the memories
`minute-bars-pools-history-and-live`, `history-plant-is-one-session`,
`stored-trade-frontier-lags-in-rth`.
