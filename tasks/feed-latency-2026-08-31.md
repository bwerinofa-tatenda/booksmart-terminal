# Feed latency: chronic afternoon backlog, path-loss ceiling (2026-08-31)

**STATUS:** DIAGNOSIS COMPLETE, REPORT DELIVERED. No code changed. Every lever below is an
operator decision (product scope, a vendor ticket, a physical A/B, an alert-policy revisit), so
nothing is applied.
**LAST UPDATED:** 2026-09-01, NEXT (1) closed: the vendor ticket is sent.

**DONE**
- All six `diagnose` phases run against the live tape between 13:53Z and 14:19Z. Probes and
  numbers below; every claim carries its command.
- The interim hypotheses that died on measurement are recorded in Ruled out, including one
  ("Fix A regressed") that was refuted between two probes.
- ✅ **NEXT (1) is done: the operator sent the vendor gateway ticket on 2026-09-01, and the
  round-trip question went with it.** The sent text is in `tasks/feed-dark-2026-08-20.md` under
  "The vendor question", rewritten in the operator's own wording. It carries the 46-minute figure
  from this file as the reason the nearest-gateway question is worth an engineer's time.
  **Nothing here is now scheduled**: what returns is an answer, and the hostnames it names go into
  `RITHMIC_GATEWAYS` in `.env.prod` during a deploy window, because that file is read only at
  container CREATE.

**NEXT** (operator decisions, sized in Levers)
1. ~~Send the vendor gateway ticket.~~ **DONE 2026-09-01**, see above.
2. Decide which GC option expirations actually need live quotes (11 roots stream them today).
3. Run one cash open wired instead of Wi-Fi and compare `bridge.feed_age_seconds`.
4. Say whether Telegram delivered CRITICAL feed-age alerts on 08-26/27/28 (peaks 1,440-2,791s
   were far above the 180s threshold). If not, alert delivery has its own defect.

**DECIDED:** none taken on the operator's behalf. **OPEN:** loss localization (Wi-Fi hop vs ISP
vs transit), the NQ event-loop stalls, the 05:00-07:30Z host episode, alert delivery.

---

## Verdict

The delay the operator sees by eye is real, upstream of every BookSmart process, and chronic.
The Rithmic WSS feed arrives over a single TCP flow whose throughput is capped at roughly
8-17 Mbps by packet loss on the 245 ms Johannesburg-to-NYC path. Whenever the feed's offered
volume crosses that ceiling, the excess queues at Rithmic's sender and the entire feed runs
late, uniformly across products and streams, until volume falls back under the ceiling and the
backlog drains. Today that meant ~3-4 s when first measured at 13:53Z, a peak near 81 s around
14:10Z, and full drain by ~14:19Z. Last week was far worse: peak backlog 2,052 s (08-24),
2,791 s (08-26), 1,440 s (08-27), 1,600 s (08-28) during US sessions.

This is the successor of D351 (`tasks/feed-lag-2026-08-21.md`), with the binding constraint
moved. On 08-21 the ceiling was the bridge's single-threaded CPU (98.3% of a core); fixes A
and E removed that, and the network path underneath became the binding ceiling, at a similar
number because both sat near 13 Mbps. The demand side moved too: Fix A removed the ES/NQ
option-quote flood, and GC's own quote-bearing chain has grown into the new dominant load with
gold's rally.

## The measured chain (all 2026-08-31, UTC)

| Time | Probe | Reading | Meaning |
| --- | --- | --- | --- |
| 13:53 | `system_metrics` | `feed.last_tick_age` 0.01-0.2 s all products | Arrival is continuous; this gauge cannot see lateness (it is monotonic-since-last-accept, `nats_feed.py:918`) |
| 13:53 | `docker stats` | NQ container 97.7% CPU; bridge 23.4%; mem 5.2/10.7 GiB | Consumer loop saturated at open; bridge idle; no memory pressure |
| 13:57 | NATS probe, `now - ssboe` | p50 3.4-4.2 s, max 5.9 s, GC=ES=NQ | Delay exists before Python touches the tick |
| 14:03 | Same, per-second timeline | 9 s rising to 14 s within 20 s; bbo/mbp/trade identical each second | Single FIFO upstream; backlog integrating |
| 14:10 | Same | ~81 s, draining ~0.2 s/s | Peak of today's episode |
| 14:10 | `rithmic.status` | `nats_queue_depth` 0, `nats_dropped_ticks` 0, reconnects 0, gateway `rprotocol-nyc` | Bridge's own queue empty: it publishes promptly whatever it reads |
| 14:12 | `/proc/net/tcp6` x3 | Recv-Q 0 on both Rithmic sockets (216.66.0.133:443) | Bridge reads everything the kernel has; bytes arrive late |
| 14:12 | `/proc/net/dev` per-second | RX 8-17 Mbps, wobbling, while >60 s backlog stands | A flow with a large sender backlog pushes as hard as cwnd allows, so this IS the effective ceiling |
| 14:14 | `TcpExt` deltas over 15 s | `TCPOFOQueue` +8,599 (~573/s), `TCPDSACKOldSent` +693 (~46/s), prunes 0, zero-window advs 0 | Out-of-order storm plus retransmitted duplicates: loss-driven recovery cycles, not sender pacing; receive window not implicated |
| 14:16 | NATS probe | p50 7.2-8.1 s | Draining as open volume subsides |
| 14:19 | `system_metrics` | feed_age 16-26 s (status-cadence baseline), NQ `lag_ms` back to 119 | Episode over |

Controls: host clock +0.22 s vs NTP (`w32tm /stripchart`), container clock inside the exec
round-trip window, so no clock artifact. ICMP to the gateway flat 243-246 ms, 0/5 loss, under
load (small sample; consistent with low-rate loss that TCP feels and ping barely samples).

Derived, labeled as such: ~573 OFO segments/s at ~1,400 inbound pkt/s with ~245 ms of segments
queuing behind each gap implies on the order of 1-2 loss events/s, ~0.1% loss. Mechanism: at
245 ms RTT, standard loss-throughput models put a single flow at these loss rates in exactly
the 8-17 Mbps band measured. Cutting RTT ~12x (a ZA gateway) raises that ceiling ~12x at the
same loss.

## Where the volume goes (14:1xZ sample, quieter than the open)

`rithmic.*` on NATS, 12 s window, 6,729 msg/s / 552 KiB/s total at that moment (11,939 msg/s /
980 KiB/s in the sample 10 minutes earlier):

| Stream | Share | Note |
| --- | --- | --- |
| GC options BBO, 11 roots | ~73% by messages | OGV6 monthly alone 30% (782 strikes); week-1 roots OG1U6/G1RU6/G1WU6/G1TU6/G5MQ6 ~35% combined; week-2 roots ~8%. 2,444 distinct strikes seen quoting; discovery log: 7,012 merged, 1,440 subscribed |
| NQ MBP depth | ~10% | Deepest book |
| ES MBP + futures BBO | ~12% | |
| Everything else (all trades, GC depth) | ~5% | Option trades: 4/s. Futures trades: 2-37/s |

GC subscribes quotes by design (client-side greeks, `OPTIONS_PROVIDER=rithmic`). The
AGENTS.md line "monthly OG products only" is stale against this wire measurement and is
corrected there with today's date. ES/NQ UOA taps are clean: every
`subscribe_options_underlying` in today's bridge log carries `update_bits: 2049` and the
bridge logs the override; Fix A holds.

## Ruled out

- **Bridge CPU (D351's cause).** 23.4% of a core during a growing backlog. The 08-21 ceiling
  is gone; do not re-open it.
- **Bridge internal queue / NATS publish path.** Queue depth 0, drops 0, publish errors 0
  while the feed ran 80 s late.
- **Bridge slow to read the socket.** Recv-Q 0 across repeated samples. Also zero receive
  prunes and zero zero-window advertisements during the sample window (111 lifetime, all from
  this morning's separate host episode).
- **Receive window / buffer config.** `tcp_rmem` max 6 MB (≈196 Mbps potential at this RTT);
  no `ReceiveBufferSize`/`SetSocketOption` anywhere in the bridge source.
- **Sender pacing at Rithmic (throttle rather than loss).** A paced clean flow arrives in
  order; 573 OFO/s and 46 duplicate segments/s prove gap-and-retransmit cycles.
- **Clock artifacts** (host NTP +0.22 s slow, WSL bounded by exec round trip).
- **Wi-Fi radio quality.** 92% signal, RSSI -51, PHY 780/866 Mbps. The radio link itself has
  headroom; whether loss originates on the radio *hop* (airtime contention) is OPEN, hence the
  wired A/B.
- **"Fix A regressed."** Believed for about four minutes between the 76%-options.bbo reading
  and the per-root split; the flood is GC's own chain, and the ES/NQ bits are on the wire.
- **The memory wedge (D444).** Plateau 2.6 GB, VM at 5.2/10.7 GiB. Unrelated.
- **Python/WS/frontend as the primary delay.** Ticks are seconds-to-minutes old before NATS.
  Downstream adds milliseconds, except the NQ stalls below.

## Secondary findings

1. **NQ event-loop stalls, worst 57 s.** `event_loop.lag_ms` (a sleep-drift probe) peaked at
   26,962 ms (13:00Z hour) and 56,622 ms (05:00Z hour) on NQ; GC max 2.8 s; ES 3.5 s. The bad
   hours coincide with backlog-drain hours, consistent with catch-up floods swamping the
   heaviest book, but this is its own defect: even with a perfect feed the NQ pipeline
   freezes for tens of seconds during these windows. Deserves its own diagnosis.
2. **A distinct 05:00-07:30Z host episode**: watchdog DB connection failures, a
   `watchdog.dead_man_triggered` at 07:21:59Z (stale 1,542 s), full-stack restart ~07:22Z, ES
   restarted again 08:53Z. Same family as the unexplained 08-27 07:31Z wedge noted in D444.
   Not today's subject.
3. **Monitoring is structurally blind to lateness below 180 s.** `feed.last_tick_age_seconds`
   measures arrival continuity, not freshness: it read 0.01 s while the tape ran 80 s late.
   `bridge.feed_age_seconds` does see it (D351 built it for exactly this) but alerts only at
   180 s CRITICAL, chosen as 2.15x the worst then-known self-recovering spike. Today's 81 s
   episode fired nothing, and the operator diagnosed by eye against a second screen.
4. **Last week should have alerted.** 08-26/27/28 peaks (2,791/1,440/1,600 s) sat hours above
   the threshold. Whether those CRITICALs reached Telegram is the operator's one-word answer;
   if they did not, alert delivery is broken and that is a separate bug to chase.
5. `trade_dropped_presence` on the bridge grew ~29/s during the storm (204,362 lifetime at
   14:10Z). Not sized today; worth a look when the options demand decision is taken.

## Levers, sized

| # | Lever | Expected effect | Cost / owner |
| --- | --- | --- | --- |
| 1 | ✅ **SENT 2026-09-01** by the operator, carrying the round-trip paragraph. A ZA gateway (~20 ms) raises the loss-capped ceiling ~12x; even Ireland (~150 ms) is ~1.6x | Structural fix for the ceiling; also restores failover | Done. What returns is an answer, not a task; the hostnames then go into `RITHMIC_GATEWAYS` during a deploy window, since `env_file` is read only at container create |
| 2 | **Trim GC option quote scope.** All 11 roots stream quotes; the monthly OGV6 alone is 30% of feed volume, week-1 roots ~35%. If analytics need quotes on fewer expirations (the `update_bits` machinery is proven live), demand drops by up to ~⅔ | Fewer/no backlog crossings at current path ceiling | Product decision first (which expirations feed greeks/GEX), then a sized change; effect lands on next GC restart |
| 3 | **Wired-vs-Wi-Fi A/B at one cash open** | If loss is the radio hop, ceiling rises for free; if unchanged, loss is ISP/transit and lever 1 is the only structural path | Zero; operator's desk |
| 4 | **WARNING tier on `bridge.feed_age_seconds`** (for example >30 s sustained 2 cycles) so sub-CRITICAL episodes surface without a second screen | Visibility, not latency | Small code change, but it revisits D351's deliberate 180s calibration, so the threshold choice is the operator's; effect needs image rebuild + recreate |
| 5 | **Diagnose the NQ event-loop stalls** separately | Removes the consumer-side freezes | A task of its own |
| 6 | **Reconnect the bridge to abandon the backlog.** One observation only, see below | Would convert a growing backlog into ~11 minutes of missing tape, which is a trade rather than a fix | Free to test; needs reproducing before it is anything |

## A bridge reconnect CLEARED the backlog rather than adding to it (one observation, 2026-09-01)

The bridge was stopped for about eleven minutes for an unrelated R|Trader Pro test
(`tasks/rtrader-gateway-test-2026-09-01.md`). A live backlog episode was running at the moment of
the stop and still growing: `bridge.feed_age_seconds` 371 s at 13:46:38Z, 415 s at 13:51:00Z, with
`feed.last_tick_age_seconds` at 0.0-0.2 s throughout, which is this file's signature exactly.

**Predicted worse than 415 s on restart, because the backlog does not pause. Measured 23 s.**

🔑 **The mechanism this suggests is that the queue lives on RITHMIC's sender, not on ours.** A new
socket cannot inherit a queue built for a socket that no longer exists, so the reconnect abandons it
and resumes at the live edge. That is consistent with the whole signature here, where ticks arrive
continuously but late: something upstream is metering a queue rather than dropping it. If it holds,
it also says the backlog is not recoverable data we are behind on, but data being paced to us.

⚠️ **One instance, uncontrolled, during an episode that may have been about to drain anyway. It is
a hypothesis, not a lever yet, and nothing should be scheduled on it.** The cheap test is to note
`feed_age_seconds` either side of the next bridge restart that happens for any other reason. Two
more agreeing readings would make lever 6 real; a single disagreement kills it.

Re-measure with: the NATS probe (`now - (ssboe + usecs/1e6)` on `rithmic.trade.>`, script shape
in this file's history), `TcpExt` deltas from `/proc/net/netstat` in the bridge container, and
`select date_trunc('hour', time), max(value) from system_metrics where component='bridge' and
metric_name='feed_age_seconds' ... group by 1`.
