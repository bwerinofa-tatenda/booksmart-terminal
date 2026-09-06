# Diagnosis: the live bar label, 2026-09-06

Run because I reported to the operator that live bar persistence had stopped for 17 days. **That
report was wrong.** This file records what is actually true, and the two errors I made getting here.

## Verdict

**There is no persistence outage. The tape is complete and current.** What is broken is the
`source` column, and only since about 2026-08-19: real-time bars are stored under the `history`
label. The consequence is real but narrower than reported, and it lands on exactly one consumer,
the ATR.

## Phase 0, the record search, which refuted my claim before any probe

Grepping `tasks/` for the symptom's own identifier rather than for my theory returned two prior
records that between them settle the cause:

| record | what it said |
|---|---|
| `tasks/fix-plan-2026-08-20.md:28-29`, D377, measured 2026-08-24 | "the ATR's own input is not reconstructable from the database, because `minute_bars.source` records the last writer and **a heal relabels a live bar**" |
| `tasks/book-persistence-plan.md:1729`, measured 2026-08-20 01:45Z | a `source='live'` bar at **`2026-08-20 01:26:00Z`**, written at `01:27:00Z`, with 59 to 60 bars an hour sustained |

The second is decisive on its own. Today the newest `source='live'` row is `2026-08-19 20:30Z`. A
row that **was** live on 2026-08-20 is not live today, so rows are being relabelled. Nothing stopped
writing.

## Phase 1 and the controls

| check | result | label |
|---|---|---|
| `source` values ever used | only `live` and `history`; `live` ran 2026-07-08 to 2026-08-19, 59,325 rows | measured |
| History rows since 08-20 written in real time | **48,551 of 48,979, 99.1%**, `created_at - timestamp < 3 min`, continuous 08-20 00:00Z to 09-04 20:58Z | measured |
| Daily bar counts, 08-28 to 09-04 | 4,111 to 4,112 on full weekdays across 3 instruments, 3,751 on Friday ending 20:59Z, 360 on Sunday 08-30 from the 22:00Z reopen | measured |
| Bars written in the last 6 hours | zero, and **correct**: today is Sunday 2026-09-06 05:34Z and the market is shut until 22:00Z | measured |

The 99.1% figure is the control that kills the outage hypothesis. A backfill cannot write a bar 60
seconds after the minute it covers, so a `history` row with a sub-3-minute write lag was written in
real time and relabelled, not fetched later.

## Mechanism

- `feeds/bars/feed.py:164` writes `source=SOURCE_LIVE`; `:322` writes `source=SOURCE_HISTORY`.
- `seed_from_db_and_heal` (`:251`) seeds the series from **both** tapes (`:265`), then, when the
  tail gap exceeds `heal_gap_seconds` (`:284`), fetches a history replay, upserts every fetched bar
  as `SOURCE_HISTORY` (`:310-324`), and persists them (`:333`).
- `series.upsert` replaces the held bar, its provenance included, so a heal covering a minute the
  live path already delivered rewrites that minute's label.
- The ATR reads the series filtered to live only: `main.py:2453` passes `sources=(SOURCE_LIVE,)`,
  and `signals/geometry.py:274` drops every bar failing that filter.

**Why the ATR still works most of the time, which is the inference that bounds this finding.** If
the live subject had stopped delivering, the in-memory series would hold no live bar and the ATR
would be null 100% of the time. It is null about 33%. So the live path **is** delivering into
memory, and the label is lost at or before persistence rather than at ingest. Labelled `analytic`:
it is reasoning from two measurements, not a third measurement.

**What it costs, and it is the restart population.** A process that restarts reseeds from the
database. Every bar it gets back carries `history`, so the ATR accepts none of them and stays null
until 3.75 hours of fresh live frames accumulate in memory. That is the mechanism under the roughly
38% of nulls the Fable leg attributed to restarts. Neither design leg joined the two halves, and
the container restarted at `2026-09-05T23:39:43Z`, so the population is live.

## Two errors of mine, recorded because they are the same error twice

1. **"Live bar persistence stopped 17 days ago."** I ran a correct query, drew a causal conclusion
   from a single column, and skipped Phase 0. The record already held the answer, in a file whose
   own D-number I have cited this week. One grep would have caught it before it reached the
   operator.
2. **"Zero bars written in the last 6 hours."** Read as a fault. It is Sunday. The market is shut.
   I did the same thing twice in one diagnosis: treated an absence as a defect without checking
   what the healthy case looks like, which is the control step.

The general form, and it is worth carrying: **a query result is not a finding.** Both errors were
correct SQL producing a true row set, and both conclusions were false.

## What this does to the design work

- **It does not change Q1's answer.** Repair rather than gate still holds, and the reason column is
  still the right first step; this diagnosis sharpens what one of its reason values will say.
- **It removes the urgency I attached to it.** I told the operator this should run before anything
  ships because a 17-day outage would contaminate every tape measurement since. It would have. It
  did not happen, so O4, O6 and O10 are **not** blocked on it: their bars are real, complete and
  correctly timed. Only the provenance label is wrong.
- **It gives the restart population a named cause** rather than an observed correlation.

## Open

- **Why the label flips at persist time**, which is the last unpinned step and decides the fix. The
  candidates are the heal's persist writing ahead of the live flush for the same minute, and the
  heal's gap test firing routinely rather than rarely. Settling it wants a weekday probe of
  `bars.feed_status` and the heal's trigger rate, and the market is shut until 22:00Z.
- **Whether anything but the ATR reads the label.** `websocket/history_api.py:1357` asks for both
  tapes and `server.py` uses `_CHART_TAPES`, so the chart is unaffected, but that is two call sites
  read, not a census.
