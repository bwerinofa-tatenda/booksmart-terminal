# Diagnosis: why the feed queue still fills on NQ and at the ES close

## STATUS

- **STATUS:** complete. Two causes, one for each burst family. One part is measured only for 13:25Z to 14:39Z; see OPEN.
- **LAST UPDATED:** 2026-10-06T08:36:25Z (pasted from `[DateTime]::UtcNow`, the stamp of the last measurement)
- **TOOLS:** PowerShell works. `Bash` failed its first call twice (both legs) with `ENAMETOOLONG: name too long, uv_spawn`; not used.
- **REVISION:** `e33445b663a0614ffe2944798aba56e6a3547f8a`. Every `file:line` here is against it. (The first leg's stub named `90149c3d`; nothing was measured against that.)
- **DONE:** shell check; Phase 0 record search; per-sample probe on `public.system_metrics`; exchange and stored event rates; the 2026-10-05 open-probe files tabulated; product logs for the burst windows; control.
- **NEXT:** nothing for this leg. The next measurement is OPEN 1, at the next cash session.
- **OPEN:**
  1. Host counters exist only for 13:25:04Z to 14:38:34Z. The NQ bursts at 14:42Z to 14:50Z, 15:09Z to 15:30Z and 19:45Z to 19:51Z have the same stored signature but no host measurement.
  2. What loaded the host at 14:25Z, 14:27Z and 14:34Z is not identified. The dashboard connecting 9 s before the first saturated round is an observation, not a cause.
  3. The ES consumer's real capacity in the 19:59:59Z second was not measured, so "the surge exceeds an unstarved loop" is mechanism, not measured.
  4. Not read, to hold the cost rule: fix plan OPEN 1, 11, 12 and D-9, review MAJ-1 text, `tasks/vp-go-live-2026-10-04.md` rows 48 to 52.

Brief: `tasks/queue-bursts-diagnosis-brief-2026-10-06.md`.

## Answer

| Burst | Cause | Label |
|---|---|---|
| ES 114,025 and NQ 7,697 drops at 20:00Z | An input surge at the cash close. ES dropped from 19:59:52.9Z to 20:00:10.0Z, NQ from 20:00:00Z to 20:00:09Z. The 19:59Z minute is rank 1 of 391 for both (ES 38,318 trades, 28 times its median; NQ 8,301, 15 times), and 19:59:59Z is the session's busiest second for both. | Surge **measured**; "above what one loop thread can consume" **mechanism** |
| NQ 46,829 drops at 14:34:52Z to 14:35:41Z, and the deep queue at 14:25Z to 14:27Z | The host ran out of CPU (94 to 95% total, paging 2,300 to 7,500 pages/s), single-thread speed in the guest fell by 1.35 to 1.6 times, and NQ's loop thread, which already needs 62% of a core, went to 97 to 99.6% on-CPU and stopped keeping up. Input in those minutes was ordinary. | **Measured** |
| NQ 10,426 drops at 14:47Z to 14:49Z, deep queue 14:42Z to 14:50Z, 15:09Z, 15:10Z, 15:30Z | Same stored signature (ordinary input, loop lag about 500 ms, guest CPU gauge 48 to 53, flushes stretched). No host counter covers them. | **Mechanism** (OPEN 1) |

They are two causes. The close is too much input for a few seconds. The NQ morning bursts are too little CPU for ordinary input.

## Phase 0: the record

`Grep queue_overflow_drops` over `tasks/` and `docs/`: 104 hits in 35 files. Two prior claims compete:

| Prior claim | Where | Shelf life |
|---|---|---|
| H3, "the loop thread is starved of CPU from outside the guest", best supported, **not measured on 2026-10-02** | `tasks/queue-overflow-diagnosis-2026-10-04.md:548` | Carried in as H2 below. It is now measured for 14:25Z to 14:36Z on 2026-10-05. |
| H6, "a connected dashboard client", ruled out as necessary or sufficient | same file, `:520` to `:537`, `:550` | Measured on the old consumer, before D622. Re-tested as H3 below; the ruling stands for in-process cost. |

## Phase 1: the probe

Prediction written before the run: if a slow loop is the cause, `event_loop/lag_ms` is at or above 1,000 in NQ's drop samples and under 100 on GC in the same samples.

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart
-- public.system_metrics, columns time/component/metric_name/value/instrument, one sample per ~42 s,
-- pivoted per instrument on round(epoch/4)*4, for 14:32-14:39Z, 14:46-14:52Z, 19:58-20:03Z
```

Every sample where the drop counter moved (the counter is cumulative since the 06:07Z start):

| Sample (Z) | Product | Counter | Added |
|---|---|---|---|
| 14:35:55 | NQ | 44,279 | 44,279 |
| 14:36:37 | NQ | 46,829 | 2,550 |
| 14:48:16 | NQ | 47,064 | 235 |
| 14:49:02 | NQ | 57,070 | 10,006 |
| 14:49:50 | NQ | 57,255 | 185 |
| 20:00:32 | NQ | 64,952 | 7,697 |
| 20:00:48 | ES | 114,025 | 114,025 |

The drop samples and their neighbours (`lag_ms` is the maximum since the previous sample, `monitoring/service.py:592`):

| Sample (Z) | Product | Depth | lag_ms | flush_ms | Guest CPU gauge |
|---|---|---|---|---|---|
| 14:34:04 | NQ | 0 | 2,458 | 23 | 39 |
| 14:35:04 | NQ | 27,019 | 1,649 | 841 | 45 |
| 14:35:56 | NQ | 50,000 | 2,598 | 17,285 | 58 |
| 14:34:36 | GC | 0 | 1,080 | 502 | 34 |
| 14:35:36 | GC | 268 | 773 | 1,011 | 55 |
| 14:35:24 | ES | 2,144 | 568 | 369 | 52 |
| 14:47:24 | NQ | 47,468 | 406 | 1,699 | 50 |
| 14:49:04 | NQ | 50,000 | 511 | 3,247 | 53 |
| 14:48:48 | GC | 0 | 477 | 36 | 50 |
| 20:00:08 | ES | 26,539 | 1,217 | 431 | 39 |
| 20:00:20 | GC | 1 | 230 | 33 | 45 |
| 19:59:52 | NQ | 84 | 437 | 975 | 38 |

Verdict on the prediction: half right. Lag is above 1,000 on NQ at 14:34Z to 14:36Z, and GC is at 1,080 and 773 in the same samples, not under 100. So the slow loop at 14:35Z is common to all three products, and lag alone doesn't fill a queue (NQ 14:34:04: lag 2,458, depth 0; NQ 20:02:40: lag 1,678, depth 92). At 14:47Z to 14:49Z NQ's queue is full with lag near 500.

Two premise notes. `process/cpu_pct` is `psutil.cpu_percent()`, the whole guest, not the process (`monitoring/service.py:638`); it reads 28 on average for all three. `bridge/trade_count` is one bridge-wide counter, the same on every product.

## Hypotheses, ranked before testing

| | Hypothesis | Prediction | Result that refutes it |
|---|---|---|---|
| H1 | Input surge: arrivals exceed what the consumer can take | The drop minutes rank in the top 2% of the session by exchange trades and stored quotes | The drop minutes rank ordinary, or busier minutes passed with no depth |
| H2 | The loop thread is slowed from outside the guest (prior H3) | Host CPU and the single-thread calibration are worse in the burst rounds; the thread is on-CPU, not waiting | Host and calibration flat in burst rounds |
| H3 | A connected dashboard client adds in-process work to the loop (prior H6) | With a client connected and the host calm, NQ's thread sits well above its no-client level | Same thread load with and without a client when the host is calm |
| H4 | Blocking work on the loop (recorder flush, a history query, a periodic job) | The thread is off-CPU while the queue fills; a job lines up with the burst minutes | The thread is on-CPU at 97% or more |
| H5 | The database stalls and back-pressures the consumer | Long flushes precede depth, on all products, and the thread waits | Flush is short when depth begins; the thread is on-CPU |

## Tests

### H1, input. Confirmed for 20:00Z, refuted for the NQ morning bursts

`public.minute_bars` (`source='history'`), 13:30Z to 20:00Z, 391 minutes per product. Median trades per minute: ES 1,368, NQ 551, GC 61.

| Minute (Z) | NQ trades | NQ rank | NQ stored quotes | Quote rank | ES trades | ES rank | NQ queue |
|---|---|---|---|---|---|---|---|
| 13:30 | 5,601 | 2 | 28,933 | 1 | 7,521 | 7 | peak 537 |
| 14:00 | 3,439 | 4 | 20,224 | 3 | 6,557 | 8 | peak 240 |
| 14:25 | 1,279 | 51 | 5,579 | 52 | 3,574 | 32 | 18,951 |
| 14:35 | 638 | 160 | 6,039 | 47 | 2,651 | 62 | 50,000, drops |
| 14:47 | 517 | 215 | 4,230 | 86 | 1,709 | 149 | 47,468 |
| 14:49 | 458 | 250 | 3,411 | 111 | 1,039 | 263 | 50,000, drops |
| 15:10 | 698 | 142 | 4,521 | 77 | 2,174 | 91 | 25,374 |
| 19:59 | 8,301 | 1 | 15,401 | 7 | 38,318 | 1 | drops |

NQ took five times the quotes and nine times the trades at 13:30Z with a queue of 537, then filled at 14:35Z on ordinary input. Input is not the cause of the morning bursts (**measured**).

At the close it is. Busiest stored seconds of the session (`public.trades`, `public.bbo_quotes`):

| Product | Second (Z) | Trades | Quotes | Next busiest second outside the close |
|---|---|---|---|---|
| ES | 19:59:59 | 5,302 | 606 | 18:05:10, 1,488 trades |
| NQ | 19:59:59 | 948 | 1,501 | 13:30:01, 525 trades and 1,663 quotes |

Overflow log lines (`NATS event queue overflow: dropped=N`), from `docker logs` captured to the scratchpad:

| Product | First drop (Z) | Last thousand mark (Z) | Dropped | By type |
|---|---|---|---|---|
| ES | 19:59:52.946 | 20:00:09.976 | 114,025 in 17 s | mbp 61,972, bbo 36,903, trade 15,150 |
| NQ | 20:00:00.3 | 20:00:09.4 | 7,697 | (cumulative with the morning) mbp 40,581, bbo 23,127, trade 1,244 |
| NQ | 14:34:52.903 | 14:35:41.4 | 46,829 | at 14:51Z cumulative: mbp 35,590, bbo 20,844, trade 821 |

ES's queue was 0 at 19:59:20Z, so it took in 50,000 and dropped 114,025 more in at most 50 s, about 6,700 a second dropped during the 17 s on top of what it consumed. At 20:00Z GC's lag is 230 ms and NQ's is 143 to 437, so there is no sign of a common slowdown then (**observed**; no host counter exists for 20:00Z).

### H2, host starvation. Confirmed for 14:25Z to 14:36Z

Source: the 80 rounds another session's `open-probe.ps1` left in `tasks/queue-overflow-diagnosis-2026-10-04/open-2026-10-05` (13:25:04Z to 14:38:34Z). Tabulated by a throwaway script, `qb_probe.py`, in the scratchpad: Windows host counters, `calib.py` wall time (a fixed single-thread loop in each container), and the main thread's on-CPU and run-queue shares from `/proc`.

Prediction written before the run: under H2 the host's CPU rises by 15 points or more and NQ's calibration by 20% or more in client rounds; under H3 the calibration is flat.

Every round of the 80 with host CPU at or above 85%, NQ calibration at or above 700 ms, or NQ's thread at or above 95% on-CPU:

| Round (Z) | Host CPU % | Host queue | Host pages/s | NQ calib ms | NQ on-CPU % | NQ run-queue % | ES on-CPU % | GC on-CPU % | NQ queue, nearest sample |
|---|---|---|---|---|---|---|---|---|---|
| 14:25:16 | 93.8 | 3.3 | 2,305 | 704 | 96.7 | 1.9 | 57.9 | 44.7 | 18,951 at 14:25:48 |
| 14:27:13 | 95.4 | 8.3 | 5,030 | 828 | 98.9 | 0.3 | 37.1 | 37.9 | 2,766 at 14:27:36, lag 1,537 |
| 14:30:58 | 69.3 | 0.7 | 837 | 598 | 96.6 | 1.7 | 40.8 | 41.5 | under 5,000 |
| 14:34:45 | 95.3 | 2.3 | 7,467 | 708 | 98.0 | 1.2 | 76.6 | 80.7 | first drop 14:34:52.9 |
| 14:35:46 | 75.9 | 1.0 | 43 | 781 | 99.6 | 0.0 | 23.9 | 18.3 | 50,000 at 14:35:56 |

Means, same script:

| Rounds | n | Host CPU % | Host queue | Pages/s | Calib NQ / ES / GC ms | On-CPU NQ / ES / GC % |
|---|---|---|---|---|---|---|
| 13:30:00Z to 14:25:07Z | 59 | 47.9 | 0.5 | 498 | 524 / 543 / 541 | 62.0 / 27.1 / 33.4 |
| 14:25:07Z to 14:38:34Z | 15 | 68.6 | 1.6 | 2,999 | 610 / 642 / 566 | 78.9 / 41.0 / 43.0 |

- All three rounds at 90% host CPU or more are burst rounds, and no round before 14:25Z reaches 85% (**measured**).
- The calibration reports `cpu_ms` equal to `wall_ms`, and the loop thread's run-queue wait is 2% or less. The guest sees a slow CPU, not a queue, which is what the prior diagnosis predicted for a stall the guest can't see (**measured**).
- The arithmetic closes: 62% of a core times 704/524, 828/524, 708/524 and 781/524 gives 83%, 98%, 84% and 92%, against 96.7 to 99.6% observed (**mechanism**; the remainder is not attributed).
- The host is also short of memory: 320 to 900 MB available, and paging in the thousands of pages a second in the burst rounds. CPU and paging are not separated here.

### H3, the dashboard client. Ruled out as in-process cost; it stays as a marker of host load

Client sessions on NQ, from `WebSocket client connected` and the `websocket.heat_evictions ... total=` line that `_forget_client` logs on disconnect (`websocket/server.py:865`). The same client connects to all three products in the same second.

| Window (Z) | Client | NQ samples | NQ depth 5,000+ | NQ avg depth | NQ avg lag | ES avg lag | GC avg lag |
|---|---|---|---|---|---|---|---|
| 13:30 to 14:25 | none (last one left 13:09:50) | 77 | 0 | 85 | 158 | 118 | 159 |
| 14:25:07 to 14:52:31 | connected | 35 | 13 | 11,333 | 570 | 276 | 281 |
| 14:52 to 15:08, 15:45 to 16:07 | none | 54 | 0 | 100 | 302 | 159 | 171 |
| 15:07:55 to 15:45:03 | connected | 52 | 3 | 1,144 | 366 | 160 | 208 |
| 16:07:24 to 19:36:19 | connected | 309 | 0 | 15 | 128 | 130 | 109 |
| 19:36 to 19:51 | none | 20 | 2 | 752 | 519 | 436 | 263 |

16 of the 18 deep samples sit in the first two client sessions, and the first saturated host round (14:25:16Z) is 9 s after the connect at 14:25:07Z. But:

- With a client connected and the host calm, NQ's thread is at its no-client level: 64.6% at 14:28:11Z (calib 572) and 63.2% at 14:29:07Z (calib 488), against 62.0% with no client (**measured**). The in-process cost of a client is not visible.
- A client was connected for 3.5 hours from 16:07Z with no deep sample, and two deep samples at 19:47Z and 19:50Z had none. Neither necessary nor sufficient, as the prior ruling said.
- The calibration runs in its own process and slowed in the burst rounds. Work inside the product process can't do that.

Whether the dashboard was open in a browser on this host, which would make it the host load, is not known: caddy logged nothing for the window (`docker logs booksmart-caddy-1`, 0 bytes) and the product only sees caddy's address.

### H4 and H5, blocking work and the database. Ruled out

- NQ's loop thread is 97 to 99.6% on-CPU in the burst rounds. A thread blocked on I/O or a lock is off-CPU.
- Flush time is short when the depth begins (NQ 14:34:04Z: flush 23 ms, lag 2,458; 14:35:04Z: flush 841 ms, depth already 27,019) and long only once the loop is saturated (17,285 ms at 14:35:56Z). The long flush is the effect (**mechanism**: the flush's wall time includes its wait for the starved loop).
- A minute-by-minute pivot of NQ's log events (`qb_pivot.py`, burst against calm minutes) shows no job that runs in burst minutes and not in calm ones; the only line with a rate above zero in one and zero in the other is the overflow line itself.

## The control: what differs on GC and ES

GC and ES run the same code on the same host and met the same slowdown: their calibration and on-CPU share rise in the same rounds (ES 57.9 to 84.1%, GC up to 80.7%), and their lag doubles in the first client window. They don't fill because they start with headroom and NQ doesn't.

| Product | Loop thread on-CPU, host calm | Headroom before 100% | Stored quotes per minute | Rows written 13:30Z to 20:05Z |
|---|---|---|---|---|
| NQ | 62.0% | 1.6 times | 3,517 | 1,862,043 |
| GC | 33.4% | 3.0 times | 706 | 421,285 |
| ES | 27.1% | 3.7 times | 407 | 1,139,883 |

A slowdown of 1.35 to 1.6 times saturates NQ and leaves the other two at 45 to 85%. NQ's steady load is the higher one because its quote stream is five to nine times theirs (**measured** rates; the per-event cost split on NQ's thread was not profiled).

At 20:00Z the control reads the other way: GC has no close surge (109 trades in the 19:59Z minute, rank 93) and its queue stays at 1. ES and NQ both have their busiest second of the day and both drop.

## Ruled out

| Cause | What ruled it out |
|---|---|
| Input surge, for the NQ morning bursts | 13:30Z carried 5 times the quotes and 9 times the trades with a queue of 537 |
| Host starvation, for the 20:00Z burst | GC lag 230 ms and NQ lag 143 to 437 ms in the same seconds (observed only; no host counter at 20:00Z) |
| In-process cost of a dashboard client | Same NQ thread load with and without a client when the host is calm; 3.5 client hours with no deep sample |
| Blocking I/O on the loop, recorder flush, a periodic job | Thread 97 to 99.6% on-CPU; flush short at onset; no job lines up |
| Database stall | Flush short at onset; GC and ES flush stay under 1.1 s |
| Run-queue contention inside the guest | Run-queue wait 0.0 to 1.9% in the burst rounds |
| The probe itself as the host load | It ran through the calm 13:25Z to 14:25Z hour as well |

## What a fix would have to change

- **NQ morning bursts.** NQ's loop thread must not need 62% of a core for ordinary input, or the host must not saturate in cash hours. Either lower the steady work per NQ event (the quote and book stream is the bulk), or keep host CPU and memory free while the market is open (the host had under 1 GB available and was paging). The batched consumer can't help here: a thread at 100% has no turns left to give.
- **The close.** For about 17 s the arrivals exceed the consumer and a 50,000-event queue holds only the first few seconds. The behaviour to change is what happens to replaceable events (quotes and superseded book levels were 87% of ES's drops) when the queue is deep, before it is full, or how much of a bounded surge the queue can hold. The 15,150 dropped ES trades are the loss that isn't replaceable.

## The smallest test of this diagnosis

At the next cash session, run the existing read-only `open-probe.ps1` across one window in which the dashboard is opened on this host and one in which it stays closed, and again from 19:55Z to 20:02Z. Predictions: rounds with host CPU at or above 90% or NQ calibration at or above 700 ms coincide with NQ depth above 5,000; with the host calm NQ's thread stays near 62% whether or not a client is connected; at 19:59:59Z ES's thread reaches 100% on-CPU with the calibration near 520 ms. The probe is the operator's to start, because the brief bars heavy jobs on the host in cash hours:

```
powershell -File tasks\queue-overflow-diagnosis-2026-10-04\open-probe.ps1 -Iterations 80
```

## Scratch files

In the session scratchpad, throwaway: `qb_pivot.py`, `qb_probe.py`, and the `qb-*.log` captures of `docker logs` for the three products and caddy.
