import { describe, expect, it } from 'vitest';
import { HIT_MIN_PX, HIT_SLOP_PX, circumradius, hitRadius, pickHit, type MarkGeom } from './hitIndex';

type Probe = MarkGeom & { id: string };

const g = (over: Partial<Probe> = {}): Probe => ({
  id: 'a',
  x: 100,
  y: 100,
  r: 8,
  ...over,
});

describe('hitRadius', () => {
  it("adds the slop to the mark's own drawn radius", () => {
    expect(hitRadius(8)).toBe(8 + HIT_SLOP_PX);
    expect(hitRadius(20)).toBe(20 + HIT_SLOP_PX);
  });

  it('floors the result so a 2px mark is still catchable', () => {
    // 2 + 3 = 5, which is under the floor, so the floor is what applies.
    expect(hitRadius(2)).toBe(HIT_MIN_PX);
    expect(HIT_MIN_PX).toBe(6);
  });
});

// D468. One table for the six shapes the overlays draw, so a seventh cannot get a disc
// hit test by omission. The picker stays shape-blind: this resolves to one number at PUSH
// time, which is what separates it from the per-shape branching MH9 C7 rejected.
describe('circumradius', () => {
  it('leaves a disc and a diamond at the radius they drew at', () => {
    // The diamond's vertices sit at exactly (0, +/-r) and (+/-r, 0), so the drawn disc
    // already covers them and inflating it would only steal picks from a neighbour.
    expect(circumradius('disc', 8)).toBe(8);
    expect(circumradius('diamond', 8)).toBe(8);
  });

  it('reaches the far corner of a square and of a flat-based triangle', () => {
    expect(circumradius('square', 8)).toBeCloseTo(11.3137, 4);
    expect(circumradius('triangle', 8)).toBeCloseTo(11.3137, 4);
  });

  it("reaches the flag's pennant tip, which is past the pole and short of a corner", () => {
    // Tip at (r, r/2) against pole ends at (0, +/-r), so sqrt(1.25) and not 1 or SQRT2.
    expect(circumradius('flag', 8)).toBeCloseTo(8.9443, 4);
    expect(circumradius('flag', 8)).toBeGreaterThan(8);
    expect(circumradius('flag', 8)).toBeLessThan(circumradius('square', 8));
  });

  it('scales with the radius, because a relative-mode pin is sized per frame', () => {
    // r reaches 22 in relative mode, which is where C7's dead band was 6.11px.
    expect(circumradius('square', 22)).toBeCloseTo(31.1127, 4);
    expect(circumradius('square', 0)).toBe(0);
  });
});

describe('pickHit', () => {
  it('returns null on an empty index', () => {
    expect(pickHit([], 100, 100)).toBeNull();
  });

  it('catches a 2px mark at 6px, on the floor rather than on 2 plus the slop', () => {
    const marks = [g({ r: 2 })];
    expect(pickHit(marks, 105, 100)?.id).toBe('a');
    expect(pickHit(marks, 106, 100)?.id).toBe('a');
  });

  it('includes the boundary and returns null one px outside it', () => {
    const marks = [g({ r: 8 })]; // hit radius 11
    expect(pickHit(marks, 111, 100)?.id).toBe('a');
    expect(pickHit(marks, 112, 100)).toBeNull();
  });

  it('measures distance radially, not per axis', () => {
    const marks = [g({ r: 8 })]; // hit radius 11
    // (8,8) is 11.31 away, so it is outside even though each axis alone is inside.
    expect(pickHit(marks, 108, 108)).toBeNull();
    expect(pickHit(marks, 107, 107)?.id).toBe('a'); // 9.90 away
  });

  it('picks the nearest centre when two marks both cover the point', () => {
    const far = g({ id: 'far', x: 100, y: 100, r: 20 });
    const near = g({ id: 'near', x: 108, y: 100, r: 20 });
    // At x=110 the point is 10px from far and 2px from near; both cover it.
    expect(pickHit([far, near], 110, 100)?.id).toBe('near');
    // Order must not decide it, so the same answer with the near one drawn first.
    expect(pickHit([near, far], 110, 100)?.id).toBe('near');
  });

  it('gives an exact distance tie to the later draw order, which is what is on top', () => {
    const under = g({ id: 'under', x: 100, y: 100, r: 10 });
    const over = g({ id: 'over', x: 100, y: 100, r: 10 });
    expect(pickHit([under, over], 104, 100)?.id).toBe('over');
    expect(pickHit([over, under], 104, 100)?.id).toBe('under');
  });

  // MH9 C7. The picker assumes a disc, so a shape whose corners reach past its own
  // radius is unreachable there. The pushed circumradius is what closes that, and the
  // slop still sits on top of it, so every mark keeps the same affordance.
  it('honours a pushed circumradius over the drawn radius', () => {
    // A square of half-side 22: its corner is 31.11 out, against a hit radius of 25.
    const square = g({ id: 'square', r: 22, hitR: 22 * Math.SQRT2 });
    expect(pickHit([square], 122, 122)?.id).toBe('square');
    // Control, and it is the point: the SAME geometry pushing nothing stays unreachable,
    // so this is opt-in per shape and not a slop increase handed to every mark.
    expect(pickHit([g({ r: 22 })], 122, 122)).toBeNull();
  });

  it('skips a nearer mark that does not cover the point', () => {
    // The cheap wrong implementation is a global nearest-centre search. Nearest
    // only decides between marks that are already hits.
    const tiny = g({ id: 'tiny-near', x: 100, y: 100, r: 1 }); // hit radius 6
    const big = g({ id: 'big-far', x: 120, y: 100, r: 30 }); // hit radius 33
    // 8px from tiny, which is outside its 6; 12px from big, which is inside its 33.
    expect(pickHit([tiny, big], 108, 100)?.id).toBe('big-far');
  });
});
