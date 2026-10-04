# Queue overflow diagnosis, 2026-10-04

```
STATUS:       Diagnosis complete and closed for this session. The mechanism is measured:
              a consumer that costs six loop turns per event, on a loop thread that is
              starved of CPU. The size of the starvation on 2026-10-02 was not
              recorded by anything, so it is the best-supported cause and not a
              measured one; the probe in section 5 measures it at the next cash open.
LAST UPDATED: 2026-10-04T07:43:27Z (pasted from a Get-Date call; the last measurement,
              the calibration baseline, ran at 2026-10-04T07:35:00Z)
REVISION:     HEAD 70ef13c2e838a0f4bef92d5536fdfb594556c7cb. src/ last changed at
              7f536b8078aded31801be8c940d23c7f77208146 (2026-09-30T09:35:18+02:00).
              Image booksmart-booksmart created 2026-09-30T07:49:14Z. NQ container
              created 2026-09-30T07:49:30Z, started 2026-10-04T05:29:25Z (a restart
              before this diagnosis began, not made by it).
DONE:         Nothing committed; this file is left uncommitted by instruction.
              Read-only work only: DB reads, saved product logs, source reads, /proc
              and host counter reads, and in-memory harness runs inside the NQ
              container (idle, GIL contention, and sleep-based time dilation).
NEXT:         At 2026-10-05 13:25Z, from PowerShell in the repo root, start the
              per-minute probe loop in section 5.1 and let it run to 14:45Z. Read it
              with the outcome table in section 5.2.
DECIDED:      Ranking is by evidence, not by the brief's order. H1 and H4 are ruled
              out for an idle core. The first fix is the batch consumer (F1); the
              first write of this file called it sufficient, and M14 withdrew that:
              under a starved thread it needs less sampler work on NQ beside it.
              Sections 1, 3, 4, and 5 were rewritten after M14 and M15; section 6.6
              lists what changed from the first write.
OPEN:         (1) The slowdown of the loop thread in busy hours, as a number. Not
              recorded in history; section 5 measures it.
              (2) What takes the host's CPU and memory in busy hours (the host had
              1.2 GB of memory available on an idle Sunday, M16).
              (3) Eight "NATS error: " lines with an empty message near 15:21Z.
BLOCKED:      One probe was refused by the Claude Code auto-mode classifier
              ("Interfere With Workloads"), one attempt, not retried: the harness with
              CPU hog processes pinned to one vCPU (command in section 6.1). A
              sleep-based version that burns no CPU answered the same question (M14).
```

**Added by the dispatching session on 2026-10-04, in `cee93381`.** This report is committed, and
so are the scratch files except the three log captures: they are in
`tasks/queue-overflow-diagnosis-2026-10-04/`, so read `<qo>` below as that directory.
The Python there differs from what ran by lint fixes only (`dict()` calls written as
literals, `strict=False` on `zip()`, one dead assignment, one unused import); every
output file came from the scripts as they were before those fixes. The mechanism in
section 1, point 2 was read again in the source at `70ef13c2`: `NatsFeed.stream` and
`stream_with_idle_ticks` are as quoted.

Scratch directory used below as `<qo>` (session-specific, outside the repo, and not
durable; copy what is needed before it is cleaned):

`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\qo`

| File | What it is |
|---|---|
| `harness.py`, `out-full.txt` | The consumer harness and its full run (idle core). |
| `harness2.py`, `out-contend.txt` | The same harness with a `contend` mode (GIL contention matrix) and its run. |
| `out-dilate.txt`, `out-dilate2.txt` | `harness2.py` in its `dilate` and `dilate2` modes: the loop thread held to 1/s of a CPU with sleeps (M14, M15). |
| `calib.py`, `calib-idle-*.txt` | The single-thread timing loop for section 5.1 and its idle baseline per container. |
| `out-quick.txt` | The harness smoke run. |
| `rates.py` | Turns `large_trade.pipeline_observability` log lines into arrival, consumption, and drop rates. |
| `logwin.py` | Counts or prints JSON log lines in a time window. |
| `procprobe.py`, `probe-booksmart*.txt` | The per-thread `/proc` probe (copied in the appendix) and its idle baseline. |
| `nq.log`, `es.log`, `gc.log` | `docker logs` captures of the three products, taken 2026-10-04 06:04Z. |
| `nq-ws-1002.txt` | NQ WebSocket client timeline for 2026-10-02. |

---

## 1. The answer

1. **The consumer is not slow per event.** On an idle core the real path (book, 50 ms
   sampler, heatmap, level-reaction monitor, depth streamer) drains 17,040 events/s
   and holds 6,000/s, against a peak arrival of about 2,420/s. A CPU bound per MBP
   update (H1) and a depth-scaled subscriber (H4) are ruled out. *Measured, harness.*
2. **The consumer is slow per loop turn.** `NatsFeed.stream()` and
   `stream_with_idle_ticks` cost 6 event-loop iterations, 2 Tasks, and 2 timers per
   event, while every producer on the same loop works a whole batch per iteration.
   Consumption is therefore loop iterations per second divided by 6, and anything
   that slows the loop starves the consumer first. *Measured, harness; mechanism,
   source; observed in production (M9).*
3. **The loop is slow because its thread is starved of CPU, and NQ's 50 ms sampler
   puts NQ over the edge.** Held to one ninth of a CPU, today's consumer takes 63
   events/s with NQ's 50 ms sampler and 1,248/s with the 1,000 ms sampler ES and GC
   run (M14). A host with a processor queue of 35.7 at 100% CPU was measured on
   2026-09-22; nothing recorded it on 2026-10-02, so this is the best-supported
   cause, not a measured one.
4. **The fix:** a batch consumer (F1) with less sampler work on NQ (F4a or F4b). F1
   alone keeps up at one sixth of a CPU where today's consumer falls behind, but
   still overflows at one ninth with the 50 ms sampler on a deep book. F1 with a
   1,000 ms sampler dropped nothing down to one fourteenth (M15). No `BaseFeed`
   change. The starvation itself is a host capacity question (F8).
5. **Monday 13:30Z:** the probe in section 5 puts a number on the slowdown, with a
   timing loop in each container and the Windows processor and memory counters.

---

## 2. Measurements

Labels: **measured** (a command returned the number), **mechanism** (read from source,
not timed in production), **observed** (seen in production records, cause not isolated).

"Prediction" is what was stated before the command ran. Where a measurement tests a
hypothesis from the brief, the prediction is the hypothesis's own.

All DB reads use this form from PowerShell:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "<query>"
```

### M1. The queue is pinned, and the three products differ (measured)

Query: every `public.system_metrics` row from `2026-10-02 14:29:00+00` to
`14:40:00+00`, grouped by component, metric and instrument, with min, avg, and max.

Prediction: NQ's `feed.event_queue_depth` sits at the 50,000 cap; ES and GC sit lower.

```
 component  | metric_name       | instrument | n  |   mn     |   av     |   mx
 feed       | event_queue_depth | ES         | 12 |   109.00 | 16444.00 | 33523.00
 feed       | event_queue_depth | GC         | 12 | 28662.00 | 42995.67 | 50000.00
 feed       | event_queue_depth | NQ         | 11 | 49999.00 | 49999.91 | 50000.00
 event_loop | lag_ms            | ES         | 12 |   221.98 |   628.86 |   905.51
 event_loop | lag_ms            | GC         | 12 |   415.61 |   960.01 |  1407.52
 event_loop | lag_ms            | NQ         | 11 |  1257.50 |  2115.29 |  3635.01
 recorder   | flush_ms          | ES         | 12 |    93.65 |   273.18 |   506.02
 recorder   | flush_ms          | GC         | 12 |    55.85 |   807.21 |  3589.73
 recorder   | flush_ms          | NQ         | 11 |  1040.66 |  7253.39 | 16763.81
 recorder   | queue_depth_max   | NQ         | 11 |    45.00 |   779.64 |  1853.00
 recorder   | rows_dropped      | NQ         | 11 |     0.00 |     0.00 |     0.00
 process    | allocated_blocks  | NQ         | 11 | 8146719  | 8260320  | 8400748
 process    | memory_mb         | NQ         | 11 |   875.58 |   875.58 |   875.58
```

Reading: the prediction held. `event_loop.lag_ms` is the MAX sleep-probe overshoot in
each publish interval (`src/booksmart/monitoring/service.py`, the lag probe near line
570), not a mean, so NQ has at least one stall of 1.3 to 3.6 s in every minute of the
window. The recorder dropped no rows while the feed queue dropped about 1,400/s.

### M2. Per-minute arrival, consumption and drop rates (measured)

Command, for each product's saved log:

```
python <qo>\rates.py <qo>\nq.log 2026-10-02T14:28:00Z 2026-10-02T14:48:00Z
```

`rates.py` differences consecutive `large_trade.pipeline_observability` lines. With
`f = evicted_trades / (seen_trades + evicted_trades)` as the head-eviction fraction:
`arrMBP = evMBP / f`, `arrBBO = evBBO / f + shed`, and
`consumed = seen + (evMBP / f - evMBP) + (evBBO / f - evBBO)`.

Prediction: NQ consumes far below its arrival rate while pinned; ES and GC consume a
large share of theirs.

```
== NQ ==
time      dt_s  seen/s evT/s  f_evict  arrMBP/s arrBBO/s  arr/s  consumed/s  drops/s
14:29:47    60     1.0   15.9   0.939      709      354    1081        44   1036.4
14:30:49    62     0.1   29.5   0.996     1108      577    1715         5   1709.8
14:31:51    62     0.1   27.1   0.997      942      482    1451         3   1448.4
14:33:34   103     0.0   28.8   0.999     1059      547    1635         1   1633.7
14:34:38    64     0.1   22.7   0.996     1001      541    1565         4   1561.1
14:35:57    78     0.1   19.1   0.997      994      499    1512         3   1509.5
14:37:51   114     0.1   21.3   0.993      904      466    1391         6   1384.5
14:38:54    63     0.1   13.4   0.991      802      407    1223         8   1215.5
14:39:56    62     0.2   14.5   0.984      759      384    1158        13   1145.7
14:40:56    61     0.1   16.1   0.991      746      381    1143         7   1136.0
14:41:56    60    19.1    2.1   0.098     1076       58    1155       990    164.8
14:42:57    60    28.3    0.0   0.000        -        -       -         -      0.0
14:43:57    60    23.1    0.0   0.000        -        -       -         -      0.0
14:44:57    60    19.5    0.0   0.000        -        -       -         -      0.0
14:45:57    60     6.6    0.0   0.000        -        -       -         -      0.0
14:47:02    65    12.3    1.7   0.119      629      336     979       810    168.6
== ES (same window): no drops in any minute; 30.5 to 72.1 trades/s consumed ==
== GC ==
14:30:27    62     4.7    0.0   0.000        -        -       -         -      0.0
14:31:27    60     0.8    4.3   0.846      310      222     537        63    473.9
14:32:28    61     2.3    2.8   0.545      266      144     415       159    255.9
14:33:29    61     6.5    2.3   0.263      349       54     412       280    131.6
14:34:29    61     3.1    1.9   0.374      306       80     390       216    173.9
14:35:32    62     4.5    0.9   0.171      368       81     454       354    100.0
14:36:33    61     4.6    0.0   0.007        -        -       -         -      8.9
```

Reading:

- NQ pinned: consumption of 1 to 44 events/s against arrivals of 1,081 to 1,715/s. It
  recovered inside one minute (990/s at 14:41:56), ran clean for four minutes, and
  collapsed again by 14:52Z (5, 29, 8, 3, 6, 39, 39/s through 14:58:59 at arrivals of
  1,307 to 1,749/s; from the wider run of the same command to 15:14Z).
- NQ is bimodal: pinned at about 1% of arrivals, or healthy at about 1,000/s. Nothing
  in between lasts.
- GC overflowed at an arrival rate of only 390 to 537/s, consuming 63 to 354/s.
- ES did not overflow in this window. Over the busy hours of the day it consumed 545
  to 1,017/s against 736 to 1,857/s (wider runs of the same command).

### M3. Hour by hour, 2026-10-02 (measured)

Query: `public.system_metrics` by hour and instrument for `feed.queue_overflow_drops`
(hourly increase), `event_loop.lag_ms` and `process.cpu_pct`. The pasted output is in
section 3.1 with the control.

Prediction (H3): if host CPU drives it, the three products overflow in the same hours
and stop together.

Reading: they do. Drops by hour: NQ 12Z to 15Z 1,300,595; 4,576,188; 4,211,017;
3,301,020 (plus 3,561 at 07Z and 94,084 at 08Z). ES 13Z to 15Z 1,062,793; 413,562;
735,686. GC 12Z to 15Z 340,620; 322,804; 348,771; 248,415. All three stop at 16:00Z,
when `process.cpu_pct` falls from 57 to 59% to 39%. There were no drops at 19Z to 20Z
on this date. In the hours without drops the hourly average of `lag_ms` is 111 to 375
ms on ES and GC and 125 to 789 ms on NQ; NQ's busy-hour average is 976 to 2,878 ms
with a maximum of 33,088 ms. (The first write of this file said 77 to 100 ms for the
quiet hours; that was wrong, and the pasted table in section 3.1 is the source.)

Two things the table shows against a simple CPU threshold: NQ overflowed at 08Z with
VM CPU at 37.7%, and nothing overflowed at 16Z with VM CPU at 38.7%. And NQ's loop is
laggier than ES's and GC's in every hour of the day; the quiet hours are no exception.

### M4. `process.cpu_pct` is not a process metric (measured, and mechanism)

`src/booksmart/monitoring/service.py:638` reads `psutil.cpu_percent(interval=None)`,
which is system-wide. In the M1 output the three products report the same value:

```
 process | cpu_pct | ES | 12 | 58.40 | 62.44 | 64.00
 process | cpu_pct | GC | 12 | 59.20 | 62.39 | 64.80
 process | cpu_pct | NQ | 11 | 58.70 | 62.48 | 64.10
```

Prediction: a per-process figure would differ between products and could exceed 100%
with busy threads. It did neither.

Reading: **no per-process or per-thread CPU history exists.** The figure is the Docker
VM's 8 logical CPUs, so 62% is about 5 busy logical CPUs on 4 physical cores. The
containers restarted at 05:29Z today, which reset the cumulative per-thread counters
that would have covered Friday (M11).

### M5. The consumer path on an idle core (measured, harness)

Command (in memory only; no DB, NATS or file writes inside the container):

```
cmd /c "docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -B - < <qo>\harness.py > <qo>\out-full.txt 2>&1"
```

The harness imports the shipped classes from the deployed image (Python 3.11.15,
nats-py 2.15.0, msgpack 1.2.2, no uvloop), feeds synthetic msgpack ticks through
`NatsFeed._on_tick_message`, and consumes through the real `NatsFeed.stream()` and a
copy of `stream_with_idle_ticks`, with the real order book, `ColumnSampler`,
`LiquidityHeatmap`, level-reaction monitor and depth streamer.

Prediction (H1): the consumer saturates below the peak arrival rate of about 2,420/s.
Prediction (H4): the cost per update rises with book depth enough to matter at 2,000
levels.

| Scenario | Result |
|---|---|
| D1 drain of a full queue, real consumer | 17,040 events/s |
| D3 drain, batch consumer | 99,849 events/s |
| S1 to S4, 500 to 6,000/s from an empty queue | keeps up, zero drops |
| S5, start pinned at 50,000, 1,500/s arriving | drained in 4 s (11,491/s) |
| S12, batch consumer, 6,000/s, start pinned | keeps up |
| S13, 600-level book | sampler is 2.9% of wall time |
| Producer `_on_tick_message`, including the full-queue path | 5.4 to 8.9 µs per message |
| `ColumnSampler.sample` at 600 / 1,200 / 2,000 levels | 1.09 / 2.16 / 3.99 ms |
| `LiquidityHeatmap` capture at 600 / 1,200 / 2,000 levels | 0.97 / 1.55 / 2.51 ms |
| `get_resting_levels` at 600 / 1,200 / 2,000 levels | 0.142 / 0.328 / 0.405 ms |
| `replace_mbp_levels` | about 1 µs |
| Recorder multi-row INSERT build and compile | 72 to 190 µs per row; 2,000 rows block 197 to 376 ms |
| Full garbage collection on a 0.7 to 1.8 M block heap | 44 to 91 ms |

Reading: both predictions failed. The per-MBP work in the consumer body is about 7 µs
(apply 4.6, two throttled returns about 2). The 50 ms sampler is 7.5% of an idle loop
at 1,700 levels. Nothing here is within a factor of 5 of saturating one core.

What the harness left out is listed in section 5.3.

### M6. Six loop iterations per consumed event (measured, harness; mechanism, source)

Measured with an empty consumer body and a loop-iteration counter:

| Consumer | Event | Loop iterations per event | Events/s |
|---|---|---|---|
| real | MBP | 6.00 | 25,008 |
| real | BBO | 6.00 | 16,186 |
| batch | MBP | 0.00 | 1,475,694 |
| batch | BBO | 2.00 | 42,792 |

Source, `src/booksmart/feeds/nats_feed.py`, `NatsFeed.stream` (line 537 at this
revision):

```python
event = await asyncio.wait_for(self._event_queue.get(), timeout=1.0)
yield event
```

Source, `src/booksmart/main.py`, `stream_with_idle_ticks` (line 6585):

```python
pending_event = asyncio.create_task(anext(iterator))
...
done, _ = await asyncio.wait({pending_event}, timeout=1.0)
...
pending_event = asyncio.create_task(anext(iterator))
yield event
```

On Python 3.11 `wait_for` wraps its awaitable in a Task and arms a timer, and
`asyncio.wait` arms another, so each event crosses the loop six times even when the
queue already holds 50,000 events.

The producers do not pay this. In the container's nats-py, `Client._read_loop` parses
a whole socket read in one go, and `Subscription._wait_for_msgs` loops
`msg = await self._pending_queue.get(); await self._cb(msg)` with no forced yield;
`_on_tick_message` never suspends. One loop callback drains everything pending.
*Mechanism, read from `/usr/local/lib/python3.11/site-packages/nats/`.*

Reading: consumer throughput = loop iterations per second / 6. Producer throughput
does not depend on the iteration rate. When iterations get slow the queue fills, and
it cannot drain until iterations get fast again.

### M7. GIL contention reproduces the production rates (measured, harness)

Command:

```
cmd /c "docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -B - contend < <qo>\harness2.py > <qo>\out-contend.txt 2>&1"
```

Every scenario: 1,500 events/s arriving, queue pinned at 50,000 at the start (48,431
MBP, 1,569 trades), 1,700-level book, 5 s. A "busy thread" is a pure-Python loop in a
second thread. The "C-chunk" thread calls `sorted()` on 150,000 floats in a loop and
holds the GIL for 17 to 20 ms per call.

Predictions, stated before the run: C1 about 434/s; C2 150 to 300/s; C3 50 to 150/s;
C4 500 to 900/s; C6 the batch consumer drains; C7 3 to 10/s (assuming 50 ms chunks).

| | Consumer | Sampler | Contention | Consumed/s | Drops/s | Loop iter/s | Sampler ticks/s | Prediction |
|---|---|---|---|---|---|---|---|---|
| C1 | real | 50 ms | 1 busy thread | 434 | 1,066 | 2,603 | 20.0 | held |
| C2 | real | 50 ms | 2 busy threads | 91 | 1,408 | 550 | 19.1 | failed, worse |
| C3 | real | 50 ms | 4 busy threads | **25** | 1,474 | 152 | **14.0** | failed, worse |
| C4 | real | 1,000 ms | 1 busy thread | **752** | 747 | 4,515 | 1.0 | held |
| C5 | real | 1,000 ms | 4 busy threads | 40 | 1,459 | 241 | 1.0 | none made |
| C6 | batch | 50 ms | 4 busy threads | 10,767 | **0** | 1,402 | 16.0 | held, see caveat |
| C7 | real | 50 ms | C-chunk thread | 181 | 1,318 | 1,088 | 20.0 | failed; chunk was 17 to 20 ms, not 50 |
| C8 | real | 1,000 ms | C-chunk thread | 126 | 1,373 | 760 | 1.0 | none made |
| C9 | batch | 50 ms | C-chunk thread | 11,452 | **0** | 1,857 | 19.9 | held |

Per-second detail for the two batch runs `(dt, queue, consumed, drops, sampler ticks,
loop iterations)`:

```
C6: (1.06, 5871, 45722, 0, 18, 3081) (1.0, 3052, 4324, 0, 20, 292) (1.09, 2873, 1808, 0, 18, 1361) (1.13, 3964, 582, 0, 16, 399)
C9: (1.01, 31, 51486, 0, 20, 4489) (1.01, 35, 1512, 0, 20, 1206) (1.02, 46, 1520, 0, 21, 1263) (1.0, 28, 1525, 0, 20, 1277)
```

Reading:

- Every "real" row obeys consumed = loop iterations / 6 (2,603 / 6 = 434; 152 / 6 =
  25; 4,515 / 6 = 752).
- C3 matches NQ's production signature on both numbers: 25 events/s against 1 to 44,
  and 14.0 on-time sampler ticks/s against 14.4 (M8). C4 matches ES (752/s against 545
  to 1,017).
- The batch consumer drops nothing under the same contention. **Caveat on C6:** in its
  last second it consumed 582/s against 1,500/s arriving and the queue grew from 2,873
  to 3,964. Five seconds is too short to call it stable under four busy threads. C9 is
  stable (1,512 to 1,525/s, queue 28 to 46).
- The 50 ms sampler costs throughput under contention: 434 against 752 with one busy
  thread, 25 against 40 with four.
- **A match is not an identification.** This shows that a slow loop of this size
  produces the production numbers and that the batch consumer is insensitive to GIL
  contention. It does not show that production has four busy threads (M11). M14 gets
  the same production numbers from a starved thread with no second thread at all, and
  there the batch consumer is not immune.

Harness calibration (a 2M-iteration pure-Python loop) read 66, 83, and 66 ms at the
start of this run, 50 and 59 ms at the end, and up to 106 ms in the earlier run. Treat
harness rates as good to about a factor of 1.6.

### M8. Sampler ticks per second in production (measured)

Query: tier-0 rows of `public.heatmap_columns` for `NQZ6`; `source_count` is bytes 38
and 39 of `frame` (`get_byte(frame,38) + 256*get_byte(frame,39)`), the number of 50 ms
samples that landed in each stored second.

Prediction: a unimodal distribution with spread and about 10 missing seconds. A
bimodal shape would have pointed to large periodic blocks.

| Window | Seconds stored | Samples | Per second | Distribution |
|---|---|---|---|---|
| Pinned, 14:29 to 14:40Z | 643 of 660 | 9,530 | 14.4 | mode 17 to 18; spread from 1 to 20 |
| Healthy, 14:43 to 14:50Z | 420 of 420 | 7,845 | 18.7 | 229 seconds at 20, 95 at 19; tail down to below 11 |

Average level count in the stored columns: NQ 673 pinned and 848 healthy; ES 1,075
and 1,078; GC 928 and 853.

Reading: the prediction held (17 seconds missing). `ColumnSampler.run`
(`src/booksmart/heatmap/sampler.py`, lines 212 to 321) loses a slot only when its
wake-up is more than one period late, so 14.4/s means 72% of 50 ms slots got a wake-up
within 50 ms. The loop is slow in many small steps, not frozen in a few long ones. NQ's
book was smaller while pinned than while healthy, which is further evidence against H4.

### M9. The recorder kept up on the same loop (measured)

Query: `count(*)` by instrument on `public.bbo_quotes` and `public.trades` for
`ts >= '2026-10-02 14:29:00+00' and ts < '2026-10-02 14:40:00+00'`.

Prediction: if the loop were frozen or the process starved of CPU, the recorder (a
second NATS connection on the same loop) would lose rows as the feed does.

| Table | NQ rows (per s) | ES rows (per s) | GC rows (per s) |
|---|---|---|---|
| `bbo_quotes` | 109,466 (165.9) | 12,919 (19.6) | 27,334 (41.4) |
| `trades` | 14,495 (22.0) | 36,029 (54.6) | 2,941 (4.5) |

Reading: the prediction failed. In the same 660 s the NQ recorder stored 22.0 trades/s
with `rows_dropped` 0, while the NQ feed consumer saw 0.1 to 0.2 trades/s. The bridge's
own count for the window is 84 trades/s across products (`bridge.trade_count` 5,306,957
to 5,357,339 over 600 s), against 81.1/s stored. **Same process, same loop, same
minute: the batch-per-iteration path ran at full rate and the six-iteration path ran at
about 1%.** This is the production evidence for M6.

### M10. What the NQ log shows in the pinned and healthy windows (measured)

Command: `python <qo>\logwin.py <qo>\nq.log <start> <end> count`.

| Event | Pinned 14:29 to 14:40Z | Healthy 14:43 to 14:50Z |
|---|---|---|
| "NATS event queue overflow" warnings | 946 | 110 |
| `book.repair_requested` / `book.reseed_*` | 0 | 1 + 1 |
| Sampler re-anchoring warnings (drift over 2 s) | 5 | not counted |
| `large_trade.alert_emitted` | 0 | 4 |
| `refill.episode_*` | 0 | 37 |
| Options polls | 1 | not counted |
| Heap census | 1 | not counted |
| `recorder.batch_write_failed table=bbo_quotes` | 0 | 1 |

Prediction (H5): the D621 repair adds load, so repair and reseed requests cluster in
the pinned window. Prediction (H2): a periodic job (heap census, options poll) lines up
with the pinned state.

Reading: both failed. There was no repair or reseed in the pinned window, and one heap
census and one options poll in 11 minutes cannot hold a queue pinned for 11 minutes.
The zero large-trade alerts and zero refill episodes are the cost of the defect: the
consumer saw almost no trades.

### M11. No CPU-bound thread in the source; the idle process is one thread (measured)

Grep over `src/booksmart` for `run_in_executor|ThreadPoolExecutor|threading.Thread|ProcessPoolExecutor|to_thread(`:

```
src\booksmart\options\feeds\cboe_feed.py:218            snapshot = await asyncio.to_thread(self._snapshot_from_payload, payload)
src\booksmart\options\engine.py:214                     ) = await asyncio.to_thread(
src\booksmart\options\engine.py:1417                    ) = await asyncio.to_thread(
src\booksmart\indicators\candles\reader.py:184          payload = await asyncio.to_thread(build_payload, days, cutoff)
src\booksmart\indicators\liquidity\historical_levels.py:299     return await asyncio.to_thread(
```

Cadence, read from source: the options pipeline runs per poll or every 30 minutes
(`options.pipeline_duration_ms` 1.7 s on NQ, 1.9 s on ES, 5.0 s on GC in M1); the
candle reader once per settled 15-minute slot; historical levels on a session boundary
or every 6 hours (`main.py`, the 30 s session monitor near line 6109).

Per-thread probe, market closed (`<qo>\probe-booksmart-nq.txt`):

```
pid 1 | python -m booksmart  | HZ 100 | python 3.11.15
{'VmRSS': '231900 kB', 'Threads': '17', ...}
  1 python 60.69 60.69 1.01      <- main thread: CPU s, on-CPU s, run-queue wait s
  13 python 0.35 0.37 0.01
  21 python 0.15 0.16 0.00
  ... 14 more threads at or below 0.07 s
-- delta over 10.0 s --
  1 python on-cpu 1.3% | run-queue wait 0.0%
```

Prediction: if a persistent CPU-bound thread existed, it would show CPU time comparable
to the main thread's. None does, but this is an idle weekend baseline.

Reading: every thread job in the source is short and infrequent. **Nothing found
explains two to four threads competing for the GIL for 11 minutes.** Third-party
threads under load are not excluded, because the only per-thread record was reset by
the 05:29Z restart.

### M12. The VM: no swap, no memory stall, no I/O stall (measured)

Command: a read of `/proc/uptime`, `/proc/meminfo`, `/proc/vmstat`, `/proc/pressure/*`
and `/proc/stat` through `docker compose ... exec -T booksmart-nq python -B -c "..."`.

Prediction: the VM restarted with the containers at 05:29Z, so the counters hold no
Friday history. If memory pressure were the cause, `pswpout` and the memory stall total
would be large.

```
uptime_s 1196818.02 | now 2026-10-04T07:13:47Z
MemTotal 11217108 kB   MemAvailable 7119624 kB   SwapTotal 4194304 kB   SwapFree 4192232 kB
pswpin 0   pswpout 151   pgmajfault 65350   oom_kill 0   allocstall_normal 0
cpu    some avg10=0.83 avg60=0.71 avg300=0.67 total=20012771585
memory some total=3694790   || full total=3396477
io     some total=389277018 || full total=336585178
cpu jiffies user nice system idle iowait irq softirq steal: 114987736 0 36098409 789755698 245675 0 18784867 0
nproc 8
```

Reading:

- The first prediction failed: the VM has been up 13.85 days, so these totals include
  every busy session since about 2026-09-20.
- Guest swap is ruled out (151 pages out in 13.85 days). Guest memory stall is ruled
  out (3.7 s in total). Guest I/O stall is ruled out (389 s in total, 0.03%).
- CPU stall ("some task was waiting for a CPU") totals 20,013 s, 1.67% of uptime. If
  all of it fell in about 40 busy hours it would be about 14% of that time. So the
  guest scheduler did not keep the main thread off a CPU for most of a busy hour.
- `steal` is 0. This VM is WSL2, which does not report steal, so a stall imposed by the
  Windows hypervisor is invisible here and is not ruled out.
- Average utilisation over the 13.85 days is 17.7%; `softirq` is 11% of busy time.

### M13. NQ was pinned with no dashboard client connected (measured)

`<qo>\nq-ws-1002.txt` (WebSocket server lines from `nq.log`):

```
12:31:08.886 info WebSocket client connected: ('172.18.0.9', 43914) (format=binary)
14:54:53.884 info websocket.heat_evictions client=('172.18.0.9', 43914) total=8010
15:09:43.033 info WebSocket client connected: ('172.18.0.9', 35514) (format=binary)
```

Prediction (H6): overflow needs a connected dashboard client.

Reading: it failed. No client was connected from 14:54:53 to 15:09:43Z, and M2's wider
run shows NQ pinned from 14:52 to 14:59Z and again after 15:02Z. NQ was also healthy
from 14:42 to 14:46Z with a client connected. A client is neither necessary nor
sufficient. It may contribute to the small overflow at 07:58 to 08:09Z, which began
within three minutes of a client connecting at 07:55:26 with arrivals of only 130 to
680/s; that is observed, not isolated.

---

## 3. Hypotheses

| | Hypothesis | Prediction | Result | Verdict |
|---|---|---|---|---|
| H1 | Steady CPU bound: cost per MBP times arrival rate exceeds one core | Harness consumer saturates below 2,420/s | 17,040/s draining; 6,000/s sustained (M5) | **Ruled out** on an idle core |
| H4 | A book subscriber's cost scales with depth | Cost at 2,000 levels is a large share of the loop | Sampler 7.5% at 1,700 levels, 2.9% at 600; NQ's book was 673 levels while pinned, 848 while healthy (M5, M8) | **Ruled out** as sufficient |
| H2 | Periodic blocking work on the loop | A periodic job lines up with the pinned state | One census and one options poll in 11 pinned minutes; recorder compile is 1.4 to 3.6% of an idle loop (estimate from two measurements); sampler ticks show many small delays, not long freezes (M8, M10) | **Ruled out** as the driver. It explains the per-minute lag maxima, not the pinned state |
| **H3** | **The loop thread is starved of CPU from outside the guest (host CPU, or host paging)** | All three overflow in the same hours and stop together; a thread held to 1/s of a CPU reproduces NQ pinned and ES partly overflowing at one value of s; the guest's own counters do not show it | They do overflow together (M3). At s = 9 the harness gives 63 events/s with the 50 ms sampler and 1,248/s with the 1,000 ms sampler; at s = 14 it gives 2/s and 11.0 sampler ticks/s against production's 1 to 44/s and 14.4 (M14). Guest CPU stall is 1.67% of uptime and `steal` is 0 (M12), as predicted for a stall the guest cannot see. Measured directly on 2026-09-22 by an earlier session (section 6.4) | **Best supported. Not measured on 2026-10-02**: no host counter is stored. The first write ranked this "contributor, not sufficient" because NQ is 50 times worse than ES on one host; M14 removed that objection |
| H5 | The D621 repair adds load | Repairs cluster in the pinned window; worse after 2026-09-30T07:49Z | Zero repair or reseed requests while pinned (M10); the same pinned pattern is in the 2026-09-29 log, before D621 | **Ruled out** |
| H6 | A connected dashboard client | Overflow needs a client | Pinned with none; healthy with one (M13) | **Ruled out** as necessary or sufficient |
| H7 | The consumer parks on an inline await per event | The consumer body is where time goes | Persistence handlers only enqueue; the WebSocket path never awaits a send; the watchdog saw a consumer tick at least every 10 s in pinned hours (source reads) | **Not supported** |
| H8 | Guest memory or I/O pressure | Swap and stall counters are large | 151 pages swapped, 3.7 s memory stall, 389 s I/O stall in 13.85 days (M12) | **Ruled out** |
| **H9** | **The consumer pays six loop iterations per event and the producers pay none, so a slow loop starves only the consumer** | Consumed = loop iterations / 6; the recorder keeps up while the consumer does not; a batch consumer is immune | The first two hold in every run (M6, M7, M9, M14). The third holds under GIL contention (M7) and fails under a starved thread (M14): the batch consumer takes 3 to 124 times more and still overflows when the sampler alone fills the thread | **Confirmed** as the mechanism that turns a slow loop into overflow |
| H10 | GIL contention from CPU-bound threads in the same process slows the loop | Busy threads reproduce the production rates; such a thread exists | One busy thread reproduces ES, four reproduce NQ (M7); no such thread found in the source, and the idle process has none (M11) | **Not supported, not excluded.** It needs a thread nobody found, and H3 explains the same numbers without one. Section 5.2 separates them |

### 3.1 The control: does the healthy product also have the alleged cause?

Yes, and that is why H9 alone is not the whole answer. ES and GC run the same
`stream()` and `stream_with_idle_ticks`, so they have the same six-iteration consumer.
They overflow in the same hours, less badly:

| | NQ | ES | GC |
|---|---|---|---|
| Consumer path (H9) | same code | same code | same code |
| Arrivals in busy hours | 1,081 to 1,749/s | 736 to 1,857/s | 336 to 591/s |
| Consumed when overflowing | 1 to 44/s (pinned), or about 1,000/s | 545 to 1,017/s | 63 to 511/s |
| Loop iterations/s implied (consumed x 6) | 6 to 264 | 3,270 to 6,100 | 380 to 3,070 |
| `HEATMAP_LIVE_ENABLED` / sampler interval | true / 50 ms | off / 1,000 ms | off / 1,000 ms |
| Extra load on the loop | 50 ms sampler, heatmap column writes | none | Rithmic options stream |
| `event_loop.lag_ms` 14:29 to 14:40Z, avg | 2,115 | 629 | 960 |
| `recorder.flush_ms` 14:29 to 14:40Z, avg | 7,253 | 273 | 807 |
| Harness at s = 9 with this sampler setting (M14) | 63/s | 1,248/s | 1,248/s, before its options stream |

Reading: every product's loop is slow in busy hours, by a factor of 15 to 250 against
an idle core for ES and GC, and far more for NQ. H9 turns that into overflow on all
three. What differs is how slow the loop gets, and M14 shows why: the work on the loop
that is not the consumer (the sampler above all) costs s times more of a starved
thread, and once it fills the thread the consumer gets one of its six steps per loop
turn. NQ's 50 ms sampler puts NQ past that point at a slowdown where ES and GC only
lose headroom: a factor of 20 between the two sampler settings at s = 9, from the
setting alone. The first write of this file said the sampler "does not explain a
further factor of 20 to 50 on its own"; under GIL contention it did not (M7), under a
starved thread it does.

So the control answers yes on both counts: the healthy products have the six-iteration
consumer and the same host, they overflow in the same hours, and they are less hurt
because less of their loop is fixed work.

Hourly table for the control (M3), 2026-10-02, reformatted from the psql output with
the values unchanged. Each cell is drops in the hour / average `lag_ms` / maximum
`lag_ms`; the last column is `process.cpu_pct`, which is the VM's (M4):

```
hour  ES                    GC                    NQ                      VM cpu %
06Z   0 / 122 / 1007        0 / 111 / 881         0 / 148 / 2303          21.2
07Z   0 / 258 / 1305        0 / 259 / 832         3561 / 666 / 5176       28.8
08Z   0 / 257 / 1344        0 / 375 / 2591        94084 / 789 / 6720      37.7
09Z   0 / 190 / 1824        0 / 199 / 1006        0 / 361 / 2880          26.4
10Z   0 / 241 / 2559        0 / 273 / 929         0 / 618 / 4622          29.6
11Z   0 / 168 / 1056        0 / 185 / 1684        0 / 363 / 4303          27.9
12Z   0 / 276 / 1302        340620 / 531 / 1834   1300595 / 976 / 3385    49.2
13Z   1062793 / 508 / 1606  322804 / 790 / 2646   4576188 / 2290 / 8458   57.9
14Z   413562 / 606 / 1742   348771 / 895 / 1753   4211017 / 1901 / 9369   59.5
15Z   735686 / 719 / 1930   248415 / 883 / 2826   3301020 / 2878 / 33088  57.6
16Z   0 / 183 / 811         0 / 216 / 1302        0 / 251 / 1549          38.7
17Z   0 / 143 / 484         0 / 149 / 494         0 / 182 / 1010          30.6
18Z   0 / 126 / 456         0 / 126 / 310         0 / 149 / 808           25.9
19Z   0 / 190 / 1641        0 / 187 / 1107        0 / 245 / 1840          28.4
20Z   0 / 152 / 768         0 / 154 / 549         0 / 125 / 464           19.0
```

---

## 4. Candidate fixes

"Estimate" means a figure nobody ran. Every fix here is product code or a deploy and
needs a plan and an operator go; none was started.

| | Fix | Expected effect on the overflow | Cost | Risk | Touches |
|---|---|---|---|---|---|
| **F1** | **Batch consumer.** Take the first event with the 1 s timeout, then up to N already-queued events with `get_nowait()`, then yield to the loop once. No Task and no timer per event | **Measured, idle core:** 99,849 events/s draining against 17,040. **Measured, GIL contention (M7):** zero drops where today's consumer takes 25/s. **Measured, starved thread (M14, M15):** from an empty queue at one sixth of a CPU it keeps up with zero drops where today's consumer falls behind (1,053/s against 1,500/s arriving). From a pinned queue it takes 2,018 against 673/s at one sixth, 970 against 63/s at one ninth and 248 against 2/s at one fourteenth, and from one ninth down it still overflows with the 50 ms sampler on a 1,700-level book. **So F1 alone stops the overflow while the thread has more than about one sixth of a CPU, and not below that on NQ** | Small. Two functions and their tests | A batch runs without yielding: about 2.5 to 10 ms for 256 MBP events on an idle core, and s times that on a starved thread. Bound it by count and by elapsed time. Event order is unchanged. A trade or a quote still yields to the loop inside the batch (`await event_bus.publish`, two loop turns each, M6), which ends the run of events taken in one turn; on a saturated loop that is what limited F1 (19 events per turn in T11, not 256). Not measured: the batch with a publish path that does not yield | `NatsFeed.stream` in `src/booksmart/feeds/nats_feed.py`; `stream_with_idle_ticks` in `src/booksmart/main.py`. **No `BaseFeed` change** while `stream()` keeps its signature. A new drain method must live on the concrete `NatsFeed` only; putting it on `BaseFeed` is a STOP condition. The 1 s idle tick must survive, because the watchdog and the market-hours gate depend on it |
| F2 | Coalesce MBP updates per price level while queued | Bounds queued MBP by the number of live levels (about 2,000 on NQ), so MBP cannot fill the queue (estimate). Does not raise the consumption rate: without F1 the consumer still takes 1 to 44 items/s and the book stays stale | Medium. The queue becomes a keyed structure with ordering against trades and `update_type` | Intermediate book states disappear when lagging. Refill detection, stack and pull counts and the level-reaction monitor read size changes between updates, so their inputs change. Trade-against-book ordering needs care | `NatsFeed` internals. No interface change if kept internal |
| F3 | Never evict a trade while a quote or book update can be evicted | Trades are 1.5 to 3% of arrivals and are evicted at 13 to 30/s on NQ when pinned (M2); those drops go to zero (estimate). **Harmful without F1:** with a consumer at 8 events/s the queue slowly fills with protected trades and the trade stream arrives up to 100 minutes late (estimate from 50,000 / 8) | Medium. `asyncio.Queue` cannot evict from the middle; needs a scan or two queues merged by sequence | Stale trades reaching the signal path; reordering between trades and book updates | `NatsFeed` internals |
| **F4a** | Raise NQ's `HEATMAP_SAMPLE_INTERVAL_MS` from 50 | **Measured, alone:** 1,248 against 63 events/s at one ninth of a CPU and 72 against 2 at one fourteenth (M14, M15); 752 against 434 with one busy thread (M7). An aggravator removed, not a fix: it still overflows. **Measured, with F1:** zero drops at one ninth and at one fourteenth, draining a pinned queue at 10,151 and 5,438 events/s (B1, B3) | One environment value | Changes the heatmap's time resolution at all times, which is a product decision. A container create applies it | Container environment (a deploy) |
| **F4b** | Make `ColumnSampler` shed work when the loop is behind: skip a tick while the feed queue is deep or the tick is late, and yield when late | Estimate, not run: the effect of F4a during starvation only, with the 50 ms resolution kept when the loop is healthy. In T7 the sampler held 19.1 ticks/s and took 63% of a thread at one ninth of a CPU, which is the work this would shed. Today it sheds a tick only when it is more than one period late, and samples again without yielding when less (`sampler.py`, `run`) | Small to medium | Heatmap columns thin out exactly when the market is busiest; that is the same trade as today's eviction, moved to a place where it is chosen | `src/booksmart/heatmap/sampler.py` |
| F4c | Cut the consumer's per-update cost | **None available.** The per-MBP body is about 7 µs (M5); the cost is the scheduling, which is F1 | | | |
| F4d | Recorder: use the cached executemany form in place of an uncached multi-row INSERT | Removes 72 to 190 µs of blocking per row: 1.4 to 3.6% of NQ's loop, and single blocks of 0.2 to 0.4 s per 2,000 rows (measured per row; the total is an estimate). It would shorten the lag maxima, not end the pinned state | Small to medium | It is on the data-integrity path, so the mutation routine applies | The recorder's batch writer |
| F5 | Move book consumption off the main loop | A thread shares the GIL, so it has to be a second process that owns the book, sampler, and heatmap. Only worth it if section 5.2 shows the main thread saturated after F1 (no estimate) | Large. An architecture change: many readers call the book on the main loop | High | Feed, book, heatmap, signal inputs. No interface change is known to be needed, but it is not designed |
| F6 | Conflate MBP on the C# bridge | Cuts arrivals for all three products and the recorder. The factor depends on updates per level per window, which nobody has measured | Medium to high. C#, xUnit through the SDK image, a bridge deploy | A bridge deploy interrupts all three feeds; conflation changes what refill detection sees | `services/rithmic-bridge`. No Python Rithmic path and no protobuf change. No `BaseFeed` change |
| F7 | Record real per-process and per-thread CPU, and a single-thread speed figure | No effect on the overflow. It closes the gap in M4: `process.cpu_pct` is system-wide, so no history can answer section 5.2 after the fact | Small | Low | `src/booksmart/monitoring/service.py` |
| F8 | Remove the starvation: more CPU and memory under the VM, or less competing load on the host in the cash session | If H3 is the cause, this removes the cause for all three products. In the harness today's consumer already keeps up at one fourth of a CPU (3,160/s against 1,500/s, T1). No estimate of what it takes on this host: what uses its CPU and memory in busy hours was not measured, and it has 1.2 GB of memory available on an idle Sunday (M16) | The operator's: hardware, or what else runs on the host | Low for the product; it is not a code change | The host. Nothing in the repo |

Order suggested by the evidence: F1 first, with F4b or F4a on NQ, and measure with the
section 5 probe running. F1 alone is enough only if Monday's probe shows the thread
keeps more than about one sixth of a CPU. F8 is the operator's call and runs beside
the code fixes; F1 makes the system tolerate starvation, F8 removes it. F3 and F2
only after F1. F5 and F6 wait for section 5.2.

---

## 5. What could not be measured, and what would measure it

### 5.1 The probe for Monday's open

**What is unknown:** how much slower the loop thread runs in busy hours than on an
idle host (the `s` of M14), and whether anything else in the process competes with it
(H10). Stored history cannot answer either (M4, M11).

**The probe,** each minute from 13:25Z to 14:45Z:

- `calib.py` in each product container: a fixed pure-Python loop, timed. Its wall time
  against the idle baseline is `s`. This is the measurement that was missing.
- The Windows counters a prior session read on 2026-09-22: processor queue length,
  processor time, available memory, pages, and page reads per second.
- `procprobe.py` in each product container: per-thread on-CPU share and run-queue
  wait over 10 s.
- `docker stats --no-stream` and the guest's `/proc/pressure/cpu`.

It reads only. It needs no ptrace and writes nothing in a container. Its cost is one
busy vCPU for about 1.5 s per container per minute at idle speed, and s times that
when starved; drop `calib.py` to every fifth minute if that matters.

From PowerShell in the repo root, with `procprobe.py` (appendix) and `calib.py`
(appendix) saved to `$qo`:

```powershell
$out = "$qo\open-2026-10-05"; New-Item -ItemType Directory -Force $out | Out-Null
$counters = '\System\Processor Queue Length', '\Processor(_Total)\% Processor Time',
            '\Memory\Available MBytes', '\Memory\Pages/sec', '\Memory\Page Reads/sec'
foreach ($i in 1..80) {
  $t = (Get-Date).ToUniversalTime().ToString("HHmmss")
  (Get-Counter -Counter $counters -SampleInterval 2 -MaxSamples 3).CounterSamples |
    ForEach-Object { "{0} {1:N1}" -f $_.Path, $_.CookedValue } |
    Out-File -Encoding utf8 "$out\host-$t.txt"
  foreach ($svc in "booksmart-nq", "booksmart-es", "booksmart") {
    cmd /c "docker compose --env-file .env.prod -p booksmart exec -T $svc python -B - < $qo\calib.py > $out\calib-$svc-$t.txt 2>&1"
    cmd /c "docker compose --env-file .env.prod -p booksmart exec -T $svc python -B - 10 < $qo\procprobe.py > $out\$svc-$t.txt 2>&1"
  }
  cmd /c "docker stats --no-stream > $out\stats-$t.txt 2>&1"
  cmd /c "docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -B -c ""print(open('/proc/pressure/cpu').read())"" > $out\psi-$t.txt 2>&1"
  Start-Sleep -Seconds 10
}
```

The loop as a whole was not run. Each command in it was run on its own today, except
the `/proc/pressure/cpu` line, whose quoting is untested in this form.

**Added by the dispatching session on 2026-10-04.** The loop is now a script,
`tasks/queue-overflow-diagnosis-2026-10-04/open-probe.ps1`, and one round of it was
run with the market closed: 54 s, every output file written. It differs from the loop
above in three ways. It uses paths relative to the repo root, because the redirection
breaks on the space in the repo's absolute path. It reads the pressure file with
`cat`, which needs no nested quotes. And it writes to `open-<date>` beside itself, so
the output outlives the session. Start it with
`powershell -File tasks\queue-overflow-diagnosis-2026-10-04\open-probe.ps1`.

Pair each sample with that minute's `rates.py` row so pinned and healthy minutes can
be compared.

**The healthy case, measured today with the market closed (M16):**

| Probe | Idle value | Stamp |
|---|---|---|
| `calib.py`, all three containers | wall 396 to 535 ms, cpu equal to wall | 2026-10-04T07:35:00Z |
| Processor queue length | 0 in 5 of 5 samples | 2026-10-04T07:34:00Z |
| Processor time | 10.0 to 46.1% | same |
| Available memory | 1,179 to 1,204 MB | same |
| Pages/s; page reads/s | 5 to 100; 0.5 to 12.9 | same |
| `docker stats`, product containers | 0.77 to 1.24% CPU | same |
| `procprobe.py`, NQ main thread | on-CPU 0.7 to 1.3%, run-queue wait 0.0% | M11 |

### 5.2 How to read it

In a pinned minute the main thread is on-CPU near 100% under every outcome but C: a
loop with a backlog never idles. On-CPU share alone separates nothing; `calib.py` is
what separates A from D.

| Outcome in a pinned minute | Meaning | Next step |
|---|---|---|
| A. `calib.py` wall time 4 or more times its idle value with cpu about equal to wall; host processor queue long, or host paging | H3: the thread is starved from outside the guest. The ratio is `s` | F1 with F4a or F4b, sized by reading `s` against M14 and M15. F8 for the cause |
| B. `calib.py` cpu well below wall, or the main thread's run-queue wait high | The guest scheduler is short of vCPUs | The same code fixes. The capacity question is the VM's vCPU count and what runs in it |
| C. `calib.py` under 2 times idle; main thread on-CPU low; other threads of the product process on-CPU high | GIL contention (H10) | F1 is sufficient by M7. Identify the threads |
| D. `calib.py` under 2 times idle; main thread on-CPU near 100%; other threads idle | Work on the loop that the harness left out (5.3) fills the thread with no starvation | A stack sample of the main thread; find and cut the work. F1 helps as far as the remaining CPU |

Two limits. `calib.py` runs as its own process and may land on another vCPU than the
product's main thread, so it measures starvation that falls on the VM as a whole. And
a ratio between 2 and 4 is not a clean reading: M14 has today's consumer keeping up at
`s` = 4 in the harness, but production carries loop work the harness lacks (5.3), so
its edge sits at a lower `s`.

A stack sample needs `py-spy` and the `SYS_PTRACE` capability; whether the containers
have either was not checked, and adding them is a deploy.

### 5.3 What the harness left out

The real nats-py receive path (the harness calls `_on_tick_message` directly); the
recorder's second connection; the trade path (delta, SVI, absorption, episodes, signal
level checks); the periodic 5 to 30 s loops; WebSocket fan-out with a client; the
monitoring service; logging; a session-sized heap (8.3 M blocks in production against
0.7 to 1.8 M in the harness, so full collections are estimated at 0.3 to 0.8 s, not
measured); the heatmap buffer at its 36,000-frame limit (the harness reached 6,000);
price drift; tracked levels in the level-reaction monitor. Any of these could be
outcome D, and all of them add to the fixed work that a starved thread has to carry
(M14), so production reaches the edge at a lower slowdown than the harness does.

### 5.4 Other things not measured

- The trigger for NQ's recovery at 14:41Z and collapse by 14:52Z on 2026-10-02. M14
  shows the shape it would take: between `s` = 4 and `s` = 9 the consumer goes from
  3,160 to 63 events/s, so a small change in the thread's CPU share flips the state.
  What changed in that minute was not recorded.
- The slowdown `s` on any day. Section 5.1.
- What uses the host's CPU and memory in busy hours.
- The eight "NATS error: " lines with an empty message near 15:21Z, during a
  disconnect of both NQ connections. An exception with an empty `str` raised inside a
  subscription callback would print this way; not traced.
- Loop iterations per second in production. The figures here are inferred as consumed
  events x 6, which rests on M6.
- Whether the overflow existed before the candle reader went live on 2026-09-28 was
  open in the first write. It did: section 6.4.

---

## 6. Updates after first write

Sections 6.1 to 6.5 are in the order the work happened. Sections 1, 3, 4, and 5 above
were then rewritten to agree with them; 6.6 lists what changed.

### 6.1 The starvation runs: design, one refusal, and the predictions

Written at 2026-10-04T07:18:49Z, before either run.

A prior record changes the ranking: `tasks/feed-lag-2026-09-22.md`, finding 5, measured
on 2026-09-22 with `docker stats` and Windows counters that each product container sat
at 92 to 109% CPU while NQ was pinned, with the host's processor queue length at 35.7
and processor time at 100%. That is CPU starvation of the thread from outside the
guest, which M12 cannot see. The GIL runs in M7 do not model it, so one more harness
run tests it: the loop thread given a share of 1/s of a CPU, with no GIL contention.

**First design, refused (one attempt, not retried, not worked around).** The harness
pinned to one vCPU with K busy processes on the same vCPU. The Claude Code auto-mode
classifier refused it as "Interfere With Workloads", because it runs CPU hogs inside a
production container. The exact command, for the operator if the run is wanted:

```
cmd /c "docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -B - starve < <qo>\harness2.py > <qo>\out-starve.txt 2>&1"
```

**Second design, which burns no CPU (M14).** `harness2.py dilate` wraps the loop's
`_run_once`: after each iteration it adds `(s - 1) x` the iteration's busy time to a
debt and pays the debt with `time.sleep` once it reaches 5 ms. Idle time in `select()`
is not dilated. This is a thread that gets 1/s of a CPU in 5 ms stalls.

```
cmd /c "docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq python -B - dilate < <qo>\harness2.py > <qo>\out-dilate.txt 2>&1"
```

Predictions, written before the run, from the model
`capacity = (1 - s*U) / (s * 59 µs)` with `s` the slowdown and `U` the share of an idle
loop taken by everything except the consumer (about 0.11 in the harness with the 50 ms
sampler and a 1,700-level book, about 0.04 with the 1,000 ms sampler, about 0.05 with
the 50 ms sampler and a 600-level book). All start pinned with 1,500 events/s arriving:

| | Consumer, sampler | s | Predicted |
|---|---|---|---|
| T0 | real, 50 ms | 1 | drains, as S5 did |
| T1 | real, 50 ms | 4 | about 2,400/s; drains slowly, few drops |
| T2 | real, 50 ms | 6 | about 1,000/s consumed against 1,500/s; partial overflow |
| T3 | real, 50 ms | 9 | pinned at tens of events/s; sampler below 20 ticks/s |
| T4 | real, 1,000 ms | 6 | about 2,100/s; no sustained overflow |
| T5 | real, 1,000 ms | 9 | about 1,200/s; mild overflow |
| T6 | batch, 50 ms | 6 | zero drops |
| T7 | batch, 50 ms | 9 | zero drops |
| T8 | real, 50 ms, 20 ms stalls | 9 | within a factor of 2 of T3; fewer sampler ticks |
| T9 | real, 50 ms, 600 levels | 9 | about 1,000/s; partial overflow, not pinned |
| T10 | real, 50 ms | 14 | pinned at tens of events/s; sampler 12 to 15 ticks/s |
| T11 | batch, 50 ms | 14 | zero drops; sampler below 20 ticks/s |

Result: run finished at 2026-10-04T07:30:44Z (stamp pasted from the command), output in
`<qo>\out-dilate.txt`. The batch predictions T6, T7, and T11 FAILED: the batch consumer
overflowed under a starved thread. The write-up is in section 6.2.

**Follow-up run (M15), same harness, mode `dilate2`,** to find which fix holds under a
starved thread. Output `<qo>\out-dilate2.txt`. Predictions written before the run, from
the same model with the batch consumer's cost taken as 20 µs per event (T6 and T7):

| | Consumer, sampler, book | s | Start | Predicted |
|---|---|---|---|---|
| B1 | batch, 1,000 ms, 1,700 levels | 9 | pinned | about 4,000/s; drains; few drops |
| B2 | batch, 50 ms, 600 levels | 9 | pinned | about 3,300/s; drains; few drops |
| B3 | batch, 1,000 ms, 1,700 levels | 14 | pinned | about 2,000/s; drains slowly |
| R1 | real, 1,000 ms, 1,700 levels | 14 | pinned | about 700/s; overflow |
| B4 | batch, 50 ms, 1,700 levels | 6 | empty | keeps up, zero drops |
| B5 | batch, 50 ms, 600 levels | 14 | pinned | about 1,300/s; mild overflow |
| R2 | real, 50 ms, 1,700 levels | 6 | empty | falls behind: about 700/s against 1,500/s, queue grows |

Result: run finished at 2026-10-04T07:33:03Z (stamp pasted from the command). Both
write-ups follow.

### 6.2 M14: a starved thread reproduces the production numbers (measured, harness)

**Added by the dispatching session on 2026-10-04.** Each figure in 6.2 and 6.3 is one
run. The fix plan repeated three of these shapes (`tasks/queue-overflow-fix-2026-10-04.md`,
P17 to P19 and its working notes) and found that the harness has two states under
sleep-based dilation: one consumer's own repeats spanned 444 to 10,298 events/s at
`s` = 6 pinned. The direction held there (a batching consumer beat today's in the
typical run). The sizes are not established, so don't quote a ratio from these tables.

Every row starts pinned at 50,000 (48,431 MBP, 1,569 trades) with 1,500 events/s
arriving for 5 s. `s` is the slowdown: the loop thread gets 1/s of a CPU. Each run
reported "share achieved 1/s" to one decimal and "100% occupied", so the dilation did
what it says.

| | Consumer, sampler | s | Consumed/s | Drops/s | Loop iter/s | Sampler ticks/s | Prediction |
|---|---|---|---|---|---|---|---|
| T0 | real, 50 ms | 1 | 11,497 (drained in 3 s) | 1 | 69,986 | 20.0 | held |
| T1 | real, 50 ms | 4 | 3,160 | 11 | 18,963 | 20.0 | held |
| T2 | real, 50 ms | 6 | **673** | 827 | 4,037 | 19.9 | held |
| T3 | real, 50 ms | 9 | **63** | 1,437 | 375 | 17.2 | held |
| T4 | real, 1,000 ms | 6 | 1,547 | 114 | 9,280 | 1.0 | failed in part: predicted 2,100/s and no overflow |
| T5 | real, 1,000 ms | 9 | **1,248** | 257 | 7,490 | 1.0 | held |
| T6 | batch, 50 ms | 6 | 2,018 | 271 | 137 | 19.3 | **failed**: predicted zero drops |
| T7 | batch, 50 ms | 9 | 970 | 527 | 64 | 19.1 | **failed**: predicted zero drops |
| T8 | real, 50 ms, 20 ms stalls | 9 | 77 | 1,423 | 461 | 18.2 | rate held; sampler part failed (more ticks than T3, not fewer) |
| T9 | real, 50 ms, 600 levels | 9 | 823 | 677 | 4,937 | 20.0 | held |
| T10 | real, 50 ms | 14 | **2** | 1,494 | 12 | **11.0** | held |
| T11 | batch, 50 ms | 14 | 248 | 1,248 | 13 | 13.3 | **failed**: predicted zero drops |

Per-second detail `(dt, queue, consumed, drops, sampler ticks, loop iterations)`:

```
T3:  (1.01, 50000, 139, 1380, 20, 835) (1.03, 50000, 90, 1456, 20, 541) (1.06, 50000, 83, 1488, 20, 497) (1.06, 50000, 2, 1591, 12, 12)
T10: (1.15, 50000, 4, 1711, 16, 25) (1.24, 50000, 2, 1856, 14, 14) (1.2, 50000, 2, 1778, 11, 10) (1.08, 50000, 1, 1637, 10, 10)
T7:  (1.02, 48524, 3001, 0, 20, 186) (1.11, 49848, 339, 0, 21, 31) (1.04, 50000, 575, 849, 19, 38) (1.04, 50000, 405, 1147, 20, 29)
```

Reading:

- **One slowdown reproduces NQ and ES together.** At `s` = 9 the NQ configuration (50
  ms sampler) takes 63 events/s and the ES and GC configuration (1,000 ms sampler)
  takes 1,248/s: a factor of 20 from the sampler setting alone. Production in the
  pinned window: NQ 1 to 44/s, ES not overflowing or at 545 to 1,017/s, GC 63 to 354/s
  with an options stream the harness lacks.
- **NQ's two production numbers sit between T3 and T10.** Production: 1 to 44 events/s
  consumed and 14.4 sampler ticks/s (M2, M8). T3: 2 to 139/s and 12 to 20 ticks/s.
  T10: 1 to 4/s and 10 to 16 ticks/s. No second thread is involved.
- **There is a cliff, which is the bimodal behaviour of M2.** 3,160/s at `s` = 4, 673
  at 6, 63 at 9, 2 at 14. A change of 1.5 times in CPU share (4 to 6) moves the
  consumer from draining to losing half of the arrivals, and the next 1.5 times (6 to
  9) to taking 4% of them.
- **Every "real" row obeys consumed = loop iterations / 6** (4,037 / 6 = 673; 375 / 6
  = 63; 12 / 6 = 2). H9 again.
- **The batch consumer is not immune to this, unlike in M7.** It takes 3, 15, and 124
  times more than today's consumer at `s` = 6, 9 and 14, and it still overflows from a
  pinned start. In T7 the sampler (7.0% of wall at idle speed, so 63% of the thread at
  `s` = 9) and the heatmap capture (2.1%, so 19%) left 18% for everything else. A
  batch also ends at each trade, because the trade path yields to the loop: T11 took
  19 events per loop turn, not 256.
- **Why it works this way (mechanism).** Work that arrives on the wall clock (20
  sampler ticks/s, the arrivals themselves) costs `s` times more of a starved thread.
  When that fixed work reaches the whole thread, the loop never idles, each turn
  carries a full round of it, and the six-iteration consumer advances one step per
  turn. The model `capacity = (1 - s*U) / (s * c)` predicted the "real" rows within a
  factor of 1.5 down to the edge and failed past it; it is a guide, not a result.
- **The absolute `s` is in harness units.** The harness loop at 1,500 events/s is
  about 20% of an idle core (sum of the measured parts in T0). Production carries more
  (5.3), so it reaches the edge at a lower `s`. On 2026-09-22 the ES and GC containers
  read 50% and 32% of a core before they were capped (6.4), which would put the edge
  at an `s` of 2 to 3. That is an estimate nobody ran, and those readings may
  themselves have been taken under starvation.
- Calibration read 108, 122 and 117 ms at the start of this run and 72 and 102 ms at
  the end, against 50 to 83 ms in the earlier runs, so the host itself was about 1.5
  to 2 times slower during it. `s` multiplies whatever the host gave.

### 6.3 M15: which fix holds under a starved thread (measured, harness)

| | Consumer, sampler, book | s | Start | Consumed/s | Drops/s | Queue at end | Prediction |
|---|---|---|---|---|---|---|---|
| B1 | batch, 1,000 ms, 1,700 levels | 9 | pinned | 10,151 | **0** | 6,325 | held, better than predicted |
| B2 | batch, 50 ms, 600 levels | 9 | pinned | 4,013 | 427 | 35,270 | held in part: it drains, with drops while near the cap |
| B3 | batch, 1,000 ms, 1,700 levels | 14 | pinned | 5,438 | **0** | 30,265 | held, better than predicted |
| R1 | real, 1,000 ms, 1,700 levels | 14 | pinned | 72 | 1,428 | 50,000 | **failed**: predicted 700/s; it is pinned |
| B4 | batch, 50 ms, 1,700 levels | 6 | empty | 1,498 | **0** | 1 | held |
| B5 | batch, 50 ms, 600 levels | 14 | pinned | 1,972 | 39 | 47,426 | held |
| R2 | real, 50 ms, 1,700 levels | 6 | empty | 1,053 | 0 | 2,233 and growing | held |

Reading:

- **B4 against R2 is the case for F1.** Same starvation, same sampler, empty start:
  the batch consumer holds the queue at 38 to 146 events; today's consumer falls
  behind by about 450 events/s (268, 928, 1,385, 1,793 queued in successive seconds)
  and would reach the cap in about two minutes.
- **B1 and B3 are the case for pairing it with less sampler work.** F1 with the 1,000
  ms sampler dropped nothing at `s` = 9 and `s` = 14 and drained the pinned queue at
  5,438 to 10,151 events/s.
- **R1 is the case against the sampler change alone.** Today's consumer with the 1,000
  ms sampler is pinned at `s` = 14 (72/s). That is the state ES and GC would reach
  under heavier starvation than 2026-10-02 showed.
- B2 and B5: on a 600-level book F1 alone has capacity above the arrival rate at `s` =
  9 and `s` = 14, but it is uneven second to second (220 to 3,878/s in B2) and drops
  while the queue is still near its cap.
- These are 5 s runs. They show which side of the arrival rate each configuration is
  on; they are too short to give a steady-state drop rate.

### 6.4 Prior records (Phase 0 of the procedure)

A grep for the symptom's own identifiers
(`event_queue_depth|queue_overflow|event queue overflow`) finds 42 occurrences in 14
files under `tasks/` (this file among them) and 52 in 11 files under `docs/`. Two
files carry measurements that bear on the cause. Both are an earlier session's, cited
here, not re-measured. Of the 25 files, these two and
`docs/nq-rth-divergence-2026-09-30.md` were read; the rest were not read for a cause
claim, so a prior claim in one of them is not excluded.

`tasks/feed-lag-2026-09-22.md`, findings 4 and 5, measured 2026-09-22 15:07 to 15:15Z
with NQ's queue at 50,000:

- `\System\Processor Queue Length` averaged 35.7 over three samples with
  `\Processor(_Total)\% Processor Time` at 100%, on 4 physical cores.
- `docker stats`: GC 109.18%, NQ 108.58%, ES 91.89%, timescaledb 33.33%,
  rithmic-bridge 29.36%, nats 12.45%: 385% in total, "96% of the four physical cores,
  before any host process runs". Earlier in that session GC read 32.12%, NQ 101.06%
  and ES 50.22%.
- Host free memory 771 to 2,357 MB of 16,075 MB, with 319 to 14,234 hard page faults/s.
- A 60 s clock jitter test inside the VM read p99 6.8 ms and a maximum of 10.7 ms.
- At 19:54Z the processor queue was 2 and every queue had drained.

What this adds, and what it does not:

- It is the direct measurement of H3 that 2026-10-02 lacks, on a day with the same
  symptom. It also answers the question left open in 5.4: the pinned state existed
  before the candle reader (2026-09-28) and before D621 (2026-09-30).
- That file reads "about one full core" per product as each product's ceiling. M5
  shows the consumer path needs far less than a core at these rates on an idle host,
  and a loop with a backlog reads 100% whatever the cause, because it never idles. The
  100% is a symptom of the backlog; the starvation is the processor queue.
- **The pinned products are a large part of the host's load** (three containers near
  100% out of 385%). A product that pins starts using a whole core, which starves the
  others further. That would make the pinned state self-sustaining and explain why all
  three recover together. *Mechanism, not measured.*
- The jitter figure says the stalls are short (about 10 ms), which is the shape M14
  modelled with 5 ms and 20 ms stalls, and is consistent with M8's "many small
  delays, not long freezes".

`tasks/book-repair-2026-09-30.md`, premises P23 and P26: on 2026-09-29 ES and GC
overflowed as well (263,989 and 45,443 drops against NQ's 9,714,840), and 18 product
logs held zero "NATS slow consumer" warnings against 34,038 overflow warnings. The
second is the same fact as M9 from another angle: the producers keep up.

### 6.5 M16: the host at idle (measured)

Command, from PowerShell:

```powershell
Get-Counter -Counter '\System\Processor Queue Length','\Processor(_Total)\% Processor Time','\Memory\Available MBytes','\Memory\Pages/sec','\Memory\Page Reads/sec' -SampleInterval 2 -MaxSamples 5
docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}'
```

Prediction: processor queue under 5, processor time under 30%, several GB of memory
available, product containers under 10% CPU.

```
2026-10-04T07:34:00Z
queue length 0.0 | processor time 10.0 | available MB 1204 | pages/s 18.9  | page reads/s 2.0
queue length 0.0 | processor time 26.8 | available MB 1179 | pages/s 32.9  | page reads/s 4.0
queue length 0.0 | processor time 25.9 | available MB 1190 | pages/s 100.0 | page reads/s 12.9
queue length 0.0 | processor time 18.5 | available MB 1192 | pages/s 5.0   | page reads/s 0.5
queue length 0.0 | processor time 46.1 | available MB 1190 | pages/s 84.1  | page reads/s 8.4
booksmart-booksmart-es-1 0.77% 305MiB / 10.7GiB
booksmart-booksmart-1 1.23% 203MiB / 10.7GiB
booksmart-booksmart-nq-1 1.24% 185.2MiB / 10.7GiB
booksmart-timescaledb-1 1.18% 2.284GiB / 10.7GiB
booksmart-nats-1 2.19% 8.277MiB / 10.7GiB
booksmart-rithmic-bridge-1 0.08% 69.55MiB / 10.7GiB
```

(Reformatted from the counter output; the values are unchanged. Caddy and the watchdog
read 0.00%.)

Reading: the queue and container predictions held. The memory prediction failed: the
host has about 1.2 GB available with the market closed and every product container
under 310 MB. NQ's process was 876 MB in the pinned window (M1). So the host enters a
busy session with almost no free memory, which is the condition under which
`tasks/feed-lag-2026-09-22.md` recorded thousands of hard page faults per second.
Whether paging or the processor queue does more of the starving is not measured; both
are stalls the guest cannot see, and section 5.1 reads both.

### 6.6 Corrections made to the sections above after the first write

- Section 1, points 3 to 5: rewritten. The first write said the cause of the slow loop
  was not identified and that F1 "dropped nothing"; that was true of M7 only.
- M3: the quiet-hour `lag_ms` figures.
- Section 3: H3 moved from "contributor, not sufficient" to best supported; H10 moved
  from open to not supported; the H9 row records where the batch prediction failed.
- Section 3.1: the reading, and the hourly table pasted in.
- Section 4: F1, F4a and F4b rewritten with the M14 and M15 figures; F8 added; the
  order changed from "F1 first, alone" to F1 with a sampler change on NQ.
- Section 5: the probe gained `calib.py` and the host counters, and the outcome table
  was rewritten, because on-CPU share alone cannot separate the outcomes.

---

## Appendix: `calib.py`

```python
"""Single-thread speed probe: how long a fixed pure-Python loop takes in this container.

Usage: python -B - < calib.py   (run inside a product container; read-only, in memory)
wall_ms against the idle baseline is the slowdown the thread sees.
cpu_ms below wall_ms means the guest scheduler held the process back.
wall_ms inflated with cpu_ms about equal to it means a stall the guest cannot see.
"""
import time

for _ in range(3):
    t, c = time.perf_counter(), time.process_time()
    x = 0
    for i in range(5_000_000):
        x += i
    w, u = time.perf_counter() - t, time.process_time() - c
    print("calib wall_ms %.0f cpu_ms %.0f" % (w * 1e3, u * 1e3))
```

Idle output today (`<qo>\calib-idle-booksmart-nq.txt`):

```
calib wall_ms 471 cpu_ms 467
calib wall_ms 472 cpu_ms 472
calib wall_ms 518 cpu_ms 518
```

## Appendix: `procprobe.py`

```python
"""Read-only /proc probe: threads, per-thread CPU, run-queue wait, context switches.

Usage: python -B - [seconds] < procprobe.py   (run inside a product container)
With seconds > 0 it samples twice and prints the difference.
"""
import os
import sys
import time

HZ = os.sysconf("SC_CLK_TCK")
WAIT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0


def find():
    me = os.getpid()
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == me:
            continue
        try:
            cmd = open("/proc/%s/cmdline" % d, "rb").read().replace(b"\0", b" ").decode()
        except Exception:
            continue
        if "booksmart" in cmd and "python" in cmd and " - " not in cmd:
            return int(d), cmd[:60]
    return None, ""


def snap(pid):
    out = {"threads": {}}
    for tid in os.listdir("/proc/%d/task" % pid):
        try:
            raw = open("/proc/%d/task/%s/stat" % (pid, tid)).read()
            comm = raw[raw.index("(") + 1: raw.rindex(")")]
            f = raw[raw.rindex(")") + 2:].split()
            sched = open("/proc/%d/task/%s/schedstat" % (pid, tid)).read().split()
            out["threads"][tid] = (comm, (int(f[11]) + int(f[12])) / HZ, int(sched[0]) / 1e9, int(sched[1]) / 1e9)
        except Exception:
            continue
    for line in open("/proc/%d/status" % pid):
        if line.startswith(("Threads", "voluntary_ctxt", "nonvoluntary_ctxt", "VmRSS")):
            k, v = line.split(":", 1)
            out[k] = v.strip()
    out["t"] = time.time()
    return out


pid, cmd = find()
print("pid", pid, "|", cmd, "| HZ", HZ, "| python", sys.version.split()[0])
a = snap(pid)
print({k: v for k, v in a.items() if k != "threads"})
print("tid comm cpu_s(stat) oncpu_s(schedstat) runqueue_wait_s")
for tid, v in sorted(a["threads"].items(), key=lambda kv: -kv[1][1]):
    print(" ", tid, v[0], "%.2f %.2f %.2f" % v[1:])
if WAIT > 0:
    time.sleep(WAIT)
    b = snap(pid)
    dt = b["t"] - a["t"]
    print("-- delta over %.1f s --" % dt)
    for tid, v in sorted(b["threads"].items(), key=lambda kv: -kv[1][2]):
        o = a["threads"].get(tid, (v[0], 0.0, 0.0, 0.0))
        print(" ", tid, v[0], "on-cpu %.1f%% | run-queue wait %.1f%%" % (
            (v[2] - o[2]) / dt * 100, (v[3] - o[3]) / dt * 100))
```
