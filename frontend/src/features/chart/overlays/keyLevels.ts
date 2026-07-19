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
import type { CobBlockLive, DailyLevel, KeyLevelLive, NakedEntry, VpLive } from './data';

export interface KeyLevelsInput {
  vp: VpLive | null;
  /** APPROX/PARTIAL marker appended to POC/VAH/VAL labels when `vp` is client-computed
   *  (non-SESSION lookback, round-3 FIX 4); null for the SESSION profile. */
  vpMarker?: string | null;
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
      // Non-SESSION lookback appends the honest APPROX/PARTIAL marker to the value-area
      // labels; SESSION passes null → labels are byte-identical to today.
      const m = input.vpMarker ? ` · ${input.vpMarker}` : '';
      pushValid(drafts, vp.poc, null, `POC${m}`);
      pushValid(drafts, vp.vah, null, `VAH · VALUE EDGE${m}`);
      pushValid(drafts, vp.val, null, `VAL${m}`);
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
    // Liquidity zones (operator overrule 2026-07-18): render EVERY zone — far
    // resting-order levels and 0%-persistence zones MUST show — and thin only
    // CROWDING by a density-scaled min-gap. Walking zones nearest-anchor first
    // (null anchor → by price), a zone is DROPPED when it sits within GAP of an
    // already-kept one; the earlier (nearer / higher-persistence) zone wins the
    // conflict. The thinning runs HERE (before COB-merge/naked) so annotations
    // only target displayed lines. Structural lines are never thinned.
    const zones = keyLevels.filter((z) => Number.isFinite(z.price));
    const gap = liqGap(gear.density, anchorPrice, tickSize, zones);
    const kept: KeyLevelLive[] = [];
    for (const z of orderForThinning(zones, anchorPrice)) {
      if (gap > 0 && kept.some((k) => Math.abs(k.price - z.price) < gap)) continue;
      kept.push(z);
    }
    for (const z of kept) {
      // `86%` → `86% · 234` where 234 = the zone's resting size (wire avg_volume).
      // Absent/null volume → just the %, never a "· —" placeholder.
      const pct = `${Math.round(z.persistencePct * 100)}%`;
      const label =
        z.avgVolume != null && Number.isFinite(z.avgVolume) ? `${pct} · ${Math.round(z.avgVolume)}` : pct;
      pushValid(drafts, z.price, roleClass(z.role), label);
    }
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

/** Ticks / pct-of-price min-gap per density (`all` → 0, no thinning). The pct term
 *  keys off the anchor (last price); with no anchor it falls back to the zones'
 *  median price. Div-by-zero guarded: a missing tick / price contributes 0, so the
 *  gap degrades to whichever term is available (both absent → 0 → no thinning). */
function liqGap(
  density: KeyLevelsGear['density'],
  anchor: number | null,
  tickSize: number,
  zones: readonly KeyLevelLive[],
): number {
  if (density === 'all') return 0;
  const tickCount = density === 'clustered' ? 4 : 8;
  const pct = density === 'clustered' ? 0.001 : 0.0025;
  const tickTerm = tickSize > 0 ? tickCount * tickSize : 0;
  const priceBase = anchor !== null && Number.isFinite(anchor) && anchor > 0 ? anchor : medianPrice(zones);
  const pctTerm = priceBase > 0 ? priceBase * pct : 0;
  return Math.max(tickTerm, pctTerm);
}

/** Thinning walk order: nearest the anchor first, ties broken by higher
 *  persistence (so a gap conflict keeps the nearer / stronger zone). With no
 *  anchor, order by ascending price. Sorts a copy — never mutates the input. */
function orderForThinning(zones: readonly KeyLevelLive[], anchor: number | null): KeyLevelLive[] {
  const list = [...zones];
  if (anchor === null || !Number.isFinite(anchor)) {
    return list.sort((a, b) => a.price - b.price || b.persistencePct - a.persistencePct);
  }
  return list.sort(
    (a, b) => Math.abs(a.price - anchor) - Math.abs(b.price - anchor) || b.persistencePct - a.persistencePct,
  );
}

/** Median of the (finite) zone prices — the pct-gap base when there is no anchor.
 *  Empty → 0 (the gap's pct term collapses to 0). */
function medianPrice(zones: readonly KeyLevelLive[]): number {
  const px = zones
    .map((z) => z.price)
    .filter((p) => Number.isFinite(p))
    .sort((a, b) => a - b);
  if (px.length === 0) return 0;
  const mid = px.length >> 1;
  return px.length % 2 ? px[mid] : (px[mid - 1] + px[mid]) / 2;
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
