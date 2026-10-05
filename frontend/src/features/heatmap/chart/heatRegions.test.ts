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
      { x0: 0, x1: 700, fromMs: 0, toMs: 2_100_000, padMs: 1_200_000, holdFromMs: 600_000 },
    ]);
  });

  it('pads only the last run', () => {
    expect(heatRegions(frameOf(GAPPED, 9, 900), TF)).toEqual([
      { x0: 0, x1: 300, fromMs: 0, toMs: 900_000 },
      { x0: 300, x1: 900, fromMs: 1_800_000, toMs: 3_600_000, padMs: 1_200_000, holdFromMs: 2_100_000 },
    ]);
  });

  it('holds only the last run, from the open of its last bar', () => {
    const regions = heatRegions(frameOf(GAPPED, 9, 900), TF);
    expect(regions[0], 'first run of the padded gapped view').not.toHaveProperty('holdFromMs');
    expect(regions[1].holdFromMs, 'last run of the padded gapped view').toBe(2_100_000);
  });

  it('adds no pad when the slots equal the bars', () => {
    expect(heatRegions(frameOf([0, 300, 600], 3, 300), TF)).toEqual([
      { x0: 0, x1: 300, fromMs: 0, toMs: 900_000 },
    ]);
  });

  it('carries no hold on any run of a view with no pad', () => {
    for (const run of heatRegions(frameOf(GAPPED, 5, 500), TF)) {
      expect(run).not.toHaveProperty('holdFromMs');
    }
  });

  it('a short daily step does not overlap the next run', () => {
    // 1D alone can do this. Every smaller timeframe buckets by
    // `floor(epoch / tfSec)`, so its steps are exact multiples by construction;
    // 1D is anchored on the house 18:00 ET trade date, a LOCAL-time convention,
    // so a US DST transition puts a 23-hour or a 25-hour step between opens.
    // At 23 hours a run ending at `open + 86400` overruns the next open by an
    // hour and the same hour of book is drawn in two candle slots.
    const short = heatRegions(frameOf([0, 82_800], 2, 200), 86_400);
    expect(short[0].toMs).toBe(82_800_000);
    expect(short[1].fromMs).toBe(82_800_000);

    // The control, and it is the reason this clamps rather than snapping to the
    // next open: a 25-hour step leaves a genuine one-hour gap that no bar
    // covers, and drawing book into it would be the same error the other way.
    const long = heatRegions(frameOf([0, 90_000], 2, 200), 86_400);
    expect(long[0].toMs).toBe(86_400_000);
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

  it('excludes the pad of the LAST run, not of the first', () => {
    // The production shape: a session break splits the view, and the pad is on
    // the run at the live edge. Reading the pad off the wrong run leaves the
    // whole of it in the request again, and a single-run fixture cannot tell.
    const regions = heatRegions(frameOf(GAPPED, 9, 900), TF);
    expect(regions).toHaveLength(2);
    expect(regions[0].padMs).toBeUndefined();
    expect(unionWindow(regions)).toEqual({ fromMs: 0, toMs: 2_400_000 });
  });
});
