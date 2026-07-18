/**
 * Key-level composition (§5 P4b "Key-level composition table"). The wire has NO
 * `sources`/`level_type`/`naked`/`score` fields — the level set is BUILT here from
 * VOLUME_PROFILE (structural) + prior `daily_bars` (PDH/PDL/weekly) +
 * LIQUIDITY_KEY_LEVEL (liquidity zones), then COB-merged (D9 dedup) and
 * naked-annotated. The result is the `kl` slice of `LevelsData`; the engine's
 * (P4a) pre-price pass renders the hlines + right-gutter two-line labels VERBATIM
 * — a second synced canvas is FORBIDDEN.
 */

import type { LevelClass, LevelLine } from '../engine/types';
import type { KeyLevelsGear } from '../../../store/overlaySettings';
import { LIQ_DENSITY_CAP } from '../../../store/overlaySettings';
import type { CobBlockLive, DailyLevel, KeyLevelLive, NakedEntry, VpLive } from './data';

/** Min persistence for a liquidity zone to display at clustered/minimal density
 *  (density `all` keeps every zone > 0%). Zero-persistence zones never render. */
const LIQ_MIN_PERSISTENCE = 0.5;

export interface KeyLevelsInput {
  vp: VpLive | null;
  keyLevels: readonly KeyLevelLive[];
  dailyRows: readonly DailyLevel[];
  naked: ReadonlyMap<number, NakedEntry>;
  cobBlocks: readonly CobBlockLive[];
  /** anchor for the sup/res class + the density cap (the live last price). */
  anchorPrice: number | null;
  tickSize: number;
  /** ε for the COB-merge (D9) + the naked-window, in ticks (COB gear default 3). */
  epsilonTicks: number;
  /** current trading-day start (epoch s); daily rows at/after it are the developing
   *  session and excluded from PDH/PDL/weekly. `null` → no filter (rows w/o time). */
  dayBoundary: number | null;
  gear: KeyLevelsGear;
}

export interface KeyLevelsResult {
  lines: LevelLine[];
  /** rounded prices of COB blocks that merged into a level (cob.ts skips these). */
  mergedCobPrices: Set<number>;
}

interface Draft {
  px: number;
  /** structural lines resolve sup/res by anchor; liquidity lines carry a fixed class. */
  cls: LevelClass | null;
  d: string;
}

/** Compose the displayed key-level line set from the live overlay data + gear. */
export function composeKeyLevels(input: KeyLevelsInput): KeyLevelsResult {
  const { vp, keyLevels, dailyRows, naked, cobBlocks, anchorPrice, tickSize, epsilonTicks, dayBoundary, gear } = input;
  const drafts: Draft[] = [];

  if (gear.showStructural) {
    if (vp) {
      pushValid(drafts, vp.poc, null, 'POC');
      pushValid(drafts, vp.vah, null, 'VAH · VALUE EDGE');
      pushValid(drafts, vp.val, null, 'VAL');
      pushValid(drafts, vp.sessionHigh, null, 'SESSION HIGH');
      pushValid(drafts, vp.sessionLow, null, 'SESSION LOW');
      if (vp.priorDay) {
        pushValid(drafts, vp.priorDay.poc, null, 'PD POC');
        pushValid(drafts, vp.priorDay.vah, null, 'PD VAH');
        pushValid(drafts, vp.priorDay.val, null, 'PD VAL');
      }
    }
    // PDH/PDL = the prior (newest COMPLETED) daily row; WEEKLY = last-5 extremes.
    // Drop the current session's row (time ≥ boundary) so PDH/PDL never collapse
    // onto today's high/low (consistent with `tradingDay.priorDailyClose`).
    const priorRows =
      dayBoundary === null
        ? dailyRows
        : dailyRows.filter((r) => r.time === undefined || r.time < dayBoundary);
    if (priorRows.length > 0) {
      const prior = priorRows[priorRows.length - 1];
      pushValid(drafts, prior.high, null, 'PDH');
      pushValid(drafts, prior.low, null, 'PDL');
      const window = priorRows.slice(-5);
      const wHigh = Math.max(...window.map((r) => r.high));
      const wLow = Math.min(...window.map((r) => r.low));
      pushValid(drafts, wHigh, null, 'WEEKLY HIGH');
      pushValid(drafts, wLow, null, 'WEEKLY LOW');
    }
  }

  if (gear.showLiquidity) {
    // Liquidity zones: drop 0%-persistence (non-information) always; apply the ≥50%
    // floor except at density `all`; then cap to the nearest-anchor LIQ lines. The
    // floor+cap run HERE (before COB-merge/naked) so annotations only target lines
    // that will actually be displayed. Structural lines are never floored/capped.
    const liqDrafts: Draft[] = [];
    for (const z of keyLevels) {
      if (z.persistencePct <= 0) continue;
      if (gear.density !== 'all' && z.persistencePct < LIQ_MIN_PERSISTENCE) continue;
      const cls = roleClass(z.role);
      pushValid(liqDrafts, z.price, cls, `${Math.round(z.persistencePct * 100)}%`);
    }
    const cap = LIQ_DENSITY_CAP[gear.density];
    if (Number.isFinite(cap) && anchorPrice !== null && liqDrafts.length > cap) {
      liqDrafts.sort((a, b) => Math.abs(a.px - anchorPrice) - Math.abs(b.px - anchorPrice));
      liqDrafts.length = cap;
    }
    drafts.push(...liqDrafts);
  }

  // (d) COB merge — a block within ε ticks of a level annotates it (D9 dedup).
  const eps = Math.max(0, epsilonTicks) * tickSize;
  const mergedCobPrices = new Set<number>();
  for (const block of cobBlocks) {
    let best: Draft | null = null;
    let bestDist = Infinity;
    for (const d of drafts) {
      const dist = Math.abs(d.px - block.price);
      if (dist <= eps && dist < bestDist) {
        best = d;
        bestDist = dist;
      }
    }
    if (best) {
      if (!best.d.includes('+RESTING · BLK')) best.d += ' +RESTING · BLK';
      mergedCobPrices.add(round(block.price, tickSize));
    }
  }

  // (e) naked annotation — a naked LEVEL_REACTION within 1 tick (latest wins).
  const oneTick = tickSize;
  for (const d of drafts) {
    if (withinNaked(naked, d.px, oneTick)) d.d += ' · NAKED';
  }

  // resolve structural sup/res by the anchor (per-draw), keep liquidity classes.
  const last = anchorPrice;
  const lines: LevelLine[] = drafts.map((d) => ({
    px: d.px,
    cls: d.cls ?? (last !== null && d.px < last ? 'sup' : 'res'),
    d: d.d,
  }));

  return { lines, mergedCobPrices };
}

function withinNaked(naked: ReadonlyMap<number, NakedEntry>, px: number, oneTick: number): boolean {
  for (const [key, entry] of naked) {
    if (entry.naked && Math.abs(key - px) <= oneTick) return true;
  }
  return false;
}

function roleClass(role: string): LevelClass {
  const r = role.toLowerCase();
  if (r === 'support') return 'sup';
  if (r === 'resistance') return 'res';
  return 'con'; // contested (+ any other role) → warn-bordered chip
}

function pushValid(drafts: Draft[], px: number, cls: LevelClass | null, d: string): void {
  if (Number.isFinite(px)) drafts.push({ px, cls, d });
}

function round(px: number, tickSize: number): number {
  if (!(tickSize > 0)) return px;
  return Math.round(px / tickSize) * tickSize;
}
