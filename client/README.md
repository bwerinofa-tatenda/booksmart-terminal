# BookSmart Client

React + TypeScript + Vite frontend for the BookSmart market dashboard.

## Scripts

- `npm run dev` — start the Vite development server.
- `npm run build` — type-check and build a production bundle.
- `npm run lint` — run ESLint.
- `npm run test` — run Vitest once.
- `npm run test:watch` — run Vitest in watch mode.

## WebSocket transport

Live data flows through `WebSocketDataSource`, which now delegates socket I/O and frame decoding to `src/services/data-source/ws.worker.ts`.

- The main thread owns subscriptions and UI fan-out.
- The worker owns connection lifecycle, reconnect backoff, subprotocol negotiation, and frame decoding.
- JSON parsing and MessagePack decoding therefore stay off the main thread.

## Wire protocol negotiation

On connect, the client advertises these WebSocket subprotocols in order:

- `booksmart-binary-v1`
- `booksmart-json-v1`

The server may choose either:

- `booksmart-binary-v1` — frames are sent as MessagePack and decoded inside the worker.
- `booksmart-json-v1` — frames are sent as JSON text and decoded inside the worker.

Consumers of the `DataSource` interface should not care which wire format was negotiated. They always receive decoded event objects on the main thread.

On a live socket connection, the app receives handshake-style state events before normal replay and streaming continues.

- `UOA_STATUS` explains whether UOA is degraded or full.
- `OPTIONS_STATUS` always contains `eventType`, `connected`, and `message`.
- The latest `OPTIONS_STATUS` payload is replayed to new clients, and live clients receive transitions whenever the backend's authoritative options-feed state changes.

## Mock fallback behavior

If `VITE_WS_URL` is not set, `App.tsx` falls back to `MockDataSource`.

- In development, `MockOrchestrator` starts the fixture generators automatically.
- Mock mode now mirrors live mode's decoded event shape by delivering callback payloads with `eventType` attached.
- Mock mode does not exercise live options discovery, unsupported-symbol filtering, or queue-overflow behavior.
- This keeps chart/panel consumers aligned with the live worker-backed path.

## Signal payload contract

Live signal payloads may carry `entry_price: null` and `stop_loss: null` until those levels are known.

- `client/src/types/events.ts` reflects that nullability.
- `components/panels/Signals.tsx` already renders those fields defensively.

## Environment

- `VITE_WS_URL` — BookSmart WebSocket endpoint. Example: `ws://localhost:8765`

If this variable is omitted, the app runs against local mock generators instead of the live socket.
