/**
 * Key-level composition (§5 P4b "Key-level composition table"). The wire has NO
 * `sources`/`level_type`/`naked`/`score` fields — the level set is BUILT here from
 * VOLUME_PROFILE (structural) + prior `daily_bars` (PDH/PDL/weekly), then
 * COB-merged (D9 dedup) and naked-annotated. LIQUIDITY_KEY_LEVEL still arrives on
 * the wire and is no longer composed into a line (DE-42, operator 2026-09-04): the
 * zones are read in the resting column instead. The result is the `kl` slice of
 * `LevelsData`; the engine's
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

export interface KeyLevelsInput {
  vp: VpLive | null;
  /** Measured-window start of a client-computed `vp` (epoch s); null/absent (SESSION
   *  profile) → the value-area/extremes lines anchor at `sessionOpenEpoch`. */
  vpWindowStart?: number | null;
  keyLevels: readonly KeyLevelLive[];
  /** Carried by the caller, read by nothing here since the zone lines went (DE-42).
   *  They stay on the interface because `compose.ts` and `useOverlayData.ts` still
   *  build them for the resting column. */
  firstSeen?: ReadonlyMap<number, number>;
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
}

interface Draft {
  px: number;
  /** null resolves sup/res by the anchor at map time. */
  cls: LevelClass | null;
  d: string;
  /** measurement-start anchor (epoch s) — see LevelLine.fromTime. */
  fromTime?: number;
  /** value-area identity — see LevelLine.va (this session's POC/VAH/VAL only). */
  va?: 'poc' | 'vah' | 'val';
}

/** Compose the displayed key-level line set from the live overlay data + gear. */
export function composeKeyLevels(input: KeyLevelsInput): KeyLevelsResult {
  const { vp, dailyRows, naked, cobBlocks, anchorPrice, tickSize, epsilonTicks, dayBoundary, gear } = input;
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

  // (d) COB merge — a block within ε ticks of a level annotates it (D9 dedup). The
  // suffix is now the WHOLE product of this scan: the block itself still draws its own
  // bar in the ruled resting column, which is where its size is read (D463).
  const eps = Math.max(0, epsilonTicks) * tickSize;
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
    // Deduped: one suffix however many blocks cluster on the level.
    if (best && gear.labelResting && !best.d.includes('+RESTING')) best.d += ' +RESTING';
  }

  // (e) naked annotation — a naked LEVEL_REACTION within 1 tick (latest wins).
  const oneTick = tickSize;
  if (gear.labelNaked) {
    for (const d of drafts) {
      if (withinNaked(naked, d.px, oneTick)) d.d += ' · NAKED';
    }
  }

  // resolve sup/res by the anchor (per-draw).
  const last = anchorPrice;
  const lines: LevelLine[] = drafts.map((d) => ({
    px: d.px,
    cls: d.cls ?? (last !== null && d.px < last ? 'sup' : 'res'),
    d: d.d,
    ...(d.fromTime !== undefined ? { fromTime: d.fromTime } : {}),
    ...(d.va !== undefined ? { va: d.va } : {}),
    // Only suppression is written, so an unsuppressed level is byte-identical to what
    // this produced before the toggles existed.
    ...(gear.labelStructural ? {} : { chip: false }),
  }));

  return { lines };
}

function withinNaked(naked: ReadonlyMap<number, NakedEntry>, px: number, oneTick: number): boolean {
  for (const [key, entry] of naked) {
    if (entry.naked && Math.abs(key - px) <= oneTick) return true;
  }
  return false;
}

function pushValid(
  drafts: Draft[],
  px: number,
  cls: LevelClass | null,
  d: string,
  fromTime?: number,
): void {
  if (!Number.isFinite(px)) return;
  const draft: Draft = { px, cls, d };
  if (fromTime !== undefined && Number.isFinite(fromTime)) draft.fromTime = fromTime;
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
