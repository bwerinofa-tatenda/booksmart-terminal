/**
 * The chart's x axis is BAR-INDEX based and the heatmap's is TIME-linear, so the two agree
 * only across a stretch of bars with no missing minute. This splits the visible bars into
 * those stretches and gives each one its own pixel span and time window, which is what lets
 * the engine draw a run with one linear window (step 1.1) and stay aligned across the CME
 * break, a weekend, or a feed hole.
 */

import type { PlotFrame } from '../../chart/engine/types';

/** One contiguous run of bars: where it is on the plot, and what it spans in time. */
export interface HeatRegion {
  /** css px from the plot's left edge. */
  x0: number;
  x1: number;
  /** epoch MILLISECONDS, half-open [fromMs, toMs). */
  fromMs: number;
  toMs: number;
  /** how much of `toMs` is empty right-edge slots, which no fetch should ask for. */
  padMs?: number;
  /** Set on the last run when it ends at the newest bar: from this instant the
   *  engine holds the newest column across the pad (D629). */
  holdFromMs?: number;
}

export function heatRegions(frame: PlotFrame, tfSec: number): HeatRegion[] {
  if (!(tfSec > 0)) throw new Error(`heatRegions: timeframe must be positive, got ${tfSec}`);
  const { opens, slots, plotW } = frame;
  if (opens.length === 0) return [];

  const out: HeatRegion[] = [];
  let a = 0;
  for (let i = 1; i <= opens.length; i += 1) {
    if (i < opens.length && opens[i] - opens[i - 1] === tfSec) continue;
    const b = i - 1;
    // Clamped to the next open, because 1D is anchored on a local-time trade
    // date and a DST transition puts a 23-hour step between two of them. The
    // 25-hour step is left alone: that hour is a real gap no bar covers.
    const nextOpen = i < opens.length ? opens[i] : null;
    const end = nextOpen === null ? opens[b] + tfSec : Math.min(opens[b] + tfSec, nextOpen);
    out.push({
      x0: (a / slots) * plotW,
      x1: ((b + 1) / slots) * plotW,
      fromMs: opens[a] * 1000,
      toMs: end * 1000,
    });
    a = i;
  }

  // The right-edge pad is empty slots AFTER the newest bar, so it extends the last run
  // alone. Away from live there is no pad and this does nothing.
  const pad = slots - opens.length;
  if (pad > 0) {
    const last = out[out.length - 1];
    last.x1 = plotW;
    last.padMs = pad * tfSec * 1000;
    last.toMs += last.padMs;
    last.holdFromMs = opens[opens.length - 1] * 1000;
  }
  return out;
}

/** The single window covering every run, which is what one history fetch has to ask for. */
export function unionWindow(
  regions: readonly HeatRegion[],
): { fromMs: number; toMs: number } | null {
  if (regions.length === 0) return null;
  // The pad is drawn, because the engine has to cover those pixels with something,
  // but it is time that has not happened and no reply can carry it.
  const last = regions[regions.length - 1];
  return { fromMs: regions[0].fromMs, toMs: last.toMs - (last.padMs ?? 0) };
}
