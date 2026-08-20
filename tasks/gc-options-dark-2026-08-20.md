# GC options dark since 13:26Z - diagnosis

**STATUS:** ROOT CAUSE FOUND, FIX NOT APPLIED (bin 2: the candidate fix is an
`.env.prod` write, which is a STOP condition). Raised on the operator report
"specialists are dark again, what's causing it now?"

**LAST UPDATED:** 2026-08-20 17:40Z

**DONE:** diagnosis only, no code or config touched. Nothing committed but this
file.

**NEXT:** operator decision on the gateway. See "The fix, unapplied" below.

**OPEN:** whether `rprotocol-nyc` is the wrong head or whether the drops are
vendor-side on every head. Not established, and it is the one thing that
decides between the two candidate fixes.

---

## The report was half right, and the half that is wrong matters

**The specialist pipeline is not dark.** Measured at 17:30Z, every stage is
writing on all three products, all fresh to `17:00:00Z`:

| stage | ES | GC | NQ |
|---|---|---|---|
| `staging_specialist_findings` | 17:00:00.148Z | 17:00:00.137Z | 17:00:00.175Z |
| `staging_fusion_panels` | 17:00:00.189Z | 17:00:00.177Z | 17:00:00.215Z |
| `staging_mech_directives` | 17:00:00.200Z | 17:00:00.199Z | 17:00:00.226Z |
| `staging_market_briefs` | 17:00:00.195Z | 17:00:00.192Z | 17:00:00.222Z |

The live loop logs `Specialist live loop: NO_SIGNAL` every ten minutes on all
three, and GC emitted 2 signals today.

**What is actually dark is one specialist on one product: GC options**, and the
hedging-pressure input behind it. `options_snapshots` for GC last fetched
**13:26:47Z, provider `nats`**, 4.21 hours stale at time of writing. ES is 0.55h
and NQ 1.72h, both `cboe`, both healthy.

## The confound that makes the day look worse than it is

Whole-day GC numbers are dominated by the feed outage that ended at 12:26Z
(`tasks/feed-dark-2026-08-20.md`). Read by day, GC options degradation is 87.5%
today against 7.1% on 08-18, which reads as a collapse. Read by hour it is a
different event entirely, and **the failure classes change at the boundary**:

| hour | deg / n | failure classes |
|---|---|---|
| 06:00-12:00Z | 4-7 / 6-18 | `book_regime_unknown`, `no_own_input`, `stale_clock` |
| 13:00Z | 3 / 12 | `book_regime_unknown`, `developing_va_disabled` |
| 14:00Z | 1 / 6 | `developing_va_disabled` only |
| 15:00-17:00Z | 3 / 6 | `developing_va_disabled`, **`hedging_data_stale`**, `absorption_at_levels_absent` |

The pre-12:26Z classes are feed starvation and they cleared with the feed. The
14:00Z hour is the clean one, 1 of 6, and that single row is
`volume_profile:developing_va_disabled`, which is permanent by configuration and
sits at 100% on every product on every day measured. The post-15:00Z classes are
a new and different fault.

**Stating the prediction is what caught this.** The day figure agreed with the
story "specialists degraded today", and it was the wrong story.

## Root cause: Rithmic drops the bridge socket every 15 to 20 minutes

Bridge container created 12:25:51Z, log read to 17:36:43Z, 4,205 lines, whole
life of the container. Over 5.2 hours:

| event | count |
|---|---|
| `rithmic.symbol_search_request` | 927 |
| `rithmic.discovery_timeout` | 861 |
| `rithmic.symbol_search_complete` | 64 |
| `rithmic.heartbeat_unanswered` | 402 |
| `rithmic.heartbeat_slow` | 158 |
| `rithmic.heartbeat` (good) | 51 |
| `rithmic.reconnecting` | 19 |
| `rithmic.connected` | 12 |
| `rithmic.websocket_error` | 10 |

Every one of the 10 socket errors is the same exception, at
`RithmicConnection.ReadFrameAsync`, `/src/Rithmic/RithmicConnection.cs:373`:

    System.Net.WebSockets.WebSocketException (0x80004005): The remote party
    closed the WebSocket connection without completing the close handshake.
    ---> System.IO.IOException: Received an unexpected EOF or 0 bytes from the
    transport stream.

They land at 13:37:51, 13:51:12, 14:17:04, 14:32:48, 14:51:55, 15:10:18Z and on,
roughly one every 15 to 20 minutes. **Login succeeds every time**, 12 of 12
`rithmic.login_response rp_code 0`, so this is not the account, the same
conclusion the feed-dark diagnosis reached by a different route. The history
plant is also fine: 763 `history_volume_profile_rq_handler_rp_code`, all
`rp_code 0`.

### Why the tape looks perfectly healthy while options are dark

Market data is **push**. After each reconnect the subscriptions re-establish in
seconds, so `last_tick_age_seconds` has `min = 0` on all three products in every
hour since 13:00Z, and `bridge_trade_count` climbs steadily. Nothing in the tape
metrics shows this fault.

Options discovery is **request/reply**, and it needs the session to stay up for a
150-second round trip. It almost never does. That is the whole of the split, and
it is why 927 searches produced 64 completions.

### The trigger was the GC container recreate

- 13:26:47Z - last successful GC options snapshot
- 13:33:33Z - `booksmart-booksmart-1` recreated
- 13:34:21Z - first `rithmic.discovery_timeout`, `underlying GCZ6`, `OGZ6`
- 13:37:51Z - first `websocket_error`

The options subscription was held **in memory** by the running process. The
recreate threw it away, and rebuilding it requires the discovery round trip that
the unstable session cannot complete. So the socket instability had already
started at 12:31:56Z (first unanswered heartbeat, 6 minutes after the bridge came
up) and did no visible damage until a restart forced a re-discovery.

**This is the same shape as the `config/` and `skills/` cached-until-restart
trap, one layer up**: a live process holding working state that its own restart
path can no longer rebuild. Worth adding to the premise-trap list in `AGENTS.md`
if it recurs.

### Why ES and NQ are unaffected

Their options come from CBOE over HTTP, not through the Rithmic session
(`OPTIONS_PROVIDER=cboe`). This is the control, and it holds: ES and NQ sit at 1
to 2 of 6 degraded post-13:00Z, almost entirely
`volume_profile:developing_va_disabled`.

### The retry has no backoff and no ceiling

The bridge walks product codes on each timeout, `OG1 -> OG2 -> OG3 -> OG4 -> OG5`
and `G1W -> G2W -> ... -> G5W`, re-arming a 150s timeout each time, and reached
`corr_id search-927`. It is not obviously making the session worse, but it will
never converge on its own, and it hides the fault as noise rather than raising
it. Not fixed here: it is in the C# bridge, needs a rebuild and deploy, and it is
a design call rather than a clear defect.

## Ruled out, and each one by a command

- **The LLM specialist leg.** Off by design. `AI_SPECIALIST_ENABLED: "false"` is
  hardcoded at `docker-compose.yml:18`, `:93` and `:145`, the D21 mech switch of
  2026-08-05. It is not set in `.env.prod` at all - lines 195 and 201 there are
  comments. Provider history confirms the cutover: `deepseek` rows stop
  2026-08-05, every row since is `mech / mech-dimensions-v1`. Unchanged for 15
  days, so it cannot be what changed today.
- **A stalled pipeline.** Refuted by the freshness table above.
- **The frontend build.** `frontend/dist` written 12:24:57Z with
  `dist.rollback` preserved at 08:17:10Z and caddy recreated 12:25:53Z. That is a
  clean `deploy.ps1` swap, not a bare `npm run build` into the live mount.
- **The feed.** `last_tick_age_seconds` min 0 on all three products every hour
  since 13:00Z.
- **`.env.prod` drift.** The delayed-action trap (D305) does not apply: the key
  is not in the file.

## The fix, unapplied

Both candidates are operator calls, which is why nothing was applied.

1. **Gateway.** `tasks/feed-dark-2026-08-20.md` records both gateway keys
   collapsed to `rprotocol-nyc.rithmic.com` at 12:26Z, and the socket drops start
   6 minutes later. Whether NYC is a flaky head or whether every head is dropping
   today is **not established**, and it decides whether changing the head helps.
   Changing it is an `.env.prod` write, a STOP condition, and per D305 it is a
   staged deploy that only fires on the next recreate.
2. **Bridge restart.** Would force a fresh session and a fresh discovery, and if
   the session survives 150 seconds it restores GC options immediately. It is a
   coin flip on a link dropping every 15 minutes, and it interrupts every
   consumer mid-RTH.

**Recommended: neither, yet.** Measure first, because it costs nothing and it is
the thing that separates the two. Watch for one clean `symbol_search_complete`
for a GC `OG` product across the next few socket cycles:

    docker logs --since 20m booksmart-rithmic-bridge-1 2>&1 |
      Select-String "symbol_search_complete|websocket_error|discovery_timeout"

If completions stay at zero across two or more reconnects, the head is the
suspect and option 1 is the move. If a completion lands and options recover on
their own, this was transient and the durable item is the unbounded retry.

**This recommendation is mine, not the operator's.** If it is taken and turns out
wrong, it was wrong when I wrote it.
