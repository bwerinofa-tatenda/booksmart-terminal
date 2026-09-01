# Gateway test on the Rithmic desktop client, 2026-09-01

## STATUS

- ✅ **STATUS: DONE. The bridge is back up and the test is answered. Nothing here is outstanding.**
  `docker stop booksmart-rithmic-bridge-1` ran at **2026-09-01T13:51:34Z** (exit 143, a clean
  SIGTERM) and `docker start` at **14:02:37Z**, so the window was about eleven minutes. The other
  seven containers were up and untouched throughout.
- **LAST UPDATED:** 2026-09-01, after the probe refuted the hypothesis the test raised.
- **WHY:** Rithmic will not serve two concurrent sessions on one user id, so the operator cannot
  log in to R|Trader Pro while the bridge holds the session. The vendor asked, in reply to the
  gateway ticket, whether we can log in to other gateways through R|Trader Pro and see market
  data, naming Cape Town. The full exchange is in `tasks/feed-dark-2026-08-20.md` under
  "The vendor question".
- **NEXT:** nothing. See "What the test found" below; the follow-up lives in
  `tasks/feed-dark-2026-08-20.md` under "The system-name hypothesis" and in D489.
- **DECIDED:** stop the BRIDGE ONLY, not Docker. Python opens no Rithmic connection, so the C#
  sidecar is the only container holding a session, and stopping one container leaves the database,
  NATS and the three product processes running. **`docker start` reuses the container rather than
  recreating it, so this cannot detonate a staged `.env.prod` change**; that only fires on a
  create. Nothing is staged in any case, the file having last been written 2026-08-20.
- **DECIDED:** the autoheal task is NOT disabled, and does not need to be.
  `scripts/docker_autoheal.ps1` triggers on a wedged ENGINE rather than on missing containers,
  and its `Test-DesktopRunning` branch writes `skipped - treating as deliberately stopped` when
  Docker Desktop is down. One stopped container leaves `docker ps` healthy, so every five-minute
  tick exits 0 having done nothing.
- **OPEN:** nothing from this test. Cape Town DOES serve the account, and the system name is not
  the discriminator. Why ZA drops a successful login, and why SG refuses `subscribe_market_data`
  alone, are still open and are the sent email's subject.

## What the test found

The operator logged in through Cape Town and the client title bar read **`Rithmic Paper
Trading-Cape Town`**, where the bridge sends the bare `Rithmic Paper Trading` to every gateway.
That looked like the whole answer, and it predicted both of our failures.

🔑 **It is wrong, and one probe settled it.** `scripts/probe_gateway_systems.py` asks each gateway
`RequestRithmicSystemInfo`, which R|Protocol answers before login and so needs no credential. All
four gateways return `rp_code` 0 and all four advertise the identical bare name we already send:
NYC 26 systems, ZA and SG an identical 19, Ireland 17, no `-Cape Town` variant anywhere. The title
bar is a display label built from the system plus the gateway location.

**The control ran in both directions.** NYC's list came back matching the bridge's own
`rithmic.system_info` log line at 14:02:40Z, so the probe reproduces a known-good answer; and the
alleged cause is present in the healthy case too, since NYC serves that name and works. Full record
in `tasks/feed-dark-2026-08-20.md` and D489.

## What this costs while it is down

Live RTH tape, from 13:51:34Z until the restart. The cash session opened at 13:30Z. Telegram will
raise feed-age CRITICALs within minutes; they are real alerts about a deliberate outage and are
not evidence about anything.

⚠️ **The gap will not backfill cleanly.** `public.trades` already carries permanent RTH holes, and
`backfill_vp` writes synthetic rows rather than live ones, so a hole here stays a hole in the live
tape. Keep the window short.

## Baseline, captured 13:46 to 13:51Z, immediately before the stop

🔑 **A LIVE BACKLOG EPISODE WAS RUNNING AT THE MOMENT OF THE STOP, and that is evidence rather
than noise.** It is the chronic path-loss backlog of `tasks/feed-latency-2026-08-31.md`, except
in the morning rather than the afternoon, and it was still GROWING when the bridge went down.

| metric | GC | ES | NQ | reading |
| --- | --- | --- | --- | --- |
| `bridge.feed_age_seconds` at 13:46:38Z | 371.4 | 370.9 | 373.5 | six minutes behind |
| `bridge.feed_age_seconds` at 13:51:00Z | 415.5 | 415.7 | 411.5 | seven minutes behind, climbing |
| `feed.last_tick_age_seconds` throughout | 0.0-0.2 | 0.0-0.2 | 0.0-0.2 | ticks arriving continuously |
| `db.tape_live_age_seconds` at 13:51Z | 411.6 | 413.5 | 404.2 | tracks the feed, so the recorder is fine |

⚠️ **The two age metrics disagreeing by 400 seconds is the signature, not a fault.**
`last_tick_age` reads about zero throughout, because ticks keep arriving; what is wrong is that
they are seven minutes old when they arrive. A health check reading `last_tick_age` alone sees a
perfectly healthy feed during this.

**So the test has an unusually good control available.** If R|Trader Pro on Cape Town shows
real-time quotes while New York was running seven minutes late minutes earlier, that is a measured
A/B rather than an argument, and it is worth the vendor's attention. Note the wall-clock time of
the R|Trader Pro observation so the two can be lined up.

`bridge.trade_count` is a global counter and reads identically across the three products
(1,699,705 at 13:46:38Z rising to 1,720,931 at 13:51:09Z). Do not read it as per-product.

## What to capture during the test

1. **The gateway list exactly as R|Trader Pro names it.** Learning that "Cape Town" is
   `rprotocol-za.rithmic.com` is half of what the original ticket asked for.
2. **Whether quotes TICK on Cape Town**, not merely whether a symbol resolves. That is the
   distinction the vendor's `rp_code 14` question turns on.
3. **Whether the login HOLDS.** Our own ZA failure was the socket closing without a close
   handshake after a successful login, three times. If R|Trader Pro stays connected, the problem
   is specific to the R|Protocol WebSocket path and that is worth telling them.
4. The wall-clock time of each observation, for the A/B above.

## After the restart: the prediction was wrong, in the useful direction

The prediction written here before the stop was that `bridge.feed_age_seconds` would come back
**worse** than the 415 s it was carrying, because the backlog does not pause while the bridge is
down. **It came back at 23 s.** The eleven-minute outage did not add to the backlog; it cleared it.

🔑 **The mechanism this suggests is that the backlog is queued on RITHMIC's sender, not on ours.** A
new socket cannot be handed a queue built for a socket that no longer exists, so the reconnect
abandons it and resumes at the live edge. That fits the signature in
`tasks/feed-latency-2026-08-31.md`: `last_tick_age` reads about zero throughout while
`feed_age_seconds` climbs, which is ticks arriving continuously but late, meaning something upstream
is metering a queue rather than dropping it.

⚠️ **One instance is not a mechanism, and this must not become an operational habit on the strength
of it.** It is one observation, uncontrolled, taken during a live backlog episode that might have
been about to drain anyway. What it is worth is a hypothesis with a cheap test: if a scheduled
bridge reconnect reliably resets a growing backlog, that is a mitigation lever for the chronic
afternoon lateness that costs eleven minutes rather than a gateway migration. Recorded in
`tasks/feed-latency-2026-08-31.md`, which is its home; it is a fact about our transport rather than
about the tape, so it is NOT a market-dynamics entry. Do not schedule anything on it until it has
been reproduced.
