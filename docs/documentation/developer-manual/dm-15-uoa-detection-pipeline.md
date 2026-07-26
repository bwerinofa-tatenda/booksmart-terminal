# Section 15 — UOA Detection Pipeline

> **File locations referenced throughout this section:**
> - `src/booksmart/options/uoa/types.py`
> - `src/booksmart/options/uoa/config.py`
> - `src/booksmart/options/uoa/detector.py`
> - `src/booksmart/options/uoa/snapshot_adapter.py`
> - `src/booksmart/options/uoa/adv_fetcher.py`
> - `src/booksmart/options/uoa/signal_provider.py`
> - `src/booksmart/options/uoa/summary.py`

---

## 15.1 UOA Architecture Overview — From Snapshot to Alert

The UOA (Unusual Options Activity) detection pipeline is a layered system that takes raw market data — either individual trade events or periodic chain snapshots — and produces structured, severity-tagged alerts that can be consumed by the AI briefing layer, Telegram broadcast, or downstream signal logic.

The pipeline has two distinct ingestion paths depending on what your data feed provides:

**Path A — Trade-level feed (full capability):**
```
OptionTrade / OptionQuote
        ↓
   UOADetector
        ↓
    UOAEvent (VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT)
        ↓
   EventBus publish
        ↓
  UOASignalProvider
        ↓
    UOAAlert (rate-limited, killzone-filtered)
        ↓
  Alert handlers (Telegram / AI context)
```

**Path B — Snapshot-only feed (degraded mode):**
```
OptionsChainSnapshot
        ↓
  UOASnapshotAdapter
        ↓
  UOAEvent (VOLUME_SPIKE only)
        ↓
  (same downstream path as Path A)
```

Both paths share the same `UOAEvent` type defined in `types.py` and the same downstream consumers. The difference is that Path B can only produce `VOLUME_SPIKE` events — block trades, short-dated OTM activity, and skew shifts are structurally impossible to detect without individual trade data.

**Live wiring (Path A is now active for the Rithmic/NATS feed).** Since the Options Phase 2 work, `NatsOptionsFeed` consumes the bridge's option **trade** stream (`rithmic.options.trade.*`, template 105) and forwards each parsed `OptionTrade` — carrying the exchange-reported aggressor — to a trade callback. `main.py` registers that callback to run `uoa_detector.process_trade(trade)` and `await event_bus.publish(event)` for any returned event (guarded by `market_data_allowed()` and only when the feed is a `NatsOptionsFeed`). This closes the long-standing gap where `UOADetector.process_trade()` and the bus-subscribed `UOASignalProvider` were both wired but nothing ever fed the detector a trade stream. Block-trade and volume-spike detection are therefore live, and because the trade carries a true aggressor, directional bias is no longer forced to `NEUTRAL` on this feed (see Section 15.3).

`ADVFetcher` sits orthogonal to both paths. It supplies the Average Daily Volume baseline that the spike multiplier calculations depend on. Without it, neither path can classify severity — every symbol defaults to `adv = 0.0` and all volume checks silently return `None`.

`UOASummaryGenerator` (in `summary.py`) is a pure transformer that takes a `UOASummary` from the detector and formats it for LLM prompt injection. It has no state and no side effects — it just renders.

**Design Decision:** The two-path architecture was chosen rather than a single adapter because the failure modes are completely different. A snapshot feed that misses a block trade is expected, documented degraded behaviour. A trade feed that misses a block trade is a bug. Keeping them as separate classes makes that contract explicit and prevents accidental regression when the snapshot adapter is extended.

**Assumptions:** The pipeline assumes a single underlying per `UOADetector` instance. The `get_session_summary()` method infers the `underlying` field from `self._events[0].underlying` — if you feed mixed underlyings into one detector, the summary's `underlying` field will be wrong.

**Warnings & Constraints:** The entire pipeline is synchronous in its hot path (`process_trade`, `process_quote_update`, `_handle_uoa_event`). If any alert handler registered on `UOASignalProvider` blocks (e.g., a synchronous Telegram HTTP call), it will stall the event processing loop. Make handlers non-blocking or dispatch to a queue.

**Scalability:** At 10× data volume the first bottleneck will be `_symbol_states` dict growth inside `UOADetector`. With thousands of option symbols being tracked simultaneously and all trades appended to `state.trades`, memory use is unbounded within a session. The `reset_session()` call clears `trades` but there is no mid-session pruning.

---

## 15.2 UOASnapshotAdapter — Mapping Snapshot Data to UOAEvent Types

**File:** `src/booksmart/options/uoa/snapshot_adapter.py`

`UOASnapshotAdapter` is the entry point for feeds that deliver periodic options chain snapshots (BBO quotes + cumulative volume + open interest) rather than a stream of individual trades. It is the path for snapshot-only feeds (OIC, replay). Since Options Phase 2 the live Rithmic/NATS feed instead drives the trade-level path (15.3) via its trade callback, so it is no longer restricted to this degraded mode; the snapshot adapter remains the fallback for feeds without an individual-trade stream.

### How It Works

The adapter's core method is `process_snapshot(snapshot, adv_lookup)`. It iterates over every `OptionQuote` in the snapshot and computes a **volume delta** — the difference between the quote's current cumulative volume and the volume seen in the previous snapshot for that symbol. This delta is accumulated into `SymbolVolumeState.cumulative_volume_delta` and checked against the ADV threshold.

```python
volume_delta = quote.volume - volume_state.last_volume
volume_state.cumulative_volume_delta += volume_delta
```

When `cumulative_volume_delta / adv` crosses the `low_multiplier` threshold (default 1.5×), `_check_volume_spike()` fires and the cumulative delta is **reset to zero**. This means the adapter emits one event per threshold crossing per symbol, not one event per snapshot tick. That is intentional — without it, a slowly-accumulating spike would generate a flood of repeat events at every snapshot interval.

### Warmup State

On first contact with a new symbol, the adapter initialises a `WarmupState` and enters a warmup period. For the first `adv_warmup_snapshots` (default 10) snapshots, it accumulates volume deltas but does not emit events, then divides the total accumulated delta by the snapshot count to derive a session-local ADV estimate. Once warmup completes, the derived value is written into `_adv_cache` via `set_adv()` and events start firing.

This self-bootstrapping is a fallback — if `adv_lookup` is passed to `process_snapshot()` with proper ADV values (from `ADVFetcher`), warmup is skipped entirely for those symbols.

### Moneyness Classification

`_classify_moneyness()` has a two-tier fallback. It first tries the quote's `delta` field. If `delta` is `None` (which Rithmic BBO quotes commonly are), it falls back to a hard-coded strike/spot ratio: ±3% from spot is ATM, outside that is OTM or ITM depending on whether it's a call or put.

```python
# Rithmic fallback path
ratio = strike / spot_price
if is_call:
    if ratio > 1.03: return Moneyness.OTM
    elif ratio < 0.97: return Moneyness.ITM
    return Moneyness.ATM
```

**Design Decision:** Volume-delta derivation was chosen over absolute volume thresholds because absolute cumulative volume grows monotonically through the session. A threshold against raw session volume would trigger once early in the day and never again regardless of subsequent unusual activity.

**Assumptions:** The adapter assumes that cumulative volume in each snapshot is non-decreasing within a session. A `volume_delta < 0` is treated as a session reset — it clears all state for that symbol and restarts warmup. If the feed resets volume mid-session for any other reason (data hiccup, reconnect), detection for that symbol will be silenced for the next `adv_warmup_snapshots` cycles.

**Warnings & Constraints:** `trade_side` is always `TradeSide.UNKNOWN` for snapshot-derived events. You cannot infer whether volume was bought or sold from BBO snapshots alone. Any downstream logic that depends on `trade_side` (e.g., `_infer_directional_bias()` in `UOASignalProvider`) will always return `"NEUTRAL"` for events from this adapter.

**Scalability:** The adapter maintains one `SymbolVolumeState` and one `WarmupState` per symbol. An options chain with 500 strikes across 10 expirations means 5,000 dict entries. At 10× that scale (50,000 symbols), the per-snapshot iteration is O(n) over the snapshot and is proportional to chain size — fine for CPU, but the dict allocation at first contact can cause latency spikes during the initial chain load.

---

## 15.3 UOADetector — Volume Spike Detection and ADV Multiple Scoring

**File:** `src/booksmart/options/uoa/detector.py`

`UOADetector` is the core detection engine for the trade-level feed path. It maintains per-symbol state via `SymbolState` and implements four detection strategies: volume spikes, block trades, short-dated OTM, and IV skew shifts.

### Signal Check Priority

`process_trade()` runs checks in a specific order and **returns on the first match**:

1. `check_block_trade(trade)` — single-trade check
2. `check_volume_spike(symbol)` — session-cumulative check

If a block trade is detected, the volume spike check is skipped entirely for that trade cycle. This is not a bug — a block trade is a superset signal. Note that `check_short_dated_otm()` and `check_skew_shift()` are **not called from `process_trade()`**. They exist as public methods that the caller is expected to invoke separately (or not at all).

**Trade side from the exchange aggressor.** `OptionTrade` now carries an optional `aggressor` field, and its `trade_side` property returns that aggressor (`BUY` / `SELL`) when present, falling back to the bid/ask midpoint inference only when it is `None`. The live Rithmic/NATS feed populates `aggressor` from key 7 of the trade tick (`1=BUY`, `2=SELL`), so events on that feed carry a real side and `UOASignalProvider._infer_directional_bias()` produces directional conviction instead of `NEUTRAL`.

### Volume Spike Scoring

`check_volume_spike()` computes `volume_ratio = state.session_volume / state.adv` and maps it to a `Severity` via `_classify_volume_severity()`:

| Threshold | Severity |
|---|---|
| ≥ 1.5× ADV | LOW |
| ≥ 9× ADV | MEDIUM |
| ≥ 25× ADV | HIGH |
| ≥ 40× ADV | EXTREME |

These multipliers live in `VolumeThresholds` inside `config.py` and can be overridden by passing a custom `UOAConfig` to the detector's constructor. The defaults are tuned for GC options — they are deliberately wide to avoid noise on a relatively low-volume market.

### Block Trade Scoring

`check_block_trade()` uses a two-threshold AND/OR gate. A trade must fail **both** minimums to be rejected:

```python
if trade.size < cfg.min_contracts and trade.premium < cfg.min_premium_usd:
    return None
```

In practice: ≥ 100 contracts **or** ≥ $500,000 premium qualifies. Severity then escalates by premium:
- < $500K → LOW
- ≥ $500K → MEDIUM (2× min)
- ≥ $1M → HIGH (2× min × 2)
- ≥ $10M → EXTREME

Premium is read from `OptionTrade.premium`, which is a computed property: `price * size * 100`. The `* 100` multiplier assumes standard US options contract sizing (100 shares or, for futures options, 100 oz). This is correct for GC options but would be wrong for micro futures options (MGCX) without a config change.

### State Initialisation in `process_quote_update()`

When a `process_quote_update()` call encounters a symbol not yet in `_symbol_states`, it attempts to seed ADV automatically:

```python
if adv == 0.0 and self._adv_fetcher is not None:
    adv = self._adv_fetcher.seed_symbol(symbol)
    self._adv_cache[symbol] = adv
```

This auto-seed only fires if `adv_fetcher` was passed to the constructor. Without it, ADV stays `0.0` and `check_volume_spike()` silently returns `None` for that symbol indefinitely — no error, no log, no detection.

**Design Decision:** Returning `None` from all `check_*` methods rather than raising was chosen to keep the hot path exception-free. Detection logic should never crash the event loop; it should degrade gracefully. The tradeoff is that misconfiguration (like a missing ADV fetcher) is invisible without explicit monitoring.

**Assumptions:** The detector assumes `OptionTrade.expiry` is timezone-aware or is treated as UTC when it isn't. `_calculate_dte()` does apply a UTC fallback: `expiry.replace(tzinfo=timezone.utc)`. However, if the feed provides local-timezone expiries (e.g., CME settlement times in US/Central), the DTE calculation will be off by a few hours around midnight UTC, which can cause a contract to show 0 DTE when it actually expires the next business day.

**Warnings & Constraints:** `get_session_summary()` reads `self._events[0].underlying` to set `summary.underlying`. If the session had no events, this returns an empty string — but the method short-circuits before that code only if the `underlying` field itself is empty, not if events is empty. Always check `summary.total_events > 0` before trusting `summary.underlying`.

**Scalability:** `state.trades` grows unbounded within a session — every processed `OptionTrade` is appended. For a busy strike in a volatile session this could be tens of thousands of entries. `reset_session()` clears them, but only at EOD. Consider whether `state.trades` is actually needed at runtime vs. only for post-session analysis.

---

## 15.4 ADVFetcher — Hardcoded Seed ADV vs. Rolling 5-Day Baseline Transition

**File:** `src/booksmart/options/uoa/adv_fetcher.py`

`ADVFetcher` manages the ADV baseline lifecycle. It implements a deliberate two-phase strategy that transitions from a hardcoded seed to a self-computed rolling average as the system accumulates trading history.

### The Bootstrap Problem

There is no free, reliable source of per-strike GC options ADV. The code comment in `config.py` is unusually candid about this:

```python
# >>> This is NOT best practice.  When debugging UOA volume-spike
# >>> severity, check whether this seed is still realistic.
```

The hardcoded seed is `GC_OPTIONS_ADV_SEED_PER_STRIKE = 500` contracts/day, a rough midpoint of the 200–800 range observed for near-ATM GC strikes. This lives in `config.py` alongside `GC_FUTURES_ADV_SEED = 200_000`.

### Phase Transition Logic

`ADVFetcher` tracks `_start_date` (set on the first `fetch_baseline()` call) and monitors `days_of_data`, which is `(date.today() - self._start_date).days + 1`. When `days_of_data >= ROLLING_WINDOW_DAYS` (5), the `_using_rolling` flag flips to `True` and subsequent calls to `fetch_baseline()` route to `_fetch_rolling_baseline()` instead of `_fetch_external_baseline()`. The switch is logged:

```
ADV baseline switched from external source to rolling intraday (5-day)
```

The rolling calculation in `_fetch_rolling_baseline()` filters `_daily_volumes[symbol]` to the last 5 calendar days, sums the volumes, and divides by the count of unique dates — not by 5. This means if you only have 3 days of data in the window (e.g., after a long weekend), the ADV is the 3-day average, not a 5-day padded average.

### Per-Symbol Seeding

`seed_symbol(symbol)` is the lightweight path used by `UOADetector.process_quote_update()` for new symbols encountered at runtime. If rolling data exists for the symbol, it computes an on-the-fly rolling average. Otherwise it returns `GC_OPTIONS_ADV_SEED_PER_STRIKE`. No I/O, no async — it's synchronous by design.

### Recording Session Volumes

`record_session_volumes(symbol_volumes, trade_date)` is the EOD method that feeds the rolling calculation. It takes a `{symbol: volume}` dict (sourced from `UOADetector.get_session_volumes()`) and calls `record_daily_volume()` for each. Duplicates for the same date are silently dropped. Historical data beyond 10 days (2× the rolling window) is pruned automatically.

`HardcodedADVSource` satisfies the `ADVDataSource` protocol but `fetch_adv()` deliberately returns `{}` — the hardcoded seed is applied per-symbol at `seed_symbol()` time, not batch-fetched. This makes `HardcodedADVSource` a no-op in the external fetch path and means `_fetch_external_baseline()` with the default source will always get an empty dict and fall through to the fallback cache (or an empty baseline on first run).

**Design Decision:** The rolling-over-hardcoded approach was chosen because external ADV data sources for CME options are either expensive (DataMine), rate-limited (Barchart free tier), or stale (end-of-previous-day). Self-recording and self-computing a rolling average is more reliable for intraday comparisons, even if it takes 5 days to bootstrap.

**Assumptions:** `_parse_option_symbol()` assumes all symbols start with `"OG"` (GC options on CME). Any non-OG symbol silently returns `None` from the parser and is excluded from the `ADVBaseline.strikes` dict. If you add a second underlying (e.g., silver options, `SO`), its ADV will never appear in the baseline and detection will silently fail for all its strikes.

**Warnings & Constraints:** `_start_date` is set once at the first `fetch_baseline()` call and never reset. If the process restarts after 3 days of operation, `_start_date` resets too and the system re-enters the hardcoded seed phase — even though `_daily_volumes` would be re-populated immediately if they were persisted to disk. Currently, `_daily_volumes` is in-memory only. A process restart loses all rolling history and restarts the 5-day clock.

**Scalability:** `_daily_volumes` is a `defaultdict(list)` with `(date, volume)` tuples. With 5,000 symbols and 10 days of history, that's 50,000 tuples — trivial. The pruning at `ROLLING_WINDOW_DAYS * 2` keeps it bounded.

---

## 15.5 UOASignalProvider — Real-Time Alert Broadcasting and AI Context Formatting

**File:** `src/booksmart/options/uoa/signal_provider.py`

`UOASignalProvider` is the consumer side of the pipeline. It subscribes to `UOAEvent` on the `EventBus`, applies severity filtering and rate limiting, formats events into `UOAAlert` structs, and dispatches them to registered handlers.

### Lifecycle

```python
provider = UOASignalProvider(event_bus, rate_config)
provider.on_alert(my_handler)     # register one or more handlers
provider.start()                  # subscribe to EventBus
# ...
provider.stop()                   # unsubscribe
```

`start()` is idempotent — calling it twice has no effect. `stop()` is likewise idempotent.

### Alert Routing: `_should_alert()`

The severity → alert decision is hardcoded:

| Severity | Alert behaviour |
|---|---|
| EXTREME | Always alerts, no rate limit |
| HIGH | Always alerts, 60s cooldown per symbol |
| MEDIUM | Only during active killzone (if `killzone_filter=True`), 5-minute cooldown |
| LOW | Never alerts |

The killzone state is external — it must be pushed in by the main event loop via `set_killzone_active(active, killzone_name)`. The provider itself does not know what a killzone is or when one starts; it just responds to the flag. If `killzone_filter=False` is passed at construction time, MEDIUM events alert regardless of killzone state.

### Rate Limiting

Rate limit keys are `f"{event.symbol}:{event.severity.value}"` — per-symbol, per-severity. This means an EXTREME event on OGUJ6C2800 does not affect the rate limit for a HIGH event on the same symbol. Each severity bucket is tracked independently.

`_passes_rate_limit()` checks elapsed seconds against `RateLimitConfig`:
- `low_medium_cooldown_sec = 300` (5 min)
- `high_cooldown_sec = 60` (1 min)
- EXTREME: no check, always passes

The rate limit dictionary (`_state.last_alert_time`) grows indefinitely within a session. Each unique `symbol:severity` key is added but never pruned. For a chain with 500 active symbols and 4 severity levels, that's a potential 2,000 dict entries after a busy session — not a problem, but worth knowing.

### Directional Bias Inference

`_infer_directional_bias()` applies basic options directional logic:

```
Call BUY  → BULLISH
Call SELL → BEARISH
Put BUY   → BEARISH
Put SELL  → BULLISH
Unknown   → NEUTRAL
```

Since snapshot-derived events always have `TradeSide.UNKNOWN`, they will always return `"NEUTRAL"` here. The AI context and Telegram messages will never express directional conviction for snapshot-path events.

### Conviction Weighting

`_calculate_conviction()` computes a `0.0–1.0` float by starting from a severity base weight and adding bonuses:

- `volume_vs_adv >= 5.0`: +0.10
- `volume_vs_adv >= 3.0`: +0.05
- `dte <= 7`: +0.10
- `dte <= 14`: +0.05

The result is capped at `1.0`. EXTREME severity starts at `0.9`, so an EXTREME event with `5× ADV` and `≤ 7 DTE` scores `min(1.0, 0.9 + 0.1 + 0.1) = 1.0`.

### AI Context Formatting

`format_for_ai_context(events)` renders the top 10 most severe recent events into a Markdown block for LLM prompt injection. Each line follows the pattern:

```
- [SEVERITY] SIGNAL_TYPE: option_type side $strike Nd ($premiumK, Nx ADV) → BIAS
```

A summary line with call/put event counts and the call/put premium ratio is appended at the bottom. This method is called by the signal generation layer when building the AI market brief context for a given killzone window.

`get_directional_summary(minutes)` is a higher-level aggregation method that returns a dict with `bullish_count`, `bearish_count`, `net_bias`, and `confidence`. Confidence is computed as a combination of count dominance and premium dominance — both must agree for a non-zero confidence score.

**Design Decision:** Registering handlers via `on_alert()` rather than subclassing was chosen to keep the provider composable. Multiple handlers (Telegram, AI context queue, logging) can coexist without any of them knowing about each other.

**Warnings & Constraints:** Exceptions in alert handlers are caught and logged but do not propagate. If your Telegram handler is silently failing, you won't know unless you monitor the logger at WARNING level. The provider logs `"Error in UOA alert handler"` via `logger.exception()` but does not increment any counter or raise.

**Scalability:** `_state.recent_events` is pruned to `max_recent_events` (default 100) entries via `_prune_recent_events()`. At 10× event volume, the prune happens more frequently but remains O(n) — it slices the list rather than popping from the front, so it allocates a new list on every prune. Under very high event rates, consider using `collections.deque(maxlen=100)` instead.

---

## 15.6 Degraded Mode — What Is Missing Without Individual Trade Data and Why

The snapshot adapter explicitly documents which signals are impossible to compute without individual trade data, via `get_unsupported_signals()`:

```python
def get_unsupported_signals(self) -> list[str]:
    return ["BLOCK_TRADE", "SHORT_DATED_OTM", "SKEW_SHIFT"]
```

Here is the precise reason each signal is unavailable and what it would take to recover it:

### BLOCK_TRADE

Block trades require knowing the **size of a single transaction**. A snapshot provides only cumulative session volume at a point in time. If 500 contracts trade as a single block at 10:15, the snapshot at 10:20 shows session volume increased by 500 — but it is indistinguishable from 500 separate 1-lot trades or 50 ten-lot trades. You cannot reverse-engineer the constituent trade sizes from a volume delta.

**Recovery path:** Subscribe to the CME trade feed (e.g., via Rithmic TOrderBusFeedHelper or a tape reader) to receive individual execution reports. Each report carries size; large single-report fills qualify as blocks.

### SHORT_DATED_OTM

Short-dated OTM detection (`check_short_dated_otm()` in `UOADetector`) requires both DTE and delta to be evaluated **per trade** — specifically, the method gates on `trade.delta is not None and abs(trade.delta) > cfg.max_delta`. While DTE is computable from the snapshot's expiry field, delta is not provided by Rithmic BBO quotes. The snapshot adapter's `_classify_moneyness()` uses a strike/spot fallback, but that approximation is too coarse for the tight OTM gate (`max_delta = 0.30`). More importantly, `check_short_dated_otm()` is only invoked from `process_trade()` — it is never wired into the snapshot adapter's path at all, even with a delta approximation.

**Recovery path:** Either obtain a real-time options pricer to compute delta from snapshot data (requiring spot price, IV, and rates), or wait for individual trade data that carries delta.

### SKEW_SHIFT

Skew shift detection requires an IV surface — specifically, the 25-delta put IV and 25-delta call IV over a rolling history (`record_skew_snapshot()`). Rithmic BBO quotes carry bid/ask but not IV. Computing IV requires solving the Black-Scholes inversion (bisection or Newton-Raphson) from mid-price, which requires accurate spot price, risk-free rate, and dividend yield. Even if implemented, the snapshot timing (not trade-time) would make the IV series noisy.

**Recovery path:** Subscribe to a dedicated IV surface feed (CME DataMine IV data, or a pricing service) and call `UOADetector.record_skew_snapshot()` at a regular interval independently of the trade/snapshot path.

### Impact on Downstream Consumers

Both `UOASignalProvider._infer_directional_bias()` and `UOASummaryGenerator._calculate_bias()` depend on `TradeSide` being `BUY` or `SELL` to assign directional conviction. In degraded mode, all events carry `TradeSide.UNKNOWN`, so:
- `_infer_directional_bias()` always returns `"NEUTRAL"`
- `format_for_ai_context()` renders every event as neutral
- `get_directional_summary()` reports `net_bias = "NEUTRAL"` with `confidence = 0.0`
- `UOASummaryGenerator._calculate_bias()` receives `net_premium = 0.0` (because `premium_sign = 0.0` for `UNKNOWN` trades) and defaults to `PositioningBias.NEUTRAL`

The AI briefing will see UOA activity but never express directional bias from it. This is correct degraded behaviour — reporting false directional signals would be worse than reporting none.

---

## 15.7 End-of-Day Volume Recording and Session Reset Scheduler Jobs

Two scheduled operations must run at the end of each trading session to keep the rolling ADV baseline accurate and the detector state clean.

### 1. Volume Recording — `ADVFetcher.record_session_volumes()`

This call feeds the rolling ADV calculation. It must happen **after** the session closes and **before** `UOADetector.reset_session()` clears the in-memory volumes. The correct call sequence is:

```python
# End of session — correct order
symbol_volumes = detector.get_session_volumes()       # pull before reset
adv_fetcher.record_session_volumes(symbol_volumes)    # persist to rolling store
detector.reset_session()                              # clear session state
```

`get_session_volumes()` returns `{symbol: session_volume}` for all symbols where `session_volume > 0`. The `record_session_volumes()` method internally calls `record_daily_volume()` for each entry, which appends a `(date, volume)` tuple to `_daily_volumes[symbol]` and prunes entries older than 10 days.

**Warning:** If this call is skipped for even one session, that session's volume is permanently lost from the rolling calculation. After 5 sessions with complete data the system will switch to rolling mode with potentially one fewer data point than expected. After a process restart with no persistence, all accumulated rolling data is lost and the 5-day clock resets.

### 2. Session Reset — `UOADetector.reset_session()`

`reset_session()` clears `self._events`, resets `state.session_volume = 0` and `state.trades = []` for every tracked symbol, and records a new `_session_start` timestamp. It does **not** clear `_symbol_states` entries, `_adv_cache`, or `_skew_history`. This is intentional — ADV baselines and skew history should persist across sessions.

The snapshot adapter has its own complementary reset: `UOASnapshotAdapter.reset()`. This one **does** clear everything including `_adv_cache` and `_warmup_state`. If you call `reset()` on the snapshot adapter at EOD, all ADV baselines and warmup progress are wiped — you'll re-enter warmup mode on the next session's first snapshot for every symbol. Call `set_adv(symbol, adv)` to pre-populate after reset if you have ADVFetcher data available.

### 3. UOASignalProvider State — `clear_state()`

`UOASignalProvider.clear_state()` replaces `_state` with a fresh `UOASignalProviderState()`, clearing `recent_events`, `last_alert_time`, and `event_counts`. This is the session-boundary cleanup for the signal provider. If you do not call it, rate limit timestamps from the previous session persist into the next — which means the first `HIGH` alert of a new session will be suppressed if the same symbol triggered a `HIGH` alert in the last 60 seconds of the prior session. This is an edge case but is worth handling explicitly in the scheduler.

### Recommended Scheduler Sequence

For a market that closes at 17:00 CT (CME settlement), the scheduled jobs should run in this order:

```
17:00 CT  — Feed disconnects / snapshot stream stops
17:05 CT  — record_session_volumes() + reset_session()
17:05 CT  — provider.clear_state()
17:06 CT  — adv_fetcher.fetch_baseline() (if re-seeding for next day)
```

The 5-minute buffer after close gives any in-flight snapshots time to process before volume is snapshotted. Running `record_session_volumes()` before `reset_session()` is load-bearing — invert the order and you record zero volumes for everything.

**Scalability:** `record_session_volumes()` is O(n) over the number of active symbols and O(m) over the rolling window size per symbol. At 5,000 symbols with 10 days of history, the pruning loop inside `record_daily_volume()` processes at most 10 entries per symbol — negligible. The EOD job is not a performance concern at any realistic scale.
