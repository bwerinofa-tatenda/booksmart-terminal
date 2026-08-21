/**
 * Dedicated WebSocket worker (§2.6 port of v1 `ws.worker.ts`).
 *
 * Owns ONE live `WebSocket` so JSON.parse + msgpack.decode run off the main
 * thread. Handles subprotocol negotiation, reconnect/backoff, and the
 * close-before-open → unauthorized route. Decoded events are forwarded via
 * `postMessage`; HELLO is unwrapped (`.data`) so subscribers see it flat. A
 * BKH2 column is forwarded whole and TRANSFERRED, not copied. Which of the two
 * a frame becomes is `frameToWorkerMessage`'s decision, in `protocol.ts`,
 * because the branch order matters and this handler cannot be reached from a
 * test.
 *
 *   main → worker: WorkerCommand
 *   worker → main: WorkerMessage
 */

import { computeBackoffMs } from './backoff';
import { decodeFrame } from './codec';
import { classifyClose, classifyProbeResult } from './reconnectPolicy';
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  frameToWorkerMessage,
  type WorkerCommand,
  type WorkerMessage,
} from './protocol';

// A DedicatedWorker is single-tenant, so plain closure state is safe.
let ws: WebSocket | null = null;
let url = '';
let authToken: string | undefined;
let intentionalClose = false;
let reconnectAttempts = 0;
let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
// In-flight token-less discrimination probe for a never-opened close (§5 P2 fix).
// Separate from `ws`; at most one at a time. See reconnectPolicy.classifyProbeResult.
let probeWs: WebSocket | null = null;
// Has THIS connect-session ever reached onopen? SESSION-scoped, not per-socket:
// reset to false ONLY when a `connect`/`reconnect` COMMAND starts a fresh session,
// never inside connect() itself (the internal reconnect loop must preserve it).
// Close while false = the initial upgrade was rejected (auth/connection failure)
// → route to login, no retry storm. Close while true = a post-open drop → keep
// backing off (transient; e.g. a backend restart). See reconnectPolicy.ts.
let sessionEverOpened = false;

// `DedicatedWorkerGlobalScope` isn't in the app tsconfig `lib` (which excludes
// `WebWorker` to keep the main-bundle types clean); cast to the minimum shape.
interface WorkerPostTarget {
  postMessage(msg: WorkerMessage, transfer?: Transferable[]): void;
  addEventListener(type: 'message', handler: (evt: MessageEvent) => void): void;
}
const workerSelf = self as unknown as WorkerPostTarget;

function post(msg: WorkerMessage, transfer?: Transferable[]): void {
  // Two calls rather than passing `undefined`: a postMessage given an empty or
  // undefined transfer list is spec-legal, but the two-argument form is what
  // the older Worker shims narrow on, and every existing caller posts nothing.
  if (transfer === undefined) {
    workerSelf.postMessage(msg);
    return;
  }
  workerSelf.postMessage(msg, transfer);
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

function cancelProbe(): void {
  if (!probeWs) return;
  probeWs.onopen = null;
  probeWs.onclose = null;
  probeWs.onerror = null;
  if (probeWs.readyState === WebSocket.OPEN || probeWs.readyState === WebSocket.CONNECTING) {
    probeWs.close();
  }
  probeWs = null;
}

// A never-opened close is ambiguous: a real 401-at-upgrade and an unreachable
// backend both surface as a generic 1006 with no onopen. Open ONE token-less
// probe (login-only upgrade path — no token, no session data) to disambiguate,
// then act on classifyProbeResult. The probe participates in the backoff cycle
// (one per unauthorized-classification event) — it is NOT a parallel retry loop.
function probeThenClassify(): void {
  let probe: WebSocket;
  try {
    probe = new WebSocket(url); // no auth subprotocol → server treats it as login-only
  } catch (err) {
    // Construction threw ⇒ treat as unreachable ⇒ keep session, keep backing off.
    console.error('[ws-worker] probe construction failed', err);
    scheduleReconnect();
    return;
  }
  probeWs = probe;
  const settle = (opened: boolean): void => {
    if (probeWs !== probe) return; // superseded by disconnect/reconnect — ignore
    cancelProbe();
    if (classifyProbeResult(opened) === 'unauthorized') {
      post({ type: 'unauthorized' });
    } else {
      scheduleReconnect();
    }
  };
  probe.onopen = () => settle(true);
  probe.onclose = () => settle(false);
  probe.onerror = () => {
    // The real outcome arrives via onclose; an error alone does not settle.
  };
}

function connect(): void {
  cancelProbe();
  if (ws) {
    ws.onopen = null;
    ws.onclose = null;
    ws.onerror = null;
    ws.onmessage = null;
    if (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING) {
      ws.close();
    }
    ws = null;
  }

  post({ type: 'status', status: reconnectAttempts === 0 ? 'connecting' : 'reconnecting' });

  try {
    // Fresh per-connection subprotocol array carrying the token — the shared
    // WIRE_SUBPROTOCOLS constant is never mutated.
    const sock = new WebSocket(url, buildConnectionSubprotocols(authToken));
    sock.binaryType = 'arraybuffer';
    ws = sock;

    sock.onopen = () => {
      sessionEverOpened = true;
      reconnectAttempts = 0;
      post({ type: 'status', status: 'connected', protocol: sock.protocol || undefined });
    };

    sock.onclose = () => {
      post({ type: 'status', status: 'disconnected' });
      const disposition = classifyClose(intentionalClose, sessionEverOpened);
      if (disposition === 'unauthorized') {
        // Never-opened close: a token-less probe disambiguates a real 401 from an
        // unreachable backend BEFORE we clear the session. See probeThenClassify.
        probeThenClassify();
        return;
      }
      if (disposition === 'reconnect') scheduleReconnect();
      // 'stopped' (intentional close) → do nothing.
    };

    sock.onerror = () => {
      // The real state transition arrives via onclose; surface a hint only.
      post({ type: 'error', message: 'WebSocket error (see onclose)' });
    };

    sock.onmessage = (evt: MessageEvent) => {
      try {
        const routed = frameToWorkerMessage(decodeFrame(evt.data as string | ArrayBuffer));
        if (routed !== null) {
          post(routed.msg, routed.transfer);
        }
      } catch (err) {
        // Log with the raw error here too (cold-open review 2026-07-20) — the
        // main-thread record only carries the flattened message.
        console.error('[ws-worker] decode failed', err);
        post({
          type: 'error',
          message: `decode failed: ${err instanceof Error ? err.message : String(err)}`,
        });
      }
    };
  } catch (err) {
    post({
      type: 'error',
      message: `WebSocket construction failed: ${err instanceof Error ? err.message : String(err)}`,
    });
    post({ type: 'status', status: 'disconnected' });
    scheduleReconnect();
  }
}

function disconnect(): void {
  intentionalClose = true;
  clearReconnectTimer();
  cancelProbe();
  if (ws) {
    ws.close();
    ws = null;
  }
  post({ type: 'status', status: 'disconnected' });
}

function publish(message: string): void {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(message);
  else post({ type: 'error', message: 'publish dropped: WebSocket not open' });
}

function request(reqId: string, action: string, params?: Record<string, unknown>): void {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(buildRequestFrame(reqId, action, params));
  } else {
    post({ type: 'error', message: `request dropped: WebSocket not open (reqId=${reqId})` });
  }
}

workerSelf.addEventListener('message', (evt: MessageEvent) => {
  const cmd = evt.data as WorkerCommand;
  switch (cmd.cmd) {
    case 'connect':
      url = cmd.url;
      authToken = cmd.token;
      intentionalClose = false;
      reconnectAttempts = 0;
      sessionEverOpened = false;
      connect();
      break;
    case 'disconnect':
      disconnect();
      break;
    case 'reconnect':
      intentionalClose = false;
      reconnectAttempts = 0;
      sessionEverOpened = false;
      connect();
      break;
    case 'publish':
      publish(cmd.message);
      break;
    case 'request':
      request(cmd.reqId, cmd.action, cmd.params);
      break;
    default:
      post({ type: 'error', message: `unknown command: ${JSON.stringify(cmd)}` });
  }
});

// Tiny export so TS/Vite treat this as an ES module (required by `{type:'module'}`).
export {};
