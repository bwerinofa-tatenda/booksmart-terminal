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

/* -- HELLO wire-shape unwrap + ts normalization ---------------------------- */

/**
 * The two top-level wire fields carrying an event's own epoch. The live backend
 * serializes these as ISO strings; the mock (and `types/events.ts`) use numeric
 * epoch SECONDS — so at ingest we coerce ISO → epoch seconds, giving both feeds
 * the numeric shape the guards/consumers expect (§5 P3 carry-in). NOTE:
 * `exchange_timestamp` (TRADE) is deliberately NOT in this set — it stays ISO and
 * is parsed later on the chart hot path (P4a).
 */
const EPOCH_FIELDS = ['ts', 'timestamp'] as const;

/**
 * ISO-8601 date-time → epoch SECONDS, assuming UTC for a tz-LESS date-time.
 *
 * The signal serializers deliberately STRIP the `+00:00` suffix (serializers.py —
 * SIGNAL_CREATED :375-376, `normalize_signal_full` :478-479), so a signal `timestamp`
 * arrives as a tz-LESS ISO date-time that MEANS UTC. `Date.parse` reads a no-offset
 * date-TIME as LOCAL, skewing the epoch by the machine's UTC offset (board ages +
 * chart pins). We append `Z` when the date-time carries NO tz designator so the epoch
 * is tz-INDEPENDENT. A string that already carries `Z`/`±HH:MM` is parsed untouched —
 * every OTHER wire field keeps its offset (the DB columns are `TIMESTAMPTZ`, so both
 * the live serializers and history `_iso` emit `isoformat()` WITH `+00:00`), so this
 * rule is UNIVERSAL-safe: a no-op on zoned strings, a correction only on the tz-less
 * (signal) ones. A non-date-time / unparseable string returns null.
 */
export function isoToEpochSeconds(v: string): number | null {
  // Only a date-TIME (`T`) with no trailing tz designator is assumed UTC; a
  // date-only or already-zoned string is handed to Date.parse unchanged.
  const zoned = /(?:[zZ]|[+-]\d{2}:?\d{2})$/.test(v);
  const s = v.includes('T') && !zoned ? `${v}Z` : v;
  const ms = Date.parse(s);
  return Number.isNaN(ms) ? null : Math.round(ms / 1000);
}

/**
 * ISO-8601 string → epoch SECONDS (matching the mock's numeric shape). A value
 * that is already a number passes through untouched; a missing field stays
 * missing; an unparseable string is left as-is (a downstream `finiteNumber`
 * guard then reads it as `null` → the phase's "—" state — never NaN arithmetic).
 */
function normalizeEpoch(v: unknown): unknown {
  if (typeof v !== 'string') return v;
  const epoch = isoToEpochSeconds(v);
  return epoch === null ? v : epoch;
}

/**
 * Broadcast events are FLAT `{eventType, ...fields}`; HELLO alone nests under
 * `data` (`{eventType:'HELLO', data:{product, server}}`). Flatten HELLO so every
 * event reaches subscribers uniformly flat, and coerce the `ts`/`timestamp`
 * epoch fields to numbers so mock and live share one numeric shape.
 */
export function normalizeFrame(frame: Record<string, unknown>): Record<string, unknown> {
  let out = frame;
  if (
    frame.eventType === 'HELLO' &&
    typeof frame.data === 'object' &&
    frame.data !== null &&
    !Array.isArray(frame.data)
  ) {
    out = { eventType: 'HELLO', ...(frame.data as Record<string, unknown>) };
  }
  // Coerce ISO epochs only when present as a string (real wire); copy-on-write so
  // an already-numeric frame is returned untouched (no needless allocation).
  for (const key of EPOCH_FIELDS) {
    const raw = out[key];
    if (typeof raw === 'string') {
      const normalized = normalizeEpoch(raw);
      if (normalized !== raw) {
        if (out === frame) out = { ...frame };
        out[key] = normalized;
      }
    }
  }
  return out;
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
