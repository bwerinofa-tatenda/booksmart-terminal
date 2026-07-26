# Section 22 — WebSocket Server

> **STATUS — LEGACY / DORMANT**
>
> The Python runtime in `src/booksmart/main.py` no longer instantiates or starts `WebSocketServer`. BookSmart is delivered exclusively over Telegram (see Section 28). The WebSocket implementation at `src/booksmart/websocket/server.py` is preserved verbatim so the React dashboard at `client/` can be re-enabled if desired, but it has no live wiring in the default startup path.
>
> Treat the rest of this section as a description of the legacy contract: the event-subscription model, replay buffer system, and serialization schema that *would* be in use if the server were started. None of it executes in the current runtime.

> **Scope:** `WebSocketServer` event subscription model, client handshake protocol, replay buffer system, the `serialize` contract, and `WS_PORT` configuration — all as historically implemented.

---

## 22.1 `WebSocketServer` Architecture — `websockets` Library, Event-Bus Integration

**File:** `src/booksmart/websocket/server.py`

`WebSocketServer` is a broadcast server: it subscribes to every event type on the `EventBus` and forwards serialized JSON messages to all connected WebSocket clients. The relationship is strictly unidirectional for data flow — the backend publishes, clients receive. Clients can send messages (currently used for on-demand brief requests), but the server does not route client messages back to indicators.

The server uses the `websockets` library (not `aiohttp`, not `FastAPI`). This was chosen for its lightweight footprint — there is no HTTP layer, no REST router, and no middleware. The WebSocket protocol is the entire transport.

`start()` subscribes to all 21 event types in `EVENT_TYPES` by registering `_on_event` as a handler on the `EventBus`:

```python
for event_type in EVENT_TYPES:
    self._event_bus.subscribe(event_type, self._on_event)

self._server = await websockets.serve(
    self._handler, "0.0.0.0", self._port,
    ping_interval=20, ping_timeout=20,
)
```

**Design Decision:** A single `_on_event` handler processes all event types rather than per-type handlers. This keeps the subscription registration simple and ensures all events go through a single serialization and buffering path. The `serialize()` function handles the per-type dispatch internally.

---

## 22.2 Event Type Registry — All 21 Subscribed Event Types

The full set of event types subscribed at startup:

| Event Type | Frontend Use |
|---|---|
| `TradeEvent` | Price line, large trade tracker |
| `BBOEvent` | Best bid/offer display |
| `DeltaUpdate` | CVD chart |
| `VPINUpdate` | VPIN progress bar |
| `VPINAlert` | VPIN alert notification |
| `AbsorptionEvent` | Chart overlay markers |
| `ProgramDetectionEvent` | Buy/sell program gauge |
| `LiquidityMarkerEvent` | Heatmap layer |
| `LiquidityKeyLevelEvent` | Key level lines on chart |
| `LiquidityDynamicsEvent` | Spoof/pull/stack markers |
| `HedgingPressureUpdate` | Header hedging pressure widget |
| `CalendarEvent` | Economic calendar overlay |
| `SignalGenerated` | AI signals panel |
| `SignalUpdated` | Signal status changes |
| `KillzoneActivated` | Header killzone indicator |
| `KillzoneDeactivated` | Header killzone indicator |
| `MarketBriefEvent` | Market brief panel |
| `MarketHolidayEvent` | Holiday line overlays |
| `UOAEvent` | Unusual options activity panel |

---

## 22.3 `_on_event` Handler — Serialization and Concurrent Broadcast

**File:** `src/booksmart/websocket/server.py` — `_on_event()`

```python
async def _on_event(self, event: Any) -> None:
    data = serialize(event)
    message = json.dumps(data)
    event_type = data.get("eventType", "")
    self._buffer_message(event_type, message)
    if self._clients:
        await self._broadcast(message)
```

The handler always buffers the message regardless of whether any clients are connected. This ensures that a client connecting mid-session receives the full recent history via `_replay_buffer()`. Buffering before broadcasting also means the buffer is always populated even during zero-client periods.

`_broadcast()` sends the message to all connected clients concurrently using `asyncio.gather()`:

```python
await asyncio.gather(
    *[client.send(message) for client in list(self._clients)],
    return_exceptions=True,
)
```

`return_exceptions=True` prevents a failed send (e.g. broken pipe to one client) from cancelling sends to other clients. Each failed send is logged but does not raise.

---

## 22.4 Client Handshake Protocol — Holiday Seeding and `UOA_STATUS` on Connect

**File:** `src/booksmart/websocket/server.py` — `_handler()`

When a client connects, four initialisation steps run before the client enters the normal message loop:

```python
await self._send_holidays_on_connect(websocket)
await self._send_latest_brief_on_connect(websocket)
await self._send_uoa_status_on_connect(websocket)
await self._replay_buffer(websocket)
```

1. **Holiday seeding** — sends all `MarketHolidayEvent` messages for the current year so the chart renders holiday lines immediately without waiting for the next event.
2. **Latest brief** — sends the most recent `MarketBriefEvent` if one exists in the buffer, so the brief panel is populated on connect.
3. **UOA status** — sends a `UOA_STATUS` message indicating whether UOA is in degraded mode (snapshot-only vs. full tick data).
4. **Buffer replay** — sends all buffered events in `_history_buffers` and `_latest_events`, populating the chart and all panels with current state.

**Design Decision:** The replay-on-connect model means a client always sees a fully populated dashboard on load, without requiring the backend to track and re-emit state on a per-client basis. The cost is network bandwidth on initial connect (up to 500 trades + 100 absorption + 50 signals replayed at once). In practice, this completes in under 100ms on a local network.

---

## 22.5 `_broadcast` with Graceful Disconnect Handling

**File:** `src/booksmart/websocket/server.py` — `_broadcast()`

The `_broadcast()` method snapshots `self._clients` into a list before iterating (to avoid mutation mid-iteration) and removes any clients that fail during send:

```python
for client in list(self._clients):
    try:
        await client.send(message)
    except (websockets.exceptions.ConnectionClosed, BrokenPipeError):
        self._clients.discard(client)
```

**Warning:** `self._clients` is a plain Python `set`. It is mutated from the `_handler` coroutine (add on connect, discard on disconnect) and from `_broadcast` (discard on failed send). Both run on the same asyncio event loop so there is no concurrent modification, but the set snapshot (`list(self._clients)`) is still necessary because `discard()` during iteration would raise `RuntimeError`.

---

## 22.6 `serialize` and `serialize_price_tick` — Event-to-JSON Schema Contract

**File:** `src/booksmart/websocket/serializers.py`

`serialize(event)` is the single dispatch function that converts any event type to a JSON-serializable dict with an `"eventType"` key. Each event type maps to a specific serialization path. The `eventType` string values are the canonical keys consumed by the frontend `EventType` registry.

`serialize_price_tick(event: TradeEvent)` is a separate, optimised path for trade events that produces a minimal `PRICE_TICK` payload (timestamp, price only) used for the live price line. The full `TRADE` payload is also emitted separately for the large trade tracker panel.

**Warning:** The `eventType` string values in `serializers.py` must exactly match the `EventType` constants in the frontend's `src/services/data-source/types.ts`. A mismatch silently drops events on the client side — the WebSocket receives the message but the handler registered for the wrong key never fires. When adding a new event type, always update both sides atomically.

---

## 22.7 `WS_PORT` Configuration and `ping_interval` / `ping_timeout` Tuning

**File:** `src/booksmart/websocket/server.py`

The server port defaults to `8765` and is configurable via `WS_PORT` environment variable. The frontend connects to `VITE_WS_URL` (e.g. `ws://localhost:8765`).

WebSocket keepalive is configured with:
- `ping_interval=20` — server sends a ping frame every 20 seconds
- `ping_timeout=20` — if no pong is received within 20 seconds, the connection is closed

This 20/20 configuration was chosen as a conservative baseline for a LAN deployment. In a cloud deployment with higher latency, `ping_timeout` should be raised to 60 seconds to avoid spurious disconnects.

**Scalability:** The current architecture broadcasts every event to every client. With N clients, each event generates N send coroutines. For typical usage (1–3 clients on a private dashboard), this is negligible. At 10+ clients receiving 50+ trades/second, the gather fan-out could introduce event bus handler latency. The fix would be a dedicated broadcast queue with a single async writer per client.
