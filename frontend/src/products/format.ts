/**
 * Number/price formatting keyed off HELLO product facts (D26). NEVER hardcode a
 * tick size or decimal count — `price_decimals` comes from ProductContext, and a
 * missing value renders "—" (the UI never guesses formatting before HELLO).
 *
 * `fmtDelta` has TWO forms (mockup: strip chip `+1.2k` vs table `+1,240`):
 *  - COMPACT — `|v|≥1000 → "1.2k"` (one decimal); used in chips, badges, peek stats.
 *  - FULL    — always-signed, thousands-separated integer; used in table cells / kv.
 * Both sign with `+` / U+2212 minus (matching the mockup's typography).
 */

/** U+2212 minus sign (mockup uses it for negatives, not ASCII hyphen). */
const MINUS = '−';
const EMDASH = '—';

/** Price to the product's decimals; `—` if unavailable / non-finite. */
export function fmtPrice(v: number | null | undefined, decimals: number): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  return v.toFixed(decimals);
}

/** Compact signed delta: `|v|≥1000 → "1.2k"` (one decimal), else integer. */
export function fmtDeltaCompact(v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  const sign = v < 0 ? MINUS : '+';
  const a = Math.abs(v);
  if (a >= 1000) return `${sign}${(a / 1000).toFixed(1)}k`;
  return `${sign}${Math.round(a)}`;
}

/** Full signed delta: always signed, thousands-separated integer. */
export function fmtDeltaFull(v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  const sign = v < 0 ? MINUS : '+';
  return `${sign}${Math.abs(Math.round(v)).toLocaleString('en-US')}`;
}

/** Unsigned compact count: `|v|≥1000 → "1.2k"` (one decimal), else integer. `—` if unavailable. */
export function fmtCompact(v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  const a = Math.abs(v);
  if (a >= 1000) return `${(a / 1000).toFixed(1)}k`;
  return `${Math.round(a)}`;
}

/** Signed fixed-decimal number, e.g. `+0.31` / `${MINUS}0.42`. `—` if unavailable. */
export function fmtSigned(v: number | null | undefined, decimals: number): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  const sign = v < 0 ? MINUS : '+';
  return `${sign}${Math.abs(v).toFixed(decimals)}`;
}

/** Signed percent, e.g. `+0.30%` / `${MINUS}0.42%`. `—` if unavailable. */
export function fmtPct(v: number | null | undefined, decimals = 2): string {
  if (v == null || !Number.isFinite(v)) return EMDASH;
  const sign = v < 0 ? MINUS : '+';
  return `${sign}${Math.abs(v).toFixed(decimals)}%`;
}

/** Epoch SECONDS → `HH:MM:SS` (24h, Africa/Harare). `—` if unavailable. */
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', {
    hour12: false,
    timeZone: 'Africa/Harare',
  });
}

/**
 * Session Δ% = (last − prior_daily_close) / prior_daily_close × 100 (§5 P3 pin).
 * `null` (either input missing / zero prior close) → caller renders "—".
 */
export function sessionChangePct(
  last: number | null | undefined,
  priorClose: number | null | undefined,
): number | null {
  if (
    last == null ||
    priorClose == null ||
    !Number.isFinite(last) ||
    !Number.isFinite(priorClose) ||
    priorClose === 0
  ) {
    return null;
  }
  return ((last - priorClose) / priorClose) * 100;
}
