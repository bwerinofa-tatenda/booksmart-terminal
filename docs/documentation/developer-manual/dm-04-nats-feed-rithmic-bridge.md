# Section 4 — NATS Feed & C# Rithmic Bridge

> **Scope.** This section covers the complete market data pipeline from the Rithmic exchange network through to the Python event bus. It spans two processes, two languages, and one serialization boundary. Read this before touching anything in `src/booksmart/feeds/` or `services/rithmic-bridge/`.

---

## 4.1 Architecture Overview — C# Sidecar as the Rithmic Protocol Layer

The core problem is that Rithmic's API is a proprietary C/C++ shared library with a WebSocket/Protobuf wire protocol and a custom SSL certificate authority. Wrapping that from Python directly is a maintenance nightmare: the library ships platform-specific `.so`/`.dll` blobs, has its own thread model, and generates Protobuf schemas that change between gateway versions.

The decision was to isolate all of that behind a purpose-built C# sidecar — the **rithmic-bridge** — and connect it to the Python engine via NATS. The resulting process topology looks like this:

```
 Rithmic Exchange Network
         │  WSS + Protobuf (length-prefixed frames)
         ▼
 ┌─────────────────────────────────┐
 │  rithmic-bridge  (C# .NET 8)   │
 │  RithmicConnection              │
 │  MessageRouter                  │
 │  NatsPublisher                  │
 └────────────┬────────────────────┘
              │  NATS Core (MessagePack ticks, JSON commands)
              ▼
        nats:4222  (NATS 2 Alpine)
              │
              ▼
 ┌─────────────────────────────────┐
 │  booksmart  (Python asyncio)    │
 │  NatsFeed                       │
 │  MBOHandler / TradeHandler      │
 │  OrderBook                      │
 │  EventBus → Indicators          │
 └─────────────────────────────────┘
```

Docker Compose (`docker-compose.yml`) wires these together. NATS is a `service_healthy` dependency for both the bridge and booksmart. The bridge has `service_started` as its own dependency for the main app — meaning booksmart boots without waiting for a successful Rithmic login, which is correct: the Python side handles the "no data yet" state via the warm-up window and status timeout.

**Design Decision.** Using NATS as the IPC mechanism instead of a Unix socket, shared memory, or a direct gRPC bridge gives you a decoupled deployment story: the bridge and the Python engine can independently crash and restart without losing the other's state. NATS also makes it trivial to tap the data stream from external tools (`nats sub 'rithmic.>'`) for debugging or recording.

**Alternatives rejected.** A Python-native Rithmic wrapper (via ctypes or a CFFI shim) was considered and rejected because it would require bundling platform-specific native libraries in the Python container and managing GIL interactions with a blocking C callback model. A Redis Pub/Sub approach was also considered and rejected: Redis adds a round-trip that NATS avoids, and NATS's subject-based routing is a better fit for the per-instrument fan-out pattern.

**Assumptions.** The bridge is the only writer to `rithmic.*` NATS subjects. The Python side is read-only on those subjects, write-only on `rithmic.command`.

**Warnings & Constraints.** NATS Core (not JetStream) is used throughout. There is no persistence, no replay, and no at-least-once delivery guarantee. If booksmart is down when the bridge is publishing, those ticks are gone.

**Scalability.** A single NATS server on the same Docker network is adequate for the current data volume. At 10× — say, 50 instruments with full MBO — you would start to feel NATS routing overhead. At that scale, move to a NATS cluster and consider subject prefix sharding by exchange.

---

## 4.2 C# Bridge — Rithmic WSS/Protobuf Subscription and NATS Publishing

The bridge lives at `services/rithmic-bridge/` and is structured into five namespaces:

| Namespace | Responsibility |
|---|---|
| `RithmicBridge.Rithmic` | WebSocket session, auth, frame I/O |
| `RithmicBridge.Nats` | NATS publish and command dispatch |
| `RithmicBridge.Models` | `NormalizedTick` wire format |
| `RithmicBridge.Metrics` | `BridgeMetrics` thread-safe counters |
| `RithmicBridge.Configuration` | `RithmicConfig` env-var loading |

### Connection Lifecycle (`RithmicConnection`)

`RithmicConnection.RunAsync()` owns the full session lifecycle in a `while (!ct.IsCancellationRequested)` loop. Each iteration goes through two steps before entering the read loop:

1. **System info handshake.** A temporary `ClientWebSocket` connects to the gateway URI, sends a `RequestRithmicSystemInfo` (template ID 16), reads the response, then closes. The server closes the connection after the response — this is Rithmic's documented flow and not a bug.

2. **Login on a fresh connection.** A second `ClientWebSocket` opens and sends `RequestLogin` (template ID 10) with `SysInfraType = TickerPlant`. The login response (template ID 11) contains the negotiated heartbeat interval, which is handed off to `HeartbeatManager.SetInterval()`. An `rp_code` of `"0"` means success; anything else throws and triggers the reconnect backoff.

Wire format throughout is `[4-byte big-endian length][protobuf payload]`. `SendFrameAsync` and `ReadFrameAsync` implement the framing. Sends are serialized through a `SemaphoreSlim(1,1)` — only one WebSocket write at a time, which matters because `HeartbeatManager` sends frames on its own timer task.

`MessageRouter.Route()` dispatches incoming frames by template ID. The handled IDs are:

| Template ID | Protobuf type | Action |
|---|---|---|
| 18 | `RequestHeartbeat` | Respond immediately with template 19 |
| 19 | `ResponseHeartbeat` | Record RTT, resolve pending TCS |
| 75 | `Reject` | Log error code + user message |
| 77 | `ForcedLogout` | Fire `OnForcedLogout` → reconnect |
| 101 | `ResponseMarketDataUpdate` | Log subscription ack/error |
| 118 | `ResponseDepthByOrderUpdates` | Log MBO subscription ack/error |
| 150 | `LastTrade` | Build `NormalizedTick`, publish trade |
| 151 | `BestBidOffer` | Build `NormalizedTick`, publish BBO |
| 156 | `OrderBook` | Build `NormalizedTick` (Type=4, full MBP arrays), publish MBP |
| 160 | `DepthByOrder` | Build `NormalizedTick` (Type=3, single-order delta), publish MBO |

**Presence bits.** Rithmic's Protobuf messages use a `presence_bits` field to indicate which optional fields are populated. `HandleTrade` checks `(presence_bits & 1) == 0` before forwarding; `HandleBbo` checks bits 1 and 2 for bid and ask respectively. If both are absent, the message is dropped silently. This is the correct behavior — Rithmic sends partial updates during thin markets.

### NATS Publishing (`NatsPublisher`)

`NatsPublisher.PublishTradeAsync/PublishBboAsync/PublishMboAsync/PublishMbpAsync` serialize the `NormalizedTick` with `MessagePackSerializer.Serialize()` and fire-and-forget onto the NATS subject. Publish failures increment `BridgeMetrics._natsPublishErrors` and are logged but not retried — dropping a tick is preferable to blocking the read loop.

**Subject routing.** `PublishBboAsync` contains one notable routing rule: symbols starting with `"OG"` are routed to `rithmic.options.bbo.{symbol}.{exchange}` rather than `rithmic.bbo.*`. This silently separates options BBO from futures BBO without requiring the subscriber to know about the instrument type.

**Status loop.** A background `Task` in `StatusPublishLoop` publishes `BridgeMetrics.ToStatusJson()` to `rithmic.status` every 5 seconds. This is the heartbeat that Python uses to determine whether the bridge is alive.

### Subscription Management (`SubscriptionManager`)

`SubscriptionManager` sends `RequestMarketDataUpdate` (template ID 100) and `RequestDepthByOrderUpdates` (template ID 117) to Rithmic. Both are idempotent: the manager tracks active subscriptions in `HashSet<string>` and returns early on duplicates.

For options, `SubscribeOptionsBulk` sends one BBO-only `RequestMarketDataUpdate` per symbol with a 50ms `Task.Delay` between each to avoid flooding Rithmic with rapid subscription requests. This throttle is a hard-coded constant (`OptionSubscribeThrottle`).

On reconnect, `ClearAll()` must be called before re-subscribing. `RithmicConnection.RunAsync()` does this automatically at the start of each connection cycle.

**Design Decision.** Separating `SubscriptionManager` from `RithmicConnection` allows `CommandListener` to call subscribe/unsubscribe without touching the WebSocket directly. The bridge's command interface (`rithmic.command`) uses this to support runtime subscription changes.

**Warnings & Constraints.** `_activeSubscriptions` is a plain `HashSet`, not thread-safe. All subscription calls happen on the connection's async task, so this is fine in the current architecture. Don't introduce concurrent `SubscribeMarketData` calls from multiple threads.

**Scalability.** At 10× instruments, the 50ms option throttle becomes a bottleneck during bulk re-subscription after reconnect. For 500 options symbols that's a 25-second re-sub window. If that's unacceptable, consider parallelizing in batches of ~20 with a shorter inter-batch delay.

---

## 4.3 NatsFeed — Subject Map, MessagePack Deserialization, and Event Emission

`NatsFeed` in `src/booksmart/feeds/nats_feed.py` is the Python-side counterpart. It extends `BaseFeed` and converts raw NATS messages into the typed event objects consumed by indicators.

### Configuration (`NatsFeedConfig`)

`NatsFeedConfig` is a `pydantic_settings.BaseSettings` subclass with `env_prefix = "NATS_"`. All four knobs are set via environment variables:

| Env var | Default | Meaning |
|---|---|---|
| `NATS_URL` | `nats://nats:4222` | NATS server endpoint |
| `NATS_INSTRUMENTS` | `""` | Comma-separated `SYMBOL:EXCHANGE` |
| `NATS_STATUS_TIMEOUT` | `30.0` | Seconds before bridge considered dead |
| `NATS_WARM_UP_SECONDS` | `60.0` | Warm-up window after reconnect |

The `instrument_list` property splits and strips the comma-separated string. An empty `NATS_INSTRUMENTS` results in an empty list — no subscriptions are sent automatically; the caller must call `subscribe()`.

### Subject Map

`subscribe()` registers NATS subscriptions for each instrument across three data types:

```
rithmic.trade.{symbol}.{exchange}        → TradeEvent
rithmic.bbo.{symbol}.{exchange}          → BBOEvent
rithmic.mbo.{symbol}.{exchange}          → OrderBookEvent (single-order delta, Type=3)
rithmic.mbp.{symbol}.{exchange}          → OrderBookSnapshot (full top-N depth, Type=4)
rithmic.options.bbo.{symbol}.{exchange}  → NatsOptionsFeed (option BBO)
```

It also publishes a JSON command to `rithmic.command` so the C# bridge opens the corresponding Rithmic subscriptions. The command schema maps directly to `BridgeCommand` in C#:

```python
{
    "action": "subscribe",
    "symbol": symbol,
    "exchange": exchange,
    "data_types": ["trade", "bbo", "mbo"],
}
```

Options chains use a separate command form (`{"action": "subscribe_options", "underlying": ..., "exchange": ...}`) consumed by `NatsOptionsFeed`, and contract rolls use `{"action": "roll", "from": ..., "to": ..., "exchange": ...}` to atomically swap subscriptions inside a single bridge connection. See Section 29.4 for the full command list.

`rithmic.status` is subscribed separately in `connect()` and is the liveness signal for `is_connected()`.

### MessagePack Deserialization (`_deserialize_tick`)

The static method `_deserialize_tick` handles the schema bridge between C# and Python. The critical detail is that `[MessagePackObject]` with integer `[Key(N)]` attributes serializes as a **MessagePack array**, not a map. So the wire payload for a `NormalizedTick` is a **24-element array** (keys 0–23) where the index is the key number. See Section 29.3 for the full key table.

The constant definitions at module level make the schema explicit and auditable:

```python
_K_TYPE = 0              # NormalizedTick.Type
_K_SYMBOL = 1            # NormalizedTick.Symbol
_K_SSBOE = 3             # seconds since beginning of epoch
_K_USECS = 4             # microseconds offset
_K_TRADE_PRICE = 5       # NormalizedTick.TradePrice
# ... (BBO keys 9–12, MBO keys 13–18) ...
_K_SEQUENCE_NUMBER = 18
_K_MBP_BID_PRICES = 19   # MBP top-N depth arrays (Type=4 only)
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23  # 1=CLEAR, 2=NO_BOOK, 3=SNAPSHOT_IMAGE, 4=BEGIN, 5=MIDDLE, 6=END, 7=SOLO
```

MBP-specific keys 19–23 are populated only on `Type=4` ticks. For TRADE/BBO/MBO ticks they are zero-valued (empty arrays for the price/size slots) and ignored by the dispatched event constructor.

The function handles both array and dict input via the `_g()` closure. Array format is the norm; dict format is the fallback for forward-compatibility if the C# side ever switches to map-format serialization (which would require `[MessagePackObject(keyAsPropertyName: true)]`).

Timestamp reconstruction from exchange epoch:

```python
ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
```

`ssboe` is seconds since epoch (a standard Unix timestamp from Rithmic's perspective). `usecs` is the sub-second remainder in microseconds. The division by 1,000,000 gives the fractional part.

**Design Decision.** Keeping `_deserialize_tick` as a static method with no external dependencies makes it straightforward to unit test in isolation — you can construct raw lists with known indices and assert the output without any NATS or asyncio machinery.

**Warnings & Constraints.** The array indexing with bounds-checking (`tick[key] if key < len(tick) else default`) means a truncated payload silently returns defaults rather than raising. A C# schema addition at key 24+ will be ignored by Python until the Python constants are updated. There is no version field in `NormalizedTick` — schema drift is a silent correctness failure, not a loud crash.

### Event Queue and `stream()`

All deserialized events are put into `self._event_queue`, an `asyncio.Queue(maxsize=50_000)`. If the queue is full, the incoming tick is dropped silently — `put_nowait` raises `asyncio.QueueFull` and the `except` block does nothing. This is a deliberate drop-tail design: back-pressure would block the NATS callback and stall all instrument subscriptions on the same connection.

`stream()` is an `AsyncIterator` that dequeues with a 1-second timeout. The timeout allows the `while self._connected` check to fire periodically so the generator exits cleanly on disconnect rather than waiting forever for a tick that will never arrive.

**Scalability.** At 10× data volume, 50,000 queue slots may not be sufficient if the consumer (indicators) is slower than the producer (NATS callbacks). The first thing to monitor is queue depth. There is no queue depth metric currently exposed — that's a gap worth filling in `get_status()`.

---

## 4.4 MBO Handler (`mbo_handler.py`) — Order-Level Event Processing

`MBOHandler` in `src/booksmart/feeds/rithmic/mbo_handler.py` processes raw MBO payloads (from the protobuf path, not the NATS path). It sits between the Rithmic Protobuf decoder and the `OrderBook`.

### `process(payload: DepthByOrder)`

The main entry point. The processing steps in order:

1. **Timestamp extraction.** `payload.ssboe + payload.usecs / 1_000_000`. A `ValueError` or `OSError` on the `datetime.fromtimestamp` call increments `events_dropped_invalid` and returns `None`.
2. **Staleness check.** `STALE_THRESHOLD = timedelta(minutes=5)`. Any event older than 5 minutes relative to `datetime.now(timezone.utc)` is dropped. This catches replayed or buffered messages delivered after a reconnect.
3. **Action mapping.** `UPDATE_TYPE_NEW=1 → "ADD"`, `UPDATE_TYPE_CHANGE=2 → "MODIFY"`, `UPDATE_TYPE_DELETE=3 → "DELETE"`. Unknown values are dropped.
4. **Side mapping.** `TRANSACTION_TYPE_BUY=1 → "BUY"`, `TRANSACTION_TYPE_SELL=2 → "SELL"`. Unknown values are dropped.
5. **Order ID presence check.** A missing `exchange_order_id` causes a drop.
6. **Price/size validation.** Price must be `> 0`. Size must be `>= 0` (zero is valid for a DELETE).

On a valid event, `self.order_book.process_mbo_event(event)` is called first, then `self.event_bus.publish_sync(event)`, then `_emit_bbo_if_changed()`. The ordering matters: the order book is updated before any subscribers see the event, so indicator callbacks reading the book during `publish_sync` see the already-updated state.

### BBO Derivation (`_emit_bbo_if_changed`)

After each MBO update, the handler calls `self.order_book.get_depth(n_levels=1)` and compares the resulting top-of-book with `self._last_bbo` (a 4-tuple of `bid_price, bid_size, ask_price, ask_size`). If changed, a `BBOEvent` is published synchronously. This derived BBO is the source of truth for spread and BBO-based indicators when an explicit BBO message is not available.

`process_bbo(payload: BestBidOffer)` handles the explicit BBO path from Rithmic and updates `order_book.update_bbo()` independently. Both paths update `_last_bbo` to prevent redundant re-emission.

**Design Decision.** Deriving BBO from MBO rather than relying exclusively on Rithmic's BBO messages provides a self-consistency check: the order book and the BBO can be compared to detect data quality issues. The alternative — trusting the exchange BBO entirely — is simpler but hides book reconstruction bugs.

**Warnings & Constraints.** `_emit_bbo_if_changed` only fires when `bids` and `asks` are both non-empty in the depth snapshot. During market open when one side is building, BBO events will not be emitted even if the other side is populated. This is intentional but worth knowing: an indicator that relies on BBO will receive no events during a one-sided book.

**Scalability.** `get_validation_stats()` returns `validation_ratio` (yielded/received). Monitor this in production. A ratio significantly below 1.0 indicates either genuine data quality issues or an overly strict staleness threshold during times of market disruption (circuit breakers, halts) when exchange timestamps can legitimately lag.

---

## 4.5 Trade Handler (`trade_handler.py`) — Aggressor Side Classification

`TradeHandler` in `src/booksmart/feeds/rithmic/trade_handler.py` processes `LastTrade` protobuf payloads into `TradeEvent` objects.

### Aggressor Side — No Inference Required

The critical comment in the class docstring says it plainly:

> Key advantage of Rithmic MBO: the exchange provides the aggressor side directly. We do NOT need Lee-Ready inference for trade classification.

The `payload.aggressor` field from Rithmic is `"B"`, `"BUY"`, `"S"`, or `"SELL"` (uppercase). The handler normalizes both short and long forms. If the value is anything else (empty string, garbage), it defaults to `Side.SELL` with a debug log. This is a conservative default — misclassifying the aggressor side affects delta and imbalance indicators, and SELL is the safer assumption during ambiguous conditions.

### Trade ID and Deduplication

Trade ID resolution attempts three sources in order:
1. `payload.aggressor_exchange_order_id` (the aggressor's exchange-assigned order ID)
2. `payload.exchange_order_id` (the passive side's order ID)
3. A synthetic ID: `"{instrument}:{ssboe}:{sequence}"` using an internal counter

IDs are stored in `self._seen_trade_ids` (a plain `set`). When the set exceeds 100,000 entries, 10,000 entries are evicted via `set.pop()`. `set.pop()` removes an arbitrary element — the eviction is not FIFO. In practice this is fine because the set is a deduplication window, not an audit log, and any given trade ID will not recur after minutes.

**Warnings & Constraints.** The synthetic fallback ID `"{instrument}:{ssboe}:{sequence}"` uses the handler's own `_sequence` counter, which resets to 0 on `clear()`. After a reconnect, if Rithmic replays the last few seconds of trades (which it can), duplicate synthetic IDs can slip through because the sequence restarts. The exchange-provided IDs don't have this problem.

### Rolling Buffer

`self.buffer` is a `deque(maxlen=10_000)` of `TradeEvent`. The buffer supports:

- `get_recent(n)` — last N trades
- `get_volume_since(since)` — returns `(buy_volume, sell_volume)` by walking the deque in reverse until hitting `since`

The reverse-walk in `get_volume_since` is O(n) against the buffer size, not O(n) against the time window. For a 10,000-trade buffer scanning 60 seconds back, this is negligible. For a buffer of 100,000 trades over a full session, it may be noticeable under frequent calls.

**Scalability.** The buffer is bounded by `maxlen`, so memory is predictable. If you increase the buffer to support longer indicator lookback windows, profile the `get_volume_since` call frequency before doing so.

---

## 4.6 Shared OrderBook Instance — Why One Book Is Passed to Indicators

`OrderBook` in `src/booksmart/feeds/rithmic/order_book.py` maintains two internal data structures:

- `self._orders: dict[str, Order]` — keyed by `order_id`, tracks every live order
- `self._levels: dict[tuple[float, str], AggregatedLevel]` — keyed by `(price, side)`, tracks aggregated size per price level

A single `OrderBook` instance is constructed at startup and passed into both `MBOHandler` (via its constructor) and any indicator that needs depth data. This is intentional shared-state by reference.

### Why Shared?

Copying the book for each indicator call would be expensive and inconsistent — an indicator reading its private copy would see a snapshot from slightly different points in time depending on copy scheduling. Passing the live reference means every indicator query reflects the same state, serialized through the single-threaded asyncio event loop.

The class docstring is explicit about thread safety:

> Thread safety: All mutations happen on a single async task (the feed processing loop), so no locking is needed.

This is true as long as no indicator calls a mutation method (`process_mbo_event`, `clear`) from outside the feed loop. Indicators should call only the query methods: `get_depth()`, `get_bbo()`, `get_level_volume()`, `get_total_depth()`, `get_snapshot()`.

### MODIFY for Unknown Orders

`process_mbo_event` handles the case where a `MODIFY` arrives for an `order_id` that is not in `self._orders`. Rather than dropping it, the handler treats it as an `ADD`. This covers the reconnect scenario where the bridge re-subscribes and Rithmic sends mid-book updates before the full snapshot arrives. The promoted ADD will have the correct current price and size.

### Level Cleanup

`_update_level` deletes a `(price, side)` level from `self._levels` when `total_size <= 0`. This keeps memory bounded in long sessions.

The `order_count` on each level is maintained from an explicit `order_delta` that the caller passes, not from the sign of the size delta. `process_mbo_event` knows the action before it computes any delta, so an ADD passes `+1`, a DELETE passes `-1`, and a MODIFY passes `0` because no order arrives or leaves when a resting order merely changes size. On the MBO arm the count is therefore exact.

This description used to say the counter was best-effort and allowed to drift on MODIFY. That was a description of a defect, not a design. Inferring the count from the size sign made a shrinking order look like a cancellation and a growing one look like an arrival, so a single order revised downward could leave its level reporting zero orders while it still held size. `tests/feeds/rithmic/test_order_book_mbo.py` pins the behaviour, including that impossible state.

Two limits remain, and neither is a drift in the MBO path. Levels built from MBP carry `order_count=1` regardless of how many orders stand behind them, because MBP aggregates and never reports a count. And because `main.py` feeds one `OrderBook` from both streams, an MBP frame can delete a level out of `self._levels` while the MBO order survives in `self._orders`; a later MODIFY then rebuilds the level, floored at one order so it can never hold size while reporting none.

**Design Decision.** A flat `dict` of `AggregatedLevel` was chosen over a sorted structure (e.g., `sortedcontainers.SortedDict`) because the full level set is small for a single futures instrument (typically 50–200 active price levels), and `get_depth()` can afford an O(n) sort on each call. The alternative — maintaining a sorted structure on every update — adds write-path complexity for little read-path gain at this scale.

**Warnings & Constraints.** `clear()` must be called on reconnect. If it is not called, stale orders from the previous session will persist in `_orders` and corrupt the aggregated levels. `MBOHandler.clear()` calls `self.order_book.clear()` — verify the reconnect wiring calls `MBOHandler.clear()`, not just the handler's own state reset.

**Scalability.** At 10× data volume (more instruments), you need one `OrderBook` per instrument — the current design already supports this since `MBOHandler` takes an `order_book` argument. What does not scale is reading `get_depth()` concurrently from many indicators: the list comprehension and sort in `get_depth()` are not cached. Add a dirty-flag cache at the `OrderBook` level if depth reads become a hotspot.

---

## 4.7 NATS Reconnect Policy and Backoff

Reconnect behavior is split across two layers: the NATS client library and the Rithmic WebSocket session.

### Python Side — NATS Client (`NatsFeed.connect()`)

```python
self._nc = await nats.connect(
    nats_url,
    reconnected_cb=self._on_reconnected,
    disconnected_cb=self._on_disconnected,
    error_cb=self._on_error,
    max_reconnect_attempts=-1,  # reconnect forever
)
```

`max_reconnect_attempts=-1` means the asyncio NATS client will retry indefinitely. The backoff schedule is controlled by the nats.py library defaults (exponential with jitter). When the client successfully reconnects, `_on_reconnected` fires and sets:

```python
self._warm_up_until = datetime.now(timezone.utc) + timedelta(
    seconds=self.config.warm_up_seconds
)
```

A `FeedReconnected` event is published synchronously to the event bus so that indicators and upstream consumers can suppress trading signals during the warm-up window. `is_warming_up()` returns `True` until the clock passes `_warm_up_until`. Callers must check this themselves — the feed does not filter events during warm-up.

`_on_disconnected` sets `self._connected = False`. The `stream()` generator exits on the next iteration because its loop condition is `while self._connected`. This means `stream()` is not restartable — callers must re-enter `stream()` after a reconnect. Check how the caller wraps `stream()` to ensure this is handled.

### C# Side — Rithmic WebSocket (`ReconnectionPolicy`)

`ReconnectionPolicy` implements exponential backoff with ±25% jitter:

```
delay = min(base * 2^(attempt-1), max) * (1 + random(-0.25, 0.25))
```

With `base=1.0s` and `max=60.0s`:

| Attempt | Base (no jitter) | Range with jitter |
|---|---|---|
| 1 | 1 s | 0.75–1.25 s |
| 2 | 2 s | 1.5–2.5 s |
| 3 | 4 s | 3–5 s |
| 4 | 8 s | 6–10 s |
| 5 | 16 s | 12–20 s |
| 6+ | 60 s | 45–75 s |

`Reset()` is called at the top of a successful connection cycle. Two conditions trigger a reconnect from within the running session: `HeartbeatManager.OnHeartbeatTimeout` and `MessageRouter.OnForcedLogout`. Both fire `ReconnectAsync(reason)` which stops the heartbeat and disposes the WebSocket, causing `ReadLoopAsync` to return and the outer loop in `RunAsync` to catch the exception and wait on the policy.

### Heartbeat Monitoring (`HeartbeatManager`)

The `HeartbeatManager` runs two roles in parallel:

1. **Reactive:** When Rithmic sends `RequestHeartbeat` (template ID 18), respond immediately with `ResponseHeartbeat` (template ID 19), echoing the `ssboe`/`usecs` timestamps.
2. **Proactive:** Every `interval / 2` seconds, send a `RequestHeartbeat` and wait up to `interval * 2.5` seconds for `ResponseHeartbeat`. If no response arrives, fire `OnHeartbeatTimeout`.

The proactive interval is half the negotiated interval, which means the bridge sends heartbeats at twice the rate Rithmic expects. The timeout at 2.5× the negotiated interval gives enough room for one missed cycle before triggering a reconnect.

**Warnings & Constraints.** There is no circuit breaker on reconnect attempts. If the Rithmic gateway is permanently down or credentials are invalid, the bridge will loop indefinitely. A `bridge.reconnects` counter in the status payload allows external monitoring to detect this, but there is no automatic alert wired to it.

**Scalability.** Reconnect policy is per-bridge-process, not per-instrument. One bridge handles all instruments. If an instrument-specific failure occurs (e.g., Rithmic rejects a subscription for one symbol), there is no per-symbol retry — the rejection is logged and the subscription silently fails until the next full reconnect. Monitor `rithmic.subscription_error` log events.

---

## 4.8 Rithmic Bridge Configuration (`RITHMIC_*` env vars consumed by sidecar)

All Rithmic configuration is consumed by the C# bridge via `RithmicConfig.FromEnvironment()`. The Python engine reads none of these directly. Set them in `.env` (picked up by both services via `env_file: .env` in `docker-compose.yml`).

| Variable | Required | Default | Description |
|---|---|---|---|
| `RITHMIC_USER` | Yes | — | Rithmic account username. `GetRequired()` throws `InvalidOperationException` at startup if absent. |
| `RITHMIC_PASSWORD` | Yes | — | Rithmic account password. Same enforcement. |
| `RITHMIC_SYSTEM` | No | `"Rithmic Test"` | Gateway system name. Use `"Rithmic Paper Trading"` for sim, `"Rithmic 01"` for live. Must match exactly what Rithmic's gateway advertises in its system info response. |
| `RITHMIC_GATEWAY` | No | `"rituz00100.rithmic.com"` | Gateway hostname or full `wss://` URL. |
| `RITHMIC_PORT` | No | `443` | WSS port. |
| `RITHMIC_INSTRUMENTS` | No | `"GCM6:COMEX"` | Comma-separated `SYMBOL:EXCHANGE` pairs. These are the instruments subscribed at startup by `RithmicConnection.RunAsync()`. |
| `RITHMIC_SSL_CERT_PATH` | No | `"rithmic_ssl_cert_auth_params"` | Path to Rithmic's CA certificate file inside the container. The file is included in the bridge image at build time. |
| `NATS_URL` | No | `"nats://nats:4222"` | Read by both C# and Python. Docker Compose injects this into the bridge container. |

### Gateway URL Normalization

`RithmicConfig.NormalizeGateway()` strips the `wss://` scheme and port suffix if someone sets `RITHMIC_GATEWAY=wss://rituz00100.rithmic.com:443`. This makes the env var accept both the bare hostname form and the full URL form, reducing operator error. `GetWssUri()` then reconstructs the full `wss://hostname:port/` URI used for the WebSocket connection.

### SSL Certificate

The Rithmic CA certificate lives at `services/rithmic-bridge/src/rithmic_ssl_cert_auth_params` and is copied into the container image. `RithmicConnection.ValidateServerCertificate` adds it to a custom chain policy with `AllowUnknownCertificateAuthority` flag. If the file is not found at `SslCertPath`, the bridge logs a warning and falls back to accepting any server certificate — which is acceptable for development but must not be deployed to production without the cert file present.

**Design Decision.** Embedding the cert at build time was chosen over volume-mounting it to keep the bridge container self-contained and deployable without volume configuration. If Rithmic rotates their CA, a rebuild is required.

**Warnings & Constraints.** `RITHMIC_USER` and `RITHMIC_PASSWORD` must be set. The bridge will throw and exit at startup without them — there is no graceful degradation. This is intentional: a bridge that starts without credentials cannot be connected, and silent failure would be worse than a loud crash. In practice this means your Docker Compose `depends_on` chain ensures booksmart waits for `rithmic-bridge: service_started`, not `service_healthy`. The bridge has no healthcheck defined because its "healthy" state depends on a successful Rithmic login, which is gated on network and credential availability.

**Scalability.** `RITHMIC_INSTRUMENTS` is the static instrument list. Runtime subscription changes go through `rithmic.command` (handled by `CommandListener`). For a deployment with a contract roll on a known schedule, use `NatsFeed.roll_contract()` which sends an `{"action": "roll", ...}` command — `CommandListener.DispatchCommand` unsubscribes the old symbol and subscribes the new one atomically within the same connection session.
