import { describe, expect, it } from 'vitest';

import { dirtyRange } from './dirtyRange';

/**
 * Step 3.6 of `docs/heatmap-poc-plan.md`, the half of it that is not a browser.
 *
 * The gate the step asks for injects a five-column gap and asserts the scar
 * appears, and it needs a GPU to see one pixel of that. These arms are the same
 * question one level down, where it is arithmetic: given the column that just
 * arrived and the one before it, which absolute indices does the texture now
 * hold a wrong answer for.
 *
 * The answer being wrong is not a cosmetic loss. `uploadRange` paints a slot the
 * ring never received as a scar, but only if the walk reaches it, and a walk
 * that covers the arriving slot alone never does. Before the ring wraps those
 * slots hold zeros and draw as ground, so a dropped column looks like an empty
 * book; after it wraps they hold the column from two minutes ago and draw as
 * liquidity that is not there.
 *
 * `BASE` is far from zero on purpose. An absolute index is about 3.4e10 in
 * production, so an arm written around small numbers would not notice a
 * `Math.abs` or an `Int32Array` anywhere in the path.
 */

/** As `ring.ts` sets it: two minutes of columns at 20 Hz. */
const CAPACITY = 2400;

/** Roughly where the 50 ms grid actually is, rather than near zero. */
const BASE = 34_000_000_000;

describe('dirtyRange', () => {
  it('arm 1: the next column in the grid is a range of one', () => {
    expect(
      dirtyRange({
        arriving: BASE + 1,
        previous: BASE,
        oldestDrawable: BASE - 100,
        rebuild: false,
      }),
    ).toEqual({ first: BASE + 1, last: BASE + 1 });
  });

  it('arm 2: a dropped column widens the range to cover what was skipped', () => {
    // Five slots the sampler never delivered, which is the gap step 3.6's gate
    // injects. They have to be walked or they keep whatever the texture holds.
    expect(
      dirtyRange({
        arriving: BASE + 6,
        previous: BASE,
        oldestDrawable: BASE - 100,
        rebuild: false,
      }),
    ).toEqual({ first: BASE + 1, last: BASE + 6 });
  });

  it('arm 3: a gap longer than the ring stops at the oldest drawable slot', () => {
    // Everything older has been overwritten by the walk's own wrap, so reaching
    // past it would rewrite each texture column several times over.
    const arriving = BASE + 5_000;
    const oldestDrawable = arriving - CAPACITY + 1;

    expect(dirtyRange({ arriving, previous: BASE, oldestDrawable, rebuild: false })).toEqual({
      first: oldestDrawable,
      last: arriving,
    });
  });

  it('arm 4: a rebuild covers everything drawable, whatever came before', () => {
    // D17's re-derive moves the viewport base, so every column already in the
    // texture is placed against a band that no longer exists.
    expect(
      dirtyRange({
        arriving: BASE + 1,
        previous: BASE,
        oldestDrawable: BASE - 100,
        rebuild: true,
      }),
    ).toEqual({ first: BASE - 100, last: BASE + 1 });
  });

  it('arm 5: a column that arrives out of order never inverts the range', () => {
    // `first > last` walks nothing, so the late column would be dropped by the
    // one piece of code that exists to draw it.
    expect(
      dirtyRange({
        arriving: BASE,
        previous: BASE + 5,
        oldestDrawable: BASE - 10,
        rebuild: false,
      }),
    ).toEqual({ first: BASE, last: BASE });
  });
});
