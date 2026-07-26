# Section 24 — DataSource Abstraction Layer

> **STATUS — LEGACY / OPTIONAL.** Part of the dormant frontend stack. The Python runtime no longer drives a live WebSocket server (Section 22), so the `WebSocketDataSource` path described here is opt-in only. See Section 23's banner for the mock-default flag model.

> **Scope:** This section covers the `DataSource` interface, `EventType` registry, `WebSocketDataSource` reconnection logic, the `MockDataSource` / `MockOrchestrator` development mode, and the `DataSourceContext` React context.

---

## 24.1 `DataSource` Interface — `subscribe` / `publish` Contract

**File:** `client/src/services/data-source/DataSource.ts`

The `DataSource` interface is two methods:

```typescript
export interface DataSource {
  subscribe<T>(eventType: EventType, callback: (e: T) => void): () => void;
  publish(eventType: EventType, event: unknown): void;
}
```

`subscribe()` returns an unsubscribe function — the standard React pattern for cleanup in `useEffect`. Components call `subscribe` on mount and call the returned unsubscribe in the cleanup:

```tsx
useEffect(() => {
  const unsub = dataSource.subscribe<TradeEvent>(EventType.TRADE, onTrade);
  return unsub;
}, [dataSource]);
```

`publish()` sends data from the frontend to the backend. Currently used for on-demand brief requests. For `MockDataSource`, `publish` is a no-op (test data is driven by `MockOrchestrator`). For `WebSocketDataSource`, `publish` sends a JSON message over the live WebSocket.

**Design Decision:** The `DataSource` interface was introduced to decouple all component code from the WebSocket transport. Every component only sees a `DataSource` — never a `WebSocket` object. This makes testing trivial: swap in `MockDataSource` and the component is fully testable without a network connection.

---

## 24.2 `EventType` Registry — Canonical String Keys for All 21 Event Types

**File:** `client/src/services/data-source/DataSource.ts`

The `EventType` const object serves as the canonical registry of all event type strings:

```typescript
export const EventType = {
  TRADE: 'TRADE',
  DELTA: 'DELTA',
  VPIN: 'VPIN',
  VPIN_ALERT: 'VPIN_ALERT',
  ABSORPTION: 'ABSORPTION',
  LIQUIDITY_MARKER: 'LIQUIDITY_MARKER',
  LIQUIDITY_KEY_LEVEL: 'LIQUIDITY_KEY_LEVEL',
  LIQUIDITY_DYNAMICS: 'LIQUIDITY_DYNAMICS',
  ECONOMIC_CALENDAR: 'ECONOMIC_CALENDAR',
  HEDGING_PRESSURE: 'HEDGING_PRESSURE',
  PROGRAM_DETECTION: 'PROGRAM_DETECTION',
  SIGNAL_CREATED: 'SIGNAL_CREATED',
  SIGNAL_UPDATED: 'SIGNAL_UPDATED',
  MARKET_BRIEF: 'MARKET_BRIEF',
  KILLZONE_ACTIVATED: 'KILLZONE_ACTIVATED',
  KILLZONE_DEACTIVATED: 'KILLZONE_DEACTIVATED',
  PRICE_TICK: 'PRICE_TICK',
  MARKET_HOLIDAY: 'MARKET_HOLIDAY',
  UOA: 'UOA',
  UOA_STATUS: 'UOA_STATUS',
} as const;
```

These string values must exactly match the `eventType` field emitted by the Python backend's `serialize()` function in `websocket/serializers.py`. The TypeScript type system enforces that all subscribe/publish calls use one of these known keys, catching typos at compile time.

**Warning:** `PRICE_TICK` and `TRADE` are two distinct event types for the same underlying `TradeEvent`. The backend emits both: `PRICE_TICK` carries only timestamp+price (for the live price line); `TRADE` carries the full event (for the large trade tracker). Do not conflate them.

---

## 24.3 `WebSocketDataSource` — Exponential Backoff Reconnection with Jitter

**File:** `client/src/services/data-source/WebSocketDataSource.ts`

`WebSocketDataSource` manages the WebSocket lifecycle including automatic reconnection:

```typescript
private static readonly BASE_DELAY_MS = 1000;
private static readonly MAX_DELAY_MS = 30000;
private static readonly MAX_JITTER_MS = 1000;

private calculateBackoff(): number {
  const exponentialDelay = Math.min(
    WebSocketDataSource.MAX_DELAY_MS,
    WebSocketDataSource.BASE_DELAY_MS * Math.pow(2, this.reconnectAttempts)
  );
  const jitter = Math.random() * WebSocketDataSource.MAX_JITTER_MS;
  return exponentialDelay + jitter;
}
```

The backoff sequence: 1s → 2s → 4s → 8s → 16s → 30s (capped). Each delay has up to 1 second of random jitter to prevent multiple browser tabs from reconnecting in synchrony and creating a burst of simultaneous connections to the backend.

`intentionalClose` distinguishes a deliberate `disconnect()` call (no reconnect) from a network drop (reconnect). Setting `intentionalClose = true` suppresses the `scheduleReconnect()` call in the `onclose` handler.

**Scalability:** The reconnection logic is entirely client-side. The backend does not track reconnect state. Each new WebSocket connection triggers the full client handshake sequence in `WebSocketServer._handler()` (holidays, brief, UOA status, buffer replay). For a reconnecting client, this replays ~600 buffered events — completing in under 100ms on LAN.

---

## 24.4 Connection State Machine (CONNECTING → CONNECTED → DISCONNECTED → RECONNECTING)

**File:** `client/src/services/data-source/WebSocketDataSource.ts`

```
           connect()
               │
               ▼
          CONNECTING ──── onopen ────► CONNECTED
               │                          │
               │                        onclose
               │                          │
          RECONNECTING ◄── scheduleReconnect ◄─ DISCONNECTED
               │
           connect()
               │
               ▼
          CONNECTING ...
```

`setConnectionState()` logs every transition to the browser console and is idempotent (no-op if the state is unchanged). The connection state is not currently exposed to the React UI — components do not show a "reconnecting" indicator. This is an intentional UX decision for the current iteration: the dashboard continues displaying last-known state during a brief reconnect, and the data updates resume automatically when connection is restored.

---

## 24.5 `MockDataSource` and `MockOrchestrator` — Development Without a Backend

**Files:** `client/src/services/data-source/MockDataSource.ts`, `client/src/services/mocks/MockOrchestrator.ts`

`MockDataSource` implements `DataSource` with an internal listener map. It is passive — it does not generate data itself. Data is pushed into it by `MockOrchestrator.start()` which schedules periodic calls to `mockDataSource.emit()` for each event type.

`MockOrchestrator` drives the full dashboard by emitting synthetic events at realistic intervals:
- Trade events: ~5/second (simulating a normal GC session)
- Delta updates: every 1 second
- VPIN updates: every 5 seconds (one mock bucket per tick)
- Absorption events: random 20–60 second intervals
- Killzone events: at session boundary times

This allows developing and testing all UI components without any backend dependency.

---

## 24.6 Mock Fixture Generators

**Files:** `client/src/services/mocks/` (15 files)

Each indicator has a corresponding mock generator file (e.g. `mockAbsorption.ts`, `mockVPIN.ts`, `mockSignals.ts`). Generators produce data that matches the TypeScript interfaces in `client/src/types/events.ts`, ensuring that mock data exercises the same code paths as real backend data.

**Design Decision:** Mock generators are kept in separate files rather than hard-coded in `MockOrchestrator` so that individual generators can be imported in component-level tests (e.g. Storybook stories, Vitest component tests) without instantiating the full orchestrator.

---

## 24.7 `DataSourceContext` — React Context Provider and `useDataSource` Hook

**File:** `client/src/contexts/DataSourceContext.tsx`

`DataSourceContext` is a thin context wrapper:

```tsx
export function useDataSource(): DataSource {
  const ctx = useContext(DataSourceContext);
  if (!ctx) {
    throw new Error('useDataSource must be used within a DataSourceProvider');
  }
  return ctx;
}
```

The `DataSourceProvider` is mounted at the root of the app in `App.tsx`, wrapping all children. Every component that needs to subscribe to backend events calls `useDataSource()` — never importing the data source instance directly. This makes component testing straightforward: render any component inside a `DataSourceProvider` with a `MockDataSource` and all subscriptions work without modification.

**Assumptions:** Only one `DataSource` instance exists at a time. If two `DataSourceProvider` instances were nested (never intentional), the inner one would shadow the outer. The check `if (!ctx)` in `useDataSource` only catches the case where the hook is called outside any provider — not the nesting case.
