/**
 * Wire protocol constants, subprotocol builder, request framing, and the
 * main↔worker message types (§2.6 port of `wsWorkerProtocol.ts`).
 *
 * Must stay in sync with the Python server.
 */

const WIRE_PROTOCOL_BINARY = 'booksmart-binary-v1';
const WIRE_PROTOCOL_JSON = 'booksmart-json-v1';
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

const REPLY_EVENT_TYPE = 'REPLY';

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

/* -- restored-frame staleness marker (S43) --------------------------------- */

/**
 * Envelope key the server stamps onto every frame it restores from its on-disk
 * replay rings at boot (`server.py::_mark_restored`), carrying that file's
 * `saved_at` epoch SECONDS. Not a `ws_contract` event field — it rides alongside
 * the event's own fields on any event type, and only on frames that came off disk.
 */
const RESTORED_FROM_FIELD = 'restored_from';

/**
 * The frame's restore epoch (seconds), or `null` when it is LIVE.
 *
 * Nothing else on the wire can answer this: a restored frame is byte-identical to
 * a live one apart from this key, and the frame's own timestamp cannot separate a
 * dead-session replay from a legitimately slow-moving live snapshot.
 *
 * This answers "IS it restored", not "how old is it" — the stamp is the state
 * file's save time, which overstates freshness by up to days. Anything DISPLAYING
 * an age wants `restoredDataEpoch` below.
 */
export function restoredFrom(frame: Record<string, unknown>): number | null {
  const v = frame[RESTORED_FROM_FIELD];
  return typeof v === 'number' && Number.isFinite(v) ? v : null;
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

/**
 * The epoch (seconds) a restored frame's DATA is as of, or `null` when it is live.
 *
 * `restored_from` on its own is the state FILE's `saved_at` — when the server last
 * flushed on shutdown — which is structurally decoupled from when the data stopped
 * moving, and is always the NEWER of the pair. On the fossil rings S43 exists to
 * expose they differ by DAYS (a PRICE_TICK whose own time is 07-19 restored from a
 * 07-25 save), so presenting the stamp as the data's age makes dead data look
 * FRESHER than it is — the one direction a staleness badge must never err in.
 *
 * The frame's own `ts`/`timestamp` is the data time, and `normalizeFrame` has
 * already coerced both to epoch seconds by the time this runs, so take the OLDER of
 * the two. A frame carrying no usable own epoch falls back to the stamp: still
 * correctly flagged as restored, just dated less precisely. `> 0` rejects a
 * zero/negative epoch, which would otherwise date the whole badge to 1970.
 */
export function restoredDataEpoch(frame: Record<string, unknown>): number | null {
  const stamp = restoredFrom(frame);
  if (stamp === null) return null;
  let oldest = stamp;
  for (const key of EPOCH_FIELDS) {
    const own = frame[key];
    if (typeof own === 'number' && Number.isFinite(own) && own > 0 && own < oldest) oldest = own;
  }
  return oldest;
}

/* -- main → worker commands ------------------------------------------------ */

export type WorkerCommand =
  | { cmd: 'connect'; url: string; token?: string }
  | { cmd: 'disconnect' }
  | { cmd: 'reconnect' }
  | { cmd: 'publish'; message: string }
  | { cmd: 'request'; reqId: string; action: string; params?: Record<string, unknown> };

/* -- worker → main messages ------------------------------------------------ */

type WorkerConnectionStatus = 'connecting' | 'connected' | 'disconnected' | 'reconnecting';

export type WorkerMessage =
  | { type: 'status'; status: WorkerConnectionStatus; protocol?: string }
  | { type: 'event'; event: Record<string, unknown> }
  // One BKH2 column, still encoded. The buffer is TRANSFERRED rather than
  // cloned, so the worker's view of it is detached the moment this is posted
  // and the main thread owns the only copy. Decoding is the receiver's job:
  // `decodeBkh2` produces a `HeatmapHistoryColumn`, which is the same type the
  // history fetch returns, so live and stored columns join with no adapter.
  | { type: 'heat'; frame: ArrayBuffer }
  | { type: 'error'; message: string }
  // Socket closed before it ever opened = rejected WS upgrade (auth/connection
  // failure surfaces as a generic 1006, not an observable 401). The worker stops
  // retrying; the main thread routes to login.
  | { type: 'unauthorized' };

/** A message to post, with the buffers to hand over rather than copy. */
export interface RoutedFrame {
  msg: WorkerMessage;
  transfer?: Transferable[];
}

/**
 * Route one decoded frame to the message the worker posts, or `null` for
 * nothing postable.
 *
 * Extracted from `sock.onmessage` because the ORDER of the two branches is the
 * defect worth pinning and a worker's own handler cannot be reached from a
 * test. A `Uint8Array` satisfies `typeof x === 'object'`, so a column reaching
 * the event branch first is not a type error and not a crash: it is posted as
 * an event, its bytes copied instead of transferred, and the column silently
 * never arrives.
 */
export function frameToWorkerMessage(
  decoded: Record<string, unknown> | Uint8Array,
): RoutedFrame | null {
  if (decoded instanceof Uint8Array) {
    // The whole-buffer case is the live one: `decodeFrame` builds its view
    // with `new Uint8Array(data)` over the buffer the socket delivered, so
    // handing that buffer over detaches the worker's only reference and costs
    // no copy. That is the path 20 Hz runs on and it stays zero-copy.
    //
    // A view that does NOT span its buffer takes the copy instead, and both
    // halves of that are load-bearing. `.buffer` reads from byte zero for the
    // buffer's whole length, so it is the wrong bytes; and transferring it
    // would detach every other view onto the same buffer, so widening the
    // frame is not the fix either. `slice()` gives a buffer holding exactly
    // this frame, which is then ours to hand over. `decodeBkh2` already reads
    // `byteOffset` and `byteLength`, so this makes the two agree rather than
    // introducing a rule (council minor N6).
    // One check, not two: a view can never end past its buffer, so a
    // byteLength equal to the buffer's already forces byteOffset to zero.
    // Naming byteOffset as well would read better and be a condition no test
    // can pin, since no view satisfies one half and not the other.
    const whole = decoded.byteLength === decoded.buffer.byteLength;
    const frame = (whole ? decoded.buffer : decoded.slice().buffer) as ArrayBuffer;
    return { msg: { type: 'heat', frame }, transfer: [frame] };
  }
  if (decoded && typeof decoded === 'object') {
    return { msg: { type: 'event', event: normalizeFrame(decoded) } };
  }
  return null;
}
