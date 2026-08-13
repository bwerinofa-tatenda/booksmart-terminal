# Section 13 — Options Data Providers

> **Scope:** This section covers the three concrete `BaseOptionsFeed` implementations (`CboeOptionsFeed`, `NatsOptionsFeed`, and `ReplayOptionsFeed`) and the configuration layer that supports them. It also covers `OptionsProviderError` and its recovery semantics.

---

## 13.1 CBOE Index Options Feed (`cboe_feed.py`): Endpoint, Basis Translation, Polling Cadence, Session Window

**File:** `src/booksmart/options/feeds/cboe_feed.py`

`CboeOptionsFeed` polls the CBOE delayed-quotes JSON payload (`…/delayed_quotes/options/{ticker}.json`) for the index chain named by the active product's `CboeIndexOptionsSpec`: `_SPX` for ES, `_NDX` for NQ. The payload is delayed by about 15 minutes and carries vendor Greeks (delta, gamma, IV), so `provides_greeks()` returns `True` and the engine does not recompute them.

The feed serves the `OptionsEngine` analytics path only, which is GEX, walls, zero-gamma and hedging pressure. It never reaches the UOA detector. ES/NQ UOA comes from CME options-on-futures trade prints through a separate Rithmic tap, which is a second `NatsOptionsFeed` built by `create_uoa_tap_feed()` in `feeds/factory.py`.

### Endpoint Configuration

The adapter is endpoint-agnostic. No live URL is baked into the code. `_create_cboe_feed()` reads two variables:

| Variable | Required | Effect |
|---|---|---|
| `CBOE_BASE_URL` | No | Base URL of the delayed-quotes host. The path is appended from `spec.endpoint_path`. |
| `CBOE_API_KEY` | No | Sent as an `Authorization: Bearer` header when non-empty. |

With `CBOE_BASE_URL` unset, `connect()` logs a warning and `_fetch_payload()` returns `None` on every call, so the feed boots in a degraded no-data state rather than guessing a host.

**Warning:** the free CBOE delayed-quotes endpoint's Terms of Service bar automated use. Pointing `CBOE_BASE_URL` at it is an explicit operator acceptance of that risk; the paid endpoint of the same shape is the compliant path. Never commit a live URL to the repository.

### Basis Translation

CBOE quotes index strikes (SPX, NDX). Everything downstream of the feed runs in futures points, so the adapter translates strikes additively before it builds the snapshot:

1. `F0` is the ATM put-call parity forward, `K + C_mid − P_mid`, taken on the nearest 0-DTE or 1-DTE expiry, falling back to the nearest expiry overall.
2. `basis` is the own-futures price at the payload timestamp minus `F0`.
3. The raw basis joins a rolling window of the last 5 fetches and the median of that window is used. This smooths the skew between the 15-minute-delayed parity leg and the live futures price.
4. The median is clamped to ±3× a carry estimate (`index × (SOFR − dividend yield) × t`) so a single bad parity leg cannot inject a wild basis. The carry inputs are safety bounds, not product calibration.
5. Every strike gets `+ basis`.

The own-futures price source is not resolved by the factory. `main.py` injects it after construction with `set_futures_price_source(feed.latest_bbo_mid)`. Without that injection every snapshot resolves as stale.

`spot_source` is `"live"` only when both legs are fresh, meaning a valid ATM call and put on one strike, and a futures price no older than `spot_stale_seconds` (env `OPTIONS_SPOT_STALE_SECONDS`, default 300). Otherwise it is `"stale"` and `OptionsEngine.run()` skips the whole cycle, so nothing is persisted or broadcast, rather than pricing GEX off a frozen spot.

### Polling Cadence

`is_streaming()` returns `False`, so `main.py` registers an APScheduler interval job (`job_id="options_fetch"`) that calls `OptionsEngine.run()`. The interval is `OptionsEngineConfig.fetch_interval_min`, resolved env-first: `OPTIONS_FETCH_INTERVAL_MIN` beats the analysis template's `options_engine.fetch_interval_min`, which beats the field default of 20 minutes. The spec's own `poll_minutes` (10 for both ES and NQ) is passed to the feed constructor but the scheduler is what actually drives the cadence.

The job also carries a phase offset, taken from the template's `fetch_phase_offset_min`. ES and NQ come up from one `compose up`, so both added `options_fetch` in the same second and every fire landed on the same instant. The CBOE run is a multi-minute GIL-bound compute, and the two products computing together starved the NATS read path badly enough for the server to cut the feed.

`CboeOptionsFeed.stream()` yields nothing and returns immediately. It exists only to satisfy the `BaseOptionsFeed` interface.

### Session Window

Two predicates, both driven by `spec.rth_only` and both DST-aware through `ZoneInfo("America/New_York")`:

| Predicate | `rth_only=True` (NQ, `_NDX`) | `rth_only=False` (ES, `_SPX`) |
|---|---|---|
| `is_market_open()` | 09:30 to 16:15 ET, weekdays | any weekday (near-24×5 GTH) |
| `is_poll_window_open()` | 09:15 to 16:30 ET, weekdays | any weekday |

`main.py` wraps the scheduled job in an `is_poll_window_open()` check **only** for a CBOE feed whose `rth_only` is `True`, because an off-hours NDX poll is wasted. The practical consequence is that NQ's options dimension has no fresh data overnight or at the weekend, while ES's polls all week.

**Warning:** the analytics chain is an index chain, not options on the futures contract the rest of the pipeline trades. The basis translation is what lines the strikes up with ES/NQ price levels, and it depends on a futures price the feed does not own. A missing or stale futures leg does not produce shifted levels, it produces `spot_source="stale"` and no output at all.

---

## 13.2 NATS Options Feed (`nats_options_feed.py`) — Real-Time GC Options Chain via NATS

**File:** `src/booksmart/options/feeds/nats_options_feed.py`

`NatsOptionsFeed` subscribes to the C# bridge's options BBO **and trade** streams via NATS. The bridge publishes per-symbol BBO updates to `rithmic.options.bbo.{token}.{exchange}` and trade prints to `rithmic.options.trade.{token}.{exchange}` (e.g. `rithmic.options.bbo.OGQ6_C2650.COMEX`). This feed collects quote and trade updates, assembles BBO into `OptionsChainSnapshot` objects with debouncing, and forwards each parsed trade — carrying the exchange-reported aggressor — to an optional trade callback that drives live UOA detection (see Section 15).

### Rithmic / NATS Feed Flow (templates 109 / 105)

The whole-chain path uses two Rithmic templates, both proxied by the bridge:

1. **Discovery (template 109, `SearchSymbols`).** `_discover_listed_options()` sends one `list_options` command carrying the GC `underlying` contract (which keeps the reply subject `rithmic.options.discovered.{contract}.{exchange}` unchanged) plus two complementary code lists. `option_contracts` (monthly OG codes) is derived by `_candidate_option_contracts()` from the front two GC futures contracts via `GCContractCalendar().get_contract_chain(date.today(), 2)` (e.g. `GCQ6` → `OGQ6`); serial-month OG codes are out of scope. `option_products` (the weekly product codes from `weekly_option_products`) is supplied separately. The bridge runs a CONTAINS 109 search per monthly code and a narrow product-code-filtered 109 search per weekly code (see Section 13.2.1), merges and dedupes the results, and publishes the merged instrument list back on the discovered subject. Each instrument carries its real `expiration` and `product_code`, which `_populate_expiry_map()` records into `_expiry_by_root` keyed by option root (e.g. `"OGQ6"`, `"G1RM6"`).

2. **Subscription (template 105, `MarketDataUpdateByUnderlying`).** Instead of one subscribe per symbol, `_do_subscribe_chain()` sends one `subscribe_options_underlying` command **per distinct option root** among the matched symbols. The GC futures underlying is resolved by `_underlying_for_root(root, expiry)` = `GCContractCalendar().get_front_month(expiry.date()).symbol` (see Section 13.2.1), and `expiration_date` is taken from `_expiry_by_root` (a root with no known expiry is skipped with a warning). A single 105 subscription streams BBO, trades and open interest for the whole chain. The feed then NATS-subscribes both the BBO and trade subjects of each matched symbol (`_on_option_bbo` / `_on_option_trade` callbacks). `on_contract_roll()` and `disconnect()` send one `unsubscribe_options_underlying` per active root and clear `_expiry_by_root`.

### 13.2.1 Weekly GC Option Products, Symbology, and Discovery Rules

The monthly OG chain (3rd-Friday expiration) is joined by the **weekly full-size GC option families**, live-probed 2026-06-04 and frozen in `scripts/weekly_probe_results.json`. There are **25 weekly product codes** across five weekday families:

| Family | Expiry weekday | Product codes |
|---|---|---|
| Friday | Friday | `OG1`, `OG2`, `OG3`, `OG4`, `OG5` |
| Monday | Monday | `G1M`, `G2M`, `G3M`, `G4M`, `G5M` |
| Tuesday | Tuesday | `G1T`, `G2T`, `G3T`, `G4T`, `G5T` |
| Wednesday | Wednesday | `G1W`, `G2W`, `G3W`, `G4W`, `G5W` |
| Thursday | Thursday | `G1R`, `G2R`, `G3R`, `G4R`, `G5R` |

Out of scope (excluded from the allow-list): micro weeklies (`1FG`/`1MG`/`1WG`…), the `L01`–`L31` "Gold Short-Term Options" dailies, `ECG*` / `ECGC` event contracts, and the `0OG` / `0GC` test products.

**Root grammar.** A weekly root is `product + month_code + year_digit` and is **always 5 characters** (monthly OG roots are 4). The spaced symbol form is `"G1RM6 C3250"` / `"OG1M6 P5755"`. Examples: `G1RM6` = `G1R` + `M` + `6` (expiry 2026-06-04); `OG1M6` = `OG1` + `M` + `6` (expiry 2026-06-05). The week digit is `product[2]` for the `OG{w}` Friday family and `product[1]` for the `G{w}{D}` families. `parse_option_symbol()` returns `is_weekly=True` and the extracted `week` for these roots.

**Narrow per-product search rule.** Weekly discovery runs **one narrow template-109 search per product**: `search_text=code` **and** `product_code=code` (proto field 100749) **and** `instrument_type=2` **and** the exchange. This is mandatory — a broad CONTAINS `"OG"` search returns the unrelated `0OG` test products and, worse, gets the Rithmic session **killed with a 1011 permission-denied**. Discovery searches must never be widened. (Monthly OG codes still use a CONTAINS search; only the weekly codes carry the `product_code` filter.)

**Underlying rule.** Split by root length (`_underlying_for_root`): a **4-char monthly root** maps to its embedded settlement contract — `OGQ6` → `GCQ6` (`"GC" + root[2:]`, date-independent). A **5-char weekly root** settles into the underlying of the **first monthly OG expiry on/after its own expiry** (CME listing rule), anchored to the real monthly expiries discovery seeds into `_expiry_by_root` — e.g. every weekly expiring on/before 2026-07-28 (the OGQ6 expiry) anchors to `GCQ6`; the first weekly after it anchors to `GCV6`. The front-month calendar (`get_front_month(expiry)`) is only the no-monthlies fallback: its liquidity roll drops GCQ6 on 2026-06-30, so it would mis-anchor both the late-July monthly (→ `GCV6`) and any weekly expiring in the back half of a monthly window. Live verification (2026-06-04): `GCQ6` streamed both weekly families (`OG1M6`, `G1RM6`).

**DTE filter.** `_filter_discovered_options()` applies a per-product calendar-date cap: `weekly_max_days_to_expiry` (default **14**) when the instrument's `product_code` is in `weekly_option_products`, otherwise `max_days_to_expiry` (default **75**). The floor is **DTE ≥ 0**: a `DTE == 0` (0DTE) chain is kept all day (0DTE is a headline feature), and only expired roots (`DTE < 0` — they remain searchable on Rithmic) are dropped. `_resolve_expiry()` stays discovery-map-first so weeklies never reach the monthly third-Friday fallback.

**Configuration.** Both lists and the weekly cap are `RithmicOptionsConfig` fields (env prefix `RITHMIC_`):

| Field | Env var | Default |
|---|---|---|
| `weekly_option_products` | `RITHMIC_WEEKLY_OPTION_PRODUCTS` | the 25 weekly codes above |
| `weekly_max_days_to_expiry` | `RITHMIC_WEEKLY_MAX_DAYS_TO_EXPIRY` | `14` |
| `option_products` | `RITHMIC_OPTION_PRODUCTS` | `["OG"]` (monthly) |
| `max_days_to_expiry` | `RITHMIC_MAX_DAYS_TO_EXPIRY` | `75` |

**Event-contract co-streaming (informational).** A template-105 `(underlying, expiration)` subscription also streams gold **Event Contract** products that share that expiry (`ECG10`/`ECG11`/`ECG13`/`ECG15`/`ECG16`/`ECGC`, root grammar `ECG10M604` = product + month + year + **day**). These never enter discovery (the narrow searches do not match them) and the feed subscribes per-symbol subjects, so they require no app-side handling — the impact is bridge bandwidth only (≈2,900 frames in an 18s probe window).

### MessagePack Format

Each NATS message is a MessagePack-encoded `NormalizedTick`. BBO ticks are `type=2`; trade ticks are `type=1`. The feed consults the BBO subset (keys 0–4 + 9–12) plus key 24 (open interest) for BBO, and the trade subset (keys 0–8) plus key 24 for trades; the MBO and MBP key ranges (13–23) are zero-valued for option ticks and ignored.

```python
_K_SYMBOL = 1        # Option symbol string (raw, e.g. "OGQ6 C2650")
_K_EXCHANGE = 2      # Exchange string
_K_SSBOE = 3         # Seconds since BOE
_K_USECS = 4         # Microsecond component
_K_TRADE_PRICE = 5   # Trade price (trade ticks)
_K_TRADE_SIZE = 6    # Trade size (trade ticks)
_K_AGGRESSOR = 7     # Aggressor: 1 = BUY, 2 = SELL
_K_TRADE_VOLUME = 8  # Cumulative session volume (trade ticks)
_K_BID_PRICE = 9     # Best bid price
_K_BID_SIZE = 10     # Best bid size
_K_ASK_PRICE = 11    # Best ask price
_K_ASK_SIZE = 12     # Best ask size
_K_OPEN_INTEREST = 24  # Open interest (from the dedicated OI carrier)
```

For the canonical full key table including MBO and MBP fields, see Section 29.3.

`OptionQuote` is frozen, so both handlers rebuild the cached quote rather than mutate it — and each carries the prior `volume` / `open_interest` / `last` forward so a BBO update never wipes values populated by the trade stream. Open interest arrives on its own Rithmic template (158), which the bridge emits as a BBO-typed tick with bid/ask `0/0`; in that case `_on_option_bbo` carries the prior bid/ask forward and merges the new OI. The trade handler treats key 8 as cumulative session volume when present, otherwise accumulates locally from trade sizes.

### Symbol Parsing

Live Rithmic GC option symbols are **spaced**: `"OGQ6 C2650"` — a root token, a space, then a `C|P` + integer-strike token. `parse_option_symbol()` in `config.py` accepts three forms, all yielding the same additive shape (month, year digit, option type, strike, `is_weekly`, `week`):

- monthly spaced `"OGQ6 C2650"` — a 4-char `OG` + month-code + year-digit root;
- monthly compact `"OGJ6C2800"` — the legacy form, monthly-only;
- weekly spaced `"OG1M6 P5755"` / `"G1RM6 C3250"` — a 5-char root = product + month-code + year-digit (see Section 13.2.1 for the weekly grammar). Weekly roots are recognised **only** in the spaced form.

Both option handlers (`_on_option_bbo`, `_on_option_trade`) and `_populate_expiry_map()` accept a symbol by parse success rather than an `OG` prefix test (the Monday–Thursday weekly roots do not start with `OG`), and set `is_weekly` on the rebuilt `OptionQuote` from the parse result (structural rule: a 5-char root is weekly). The bridge parses the same spaced symbol during 109 discovery (`SubscriptionManager.TryParseOptionSymbol`), deriving put/call and strike. The `calculate_strike_range()` helper computes which strikes to keep based on the current spot price (±`strike_range` ticks from ATM).

`max_days_to_expiry` defaults to **75** calendar days so the front monthly chain (OGQ6 at ~54 DTE) is not blanked by the DTE filter; weekly chains use the tighter `weekly_max_days_to_expiry` (default **14**, see Section 13.2.1).

### Shared NATS Connection

`NatsOptionsFeed` accepts a `shared_nats_client` parameter. When the main feed mode is NATS (i.e. `NatsFeed` is active), `main.py` passes `feed.nats_client` to `NatsOptionsFeed` before calling `options_feed.connect()`. This means both feeds share a single NATS TCP connection rather than opening two separate connections to the same broker.

```python
# main.py pattern
if isinstance(options_feed, NatsOptionsFeed) and hasattr(feed, "nats_client"):
    options_feed.set_shared_client(feed.nats_client)
await options_feed.connect()
```

**Assumptions:** The broker must be the same NATS instance serving both futures and options subjects. In Docker Compose, both point to `nats://nats:4222`. If the options feed is deployed with a different NATS URL than the futures feed, the shared-client optimization must be disabled by not calling `set_shared_client()`.

### Debounce Logic

Individual BBO updates arrive fast during active option markets. Assembling a full chain snapshot on every tick would be expensive. The feed uses a short debounce window: after each incoming BBO update, it waits a configurable number of milliseconds before emitting a snapshot. This batches rapid quote updates for the same expiry into a single snapshot event.

**Scalability:** At 1,000 active GC option symbols (20 strikes × 50 expirations), each subscription message routes through the same NATS callback. The `_quotes` dict keyed by symbol handles arbitrary chain depth. Memory usage grows linearly with chain size but is bounded by the number of active symbols subscribed, which is controlled by `calculate_strike_range()`.

---

## 13.3 `OptionsProviderError`: Failure Handling and Degraded Startup

**Files:** `src/booksmart/options/feeds/factory.py` (where it is defined and raised), `src/booksmart/options/startup.py` (where it is caught)

`OptionsProviderError` is the only options-feed exception. It has no subclasses. It covers every feed-creation failure: an unknown provider name, an options spec that does not match the requested provider, and anything a feed constructor raises.

`create_options_feed()` raises it directly for an unknown provider name:

```python
raise OptionsProviderError(
    f"Unknown options provider: {selected_provider}. "
    f"Valid options: 'rithmic', 'cboe'"
)
```

`_create_cboe_feed()` raises it when the active product's options arm is not a `CboeIndexOptionsSpec`, and both provider branches wrap any constructor exception in it.

**Recovery pattern.** `initialize_options_feed()` is the only caller that catches it. On failure it logs a warning, records the unavailable status for the monitoring surface, and returns `None`:

```python
try:
    feed = create_options_feed(provider=provider, config=options_settings, **extra)
    logger.info("Options feed created: provider=%s", provider)
    return feed
except OptionsProviderError as exc:
    logger.warning(
        "Options feed startup failed for provider=%s: %s. "
        "Continuing in degraded mode without options feed.",
        provider,
        exc,
    )
    set_options_status(False, build_options_unavailable_message(provider, str(exc)))

return None
```

Startup then continues with `options_feed=None`. `OptionsEngine.run()` returns on its first check (`if not self.feed`), producing no output and no error noise. GEX, hedging pressure and the options dimension are unavailable; trades, delta and absorption still function.

**The constructors are lazy, so a clean creation proves nothing about reachability.** `_create_nats_options_feed()` does not open the NATS connection, and `_create_cboe_feed()` does not contact the CBOE endpoint. Both defer the network to `connect()` and to the first fetch. This is intentional: the main process starts and logs a clean error instead of crashing at construction time. It also means a feed that was created without raising can still have no data source behind it.

---

## 13.4 Replay Options Feed (`replay_feed.py`) — Historical Testing

**File:** `src/booksmart/options/feeds/replay_feed.py`

`ReplayOptionsFeed` reads JSONL files produced by `record_gc_options.py` (in `scripts/`) and replays them at configurable speed. It is used for:

- Validating UOA detection against historical chain data
- Running the full options pipeline in CI without API credentials
- Stress-testing GEX computation against large recorded chains

The recording format is one JSON object per line, each representing a complete `OptionsChainSnapshot`. The `speed` parameter scales the inter-snapshot delay (e.g. `speed=10.0` plays back 10× faster than real time).

**Assumptions:** The recording file must have been produced from the same version of `OptionsChainSnapshot` schema. Field additions in newer versions will be silently ignored; field removals will cause `KeyError` during replay. The `loop=True` mode replays the file indefinitely — useful for extended integration test runs but will produce stale timestamps after the first pass.

**Warning:** `ReplayOptionsFeed.provides_greeks()` returns `True` if the recorded data contains non-null `delta` / `gamma` fields, and `False` otherwise. This mirrors whether the original recording came from a source that supplies Greeks (CBOE) or from NATS (which does not). The engine will call `GreeksCalculator` appropriately. Do not hard-code the return value without checking the recording source.
