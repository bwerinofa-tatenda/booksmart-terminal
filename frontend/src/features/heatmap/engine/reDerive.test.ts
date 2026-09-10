import { describe, expect, it } from 'vitest';
import {
  DRIFT_BUDGET,
  MIN_HEADROOM,
  TEX_ROWS,
  needsReDerive,
  viewportBaseFor,
} from './reDerive';

/**
 * Step 3.3a of `docs/heatmap-poc-plan.md`: D17's re-derive trigger, as a pure
 * predicate with no GL in front of it.
 *
 * `base_tick = mid_tick - row_count / 2` is recomputed every column, so the
 * newest column walks up and down the texture as price moves. The texture is
 * 4096 rows and a band is 2048, which leaves 2048 rows of room for that walk: a
 * column placed at offset 0 fills the bottom half, one placed at offset 2048
 * fills the top half, and anything outside that band is partly off the texture.
 * Leaving the band is what rebuilds the whole texture from the CPU ring, so the
 * boundary decides both correctness and a frame cost.
 *
 * The offsets below are therefore written against a viewport base chosen
 * here, not against `viewportBaseFor`, so that arms 1 to 3 and arm 5 pin the
 * predicate on its own. Arm 4 is the one that brings the two together.
 *
 * The boundary arms are written against the literal 2048 and not against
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
 * one: the measured mid travel over a day of GC tier-4 columns is 1,544 ticks,
 * which is a 3,592-tick union of 2,048-row bands.
 *
 * Holding the union is not the whole of it, which is what the council found.
 * A base that holds every band and leaves the newest column against an edge
 * rebuilds on the next tick in that direction, so arms 6 to 8 assert the
 * headroom floor and arm 10 asserts it as a property over a sweep of unions.
 */

const VIEWPORT_BASE = 19_488;
/** One tick to a row, so a tick offset and a row offset are the same number
 *  here, which is what arms 13 and 14 exist to stop being the only case. */
const Q = 1;
/** NQ's four (D557). `engineQuantum.test.ts` drives this function through the
 * engine, which only ever reaches the clamped return with a fitting union, so
 * the two paths it cannot reach are pinned here instead. */
const NQ_Q = 4;

describe('needsReDerive', () => {
  it('arm 1: a base tick inside the band does not re-derive', () => {
    expect(needsReDerive(VIEWPORT_BASE + 1, VIEWPORT_BASE, Q)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 512, VIEWPORT_BASE, Q)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE + 2047, VIEWPORT_BASE, Q)).toBe(false);
  });

  it('arm 2: a base tick exactly on the upper boundary does not re-derive', () => {
    // The column's last row lands on the texture's last row and nothing is
    // clipped, so the comparison is strict. An inclusive one costs a full
    // texture rebuild at a position that renders perfectly.
    expect(needsReDerive(VIEWPORT_BASE + 2048, VIEWPORT_BASE, Q)).toBe(false);
    // The one line that ties the exported constant to the literal the other
    // arms are written against, so the two cannot drift apart in silence.
    expect(DRIFT_BUDGET).toBe(2048);
  });

  it('arm 3: one row past the upper boundary re-derives', () => {
    expect(needsReDerive(VIEWPORT_BASE + 2049, VIEWPORT_BASE, Q)).toBe(true);
  });

  it('arm 4: a re-derive resets the departure reference', () => {
    const departed = VIEWPORT_BASE + 2049;
    expect(needsReDerive(departed, VIEWPORT_BASE, Q)).toBe(true);

    // The rebuild re-centres on the column that forced it, so the walk starts
    // again with equal room in both directions.
    const rebased = viewportBaseFor(departed, Q);
    expect(needsReDerive(departed, rebased, Q)).toBe(false);
    expect(departed - rebased).toBe(1024);

    // One row further in the same direction. Measured from the new base it is
    // an ordinary column; measured from the old one it would still be outside
    // the band, so a reference that did not move re-derives on every column
    // from here on.
    const next = departed + 1;
    expect(needsReDerive(next, rebased, Q)).toBe(false);
    expect(needsReDerive(next, VIEWPORT_BASE, Q)).toBe(true);
  });

  it('arm 5 (beyond the plans four): the lower boundary is the same rule downwards', () => {
    // Price falls as readily as it rises, and the plan's four arms all walk
    // upwards. Without this the whole downward half of the predicate is
    // unpinned.
    expect(needsReDerive(VIEWPORT_BASE, VIEWPORT_BASE, Q)).toBe(false);
    expect(needsReDerive(VIEWPORT_BASE - 1, VIEWPORT_BASE, Q)).toBe(true);
    expect(needsReDerive(VIEWPORT_BASE - 600, VIEWPORT_BASE, Q)).toBe(true);
  });
});

describe('viewportBaseFor', () => {
  it('arm 6: centres the union when it fits, down to the headroom floor', () => {
    // Union spans 37024 - 34600 = 2424 rows inside a 4096-row texture, so
    // 1672 rows are spare and half of them would go below: 34600 - 836 =
    // 33764, an offset of 2236. That is past the floor, which caps the offset
    // at 2048 - 512 = 1536, so the base is 36000 - 1536 = 34464.
    //
    // The whole union is still held. The texture runs [34464, 38560), which
    // covers 34600 up to 37024 with 512 rows left above the newest band.
    //
    // The union was [34000, 37024) at the narrow band, which the floor now
    // clips by 464 rows: 2048 of band plus 512 of headroom at each end leaves
    // only 1536 rows below the newest base, where 1024 of band left 2304. That
    // is the trade W5 buys the wider book with, and arm 7 is where it shows.
    expect(viewportBaseFor(36000, Q, 34600, 37024)).toBe(34464);
  });

  it('arm 7: keeps the newest column room to rise when the union cannot fit', () => {
    // Union spans 11024 rows, so the centring goes negative and returns
    // 30000 + 3464 = 33464, an offset of 6536. Capped at 1536, the base is
    // 40000 - 1536 = 38464 and the newest band ends 512 rows below the top.
    //
    // This arm asserted the zero-headroom base until the council: offset
    // exactly DRIFT_BUDGET, the newest column flush against the texture edge,
    // so the very next tick upwards rebuilt 39.3 MB. A union wider than the
    // texture has to lose something and the docstring already said it should
    // be the far end of the history, but the code spent the last row on
    // history instead.
    expect(viewportBaseFor(40000, Q, 30000, 41024)).toBe(38464);
  });

  it('arm 8: keeps it room to fall when the ring holds bands above it', () => {
    // The centred base 9900 + 2002 = 11902 sits above the newest base, which
    // would clip it from below, so the offset floors at MIN_HEADROOM and the
    // base is 10000 - 512 = 9488.
    //
    // This arm asserted the newest base itself, offset 0, which is the same
    // zero-headroom state as arm 7 pointing the other way: one tick down
    // rebuilt.
    expect(viewportBaseFor(10000, Q, 9900, 18000)).toBe(9488);
    // The one line tying the exported floor to the literal, as arm 2 does for
    // DRIFT_BUDGET.
    expect(MIN_HEADROOM).toBe(512);
  });

  it('arm 9: the defaults are a self union', () => {
    // One column, so the union is its own band and the spare 2048 rows split
    // evenly: 5000 - 1024 = 3976. The offset is 1024, inside [512, 1536], so
    // the floor does not touch the symmetric case it exists to protect.
    expect(viewportBaseFor(5000, Q)).toBe(3976);
  });

  it('arm 10: the newest column is whole in every union, and clear of both edges in one that leaves room', () => {
    // The property arms 6 to 9 and 11 are instances of, stated once. Two
    // properties, because the two guarantees have different reach. Whole is
    // unconditional: a clipped live column is a wrong picture. Headroom is a
    // guess about the next tick, so it yields when holding the union costs it,
    // and 3072 is where it starts to: 4096 rows of texture less 512 at each
    // end is the widest union that leaves the newest column somewhere legal
    // to sit.
    //
    // This asserted the headroom unconditionally and swept unions with `hi` at
    // 41024, which is below the newest column's own band end of 42048 and so
    // is not a union `position` can pass. That figure was the 1024-row band's
    // and survived W5's doubling. At the realizable widths the unconditional
    // form is simply false: a union of 4048 rows inside a 4096-row texture has
    // 48 rows of slack, and 1024 of headroom does not come out of 48.
    const newest = 40_000;
    for (const lo of [40_000, 39_500, 39_000, 38_500, 38_000, 36_000, 30_000, 10_000]) {
      for (const hi of [42_048, 45_000, 60_000]) {
        const offset = newest - viewportBaseFor(newest, Q, lo, hi);
        expect(offset).toBeGreaterThanOrEqual(0);
        expect(offset).toBeLessThanOrEqual(2048);
        if (hi - lo <= 3072) {
          expect(offset).toBeGreaterThanOrEqual(512);
          expect(offset).toBeLessThanOrEqual(2048 - 512);
        }
      }
    }
  });

  it('arm 11: a union that fits the texture is held whole', () => {
    // Newest base 35488, so its own band is [35488, 37536) and the union runs
    // [33488, 37536): 4048 rows inside a 4096-row texture, with 48 to spare.
    // It fits, so every column the ring holds is drawable and nothing has to
    // disappear.
    //
    // The headroom clamp took it apart anyway. Centring gives 33488 - 24 =
    // 33464, an offset of 2024, which the clamp cuts to 1536 and puts the base
    // at 33952: the texture then runs [33952, 38048) and the bottom 464 rows of
    // the union fall off it. That is the operator's own complaint, arrived at
    // from the other direction. Levels disappear, and here they disappear
    // while there is room on the texture for them.
    const base = viewportBaseFor(35_488, Q, 33_488, 37_536);
    expect(base).toBeLessThanOrEqual(33_488);
    expect(base + TEX_ROWS).toBeGreaterThanOrEqual(37_536);
    // Which of the feasible bases: the highest one, because that is the
    // closest to the headroom the clamp asked for.
    expect(base).toBe(33_488);
  });

  it('arm 12: two mids the texture can hold at once do not rebuild each other', () => {
    // Mids 34512 and 36049 alternating, which is 1537 ticks apart and well
    // inside a 4096-row texture: bases 33488 and 35025, a union of [33488,
    // 37073) spanning 3585. A single base holds both bands whole, so the
    // correct rebuild count over any number of alternations is one.
    //
    // The clamp made the base a function of the newest column instead of the
    // union, so it alternated too: 32976 when the low mid arrived and 33489
    // when the high one did. Each of those is outside the other band by one
    // row, so every single arrival re-derived and uploaded 39.3 MB. The two
    // guards were fighting: the headroom the clamp was protecting is what
    // pushed the other band off the texture.
    const unionLo = 33_488;
    const unionHi = 37_073;
    for (const newest of [33_488, 35_025]) {
      const viewport = viewportBaseFor(newest, Q, unionLo, unionHi);
      expect(needsReDerive(33_488, viewport, Q)).toBe(false);
      expect(needsReDerive(35_025, viewport, Q)).toBe(false);
    }
  });

  it('arm 13: the unfittable union answers in ticks, not in the rows it reasoned in', () => {
    // Arm 7's union, at four ticks to a row: rows [30000, 41024) against a
    // 4096-row texture, so `lowest` exceeds `highest` and the early return
    // fires. Same 38464 rows of answer, and 153856 ticks of it.
    //
    // The engine cannot reach this branch. A union this wide needs the ring to
    // hold 11024 rows of distinct bands, which is 16384 ticks past the texture
    // at this quantum, so the early return has no caller that drives it and no
    // arm above it that scales.
    expect(viewportBaseFor(160_000, NQ_Q, 120_000, 164_096)).toBe(153_856);
  });

  it('arm 14: the self union default is a band of ROWS, so four ticks apiece', () => {
    // Arm 9 at four ticks to a row. The default `unionHi` is a band above the
    // newest base, and a band is 2048 ROWS, so at this quantum it is 8192 ticks
    // up rather than 2048: rows [5000, 7048), centred at 3976, times four.
    //
    // Arm 9 cannot pin that multiply, because at quantum one the band in rows
    // and the band in ticks are the same 2048. The engine cannot either: its
    // only call passes all four arguments, so nothing else reaches the default.
    expect(viewportBaseFor(20_000, NQ_Q)).toBe(15_904);
  });
});
