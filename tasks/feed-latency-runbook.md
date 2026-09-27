# Feed latency runbook

Standing reference for diagnosing and fixing a late Rithmic feed by hand. Written 2026-09-14 from
the regression in `tasks/feed-latency-regression-2026-09-14.md`; background and the full lever
list are in `tasks/feed-latency-2026-08-31.md`. All commands run from PowerShell in the repo root.

## The model in one paragraph

Everything Rithmic sends arrives over one WSS TCP flow from New York to this host. That flow tops
out around 8-17 Mbps because of about 0.1% packet loss at ~245 ms RTT. When the subscribed data
needs more than that, Rithmic queues it at its sender and **the whole feed** runs late, futures
included, by however long the queue is. Nothing local is slow when this happens: CPU is low and
ping is normal. Two consequences: the fix is almost always to cut demand, and a socket reconnect
drops the queue (lateness falls from thousands of seconds to under a minute) but it grows back if
demand is still too high.

## 1. Is it late, and by how much?

`feed.last_tick_age` **cannot see this** (ticks keep arriving, just old). Use the bridge's
`feed_age_seconds`:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select time, instrument, round(value::numeric) as age_s from system_metrics where component='bridge' and metric_name='feed_age_seconds' and time > now() - interval '1 hour' order by time desc limit 30;"
```

| feed_age_seconds | Reading |
|---|---|
| 16-30 | healthy (the metric's floor is the status cadence, measured 16-26 s on 2026-08-31) |
| 30-60, flat | mild, watch |
| rising about 1 s per second | the sender queue is growing: demand exceeds the path |
| drops to under 60 then climbs again | a reconnect dropped the queue; demand is still too high |

Lag measured directly on NATS (step 2 prints it per futures stream) is the second opinion.

## 2. Is it demand? (the usual answer)

```powershell
docker compose --env-file .env.prod -p booksmart cp scripts/nats_rate_probe.py booksmart:/tmp/
docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/nats_rate_probe.py 12
```

Read the top lines:

| Line | Healthy | Problem |
|---|---|---|
| `total` | about 2,000-3,000 msg/s in RTH | 8,000+ msg/s, or ~1,000 KiB/s |
| `rithmic.options.bbo.COMEX` | present (GC analytics band) | several thousand/s: GC band too wide |
| `rithmic.options.bbo.CME` | **absent or near 0** | anything sizeable: ES/NQ taps are quoting strikes they never read |
| `lag p50` on futures lines | under a few seconds | hundreds of seconds |

Measured 2026-09-14 in the bad state: 9,866-11,918 msg/s, CME option BBO 78-83%, lag 500 s.

Heads-up: after you cut demand, this probe keeps showing the old rate until the queued backlog has
drained, which takes about as long as `lag p50`. Re-run it after that long, or after the next
reconnect.

## 3. Is it the path instead?

Only suspect the path if step 2 shows normal demand and the feed is still late.

| Check | Command | Healthy |
|---|---|---|
| In-stream RTT | `docker logs --tail 200 booksmart-rithmic-bridge-1 \| Select-String heartbeat` | `rtt_ms` about 230 |
| Raw RTT and loss | `ping -n 20 216.66.0.133` (the `rprotocol-nyc` socket address seen 2026-08-31; check `rithmic.status` for the gateway in use) | 243-290 ms, 0% loss |
| Reconnects | `docker logs --tail 2000 booksmart-rithmic-bridge-1 \| Select-String connection_lost` | none, or a few a day |

In-stream RTT in the seconds while ping is normal means queueing from demand (go back to step 2).
Ping RTT or loss up as well means the path itself degraded: use the supply levers in step 4c.

## 4. Fix it

### 4a. Cut demand (do this first)

**Unsubscribe the option quotes nobody reads.** Collect-only first, then apply:

```powershell
docker compose --env-file .env.prod -p booksmart cp scripts/option_bbo_unsubscribe.py booksmart:/tmp/
docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/option_bbo_unsubscribe.py CME 10
docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/option_bbo_unsubscribe.py CME 10 --apply
```

Confirm in the bridge log that every batch shows `known` equal to `count`:

```powershell
docker logs --tail 50 booksmart-rithmic-bridge-1 | Select-String option_symbols_market_data
```

Takes effect at the source immediately; NATS shows it once the backlog drains. It stays off until
a bridge, `booksmart-es` or `booksmart-nq` container restart re-subscribes. Do not use it on
`COMEX` unless GC options analytics can go without quotes: GC greeks and GEX read them.

**Narrow the GC band** if `options.bbo.COMEX` is the big line. ⚠️ **Not in the template**: GC's
options feed reads `RITHMIC_*` env (`options/feeds/factory.py:118`), so `options_policy` in
`config/templates/gc-default.yaml` is inert for GC and a template edit changes nothing (D590 made
that mistake). Set `RITHMIC_STRIKE_BAND_DOLLARS` (default 200) or `RITHMIC_MAX_DAYS_TO_EXPIRY`
(default 75) in the `booksmart` service's compose `environment:` block and **recreate**:

```powershell
docker compose --env-file .env.prod -p booksmart -f docker-compose.yml -f deploy/docker-compose.caddy.yml up -d --no-deps booksmart
```

Both `-f` files are required: the overlay sets `WS_HOST=0.0.0.0` on this service, and a recreate
without it leaves the WebSocket server unreachable from caddy. A plain `restart` does not re-read
compose `environment:`. Confirm the value from inside the container, not from the file.

**Then clear the old band off the bridge.** A stopped process leaves its option subscriptions
on the bridge (D592), so after the recreate the wire still carries the old band's strikes.
Census first, with the spot the new process subscribed around, then send:

```powershell
docker compose -p booksmart cp scripts/option_orphan_census.py booksmart:/tmp/
docker compose -p booksmart exec -T booksmart python /tmp/option_orphan_census.py <spot> <band> 20
docker compose -p booksmart exec -T booksmart python /tmp/option_orphan_census.py <spot> <band> 20 --send
```

One census only sees symbols that quote inside its window, so a single 20 s pass misses the rare
quoters. Repeat `--send` with windows of 20, then 60, then 120 s until a dry 120 s census shows a
negligible residual. On 2026-09-23 that took three passes (253, 80 and 31 symbols) and left 21
far-out weeklies at about 0.4 msg/s. `/tmp/orphans.json` is overwritten on every run; each sent
list is in the bridge log as `nats.command_received`, and each ack as
`option_symbols_market_data` with `known` equal to `count`.

Do not use `option_bbo_unsubscribe.py` for this: it unsubscribes every quoting symbol on the
exchange, the in-band strikes GC reads included. Once D592 ships, a stop releases its own subscriptions and
this step is no longer needed.

### 4b. Drain the queue now

A Rithmic socket reconnect drops the sender's backlog in seconds. The bridge reconnects on its own
when heartbeats go unanswered (seven times on 2026-09-14). To force it, restart the bridge
container:

```powershell
docker compose --env-file .env.prod -p booksmart restart rithmic-bridge
```

Two costs: 10-30 s of no data, and the products re-send their subscriptions, **which undoes 4a**.
So after a bridge restart, re-run 4a. Draining without cutting demand buys 10-20 minutes.

### 4c. Supply (operator items, slow)

- Gateway: the bridge's gateway list and failover order live in `.env.prod` (`RITHMIC_*` names;
  inspect with the redacted grep only). Changing it fires on the next bridge **create**, not
  restart. The ZA and SG gateways failed on 2026-09-01 (`tasks/rtrader-gateway-test-2026-09-01.md`).
- Wired network instead of Wi-Fi on the host (lever 3 in `tasks/feed-latency-2026-08-31.md`).
- Rithmic support: their 2026-09 reply asked for the User ID, the broker, and whether R|Trader Pro
  shows market data on other gateways such as Cape Town.

## 5. After the fix: what to check

1. `nats_rate_probe.py 12`, after `lag p50` seconds have passed: total down, CME option BBO gone.
2. `feed_age_seconds` under 60 and not rising for 15 minutes.
3. Heartbeat `rtt_ms` back near 230.

## Traps that have cost time here

- `docker logs --since` reads a naked timestamp as local time and the host is UTC+2: always write
  the `Z` (`--since 2026-09-14T13:30:00Z`).
- `docker logs --tail N` larger than the current log file silently returns the rotated older file.
  Start at `--tail 200` and check the newest timestamp.
- `system_metrics` keys are two columns: `component='bridge' and metric_name='feed_age_seconds'`,
  never `metric_name='bridge.feed_age_seconds'` (returns zero rows).
- NATS has no host port: the probes only work inside the compose network, as above.
- Run container `exec` commands from PowerShell. The Bash tool rewrites `/tmp/...` into a Windows
  path and the container answers `can't open file`.
- A container recreate (any deploy) wipes `/tmp`, so re-copy the scripts after a deploy.
