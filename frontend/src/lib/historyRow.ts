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

/**
 * Next-page `before` cursor from a RAW (un-normalized) history row's cursor field.
 *
 * The backend coerces `before` to INTEGER seconds (`int(before)`) and filters
 * STRICTLY-before that whole second (`ts_col < datetime(int(before))`, history_api
 * §get_history), while real timestamps carry MICROSECONDS. So no single integer
 * cursor can be both dup-free and skip-free at a page boundary: rounding down skips
 * same-second-older rows, rounding up re-fetches the boundary. We therefore return
 * `floor(oldest) + 1` — the whole boundary second is always re-fetched (never
 * skipped), and the caller dedups the re-fetched rows (see `historyRowKey`). Reads
 * the RAW row (not the `Math.round`-coerced display value) so sub-second precision
 * isn't lost before the floor. ISO string → parsed; numeric (mock / pre-coerced) →
 * used directly; anything else → `null` (caller stops paging).
 */
export function nextHistoryCursor(
  row: Record<string, unknown> | undefined,
  cursorField: string,
): number | null {
  const raw = row?.[cursorField];
  if (typeof raw === 'number' && Number.isFinite(raw)) return Math.floor(raw) + 1;
  if (typeof raw === 'string') {
    const ms = Date.parse(raw);
    if (!Number.isNaN(ms)) return Math.floor(ms / 1000) + 1;
  }
  return null;
}

/**
 * Stable dedup key for a RAW history row. The `floor(oldest)+1` over-fetch cursor
 * (see `nextHistoryCursor`) always re-fetches the boundary second, so the shared
 * pagers dedup accumulated rows by this key. A re-fetched row is byte-identical to
 * its first fetch (same persisted row → same serializer → same JSON), so its key
 * collides and it is dropped; two genuinely-distinct rows differ in at least one
 * field (incl. the microsecond ISO cursor) and are kept — this is a superset of the
 * tape's D-H9 id, so it can never wrongly merge distinct rows. Keyed on the RAW row
 * (pre-`normalizeHistoryRows`) so the microsecond cursor still distinguishes rows
 * that share a rounded display second.
 */
export function historyRowKey(row: Record<string, unknown>): string {
  return JSON.stringify(row);
}
