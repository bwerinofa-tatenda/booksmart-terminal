import { describe, expect, it } from 'vitest';
import { bands, PROFILE_MIN_W, PROFILE_W } from './bands';

// The ruled band table, `docs/chart-gutter-redesign-plan.md` section 3.1, transcribed from the
// layout study's own grid template `cols: "1fr 105px 74px 90px 110px"`. Left to right on the
// wide arm: plot | profile 105 | axis 74 | resting 90 | labels 110, and 105+74+90+110 = 379.
// At the golden width of 1384 that puts the four boundaries at 1005, 1110, 1184 and 1274.
const W_GOLDEN = 1384;

describe('bands (GD1: one function owns every x boundary)', () => {
  it('lays out the four wide-arm boundaries at the ruled widths', () => {
    const b = bands(W_GOLDEN, true);
    expect(b.chrome).toBe(379);
    expect(b.plotW).toBe(1005);
    // profile 105
    expect(b.profileX0).toBe(1005);
    expect(b.profileX1).toBe(1110);
    // axis 74
    expect(b.axisX0).toBe(1110);
    expect(b.axisX1).toBe(1184);
    // resting 90
    expect(b.restX0).toBe(1184);
    expect(b.restX1).toBe(1274);
    // labels 110, DOM-owned, so only its left edge is published
    expect(b.labelX0).toBe(1274);
    expect(b.profileInline).toBe(false);
  });

  it('collapses the profile to an inline overlay when there is no series', () => {
    const b = bands(W_GOLDEN, false);
    expect(b.chrome).toBe(274);
    expect(b.plotW).toBe(1110);
    expect(b.profileInline).toBe(true);
    // No column of its own: the two x's collapse onto the plot's right edge, which is the
    // edge the in-plot overlay is right-anchored against (section 4.3).
    expect(b.profileX0).toBe(b.profileX1);
    expect(b.profileX0).toBe(1110);
    // The other three bands keep their ruled widths and simply move left with the plot.
    expect(b.axisX0).toBe(1110);
    expect(b.axisX1).toBe(1184);
    expect(b.restX0).toBe(1184);
    expect(b.restX1).toBe(1274);
    expect(b.labelX0).toBe(1274);
  });

  it('flips arms at PROFILE_MIN_W, inclusively (GD5, GD6)', () => {
    expect(PROFILE_MIN_W).toBe(1100);
    // >= , so the breakpoint width itself gets the band.
    expect(bands(1100, true).chrome).toBe(379);
    expect(bands(1100, true).profileInline).toBe(false);
    expect(bands(1099, true).chrome).toBe(274);
    expect(bands(1099, true).profileInline).toBe(true);
  });

  it('never opens the band on width alone, nor on a series alone', () => {
    // Both halves of GD2 must hold. A wide pane with no series is still the narrow arm.
    expect(bands(1600, false).profileInline).toBe(true);
    expect(bands(900, true).profileInline).toBe(true);
    expect(bands(1600, true).profileInline).toBe(false);
  });

  it('publishes the ruled 105 as the one constant the VP/DP band draws into (V7)', () => {
    // Until V7 the 105 was written down twice, here and as `profileBand.ts`'s own `BAND_W`,
    // because two plans own the two halves: this one owns where the slot sits and
    // `docs/vp-dp-sprint-plan.md` owns what is drawn in it. V7 makes this module the
    // authority and the draw module a consumer, so the number can no longer drift; the
    // direction is forced as well as chosen, since `types.ts` already imports `Bands` from
    // here and the other direction would close a cycle.
    expect(PROFILE_W).toBe(105);
    expect(bands(W_GOLDEN, true).profileX1 - bands(W_GOLDEN, true).profileX0).toBe(PROFILE_W);
    // There is nothing left to tile it with. Ruling 1 of 2026-08-18 replaced the 65 px
    // volume and 40 px delta sub-bands with one bar per row taking the whole 105, so
    // `VOL_W` and `DELTA_W` are gone and this number now has exactly one consumer.
  });

  it('leaves the plot exactly the width the chrome does not take', () => {
    for (const W of [600, 900, 1099, 1100, 1101, 1384, 1600, 2560]) {
      for (const hasProfile of [true, false]) {
        const b = bands(W, hasProfile);
        expect(b.plotW).toBe(W - b.chrome);
        // The bands tile the chrome with no gap and no overlap, right up to the canvas edge.
        expect(b.profileX0).toBe(b.plotW);
        expect(b.axisX0).toBe(b.profileX1);
        expect(b.restX0).toBe(b.axisX1);
        expect(b.labelX0).toBe(b.restX1);
        expect(W - b.labelX0).toBe(110);
      }
    }
  });
});
