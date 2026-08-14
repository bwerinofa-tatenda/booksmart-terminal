# scale_ref RTH-open run, 2026-08-14: raw series and recovery record

**The finding lives in `docs/heatmap-feasibility.md` §67.** This file is the raw data
behind it plus the record of how the run died, kept separate because §67 should not
carry 162 rows per product. Nothing here is analysis; where the two touch, §67 wins.

An earlier revision of this file did carry analysis, including the claim that
`scale_ref` "is not stationary on either product". That overstated it and is withdrawn.
§67's reading is the correct one: §60's 5.8x does not reproduce at the open.

## What ran

Two containers launched 2026-08-14 11:41:47Z under the operator ruling at
`tasks/operator-rulings.md`, re-run `scale_ref` across the RTH open:

```
scaleref_gc   sh -c sleep 6194; python /probe/probe_scale_ref.py GCZ6 COMEX 1800
scaleref_nq   sh -c sleep 6194; python /probe/probe_scale_ref.py NQU6 CME   1800
```

`sleep 6194` put the sampling window at 13:25:01Z to 13:55:01Z, so `t=0` is 13:25:01Z
and the 13:30Z open is `t≈299`. Both ran PASSIVE, no snapshot, book rebuilt from
increments, 1024-row band at 50 ms per column, recompute every 200 columns.

## How it died

Docker wedge #31. The autoheal recovers with `wsl --shutdown`, which stops every
container; both of these carry `HostConfig.RestartPolicy.Name=no`, so they did not come
back. `FinishedAt=2026-08-14T13:52:43Z`, `ExitCode=255`, **2 minutes 18 seconds before
the window would have closed.**

`probe_scale_ref.py` writes to stdout only and prints its summary block after the
sampling loop, so the kill destroyed the aggregates while leaving the inputs in the
container log. The series below was recovered with `docker logs` against the exited
containers before anything pruned them.

Recovered: 162 recomputes per product, `t=10` to `t=1620`. Lost: the final 180 s, and
the end-of-run counters (`MBP messages consumed`, `columns sampled`, in-band and
out-of-band totals), none of which print until the end.

## Aggregates

| | n | min | median | max | max ratio | recomputes that changed it |
|---|---:|---:|---:|---:|---:|---:|
| GCZ6.COMEX | 162 | 21 | 27 | 41 | 1.95x | 30 of 161 |
| NQU6.CME | 162 | 14 | 22 | 30 | 2.14x | 54 of 161 |

These are the probe's own numbers, not estimates. `probe_scale_ref.py:254-258` appends
to `series` and prints inside the same `if columns % RECOMPUTE_EVERY == 0` block, so
every recompute prints and every printed row is a recompute.

## Series, as change-point runs

`tStart-tEnd:value`, seconds from 13:25:01Z.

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

## Two changes this run argues for, neither made

Both are held under the register's standing "hold off on implementation" ruling, and
the operator confirmed on 2026-08-14 that the hold still covers them.

- **`probe_scale_ref.py` needs an `--output` path** that flushes the series as it
  samples. A run that prints its result only at the end loses everything to any kill,
  and this one nearly did.
- **The probe containers need a restart policy.** With `restart=no`, any run longer
  than the gap between wedges is a coin flip. Wedges #28 to #31 were 9.5 h, 5.6 h and
  2.5 h apart, so a 30-minute probe is not safe by much.
