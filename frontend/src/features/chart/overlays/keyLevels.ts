/**
 * Key-level composition (§5 P4b "Key-level composition table"). The wire has NO
 * `sources`/`level_type`/`naked`/`score` fields — the level set is BUILT here from
 * VOLUME_PROFILE (structural) + prior `daily_bars` (PDH/PDL/weekly) +
 * LIQUIDITY_KEY_LEVEL (liquidity zones), then COB-merged (D9 dedup) and
 * naked-annotated. The result is the `kl` slice of `LevelsData`; the engine's
 * (P4a) pre-price pass renders the hlines + right-gutter two-line labels VERBATIM
 * — a second synced canvas is FORBIDDEN.
 *
 * Every structural NAME here is an abbreviation, and that is a constraint rather than a
 * style: the gutter's descriptor field is 90 px (GD1's 110 px band less the dash and the
 * margins), and a name plus one honest annotation has to fit inside it or the ellipsis
 * starts eating ordinary levels instead of the maximal stacks it was ruled for. Measured
 * 2026-08-17 by `npm run headless:g8`, which is where a new name gets its width: the
 * spelled-out `WEEKLY HIGH · NAKED` wanted 100 px at the default text step and 135 px at
 * `xl`, so the operator ruled the session and weekly extremes down to the register `PDH`
 * and `PDL` already set. `HOD`/`LOD` for the live session, `WKH`/`WKL` for the last-5
 * window. `PD POC · NAKED` is the one survivor at 98 px at `xl`, measured and accepted.
 * The past-session segments in `historyLevels.ts` keep `S-HIGH`/`S-LOW`, which is not an
 * oversight: those are one PRIOR session's extremes and "of day" would be false of them.
 */

import type { LevelClass, LevelLine } from '../engine/types';
import type { KeyLevelsGear } from '../../../store/overlaySettings';
import type { CobBlockLive, DailyLevel, KeyLevelLive, LiqSample, NakedEntry, VpLive } from './data';
import { sessionOpenForTradeDate } from '../../../products/tradingDay';
import { roundToTick } from './format';

export interface KeyLevelsInput {
  vp: VpLive | null;
  /** Measured-window start of a client-computed `vp` (epoch s); null/absent (SESSION
   *  profile) → the value-area/extremes lines anchor at `sessionOpenEpoch`. */
  vpWindowStart?: number | null;
  keyLevels: readonly KeyLevelLive[];
  /** Earliest in-window appearance per zone (rounded-price key → epoch s) — the
   *  liquidity line's left anchor. Absent key → full-width line. */
  firstSeen?: ReadonlyMap<number, number>;
  /** Per-zone resting-size samples (heatline): ≥2 samples → the line's brightness
   *  varies over time (step segments); the uniform alpha remains the current-size tail. */
  samples?: ReadonlyMap<number, readonly LiqSample[]>;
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
  /** The house 18:00 ET session open (epoch s) — anchor for session-scoped lines
   *  (line-extent, operator 2026-07-19). null → those lines draw full-width. */
  sessionOpenEpoch?: number | null;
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
  /** measurement-start anchor (epoch s) — see LevelLine.fromTime. */
  fromTime?: number;
  /** liquidity brightness (resting-size-scaled stroke alpha); structural lines omit. */
  alpha?: number;
  /** liquidity heatline samples — see LevelLine.heat. */
  heat?: readonly { t: number; a: number }[];
  /** stroke width — see LevelLine.w (high-liquidity zones draw 2px). */
  w?: number;
  /** value-area identity — see LevelLine.va (this session's POC/VAH/VAL only). */
  va?: 'poc' | 'vah' | 'val';
  /** liquidity-zone identity, set after the push — see the `va` note; DE-42 reads it to
   *  pick the label toggle without matching on the label text. */
  liq?: true;
}

/** Resting-size → stroke alpha (0.25..1), sqrt-compressed vs the max reference.
 *  Range widened 2026-07-20 (operator: more visible contrast). Shared by the
 *  uniform line, the heatline steps, and their tests. */
export function liqAlpha(vol: number, maxRef: number): number {
  return 0.25 + 0.75 * Math.sqrt(vol / maxRef);
}

/** Compose the displayed key-level line set from the live overlay data + gear. */
export function composeKeyLevels(input: KeyLevelsInput): KeyLevelsResult {
  const { vp, keyLevels, dailyRows, naked, cobBlocks, anchorPrice, tickSize, epsilonTicks, dayBoundary, gear } = input;
  const sessionOpen = input.sessionOpenEpoch ?? null;
  // Value-area/extremes anchor: the client-computed window start, else session open.
  const vpFrom = input.vpWindowStart ?? sessionOpen ?? undefined;
  const drafts: Draft[] = [];

  if (gear.showStructural) {
    if (vp) {
      // The three names are bare. FIX 4 used to append ` · APPROX`, ` · PARTIAL` or
      // ` · SESSION` here for a non-SESSION lookback, and ruling 4 of 2026-08-18 withdrew
      // it: the operator does not want the client-computed provenance narrated, and the
      // one case that differs in kind, a substituted session profile, says so at the
      // lookback control the trader set rather than on the level (D265).
      //
      // The value-area identity goes onto the draft itself (G13, section 7.4), by the
      // same post-assignment `heat` uses below. Guarded on the push having happened:
      // `pushValid` drops a non-finite price, and an unguarded assignment onto the last
      // draft would then mark the level BEFORE it, which is a level that must stay solid.
      // Null below the occupied-bin floor: the three value-area lines are skipped while
      // HOD/LOD below still draw, the same split the band itself now makes.
      const pushVa = (px: number | null, d: string, va: 'poc' | 'vah' | 'val') => {
        if (px === null) return;
        const before = drafts.length;
        pushValid(drafts, px, null, d, vpFrom);
        if (drafts.length > before) drafts[drafts.length - 1].va = va;
      };
      pushVa(vp.poc, 'POC', 'poc');
      pushVa(vp.vah, 'VAH', 'vah');
      pushVa(vp.val, 'VAL', 'val');
      pushValid(drafts, vp.sessionHigh, null, 'HOD', vpFrom);
      pushValid(drafts, vp.sessionLow, null, 'LOD', vpFrom);
      if (vp.priorDay) {
        // prior-day trio: measured over the PRIOR session — anchored at its 18:00 ET
        // open (derived from the newest completed daily row's trade-date stamp).
        const pdVpFrom = priorSessionOpen(dailyRows, dayBoundary);
        pushValid(drafts, vp.priorDay.poc, null, 'PD POC', pdVpFrom);
        pushValid(drafts, vp.priorDay.vah, null, 'PD VAH', pdVpFrom);
        pushValid(drafts, vp.priorDay.val, null, 'PD VAL', pdVpFrom);
      }
    }
    // PDH/PDL = the prior (newest COMPLETED) daily row; WEEKLY = last-5 extremes.
    // Drop the current session's row (time ≥ boundary) so PDH/PDL never collapse
    // onto today's high/low (consistent with `tradingDay.sessionCloses`'s `prior`).
    const priorRows =
      dayBoundary === null
        ? dailyRows
        : dailyRows.filter((r) => r.time === undefined || r.time < dayBoundary);
    if (priorRows.length > 0) {
      const prior = priorRows[priorRows.length - 1];
      const pdFrom = prior.time !== undefined ? sessionOpenForTradeDate(prior.time) : undefined;
      pushValid(drafts, prior.high, null, 'PDH', pdFrom);
      pushValid(drafts, prior.low, null, 'PDL', pdFrom);
      const window = priorRows.slice(-5);
      const wFrom = window[0].time !== undefined ? sessionOpenForTradeDate(window[0].time) : undefined;
      const wHigh = Math.max(...window.map((r) => r.high));
      const wLow = Math.min(...window.map((r) => r.low));
      pushValid(drafts, wHigh, null, 'WKH', wFrom);
      pushValid(drafts, wLow, null, 'WKL', wFrom);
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
    // Brightness ∝ resting size (operator 2026-07-19): stroke alpha scales with
    // avg_volume relative to the brightest KEPT zone — sqrt-compressed so one outlier
    // doesn't flatten the rest. Unknown volume → the 0.55 class default.
    let maxVol = 0;
    for (const z of kept) {
      if (z.avgVolume != null && Number.isFinite(z.avgVolume) && z.avgVolume > maxVol) maxVol = z.avgVolume;
      const ring = input.samples?.get(roundToTick(z.price, tickSize));
      if (ring) for (const s of ring) if (Number.isFinite(s.vol) && s.vol > maxVol) maxVol = s.vol;
    }
    for (const z of kept) {
      // `86%` → `86% · 234` where 234 = the zone's resting size (wire avg_volume).
      // Absent/null volume → just the %, never a "· —" placeholder.
      const pct = `${Math.round(z.persistencePct * 100)}%`;
      const hasVol = z.avgVolume != null && Number.isFinite(z.avgVolume);
      const label = hasVol ? `${pct} · ${Math.round(z.avgVolume as number)}` : pct;
      const alpha = hasVol && maxVol > 0 ? liqAlpha(z.avgVolume as number, maxVol) : undefined;
      // ≥ half the max resting size → 2px stroke (operator 2026-07-20: thicker
      // high-liquidity lines).
      const w = hasVol && maxVol > 0 && (z.avgVolume as number) / maxVol >= 0.5 ? 2 : undefined;
      const key = roundToTick(z.price, tickSize);
      const from = input.firstSeen?.get(key);
      const at = drafts.length;
      pushValid(drafts, z.price, roleClass(z.role), label, from, alpha, w);
      // liquidity identity, post-assigned like `va` and `heat` below: `d` is appended to
      // by the COB-merge and naked passes, so the category cannot be read off the label.
      // Indexed at `at` rather than off the end, so a `pushValid` that rejects a price
      // cannot silently mark the PREVIOUS draft as a liquidity zone.
      if (drafts.length > at) drafts[at].liq = true;
      // heatline: with >=2 samples the drawn line steps through per-time alphas.
      const ring = input.samples?.get(key);
      if (ring && ring.length >= 2 && maxVol > 0) {
        drafts[drafts.length - 1].heat = ring.map((s) => ({ t: s.ts, a: liqAlpha(s.vol, maxVol) }));
      }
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
      // The suffix is a LABEL; the merge is what keeps a duplicate out of the ruled
      // resting column, so `labelResting` gates only the first of the two.
      if (gear.labelResting && !best.d.includes('+RESTING')) best.d += ' +RESTING';
      mergedCobPrices.add(round(block.price, tickSize));
    }
  }

  // (e) naked annotation — a naked LEVEL_REACTION within 1 tick (latest wins).
  const oneTick = tickSize;
  if (gear.labelNaked) {
    for (const d of drafts) {
      if (withinNaked(naked, d.px, oneTick)) d.d += ' · NAKED';
    }
  }

  // resolve structural sup/res by the anchor (per-draw), keep liquidity classes.
  const last = anchorPrice;
  const lines: LevelLine[] = drafts.map((d) => ({
    px: d.px,
    cls: d.cls ?? (last !== null && d.px < last ? 'sup' : 'res'),
    d: d.d,
    ...(d.fromTime !== undefined ? { fromTime: d.fromTime } : {}),
    ...(d.alpha !== undefined ? { alpha: d.alpha } : {}),
    ...(d.heat !== undefined ? { heat: d.heat } : {}),
    ...(d.w !== undefined ? { w: d.w } : {}),
    ...(d.va !== undefined ? { va: d.va } : {}),
    // Only suppression is written, so an unsuppressed level is byte-identical to what
    // this produced before the toggles existed.
    ...((d.liq ? gear.labelLiquidity : gear.labelStructural) ? {} : { chip: false }),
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

function pushValid(
  drafts: Draft[],
  px: number,
  cls: LevelClass | null,
  d: string,
  fromTime?: number,
  alpha?: number,
  w?: number,
): void {
  if (!Number.isFinite(px)) return;
  const draft: Draft = { px, cls, d };
  if (fromTime !== undefined && Number.isFinite(fromTime)) draft.fromTime = fromTime;
  if (alpha !== undefined) draft.alpha = alpha;
  if (w !== undefined) draft.w = w;
  drafts.push(draft);
}

/** The prior session's 18:00 ET open — from the newest COMPLETED daily row's trade-date
 *  stamp (rows at/after `dayBoundary` are the developing session, excluded exactly like
 *  the PDH/PDL filter). No timed prior row → undefined (full-width lines). */
function priorSessionOpen(dailyRows: readonly DailyLevel[], dayBoundary: number | null): number | undefined {
  for (let i = dailyRows.length - 1; i >= 0; i--) {
    const t = dailyRows[i].time;
    if (t === undefined) continue;
    if (dayBoundary !== null && t >= dayBoundary) continue;
    return sessionOpenForTradeDate(t);
  }
  return undefined;
}

function round(px: number, tickSize: number): number {
  if (!(tickSize > 0)) return px;
  return Math.round(px / tickSize) * tickSize;
}
