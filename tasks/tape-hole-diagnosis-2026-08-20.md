# The 2026-08-20 tape hole, and what it actually was

STATUS: CLOSED. The reported symptom is the standing defect, not a new incident. The one real defect
        the run did find is fixed, gate-green and recorded as **D313**.

LAST UPDATED: 2026-08-20, about 18:20Z. ⚠️ This read `20:20Z` and that was the LOCAL wall clock
              wearing a `Z`, two hours ahead of the thing every other stamp in this file is measured
              against. `git log --format=%cI 833b89d` returns `2026-08-20T20:14:16+02:00`, so the
              commit this line describes was made at 18:14Z. Every other timestamp here came out of
              psql or a container log and is genuinely UTC; only the hand-written one was wrong,
              which is the shape to watch for, since a wall-clock reading is the one nothing checks.

**DONE**

| Step | Commit | What landed |
|---|---|---|
| 1 | `9f01ab5` | This file, with the seven ruled-out hypotheses and the command that killed each |
| 2 | `ea24fc4` | The red test, committed alone, failing on its own assertion |
| 3 | `13ef512` | Tape freshness gets its own session; mutation killed, gate green |
| 4 | this commit | The **D313** row and this block |

Gate at `13ef512`: **6103 passed, 27 skipped**, against a 6102 baseline, the delta being exactly the
new test. `ruff check src scripts tests` clean.

⚠️ **NOT LIVE.** The fix is Python in the image, so it needs the rebuild and rides the 07:11Z deploy
on 2026-08-21. Until then the coupling stands.

## What I thought I had, and why that was wrong

Mid-session I read `public.trades` at a moment when its newest live row was `17:15:50Z` while
`system_metrics` was current at `17:45:46Z`, and I wrote that up in context as a live tape-persistence
outage in progress. That framing was wrong, and the thing that refuted it is the control, not another
probe of the broken case.

The hole itself is real and measured. All three products stop together and resume together:

| Minute (UTC) | GC | ES | NQ |
|---|---|---|---|
| 17:14 | 137 | 1270 | 401 |
| 17:15 | 93 | 1266 | 751 |
| 17:16 | 18 | 352 | 258 |
| 17:17 to 17:47 | 0 | 0 | 0 |
| 17:48 | 14 | 687 | 320 |

Last row of any source is `17:16:08.066402Z`. Re-queried after the tape recovered, the window
`17:16:09Z` to `17:47:00Z` holds **0 trades and 0 bbo quotes**, so the rows are lost rather than late.

## The control, which is what settles it

RTH minutes present for `ESU6`, `source='live'`, 13:30Z to 20:00Z, out of 390:

| Date | Present | Missing |
|---|---|---|
| 2026-08-12 | 371 | 19 |
| 2026-08-13 | 342 | 48 |
| 2026-08-14 | 280 | 110 |
| 2026-08-17 | 298 | 92 |
| 2026-08-18 | 298 | 92 |
| 2026-08-20 (partial) | 71 | 192 of 263 elapsed |

Every day loses RTH minutes. A 32-minute hole sits inside the normal range. This is the defect already
recorded as "public.trades has permanent RTH holes" and "the stored-trade frontier lags inside RTH",
and it is not something that started today.

⚠️ **What IS worse than baseline is today's rate.** 71 of roughly 263 elapsed RTH minutes is 27 percent
coverage, against 76 percent on 08-18. The plausible reading is recovery from the 08-19 feed-dark day,
but that is not measured and it matters.

## Ruled out, each by a command

| Hypothesis | Verdict | The measurement that killed it |
|---|---|---|
| The feed went dark | Refuted | `last_tick_age_seconds` never above 4.8 s through the whole window; `trade_count` climbs 246,790 to 258,374 across the hole |
| NATS dropped ticks | Refuted | `nats_dropped_ticks` = 0 for every minute, all three products |
| The batch write failed | Refuted | `write_errors` = 0, `rows_dropped` = 0, and zero `recorder.batch_write_failed` lines in 60 minutes of logs on all three containers |
| The rows were misstamped and landed elsewhere | Refuted | Hourly histogram over 12 hours is smooth with no anomalous bucket; zero future-stamped rows |
| The write path never commits | Refuted | `core/database.py:107` commits on success and re-raises on failure, so a silent drop is not available |
| `runtime_flags.SEEDING_ACTIVE` stuck True | Refuted | The recorder holds its own NATS connection and `recorder/capture.py:294,306` carry no such guard; the flag gates the indicator handlers, not the tape |
| Postgres down, disk full, lock contention, memory wedge | Refuted earlier the same session | Postgres up 40 h and answering; D: 304 GB free; `pg_stat_activity` idle after COMMIT; products 642 to 685 MB |

`rows_written` climbing through the hole is **not** evidence the tape was writing. It is a
cross-table counter and the heatmap columns dominate it. The per-table gauge is `flush_ms_trades`,
and reading a shared counter as a per-table one is the mistake to avoid repeating here.

## `db.tape_stalled` behaved correctly, and that is not the bug

It stayed 0 while `tape_live_age_seconds` climbed to 1,922 s. Its threshold is three hours
(`monitoring/service.py:120-128`), set for the 30-hour outage it was built after. A 32-minute hole is
below it by design. Alerting at 32 minutes would fire on the standing defect every single day.

## ▶ The real defect: one poisoned connection blacks out the whole DB probe cycle

`monitoring/service.py:894-919` opens **one** `get_pg_session()` and runs every DB probe inside it:
`pgdata_bytes`, nine `hypertable_size` probes, then `_collect_tape_freshness`. Each loader catches its
own exception and continues without rolling back. So when the pooled connection is invalidated
mid-cycle, the first probe fails on the real disconnect and every later probe on that session raises:

```
sqlalchemy.exc.PendingRollbackError: Can't reconnect until invalid transaction is
rolled back.  Please rollback() fully before proceeding
```

Measured on 2026-08-20, all three products at once, 13 failed probes per cycle for the cycles at
17:24, 17:25, 17:26, 17:27 and 17:28, then self-healed:

| Container | Cycles affected |
|---|---|
| `booksmart-booksmart-1` | 17:24, 17:25, 17:26, 17:27 |
| `booksmart-booksmart-es-1` | 17:24, 17:25, 17:26, 17:27, 17:28 |
| `booksmart-booksmart-nq-1` | 17:24, 17:25, 17:26, 17:28 |

**Why it matters, and it is not the capacity gauges.** `db.tape_stalled` is a CRITICAL alert, and the
comment directly above it at `service.py:115-119` states its design intent: it is deliberately not
conditioned on the recorder flags, because it should keep working "when the reason is one no guard
anticipated". Today it is the last probe in a cycle that nine capacity-reporting probes can poison.
For roughly five minutes the tape-stall detector could not evaluate at all, on all three products
simultaneously. The outage it exists to catch is a three-hour one; a five-minute blind spot did not
cost anything today, but the coupling is real and the failure is silent at the alert layer.

That is the whole of the finding: a capacity gauge failing must not be able to disable a safety
detector.

## DECIDED

- **The fix gives `_collect_tape_freshness` its own session** rather than adding a rollback between
  probes. Both restore the cycle, but only the first restores the property the code's own comment
  claims, which is that this detector does not depend on anything else in the cycle succeeding. The
  rollback variant keeps the detector's fate tied to one connection shared with nine probes that
  exist only for capacity reporting.
- **No alert threshold changes.** Three hours is correct for what this detector is for, and lowering
  it would fire daily on the standing RTH-hole defect.
- **The standing RTH-hole defect is not reopened here.** It is recorded, it is not new, and it is a
  larger piece of work than this file's scope.

**OPEN**

- Today's 27 percent RTH coverage against a 76 percent baseline is **not measured and it matters**.
  It may be recovery from the 08-19 feed-dark day or it may be a real degradation. Re-measure on the
  first full clean session after the redeploy.
- The Rithmic heartbeat is degraded (`heartbeat_unanswered` every 30 s, `rtt_ms` frozen at 24,130)
  with a runaway options-discovery loop walking OG2 to G3R every 30 s. Separate from this file.

## Verification, for a cold reader

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select count(*) from public.trades where ts >= '2026-08-20 17:16:09+00' and ts < '2026-08-20 17:47:00+00';"
$env:PYTHONPATH="src"; python -m pytest tests/test_monitoring_service.py -q
```

The first returns 0 and stays 0; the hole is permanent, which is the standing defect's signature.
