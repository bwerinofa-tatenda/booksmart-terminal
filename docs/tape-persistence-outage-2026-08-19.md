# The tape has not been persisted for 24 hours, on all three products, and every health signal is green

STATUS: FIXED IN TREE, NOT DEPLOYED. Root cause in section 5, the fix in section 7. Found while
answering a trading question, not while looking for it.
LAST UPDATED: 2026-08-20, 06:20Z.
OWNER: unassigned. This is an incident, not a schedule item.

RELATED, AND NOT THE SAME THING: `docs/wedge-root-cause-corrected-2026-08-20.md` diagnoses the
memory wedge whose restart is the start of this window. That document is about RAM and says nothing
about persistence. The two share a timestamp and nothing else.

---

## 1. The finding

**Every high-frequency tape table stopped taking writes at 2026-08-19 01:20Z and has taken none
since.** The stack is up, the bridge is connected and heartbeating, the product processes are
reporting metrics, the depth feed is delivering book levels, and the minute-bar recorder is current.
Nothing anywhere reports a fault. The tape simply is not being stored.

The window is 24 hours and 26 minutes as of the timestamp above, and it covers a full US session
including a 75 dollar range day on gold.

## 2. The measurement

Last row accepted, by table, taken 2026-08-20 01:50Z:

| table | last write | product scope |
|---|---|---|
| `public.trades` | 2026-08-19 01:20:21Z | all three |
| `public.bbo_quotes` | 2026-08-19 01:20:24Z | all three |
| `public.delta_metrics` | 2026-08-19 01:20:20Z | all three |
| `public.svi_metrics` | 2026-08-19 01:15:30Z | all three |
| `public.session_cvd` | 2026-08-19 01:20:20Z | all three |
| `public.liquidity_dynamics` | 2026-08-19 01:20:12Z | GC |
| `public.liquidity_regimes` | 2026-08-19 01:06:24Z | GC |
| `public.large_trade_alerts` | 2026-08-19 01:14:02Z | GC |
| `public.uoa_events` | 2026-08-19 01:20:12Z | all |
| `public.hedging_pressure` | 2026-08-19 01:13:53Z | all |
| `public.absorption_events` | 2026-08-18 19:49:22Z | GC |
| `public.sweep_events` | 2026-08-18 23:55:49Z | GC |

`trades` counted **zero rows after 2026-08-19 02:00Z across every instrument in the table**, not
merely the front months. So this is not a front-month resolution problem and not a per-product
problem.

**What is still writing**, same instant, which is why nothing alerted:

| table | last write |
|---|---|
| `public.minute_bars` | 2026-08-20 01:41Z, `source='live'`, `created_at` one minute behind the bar |
| `public.system_metrics` | 2026-08-20 01:46Z, nine components on GC, all three products |
| `booksmart_data.market_briefs` | 2026-08-20 01:00Z, all three products |

And from the bridge, at 2026-08-20 01:46:08Z: `rithmic.heartbeat`, round trip 149 ms. The last 150
log lines are heartbeats and nothing else.

## 3. Why every health check reads green

Four independent signals all say the system is fine, and each is measuring something that really is
fine:

- `docker ps` shows all eight containers up, with the bridge `(healthy)`. **That healthcheck only
  proves the bridge's status loop is touching its file**, which `AGENTS.md` already warns about; it
  does not test the Rithmic connection and it certainly does not test whether anything downstream is
  storing what arrives.
- The bridge heartbeat proves the socket is alive.
- `system_metrics` proves the product event loops are alive and self-reporting.
- `minute_bars` proves market data is arriving and being written. **This is the most misleading one**,
  because a chart drawn from `minute_bars` looks completely normal for the whole outage.

The bar path and the tape path are different writers on different Rithmic plants. The bar path
survived; the tape path did not.

## 4. What this cost

Anything reading the stored tape for 2026-08-19 gets silence rather than an error. Concretely, on
gold that day the market ran from 4,417 to 4,527 with the impulse starting 12:33Z, and the stored
record carries no trade, no quote, no delta, no signed pressure, no absorption, no sweep and no
large trade for any of it. A study filtering that day will not see a quiet day; it will see no day,
and depending on the join it may silently drop the day or silently treat it as flat.

The live product had the same hole. No signal could have fired on tape state during the window
because no tape state was being computed into anything durable.

## 4b. Evidence that the live path kept working, added 2026-08-20 04:10Z

The operator's terminal, screenshotted at 2026-08-20 02:06Z, draws large-trade bubbles and
follow-through stars on gold bars from 2026-08-19 around 12:32Z, one of them labelled about 158
contracts. **Those markers cannot have come from the database.** The history hydrate serves the
`large_trades` domain from `large_trade_alerts` and `large_trade_fts` from
`large_trade_followthroughs`, and both tables are dry for that whole day: no alert between 11:00Z
and 14:00Z on any instrument, and no follow-through anywhere after 00:02:22Z. The only remaining
source is the live WebSocket stream, held in the browser's own ring.

**So the detectors were running and emitting during the window and only the storage failed.** That
narrows section 5's first bullet considerably and it also raises the cost of the outage: the live
product was working, so what was lost is the record rather than the function.

**Not yet checked:** whether that browser tab has been open continuously since before the window. If
it has, the markers are simply retained live state and the reading above holds. If it has not, they
arrived some other way and this section needs redoing.

## 5. Root cause, established 2026-08-20 04:40Z

**A boolean set once at startup, wrong for 60 seconds, held wrong for 24 hours.** The database was
never broken. The chain is six links and every one of them is in the tree.

**Link 1, the restart.** The 01:24Z VM restart brings the containers back under
`restart: unless-stopped`, which ignores the compose `depends_on` graph, so the three product
processes start alongside Postgres rather than after it.

**Link 2, the readiness gate times out.** `wait_for_postgres` (`src/booksmart/core/database.py:140`)
polls for 60 seconds, 61 attempts, then returns `False`. Its own docstring records the measurement
the budget was sized against: on 2026-08-13 Postgres accepted connections 23.7 s after the
containers started. This restart followed a memory wedge, so Postgres came up doing crash recovery
and took longer than a clean start. All three products lost the race, within a second of each other:

    01:25:09.055Z  booksmart.core.database  PostgreSQL not ready within 60s (61 attempts)
    01:25:09.056Z  booksmart.main           PostgreSQL did not become ready, running without database

The same pair appears in the ES and NQ containers. The first error out of the gate is
`CannotConnectNowError('the database system is not yet accepting connections')`, which is Postgres
saying *not yet*, not *no*.

**Link 3, the fallback fails open and never retries.** `src/booksmart/main.py:2192` logs a warning,
sets `postgres_ready = False`, and continues into the rest of startup. Nothing re-probes. The flag
is read at lines 1807, 1822, 2222, 2343 and 2829, all during startup, and there is no path that
sets it back to `True` in a running process.

**Link 4, the flag deletes the writer.** `_build_recorder_stack` (`main.py:1821-1837`) returns
`_RecorderStack(None, None, None, None, None)` when `postgres_ready` is false, so `batch_writer`
is `None` for the life of the process (`main.py:2216-2227`).

**Link 5, the writer's absence is silent by design.** Around twenty-five call sites are shaped
`if ... batch_writer is None: return` - `_persist_liquidity_marker` at `main.py:1576` is the
pattern. A missing writer is a normal, expected state on those paths, so every one of them returns
without logging. That is the whole reason 24 hours passed with nothing in any log.

**Link 6, why the survivors survived, which is why nothing alerted.** `BatchWriter` owns exactly the
tables that went dry: `recorder/batch_writer.py:83-95` maps `trades`, `bbo_quotes`,
`delta_metrics`, `session_cvd`, `svi_metrics` and `options_trades`, and the `_persist_*` handlers it
gates own the event tables in the same list. The three tables that stayed current are on different
writers that build their sessions lazily per call and so simply reconnected once Postgres was up:
`minute_bars` through `feeds/bars/repository.py`, `system_metrics` through monitoring, and
`market_briefs` through the separately initialised `booksmart_data` store.

**So `minute_bars` staying current to 2026-08-20 01:41Z is the proof, not the puzzle.** It is a
successful write to the same database, from the same process, hours into the outage. Postgres was
healthy essentially the whole time. What was broken was one process-local boolean that had already
answered the question and was never going to be asked again.

Section 4b holds and now has a mechanism: the detectors were never disabled, only their writes were,
which is why the operator's terminal drew a 158-lot follow-through star for 2026-08-19 12:32Z that
exists in no table.

## 6. What is still NOT established

- **Whether this has happened before.** No search for earlier multi-hour gaps in `trades` has been
  run. The gate has existed since at least 2026-08-13 and every unclean restart is a chance to hit
  it, so the prior is not low.
- **Whether the 19 August tape is recoverable.** `backfill/orchestrator.py:729` reads `TradeModel`,
  so the backfill path is aware of the table, but nothing has been run and GCZ6 history depth has
  not been checked.
- **Whether ES and NQ lost the same tables.** The measurement in section 2 is scoped by table, not
  by product, for everything except the GC-only rows. The `trades` count of zero after 02:00Z was
  taken across every instrument, so the answer is probably yes, but it was not asked directly.

## 7. The fix, applied in tree on 2026-08-20

Decision row **D293**. Work spec and the options that were rejected:
`tasks/tape-persistence-fix-2026-08-20.md`. Commits: diagnosis `44e049a`, spec `33ee658`, red
`6308436`, green `d92140b` and `9c9b82d`.

**Half one, the root cause: the boot is refused rather than degraded.**
`main._require_postgres_for_recorder` is called at `main.py:2202`, immediately after the readiness
block that decides `postgres_ready`, and raises `RuntimeError` when the product is configured to
record and the database is not there. `restart: unless-stopped` is already a retry loop with
exponential backoff, so the recovery needs no new subsystem, and a restarting container is a signal
an operator can see. The condition is the recorder stack's own predicate minus `postgres_ready`, so
`FEED_MODE=synthetic python -m booksmart` still boots with no database and so does a product with
the recorder deliberately off.

**This reverses a considered call, which is why it has a row.**
`tasks/d220-postgres-not-ready-on-autoheal-2026-08-13.md:154` chose the 60 s ceiling so that "a
genuinely dead database delays the degraded boot by a minute rather than blocking it". That was
right about the failure it was written for and wrong about this one.

**The trade, stated rather than buried.** This converts invisible data loss into visible total
outage. Telegram delivery and the WebSocket feed go down with the process, and during this incident
both were working. It is still the right way round, because a system that looks alive and stores
nothing is worse than one that is plainly down.

**Half two, the reason nothing alerted.** `_collect_recorder_metric` returned at its own
`batch_writer is None` gate, so with no writer every `recorder.*` series stopped **existing** rather
than going to zero. Nothing can chart an absent series and no threshold can read one. The gauge
`recorder.enabled` is now published on every path and outside the method's `try`, because a writer
whose attributes raise is exactly the state worth recording. `recorder.write_errors` also gains the
first threshold ever to read it, `delta_gt 0` at CRITICAL, which covers the half the boot guard
cannot see: the writer alive and every flush failing.

**Deliberately not done, so it is not mistaken for an oversight:** no threshold on
`recorder.enabled`. `RECORDER_ENABLED=false` is a legitimate configuration and this seam cannot tell
deliberate-off from failure without plumbing settings through the `MonitoringService` constructor.
The guard removes the failure case, so the gauge is kept as the record and the page is left to the
unambiguous condition.

**Rejected, with the reason.** Raising the 60 s budget moves the cliff rather than removing it,
because a crash-recovering Postgres has no bounded start time. Making `postgres_ready` recoverable
at runtime is correct and much the largest of the three: the stack is built once and captured by
around twenty-five closures, so it would have to be re-wired through all of them.

**Verification.** Eleven tests in `tests/test_tape_persistence_guard.py`, committed red on their own
first. Eleven mutants applied, killed and reverted, two of them aimed at the positive controls
because a control no mutation reaches can itself be the defect. Ruff clean; 5997 passed, 27 skipped
on the full suite, with seven unrelated failures in `tests/test_liquidity_frame_retention.py` that
are the other session's deliberate red commit `894c136`.

**Not deployed.** This is code, not a bind mount, so it needs the image rebuild. Read the paragraph
above about the trade before running it: a product whose Postgres is slow to recover will now
crash-loop rather than boot degraded, and to anyone who has not read this document that will look
like a regression.
