# Volume profile snapshot volume shortfall: diagnosis

## STATUS

- **STATUS:** complete (opus-diagnoser, Opus 5.5 at high, read-only). A diagnosis, not a fix.
- **LAST UPDATED:** 2026-10-05T11:50:18Z
- **TOOLS:** Bash and PowerShell both returned output throughout. Database reads ran from PowerShell
  between 11:38Z and 11:49Z, before the 13:25Z quiet window.
- **REVISION:** `9c13b09e30536ce64f17616ab7c37195126f3bc8`. Every `file:line` below is against it;
  resolve one with `git show 9c13b09e:<path>`. `main` moved to `60bb469b` while this ran (another
  session's commits), so don't read the citations off the working copy.
- **DONE:** record search; probe; premise check; five hypotheses ranked and tested; control;
  attribution per product; items 2, 3 and 4 answered; live measurement taken.
- **NEXT:** none for this agent. The operator's reading after 21:00Z today is OPEN 1.
- **OPEN:** seven items, listed under "Open" at the end. No scratchpad harness was created.

## Symptom

`volume_profile_snapshots.total_volume` is below `sum(minute_bars.volume)` for the same CME-day
window (prior 21:00Z to that date's 21:00Z) on 10 sessions, 2026-09-21 to 2026-10-02. Source:
`tasks/vp-response-measure-facts-2026-10-05.md`, Q5, Q7 caveats 1, 2 and 9, and its OPEN item 1.

## The cause, in one paragraph

**The stored profile is short because the in-memory histogram never received some trades, and
there are two ways that happens.** (1) **Feed queue overflow** (measured): the product's
`NatsFeed` queue holds 50,000 events, and when it is full a new non-BBO event evicts the oldest
queued event of any type, trades included (`src/booksmart/feeds/nats_feed.py:336`, `:1192-1237`).
An evicted trade never reaches `volume_profile.on_trade`. (2) **Bridge feed lag or outage**
(measured): when the bridge delivers the tape late, or not at all, the trades for the end of the
window haven't arrived when the 21:00Z reset stores the row. In both cases `minute_bars` is whole,
because its rows are `source='history'` and are healed afterwards, and `public.trades` is whole,
because `CaptureRecorder` has its own NATS subscription and isn't behind the feed queue
(`src/booksmart/recorder/capture.py:251-272`, `:408`). Nothing puts the missing volume back into
the histogram except a process start, which replays the stored tape, or the reset, which clears it.

A restart does not cause the shortfall. It repairs it up to the moment of the restart.

## Phase 0: the record

Grep over `tasks/` and `docs/` for `volume_profile_snapshots`, `total_volume` and
`queue_overflow_drops`.

- **`tasks/vp-acceptance-replay/nq-parity-diagnosis.md` (2026-09-28) already diagnosed mechanism 1
  with evidence**, for the parity window 09-01 to 09-26: overflow evicts trades, the recorder stays
  complete, the profile heals only at a process start or the reset; NQ overflowed in 41.0% of live
  minutes against GC 5.7% and ES 11.5%. This report checks that claim against the 10 sessions here
  and doesn't re-derive it. Its section 6 left open GC's 09-24 end-of-day volume deficit, which came
  with zero overflow drops; that is mechanism 2 below.
- D146 (the eviction policy), D167 (the by-type split of evictions is log-only), D594, D626
  (`tasks/vp-overflow-exclusion-brief-2026-10-05.md`).
- D622 (`tasks/queue-overflow-fix-2026-10-04.md`): the batch consumer, deployed
  2026-10-04T09:47Z. Its own OPEN 1 says it may not stop the overflow alone.
- `tasks/feed-age-gate-2026-09-26.md` P45 (feed ages up to 9,560 s on 09-24) and
  `tasks/feed-lag-2026-09-22.md`.
- The market-dynamics ledger entry 3.23 (a restart clears the histogram) is a prior claim that
  joined the ranking as H3. It is no longer true of the running code.

## Phase 1: the probe

`public.delta_metrics` carries a `1h` window row at each hour end with `buy_volume` and
`sell_volume`. The delta tracker is fed in the consumer loop on the line before the profile
(`src/booksmart/main.py:6699` then `:6700`), so that row is a per-hour record of the volume the
consumer saw, which is the volume the profile received.

**Prediction stated before the run:** if the profile is short because the consumer never saw the
trades, the hourly consumer-seen volume summed over the session equals the stored `total_volume`,
and the hours where it falls below the bars are the hours of the loss.

```
select date_trunc('hour', timestamp - interval '1 second') h, buy_volume + sell_volume seen
from public.delta_metrics
where instrument = 'NQZ6' and timeframe = '1h'
  and timestamp > '2026-10-01 21:00+00' and timestamp <= '2026-10-02 21:00+00'
  and extract(minute from timestamp) = 0 order by 1;
```

run through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart
-d booksmart -A -t -c "..."`, beside the hourly `sum(volume)` of `public.minute_bars`.

| Product, session | Consumer-seen sum | Stored `total_volume` | Verdict |
|---|---|---|---|
| NQZ6 2026-10-02 | about 300,500 | 299,939 | match, within 0.2% |
| GCZ6 2026-10-02 | about 138,348 | 138,283 | match, within 0.05% |

Confirmed. The probe also returned one refutation of my own first guess: I predicted that
`public.trades` `source='live'` would sum to the snapshot total. It sums to the bar volume instead
(ratio 1.000 in the overflow hours), which is what showed the recorder is on a separate path.

## Phase 2: the premise

- `docker image inspect booksmart-booksmart` gives Created 2026-10-05T00:46:58Z, but **the three
  product containers were created 2026-10-05T06:06:57Z and started 06:07:15Z**, restart count 0.
  `timescaledb` and `nats` started 2026-10-04T05:29:18Z.
- The reset runs at 21:00Z under daylight time (`src/booksmart/main.py:4758`,
  `expected_hour = 21 if is_dst else 22`; cron at both hours, `:4806-4807`). All 30 rows were
  created between 21:00:00Z and 21:00:07Z.
- Process starts are read from changes in the `seed`/`replay_rows` gauge in `system_metrics`,
  cross-checked against `seed.trade_stats` lines in the persisted logs under
  `D:\booksmart-data\logs\`, `\es\logs\` and `\nq\logs\`. Not from `docker logs`.

## The measurements

### Ratio and shortfall per session (snapshot over bars; shortfall in contracts)

| Session | ESZ6 | GCZ6 | NQZ6 |
|---|---|---|---|
| 09-21 | 0.998 (2,773) | 0.998 (188) | 0.991 (4,709) |
| 09-22 | 0.969 (39,018) | 0.987 (2,107) | 0.815 (91,488) |
| 09-23 | 0.997 (4,506) | 0.998 (279) | 0.944 (29,338) |
| 09-24 | 0.797 (340,724) | 0.926 (10,403) | 0.776 (146,781) |
| 09-25 | 0.997 (5,332) | 0.999 (147) | 0.991 (4,926) |
| 09-28 | 0.999 (1,594) | 0.997 (536) | 0.918 (54,158) |
| 09-29 | 0.888 (171,231) | 0.994 (839) | 0.791 (119,436) |
| 09-30 | 0.997 (5,750) | 0.991 (1,244) | 0.849 (89,930) |
| 10-01 | 0.980 (42,703) | 1.000 (18) | 0.714 (225,066) |
| 10-02 | 0.908 (161,694) | 0.889 (17,324) | 0.524 (272,263) |
| **Total** | **775,325** | **33,085** | **1,038,095** |

### Process starts in the window

09-20 23:27 (ES, NQ); 09-22 11:38 and 11:43 (all three) and 20:22 (GC only); 09-23 08:25 and 09:49
(all); 09-25 16:37 (all); 09-28 07:06, 07:52 and 08:54 (all; GC also 07:09); 09-30 07:50 (all; ES
also 07:59); 10-05 00:48 and 06:08 (all). **None on 09-24, 09-29, 10-01 or 10-02**, which are the
four worst sessions. Every in-session start logged a nonzero `vp_trades` (ES 09-25 16:37
`vp_trades=831742`, NQ `375385`), and no `seed.timeout` appears in the logs.

### Mechanism 1, queue overflow: 2026-10-02 by hour

| Hour (UTC) | NQ lost | NQ share seen | NQ overflow drops | GC lost | GC overflow drops |
|---|---|---|---|---|---|
| 12 | 23,449 | 0.269 | 1.30M | 5,748 | 340k |
| 13 | 95,903 | 0.066 | 4.58M | 3,207 | 323k |
| 14 | 79,003 | 0.110 | 4.21M | 3,629 | 349k |
| 15 | 69,107 | 0.219 | 3.30M | 2,942 | 248k |

Queue depth was pinned at 50,000 in every one of those hours on both products. The direct count,
from `large_trade.pipeline_observability` log lines between 11:59Z and 16:00Z:
`dropped_from_queue_by_type.trade` went from 293,573 to 527,598 on NQ (**234,025 trade prints
evicted**, volume lost 267,421) and from 989 to 14,330 on GC (**13,341 prints**, volume lost
15,497). `public.trades` live volume over the same hours equals the bar volume.

### Mechanism 2, bridge feed lag: 2026-09-24

No process start and, on GC, zero overflow drops. The ES log shows "FEED LAGGING" from 17:14Z
(151 s) rising to 4,711 s by 19:10Z. `bridge.feed_age_seconds` runs from 990 at 17:30Z to 10,236
at 21:00Z on ES and GC, with bridge heartbeat round trips of 6 to 26 s. Consumer-seen volume stops
at exchange time about 18:22Z on both: there are no `delta_metrics` rows from 18:30Z to about
20:17Z (GC) and 20:30Z (ES). The feed `connected` gauge is 0 at 20:15 to 20:30Z on ES, and NQ logs
`book.reseed_timeout` at 20:30:49Z. ES flagged hours: 15h 6,001; 18h 161,348 (seen up to 18:22Z, so
about 107,600 lost); 19h 185,671; 20h 32,324. **The 21:00Z reset stored a profile missing roughly
the last 2.6 hours of tape.**

The same mechanism, smaller: 10-02 hour 07 (bridge `connected`=0, feed age 1,796 s; NQ 4,094, GC
1,742, ES 10,443); 09-22 hour 19 (ES 23,725, NQ 6,792, overflow about zero; the NQ log shows bridge
round trips of 15 to 18 s and "Feed running 77s late" at 19:39Z); 09-29 hours 19 to 20, where feed
age reached 3,223 to 3,231 s **and** the queue overflowed in the same hours.

Every hour flagged on any product (bars minus seen above the larger of 100 contracts and 3%) has
overflow drops, a high feed age or bridge disconnect, or sits in a restart hour.

### How much of the shortfall each cause explains

On a restart day only the hours after the last process start count, because the reseed repaired
what came before.

| Cause | NQZ6 (1,038,095) | ESZ6 (775,325) | GCZ6 (33,085) |
|---|---|---|---|
| Queue overflow | about 881,900 (85.0%) | about 200,000 (25.8%) | 16,611 (50.2%) |
| 09-24 feed lag | about 95,100 (9.2%) | about 330,600 (42.6%) | 10,403 (31.4%) |
| 09-29 late day: lag with overflow | 34,508 (3.3%) | 165,890 (21.4%) | 433 (1.3%) |
| 09-22 hour 19, lag | 6,792 (0.65%) | 23,725 (3.1%) | none |
| 10-02 hour 07, bridge outage | 4,089 (0.4%) | 10,443 (1.3%) | 1,739 (5.3%) |
| 09-22 restart-day residual | none | none | 2,107 (6.4%) |
| Unattributed remainder | about 1.5% | about 5.8% | about 5.5% |

Labels: the overflow and 09-24 rows are **measured**. The 09-29 row is **measured** as a total and
not separable between its two causes. The ES 09-22 hour 19 attribution is **observed** (the lag
alerts are NQ's; the ES log for that hour has rotated away). ES overflow is 09-22 hour 14 (8,184),
10-01 hours 13 to 14 (41,812) and 10-02 hours 13 to 15 (150,002). GC overflow is 10-02 (15,497)
and 09-30 (1,114). The remainder is the clean-day baseline of 0.1% to 0.3% per session, partly the
22:00Z reopen hour. NQ's per-session explained share is 96% to 99.9%.

## Hypotheses, ranked before testing, and what happened to each

| # | Hypothesis | Would be refuted by | Verdict |
|---|---|---|---|
| H1 | Queue overflow evicts trades before the profile sees them | Loss hours without overflow drops; trade evictions of zero in the by-type log | **Confirmed, measured.** Main cause for NQ, half of GC, a quarter of ES |
| H2 | Trades lost or late another way (bridge lag or outage), with bars healed from history | Feed age normal in the loss hours | **Confirmed, measured**, for 09-24 on all three, 09-29 late day, 09-22 hour 19, 10-02 hour 07 |
| H3 | A restart clears the histogram and it refills from zero (ledger 3.23) | A reseed that replays the session; worst sessions with no restart | **Ruled out.** `ReplaySeeder._seed_trade_indicators` replays `public.trades` from the 22:00Z open through `volume_profile.on_trade` (`src/booksmart/backfill/seeder.py:264-346`, the call at `:322`); every start logged nonzero `vp_trades`; the four worst sessions had no start |
| H4 | The 21:00Z window is the wrong window | A reset at another hour; hourly sums that don't reconcile | **Ruled out.** `main.py:4758`; rows created at 21:00:0xZ; the market is shut 21:00 to 22:00Z; hourly sums reconcile to 0.2% |
| H5 | A roll or a rebin (`set_bin_size`) cleared the bins mid-session | A roll date inside the window; a consumer-seen sum above the stored total | **Ruled out by mechanism and fit.** No roll falls inside the window (09-21 to 10-02); `set_bin_size` is reachable only for a borrowed grid (`src/booksmart/indicators/volume_profile/tracker.py:202-222`); the consumer-seen sums equal the stored totals, which leaves no room for a clear. The rebin log line was not grepped (OPEN 7) |

A restart leaves one small trace: what the stored tape itself lacked at the moment of the reseed.
GC 09-22 is the example. Its 20:22Z start replayed 130,984 rows and the row is still short 2,107.

## The control

Does healthy gold also have the cause?

- **GC 2026-10-01: zero overflow drops, ratio 1.000.** The cause is absent and so is the symptom.
- **Dose-response on GC's light days:** 09-22 (155k drops), 09-29 (68k) and 09-30 (69k) lost
  little, against 1.27M drops and 15,497 contracts on 10-02.
- **GC 2026-10-02 (0.889) has the same cause as NQ**: 13,341 trade prints evicted in hours 12 to
  15, plus the hour-07 bridge outage (1,739).
- **GC 2026-09-24 (0.926) has a different cause**: feed lag with zero overflow drops.
- **A restart repairs, which is the control on H3.** NQ lost 123,538 contracts in hours 13 to 15 on
  09-25, before the 16:37Z start, and the stored row is short only 4,926 (0.991). ES likewise:
  8,510 lost, row at 0.997.

## Item 2: is it still happening?

Not measured yet on a cash session, and only half the cause is addressed.

- The running build holds D622's batch consumer (`stream_batched`: 256 events or 10 ms per loop
  turn), deployed 2026-10-04T09:47Z and kept through the 00:47Z and 06:07Z recreates. It acts on
  overflow only.
- **Nothing in the image changes mechanism 2.** A bridge lag or outage shorts the row exactly as
  before.
- Since the 06:08Z start (read at 11:48Z): `queue_overflow_drops` 0 on all three; peak queue depth
  NQ 12,793, GC 5,262, ES 2,712; peak bridge feed age 249 to 264 s; bridge `connected` never 0.
  That is the overnight session, where overflow didn't happen before D622 either, so it decides
  nothing.
- **The reading that decides it**, after 21:00Z today, per product: the ratio of today's row to
  the bars, beside the increase in `queue_overflow_drops` between 13:30Z and 20:00Z and the peak
  `feed_age_seconds`. Overflow is fixed if drops stay 0 **and** the ratio is at or above 0.99 on a
  day with an ordinary cash open. A ratio below 0.99 with zero drops and a feed age in the
  hundreds or thousands of seconds is mechanism 2, not a failure of D622. Today's row covers both
  restarts, so its base is the tape as stored at 06:08Z plus live trades after.

## Item 3: is the live profile short in the same way?

**Yes, by mechanism.** `get_state` (`tracker.py:331-391`) and `snapshot` (`:393-414`) read the same
`self._bins` through the same `_price_buckets` (`:295-317`). From the first evicted trade until the
next process start or the reset, the POC, value area and high-volume nodes that R6 and R8, the
key-level magnets in `signals/construction.py` and the terminal's `VOLUME_PROFILE` frame read were
computed from the short histogram. On 10-02 that was NQ from about 12:00Z to 21:00Z, carrying 6.6%
to 27% of each cash-open hour's volume. In a lag event the live profile is also stale by the lag:
on 09-24 it stopped at exchange time 18:22Z and was read for another 2.6 hours.

**The bounded measurement, on a healthy morning** (frames from `D:\booksmart-data\{,es\,nq\}
ws_replay_state.json`, read at 11:48Z; the frame has no total field, so the bucket sum is the live
total):

| Product | Frame time | Live bucket sum | `public.trades` live, 21:00Z to frame | Bars to 11:47Z | Live over bars |
|---|---|---|---|---|---|
| GCZ6 | 11:47:42Z | 54,330 | 54,331 | 54,519 | 0.9965 |
| ESZ6 | 11:48:09Z | 183,255 | 183,255 | 183,429 | 0.9991 |
| NQZ6 | 11:47:56Z | 105,450 | 105,450 | 105,757 | 0.9971 |

Prediction was a ratio at or above 0.99 on all three, since both restarts reseeded and nothing
overflowed. It held, and the live profile equals the stored tape to the contract. So with no
overflow and no lag the live profile is complete, and the 0.1% to 0.4% gap to the bars is the
baseline, not a loss. The live profile during an overflow was not measured directly, because none
has occurred on this process; the stored 10-02 row is that measurement taken at 21:00Z.

## Item 4: telling a complete row from a short one, from the database alone

`volume_profile_snapshots` carries no column that marks completeness. Bucket sums equal
`total_volume` on every row, the short ones included. Three joins do the work:

1. **Detects it:** `total_volume / sum(minute_bars.volume)` over prior 21:00Z to 21:00Z. A clean
   row is at or above 0.99.
2. **Explains it:** in `system_metrics`, the increase in `component='feed'`,
   `metric_name='queue_overflow_drops'` during the session after the last process start (a start is
   a change in `component='seed'`, `metric_name='replay_rows'`), and `component='bridge'`,
   `metric_name='feed_age_seconds'` above about 180 s or `metric_name='connected'` at 0. The
   `instrument` column there is the product id (GC, ES, NQ), not the contract. Drops are counted
   over all event types, so they show overflow happened, not how many trades it took.
3. **Places it by hour:** `delta_metrics`, `timeframe='1h'`, the row at each hour end, against
   hourly bars.

**Don't use `public.trades` as the denominator.** On 09-24 its live rows are doubled (OPEN 2).

## What could not be run

- Today's row doesn't exist until 21:00Z. After the reset, one product at a time:

  ```
  select s.instrument, s.total_volume,
         (select sum(volume) from public.minute_bars b where b.instrument = s.instrument
            and b.timestamp >= '2026-10-04 21:00+00' and b.timestamp < '2026-10-05 21:00+00') bars
  from public.volume_profile_snapshots s
  where s.date = '2026-10-05' and s.instrument = 'NQZ6';

  select instrument,
         max(value) filter (where metric_name = 'queue_overflow_drops') drops,
         max(value) filter (where metric_name = 'feed_age_seconds') feed_age_max
  from public.system_metrics
  where time >= '2026-10-05 13:30+00' and time < '2026-10-05 21:00+00'
    and component in ('feed', 'bridge')
    and metric_name in ('queue_overflow_drops', 'feed_age_seconds') group by 1;
  ```

  Bars are healed from history, so read the ratio again the next morning before trusting a value
  above 1.
- No heavier read was needed, and none was run inside the 13:25Z to 20:00Z window.

## The smallest change that would test the diagnosis

No product change is needed to test it. The diagnosis predicts, for any session: stored
`total_volume` equals the sum of the hourly consumer-seen volume in `delta_metrics` since the last
process start, plus whatever the reseed replayed. Run the Phase 1 probe on tonight's row. If the
row is short and the hourly sums don't account for it, this diagnosis is wrong.

To test the mechanism directly, somebody else would add one counter of volume passed to
`volume_profile.on_trade` since the last reset, published beside `queue_overflow_drops`. Compared
with the bar volume at 21:00Z, it reads the loss without a log.

## Open

1. **Today's reading after 21:00Z**, by the commands above. It decides whether D622 stopped the
   overflow. It can't clear mechanism 2.
2. **Doubled `public.trades` live rows on 2026-09-24**, exchange time about 19:28Z to 21:00Z, on
   ESZ6 and GCZ6: live volume is exactly twice the bars (the 19:30Z bin is 35,804 against 17,902).
   Cause not established, NQ not checked. Outside this symptom, but it makes the trades table an
   unsafe denominator that day, and a reseed over that span would have double-counted.
3. **ES 09-22 hour 19** (23,725) is attributed to lag on NQ's alerts only. The ES log for that hour
   has rotated away.
4. **Why the bridge lagged** on 09-24 and 09-29 is upstream of the product and not diagnosed here.
5. **The by-type split of evictions is only in the logs**, which keep about 10 days. For an older
   session the trade evictions can't be counted, only inferred from the hourly gap.
6. **09-29 hours 19 to 21:** lag and overflow happened together and their shares aren't separable.
7. **The `VolumeProfile rebin` log line was not grepped.** H5 is ruled out by mechanism and by the
   hourly reconciliation, not by that search.
