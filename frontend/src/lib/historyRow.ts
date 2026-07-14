/**
 * `get_history` reply-row epoch coercion (§5 P6 review — history/RANGE path).
 *
 * The LIVE tape gets ISO→epoch coercion for free: broadcast frames pass through
 * `normalizeFrame` (services/ws/protocol.ts) at the worker boundary. History-reply
 * ROWS do NOT — they arrive straight from `get_history`, and the real backend
 * serializes their `ts`/`timestamp` as ISO-8601 strings (history_api `_iso`/
 * `isoformat`). Left un-coerced, the number-only `finiteNumber` guard reads them as
 * `null` and every RANGE row is dropped (dead RANGE tape + empty stat tiles). This
 * mirrors `normalizeFrame`'s EPOCH_FIELDS coercion at the shared history boundary so
 * BOTH `useOrderflowHistory` (P6) and `useRangeHistory` (P5, and P7/P8 later) get it
 * from one place.
 *
 * Robust to BOTH shapes: an ISO string → epoch SECONDS; an already-numeric value
 * (mock / post-normalize live) passes through untouched; an absent field stays
 * absent; an unparseable string is left as-is (the downstream `finiteNumber` guard
 * then reads it as `null` = the phase's "—" null-state, never NaN arithmetic).
 * Copy-on-write: an all-numeric row keeps its object identity.
 */

/** The wire epoch fields carried by history rows (same set as `normalizeFrame`). */
const EPOCH_FIELDS = ['ts', 'timestamp'] as const;

/**
 * Coerce each row's epoch fields (`ts`/`timestamp` plus the domain's `cursorField`,
 * D-H2) from ISO strings to epoch SECONDS. `cursorField` is included explicitly so a
 * domain whose cursor is neither `ts` nor `timestamp` still pages correctly.
 */
export function normalizeHistoryRows(
  rows: readonly Record<string, unknown>[],
  cursorField: string,
): Record<string, unknown>[] {
  const fields: readonly string[] = (EPOCH_FIELDS as readonly string[]).includes(cursorField)
    ? EPOCH_FIELDS
    : [...EPOCH_FIELDS, cursorField];
  return rows.map((row) => {
    let out = row;
    for (const key of fields) {
      const raw = out[key];
      if (typeof raw === 'string') {
        const ms = Date.parse(raw);
        if (!Number.isNaN(ms)) {
          if (out === row) out = { ...row };
          out[key] = Math.round(ms / 1000);
        }
      }
    }
    return out;
  });
}
