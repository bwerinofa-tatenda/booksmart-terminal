# Section 29 — NATS Feed and C# Bridge

> **Scope:** The `NatsFeed` ↔ C# `rithmic-bridge` integration: wire format, subject routing, command channel, health tracking, and the shared NATS connection pattern. For the C# bridge internals (Rithmic protocol handling, reconnect policy, heartbeat manager), see Section 4. For the options-specific subject and feed (`NatsOptionsFeed`), see Section 13.

---

## 29.1 Architecture Overview — C# Sidecar + NATS + Python

The live market data pipeline has two processes connected by NATS:

```
Rithmic API (WSS + Protobuf)
        │
   C# rithmic-bridge (services/rithmic-bridge/)
        │  publishes MessagePack NormalizedTick + JSON status
        ▼
   NATS (nats://nats:4222)
        │
   Python NatsFeed / NatsOptionsFeed
        │
   EventBus → Indicators / OrderBook
```

The C# bridge handles the Rithmic WebSocket connection, heartbeat management, and Protobuf deserialisation. It publishes every tick as a MessagePack `NormalizedTick` to typed NATS subjects. Python only speaks NATS — it has no Rithmic protocol knowledge.

---

## 29.2 NATS Subject Routing

| Subject Pattern | Direction | Message Type | Source / Sink |
|---|---|---|---|
| `rithmic.trade.{sym}.{exchange}` | bridge → Python | `NormalizedTick` (Type=1) | C# `NatsPublisher` → Python `NatsFeed` |
| `rithmic.bbo.{sym}.{exchange}` | bridge → Python | `NormalizedTick` (Type=2) | C# `NatsPublisher` → Python `NatsFeed` |
| `rithmic.mbo.{sym}.{exchange}` | bridge → Python | `NormalizedTick` (Type=3) | C# `NatsPublisher` → Python `NatsFeed` |
| `rithmic.mbp.{sym}.{exchange}` | bridge → Python | `NormalizedTick` (Type=4) — full MBP depth snapshot | C# `NatsPublisher` → Python `NatsFeed` |
| `rithmic.options.bbo.{token}.{exchange}` | bridge → Python | `NormalizedTick` (Type=2) — option BBO | C# `NatsPublisher` → Python `NatsOptionsFeed` |
| `rithmic.options.trade.{token}.{exchange}` | bridge → Python | `NormalizedTick` (Type=1) — option trade with aggressor | C# `NatsPublisher` → Python `NatsOptionsFeed` |
| `rithmic.status` | bridge → Python | JSON health dict | C# `StatusPublishLoop` → Python `NatsFeed._on_status_message` |
| `rithmic.command` | Python → bridge | JSON command | Python `NatsFeed.subscribe` etc. → C# `CommandListener` |

`NatsPublisher` routes option ticks to the `rithmic.options.*` subjects rather than `rithmic.bbo.*` / `rithmic.trade.*` using a **structural** predicate, `IsOptionSymbol(symbol)`: the symbol must split on a single space into exactly two tokens, the second being `C` or `P` followed by digits only (e.g. `"OGQ6 C2650"`, `"G1RM6 P4055"`) — matching exactly what `SubscriptionManager.TryParseOptionSymbol` accepts. This replaces an earlier `symbol.StartsWith("OG")` test, which mis-routed the Monday–Thursday weekly roots (`G1RM6`, `G1MM6`, …, which do not begin with `OG`) to the futures subjects; futures symbols such as `GCQ6` carry no space and are unaffected. Both BBO **and** trade ticks are routed: `PublishBboAsync` → `rithmic.options.bbo.*`, `PublishTradeAsync` → `rithmic.options.trade.*`. This separates options flow from futures flow without requiring the Python subscriber to know about the instrument type — `NatsFeed` and `NatsOptionsFeed` subscribe to disjoint subjects by construction.

**Subject-token sanitisation.** Live OG option symbols carry a space (e.g. `"OGQ6 C2650"`), which is an illegal NATS subject token. The subject builders (`NatsPublisher.BboSubject` / `TradeSubject`, both pure statics) replace the space with an underscore via `SanitizeToken`, so the wire subject is `rithmic.options.bbo.OGQ6_C2650.COMEX`. The **payload `Symbol` stays raw** (`"OGQ6 C2650"`); only the subject token is sanitised. `NatsOptionsFeed` mirrors this with `_sanitize_token` when it builds its subscription subjects, and keys its `_quotes` / `_subscribed_symbols` state on the raw symbol.

---

## 29.3 `NormalizedTick` MessagePack Wire Format

**File:** `services/rithmic-bridge/src/Models/NormalizedTick.cs`

`NormalizedTick` is a single C# class with `[MessagePackObject]` and integer `[Key(N)]` attributes. MessagePack serialises it as a 25-element array (keys 0–24). The Python side indexes by integer position with bounds-checked access.

| Key | Field | Type | Used by tick Type | Description |
|---|---|---|---|---|
| 0 | `Type` | byte | _all_ | `1=TRADE`, `2=BBO`, `3=MBO`, `4=MBP` |
| 1 | `Symbol` | string | _all_ | Instrument symbol (e.g., `GCM6`, `OGM6C2400`) |
| 2 | `Exchange` | string | _all_ | Exchange code (e.g., `COMEX`) |
| 3 | `Ssboe` | long | _all_ | Seconds since BOE (Unix epoch from Rithmic) |
| 4 | `Usecs` | int | _all_ | Microsecond component |
| 5 | `TradePrice` | double | TRADE | Last trade price |
| 6 | `TradeSize` | int | TRADE | Last trade size |
| 7 | `Aggressor` | byte | TRADE | `1=BUY`, `2=SELL` |
| 8 | `TradeVolume` | ulong | TRADE | Cumulative session volume |
| 9 | `BidPrice` | double | BBO | Best bid price |
| 10 | `BidSize` | int | BBO | Best bid size |
| 11 | `AskPrice` | double | BBO | Best ask price |
| 12 | `AskSize` | int | BBO | Best ask size |
| 13 | `OrderId` | string | MBO | Exchange-assigned order id |
| 14 | `MboAction` | byte | MBO | `1=NEW`, `2=CHANGE`, `3=DELETE` |
| 15 | `MboSide` | byte | MBO | `1=BUY`, `2=SELL` |
| 16 | `MboPrice` | double | MBO | Order price |
| 17 | `MboSize` | int | MBO | Order size |
| 18 | `SequenceNumber` | ulong | MBO | Per-symbol exchange sequence number |
| 19 | `MbpBidPrices` | `double[]` | MBP | Bid prices per level (index 0 = best) |
| 20 | `MbpBidSizes` | `int[]` | MBP | Bid sizes parallel to `MbpBidPrices` |
| 21 | `MbpAskPrices` | `double[]` | MBP | Ask prices per level (index 0 = best) |
| 22 | `MbpAskSizes` | `int[]` | MBP | Ask sizes parallel to `MbpAskPrices` |
| 23 | `MbpUpdateType` | byte | MBP | `1=CLEAR`, `2=NO_BOOK`, `3=SNAPSHOT_IMAGE`, `4=BEGIN`, `5=MIDDLE`, `6=END`, `7=SOLO` |
| 24 | `OpenInterest` | ulong | BBO (options) | Open interest from the dedicated OI carrier (`0` if absent) |

Key 24 carries option open interest. On this gateway OI does not ride the BBO frame — it arrives on its own Rithmic template (158, `OptionOpenInterest`), so the bridge emits a **BBO-typed tick with only `OpenInterest` populated** (price/size slots zero) and routes it through the OG path to `rithmic.options.bbo.*`. The Python BBO handler merges that OI forward into the rebuilt quote and carries prior bid/ask forward when the incoming BBO is `0/0` (see Section 13.2).

Unused fields for a given tick type are zero-valued (or empty arrays for the MBP slots). The Python deserialiser (`_deserialize_tick` in `nats_feed.py`) reads only the keys relevant to the dispatched event type, so the trailing zero-bytes on a TRADE tick are not a correctness concern.

### MBP depth as a snapshot (`Type=4`)

`Type=4` carries the full top-N MBP snapshot in keys 19–23. Each price/size array pair is the full bid or ask side — index 0 is best. `MbpUpdateType` tells the consumer how to interpret the snapshot:

- `SNAPSHOT_IMAGE` and `SOLO` → replace the entire side.
- `CLEAR` → wipe the book; arrays may be empty.
- `BEGIN`, `MIDDLE`, `END` → multi-message updates (the Python side currently treats each as a complete replace; the begin/middle/end semantics are not exploited but are forwarded unchanged so future consumers can implement chunked-update logic).
- `NO_BOOK` → exchange reports the book is unavailable (maintenance window, halt).

The Python side translates `Type=4` ticks into `OrderBookSnapshot` events that `OrderBook.replace_mbp_levels(...)` consumes (see `main.py:1183-1193`). Indicators that read the order book (`LiquidityHeatmap`, `LiquidityMarker`, `DetectionManager`) re-evaluate after each replace.

**Design Decision:** Integer keys (vs. string keys) reduce per-message size by ~40% for a tick-dense stream. At 50 trades/second × 8 hours, this saves meaningful bandwidth over a long session.

**Warning:** The schema has no version field. Adding a key 25+ is **silent forward-compatibility on the Python side** (existing consumers ignore it) but **silent breakage on the C# side** if the schema is shrunk. Key 24 (`OpenInterest`) was added this way — additive at the tail is wire-safe because older Python consumers simply never index it. Always extend, never reorder.

---

## 29.4 Command Channel — `rithmic.command` JSON Protocol

Python sends JSON commands to the C# bridge on `rithmic.command`. The bridge's `CommandListener` consumes them and forwards to `SubscriptionManager`. Recognised actions:

```json
{ "action": "subscribe",                      "symbol": "GCM6", "exchange": "COMEX" }
{ "action": "unsubscribe",                    "symbol": "GCM6", "exchange": "COMEX" }
{ "action": "list_options",                   "underlying": "GCQ6", "exchange": "COMEX", "option_contracts": ["OGQ6", "OGU6"], "option_products": ["OG1", "G1R"] }
{ "action": "subscribe_options_underlying",   "underlying": "GCQ6", "exchange": "COMEX", "expiration_date": "20260728" }
{ "action": "unsubscribe_options_underlying", "underlying": "GCQ6", "exchange": "COMEX", "expiration_date": "20260728" }
{ "action": "roll",                           "from": "GCM6", "to": "GCN6", "exchange": "COMEX" }
```

The futures `subscribe` form may also include `"data_types": ["trade", "bbo", "mbo"]` to scope which feed types to enable. Defaults to all three when omitted.

### Option commands (templates 109 / 105)

The option path uses Rithmic templates **109 (`SearchSymbols`)** for discovery and **105 (`MarketDataUpdateByUnderlying`)** for whole-chain streaming. The earlier `subscribe_options` / `unsubscribe_options` per-symbol commands and the template-102 discovery path were removed.

- **`list_options`** — discovery. Carries `underlying` (the GC futures contract, which keys the unchanged reply subject `rithmic.options.discovered.{underlying}.{exchange}`) plus up to two complementary code lists. `option_contracts` is the monthly OG codes (e.g. `"OGQ6"`); the bridge runs one CONTAINS template-109 `SearchSymbols` per code. `option_products` is the optional weekly product codes (e.g. `"OG1"`, `"G1R"`); the bridge runs one **narrow product-code-filtered** template-109 search per code (`request.ProductCode = code`, proto field 100749 — see Section 13.2.1 for why weeklies must use the narrow form). At least one of the two lists must be present. The bridge merges both result sets, **dedupes by symbol**, and publishes the merged `DiscoveredOptionsPayload` (including each instrument's `product_code` and the real per-root `expiration`) back on the discovered subject. `expiration_dates` in the reply is derived from the discovered instruments rather than echoed from the request.
- **`subscribe_options_underlying`** — streams a whole option chain via template 105. Requires `underlying` (the GC futures contract), `exchange`, and `expiration_date` (`YYYYMMDD` — the gateway rejects the request without it). One request streams BBO, trades (with aggressor) and open interest for every listed option on that underlying/expiration. The bridge requests `update_bits = 1 | 2 | 2048` (`LAST_TRADE | BBO | OPEN_INTEREST`).
- **`unsubscribe_options_underlying`** — drops one chain subscription (same key fields) and removes it from the bridge's by-underlying registry so it is not re-sent on the next reconnect.

The by-underlying registry deliberately **survives the bridge's `ClearAll()`** on reconnect and is re-applied by `ResubscribeByUnderlyingAsync` after the futures/front-month subscriptions are restored, so a reconnect does not silently lose the option chain.

This is a fire-and-forget channel — the bridge does not return a response on the same channel. Acknowledgements come indirectly via `rithmic.status` (subscription counts) and via the absence of subscription-error log lines on the bridge side.

---

## 29.5 Bridge Health Tracking

**File:** `src/booksmart/feeds/nats_feed.py`

`NatsFeed` subscribes to `rithmic.status` and caches the most recent JSON payload. `is_connected()` returns `True` only when:

1. The NATS TCP connection is alive, **and**
2. A `rithmic.status` message has been received within `NATS_STATUS_TIMEOUT` seconds (default 30).

This dual check is critical: NATS itself can be healthy while the C# bridge is wedged or has dropped the Rithmic session. Without freshness validation, `is_connected()` would return `True` despite no market data flowing.

`get_status()` merges bridge metrics (trade count, reconnects, heartbeat RTT) with the local NATS connection state for `MonitoringService` to consume and broadcast on the Telegram Monitoring thread.

### Options metrics in `rithmic.status`

Two status fields track the option path:

- **`options_subscribed_count`** — its magnitude changed with the 105 migration. It now counts **by-underlying** subscriptions (`SubscriptionManager._byUnderlyingSubs.Count`), i.e. distinct underlying/expiration chains, so the live value is ~1–2. Under the old per-symbol path it was the count of individually subscribed option symbols (~1,342 for a full OGQ6 chain). A small number here is now expected and correct, not a sign of a partial subscription.
- **`options_trade_count`** — new counter (`BridgeMetrics.OptionsTradeCount`). `PublishTradeAsync` increments it for every OG trade tick (futures trades still increment `trade_count`). A steadily rising value during a US session confirms the trade stream — and therefore live UOA block-trade / volume-spike input — is flowing.

---

## 29.6 Shared NATS Connection

`NatsFeed` and `NatsOptionsFeed` share a single NATS TCP connection. After `NatsFeed.connect()` completes, `main.py` injects `feed.nats_client` into `options_feed._shared_nc` before calling `options_feed.connect()` (`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\main.py:1106-1113`). This avoids a second TCP connection to the same broker.

```python
if (
    NatsOptionsFeed is not None
    and isinstance(options_feed, NatsOptionsFeed)
    and feed.nats_client
):
    options_feed._shared_nc = feed.nats_client
    logger.info("Options feed sharing NATS connection from NatsFeed")
```

**Warning:** The shared-client optimisation assumes both feeds point at the same broker. If `NATS_URL` differs between the two feeds (a misconfiguration), do **not** share the client — the factory creates independent clients in that case.
