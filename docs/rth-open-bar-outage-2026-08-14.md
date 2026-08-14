# RTH-open minute-bar outage: diagnosis, 2026-08-14

**Status: root cause found, nothing fixed.** The no-autonomous-bug-fixes rule applies; the change
this argues for is described at the end and is not made. Written before reporting to the operator,
per the artifact-durability rule in `AGENTS.md`.

**What it is.** For the last three trading days the live minute-bar feed has died at 13:28 UTC,
two minutes before the 09:30 ET RTH open, on all three products at once, and has stayed dead for
21 to 23 minutes. That is the single most important 20 minutes of the trading day.

## The measurement

Prompt writes only, defined as a row whose `created_at` falls 20 s to 3 min after its own bar
minute. Gaps over 10 minutes, 7 days to 2026-08-14:

| product | 08-12 | 08-13 | 08-14 |
|---|---|---|---|
| GCZ6 | 13:28 to 13:51, 23 min | 13:28 to 13:49, 21 min | 13:28 to 13:51, 23 min |
| ESU6 | 13:28 to 13:50, 22 min | 13:28 to 13:49, 21 min | 13:28 to 13:51, 23 min |
| NQU6 | 13:28 to 13:50, 22 min | 13:28 to 13:49, 21 min | 13:28 to 13:51, 23 min |

Same start minute, all nine cells. **It begins on 08-12**: there is no gap over 10 minutes at 13:28
on 08-07, 08-10 or 08-11, so this is three days old rather than long-standing.

All three products failing in the same second points at the bridge, which is shared, rather than at
any product process.

## Root cause

`services/rithmic-bridge`, and it is the known single-session HISTORY_PLANT constraint:

```
rithmic.live_bar_connection_error
BookSmart.Rithmic.HistoryPlantBusyException:
  live-bar HISTORY_PLANT busy: rp_code=[13, permission denied]
  at BookSmart.Rithmic.LiveBarClient.RunAsync(...) LiveBarClient.cs:140
```

The live-bar client and the history replay client compete for one HISTORY_PLANT session. When a
replay holds it, the live-bar login is refused with `rp_code=13`.

**What makes it a 21-minute outage rather than a 2-second one is the backoff.** Observed reconnect
delays on 08-14, `reason=live_bar_connection_lost`:

```
attempt 1  1.1 s     attempt 5  12.9 s
attempt 2  2.1 s     attempt 6  40.0 s
attempt 3  4.8 s     attempt 7  64.1 s
attempt 4  6.8 s
```

Exponential with no ceiling visible in the observed range. The plant is free again long before
attempt 7, so most of the outage is the client waiting, not the resource being held. 31
`live_bar_connection_lost` reconnects in this container's lifetime.

Sequence on 08-14, GC:

```
13:29:00  last prompt bar write
13:30:48  rithmic.heartbeat_unanswered begins
13:31:52  live_bar_connection_lost, reconnect attempt 1
  ...     attempts 2 to 7, backoff growing to 64 s
13:53:20  bars 13:29 to 13:53 written in ONE batch by the startup gap-fill replay
13:54:00  prompt writes resume, 1 min lag
```

## Two things that are NOT the cause, both ruled out by control

**Docker wedge #31 is not the cause.** On 08-13 the same 21-minute gap ran with Docker
demonstrably healthy: the previous recovery finished 12:32:36Z and the next wedge did not begin
until ~13:49:51Z (detected 13:56:34Z at `downSeconds=403`). The gap opened and closed inside that
healthy window and **resolved itself with no restart**. On 08-14 a wedge merely overlapped it.

**The application is not stalled.** Through the 08-14 gap the GC container logged
`liquidity.window_flush` every 60 s carrying 1,400 to 2,300 MBO book events per window, plus
regime evaluations, an AI cycle at 13:30:00 and scheduler jobs. The tick path never faltered. Only
the bar path stopped. This is a bar-feed fault, not a process fault.

## Why the fault is silent

`booksmart.feeds.bars.feed` logs `bars.feed_status` **once, at startup, and never again**. There is
no periodic bar-feed heartbeat, no staleness warning and no log line when delivery stops. Nothing
in the product containers records this outage at all; it is visible only by comparing `created_at`
against the bar minute in Postgres, or in the bridge log.

## Measurement trap this diagnosis fell into first

**`minute_bars.source` does not record provenance and cannot date anything.** On every startup the
app issues a 30-day replay (`start=2026-07-15 ... end=2026-08-14` at 13:53:21Z on 08-14), which
re-stamps `source` across the whole month while leaving `created_at` untouched. Both directions
occur: rows written live at 13:21 to 13:29 on 08-14 now read `history`, and rows batch-written by a
backfill at 15:14:30 on 08-13 read `live`.

Reading `source` alone produced a confident and completely wrong conclusion, that the live writer
had been absent for 17 hours. **`created_at` is the only field that dates a row.** Use
`created_at - timestamp` to separate prompt writes from backfill.

## The consequence for the proposed autoheal bar-staleness detector

**Do not build it as specified.** The proposal was to treat bar staleness as an earlier detector of
the Docker wedge and trigger the existing recovery, which is `wsl --shutdown` on a live trading
stack. The control above shows bar staleness is a *different* fault that self-resolves. A detector
at a 5 or 10 minute threshold would therefore have fired at 13:33 to 13:38 on each of the last
three trading days and restarted the whole stack two to eight minutes into the RTH open, to
"recover" something that was already recovering on its own.

Rate over 7 days for reference: 36 to 42 gaps over 5 minutes per product, 24 to 30 over 10 minutes,
against 31 genuine wedges in the autoheal's entire recorded life.

## The change this argues for, finished but unapplied

Two, independent, neither made:

1. **Cap the live-bar reconnect backoff.** The resource is free within seconds; the client waits
   minutes. A ceiling of roughly 5 s on `reason=live_bar_connection_lost` would cut a 21-minute
   outage to well under a minute, and it does not touch the single-session constraint at all.
   `services/rithmic-bridge`, `ReconnectionPolicy`. Needs a bridge rebuild and redeploy.
2. **Give the bar feed a periodic status log.** `bars.feed_status` already exists and is already
   built; it is emitted once. Emitting it on an interval makes this class of outage visible without
   a database query.

Neither is a wedge detector, and the autoheal script should not be changed on the strength of this.

## Open, not investigated

`rithmic.heartbeat_unanswered` has fired 66 times, roughly every 55 s, continuously from 13:30:48Z
to 14:30:48Z, and is still firing now while bars flow normally at a 1.4 min lag. It precedes the
bar loss by about one minute, so it may be the trigger rather than a symptom, but a warning that
persists for an hour across a healthy feed is not yet understood. Not chased here.
