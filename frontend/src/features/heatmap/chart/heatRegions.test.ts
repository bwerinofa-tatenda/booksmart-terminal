import { describe, expect, it } from 'vitest';

import type { PlotFrame } from '../../chart/engine/types';
import { heatRegions, unionWindow } from './heatRegions';

/**
 * Staged the way 1.1 to 1.4a were: the module ships returning ONE run over the whole
 * span with no pad, which is what a time-linear reading of the plot would give, so
 * every arm below fails on a coordinate rather than on a missing import.
 *
 * The fixture is a five-bar view whose fourth bar is 20 minutes after its third, which
 * is the shape a session break has: on the chart those two bars are adjacent, and in
 * time they are not.
 */

const TF = 300;

function frameOf(opens: number[], slots: number, plotW: number): PlotFrame {
  return { padT: 18, padB: 26, plotW, plotH: 500, slots, opens, hi: 2400, lo: 2380 };
}

const GAPPED = [0, 300, 600, 1800, 2100];

describe('heatRegions', () => {
  it('splits at a missing bar', () => {
    expect(heatRegions(frameOf(GAPPED, 5, 500), TF)).toEqual([
      { x0: 0, x1: 300, fromMs: 0, toMs: 900_000 },
      { x0: 300, x1: 500, fromMs: 1_800_000, toMs: 2_400_000 },
    ]);
  });

  it('pads the last run to the plot edge', () => {
    expect(heatRegions(frameOf([0, 300, 600], 7, 700), TF)).toEqual([
      { x0: 0, x1: 700, fromMs: 0, toMs: 2_100_000, padMs: 1_200_000 },
    ]);
  });

  it('pads only the last run', () => {
    expect(heatRegions(frameOf(GAPPED, 9, 900), TF)).toEqual([
      { x0: 0, x1: 300, fromMs: 0, toMs: 900_000 },
      { x0: 300, x1: 900, fromMs: 1_800_000, toMs: 3_600_000, padMs: 1_200_000 },
    ]);
  });

  it('adds no pad when the slots equal the bars', () => {
    expect(heatRegions(frameOf([0, 300, 600], 3, 300), TF)).toEqual([
      { x0: 0, x1: 300, fromMs: 0, toMs: 900_000 },
    ]);
  });

  it('returns no regions for an empty view', () => {
    expect(heatRegions(frameOf([], 4, 400), TF)).toEqual([]);
  });

  it('rejects a non-positive timeframe', () => {
    expect(() => heatRegions(frameOf([0, 300], 2, 200), 0)).toThrow();
  });
});

describe('unionWindow', () => {
  it('spans the first from to the last to', () => {
    expect(unionWindow(heatRegions(frameOf(GAPPED, 5, 500), TF))).toEqual({
      fromMs: 0,
      toMs: 2_400_000,
    });
  });

  it('is null for no regions', () => {
    expect(unionWindow([])).toBeNull();
  });

  it('excludes the right-edge pad', () => {
    // The pad is empty slots to the right of the newest bar, so its time has not
    // happened yet. Asking history for it widens every request by up to four bars
    // of the future and reads back as coverage the reply can never satisfy.
    const regions = heatRegions(frameOf([0, 300, 600], 7, 700), TF);
    expect(regions[0].toMs).toBe(2_100_000);
    expect(unionWindow(regions)).toEqual({ fromMs: 0, toMs: 900_000 });
  });
});
