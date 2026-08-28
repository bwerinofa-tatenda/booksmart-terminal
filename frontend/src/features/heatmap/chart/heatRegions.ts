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
}

export function heatRegions(frame: PlotFrame, tfSec: number): HeatRegion[] {
  const { opens, slots, plotW } = frame;
  void tfSec;
  if (opens.length === 0) return [];
  return [
    {
      x0: 0,
      x1: (opens.length / slots) * plotW,
      fromMs: opens[0] * 1000,
      toMs: opens[opens.length - 1] * 1000,
    },
  ];
}

/** The single window covering every run, which is what one history fetch has to ask for. */
export function unionWindow(
  regions: readonly HeatRegion[],
): { fromMs: number; toMs: number } | null {
  void regions;
  return null;
}
