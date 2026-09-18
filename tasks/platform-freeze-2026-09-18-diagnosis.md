# Platform freeze at the NY open, diagnosis leg F1

## STATUS

- **STATUS:** COMPLETE. Read-only diagnosis leg, started 2026-09-18T20:41:06Z, reading commit
  `8e2ce1af`. Nothing in production was changed; the only file written is this one.
- **LAST UPDATED:** 2026-09-18T20:58:50Z
- **DONE:** D484 toolset preflight passed (Bash side-effect file `bashprobe-f1-unique.txt` content
  read back, `git rev-parse HEAD` returned `8e2ce1af546de2c8b428f40b8b1d21e68fcc64f3`, `wc -l
  AGENTS.md` returned 1054; PowerShell also returns HEAD). Both shells execute and return stdout.
  All five layers probed, F1-F16 below, each with its command and its control.
- **NEXT:** operator decision on the candidate fixes at the end of this file. Fix 1 is the only one
  provably sufficient before Monday 2026-09-21T13:30Z; fix 2 carries an unverified premise that must
  be checked before it is relied on.
- **DECIDED:** root cause is the ES/NQ contract expiry with no roll mechanism armed (F8-F10). The
  reconnect storm (F13), the bridge heartbeat slowness (F14) and backend overload (F12) are each
  refuted as this incident's cause, by control, and are recorded so they are not re-opened.
- **OPEN:** host state at 13:30Z (never sampled, F16); who closes the WebSocket sockets (no close
  line is logged anywhere); whether the roll gate can observe a crossover at all (fix 2's premise).

## Findings so far (each with its command)

### F1. The WS client that reconnects is caddy, not the browser directly (measured)

`docker network inspect booksmart_default` gives `booksmart-caddy-1 172.18.0.5/16`. Every
`Queued N replay events for client ('172.18.0.5', <port>)` line is therefore caddy opening a new
upstream connection to the product container, one per browser socket. The browser reaches caddy
over `https://localhost` from `172.18.0.1` (the host gateway), Chrome 153 per the caddy error log.

### F2. ES and NQ tape is ABSENT for 48 of 50 minutes at the open, GC is normal (measured)

```
select d::date, instrument, count(distinct date_trunc('minute', ts)) minutes, count(*) trades
from generate_series('2026-09-15'::date,'2026-09-18'::date,'1 day') d
join public.trades t on t.ts >= d + time '13:30' and t.ts < d + time '14:20'
 and t.instrument in ('ESU6','NQU6','GCZ6') group by 1, t.instrument;
```

| day | ESU6 minutes / trades | NQU6 | GCZ6 |
|---|---|---|---|
| 2026-09-15 | 50 / 23,235 | 50 / 14,060 | 50 / 8,583 |
| 2026-09-16 | 50 / 8,464 | 50 / 8,877 | 50 / 12,847 |
| 2026-09-17 | 50 / 12,511 | 50 / 5,248 | 50 / 12,574 |
| **2026-09-18** | **1 / 1** (14:18) | **1 / 1** (14:19) | 50 / 8,928 |

The healthy case for this exact query is 50/50 minutes on all three days, so the absence is not the
known `public.trades` RTH-hole artefact. Refuting query, run: the same query on the three prior
days, which returns full coverage.

### F3. ES and NQ are STILL dark, seven hours later (measured)

Hourly counts, `public.trades`, 09-17T20Z to 09-18T21Z: ES and NQ are 0 for every hour from 14:00Z
through 20:00Z inclusive, while GC runs 9,826 / 5,276 / 7,973 / 6,934 / 4,002 / 3,432 / 1,377. This
is an ongoing outage, not a transient at the open.

### F4. The Caddy TLS certificate hypothesis is REFUTED by control (measured)

Caddy renewed its internal certificate at 13:26:33Z, inside the storm. But renewals run every
~8h10m (03:50, 12:00, 20:10, 04:20, 12:30, 20:40, 04:50, 13:00, 21:10, 05:20, 13:26Z) and the
control kills it: the renewal at **2026-09-17T13:00:08Z** sits in an hour with **6** connection
opens, while **2026-09-16 hour 13Z had 44 with no renewal at all** (renewal that day was 12:30Z).
Certificate reload does not drive the storm.

### F5. The reconnect storm recurs and is not unique to today (measured)

Hourly `connection open` counts, GC/ES/NQ, from `docker logs` since 09-15:

| hour (UTC) | GC | ES | NQ | total |
|---|---|---|---|---|
| 09-15T13 | 6 | 4 | 4 | 14 |
| 09-16T13 | 16 | 14 | 14 | **44** |
| 09-17T13 | 2 | 2 | 2 | 6 |
| 09-17T14 | 6 | 5 | 5 | 16 |
| 09-18T12 | 7 | 4 | 4 | 15 |
| 09-18T13 | 16 | 16 | 16 | **48** |
| 09-18T14 | 5 | 5 | 5 | 15 |

Quiet hours run 2/1/1. Note GC reconnects roughly twice as often as ES and NQ in quiet hours.

### F6. Caddy logged no proxy error during the storm (measured)

`docker logs --since 13:15Z --until 14:15Z booksmart-caddy-1` returns **10 lines, all of them the
certificate renewal**. The healthy-failure case is visible in the same log: when GC was restarted at
19:04Z, caddy logged four `dial tcp 172.18.0.6:8765: connect: connection refused` at status 502. So
the error log is live and would have recorded an upstream failure. It recorded none, which rules
out caddy failing to reach the product containers as the cause of the 15 reconnects.

### F7. The reconnect storm PRECEDES the bridge heartbeat slowness on 09-18 (measured)

Minute timeline: connection opens run 13:25 to 13:38 (five in the single minute 13:30), the first
NQ FEED STALE is 13:36, and the first `rithmic.heartbeat_slow` is **13:45**, with the bulk at
14:07-14:09 and 14:15-14:29. So the storm is not downstream of the heartbeat slowness on this day.
On 09-16 the order is reversed (hb_slow from 13:00, storm from 13:09), so the two are not locked
together in either direction.

## ROOT CAUSE, layer 1: ES and NQ were pinned to September contracts that expired at 13:30:00Z

### F8. 2026-09-18 is the third Friday; ESU6/NQU6 ceased trading at the cash open (mechanism + measured)

`(Get-Date '2026-09-18').DayOfWeek` is `Friday`, day 18, so it is the third Friday of September:
quarterly expiry for the CME equity-index futures, which cease trading at 09:30 ET = **13:30:00Z**
(mechanism: CME contract specification). GCZ6 is December gold and is not involved.

The tape agrees to the minute. F2 above measures ES and NQ at 1 of 50 minutes in the open window
against 50/50 on each of the three prior days, and F3 measures them at zero for every hour since.
The platform's own options metadata states the same expiry independently: the NQ product's
`subscribe_options_underlying` command carries `{"symbol": "NQU6", "expiration_date": "20260918"}`.

### F9. Nothing on ES or NQ was able to roll the contract (measured)

The bridge resolved the front month correctly and said so nearly three hours before the open:

```
docker logs --since 2026-09-18T06:00:00Z booksmart-rithmic-bridge-1   # via bridge2.py fm
front_month_published: trading_symbol census
   9 ('GC', 'GCZ6', 'subscription')
   9 ('ES', 'ESZ6', 'subscription')
   9 ('NQ', 'NQZ6', 'subscription')
```

The products received it, logged the disagreement, and deliberately did nothing:

```
06:38:14Z  Active instrument: ESU6:CME seed=persisted resolved=confirmed override=False days_until_roll=84
06:38:14Z  Active instrument: NQU6:CME seed=persisted resolved=confirmed override=False days_until_roll=84
06:40:06Z  roll_gate.disabled trigger=startup                                  (ES)
06:40:03Z  roll_gate.disabled trigger=startup                                  (NQ)
10:39:28Z  active_instrument.push_disagrees_with_confirmed: ESZ6:CME (bridge) vs ESU6:CME (confirmed)
10:39:28Z  active_instrument.push_disagrees_with_confirmed: NQZ6:CME (bridge) vs NQU6:CME (confirmed)
```

The mechanism is `core/active_instrument.py:580-618`, `_on_feed_front_month_change`, which is
**observability only since D9**: "the Rithmic front-month flag carries no liquidity gate, so a push
is a report about a flag and not evidence that anyone is trading the contract it names ...
`commit_roll` is the only thing that moves the contract in live mode, and the roll gate is the only
thing that calls it." That comment's own next line names today's failure: "Either the crossover has
not happened yet, **or the gate is not running**."

The gate was not running. `config.py:517` defaults `roll_gate_enabled` to False, and the running
containers confirm the staging:

```
(docker inspect <c> | ConvertFrom-Json).Config.Env | Where-Object { $_ -match '^(ROLL_GATE_ENABLED|RITHMIC_CONTRACT_OVERRIDE)=' }
GC : RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX   ROLL_GATE_ENABLED=true
ES : (no override)                          ROLL_GATE_ENABLED=false
NQ : (no override)                          ROLL_GATE_ENABLED=false
```

So ES and NQ had **no roll mechanism at all**: the automatic one is disarmed and the manual one is
unset. The futures subscription stayed on ESU6/NQU6 and still is — `rithmic.subscribe_market_data`
was sent for `ESU6` at 20:30:05Z and `NQU6` at 20:30:02Z tonight, fourteen hours after they stopped
trading. `public.trades` has carried exactly three instruments since 09-14 (ESU6, NQU6, GCZ6) and
has never held an ESZ6 or NQZ6 row.

### F10. GC survived on a hand-pinned override, and the staging is inverted by design (measured)

`docker-compose.yml:68-72` records the decision: "ARMED 2026-08-24 on GC alone, operator
instruction. Safe here and only here: D10's `RITHMIC_CONTRACT_OVERRIDE` sits ahead of the gate, so
GC is inert either way and this proves the wiring without moving a contract. ES and NQ stay 'false'
and carry no override." `:136-138` and `:237-239` repeat it for ES and NQ.

The gate is therefore armed only on the product where it provably cannot act, and disarmed on the
two products that have no fallback. That is not a latent risk, it is the state that produced today's
outage.

### F11. The one log field that would have shown it was wrong reads "84 days" (measured)

`days_until_roll=84` in the boot line above is computed at `active_instrument.py:672` as
`self._calendar.days_until_roll(as_of)`, which asks the **calendar** (already on Z6) and never the
instrument actually being served. So a product sitting on a contract with six hours to live reported
84 days until roll. Nothing in the boot line, and no alert anywhere, distinguished this from health.

## The other three layers, and what the controls did to them

### F12. The product event loops did NOT stall. GC was healthy throughout (measured)

Two timers that fire on a schedule rather than on tape arrival, 13:00-14:30Z:

| day | product | `liquidity.window_flush` n / median / max | gaps > 90 s |
|---|---|---|---|
| **09-18** | **GC** | 90 / 60.0 s / **61.0 s** | **0** |
| 09-17 | GC | 89 / 60.0 s / 66.0 s | 0 |
| 09-16 | GC | 90 / 60.0 s / 62.0 s | 0 |
| **09-18** | **ES** | 44 / 61.0 s / **996.0 s** | 11 |
| **09-18** | **NQ** | 39 / 60.0 s / **923.0 s** | 7 |
| 09-17 | ES / NQ | 90 / 60.0 s / 63.0 s | 0 / 0 |

GC's 60-second timers are indistinguishable from both control days, so the GC process was not
starved, not blocked and not behind. The ES and NQ gaps are the **dead feed**, not a stall: that
flush fires on window content, and F8 shows there was none. The `feed._event_queue._queue` depth of
1292 in the GC heap census is one instant's queue depth on a process whose timers never slipped.

**So "the backend was overwhelmed" is refuted for all three products.**

### F13. The WebSocket reconnect storm is CHRONIC, and 09-16 is the control that kills it (measured)

Reconnects and the replay traffic they cost, 13:00-14:30Z:

| day | GC | ES | NQ | total reconnects | events replayed |
|---|---|---|---|---|---|
| **09-18 (incident)** | 19 | 19 | 19 | **57** | **37,413** |
| 09-16 (control) | 16 | 16 | 16 | **48** | **33,977** |
| 09-17 (control) | 4 | 4 | 4 | 12 | 11,430 |

09-16 carries 84% of the incident day's reconnects and 91% of its replay volume, and the operator
did not report 09-16 as a freeze. **The storm is therefore not what changed today.** It is a real
and chronic defect worth its own fix, but it is not this incident's cause.

The replay sizes show what it costs and why it is a defect: each product alternates between tiny
replays and full ones (GC `1208, 1436, 1436, 1, 1, 1, 1436, ...`; NQ `1, 1, 3, 3, ..., 1308, 1607,
1308, ...`). `websocket/server.py:234` explains the split — a client that subscribes on open gets a
topic-filtered replay, and one that does not "gets the unfiltered replay". Something reconnecting
here is not subscribing, so it draws the whole ring every time.

### F14. The bridge heartbeat slowness is chronic, and today's open was the QUIETEST of four days (measured)

`rithmic.heartbeat_slow` per hour, whole retained bridge log (42,536 lines, 09-14T16:35 to now):

| hour 13Z | 09-15 | 09-16 | 09-17 | **09-18** |
|---|---|---|---|---|
| hb_slow events | 21 | 23 | 24 | **1** |
| max rtt | 24,513 ms | 27,708 ms | 28,490 ms | **5,043 ms** |

Hours of 104-111 events occur on 09-17 (15Z-18Z) with no incident. The six `heartbeat_slow` lines in
the task file's opening evidence table are **background**, and today's open had fewer than any
control. This refutes bridge heartbeat latency as a cause.

### F15. What WAS unique to the bridge today happened BEFORE the open and stopped at 13Z (measured)

`rithmic.reconnecting` + `connection_error` + `websocket_error` per hour:

```
2026-09-18T09   61      2026-09-18T12   59
2026-09-18T10  166      2026-09-18T13    0   <<< the open
2026-09-18T11  185      2026-09-18T14    0
```

471 events between 09:00Z and 12:59Z. Every control day returns **0** for those hours (the only
other nonzero hours on any day are 3-5 events at 02Z, the nightly Rithmic maintenance window, which
all four days share). The earlier detail probe showed these as
`WebSocketException (0x80004005): Unable to connect to the remote server` against
`rprotocol-nyc.rithmic.com`, reasons `connection_lost` / `live_bar_connection_lost`, retry delays
48-74 s.

This matters for one reason only, and it is not that it caused the freeze: each reconnect clears the
front-month cache and re-resolves, which is why there are exactly 9 `front_month_published` events
per root and why the ESZ6/NQZ6 answer reached the products at 10:39:28Z. **The gateway instability
is what delivered the correct answer that nothing was able to act on.**

### F16. The host was not starved (measured, present-tense)

At 2026-09-18T20:56:23Z: 4.1 GB free of 15.7 GB; Docker's own limit 10.7 GiB with Postgres the
largest consumer at 2.465 GiB (23%), the three products at 476/513/608 MiB and 10.3%/1.3%/2.5% CPU.
⚠️ This is an **after-the-fact** reading and is the weakest measurement here: it cannot exclude
pressure at 13:30Z. It is listed as observed, not as a refutation. The instrument for Monday is
below.

## Ranked hypotheses and the control that separated each

| # | hypothesis | verdict | the control that decided it |
|---|---|---|---|
| 1 | ES/NQ pinned to contracts that expired at the cash open | **CONFIRMED** | GC, same host, same bridge, same open, same WS churn, full tape all day — it is the only product carrying an override. Plus 50/50 tape minutes for ESU6/NQU6 on each of the three prior days. |
| 2 | Backend overwhelmed by open-bell load (event loop starvation) | **REFUTED** | GC's 60 s timers: max gap 61 s against a 60 s median, equal to both control days (F12). |
| 3 | WebSocket reconnect storm overwhelming the products | **REFUTED as this incident's cause** | 09-16 had 48 reconnects and 33,977 replayed events with no reported freeze (F13). Chronic defect, not today's change. |
| 4 | Bridge/Rithmic heartbeat latency starving the feed | **REFUTED** | Today's open had 1 `heartbeat_slow` at 5.0 s against 21/23/24 on the three control days (F14). |
| 5 | Caddy TLS renewal or proxy failure cycling the sockets | **REFUTED** | Renewal at 09-17T13:00:08Z sits in an hour with 6 opens; 09-16T13Z had 44 with no renewal (F4). Caddy logged zero proxy errors in the window while proving the error path live at 19:04Z (F6). |
| 6 | Host memory/CPU exhaustion | **NOT REFUTED, NOT CONFIRMED** | Only an after-the-fact reading was available (F16). See the Monday instrument. |

## Verdict per layer

| layer | verdict |
|---|---|
| 1. Rithmic gateway → bridge | **Degraded before the open, healthy during it.** 471 reconnect events 09Z-12Z against 0 on every control day, then calm. It delivered the correct front month (ESZ6/NQZ6) at 10:39:28Z. Not the cause; it is the messenger nobody listened to. |
| 2. Bridge → NATS → Python | **This is the fault.** ES and NQ held subscriptions to ESU6/NQU6 through expiry and still hold them. No roll mechanism was armed on either product. GC unaffected because it is hand-pinned to GCZ6. |
| 3. Python WS → browser | **Chronically churning, not today's cause.** 57 reconnects and 37,413 replayed events in 90 minutes, against 48 and 33,977 on a control day nobody reported. Server-side close reason is not logged, so the closer is unidentified. |
| 4. Frontend | **Not measurable from here, and not implicated by anything measured.** No client-side staleness watchdog exists in `services/ws/worker.ts`, so the dark ES/NQ feed did not drive the reconnects. |
| 5. Host | **No evidence either way for 13:30Z.** Healthy now. |

## What the operator actually experienced, reconciled

"NQ and ES especially" — those two were not slow, they were **dead from 13:30:00Z and are still
dead**. "GC has a serious lag and intermittent freezing" — GC's backend was provably healthy
(F12), so GC's symptom is the chronic client-side reconnect and replay churn (F13), which is real,
predates today, and was ~90% as bad on 09-16. "It seems like it's being overwhelmed" is the natural
reading of two dead panels and one stuttering one, but no backend component was overwhelmed.

## What cannot be measured after the fact, and the instrument for Monday 2026-09-21 13:30Z

| unmeasurable | why | instrument to have running |
|---|---|---|
| Who closed each WS socket, and with what code | the server logs `connection open` and has **no** `connection closed` line anywhere; caddy access logging is off by design (`deploy/Caddyfile:27-30`, unbounded disk on a constrained host, plus the `Sec-Websocket-Protocol` token-leak channel at `:12-16`) | log close code + reason in the server's disconnect path. Until that ships: the browser's DevTools Network panel, WS tab, left open across 13:25-13:40Z — it records the close code client-side at no server cost |
| Whether the browser main thread blocked | no client telemetry is collected at all | DevTools Performance recording 13:28-13:35Z, or a `PerformanceObserver` for `longtask` logged to console. This is the one measurement that would settle layer 4 |
| Host CPU/memory/disk at the open | nothing samples it; `docker stats` is instantaneous | start before 13:00Z: `while($true){ [DateTime]::UtcNow.ToString('o'); docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}'; Get-Counter '\Memory\Available MBytes'; Start-Sleep 15 } > host-2026-09-21.log` |
| Whether ESZ6/NQZ6 had volume | the platform never subscribed to them, so no tape exists to compare | subscribe both contracts through the roll window, which is also what the volume-crossover gate needs (see fix 2) |

## Candidate fixes (candidates only, not a plan)

**1. Pin ES and NQ to the December contracts, exactly as GC is pinned.**
Add `RITHMIC_CONTRACT_OVERRIDE: "ESZ6:CME"` and `"NQZ6:CME"` to the two service blocks in
`docker-compose.yml`. Tier 1 of `_resolve_sync` (`active_instrument.py:531`) sits ahead of the
persisted `confirmed` row, so the stale ESU6/NQU6 state does not need clearing.
*Takes effect on:* a **container recreate** — compose `environment:` is read at create, not at
restart. *Tradeoff:* it is the same manual stopgap GC already carries, so it must be re-cut every
quarter and will fail the same way if anybody forgets. It is the only option that is provably
sufficient before Monday, because GC has been running on exactly this mechanism all day.

**2. Arm the volume-crossover roll gate on ES and NQ** (`ROLL_GATE_ENABLED: "true"`).
*Takes effect on:* a container recreate. *Tradeoff, and it needs checking before anybody relies on
it:* `recorded_max_volume_contract` (`core/contract_state.py:130-177`) resolves the front month from
**live bars only**, and the platform subscribes to one contract at a time. If only ESU6 ever has
live bars, the gate can never observe a crossover and can never fire — a deadlock that would make
this fix inert rather than wrong. `public.trades` having never held an ESZ6 or NQZ6 row is
consistent with that reading. Verify before trusting it; do not ship 2 instead of 1.

**3. Make the expiry visible, since today's silence is the real defect.**
`_build_info` (`active_instrument.py:672`) reports `days_until_roll` from the calendar's front month
rather than from the contract being served, which is why a product six hours from expiry logged
"84". Compute it for the served instrument and alert CRITICAL under a threshold.
*Takes effect on:* image rebuild plus deploy.

**4. Promote `active_instrument.push_disagrees_with_confirmed` from `logger.info` to a monitoring
alert.** It fired on both products at 10:39:28Z, 2 h 51 m before the outage, and its own source
comment already names today's case: "Either the crossover has not happened yet, or the gate is not
running." This is the cheapest of the four and would have given nearly three hours' warning.
*Takes effect on:* image rebuild plus deploy.

**5. Separately, and not for Monday: the chronic reconnect and replay churn (F13).** Log the close
code first — fixing churn whose cause is unidentified is guesswork. Then bound the unfiltered replay
a non-subscribing client draws (`server.py:234`).
*Takes effect on:* image rebuild plus deploy.

## Anti-goal

Do not recreate the containers to apply fix 1 or 2 without first capturing what is needed from the
current logs: container logs here are unrotated `json-file` and the bridge's own retention already
starts at 09-14T16:35. A recreate destroys the evidence this report is built on.
