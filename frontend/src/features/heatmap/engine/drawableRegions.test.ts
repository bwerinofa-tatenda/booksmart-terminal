/**
 * Set D item D1: the draw loop is bounded and skips regions with no width.
 *
 * The engine's loop had nothing between one region per discontinuous bar and
 * one `drawArrays` per region, and its device width could round to zero. These
 * arms are on the CPU half because jsdom has no WebGL2, so an arm on `draw`
 * itself would return at the context guard and assert nothing.
 */

import { describe, expect, it } from 'vitest';

import { MAX_DRAW_REGIONS, drawableRegions } from './drawableRegions';
import type { DrawRegion } from './HeatmapEngine';

const region = (x0: number, x1: number): DrawRegion => ({
  x0,
  x1,
  fromMs: 1_000,
  toMs: 2_000,
});

/** `n` regions each a comfortable pixel wide, so only the cap can drop one. */
const many = (n: number): DrawRegion[] =>
  Array.from({ length: n }, (_, i) => region(i * 10, i * 10 + 8));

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

  it('caps at an order of magnitude over the worst real case', () => {
    // Every fixture above derives its length from the constant, so raising the
    // constant moves them with it and no arm above can see the drift. About
    // seven runs is the worst case at a 168 hour lookback.
    expect(MAX_DRAW_REGIONS).toBeGreaterThanOrEqual(16);
    expect(MAX_DRAW_REGIONS).toBeLessThanOrEqual(256);
  });

  it('leaves an empty list empty', () => {
    expect(drawableRegions([], 1)).toEqual([]);
  });
});
