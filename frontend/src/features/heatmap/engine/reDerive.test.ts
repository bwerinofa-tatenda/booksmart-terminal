import { describe, expect, it } from 'vitest';
import { DRIFT_BUDGET, MIN_HEADROOM, needsReDerive, viewportBaseFor } from './reDerive';

/**
 * Step 3.3a of `docs/heatmap-poc-plan.md`: D17's re-derive trigger, as a pure
 * predicate with no GL in front of it.
 *
 * `base_tick = mid_tick - 512` is recomputed every column, so the newest
 * column walks up and down the texture as price moves. The texture is 4096
 * rows and a column is 1024, which leaves 3072 rows of room for that walk: a
 * column placed at offset 0 fills the bottom quarter, one placed at offset
 * 3072 fills the top quarter, and anything outside that band is partly off the
 * texture. Leaving the band is what rebuilds the whole texture from the CPU
 * ring, so the boundary decides both correctness and a frame cost.
 *
 * The offsets below are therefore written against a viewport base chosen
 * here, not against `viewportBaseFor`, so that arms 1 to 3 and arm 5 pin the
 * predicate on its own. Arm 4 is the one that brings the two together.
 *
 * The boundary arms are written against the literal 3072 and not against
 * `DRIFT_BUDGET`, which is the opposite of the usual advice and is deliberate.
 * The plan's own mutation moves that constant, and an arm written as
 * `DRIFT_BUDGET + 1` moves with it and passes: the first draft of arm 3 did
 * exactly that and survived a mutant the plan calls the whole point of the
 * file. Arm 2 keeps one assertion on the constant so the literal and the
 * symbol cannot drift.
 *
 * The `viewportBaseFor` arms below are written the same way, each with the
 * arithmetic that produced its literal. The union parameters exist because the
 * texture has to hold every band the ring can still draw, not only the newest
 * one: the measured union over a day of GC tier-4 columns is 2,568 ticks.
 *
 * Holding the union is not the whole of it, which is what the council found.
 * A base that holds every band and leaves the newest column against an edge
 * rebuilds on the next tick in that direction, so arms 6 to 8 assert the
 * headroom floor and arm 10 asserts it as a property over a sweep of unions.
 */

const VIEWPORT_BASE = 19_488;

describe('needsReDerive', () => {
  it('arm 1: a base tick inside the band does not re-derive', () => {
    expect(needsReDerive(VIEWPORT_BASE + 1, VIEWPORT_BASE)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 512, VIEWPORT_BASE)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 3071, VIEWPORT_BASE)).toBe(false);
  });

  it('arm 2: a base tick exactly on the upper boundary does not re-derive', () => {
    // The column's last row lands on the texture's last row and nothing is
    // clipped, so the comparison is strict. An inclusive one costs a full
    // texture rebuild at a position that renders perfectly.
    expect(needsReDerive(VIEWPORT_BASE + 3072, VIEWPORT_BASE)).toBe(false);
    // The one line that ties the exported constant to the literal the other
    // arms are written against, so the two cannot drift apart in silence.
    expect(DRIFT_BUDGET).toBe(3072);
  });

  it('arm 3: one row past the upper boundary re-derives', () => {
    expect(needsReDerive(VIEWPORT_BASE + 3073, VIEWPORT_BASE)).toBe(true);
  });

  it('arm 4: a re-derive resets the departure reference', () => {
    const departed = VIEWPORT_BASE + 3073;
    expect(needsReDerive(departed, VIEWPORT_BASE)).toBe(true);

    // The rebuild re-centres on the column that forced it, so the walk starts
    // again with equal room in both directions.
    const rebased = viewportBaseFor(departed);
    expect(needsReDerive(departed, rebased)).toBe(false);
    expect(departed - rebased).toBe(1536);

    // One row further in the same direction. Measured from the new base it is
    // an ordinary column; measured from the old one it would still be outside
    // the band, so a reference that did not move re-derives on every column
    // from here on.
    const next = departed + 1;
    expect(needsReDerive(next, rebased)).toBe(false);
    expect(needsReDerive(next, VIEWPORT_BASE)).toBe(true);
  });

  it('arm 5 (beyond the plans four): the lower boundary is the same rule downwards', () => {
    // Price falls as readily as it rises, and the plan's four arms all walk
    // upwards. Without this the whole downward half of the predicate is
    // unpinned.
    expect(needsReDerive(VIEWPORT_BASE, VIEWPORT_BASE)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE - 1, VIEWPORT_BASE)).toBe(true);
    expect(needsReDerive(VIEWPORT_BASE - 600, VIEWPORT_BASE)).toBe(true);
  });
});

describe('viewportBaseFor', () => {
  it('arm 6: centres the union when it fits, down to the headroom floor', () => {
    // Union spans 37024 - 34000 = 3024 rows inside a 4096-row texture, so
    // 1072 rows are spare and half of them would go below: 34000 - 536 =
    // 33464, an offset of 2536. That is past the floor, which caps the offset
    // at 3072 - 768 = 2304, so the base is 36000 - 2304 = 33696.
    //
    // The whole union is still held. The texture runs [33696, 37792), which
    // covers 34000 up to 37024 with 768 rows left above the newest band.
    expect(viewportBaseFor(36000, 34000, 37024)).toBe(33696);
  });

  it('arm 7: keeps the newest column room to rise when the union cannot fit', () => {
    // Union spans 11024 rows, so the centring goes negative and returns
    // 30000 + 3464 = 33464, an offset of 6536. Capped at 2304, the base is
    // 40000 - 2304 = 37696 and the newest band ends 768 rows below the top.
    //
    // This arm asserted 36928 until the council: offset exactly 3072, the
    // newest column flush against the texture edge, so the very next tick
    // upwards rebuilt 39.3 MB. A union wider than the texture has to lose
    // something and the docstring already said it should be the far end of
    // the history, but the code spent the last row on history instead.
    expect(viewportBaseFor(40000, 30000, 41024)).toBe(37696);
  });

  it('arm 8: keeps it room to fall when the ring holds bands above it', () => {
    // The centred base 9900 + 2002 = 11902 sits above the newest base, which
    // would clip it from below, so the offset floors at MIN_HEADROOM and the
    // base is 10000 - 768 = 9232.
    //
    // This arm asserted the newest base itself, offset 0, which is the same
    // zero-headroom state as arm 7 pointing the other way: one tick down
    // rebuilt.
    expect(viewportBaseFor(10000, 9900, 18000)).toBe(9232);
    // The one line tying the exported floor to the literal, as arm 2 does for
    // DRIFT_BUDGET.
    expect(MIN_HEADROOM).toBe(768);
  });

  it('arm 9: the defaults are a self union', () => {
    // One column, so the union is its own band and the spare 3072 rows split
    // evenly: 5000 - 1536 = 3464. The offset is 1536, inside [768, 2304], so
    // the floor does not touch the symmetric case it exists to protect.
    expect(viewportBaseFor(5000)).toBe(3464);
  });

  it('arm 10: the newest column keeps room on both sides of any union', () => {
    // The property arms 6 to 8 are three instances of, stated once. The
    // shipped code guaranteed only that the newest band was WHOLE, which at
    // the extremes it satisfied by pinning that band against an edge, so
    // every subsequent tick in the direction of the edge rebuilt. What the
    // texture is for is the walk, and a walk needs room at both ends.
    const newest = 40_000;
    for (const lo of [39_000, 38_000, 36_000, 30_000, 10_000]) {
      for (const hi of [41_024, 45_000, 60_000]) {
        const offset = newest - viewportBaseFor(newest, lo, hi);
        expect(offset).toBeGreaterThanOrEqual(768);
        expect(offset).toBeLessThanOrEqual(3072 - 768);
      }
    }
  });
});
