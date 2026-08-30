import { describe, expect, it } from 'vitest';
import { DRIFT_BUDGET, needsReDerive, viewportBaseFor } from './reDerive';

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
  it('arm 6: centres the union when it fits', () => {
    // Union spans 37024 - 34000 = 3024 rows inside a 4096-row texture, so
    // 1072 rows are spare and half of them go below: 34000 - 536 = 33464.
    // Neither clamp binds: the low bound is 36000 + 1024 - 4096 = 32928.
    expect(viewportBaseFor(36000, 34000, 37024)).toBe(33464);
  });

  it('arm 7: clamps low so the newest band stays whole', () => {
    // Union spans 11024 rows and cannot fit, so the centring goes negative and
    // returns 30000 + 3464 = 33464, which would clip the newest column's top.
    // The low clamp keeps that column whole: 40000 + 1024 - 4096 = 36928.
    expect(viewportBaseFor(40000, 30000, 41024)).toBe(36928);
  });

  it('arm 8: clamps high in a falling market', () => {
    // The ring still holds bands far above the newest column, so the centred
    // base 9900 + 2002 = 11902 sits above the newest base and would clip it
    // from below. The high clamp is the newest base itself.
    expect(viewportBaseFor(10000, 9900, 18000)).toBe(10000);
  });

  it('arm 9: the defaults are a self union', () => {
    // One column, so the union is its own band and the spare 3072 rows split
    // evenly: 5000 - 1536 = 3464.
    expect(viewportBaseFor(5000)).toBe(3464);
  });
});
