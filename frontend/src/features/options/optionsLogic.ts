/**
 * Options dashboard pure logic (§5 P8) — no React, unit-tested in isolation.
 *  - component-gauge label prettify + color/adapter (SIGNED [−1,1] → (1+v)/2);
 *  - hedging direction → Badge variant;
 *  - UOA row parse (shared by the LIVE feed + the ranged `uoa` history — one field
 *    set) + the severity / dte / moneyness filter predicate;
 *  - premium compact format.
 */

import { finiteNumber, isObject, str } from '../../lib/guard';

/** Component key → gauge label: UPPER, `_`→space, strip a trailing " SCORE". */
export function prettyComponentLabel(key: string): string {
  return key.toUpperCase().replace(/_/g, ' ').replace(/ SCORE$/, '');
}

/** Hedging `direction` (incl. the engine's STRONG_* tiers) → semantic Badge variant. */
export function dirVariant(dir: string | null | undefined): 'bull' | 'bear' | 'neut' {
  if (!dir) return 'neut';
  if (dir.includes('BULL')) return 'bull';
  if (dir.includes('BEAR')) return 'bear';
  return 'neut';
}

/** One dynamic component gauge: numeric → gauge; anything else → a kv text row. */
export interface ComponentGauge {
  key: string;
  label: string;
  /** unipolar 0..1 for the built Gauge (`(1+v)/2`, v clamped to [−1,1]). */
  value: number;
  /** signed 2dp value label. */
  valueLabel: string;
  color: 'bull' | 'bear';
}
export interface ComponentRow {
  key: string;
  label: string;
  /** stringified non-numeric value. */
  text: string;
}

/**
 * Split an opaque `components` object (§4.3 pass-through — mix incl. the revived
 * `oi_shift_score`) into numeric gauges + non-numeric kv rows, preserving payload
 * key order. NEVER hardcodes a component list.
 */
export function splitComponents(components: Record<string, unknown>): {
  gauges: ComponentGauge[];
  rows: ComponentRow[];
} {
  const gauges: ComponentGauge[] = [];
  const rows: ComponentRow[] = [];
  for (const key of Object.keys(components)) {
    const v = finiteNumber(components[key]);
    const label = prettyComponentLabel(key);
    if (v === null) {
      // An absent component reads n/a; String(null) printed the word "null".
      const raw = components[key];
      rows.push({ key, label, text: raw === null ? 'n/a' : String(raw) });
      continue;
    }
    const clamped = Math.max(-1, Math.min(1, v));
    gauges.push({
      key,
      label,
      value: (1 + clamped) / 2,
      valueLabel: `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(2)}`,
      color: v >= 0 ? 'bull' : 'bear',
    });
  }
  return { gauges, rows };
}

/** Premium compact currency, e.g. `$1.2M` / `$250K`; `—` when unavailable. */
export function fmtPremium(v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return '—';
  const abs = Math.abs(v);
  const sign = v < 0 ? '−' : '';
  if (abs >= 1_000_000) return `${sign}$${(abs / 1_000_000).toFixed(1)}M`;
  if (abs >= 1_000) return `${sign}$${(abs / 1_000).toFixed(0)}K`;
  return `${sign}$${Math.round(abs)}`;
}

/* -- UOA row + filters ------------------------------------------------------ */

/** The row shape the UOA feed renders — same field names live + history (§4.4). */
export interface UoaRow {
  id: string;
  ts: number | null;
  severity: string;
  strikeDisplay: string;
  optionType: string;
  dte: number | null;
  signalType: string;
  volume: number | null;
  sessionVolume: number | null;
  openInterest: number | null;
  volumeOiRatio: number | null;
  premium: number | null;
  bias: string;
  moneyness: string;
}

const EMDASH = '—';

/** Parse a live UOA event or a `uoa` history row into a `UoaRow` (missing → "—"/null). */
export function parseUoaRow(ev: unknown): UoaRow | null {
  if (!isObject(ev)) return null;
  const id = str(ev.event_id);
  if (id === null) return null;
  return {
    id,
    ts: finiteNumber(ev.timestamp),
    severity: str(ev.severity) ?? EMDASH,
    strikeDisplay: str(ev.strike_display) ?? EMDASH,
    optionType: str(ev.option_type) ?? EMDASH,
    dte: finiteNumber(ev.dte),
    signalType: str(ev.signal_type) ?? EMDASH,
    volume: finiteNumber(ev.volume),
    sessionVolume: finiteNumber(ev.session_volume),
    openInterest: finiteNumber(ev.open_interest),
    volumeOiRatio: finiteNumber(ev.volume_oi_ratio),
    premium: finiteNumber(ev.premium),
    bias: str(ev.bias) ?? EMDASH,
    moneyness: str(ev.moneyness) ?? EMDASH,
  };
}

/**
 * Merge the live UOA ring with the persisted seed, newest-first, live winning.
 *
 * Dedup canNOT use `id`: `normalize_uoa_history` derives `event_id` from the PK
 * (symbol + ts + event_seq) while the LIVE serializer uses a process-local
 * counter, so a history id and a live id for the SAME print never match (D-H9).
 * Keying on id would therefore double every overlapping row rather than dedup it.
 * The content key below is stable across both serializers.
 */
export function mergeUoaRows(
  live: readonly UoaRow[],
  seed: readonly UoaRow[],
): readonly UoaRow[] {
  const key = (r: UoaRow) => `${r.ts}|${r.strikeDisplay}|${r.optionType}|${r.signalType}`;
  const seen = new Set(live.map(key));
  const merged = [...live];
  for (const r of seed) {
    const k = key(r);
    if (seen.has(k)) continue;
    seen.add(k);
    merged.push(r);
  }
  // Newest-first, matching the live ring. Rows with no ts sort last.
  merged.sort((a, b) => (b.ts ?? -Infinity) - (a.ts ?? -Infinity));
  return merged;
}

/** DTE filter buckets (pin): 0 / ≤1 / ≤7 / >7. */
export const DTE_BUCKETS = ['0', '≤1', '≤7', '>7'] as const;
export type DteBucket = (typeof DTE_BUCKETS)[number];

export function dteInBucket(dte: number | null, bucket: DteBucket): boolean {
  if (dte === null) return false;
  switch (bucket) {
    case '0':
      return dte === 0;
    case '≤1':
      return dte <= 1;
    case '≤7':
      return dte <= 7;
    case '>7':
      return dte > 7;
  }
}

export interface UoaFilters {
  severity: ReadonlySet<string>;
  dte: ReadonlySet<DteBucket>;
  moneyness: ReadonlySet<string>;
}

/** A row passes when it matches EVERY active facet (an empty facet = no filter). */
export function uoaMatchesFilters(row: UoaRow, f: UoaFilters): boolean {
  if (f.severity.size > 0 && !f.severity.has(row.severity)) return false;
  if (f.moneyness.size > 0 && !f.moneyness.has(row.moneyness)) return false;
  if (f.dte.size > 0 && ![...f.dte].some((b) => dteInBucket(row.dte, b))) return false;
  return true;
}

/** Directional split of the most recent `window` rows (operator 2026-07-26, item 9c).
 *
 *  Rows arrive newest-first, so "the last N events" is the HEAD of the array. Bucketed
 *  through `dirVariant`, the same mapping the row's own bias Badge uses — so a row can
 *  never be counted as one thing and coloured as another. A row with no bias (`—`) is
 *  neutral, matching that badge.
 *
 *  `n` is the number actually tallied, which is `window` only once the feed is that
 *  deep; the caller states it rather than implying a hundred prints that do not exist. */
export function biasSplit(
  rows: readonly UoaRow[],
  window: number,
): { bull: number; bear: number; neut: number; n: number } {
  const out = { bull: 0, bear: 0, neut: 0, n: 0 };
  for (const r of rows.slice(0, window)) {
    out[dirVariant(r.bias)] += 1;
    out.n += 1;
  }
  return out;
}

/** Distinct observed values (insertion order) for a facet — forms the chip set. */
export function observedValues(rows: readonly UoaRow[], pick: (r: UoaRow) => string): string[] {
  const seen: string[] = [];
  const set = new Set<string>();
  for (const r of rows) {
    const v = pick(r);
    if (v === EMDASH || set.has(v)) continue;
    set.add(v);
    seen.push(v);
  }
  return seen;
}
