/**
 * Key-level table model (§5 P7 "KeyLevels columns"). The wire has NO
 * `level_type`/`sources`/`score`/`block flag`/`naked` fields (P4b composition note),
 * and the LIVE `LIQUIDITY_KEY_LEVEL` event carries NO `timestamp` — so the module's
 * AGE column (now − `timestamp`, the D-H9 history field) is sourced from
 * `get_history liquidity_levels` (ISO `timestamp`, coerced via `lib/historyRow`),
 * cross-referenced against LIVE COB blocks (BLK, ε=3 ticks) + LIVE naked reactions
 * (NAKED, 1 tick). Pure — the module owns fetch + render, this owns the transforms.
 */

import { finiteNumber, str } from '../../lib/guard';
import { fmtPrice } from '../../products/format';

/** A live COB resting block (COB_SNAPSHOT.blocks) — BLK cross-ref source. */
export interface CobBlockRef {
  price: number;
}

/** The blocks the BLK flag may count: size at or above the product's signal floor.
 *  An unknown floor or size counts none (D619). */
export function blocksAtFloor<T extends { size: number | null }>(blocks: readonly T[], floor: number | null): T[] {
  if (floor === null) return [];
  return blocks.filter((b) => b.size !== null && b.size >= floor);
}

/** A latest-per-level naked flag (LEVEL_REACTION) — NAKED cross-ref source. */
export interface NakedRef {
  price: number;
  naked: boolean;
}

/** One displayed key level (deduped to the newest row per tick-rounded zone). */
export interface KeyLevelRow {
  price: number;
  role: string;
  event: string;
  restVol: number | null;
  persistPct: number | null;
  distTicks: number | null;
  widthTicks: number | null;
  ts: number | null;
  blk: boolean;
  naked: boolean;
}

/** The external-sort numeric fields (the P0 DataTable headers are noninteractive). */
export type KeyLevelSortField = 'price' | 'restVol' | 'persistPct' | 'distTicks' | 'widthTicks' | 'age';

export const KEY_LEVEL_SORT_FIELDS: readonly { value: KeyLevelSortField; label: string }[] = [
  { value: 'distTicks', label: 'DIST' },
  { value: 'price', label: 'PRICE' },
  { value: 'restVol', label: 'REST VOL' },
  { value: 'persistPct', label: 'PERSIST' },
  { value: 'widthTicks', label: 'WIDTH' },
  { value: 'age', label: 'AGE' },
];

function roundTick(price: number, tick: number): number {
  return tick > 0 ? Math.round(price / tick) * tick : price;
}

/**
 * ROLE → Badge (support bull, resistance bear, contested/other warn). `warn` is a
 * phase CSS class on a neutral Badge (the built Badge is bull/bear/neut only).
 */
export function roleBadge(role: string): { variant: 'bull' | 'bear' | 'neut'; cls?: string } {
  const r = role.toLowerCase();
  if (r === 'support') return { variant: 'bull' };
  if (r === 'resistance') return { variant: 'bear' };
  return { variant: 'neut', cls: 'warn' }; // contested + any other
}

/**
 * Build the displayed key-level rows from coerced `get_history liquidity_levels`
 * rows: dedup to the NEWEST row per tick-rounded `price_zone` (the current level
 * set), then cross-ref BLK (a COB block within ε=3 ticks) + NAKED (a naked reaction
 * within 1 tick). Rows lacking a finite `price_zone` are dropped.
 *
 * `lastPrice` (B12) makes DIST a LIVE distance. The wire's `distance_ticks` is a
 * value frozen at the moment the level was emitted and never recomputed — measured
 * against one sweep frame at GC 4056.2, levels refreshed 11 s earlier were exact,
 * every level last touched 10 m earlier was off by exactly −11 ticks (all computed
 * when price was 4055.1), and 3 h-old levels read `0`. Given a price, DIST is derived
 * here instead: `|price − lastPrice| / tick`, rounded, ABSOLUTE — matching the wire's
 * own convention (at 4056.2 the wire shipped 18 for 4058.0 and 22 for 4054.0, both
 * positive), which is what keeps `sortKeyLevels(…, 'distTicks', 'asc')` meaning
 * "nearest first". Pass `null` and the stale wire value is used unchanged.
 */
export function buildKeyLevels(
  rows: readonly Record<string, unknown>[],
  cobBlocks: readonly CobBlockRef[],
  naked: readonly NakedRef[],
  tick: number,
  /** Live last price — `null` falls back to the wire's frozen `distance_ticks`. */
  lastPrice: number | null = null,
  epsilonTicks = 3,
): KeyLevelRow[] {
  const byZone = new Map<number, Record<string, unknown>>();
  for (const row of rows) {
    const price = finiteNumber(row.price_zone);
    if (price === null) continue;
    const key = roundTick(price, tick);
    const prev = byZone.get(key);
    // newest timestamp wins (rows arrive ascending, but be order-independent)
    if (prev === undefined || (finiteNumber(row.timestamp) ?? -Infinity) >= (finiteNumber(prev.timestamp) ?? -Infinity)) {
      byZone.set(key, row);
    }
  }

  const blkEps = Math.max(0, epsilonTicks) * tick;
  const nakedEps = tick;
  // A zero/absent tick size would make the division meaningless, so it falls back
  // rather than emitting Infinity.
  const live = lastPrice !== null && Number.isFinite(lastPrice) && tick > 0 ? lastPrice : null;

  const out: KeyLevelRow[] = [];
  for (const row of byZone.values()) {
    const price = finiteNumber(row.price_zone);
    if (price === null) continue;
    const blk = cobBlocks.some((b) => Math.abs(b.price - price) <= blkEps);
    const isNaked = naked.some((n) => n.naked && Math.abs(n.price - price) <= nakedEps);
    out.push({
      price,
      role: str(row.role) ?? '—',
      event: str(row.event_type) ?? '—',
      restVol: finiteNumber(row.avg_volume),
      persistPct: finiteNumber(row.persistence_pct),
      distTicks: live === null ? finiteNumber(row.distance_ticks) : Math.round(Math.abs(price - live) / tick),
      widthTicks: finiteNumber(row.zone_width_ticks),
      ts: finiteNumber(row.timestamp),
      blk,
      naked: isNaked,
    });
  }
  return out;
}

/** Sort value for a field (AGE sorts on `ts` — smaller ts = older = larger age). */
function sortValue(r: KeyLevelRow, field: KeyLevelSortField): number | null {
  switch (field) {
    case 'price':
      return r.price;
    case 'restVol':
      return r.restVol;
    case 'persistPct':
      return r.persistPct;
    case 'distTicks':
      return r.distTicks;
    case 'widthTicks':
      return r.widthTicks;
    case 'age':
      // AGE asc = youngest first = newest ts first; sort on ts with the direction inverted.
      return r.ts === null ? null : -r.ts;
  }
}

/** External sort: nulls always sink to the bottom; `dir` toggles asc/desc otherwise. */
export function sortKeyLevels(
  rows: readonly KeyLevelRow[],
  field: KeyLevelSortField,
  dir: 'asc' | 'desc',
): KeyLevelRow[] {
  const mult = dir === 'asc' ? 1 : -1;
  return [...rows].sort((a, b) => {
    const av = sortValue(a, field);
    const bv = sortValue(b, field);
    if (av === null && bv === null) return 0;
    if (av === null) return 1;
    if (bv === null) return -1;
    return (av - bv) * mult;
  });
}

/** The nearest level by absolute `distance_ticks` (strip NEAREST LVL chip). */
export function nearestLevel(rows: readonly KeyLevelRow[]): KeyLevelRow | null {
  let best: KeyLevelRow | null = null;
  for (const r of rows) {
    if (r.distTicks === null) continue;
    if (best === null || Math.abs(r.distTicks) < Math.abs(best.distTicks ?? Infinity)) best = r;
  }
  return best;
}

/**
 * Compact collapsed-card summary (operator 2026-07-21): the `n` nearest levels by
 * absolute `distTicks`, each `price`+role-initial (S/R/C…), joined by " · " —
 * e.g. "4080.0R · 4068.0S · 4056.0S". Levels without a distance sink to last;
 * empty rows → "".
 */
export function keyLevelsSummary(rows: readonly KeyLevelRow[], decimals: number, n = 3): string {
  return [...rows]
    .sort((a, b) => Math.abs(a.distTicks ?? Infinity) - Math.abs(b.distTicks ?? Infinity))
    .slice(0, n)
    .map((r) => {
      // only a real role contributes an initial — the '—' fallback (missing wire role)
      // would otherwise glue a stray em-dash onto the price (e.g. "4080.0—").
      const initial = /^[a-z]/i.test(r.role) ? r.role[0].toUpperCase() : '';
      return `${fmtPrice(r.price, decimals)}${initial}`;
    })
    .join(' · ');
}

/** Compact age (now − ts): `Ns` / `Nm` / `Nh` / `Nd`; `—` when ts is null. */
export function fmtAge(ts: number | null, nowMs: number): string {
  if (ts === null) return '—';
  const age = Math.max(0, Math.floor(nowMs / 1000) - ts);
  if (age < 60) return `${age}s`;
  if (age < 3600) return `${Math.floor(age / 60)}m`;
  if (age < 86400) return `${Math.floor(age / 3600)}h`;
  return `${Math.floor(age / 86400)}d`;
}
