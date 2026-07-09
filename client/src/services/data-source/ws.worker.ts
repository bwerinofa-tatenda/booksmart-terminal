/**
 * Phase 5 — dedicated WebSocket worker.
 *
 * Owns the live `WebSocket` connection so `JSON.parse` + `msgpack.decode`
 * run off the main thread. Decoded events are forwarded via `postMessage`,
 * where the structured-clone cost is paid once on transfer and zero
 * additional JS work runs before subscribers are invoked.
 *
 * Protocol:
 *   - main → worker: { cmd: 'connect' | 'disconnect' | 'reconnect' | 'publish', ... }
 *   - worker → main: { type: 'status' | 'event' | 'error', ... }
 *
 * Reconnection, backoff, and subprotocol negotiation are all handled here
 * so the main thread only needs to react to status transitions.
 */

import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  computeBackoffMs,
  decodeFrame,
  WIRE_PROTOCOL_BINARY,
  type WorkerCommand,
  type WorkerMessage,
} from "./wsWorkerProtocol";

// Module-scoped state. A DedicatedWorker is single-tenant, so plain closure
// state is safe (no cross-instance leakage possible).
let ws: WebSocket | null = null;
let url = "";
let authToken: string | undefined;
let intentionalClose = false;
let reconnectAttempts = 0;
let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
// Whether the CURRENT socket reached `onopen`. A close while this is false
// (close-before-open) means the upgrade was rejected — an auth/connection
// failure — so we route to login and stop reconnecting rather than storm.
let everOpened = false;

// `DedicatedWorkerGlobalScope` isn't in the app tsconfig's `lib` array
// (which intentionally excludes `WebWorker` to keep the main-bundle types
// clean), so we cast through the minimum structural shape we actually use.
interface WorkerPostTarget {
  postMessage(msg: WorkerMessage): void;
  addEventListener(
    type: "message",
    handler: (evt: MessageEvent) => void,
  ): void;
}
const workerSelf = self as unknown as WorkerPostTarget;

function post(msg: WorkerMessage): void {
  workerSelf.postMessage(msg);
}

function clearReconnectTimer(): void {
  if (reconnectTimer !== null) {
    clearTimeout(reconnectTimer);
    reconnectTimer = null;
  }
}

function scheduleReconnect(): void {
  clearReconnectTimer();
  const delay = computeBackoffMs(reconnectAttempts);
  reconnectAttempts += 1;
  reconnectTimer = setTimeout(() => {
    reconnectTimer = null;
    connect();
  }, delay);
}

function connect(): void {
  if (ws) {
    // Detach handlers on the old socket to avoid double-dispatching during
    // the CLOSING → CLOSED transition that follows.
    ws.onopen = null;
    ws.onclose = null;
    ws.onerror = null;
    ws.onmessage = null;
    if (
      ws.readyState === WebSocket.OPEN ||
      ws.readyState === WebSocket.CONNECTING
    ) {
      ws.close();
    }
    ws = null;
  }

  post({
    type: "status",
    status: reconnectAttempts === 0 ? "connecting" : "reconnecting",
  });

  everOpened = false;

  try {
    // Fresh per-connection array carrying the session token — the shared
    // WIRE_SUBPROTOCOLS constant is never mutated.
    const sock = new WebSocket(url, buildConnectionSubprotocols(authToken));
    sock.binaryType = "arraybuffer";
    ws = sock;

    sock.onopen = () => {
      everOpened = true;
      reconnectAttempts = 0;
      post({
        type: "status",
        status: "connected",
        protocol: sock.protocol || undefined,
      });
    };

    sock.onclose = () => {
      post({ type: "status", status: "disconnected" });
      if (intentionalClose) {
        return;
      }
      if (!everOpened) {
        // Closed before ever opening = rejected upgrade (auth/connection
        // failure). Stop the reconnect loop and route to login; the user
        // must re-authenticate. Transient post-open drops fall through to
        // the reconnect path below.
        post({ type: "unauthorized" });
        return;
      }
      scheduleReconnect();
    };

    sock.onerror = () => {
      // The browser fires `error` right before `close` with no useful
      // details exposed to script. Surface it as a lightweight status
      // nudge; the real state transition arrives via onclose.
      post({ type: "error", message: "WebSocket error (see onclose)" });
    };

    sock.onmessage = (evt: MessageEvent) => {
      try {
        const frame = evt.data as string | ArrayBuffer;
        const decoded = decodeFrame(frame);
        if (decoded && typeof decoded === "object") {
          post({ type: "event", event: decoded });
        }
      } catch (err) {
        post({
          type: "error",
          message: `decode failed: ${err instanceof Error ? err.message : String(err)}`,
        });
      }
    };
  } catch (err) {
    post({
      type: "error",
      message: `WebSocket construction failed: ${err instanceof Error ? err.message : String(err)}`,
    });
    post({ type: "status", status: "disconnected" });
    scheduleReconnect();
  }
}

function disconnect(): void {
  intentionalClose = true;
  clearReconnectTimer();
  if (ws) {
    ws.close();
    ws = null;
  }
  post({ type: "status", status: "disconnected" });
}

function publish(message: string): void {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(message);
  } else {
    post({
      type: "error",
      message: "publish dropped: WebSocket not open",
    });
  }
}

function request(
  reqId: string,
  action: string,
  params?: Record<string, unknown>,
): void {
  // The server's REPLY frame arrives via `sock.onmessage` and is forwarded as
  // a normal `event` message; the main-thread shim correlates it by `reqId`.
  // When the socket isn't open we surface an error so the pending promise can
  // reject promptly instead of waiting out its timeout.
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(buildRequestFrame(reqId, action, params));
  } else {
    post({
      type: "error",
      message: `request dropped: WebSocket not open (reqId=${reqId})`,
    });
  }
}

workerSelf.addEventListener("message", (evt: MessageEvent) => {
  const cmd = evt.data as WorkerCommand;
  switch (cmd.cmd) {
    case "connect":
      url = cmd.url;
      authToken = cmd.token;
      intentionalClose = false;
      reconnectAttempts = 0;
      connect();
      break;
    case "disconnect":
      disconnect();
      break;
    case "reconnect":
      intentionalClose = false;
      reconnectAttempts = 0;
      connect();
      break;
    case "publish":
      publish(cmd.message);
      break;
    case "request":
      request(cmd.reqId, cmd.action, cmd.params);
      break;
    default:
      // TypeScript exhaustiveness guard.
      post({
        type: "error",
        message: `unknown command: ${JSON.stringify(cmd)}`,
      });
  }
});

// Tiny export so this file is treated as an ES module by TypeScript/Vite
// (required by `{ type: 'module' }` Worker construction).
export {};

// Re-export so the binary-subprotocol identifier is discoverable in
// bundler-visible metadata; harmless at runtime.
export { WIRE_PROTOCOL_BINARY };
