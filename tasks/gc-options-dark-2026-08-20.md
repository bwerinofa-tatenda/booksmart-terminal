# GC options dark since 13:26Z - diagnosis

**STATUS:** MECHANISM ESTABLISHED IN FULL, FIX NOT APPLIED (bin 2: every
candidate is an `.env.prod` write, a mid-RTH restart, or a product decision).
Raised on the operator report "specialists are dark again, what's causing it
now?" The proximate cause is measured and arithmetic; the ultimate cause, the
latency rise itself, is in OPEN.

**LAST UPDATED:** 2026-08-20 17:40Z

**DONE:** diagnosis only, no code or config touched. Nothing committed but this
file.

**NEXT:** operator decision on the gateway. See "The fix, unapplied" below.

**OPEN:** why Rithmic's response latency rose about eightfold today, from ~3s per
symbol search to 28s. That is the actual root; everything below it is arithmetic
that follows once the latency is granted. Not answerable from inside the bridge,
and it is what decides between the three candidate fixes.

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

Options discovery is **request/reply**, and it is the only thing on this link
with a deadline it can miss.

## The proximate cause is arithmetic, and it is not marginal

The socket drops are real but they are not what kills discovery. Latency is.
Three numbers, each from a different place, and they agree:

| quantity | source | value |
|---|---|---|
| searches per discovery, run **sequentially** | `nats_options_feed.py:1130-1134` | **27** (2 monthly + 25 weekly) |
| budget per search, bridge side | `CommandListener.cs:311`, `:337`, `SubscriptionManager.cs:535` | **30s** |
| ceiling for the whole walk, Python side | `nats_options_feed.py:1135` | **150s** |
| healthy total, as recorded in the code comment | `nats_options_feed.py:1132` | **70-110s**, so about 3s per search |
| **measured now**, the two searches that completed | `search-816` `OG4`, `search-817` `G4W`, 17:05:51 to 17:06:19Z | **28.0s and 28.1s** |

At 3s per search the walk lands at 70-110s and fits inside 150s with room to
spare. At 28s per search it needs **27 x 28 = about 750 seconds**. The ceiling is
150. Discovery cannot finish, and it misses by a factor of five rather than by a
hair.

Corroboration that the latency is the link and not the search: the two searches
that did complete came back `rp_code 0` with `count=134` and `count=106`, so the
contracts are there and Rithmic will return them. Independently,
`rithmic.heartbeat_slow` reports `rtt_ms 24130` on the same session. Earlier,
at 14:02:21Z, the same searches ran at **14.1s and 14.5s**, which is already
double the healthy figure and is roughly where the margin ran out.

**This also explains the runaway counter.** Python gives up at 150s, by which
point the bridge is only about five product codes into a 27-code walk. The bridge
keeps walking for a requester that has left, the next retry starts another
overlapping walk, and `corr_id` marches to `search-927`. 861 timeouts over 27
codes is about 32 abandoned walks, which matches the 33 `Options discovery timed
out after 150s` lines in the GC log exactly.

**What is NOT established is why Rithmic's response latency rose about eightfold
today.** That is the vendor or gateway question, it is the actual root, and it
cannot be answered from inside the bridge.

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

### The structural weakness this exposed

A 27-step serial walk under a single 150s ceiling has no margin: it works at 3s
per step and fails completely at 28s, with nothing in between and no partial
result. A latency rise that leaves the tape untouched takes the whole options
chain to zero. Worth fixing on its own terms, independently of today's cause,
but it is a design call and a bridge rebuild, so it is not done here.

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

All three candidates are operator calls, which is why nothing was applied.

1. **Gateway.** `tasks/feed-dark-2026-08-20.md` records both gateway keys
   collapsed to `rprotocol-nyc.rithmic.com` at 12:26Z, and the latency rise and
   socket drops both start minutes later. Whether NYC is a slow head or whether
   every head is degraded today is **not established**, and it decides whether
   changing the head helps. Changing it is an `.env.prod` write, a STOP
   condition, and per D305 it is a staged deploy that only fires on the next
   recreate.
2. **Bridge restart.** Forces a fresh session, and if that session comes back at
   normal latency it restores GC options on the next discovery cycle. It is a
   gamble on the cause being session-local rather than network or vendor, and it
   interrupts every consumer mid-RTH.
3. **Cut the walk instead of the latency.** `weekly_option_products` is 25 of the
   27 searches. Trimming it brings the walk back inside 150s at today's latency
   without touching the vendor. It is a live change under `config/`, so it takes
   effect on the next process read with no deploy in front of it, and it is a
   product decision about weekly options coverage rather than a bug fix. Operator
   call for that reason, not a technical one.

**Recommended: measure before changing anything.** The whole question is whether
the ~28s per search is transient, and one number answers it. Re-run this and
compare the round trip against the 3s healthy figure and the 30s budget:

    docker logs --since 20m booksmart-rithmic-bridge-1 2>&1 |
      Select-String "symbol_search_complete|heartbeat_slow|websocket_error"

If `symbol_search_complete` stays absent and `heartbeat_slow` keeps reporting
`rtt_ms` in the twenty-thousands, the link is the problem and option 1 is the
move. If the round trip falls back toward 3s, this was transient, options come
back on the next discovery cycle without intervention, and the durable item is
the structural weakness above rather than anything about today.

**This recommendation is mine, not the operator's.** If it is taken and turns out
wrong, it was wrong when I wrote it.
