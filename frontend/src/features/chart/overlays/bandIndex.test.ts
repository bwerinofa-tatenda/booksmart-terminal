/**
 * MH7a, D453 - the band half of the hit index.
 *
 * Pure geometry, tested without the wire types for the same reason `hitIndex.test.ts`
 * is: the rule is about rects and a thin axis, and nothing here should need a level
 * line to state it.
 */

import { describe, expect, it } from 'vitest';
import { BAND_SLOP_PX, pickBand, type BandGeom } from './bandIndex';

/** A horizontal band: a level line at y 100 running from x 20 to x 500. */
const h = (over: Partial<BandGeom> = {}): BandGeom => ({
  x0: 20,
  x1: 500,
  y0: 100,
  y1: 100,
  axis: 'h',
  ...over,
});

/** A vertical band: the roll marker at x 300, spanning the plot's height. */
const v = (over: Partial<BandGeom> = {}): BandGeom => ({
  x0: 300,
  x1: 300,
  y0: 18,
  y1: 374,
  axis: 'v',
  ...over,
});

describe('pickBand', () => {
  it('finds nothing in an empty index', () => {
    expect(pickBand([], 100, 100)).toBeNull();
  });

  it('hits a point on the band', () => {
    expect(pickBand([h()], 300, 100)).not.toBeNull();
  });

  it('catches a zero-height line within the slop', () => {
    // A level line is drawn 1px thick, so without slop on the thin axis it is a
    // pixel-hunt and effectively unreachable.
    expect(pickBand([h()], 300, 100 + BAND_SLOP_PX)).not.toBeNull();
    expect(pickBand([h()], 300, 100 - BAND_SLOP_PX)).not.toBeNull();
  });

  it('misses one pixel past the slop, on BOTH sides', () => {
    // Both, because a bound is dropped one at a time. With only the high side
    // asserted, a picker missing its low test cards every price above the line.
    expect(pickBand([h()], 300, 100 + BAND_SLOP_PX + 1)).toBeNull();
    expect(pickBand([h()], 300, 100 - BAND_SLOP_PX - 1)).toBeNull();
  });

  it('does not grow the LONG axis', () => {
    // The thin axis is sub-pixel and needs the slop; the long one is hundreds of px
    // and a level line that stops at its `toTime` must stop there, or a card appears
    // over a stretch of chart the line was never measured across.
    expect(pickBand([h()], 501, 100)).toBeNull();
    expect(pickBand([h()], 19, 100)).toBeNull();
  });

  it('grows a vertical band in x, not in y', () => {
    expect(pickBand([v()], 300 + BAND_SLOP_PX, 200)).not.toBeNull();
    expect(pickBand([v()], 300 + BAND_SLOP_PX + 1, 200)).toBeNull();
    expect(pickBand([v()], 300, 374 + 1)).toBeNull();
    expect(pickBand([v()], 300, 18 - 1)).toBeNull();
  });

  it('gives an overlap to the band nearest on its thin axis', () => {
    // Four apart, so the slop puts the point on BOTH and only the distance can
    // separate them. Asserted in both orders, because one order alone is also
    // satisfied by taking the first match, and the other by taking the last.
    const near = h();
    const far = h({ y0: 104, y1: 104 });

    expect(pickBand([near, far], 300, 101)).toBe(near);
    expect(pickBand([far, near], 300, 101)).toBe(near);
  });

  it('gives an exact tie to the later entry', () => {
    // Later is drawn on top, the same rule `pickHit` settles a tie with.
    const first = h();
    const second = h();

    expect(pickBand([first, second], 300, 100)).toBe(second);
  });

  it('never returns a band the point is not on, however near its thin axis', () => {
    // The whole reason this is a containment test and not a nearest-line search: a
    // level line ending 250px to the left is nearer in PRICE than the one under the
    // pointer, and naming it would put a card on a level the trader is not over.
    const short = h({ x1: 50, y0: 107, y1: 107 });
    const under = h({ y0: 110, y1: 110 });

    expect(pickBand([short, under], 300, 108)).toBe(under);
  });

  it('measures a thick band from its CENTRE, not from an edge', () => {
    // A COB block is a rect rather than a line, so `y0 === y1` cannot be assumed,
    // and the point sits on both. Measured from the centre the thick band is the
    // answer at 0; measured from `y0`, which is the cheap way to write it, the
    // thin one wins at 2 against 10.
    const thick = h({ y0: 100, y1: 120 });
    const thin = h({ y0: 112, y1: 112 });

    expect(pickBand([thin, thick], 300, 110)).toBe(thick);
    expect(pickBand([thick, thin], 300, 110)).toBe(thick);
  });

  it('separates a line INSIDE a block from the block', () => {
    // A key level drawn through a COB block, which is the live case, and the one
    // arm above cannot reach: measured to the nearest EDGE both answer zero once
    // the point is inside them, so the block wins on draw order and the more
    // specific thing loses. From the centre the line is 0 against the block's 8.
    const block = h({ y0: 100, y1: 120 });
    const line = h({ y0: 118, y1: 118 });

    expect(pickBand([line, block], 300, 118)).toBe(line);
    expect(pickBand([block, line], 300, 118)).toBe(line);
  });
});
