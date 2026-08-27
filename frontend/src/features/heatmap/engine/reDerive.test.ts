import { describe, expect, it } from 'vitest';
import { DRIFT_BUDGET, needsReDerive, viewportBaseFor } from './reDerive';

/**
 * Step 3.3a of `docs/heatmap-poc-plan.md`: D17's re-derive trigger, as a pure
 * predicate with no GL in front of it.
 *
 * `base_tick = mid_tick - 512` is recomputed every column, so the newest
 * column walks up and down the texture as price moves. The texture is 2048
 * rows and a column is 1024, which leaves 1024 rows of room for that walk: a
 * column placed at offset 0 fills the bottom half, one placed at offset 1024
 * fills the top half, and anything outside that band is partly off the
 * texture. Leaving the band is what rebuilds the whole 19.7 MB texture from
 * the CPU ring, so the boundary decides both correctness and a frame cost.
 *
 * The offsets below are therefore written against a viewport base chosen
 * here, not against `viewportBaseFor`, so that arms 1 to 3 and arm 5 pin the
 * predicate on its own. Arm 4 is the one that brings the two together.
 *
 * D426 fixed both numbers, so the literals are the shipped values rather than
 * a fixture: 1024 rows per column and a 2048-row texture.
 */

const VIEWPORT_BASE = 19_488;

describe('needsReDerive', () => {
  it('arm 1: a base tick inside the band does not re-derive', () => {
    expect(needsReDerive(VIEWPORT_BASE + 1, VIEWPORT_BASE)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 512, VIEWPORT_BASE)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 1023, VIEWPORT_BASE)).toBe(false);
  });

  it('arm 2: a base tick exactly on the upper boundary does not re-derive', () => {
    // The column's last row lands on the texture's last row and nothing is
    // clipped, so the comparison is strict. An inclusive one costs a full
    // texture rebuild at a position that renders perfectly.
    expect(DRIFT_BUDGET).toBe(1024);
    expect(needsReDerive(VIEWPORT_BASE + DRIFT_BUDGET, VIEWPORT_BASE)).toBe(false);
  });

  it('arm 3: one row past the upper boundary re-derives', () => {
    expect(needsReDerive(VIEWPORT_BASE + DRIFT_BUDGET + 1, VIEWPORT_BASE)).toBe(true);
  });

  it('arm 4: a re-derive resets the departure reference', () => {
    const departed = VIEWPORT_BASE + DRIFT_BUDGET + 1;
    expect(needsReDerive(departed, VIEWPORT_BASE)).toBe(true);

    // The rebuild re-centres on the column that forced it, so the walk starts
    // again with equal room in both directions.
    const rebased = viewportBaseFor(departed);
    expect(needsReDerive(departed, rebased)).toBe(false);
    expect(departed - rebased).toBe(DRIFT_BUDGET / 2);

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
