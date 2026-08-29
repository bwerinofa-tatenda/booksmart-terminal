/**
 * Set D item D1: the draw loop is bounded and skips regions with no width.
 *
 * The engine's loop had nothing between one region per discontinuous bar and
 * one `drawArrays` per region, and its device width could round to zero. These
 * arms are on the CPU half because jsdom has no WebGL2, so an arm on `draw`
 * itself would return at the context guard and assert nothing.
 */

import { describe, expect, it } from 'vitest';

import type { PlotFrame } from '../../chart/engine/types';
import { heatRegions } from '../chart/heatRegions';
import { MAX_DRAW_REGIONS, drawableRegions } from './drawableRegions';
import type { DrawRegion } from './HeatmapEngine';

const DAY_SEC = 86_400;

const region = (x0: number, x1: number): DrawRegion => ({
  x0,
  x1,
  fromMs: 1_000,
  toMs: 2_000,
});

/** `n` regions each a comfortable pixel wide, so only the cap can drop one. */
const many = (n: number): DrawRegion[] =>
  Array.from({ length: n }, (_, i) => region(i * 10, i * 10 + 8));

/** The plot the two producer arms below share: 1500x600 with 274 px of chrome. */
function frameOf(opens: number[]): PlotFrame {
  return {
    padT: 18,
    padB: 26,
    plotW: 1226,
    plotH: 556,
    slots: opens.length,
    opens,
    hi: 2450.5,
    lo: 2440,
  };
}

/** `weeks` runs of five daily bars, each run closed by a two-day weekend. */
function dailyFrame(weeks: number): PlotFrame {
  const opens: number[] = [];
  for (let w = 0; w < weeks; w += 1) {
    for (let d = 0; d < 5; d += 1) opens.push((w * 7 + d) * DAY_SEC);
  }
  return frameOf(opens);
}

/** A day of one-minute bars with `holes` single minutes missing, none adjacent. */
function holedFrame(holes: number): PlotFrame {
  const missing = new Set(Array.from({ length: holes }, (_, k) => (k + 1) * 60));
  const opens: number[] = [];
  for (let i = 0; i < 1440; i += 1) {
    if (!missing.has(i)) opens.push(i * 60);
  }
  return frameOf(opens);
}

describe('drawableRegions', () => {
  it('drops a region with no width', () => {
    const kept = drawableRegions([region(0, 0), region(0, 10)], 1);
    expect(kept).toEqual([region(0, 10)]);
  });

  it('drops a region that rounds to no device width', () => {
    const kept = drawableRegions([region(0.1, 0.3)], 1);
    expect(kept).toEqual([]);
  });

  it('keeps a region that rounds to one device pixel', () => {
    const kept = drawableRegions([region(0.1, 0.9)], 1);
    expect(kept).toHaveLength(1);
  });

  it('keeps every region up to the cap', () => {
    expect(drawableRegions(many(MAX_DRAW_REGIONS), 1)).toHaveLength(MAX_DRAW_REGIONS);
  });

  it('draws nothing past the cap', () => {
    expect(drawableRegions(many(MAX_DRAW_REGIONS + 1), 1)).toEqual([]);
  });

  it('counts the cap against what would be drawn', () => {
    // A region with no width costs no draw call, so it cannot be what pushes a
    // frame over the bound. The cap therefore reads the kept list.
    const regions = [...many(MAX_DRAW_REGIONS), region(5, 5), region(7, 7)];
    expect(drawableRegions(regions, 1)).toHaveLength(MAX_DRAW_REGIONS);
  });

  it('caps past the worst case the producer can reach', () => {
    // Every fixture above derives its length from the constant, so raising the
    // constant moves them with it and no arm above can see the drift. The
    // producer splits on any missing bar, not on session breaks, so the bound
    // is set by the daily timeframe, where a weekend is a gap and a run is a
    // trading week: a year of view is about 52 regions and a decade about 520.
    // The upper end is the plot's own device width, past which no region can
    // round to a pixel and the cap is unreachable.
    expect(MAX_DRAW_REGIONS).toBeGreaterThanOrEqual(256);
    expect(MAX_DRAW_REGIONS).toBeLessThanOrEqual(2048);
  });

  it('draws a daily view whose every weekend is a gap', () => {
    // The case the old bound of 64 refused. 400 daily bars is 80 trading weeks,
    // and the producer closes a run at each weekend, so a year and a half of
    // the timeframe a swing trader opens on blanks the pane outright.
    const kept = drawableRegions(heatRegions(dailyFrame(80), DAY_SEC), 1);
    expect(kept).toHaveLength(80);
  });

  it('draws an intraday view with every measured feed hole in it', () => {
    // The control, and the case the old bound was calibrated for. Production
    // carries 10 gaps on GCZ6 and 16 each on ESU6 and NQU6 over the newest
    // 10,080 one-minute bars, which is the 168 hour ceiling, so 20 holes is
    // already past the worst of the three.
    const kept = drawableRegions(heatRegions(holedFrame(20), 60), 1);
    expect(kept).toHaveLength(21);
  });

  it('leaves an empty list empty', () => {
    expect(drawableRegions([], 1)).toEqual([]);
  });
});
