# The tape has not been persisted for 24 hours, on all three products, and every health signal is green

STATUS: RAISED, NOT DIAGNOSED. Found while answering a trading question, not while looking for it.
LAST UPDATED: 2026-08-20, 02:00Z.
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

## 5. What is NOT established

- **Whether the feed stopped or only the persistence stopped.** The wedge document records book
  levels of 2,163 to 2,499 and a heatmap frame buffer filling to its 36,000 cap during this window,
  which says depth data was flowing into the process. That points at persistence rather than
  ingestion, but it was measured for a different purpose and it covers depth only, not trades.
- **Whether the 01:24Z restart caused it.** The correlation is four minutes and is hard to dismiss,
  but a shared cause is equally consistent with what is here.
- **Whether this has happened before.** No search for earlier multi-hour gaps in `trades` was run.
- **Anything about the mechanism.** No log was read on the product containers. `diagnose` has not
  been run; this document deliberately stops at the observation rather than guessing.

## 6. The next command

Read the product container logs across the boundary, which is the one thing not yet done:

    docker compose -p booksmart logs --since 2026-08-19T01:15:00Z --until 2026-08-19T01:35:00Z booksmart

Start at `--tail 200` if a time filter returns nothing, and check the newest timestamp is near now
before widening; both traps are recorded in `AGENTS.md`.
