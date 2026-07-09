# OHLCV Bars Suite: Rithmic-sourced 1m bars + bar-derived returns (replaces DeltaTracker returns)

## PIVOT + IMPLEMENTATION STATUS (2026-06-04)

The sprint shipped, with one architecture pivot from the plan below: live bars come from a
**persistent HISTORY_PLANT template-200 subscription** in the bridge (`LiveBarClient.cs`),
NOT the originally planned in-bridge `MinuteBarAggregator` (never built). Rithmic streams
server-truth minute bars natively; the bridge forwards each TimeBar frame thin.

Key facts established by live probes:
- **Cadence is CLOSE-ONLY**: exactly one template-250 frame per bar, arriving ~0.1s after
  the minute boundary (`scripts/probe_history_depth.py --live-only`).
- **Rithmic minute-bar `marker` is the END-of-interval label** (a bar labelled 12:35:00
  covers 12:34-12:35), consistently in replay (202/203) and live (200/250). Everything
  downstream stores markers verbatim; `feeds/bars/series.py` documents this.
- Expired contracts are deleted from Rithmic (GCJ6 rp_code 7, like GCZ5 before it).

Scope additions decided by user (2026-06-04):
- **DB bar store** (reverses the "no DB bars table" decision below): `minute_bars`
  TimescaleDB hypertable (migration 0010), 3-month backfill via
  `scripts/backfill_minute_bars.py` — 46,359 GCQ6 + 76,609 GCM6 rows landed; ongoing
  persistence of closed live bars (`source='live'`) via the feed's persist-on-close
  high-water logic.
- **Delta-from-bars**: explored; feasible (all 7 windows are sums of per-minute bid/ask
  volumes; no other indicator reads delta state) but GATED as a follow-up after live bars
  prove stable — changes DeltaUpdate cadence (per-second → per-minute), AI tick context,
  and `window_fill_pct` semantics. **SVI stays on live trades** (volume-clocked buckets
  lose boundary precision at minute granularity; its alpha is microstructure timing).

Shipped (all verified live 2026-06-04): protos 200/201/250 + `LiveBarClient` + publisher/
metrics/config/CommandListener fan-out (C# tests 98/98); `src/booksmart/feeds/bars/`
(series/returns/config/repository/feed) + migration 0010; DeltaTracker returns swapped to
the injected provider (dead per-second returns code deleted); main.py wiring (construct,
seed-from-DB + heal, roll hook, shutdown flush); `.env.example` BARS_* section. Live
verify: bridge publishes one bar per minute close on `rithmic.bars.live.GCQ6.COMEX`,
app subscribes + persists, returns sourced from bars.

**Audit + hardening (2026-06-04, same day):** a 4-dimension adversarial audit (31 raw
findings, every medium+ claim independently attacked) surfaced and FIXED: high-water mark
advancing on failed DB persists (silent bar drops during outages), a returns-anchor
off-by-one under END-label semantics (+60 fix, boundary-pinned by tests), the
`bars.feed_status` payload being dropped by structlog (stdlib `extra=` is not rendered),
backfill chunk timeouts not retrying, and a set of bridge hardenings (deterministic
LiveBarClient shutdown, socket capture under the send lock, logged fire-and-forget sends,
proactive 30s heartbeats for idle markets, empty-identity frame skip, explicit long cast
on the int32 marker). Bars re-heal on FeedReconnected now. `.env.example` carries no
market symbols (placeholders only — standing directive). C# tests 102/102; bars+tracker
67/67; fix verification 27/27 with zero regressions.

The sections below are the original plan, kept for rationale; where they conflict with
this status block (MinuteBarAggregator, "no DB bars table"), the status block wins.

## Context

Longer-horizon returns (30m/1h/4h/8h) are observably wrong. Root cause is architectural:
`DeltaTracker` reconstructs returns from per-second trade buckets held in memory
(`src/booksmart/indicators/delta/tracker.py:152-188`) — trade-time anchored instead of
wall-clock anchored, gated to 0.0 below 20% window fill, wiped on every contract roll /
session reset, and never backed by history. MT5 was considered and rejected for now;
decision is **Rithmic-only**: the project already has correct-instrument GC minute bars via
the C# bridge's HISTORY_PLANT (`feeds/historical.py` + `HistoryPlantClient.cs`), used today
only as a one-shot startup seed.

Outcome: a dedicated bars suite — grid-aligned 1-minute OHLCV bars for the active GC
contract, live from the C# bridge + history-seeded at startup — and returns computed from
those bars, injected into `DeltaTracker` so the existing `returns_points`/`returns_pct`
contract (websocket/telegram/AI/frontend) is preserved byte-for-byte.

User decisions locked in:
- Once-a-minute freshness is acceptable.
- Replace the DeltaTracker returns implementation (not run alongside).
- `window_fill_pct` keeps its current delta-window meaning (NOT repurposed); bar coverage
  is internal to the returns gate + surfaced in feed status only.
- No MT5, no new external sidecar, no DB bars table (in-memory series + on-demand
  history backfill; Rithmic is the durable history).

## Why live bars come from the C# bridge (not Python, not per-minute polling)

- **Per-minute history polling rejected**: `HistoryPlantClient.ReplayHistoryAsync` opens a
  fresh WSS connection + Rithmic login per call (`HistoryPlantClient.cs:58-90`) — polling
  every minute = ~1,440 logins/day. Backfill stays rare (startup/roll/reconnect only).
- **Python-side aggregation rejected**: `NatsFeed` has documented queue-overflow drops
  (`queue_overflow_drops` counters) — bars built post-queue would silently corrupt OHLC
  (missed highs/lows). The C# bridge sees the full trade stream pre-NATS; aggregating
  there gives one authoritative producer. Matches user's robustness concern.

## Architecture

```
C# rithmic-bridge (existing container)
  ├─ TICKER_PLANT trades ──> NEW MinuteBarAggregator ──> publish closed 1m bars
  │       subject: rithmic.bars.live.{SYMBOL}.{EXCHANGE}   (HistoricalBar msgpack schema, request_id="live")
  └─ HISTORY_PLANT (existing, unchanged) ──> startup/roll/reconnect backfill via history_replay

Python booksmart app — NEW src/booksmart/feeds/bars/
  ├─ RithmicBarFeed: own NATS connection; subscribes live-bar subject; owns backfill
  │    (reuses existing HistoricalBarFetcher for seeding)
  ├─ BarSeries: in-memory deque ~16h of 1m bars, keyed by bar-open epoch, dedup/upsert
  └─ BarReturnsProvider: get_returns(window_seconds) -> {returns_points, returns_pct} | None
        └─ injected into DeltaTracker(event_bus, returns_provider=...)
```

Delta/CVD volume seeding via synthetic TradeEvents (`main.py:1106-1230`) stays unchanged —
only the returns numbers move to bars.

## Wire contract

Reuse the existing `HistoricalBar` msgpack int-key schema verbatim (keys 0-12 in
`feeds/historical.py:29-41`; `HistoricalBar.cs`). Live bars set `request_id="live"`,
`ssboe` = bar-OPEN epoch (UTC, grid-aligned to :00). New subject:
`rithmic.bars.live.{SYMBOL}.{EXCHANGE}`. Python decodes with the existing `_decode_bar`
(import/reuse — do not duplicate). No new schema, no C# model changes.

## File-by-file

### C# bridge (services/rithmic-bridge/)
- **NEW `src/Rithmic/MinuteBarAggregator.cs`** — consumes the same normalized trades the
  ticker path publishes; per active symbol keeps the current minute's OHLC + volume +
  bid/ask volume + num_trades bucketed by trade ssboe; on minute close (trade arriving in
  a later minute OR a timer flush shortly after :00 for quiet minutes) publishes the closed
  bar; zero-trade minutes publish nothing. Only closed bars, never in-progress.
- **`src/Nats/NatsPublisher.cs`** — add `PublishLiveBarAsync(HistoricalBar)` targeting the
  new subject (mirror `PublishHistoryBarAsync`).
- **`src/Program.cs`** — instantiate aggregator, hook into the trade publish path, wire the
  minute-flush timer. Reset aggregator state on symbol roll.
- **C# tests** (existing test project alongside ReconnectionTests): bucket boundaries,
  OHLC correctness, quiet-minute timer flush, no in-progress publishes, roll reset.

### Python bars suite (NEW src/booksmart/feeds/bars/)
- **`series.py`** — `BarSeries`: deque(maxlen≈960) of bars keyed by open-epoch;
  `append()` upserts/dedups by epoch, enforces order; `latest()`, `bar_at_or_after(epoch)`,
  `coverage(window_seconds)`, `clear()`. Pure/sync.
- **`returns.py`** — `BarReturnsProvider(series, staleness_s, min_coverage)`:
  `get_returns(window_seconds)` → dict | None. Math below.
- **`feed.py`** — `RithmicBarFeed`: owns its own NATS connection
  (`max_reconnect_attempts=-1`, mirroring `NatsFeed.connect`); subscribes the live-bar
  subject; feeds `BarSeries`; `backfill(symbol, exchange, lookback_hours)` reusing
  `HistoricalBarFetcher` (pass own nats client) and upserting results into the series;
  `on_instrument_change(new_sym)` → clear series, re-subscribe subject, re-backfill;
  `get_status()` (bars_received, last_bar_age_s, series_len, coverage_8h, stale flag);
  exposes `returns_provider` property.

  Own connection (not shared with NatsFeed): the market-hours supervisor
  (`main.py:2428` → `NatsFeed.disconnect`, `nats_feed.py:231-237`) tears the shared client
  down on every GC close; the bar feed must stay subscribed and serve backfills
  independently of that lifecycle.

### Modified
- **`src/booksmart/indicators/delta/tracker.py`** — `DeltaTracker(event_bus,
  returns_provider=None)`; `_compute_state` sources `returns_points`/`returns_pct` from
  the provider per timeframe (same `round(.., 4)`), 0.0 when provider is None or returns
  None. DELETE `_return_prices`, `returns_points`/`returns_pct` properties, and
  `_SecondBucket.open_price/close_price` + the on_trade lines (289-292) that exist only
  for returns. Keep `_last_price`. `window_fill_pct` unchanged. Bar feed is NOT touched
  by `reset()`/`reset_session()`/`reset_killzone()` — returns become continuous
  wall-clock (deliberate semantic fix; roll handled by `on_instrument_change`).
- **`src/booksmart/main.py`** — construct `RithmicBarFeed` near feed setup; inject
  provider into `DeltaTracker` (construction at line ~354); connect + subscribe at
  startup; fire seed backfill (16h) after NATS up, independent of the Rithmic recovery
  flow result; call `bar_feed.on_instrument_change` from `_on_instrument_change`
  (line ~390, where `delta.reset` is called); re-backfill on `FeedReconnected`;
  disconnect only at app shutdown (alongside `feed.disconnect()` ~line 2742). Include
  `bar_feed.get_status()` wherever feed statuses are surfaced.
- **`src/booksmart/config.py`** — `BarsSettings(BaseSettings)`, env_prefix `BARS_`:
  `enabled=True`, `nats_url` (default same as NATS_URL), `staleness_seconds=180`,
  `min_coverage=0.50`, `backfill_lookback_hours=16`. Plus `load_bars_config()` per
  existing convention.
- **`.env.example`** — new "OHLCV bars / returns" section documenting the BARS_* vars.

## Returns math (returns.py)

- Anchor to the bar grid: `anchor = floor_to_minute(now_utc) − W`; `first =
  series.bar_at_or_after(anchor)`; `latest = series.latest()` (closed bars only).
- `returns_points = latest.close − first.open`; `returns_pct = (latest.close −
  first.open)/first.open × 100` (guard first.open == 0).
- Gaps (CME daily break 21:00-22:00 UTC, weekend): never fabricate bars; leading-edge gap
  shifts the anchor inward; `coverage = bars_in_window / (W/60)`.
- Warmup/coverage gate: coverage < `min_coverage` (0.50) → None → DeltaTracker emits 0.0
  (preserves existing "0.0 during warmup" semantics, stricter than the old 0.20 rule;
  startup backfill makes coverage high immediately in practice).
- Staleness gate: `now − (latest.epoch + 60s) > staleness_seconds` (180s) → None → 0.0.
  Covers bridge/sidecar outage and market-closed periods.
- O(1) per call (epoch-indexed lookup); called ~7×/sec by `_compute_state` — fine.

## Tests

- NEW `tests/feeds/bars/`: `test_bar_series.py` (upsert/dedup/order/eviction/coverage),
  `test_bar_returns.py` (rising/falling, rounding, zero-open guard, coverage gate,
  staleness gate, leading-gap anchor shift, window > series span), `test_bar_feed.py`
  (fake NATS: live-bar ingestion, backfill upsert via mocked fetcher, instrument change
  clears + re-seeds, get_status, stale → provider None). Mirror
  `tests/feeds/test_historical_fetcher.py` fixtures.
- UPDATE `tests/test_delta_tracker.py`: delete `TestReturnsPctWarmupGuard` (371-492) and
  `test_returns_use_trimmed_window_prices` (they assert the removed implementation);
  add provider-injection tests (fixed-dict fake provider surfaces values + rounding;
  provider None/returns-None → 0.0; delta/imbalance/fill unaffected).
- Contract gates (no changes expected, run to confirm): `tests/e2e/test_pipeline.py`
  field-presence (84-87), telegram formatter tests, AI prompt tests.
- C# aggregator unit tests as above.

## Phases (verify each before the next)

- **Phase 0 — History depth spike (read-only)**: using the existing fetcher (or
  `scripts/test_rithmic_connection.py` pattern), request a 16h minute-bar window for the
  front month; confirm depth/coverage and behavior when market closed.
  *Verify: ≥~90% of expected bars for an open period; document actual depth limit.*

  **RESULT 2026-06-04 — PASSED** (`scripts/probe_history_depth.py`, GCQ6:COMEX, live run
  22:43 UTC): 16h window returned 901/960 minute bars in 1.5s — 93.9% wall-clock, and the
  only gap >2min is the 21:00–22:00 UTC CME daily break, i.e. ~100% of tradeable minutes.
  Minute archive reaches ≥2015-01 (the probe's lower bound) — depth is years, not hours.
  Minute bars carry bid/ask aggressor volume (98.4% of 16h volume tagged); single trades
  are recoverable as 1-tick tick-bars, 100% aggressor-tagged. Caveats: (1) replay includes
  the current in-progress minute as its final bar → treat the seed's last bar as
  provisional (epoch upsert already overwrites it on close); (2) expired contracts (GCZ5)
  return rp_code 7 "reference data not available" → backfill must always target the active
  symbol; (3) DAILY bar type returned zero bars on this system (irrelevant here);
  (4) symbol codes alias across decades (GCQ6 history includes the Aug-2016 cycle).
  HISTORY_PLANT serves NO MBP/MBO/BBO history (no request templates exist). Bonus finding:
  live minute-bar updates (template 200 → TimeBar 250, marker = bar-open epoch, period
  "60" seconds) ARE served on HISTORY_PLANT and a subscribe was acked + a bar received —
  a possible Rithmic-native alternative to the C# `MinuteBarAggregator` in Phase 3 (would
  need a persistent HISTORY_PLANT connection in the bridge; decision pending).
- **Phase 1 — series.py + returns.py (pure logic)**.
  *Verify: new unit tests green incl. gap/staleness/warmup; ruff clean (len 100).*
- **Phase 2 — DeltaTracker provider injection + dead-code removal**.
  *Verify: updated tracker tests green; e2e field-presence + telegram/AI tests green with
  provider absent (fields present, 0.0).*
- **Phase 3 — C# MinuteBarAggregator + publisher + tests**.
  *Verify: dotnet tests green; in dev stack, `nats sub 'rithmic.bars.live.>'` shows one
  closed bar per minute during market hours; quiet-minute flush works.*
- **Phase 4 — Python RithmicBarFeed + backfill reuse**.
  *Verify: feed tests green (fake NATS); against dev stack, series seeds ~960 bars at
  startup and live bars append each minute.*
- **Phase 5 — main.py wiring + config + .env.example + observability**.
  *Verify: full stack run — 30m/1h/4h/8h `returns_pct` non-zero and sane within one
  minute of startup; stop the bridge → returns degrade to 0.0 with rate-limited WARN,
  delta/CVD unaffected; restart → backfill heals the gap; roll path clears + re-seeds.
  Full pytest suite green.*

## Risks / open items

| # | Risk | Mitigation |
|---|------|-----------|
| 1 | HISTORY_PLANT minute-bar depth < 16h or unavailable intraday | Phase 0 spike gates the plan; fall back to shorter lookback + slower warmup |
| 2 | Returns spanning a contract roll would mix contract prices | `on_instrument_change` clears series + re-backfills new symbol before returns resume |
| 3 | Zero-trade minutes create sparse windows | Coverage gate + inward anchor; expected and handled |
| 4 | C# aggregator timer flush vs trade-driven close edge cases | Unit tests on boundary trades; only closed bars ever published; Python upsert dedups by epoch as defense |
| 5 | Second NATS connection from the app | Accepted (mirrors options-feed precedent of separate lifecycle needs); reconnect-forever |
| 6 | Backfill bars vs live-aggregated bars could differ slightly for the same minute | Upsert order: backfill overwrites live bars on epoch collision (server-authoritative wins) |
| 7 | Weekend/closed market → stale bars | Staleness gate → 0.0 returns; GC isn't trading anyway; no MT5 weekend coverage by design |

## Out of scope (deliberately)

Daily/weekly context layer, DB bars table, resampled bar publication, frontend changes,
MT5 anything. Schema/subjects chosen so these can be added later without breaking changes.
