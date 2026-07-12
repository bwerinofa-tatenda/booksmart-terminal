/**
 * Wire protocol constants, subprotocol builder, request framing, and the
 * main↔worker message types (§2.6 port of `wsWorkerProtocol.ts`).
 *
 * Must stay in sync with the Python server.
 */

export const WIRE_PROTOCOL_BINARY = 'booksmart-binary-v1';
export const WIRE_PROTOCOL_JSON = 'booksmart-json-v1';
export const WIRE_SUBPROTOCOLS: readonly string[] = [WIRE_PROTOCOL_BINARY, WIRE_PROTOCOL_JSON];

/** Auth subprotocol prefix — the session token rides as `booksmart-auth.<token>`. */
export const WIRE_PROTOCOL_AUTH_PREFIX = 'booksmart-auth.';

/**
 * Build a FRESH per-connection subprotocol array carrying the session token.
 * The shared `WIRE_SUBPROTOCOLS` constant is NEVER mutated (v1 bug: mutating a
 * shared array leaked the token across sockets). No token (login socket) → the
 * wire subprotocols only, still a fresh copy.
 */
export function buildConnectionSubprotocols(token?: string): string[] {
  const base = [...WIRE_SUBPROTOCOLS];
  if (token) base.push(WIRE_PROTOCOL_AUTH_PREFIX + token);
  return base;
}

export const REPLY_EVENT_TYPE = 'REPLY';

export interface ReplyFrame {
  eventType: typeof REPLY_EVENT_TYPE;
  reqId: string;
  ok: boolean;
  data?: unknown;
  error?: string;
}

/**
 * Build a request frame. `action`/`reqId` are spread LAST so caller `params` can
 * never overwrite the control fields (hardening council).
 */
export function buildRequestFrame(
  reqId: string,
  action: string,
  params?: Record<string, unknown>,
): string {
  return JSON.stringify({ ...(params ?? {}), action, reqId });
}

export function isReplyFrame(frame: Record<string, unknown>): frame is ReplyFrame & Record<string, unknown> {
  return frame.eventType === REPLY_EVENT_TYPE && typeof frame.reqId === 'string';
}

/* -- HELLO wire-shape unwrap ----------------------------------------------- */

/**
 * Broadcast events are FLAT `{eventType, ...fields}`; HELLO alone nests under
 * `data` (`{eventType:'HELLO', data:{product, server}}`). Flatten HELLO so every
 * event reaches subscribers uniformly flat. All other frames pass through.
 */
export function normalizeFrame(frame: Record<string, unknown>): Record<string, unknown> {
  if (
    frame.eventType === 'HELLO' &&
    typeof frame.data === 'object' &&
    frame.data !== null &&
    !Array.isArray(frame.data)
  ) {
    return { eventType: 'HELLO', ...(frame.data as Record<string, unknown>) };
  }
  return frame;
}

/* -- main → worker commands ------------------------------------------------ */

export type WorkerCommand =
  | { cmd: 'connect'; url: string; token?: string }
  | { cmd: 'disconnect' }
  | { cmd: 'reconnect' }
  | { cmd: 'publish'; message: string }
  | { cmd: 'request'; reqId: string; action: string; params?: Record<string, unknown> };

/* -- worker → main messages ------------------------------------------------ */

export type WorkerConnectionStatus = 'connecting' | 'connected' | 'disconnected' | 'reconnecting';

export type WorkerMessage =
  | { type: 'status'; status: WorkerConnectionStatus; protocol?: string }
  | { type: 'event'; event: Record<string, unknown> }
  | { type: 'error'; message: string }
  // Socket closed before it ever opened = rejected WS upgrade (auth/connection
  // failure surfaces as a generic 1006, not an observable 401). The worker stops
  // retrying; the main thread routes to login.
  | { type: 'unauthorized' };
