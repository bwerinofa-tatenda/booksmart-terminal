/**
 * Shared types + pure helpers for the Phase 5 WebSocket worker.
 *
 * The actual `Worker` glue lives in `ws.worker.ts`; this module stays
 * runtime-agnostic so its decode/dispatch helpers can be exercised directly
 * in vitest (where Worker + WebSocket are not available without a browser).
 */

import { decode as msgpackDecode } from "@msgpack/msgpack";

// ---------------------------------------------------------------------------
// Wire protocol constants — must stay in sync with the Python server.
// ---------------------------------------------------------------------------

export const WIRE_PROTOCOL_BINARY = "booksmart-binary-v1";
export const WIRE_PROTOCOL_JSON = "booksmart-json-v1";
export const WIRE_SUBPROTOCOLS: string[] = [
  WIRE_PROTOCOL_BINARY,
  WIRE_PROTOCOL_JSON,
];

// Auth subprotocol prefix — the session token rides as `booksmart-auth.<token>`.
export const WIRE_PROTOCOL_AUTH_PREFIX = "booksmart-auth.";

/**
 * Build a FRESH per-connection subprotocol array carrying the session token.
 *
 * The shared `WIRE_SUBPROTOCOLS` constant is NEVER mutated — every connection
 * gets its own array `[...WIRE_SUBPROTOCOLS, 'booksmart-auth.<token>']`. When no
 * token is supplied (e.g. the one-shot login socket) the wire subprotocols are
 * returned unchanged (still a fresh copy).
 */
export function buildConnectionSubprotocols(token?: string): string[] {
  const base = [...WIRE_SUBPROTOCOLS];
  if (token) {
    base.push(WIRE_PROTOCOL_AUTH_PREFIX + token);
  }
  return base;
}

// ---------------------------------------------------------------------------
// Command messages: main thread → worker
// ---------------------------------------------------------------------------

export type WorkerCommand =
  | { cmd: "connect"; url: string; token?: string }
  | { cmd: "disconnect" }
  | { cmd: "reconnect" }
  | { cmd: "publish"; message: string }
  | { cmd: "request"; reqId: string; action: string; params?: Record<string, unknown> };

// ---------------------------------------------------------------------------
// Event messages: worker → main thread
// ---------------------------------------------------------------------------

export type WorkerConnectionStatus =
  | "connecting"
  | "connected"
  | "disconnected"
  | "reconnecting";

export type WorkerMessage =
  | { type: "status"; status: WorkerConnectionStatus; protocol?: string }
  | { type: "event"; event: Record<string, unknown> }
  | { type: "error"; message: string }
  // Auth/connection failure: the socket closed before it ever opened (a
  // rejected WS upgrade surfaces in the browser as a generic error / 1006
  // close, NOT an observable 401). The main thread routes this to login and
  // the worker stops its reconnect loop.
  | { type: "unauthorized" };

// ---------------------------------------------------------------------------
// Pure frame decoder — returns the parsed object graph or throws.
//
// Exposed as a standalone function (not a method) so vitest can exercise it
// without spawning a Worker. The caller is responsible for narrowing on the
// returned object's `eventType` field to drive subscriber dispatch.
// ---------------------------------------------------------------------------

export function decodeFrame(
  data: string | ArrayBuffer | Uint8Array,
): Record<string, unknown> {
  if (typeof data === "string") {
    return JSON.parse(data) as Record<string, unknown>;
  }
  const view = data instanceof Uint8Array ? data : new Uint8Array(data);
  return msgpackDecode(view) as Record<string, unknown>;
}

// ---------------------------------------------------------------------------
// Request/reply framing.
//
// `request(action, params)` is carried over the existing socket as a JSON
// frame `{ action, reqId, ...params }`; the server answers with a frame whose
// `eventType` is "REPLY" and whose `reqId` echoes the request. The worker
// forwards that REPLY like any other event; the main-thread shim correlates
// the pending promise by `reqId`.
// ---------------------------------------------------------------------------

export const REPLY_EVENT_TYPE = "REPLY";

export interface ReplyFrame {
  eventType: typeof REPLY_EVENT_TYPE;
  reqId: string;
  ok: boolean;
  data?: unknown;
  error?: string;
}

export function buildRequestFrame(
  reqId: string,
  action: string,
  params?: Record<string, unknown>,
): string {
  return JSON.stringify({ action, reqId, ...(params ?? {}) });
}

export function isReplyFrame(
  frame: Record<string, unknown>,
): frame is ReplyFrame & Record<string, unknown> {
  return (
    frame.eventType === REPLY_EVENT_TYPE && typeof frame.reqId === "string"
  );
}

// ---------------------------------------------------------------------------
// Exponential backoff helper — shared between worker and tests.
// ---------------------------------------------------------------------------

export const BACKOFF_BASE_MS = 1000;
export const BACKOFF_MAX_MS = 30_000;
export const BACKOFF_JITTER_MS = 1_000;

export function computeBackoffMs(
  attempts: number,
  rand: () => number = Math.random,
): number {
  const exponential = Math.min(
    BACKOFF_MAX_MS,
    BACKOFF_BASE_MS * Math.pow(2, attempts),
  );
  const jitter = rand() * BACKOFF_JITTER_MS;
  return exponential + jitter;
}
