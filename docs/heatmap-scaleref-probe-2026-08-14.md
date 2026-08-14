# scale_ref stationarity probe, 2026-08-14: recovered from a killed run

This is a **data-recovery record**, not a plan. The probe it describes was destroyed
at 90% completion by Docker wedge #31, and its result was reconstructed from the
exited containers' stdout before they could be pruned. Nobody has re-run it.

## What ran

Two containers launched 2026-08-14 11:41:47Z:

```
scaleref_gc   sh -c sleep 6194; python /probe/probe_scale_ref.py GCZ6 COMEX 1800
scaleref_nq   sh -c sleep 6194; python /probe/probe_scale_ref.py NQU6 CME   1800
```

The source is `scripts/probe_scale_ref.py`. Both ran PASSIVE (the symbol was already
live on `rithmic.mbp`, so no command was published), rebuilt the book from increments
with no snapshot, and sampled a 1024-row band at 50 ms per column. `sleep 6194` put
the sampling window at 13:25:01Z to 13:55:01Z.

## How it died, and why this will happen again

Both containers carry `HostConfig.RestartPolicy.Name=no`. The autoheal recovers a
wedge with `wsl --shutdown`, which stops every container; those with a restart policy
come back and these do not. Both show `FinishedAt=2026-08-14T13:52:43Z`, `ExitCode=255`,
**2 minutes 18 seconds before the sampling window would have closed.**

`probe_scale_ref.py` writes to **stdout only**. There is no output file. Its entire
summary block, which is where min, max, median, p99, max ratio, largest step and the
full series get printed, runs after the sampling loop finishes. So the kill destroyed
the result outright while leaving the inputs in the container log.

Two things to change before re-running, and neither is done:

- Give the probe an `--output` path and flush the series to it as it samples, so a kill
  costs the tail rather than the whole run.
- Give the containers `--restart unless-stopped`, or accept that any run longer than
  the gap between wedges is a coin flip. Wedges #28 to #31 were 9.5 h, 5.6 h and 2.5 h
  apart, so a 30-minute probe is not safe by much.

## What was recovered

162 samples per product at 10-second intervals, `t=10` to `t=1620` of an 1800-second
window. Captured with `docker logs` against the exited containers.

| | n | min | median | max | max ratio | recomputes that moved it |
|---|---|---|---|---|---|---|
| GCZ6.COMEX | 162 | 21 | 27 | 41 | **1.95x** | 30 of 161 |
| NQU6.CME | 162 | 14 | 22 | 30 | **2.14x** | 54 of 161 |

**`scale_ref` is not stationary on either product.** GC held 27 for long stretches and
then ran to 41 between t=880 and t=950, a 1.5x move inside 70 seconds, before dropping
to 21 for nearly five minutes. NQ moved on a third of its recomputes. The probe's own
closing note is the reason this was measured: *"M5's per-slot ring copy costs what that
first number costs."*

Series as change-point runs, `tStart-tEnd:value` in seconds:

```
GCZ6  10-170:25 180-400:27 410-420:26 430-460:32 470-470:33 480-480:32 490-490:31
      500-510:32 520-520:33 530-610:27 620-620:28 630-630:30 640-640:28 650-700:27
      710-760:28 770-860:27 870-870:28 880-880:34 890-890:40 900-900:39 910-910:40
      920-930:41 940-940:40 950-950:39 960-960:29 970-970:27 980-980:26 990-1280:21
      1290-1310:23 1320-1370:25 1380-1620:27

NQU6  10-20:15 30-40:16 50-50:15 60-70:14 80-80:15 90-100:14 110-140:16 150-150:17
      160-160:16 170-170:15 180-190:14 200-230:15 240-240:14 250-290:16 300-300:18
      310-330:17 340-340:18 350-350:20 360-360:19 370-370:15 380-400:18 410-410:19
      420-420:17 430-430:16 440-450:15 460-460:17 470-480:15 490-490:19 500-510:15
      520-530:18 540-540:19 550-550:18 560-560:19 570-610:18 620-620:19 630-640:18
      650-650:19 660-670:18 680-680:19 690-690:20 700-750:21 760-760:23 770-780:21
      790-790:24 800-950:23 960-960:22 970-970:23 980-990:22 1000-1000:23
      1010-1020:22 1030-1280:23 1290-1300:27 1310-1360:29 1370-1370:30 1380-1620:29
```

## What is lost and cannot be recovered

- The last 180 seconds of both windows.
- Nothing else. **The recovered series is complete, not a subsample.** An earlier
  revision of this file called it a subsample and treated the spread as a lower bound;
  that was wrong. `probe_scale_ref.py:254-258` appends to `series` and prints inside
  the same `if columns % RECOMPUTE_EVERY == 0` block, so every recompute prints and
  every print is a recompute. `RECOMPUTE_EVERY` is 200 columns at 50 ms, which is the
  10-second cadence seen in the log. The 162 recovered rows therefore **are** the 162
  recomputes for `t=10` to `t=1620`, and min, max, median and the change count are the
  probe's own numbers rather than estimates of them.
- `MBP messages consumed`, `columns sampled`, `in-band level samples`, `out-of-band
  levels` and `non-zero levels per column`, none of which print until the end.

The two raw captures are in this session's scratchpad as `scaleref_gc.log` and
`scaleref_nq.log`. They are not durable. Everything from them that mattered is above.

## Related: the bar pipeline stalled ~12 minutes before the engine failed

Measured during the same incident, and it is a detection lead rather than a heatmap
fact. `public.minute_bars` froze at `13:28:00` on all three products. The earliest
Docker Engine failure observable from outside was `13:41:44Z` (502 Bad Gateway; a
`docker exec` at `13:40:04Z` had still succeeded), and the autoheal did not fire until
`13:51:56Z`. After recovery, six samples at 75-second intervals read 0.4, 1.6, 1.9,
1.2, 1.4 and 1.7 minutes behind, with the newest bar advancing one minute per
wall-clock minute. That sawtooth is what a minute-close writer should produce, and it
is a different shape from the pre-wedge reading, where the timestamp sat frozen at
`13:28:00` while the lag grew monotonically past 12 minutes. So the 12-minute figure
is a stall, not a constant write lag.

So bar staleness led the engine's own unreachability by about 12 minutes and the
autoheal's detection by about 24. Whether the pipeline stalled first or both share an
upstream cause in WSL is **not measured**. If it holds, "newest bar older than N
minutes" is a considerably earlier wedge detector than probing the engine.
