/**
 * Per-session HISTORY level segments (operator design locked 2026-07-19): every
 * COMPLETED session in the loaded bar window renders bounded, dimmed segments
 * [session open → session end] — SESSION HIGH/LOW + POC/VAH/VAL (client APPROX
 * profile from the loaded minute bars, same math as the VP lookback gear) and
 * PDH/PDL-in-effect (the PREVIOUS non-empty session's extremes drawn across this
 * one — the level as traders lived it). `structural_liq` adds DEAD liquidity-zone
 * lifespans ([first-seen → last sample]; zones still alive are drawn by the live
 * layer). The current session never renders here. Segments carry no gutter chips;
 * the engine draws left-end mini-labels only when a segment is wide enough.
 *
 * Rebuilt event-driven (bars loaded / hydrate applied / gear change) and memoized
 * by the caller — NEVER recomputed per draw frame.
 */

import type { LevelLine, MinuteBar } from '../engine/types';
import type { HistoryMode } from '../../../store/overlaySettings';
import { currentSessionAnchor, sessionOpensBetween } from '../../../products/tradingDay';
import { computeClientVp } from './vpProfile';
import type { KeyLevelLive, LiqSample } from './data';

const HIST_ALPHA = 0.3; // structural session segments
const LIFESPAN_ALPHA = 0.25; // dead liquidity-zone lifespans

export interface HistoryLevelsInput {
  /** raw minute bars, ascending (controller.getRawBars()). */
  bars: readonly MinuteBar[];
  /** house VP bin width — null → POC/VAH/VAL omitted (extremes still render). */
  binWidth: number | null;
  mode: Exclude<HistoryMode, 'off'>;
  /** per-zone resting-size samples (lifespans; `structural_liq` only). */
  samples: ReadonlyMap<number, readonly LiqSample[]>;
  keyLevels: ReadonlyMap<number, KeyLevelLive>;
  firstSeen: ReadonlyMap<number, number>;
  nowMs: number;
}

export function buildHistorySegments(input: HistoryLevelsInput): LevelLine[] {
  const { bars, binWidth, mode, samples, keyLevels, firstSeen, nowMs } = input;
  const out: LevelLine[] = [];
  if (bars.length === 0) return out;

  const currentOpen = currentSessionAnchor(nowMs).openEpoch;
  const opens = sessionOpensBetween(bars[0].time, bars[bars.length - 1].time);

  // one ascending pass partitions bars per session (opens are ascending).
  let bi = 0;
  let prev: { high: number; low: number } | null = null;
  for (let i = 0; i < opens.length; i++) {
    const open = opens[i];
    const end = i + 1 < opens.length ? opens[i + 1] : Infinity;
    const sessBars: MinuteBar[] = [];
    while (bi < bars.length && bars[bi].time < end) {
      if (bars[bi].time >= open) sessBars.push(bars[bi]);
      bi++;
    }
    if (open >= currentOpen) break; // the live session (and beyond) is the live layer's
    if (sessBars.length === 0) continue; // weekend/holiday hole — no session traded
    const lastBar = sessBars[sessBars.length - 1];
    const toTime = end !== Infinity ? end : lastBar.time + 60;
    const closePx = lastBar.close;
    const cls = (px: number) => (px > closePx ? ('res' as const) : ('sup' as const));
    const seg = (px: number, d: string) =>
      out.push({ px, cls: cls(px), d, alpha: HIST_ALPHA, fromTime: open, toTime });

    let high = -Infinity;
    let low = Infinity;
    for (const b of sessBars) {
      if (b.high > high) high = b.high;
      if (b.low < low) low = b.low;
    }
    seg(high, 'S-HIGH');
    seg(low, 'S-LOW');
    const vp = computeClientVp(sessBars, binWidth);
    if (vp) {
      seg(vp.poc, 'POC');
      seg(vp.vah, 'VAH');
      seg(vp.val, 'VAL');
    }
    if (prev) {
      seg(prev.high, 'PDH');
      seg(prev.low, 'PDL');
    }
    prev = { high, low };
  }

  // Dead-zone liquidity lifespans: zones whose newest sample predates the current
  // session (alive zones already draw as live heat/uniform lines). Bounded by the
  // 48-zone map cap — zones evicted from the map lose their span (disclosed).
  if (mode === 'structural_liq') {
    for (const [key, ring] of samples) {
      if (ring.length === 0) continue;
      const lastTs = ring[ring.length - 1].ts;
      if (lastTs >= currentOpen) continue;
      const from = firstSeen.get(key) ?? ring[0].ts;
      if (lastTs <= from) continue; // zero-width span — nothing to draw
      const z = keyLevels.get(key);
      out.push({
        px: z?.price ?? key,
        cls: roleClass(z?.role),
        d: '', // lifespans carry no label — the span itself is the information
        alpha: LIFESPAN_ALPHA,
        fromTime: from,
        toTime: lastTs,
      });
    }
  }
  return out;
}

function roleClass(role: string | undefined): 'sup' | 'res' | 'con' {
  const r = (role ?? '').toLowerCase();
  if (r === 'support') return 'sup';
  if (r === 'resistance') return 'res';
  return 'con';
}
