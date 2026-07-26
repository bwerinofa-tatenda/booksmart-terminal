# Section 13 — Options Data Providers

> **Scope:** This section covers the three concrete `BaseOptionsFeed` implementations — `OICOptionsFeed`, `NatsOptionsFeed`, and `ReplayOptionsFeed` — and the authentication and configuration layer that supports them. It also covers the error hierarchy (`OptionsAuthConfigError`, `OptionsProviderError`) and their recovery semantics.

---

## 13.1 OIC / iVolatility Feed (`oic_feed.py`) — Authentication, Polling Cadence, Session Window

**File:** `src/booksmart/options/feeds/oic_feed.py`

`OICOptionsFeed` polls the iVolatility private API (`private-authorization.ivolatility.com`) for GLD (SPDR Gold ETF) options chain data. It operates on equity market hours (09:30–16:00 ET, weekdays only) and provides pre-computed Greeks (delta, gamma, IV) from iVolatility's own models.

### Authentication

Two auth paths are supported:

1. **Static bearer token** — if `OIC_BEARER_TOKEN` is set, `_get_token()` returns it directly without any HTTP call. This is the preferred production mode: obtain the token once, store it in `.env`, rotate as needed.

2. **Email/password login** — `OICAuth` performs a POST to the iVolatility login endpoint and caches the token for the session. The `auth.py` module handles this flow and retries on 401 responses by refreshing the token.

**Design Decision:** The static-token path was added after experiencing iVolatility login throttling during development. When the login endpoint returns `429`, the entire polling cycle fails. Caching a long-lived bearer token bypasses the login endpoint entirely.

```python
if self._static_token:
    self._auth = None          # No OICAuth object needed
else:
    self._auth = OICAuth(...)  # Will login on first call
```

### Polling Cadence

The default poll interval is 20 minutes (`poll_interval_minutes=20`). This is a deliberate trade-off: iVolatility data is delayed by approximately 15 minutes during equity hours, so refreshing more frequently wastes API quota without improving data freshness. Operators may lower this to 10 minutes for improved responsiveness near session open/close, but below 5 minutes risks rate-limiting.

The `_poll_loop()` internal task runs until `disconnect()` is called. It enqueues each fetched `OptionsChainSnapshot` into `_snapshot_queue`, which `run_stream()` yields to callers.

### Session Window

`OICOptionsFeed` checks equity market hours before each poll:

```python
ET_TZ = ZoneInfo("America/New_York")
# Polls only during 09:00 – 16:10 ET, weekdays
```

Outside equity hours, the poll returns the most recently cached snapshot rather than making an API call. This prevents spurious "no data" responses during CME overnight sessions when GLD is not trading.

**Warning:** OIC data is GLD (ETF), not GC (futures). Strike prices differ from GC by the ETF's per-share gold equivalent. The `OptionsEngine` GEX computation uses `spot_price` from the chain, which for OIC will be the GLD ETF price. This is appropriate for GLD-referenced GEX but not for absolute GC price levels. The frontend header shows the GEX regime (BULLISH / BEARISH / NEUTRAL) which is directional and not affected by this scale difference.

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

## 13.3 `OptionsAuthConfigError` vs. `OptionsProviderError` — Error Hierarchy and Recovery

**File:** `src/booksmart/options/feeds/factory.py`

```
OptionsProviderError
    └── OptionsAuthConfigError
```

`OptionsAuthConfigError` is raised when credentials are structurally absent (no token, no email+password). This is an operator configuration problem that cannot be resolved by retrying. The startup sequence in `main.py` catches this and logs a WARNING with the specific missing variable names, then continues startup without options analytics. The system degrades gracefully: GEX, hedging pressure, and UOA are all unavailable but trades, delta, and absorption still function.

`OptionsProviderError` (base class) covers all other initialization failures: invalid provider name, network error during NATS connect, OIC connection refused. These may be transient and warrant a retry with exponential backoff if the system is restarted.

**Recovery Pattern:**

```python
try:
    options_feed = create_options_feed()
    await options_feed.connect()
except OptionsAuthConfigError as e:
    logger.warning("Options disabled: missing credentials — %s", e)
    options_feed = None
except OptionsProviderError as e:
    logger.error("Options feed failed to initialize: %s", e)
    options_feed = None
```

When `options_feed is None`, `OptionsEngine.run()` returns immediately on the first line, producing no output and no error noise.

---

## 13.4 Replay Options Feed (`replay_feed.py`) — Historical Testing

**File:** `src/booksmart/options/feeds/replay_feed.py`

`ReplayOptionsFeed` reads JSONL files produced by `record_gc_options.py` (in `scripts/`) and replays them at configurable speed. It is used for:

- Validating UOA detection against historical chain data
- Running the full options pipeline in CI without API credentials
- Stress-testing GEX computation against large recorded chains

The recording format is one JSON object per line, each representing a complete `OptionsChainSnapshot`. The `speed` parameter scales the inter-snapshot delay (e.g. `speed=10.0` plays back 10× faster than real time).

**Assumptions:** The recording file must have been produced from the same version of `OptionsChainSnapshot` schema. Field additions in newer versions will be silently ignored; field removals will cause `KeyError` during replay. The `loop=True` mode replays the file indefinitely — useful for extended integration test runs but will produce stale timestamps after the first pass.

**Warning:** `ReplayOptionsFeed.provides_greeks()` returns `True` if the recorded data contains non-null `delta` / `gamma` fields, and `False` otherwise. This mirrors whether the original recording came from OIC (provides Greeks) or NATS (does not). The engine will call `GreeksCalculator` appropriately. Do not hard-code the return value without checking the recording source.
