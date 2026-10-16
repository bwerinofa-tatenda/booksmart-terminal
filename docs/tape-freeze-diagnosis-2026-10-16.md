# Tape freeze 2026-10-16: diagnosis

**STATUS:** Diagnosis complete. Root cause is on the Rithmic side. Handed to the operator, nothing to fix in this tree.
**LAST UPDATED:** 2026-10-16 16:20Z
**DONE:** Read-only measurement only. Wire probes `tape_probe2.py` (window 16:01:38-16:02:28Z) and `tape_probe3.py` (16:12:32-16:13:42Z) run inside the booksmart container; log captures of `bridge_0933.txt`, `bridge_1328.txt`, `bridge_1442.txt`, `bridge_tail_now.txt`; SQL frontier reads quoted below. Writes: this file, plus the `!docs/tape-freeze-diagnosis-2026-10-16.md` line in `.gitignore`. No `Dnnn` row: no system behaviour changed.
**NEXT:** Nothing to run. The recovery check, when the tape returns, is under Recovery criteria.
**OPEN:** See Open items, five rows.
**DECIDED:** No restart of any container was attempted. The prior episode's evidence (3 restarts, zero effect, `tasks/book-persistence-plan.md`) rules restarts out as a remedy, and today's two vendor-side socket drops re-confirmed the pattern.

---

## Verdict

**The Rithmic production session went silent at ~09:32-09:33Z and the vendor is now returning only a frozen, slowed replay of ~14:43Z data.** The last healthy heartbeat round-trip measured 329 ms at 09:32:28Z. Every heartbeat after 09:33:28Z went unanswered, and `rithmic.heartbeat_unanswered` kept firing every 60 s through at least 16:3XZ. Tape stopped co-moving on all three products at 09:33:26-27Z with no bridge-side event at that moment.

The platform is not wedged. It is faithfully recording what little arrives: a trickle of complete, well-formed ticks whose event time is stuck about 1 h 30 m in the past and advances at roughly **1 second of market time per 45 seconds of wall time**. Nothing in Python, the bridge, or NATS needs a fix. Per the ruling in `tasks/book-persistence-plan.md` from the identical prior episode: **this is Rithmic-side and it is handed over, not worked around.**

## Timeline of the outage day (UTC)

| Time | Event | Source |
|---|---|---|
| 09:32:28 | Last answered bridge heartbeat (RTT 329 ms). All normal until here. | `bridge_0933.txt` |
| 09:33:26-27 | Tape stops on GC, ES, NQ together. No disconnect or status event at the bridge. | hourly SQL buckets; `bridge_0933.txt` |
| 09:33:28 onward | `rithmic.heartbeat_unanswered` every 60 s (emitted by `services/rithmic-bridge/src/Rithmic/HeartbeatManager.cs:203`), still firing past 16:3X. | `bridge_tail_now.txt` |
| 09:33-13:28 | Total tape silence: hourly buckets 10:00 through 13:28 empty on all three products, zero rows anywhere including retro-bucketed writes. | hourly SQL buckets |
| 13:28:24 | Rithmic's server closes the socket from its side: `websocket_error "The remote party closed the WebSocket connection..."`. Bridge re-logs in (clean `login_response rp_code=0` on `rprotocol-nyc.rithmic.com`), resubscribes everything (3 futures, 25 options roots, 848 option symbols), `subscription_ok` waves. | `bridge_1328.txt` |
| 13:28:32-43 | ~358 trades land in ~11 s, then silence again. | SQL region read |
| 14:42:01-07 | Second remote-side drop (same EOF signature, `connection_lost`). Bridge re-logs in again, resubscribes all symbols. | `bridge_1442.txt` |
| 14:42:07-14:43:23 | Replay burst: ~3,679 trades in the hour-14 bucket; 14:43:05-22 alone carries 510 ESZ6, 373 NQZ6, 15 GCZ6 trades and 3,152 NQZ6 bbo in ~6 s. Then the real stream stops again and only the trickle remains. | SQL buckets and windows |
| 16:01:38 | Wire probe: trickle decodes as complete ticks; `ssboe` stuck at 1792161796-97 = **14:43:16.7-17.5Z**, held for 80+ minutes. Zero frames on `rithmic.status.>` or `rithmic.front_month.>`. | `tape_probe2.py` output |
| 16:12:32-16:13:42 | Wire probe 2: frontier advanced to 14:43:31-32Z; 1,149 frames in 70 s. | `tape_probe3.py` output (this file's addendum) |
| 16:15 | `trades` max(ts) reads **14:43:33.47Z** on all three contracts: the DB frontier tracks the wire frontier at ~14:43:3X. | SQL read |

## The mechanism: stuck event time on the wire

The trickling frames are not garbage. Each one is a complete, valid msgpack tick list, positionally encoded per `src/booksmart/feeds/nats_feed.py` (`_K_TYPE`=0, `_K_SYMBOL`=1, `_K_SSBOE`=3, `_K_USECS`=4, price=5, size=6). Sample decodes from the probes:

- `TRADE ESZ6 ssboe=1792161812.238918 price=7790.25 size=1` at wall 16:12:32Z
- `TRADE NQZ6 ssboe=1792161812.124980 price=29919.0 size=1` at wall 16:12:32Z
- `TRADE GCZ6 ssboe=1792161812.447679 price=4209.8 size=1` at wall 16:12:36Z

`to_timestamp(1792161796)` = 2026-10-16 14:43:16Z; `to_timestamp(1792161812)` = 14:43:32Z (both verified in SQL, not by epoch arithmetic). The prices are plausible for the 14:43Z window on 2026-10-16 and the frame structure is flawless. **The event timestamps themselves are 80 to 130 minutes old and only creep forward.** The vendor session is replaying a frozen tail of data, not passing a live tape.

### Trajectory between the two probes

- 16:01:38Z: frontier `ssboe` 1792161796.7 → 14:43:16.7Z.
- 16:12:32-16:13:42Z (70 s window): frontier range min 1792161811 (14:43:31.000), max 1792161812 (14:43:32.000), event span exactly 1.000 s within the window.
- Wall clock moved 724 s between the probes; event time advanced 15.9 s. **≈ 45 s of wall time per 1 second of market time.** Within the second window the frames arrived in clumps separated by gaps of seconds, so the instantaneous rate is uneven; the two-probe average is the reliable figure.

Frame counts in the 70 s window: `bbo.ESZ6` 378, `bbo.NQZ6` 667, `bbo.GCZ6` 29, `trade.ESZ6` 35, `trade.NQZ6` 37, `trade.GCZ6` 3. The replay also repeats identical frames: the same ESZ6 tick (`ssboe=...238918`, price 7790.25, size 1) was delivered 7 times consecutively, and another (`...457622`) 15 times in a row. Volume is far below any normal pace; every recent hour printed 10k+ trade rows and the replay supplies under 100 per product in tens of minutes.

## Why the dashboard looks frozen while the recorder keeps writing

Three symptoms, all downstream of the same cause, all consistent with the trickle:

1. **FEED-LAGGING alerts age linearly exactly at the replay rate**: 999 s, then 1631 s, then 2244 s between 14:59 and 15:20; the alert clock tracks `now - max(event_ts)`, which advances ~1 s per 45 s.
2. **Specialist live loop held**: `slot HELD ... reason=bridge_feed_stale age≈2249s`. The specialist is correctly refusing to reason on a stale tape.
3. **`bridge.heartbeat_rtt_ms` frozen at 10082** with a "no reply for 19087s" banner: the heartbeat pair has been unanswered since 09:33.

The chart can still draw fresh-looking recent bars because `minute_bars` buckets by wall clock (its max reached 16:05Z while every price it sampled came from the 14:43Z replay window), so the last-hour view renders but the values go flat. Recorded as Open item 3; that behaviour is expected from the bucketing, and the label here is *not measured and it matters* at the level of the chart contract.

The recorder itself is healthy by every counter: `rows_written` rising ~+100/30 s per product, `decode_errors` 0.0, fresh `data_coverage` upserts, and derived tables sitting exactly at the trickle frontier (delta and session CVD max 14:43:22.02, SVI 14:43:15.29, options rows 14:43:23.07).

## Ruled out, with evidence

| Hypothesis | Evidence against |
|---|---|
| NATS wedged or dropping | NATS log pristine since the Oct-14 restart; probe subscriptions deliver; monitor reachable throughout. |
| One product's subscription stalled | All three products trickle on their own subjects; connection counters show +0 pending across probe windows. |
| Subscription scope shrank | Scope is the union of the boot-confirmed symbol and the bridge flag; the flag is observability-only in `src/booksmart/core/active_instrument.py`. Both resubscribes confirmed the same 848 option symbols (`subscription_ok` waves). |
| Prior episode's failure mode (`rp_code=14` refusal) | Today both reconnects logged healthy `subscription_ok rp_code=0` waves. Different failure: a wedged-but-accepting session that replays stale data. |
| BatchWriter flush stalled | Fresh `data_coverage` upserts throughout; flush and coverage logic untouched and running each cycle. |
| Decode failures | `decode_errors` 0.0 fresh; probe decodes every frame cleanly. |
| Slow consumers | NATS `slow_consumers` 0 across all probes. |
| Something to restart | Prior episode: 3 restarts, zero effect (`tasks/book-persistence-plan.md`). Today: two vendor-side socket drops at 13:28 and 14:42 each recovered only a replay burst and then re-froze. |

## Recovery criteria

Confirm recovery by probe, not by log line (the standard from `tasks/book-persistence-plan.md`): wire probe on `rithmic.trade.*.*` non-zero at real pace **and** event `ssboe` within seconds of wall clock; then `bridge.heartbeat_rtt_ms` showing a fresh stamp; then quick SQL glances at `public.trades` max(ts) at wall pace and `public.data_coverage` end_ts advancing. Any one of those alone is not recovery; the ssboe freshness check is the one that distinguishes a replay from a live tape, and it is the only one that failed to pass today.

## Open items

1. **14:42:57 ms-identical rows across three instruments.** Two rows carry event times identical on all three products simultaneously, pointing at a backfill writer not coupled to the coverage path. Suspected non-cause: the outage explains without it. Data-integrity nuance; needs a look after the vendor issue clears.
2. **~4 h 10 m of real tape (09:33-14:42Z) was never captured and the replay did not recover it.** The replays only re-covered the 14:42:07-14:43:23 window. If this vendor session wakes up, ask whether a historical backfill of that window is possible; otherwise the gap is permanent.
3. **`minute_bars` wall-clock bucketing on a stale stream** renders fresh-walled bars with stuck prices. Whether the chart should mark such bars degraded is a product decision, so this returns to the operator rather than being fixed here.
4. **`data_coverage` end_ts lags `trades` max(ts)** (end_ts 14:43:06-13 stamped 15:57-15:58 vs `trades` max 14:43:33.47 read at 16:15). Consequence of a later flush cycle; worth confirming the coverage upsert cadence after recovery, not now.
5. **The replay repeats identical frames** (same event timestamp, price, and size delivered up to 15 times in a row). Today's duplicate rows from this stream are harmless for rates but explain some of the burst counters; worth remembering when reading burst-hour data.

## Provenance

- Probes and captures live in the session scratchpad (`Temp\opencode\`): `tape_probe2.py`, `tape_probe3.py`, `bridge_0933.txt`, `bridge_1328.txt`, `bridge_1442.txt`, `bridge_tail_now.txt`. They are throwaways, not tracked files; the numbers they produced are quoted in this report so the report stands alone.
- SQL reads: `public.trades` max(ts) per instrument; `public.data_coverage` rows ordered by `updated_at`; hourly bucket counts on `public.trades`. Probes ran as `python /tmp/tape_probe3.py` inside the booksmart container against `nats://nats:4222`, subscribing `rithmic.trade.*.{CME,COMEX}` and `rithmic.bbo.*.{CME,COMEX}`, and decoding with the positional constants of `src/booksmart/feeds/nats_feed.py`.
- Read none of `.env.prod`; no container, config, or database writes attempted.
- Cross-references: `tasks/book-persistence-plan.md` (prior identical episode, restart evidence, wire-probe standard), `docs/tape-persistence-outage-2026-08-19.md` (the caution that shared-writer tables co-stopping is not, by itself, proof of a feed stop: in 2026-08-19 six links died in sequence; today only the feed link did).
