# Docker wedge root cause: the products exhaust the WSL VM every 1.4 to 2.7 hours

2026-08-14. Written from a live investigation following `diagnose`. The wedge is **not** a Docker
fault, a disk fault, or the memory-pressure story recorded on 2026-07-23. It is unbounded heap
growth in the three Python product processes, walking into the 7,942 MB WSL VM cap.

Read `docs/autoheal-detection-latency-2026-08-14.md` next to this; it covers detection and
recovery timing. This document covers why the wedge happens at all.

---

## 1. The probe

`public.system_metrics` already records `process.memory_mb`, which is
`psutil.Process().memory_info().rss` (`src/booksmart/monitoring/service.py:497-500`). It is the
app's own instrument, sampled roughly every 35 seconds per product, and it survives the restarts
because it is in Postgres rather than in the containers.

The query that settles it finds every point where a product's RSS fell by more than 500 MB
between consecutive samples, which is the restart signature:

```sql
WITH s AS (
  SELECT time, instrument, value,
         lag(value) OVER (PARTITION BY instrument ORDER BY time) AS prev
  FROM public.system_metrics
  WHERE metric_name='memory_mb' AND time > now() - interval '15 hours'
)
SELECT to_char(time,'HH24:MI:SS') AS died_at, instrument,
       round(prev::numeric,0) AS reached_mb, round(value::numeric,0) AS restarted_at_mb
FROM s WHERE prev - value > 500 ORDER BY time;
```

Run it from PowerShell, not the Bash tool (the MSYS path rewrite eats container-side paths):

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
  psql -U booksmart -d booksmart -c "<query>"
```

## 2. What it returns

Seven restart events in fifteen hours. All three products die **together, within 15 to 30
seconds** of each other, which is the signature of a VM-wide event rather than per-container
OOM kills.

| died at (UTC) | NQ | ES | GC | combined | wedge |
|---|---|---|---|---|---|
| 08:27:57 | 2543 | 1430 | 1331 | 5304 | earlier |
| 11:15:12 | 2858 | 1446 | 1298 | 5602 | #30, detected 11:13 |
| 11:58:48 | 1510 | 880 | 877 | 3267 | **anomaly, see §6** |
| 13:53:34 | 2996 | 1528 | 1402 | 5926 | #31, detected 13:51 |
| 16:16:38 | 2944 | 1678 | 1255 | 5877 | #32, onset 15:14 |
| 17:58:16 | 3473 | 1791 | 1123 | 6387 | #33, detected 17:56 |
| 19:39:06 | 3587 | 1780 | 1017 | 6384 | #34, detected 19:37 |

Each product restarts at 224 to 273 MB. The peak combined figure, summed correctly per minute
across all three instruments, is **6,388 MB at 17:44**.

## 3. Why that is the ceiling

`.wslconfig` sets `memory=8GB`, which the guest reports as 7,942 MB total. At peak:

```
products      6,388 MB
timescaledb     780 MB
watchdog         90 MB
rithmic-bridge   80 MB
nats + caddy     40 MB
               -------
               7,378 MB   of 7,942 MB
```

That leaves about 560 MB for the guest kernel, dockerd, containerd and all page cache. Measured
at a quiet moment 59 minutes after a restart, the VM already had only 1,624 MB available and
1,731 MB of reclaimable cache. At peak both go to zero.

**The `.wslconfig` caps are not the fix and were never going to be.** The file's own comment
records that they were added *because of these outages*. They bound the ceiling; they do nothing
about the growth underneath it. Capping at 8 GB makes the wedge arrive sooner than an uncapped VM
would, and uncapping it starves Windows instead, which is the failure the comment describes.

## 4. Growth rate, and what it scales with

Per cycle, NQ alone:

| cycle | duration | growth | rate |
|---|---|---|---|
| 08:28 → 11:15 | 167 min | 226 → 2858 MB | 15.8 MB/min |
| 11:58 → 13:53 | 115 min | 227 → 2996 MB | 24.1 MB/min |
| 13:53 → 16:16 | 143 min | 255 → 2944 MB | 18.8 MB/min |
| 16:16 → 17:58 | 102 min | 237 → 3473 MB | 31.7 MB/min |
| 17:58 → 19:39 | 101 min | 245 → 3587 MB | 33.1 MB/min |

A host-side sample taken at 20:28 to 20:38 UTC, after the RTH close, read **8.8 MB/min** for the
same process. The rate roughly quadruples between the overnight session and the RTH afternoon,
and it falls away again at the close.

That is the important qualitative fact: **growth scales with market activity**. A warm-up cache
or a fixed history load would plateau. Something is retained per message.

The growth is anonymous memory, not page cache. Read from each container's own cgroup
(`docker exec <c> grep -E '^(anon|file|slab) ' /sys/fs/cgroup/memory.stat`):

| container | anon | file | slab |
|---|---|---|---|
| nq | 2,332 MB | 38 MB | 7 MB |
| es | 1,462 MB | 44 MB | 7 MB |
| gc | 897 MB | 35 MB | 7 MB |
| timescaledb | 366 MB | 414 MB | 6 MB |
| rithmic-bridge | 43 MB | 82 MB | 3 MB |

Timescale and the bridge show the healthy shape, cache comparable to or larger than heap. The
three Python products are 96 to 98 percent heap. This is a leak, not a cache.

## 5. How memory exhaustion becomes a 500 on `/v1.55/containers/json`

The engine API degrades before anything else does, because the most expensive call Docker makes
is the one it makes constantly.

- Docker Desktop (PID confirmed as the `Docker Desktop` process) continuously spawns
  `docker.exe stats --all --no-trunc --no-stream --format "{{ json .}}"`.
- Measured on a *healthy* VM 59 minutes after a restart: `docker ps -q` takes **119 to 141 ms**;
  `docker stats --all --no-stream` takes **2,182 ms**. Roughly 16x.
- It is spawned faster than it completes, so **three copies run concurrently at all times**, even
  when nothing is wrong. `--all` also enumerates the stopped `scaleref_gc` and `scaleref_nq`
  containers.

As the VM loses headroom, that sweep slows further, the overlap deepens, and the API saturates.
`com.docker.backend.exe.log` records the collapse as the backend losing its own stats service:

```
[com.docker.backend.exe.ipc][W] (…) cb6a028a-stats C<-S ConnectionClosed
    GET /ping (…): Get "http://ipc/ping": context deadline exceeded
```

591 of these today, in bursts that bracket the wedges:

| burst (UTC) | duration | failures | wedge |
|---|---|---|---|
| 13:41:50 → 13:52:37 | 10.8 min | 72 | #31 detected 13:51 |
| 15:15:58 → 16:15:53 | **59.9 min** | 381 | #32, restart at 16:16:38 |
| 17:39:48 → 17:50:33 | 10.8 min | 63 | #33 detected 17:56 |
| 17:51:43 → 17:57:18 | 5.6 min | 45 | #33 |
| 19:33:31 → 19:37:58 | 4.4 min | 30 | #34 detected 19:37 |

The #32 burst is the one to note: it runs for a full hour and ends at the restart, which
independently confirms that #32's onset was 15:15 and the autoheal detected it about 60 minutes
late. The burst start is an **earlier onset marker than `docker ps` timing out**, by 4 to 16
minutes on three of four.

Then `docker ps` crosses the autoheal's 20 s timeout, then 60 s, and returns
`500 Internal Server Error`. The autoheal runs `wsl --shutdown` (`scripts/docker_autoheal.ps1:267`),
the VM is rebuilt, every container restarts at ~250 MB, and the clock starts again.

## 6. What is NOT established

- **The leak site in the Python code is not identified.** The leading candidate was
  `LiquidityClusterer`, whose `BinStats.bid_membership_history` / `ask_membership_history` are
  declared `field(default_factory=deque)` with no `maxlen` (`clustering.py:47-48`) and are
  appended to for *every* bin on *every* frame including bins absent from the frame
  (`clustering.py:157-163`). **That candidate is refuted:** the only construction site,
  `_get_or_create` at `clustering.py:420-427`, passes `maxlen=self._membership_smooth_frames` to
  both, and `_bins` is pruned when a bin's counts reach zero (`clustering.py:202-205`). The
  unbounded default is never the one used.
- **The 11:58:48 event is unexplained.** It restarted all three products at a combined 3,267 MB,
  roughly half the ceiling, so it is not memory-driven. It is 43 minutes after the 11:15 restart,
  which is inside the autoheal's 30-minute cooldown only for the first 30 of those minutes.
- **Whether the leak is one site or several.** All three products leak, at rates that track their
  message volume (NQ > ES > GC), which is consistent with one shared code path on the tick route,
  but that is inference, not measurement.

## 7. Hypotheses tested and ruled out

Recorded so the next session does not re-open them.

- **Guest kernel OOM / hung task / I/O error.** `dmesg` inside `docker-desktop` holds 581 lines
  ending at t=48 s, with no OOM, no `blocked for more than`, no I/O errors. Caveat that limits
  this: `wsl --shutdown` wipes the ring buffer, so dmesg only ever covers since the last recovery
  and can never cover a wedge. It is not usable as evidence about the wedge window.
- **Host memory pressure as the primary cause.** Real but secondary: 1.39 GB free of 15.70 GB,
  commit at 93%, 4,028 MB in the pagefile, and about 2.2 GB of guest memory non-resident. This
  makes the collapse sharper. It is not what drives the cycle, because the cycle's period tracks
  the products' growth rate and resets exactly when they restart.
- **Disk / VHDX saturation.** No I/O errors in the guest, and the products' memory is anonymous,
  not page cache, so the growth is not file-backed.
- **Docker Desktop's stats poller as the cause.** Refuted by the control: the three concurrent
  `docker stats --all` processes are running right now with no wedge in progress. It is an
  amplifier, not the cause.

## 8. Options, none applied

Nothing here has been applied. AGENTS.md forbids autonomous bug fixes, and every option below
changes live production behaviour on the trading path.

1. **Find and fix the leak.** The only real fix. Needs an instrument first: a periodic
   `gc.get_objects()` type histogram, or `tracemalloc` snapshot diffs, emitted from the
   monitoring loop that already computes `process.memory_mb`. That is additive diagnostics, but
   it still requires an image rebuild and a deploy.
2. **Per-container `mem_limit` in `docker-compose.yml`.** Currently `memLimit=0` on all three, so
   nothing bounds a runaway product except the VM itself. Limits totalling below the VM cap would
   convert a stack-wide 5 to 12 minute outage into a single-product restart of a few seconds,
   since the policy is already `unless-stopped`. This treats the symptom, and it will fire often:
   NQ peaks at 3,587 MB, so any limit low enough to protect the VM will kill NQ every cycle.
3. **Scheduled pre-emptive restart** of the products below the ceiling. Trades a predictable short
   gap for an unpredictable long one. Same objection as 2, plus it hides the leak.
4. **Detect on the stats-ping burst** rather than on `docker ps`, buying 4 to 16 minutes. This is
   detection, not prevention, and belongs with the autoheal work.

Option 1 is the one worth doing. Options 2 and 4 are worth doing alongside it, because the leak
may take a while to find and the stack is live meanwhile.

## 9. Live confirmation, and a prediction on the record

A host-side sampler is running at `scratchpad/mem-sampler.ps1`, writing `mem-growth.csv` every 60
seconds. It deliberately makes **no** Docker API calls, because the engine API is the thing under
suspicion and a sampler that polled it would add to the load it is supposed to measure. It reads
`free -m` inside the VM and the Windows perf counters instead.

The first seven minutes after the 19:39 restart cycle, all figures MB:

```
20:40  vm_used 5894  vm_free 260  vm_avail 1423  swap 0  host_commit 94.6%
20:47  vm_used 6036  vm_free 111  vm_avail 1275  swap 0  host_commit 94.7%
```

`vm_used` rising 20.3 MB/min, `vm_avail` falling 21 MB/min, swap still untouched.

**Prediction, recorded before the fact:** at that rate the VM exhausts its headroom about 60
minutes from 20:47, so the next wedge falls near **21:45 to 22:15 UTC**, a cycle of roughly 2.2
hours, inside the observed 1.4 to 2.7 hour range.

If a wedge happens materially earlier or later than that, or happens with `vm_avail` still healthy,
this diagnosis is wrong and should be re-opened. That is the point of writing it down. The
measurement-branch equivalent of a regression test is the probe plus its predicted number, so the
next session re-measures rather than re-argues.

## 10. Outcome of that prediction: the timing is wrong, the mechanism is confirmed

Written at 21:25 UTC, while the predicted window is still open, so this is not written with the
answer in hand.

**The prediction will miss, and the reason is an effect section 9 did not account for.** Growth
stopped at 21:02 UTC:

| window | `vm_used` | rate |
|---|---|---|
| 20:39 → 21:02 | 5,869 → 6,472 MB | 26.2 MB/min |
| 21:02 → 21:25 | 6,472 → 6,525 MB | 2.3 MB/min |

An eleven-fold drop, and the inflection sits on the daily maintenance break. All three products
declare `daily_break=(time(17, 0), time(18, 0))` in `src/booksmart/products/{gc,es,nq}.py`, which
in August is **21:00 to 22:00 UTC**. The tape stopped and the growth stopped with it, within one
sample of each other.

So section 4's claim that growth scales with market activity now rests on three independent
observations rather than two: the RTH-versus-overnight rate ratio, the 20:28 post-close sample, and
this hour of near-zero inbound. That part is stronger than it was.

**And the break establishes something the earlier samples could not.** Across a full hour with
almost no inbound messages, `vm_avail` held between 773 and 834 MB and never recovered. Nothing was
returned. A cache sized to recent activity would have been trimmed, or at minimum would stop being
retained once the traffic that justified it stopped. This is retention by a structure that only
grows, which is the shape the census is built to name.

One thing that is not evidence of recovery: `vmmem_ws_mb` fell from about 4,000 to about 1,800 over
the same hour. That is the Windows-side working set of the VM process, and `autoMemoryReclaim=gradual`
in `.wslconfig` is what moves it. Inside the guest `vm_used` did not fall. The host stopped backing
pages the guest is still holding, so reading that column as the leak releasing would be wrong.

**Revised prediction, again recorded before the fact.** Growth resumes when the session reopens at
22:00 UTC. The overnight rate measured in section 4 runs 15.8 to 24.1 MB/min, and the quiet sample
just after the RTH close read 8.8. From roughly 775 MB of headroom that is 32 to 88 minutes, so the
next wedge falls near **22:35 to 23:30 UTC**.

The re-open condition from section 9 stands, with one correction to it: a wedge that arrives *during*
a maintenance break, or during a weekend, refutes the activity-driven mechanism outright, because
there is no tape to drive it.

## 11. The census is live, and I destroyed the prediction to get it there

### The prediction cannot be scored, and that is my doing

Section 10 put the next wedge at **22:35 to 23:30 UTC**. The deploy restarted all three products at
**22:22 UTC**, thirteen minutes before that window opened. The sampler shows the reset in one step:

| sample | `vm_used` | `vm_avail` |
|---|---|---|
| 22:21:46Z | 5,972 MB | 1,277 MB |
| 22:22:47Z | **1,238 MB** | **6,023 MB** |

So the run that would have tested the revised prediction no longer exists. That is a real loss and
it is not recoverable by waiting; the next wedge tests a *new* prediction from a new baseline, not
this one. Recording it rather than quietly letting section 10 read as open.

It was the right trade and it should be stated as a trade rather than as a free win. The prediction
would have produced one more confirmation of a mechanism sections 4, 9 and 10 already establish
three ways. The deploy produced the instrument that names *which structure* retains, which is the
open question and the only thing the prediction could never answer.

### What shipped

`deploy.ps1 -Force` at 22:1xZ, image tagged `7111821-dirty`, exit 0. Migration gate at `0034 (head)`.
Health gate green on all five app containers, caddy edge check green.

Two things worth keeping about the deploy itself. The infra services were **not** recreated
(`nats` and `timescaledb` both still reading `Up 3 hours` after the deploy, against `Up 2 minutes`
for everything else), which is the config-hash pre-check in `docs/deploy-notes.md` doing its job;
the 2026-08-12 precedent for getting that wrong is 65,050 dropped rows. And the image was overdue
rather than optional: `12c2939` was in HEAD and not in the deployed image, while `config/` is a
bind mount, so a restart *without* a rebuild would have crash-looped on a template the running code
could not resolve.

### First readings, and they are a baseline, not a finding

`process.heap_census`, 10 minute cadence, first sample about two minutes after start:

| product | `allocated_blocks` | largest path | size |
|---|---|---|---|
| GC | 950,216 | `orchestrator._uoa_detector._adv_fetcher._daily_volumes` | 7,455 |
| ES | 956,849 | `orchestrator.context.delta_tracker._states['4h'].buckets` | 12,463 |
| NQ | 959,712 | `orchestrator.context.delta_tracker._states['8h'].buckets` | 14,660 |

**A single census answers nothing about a leak.** The instrument reads as a series; the question is
which path grows between samples, and one sample has no growth in it. Do not quote these numbers as
a cause.

One thing the first sample *can* do is rule out, and it does. The `delta_tracker` states dominate
the ES and NQ lists, and they are bounded: NQ's `['4h'].buckets` reads exactly **14,400**, which is
four hours of one-second buckets and its `maxlen`. A container that is full two minutes after start
is seeded from history and cannot grow further. Whatever retains without limit for 1.4 to 2.7 hours,
it is not those, and they should not be re-opened as candidates on the strength of their size.

Two entries are worth watching precisely because their types are unbounded:

- `_uoa_detector._adv_fetcher._daily_volumes`, a `defaultdict`, reads **7,455 on all three products
  at once**. Identical across products points at a shared seeded load rather than per-product
  accumulation, so the number to watch is whether it moves at all, not what it is.
- `orchestrator.context.options_engine._seeded_oi_by_symbol`, a `dict`, reads 330 / 3,779 / 1,574
  for GC / ES / NQ. That spread tracks chain width, which is what it should do at seed time.

The next census lands about ten minutes after the first, and the readable answer is the first
sample after roughly an hour of live tape. Nothing here should be acted on before then.

### The first delta, and it exposes a gap in the instrument

Second sample, about ten minutes after the first:

| product | `allocated_blocks` t1 → t2 | net objects | largest path, t1 → t2 | 25th entry, t1 → t2 |
|---|---|---|---|---|
| GC | 950,216 → 952,490 | **+2,274** | 7,455 → **7,455** | 83 → **24** |
| ES | 956,849 → 963,374 | **+6,525** | 12,463 → **12,463** | 69 → **24** |
| NQ | 959,712 → 965,893 | **+6,181** | 14,660 → **14,660** | 52 → **24** |

Two facts sit badly together. **Net object count rose on all three products**, which is retention and
not churn; `sys.getallocatedblocks` is a net figure, so allocate-then-free does not move it.
**And no named path grew at all.** The largest entry on each product is identical between samples to
the unit.

The third column is why neither of those can yet be interpreted. The 25th-ranked entry fell from
83 / 69 / 52 to **24 on all three**, so the composition of the ranking is unstable between samples
in a way the data alone does not explain: a walk that saw everything the first walk saw, plus
whatever grew, should have a floor that rises.

**The instrument cannot say which it is, and that is a defect in it.** `census()` bounds the walk
four ways (depth 6, follow limit 50, 10,000 visits, 100 ms) and returns `entries[:top_n]` with
nothing else. `_log_heap_census` logs `instrument`, `allocated_blocks` and `largest`. So a walk that
drained its queue and a walk that stopped at the time budget produce **identical-looking output**,
and "no path grew" cannot be distinguished from "the walk did not reach the path that grew".

The 100 ms budget is the likely bound, not the visit cap: the module's own docstring records 553 ms
median on a dense synthetic graph at the visit cap, and these processes are now carrying live tape
rather than the near-idle roots the budget was measured against.

**The exact change**, finished and unapplied:

```python
# src/booksmart/monitoring/heap_census.py - report the walk, not only its result
@dataclass(frozen=True, slots=True)
class CensusResult:
    entries: list[CensusEntry]
    visits: int
    elapsed_ms: float
    complete: bool   # the queue drained, so this ranking IS the top N
```

`complete` is `not queue` at loop exit, which is the one bit that decides whether a ranking can be
read as a ranking. `census()` returns `CensusResult`; `_log_heap_census` adds `visits`,
`elapsed_ms` and `complete` to the log line.

**The test that pins it:** drive `census()` over a graph wide enough to exceed the budget with
`time_budget_ms` set low, assert `complete is False` while `entries` still returns a ranking; then
the same graph with a generous budget, assert `complete is True`. Mutating `complete` to a constant
`True` must fail the first arm.

Until that lands, **read `allocated_blocks` as the series and treat `largest` as a lead, not a
measurement.** The net-object figures above are trustworthy; the ranking beneath them is not yet.

One thing the object counts do say, and it is worth holding loosely against one delta: +6,525 net
objects over ten minutes is about 11 per second, against a memory rate the sampler puts near
4.6 MB/min over the same window. That is roughly 7 KB per retained object, which is buffer-shaped
rather than small-record-shaped. If it holds over an hour it points away from a growing list of
scalars and towards retained payloads.

**That defect is now fixed, and it went live while this section was being written.** `762ece7`
lands `CensusResult` with `complete`, `visits` and `elapsed_ms`, red test first at `c967f54`, both
guards mutated and killed. `src/` is not bind-mounted, so it needed an image rebuild; the parallel
session built one at **06:03:21Z** and recreated all three product containers at **06:06:30Z**, and
the running image carries both `CensusResult` and `perf_counter`. So every census line **before**
06:06:30Z was produced without `complete` and inherits the caveat above; every line after it does
not.

## 12. Seven hours after the deploy, and the whole window is a closed market

**Correction, 2026-08-15 06:20Z. This section first claimed the growth rate was down by a factor of
about 40, and that claim does not survive its own control.** The comparison is a live-tape control
against a dead-feed treatment. What follows is the corrected form; the numbers are unchanged, the
reading of them is not.

**The premise that breaks it.** 2026-08-15 is a Saturday. CME closed the week on Friday at 21:00Z,
and the newest row in both tape tables is exactly that:

```
now                |2026-08-15 06:18:18+00
trades  newest     |2026-08-14 21:00:00+00
minute_bars newest |2026-08-14 21:00:00+00
```

The restart was at 22:22Z on Friday, **83 minutes after the weekly close**. So the entire post-deploy
window carried no market data at all, while every control cycle in §4 ran on Friday's live session.

| | pre-deploy control | post-deploy |
|---|---|---|
| growth rate | 15.8 to 24.1 MB/min | 0.47 MB/min |
| window | 22:23Z to 05:26Z, **live tape** | 22:23Z to 05:26Z, **no tape** |
| wedges | one every 1.4 to 2.7 h (five in 8.4 h) | none in 7 h |

The post-deploy figure itself stands: 1,318 MB at 22:23Z against 1,517 MB at 05:26Z, 199 MB over 423
minutes. **What it measures is the idle floor of these three processes, not the effect of the
rebuild.** The wedge is driven by tape volume, so "no wedge on a closed market" is close to a
tautology, and it is not evidence of anything. The 0.47 MB/min number is worth keeping for exactly
one purpose: it is the baseline any future rate has to be read against.

**The prediction in §10 fails for this reason too, and that is a better explanation than the one
recorded there.** §10 predicted growth resuming "when the session reopens at 22:00 UTC" and a wedge
near 22:35 to 23:30Z. That was written against the daily 21:00 to 22:00Z maintenance break. On a
Friday there is no 22:00Z reopen; the next one is Sunday 22:00Z. So the restart at 22:22Z is not the
only reason the prediction went untested, and it is not the main one.

**Census object counts** over the 43 samples in that window: GC **+8,145**, ES **+59,413** with most
of it in before 01:53Z, NQ **+14,092**. Those accumulated with no tape arriving, which makes them the
one part of this section that got more interesting rather than less.

**§11's ambiguity is resolved, and it resolves in favour of the rankings.** First readings from the
live instrument, 06:06:59Z and 06:17:20Z:

| product | `complete` | `visits` | `elapsed_ms` |
|---|---|---|---|
| GC | true | 617, 715 | 5.7, 13.1 |
| ES | true | 619, 716 | 5.8, 9.3 |
| NQ | true | 648, 714 | 4.0, 8.3 |

The walk drains its queue every time, at roughly 700 visits against a 10,000 cap and under 13 ms
against a 100 ms budget. So the §11 rankings were true rankings, and the guess recorded there that
the 100 ms budget was the operative bound was wrong by two orders of magnitude. The unstable tail
has a plain cause visible in the same two samples: the
`batch_writer._queues['clusterer_checkpoints'][0][...]['qualified_bins']` paths are present at
06:06:59Z and gone at 06:17:20Z, because the queue flushed between them. Entries leaving the
ranking as a queue drains is the writer working, not the instrument truncating.

**What is NOT established.**

- **Whether the rebuild changed anything.** Nothing in a closed-market window can say. The image
  also moved `3200e90` to `7111821`, which is a range rather than a change, so even a clean result
  would not isolate a cause.
- **When the real test is.** Not the 13:30Z open, which this section originally said and which is
  wrong for a Saturday. Globex reopens **Sunday 2026-08-16 at 22:00Z**, and the first RTH open is
  **Monday 2026-08-17 at 13:30Z**. The Sunday reopen is the first moment any of this is testable.
- **Whether 0.47 MB/min is zero or a slow leak.** It accrued with no input, which argues it is a
  timer-driven or poller-driven accumulation rather than tape retention.

Re-run the sampler at the Sunday reopen against the §4 control. Until then this section supports no
conclusion about the fix, and it should not be cited as if it did.
