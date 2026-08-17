import { describe, expect, it } from 'vitest';
import {
  DELTA_HALF_MAX,
  DELTA_W,
  VOL_W,
  profileBandLayout,
  type ProfileBandInput,
  type ProfileBandRect,
} from './profileBand';
import type { VpBin } from '../overlays/data';

/**
 * V5 — the band layout, per §4.3, VD3, VD4 and VD13 of `docs/vp-dp-sprint-plan.md`.
 *
 * The fixture pins a linear price→y map so every row extent is exactly 8 px: price
 * 2700 sits at y 0 and 2600 at y 800, so `px2y(p) = (2700 - p) * 8` and one bin
 * (binSize 1) spans 8 px. Bar lengths are compared with `toBeCloseTo` because the
 * shared scale is `0.9 * 65 / maxVolume`, which is not a binary-exact quotient; the
 * one length asserted exactly is the 18 px clip, which is a `Math.min` against a
 * literal and so is exact by construction.
 */

const BAND = { x: 800, y: 0, w: 105, h: 800 };
const BAND_RIGHT = BAND.x + BAND.w; // 905
const px2y = (price: number) => (2700 - price) * 8;

/** Three bins, POC at 2650, value area [2650, 2651] so 2649 is outside it. */
const BINS: VpBin[] = [
  { price: 2649, volume: 10, delta: -6 },
  { price: 2650, volume: 30, delta: 20 },
  { price: 2651, volume: 20, delta: 0 },
];

function input(over: Partial<ProfileBandInput> = {}): ProfileBandInput {
  return {
    band: BAND,
    bins: BINS,
    binSize: 1,
    poc: 2650,
    vah: 2651,
    val: 2650,
    lo: 2600,
    hi: 2700,
    px2y,
    vpGrey: false,
    vpDeltaGrey: false,
    ...over,
  };
}

const volBars = (bars: readonly ProfileBandRect[]) => bars.filter((b) => b.kind === 'vol');
const deltaBars = (bars: readonly ProfileBandRect[]) => bars.filter((b) => b.kind === 'delta');
/** geometry only — the four numbers, with the colour/classification fields dropped. */
const geom = (bars: readonly ProfileBandRect[]) => bars.map((b) => ({ x: b.x, y: b.y, w: b.w, h: b.h }));

describe('profileBandLayout', () => {
  it('draws one volume bar per bin, right-anchored at the band edge, POC tallest', () => {
    const { bars } = profileBandLayout(input());
    const vol = volBars(bars);
    expect(vol).toHaveLength(3);

    // Right-anchored: every bar ENDS at the band's right edge and grows left.
    for (const b of vol) expect(b.x + b.w).toBeCloseTo(BAND_RIGHT, 9);

    // Shared scale: 0.9 * 65 / 30 px per contract.
    const perContract = (0.9 * VOL_W) / 30;
    expect(vol[0].w).toBeCloseTo(10 * perContract, 9);
    expect(vol[1].w).toBeCloseTo(30 * perContract, 9);
    expect(vol[2].w).toBeCloseTo(20 * perContract, 9);

    // The POC row is the study's 0.88 of the row against 0.74 for the rest.
    expect(vol[1].h).toBeCloseTo(8 * 0.88 - 1, 9);
    expect(vol[0].h).toBeCloseTo(8 * 0.74 - 1, 9);
    expect(vol[1].h).toBeGreaterThan(vol[0].h);
  });

  it('rows sit at the bin price, spanning one bin, centred in that extent', () => {
    const { bars } = profileBandLayout(input());
    const top = px2y(2650 + 0.5); // 2649.5 → y 404
    const bottom = px2y(2650 - 0.5); // 2650.5 → y 396... (y grows downward)
    const extent = Math.abs(bottom - top);
    const poc = volBars(bars)[1];
    expect(extent).toBe(8);
    expect(poc.y).toBeCloseTo(Math.min(top, bottom) + (extent - poc.h) / 2, 9);
  });

  // VD4 / C3. The one test that pins "greyscale is a pure palette swap": the toggle
  // may change the fill and NOTHING else. Mutation (b) of the work item — making the
  // greyscale branch also move the anchor — fails exactly here.
  it('the greyscale toggles change the tone and never the geometry', () => {
    const colour = profileBandLayout(input());
    const deltaGrey = profileBandLayout(input({ vpDeltaGrey: true }));
    const volGrey = profileBandLayout(input({ vpGrey: true }));

    expect(geom(deltaGrey.bars)).toEqual(geom(colour.bars));
    expect(geom(volGrey.bars)).toEqual(geom(colour.bars));
    expect(deltaGrey.zeroRuleX).toBe(colour.zeroRuleX);
    expect(volGrey.zeroRuleX).toBe(colour.zeroRuleX);

    // ...and the tone is what did move (VD13's table).
    expect(deltaBars(colour.bars).map((b) => b.tone)).toEqual(['bear', 'bull']);
    expect(deltaBars(deltaGrey.bars).map((b) => b.tone)).toEqual(['ink', 'ink']);
    expect(volBars(colour.bars).map((b) => b.tone)).toEqual(['acc', 'acc', 'acc']);
    expect(volBars(volGrey.bars).map((b) => b.tone)).toEqual(['mid', 'ink', 'mid']); // POC → ink
  });

  // VD4 again, from the other side: the sign is STRUCTURAL, so it survives any palette.
  it('the delta sign is the growth direction about the zero rule', () => {
    const { bars, zeroRuleX } = profileBandLayout(input());
    expect(zeroRuleX).toBe(BAND_RIGHT - VOL_W - DELTA_W / 2); // 820

    const [neg, pos] = deltaBars(bars);
    expect(neg.sign).toBe(-1);
    expect(neg.x + neg.w).toBeCloseTo(zeroRuleX, 9); // grew LEFT, ends at the rule
    expect(pos.sign).toBe(1);
    expect(pos.x).toBe(zeroRuleX); // grew RIGHT, starts at the rule

    // A zero-delta bin has no bar at all — there is no direction to draw it in.
    expect(deltaBars(bars)).toHaveLength(2);
    // Volume bars are unsigned, so they carry sign 0 rather than a borrowed lean.
    expect(volBars(bars).every((b) => b.sign === 0)).toBe(true);
  });

  it('marks the value area strong and everything outside it weak', () => {
    const { bars } = profileBandLayout(input());
    // val 2650, vah 2651 → the 2649 row is outside on BOTH its bars.
    expect(bars.filter((b) => !b.strong).map((b) => b.kind).sort()).toEqual(['delta', 'vol']);
    expect(volBars(bars).map((b) => b.strong)).toEqual([false, true, true]);
    expect(deltaBars(bars).map((b) => b.strong)).toEqual([false, true]);
  });

  // VD3, and it is the finding the independent-normalisation implementation fails.
  it('scales both profiles by the volume maximum, clipping delta at 18 px', () => {
    // Two ONE-SIDED bins: |delta| === volume, so at one shared scale each delta bar is
    // exactly as long as its own volume bar until it clips. Normalising delta by
    // maxAbsDelta instead draws the small bin at 6/30 of the sub-band (3.6 px) and the
    // equality below fails, which is mutation (a).
    const oneSided: VpBin[] = [
      { price: 2649, volume: 6, delta: 6 },
      { price: 2650, volume: 30, delta: 30 },
    ];
    const { bars } = profileBandLayout(input({ bins: oneSided, poc: 2650, val: 2649, vah: 2650 }));
    const [smallVol, bigVol] = volBars(bars);
    const [smallDelta, bigDelta] = deltaBars(bars);

    expect(smallDelta.w).toBeCloseTo(smallVol.w, 9); // one scale, so one length
    // The literal, not the module's own constant: asserting `DELTA_HALF_MAX` against
    // itself passes for any value the module happens to hold, and 18 is ruled twice
    // (§4.3 and VD3). Nothing here strokes an edge, so an over-long bar is legible only
    // by its length, which is exactly what this pins.
    expect(bigDelta.w).toBe(18);
    expect(DELTA_HALF_MAX).toBe(18);
    expect(bigVol.w).toBeGreaterThan(bigDelta.w);
    expect(bigVol.w).toBeCloseTo(0.9 * VOL_W, 9);
  });

  // VD3 again, and this is the half the viewport reading gets wrong: the scale is set by
  // "the volume profile's maximum in the window", where the window is the LOOKBACK (§4.2).
  // Reading it off the bins that survive the price cull instead reflows every bar on a
  // vertical pan, so a bar's length would mean something different at each scroll position
  // and the POC bar would be full length only while the POC is on screen.
  it('scales off the whole profile, not off what survived the price cull', () => {
    const uncut = volBars(profileBandLayout(input()).bars);
    const top = uncut[2]; // price 2651, 20 contracts
    // Cull the 30-contract maximum out of the visible range. The survivor's length must
    // not change; under the viewport reading it would grow to the full 0.9 × 65.
    const { bars } = profileBandLayout(input({ lo: 2651, hi: 2700 }));
    const cut = volBars(bars);
    expect(cut).toHaveLength(1);
    expect(cut[0].w).toBeCloseTo(top.w, 9);
    expect(cut[0].w).toBeCloseTo((20 * (0.9 * VOL_W)) / 30, 9);
    expect(cut[0].w).toBeLessThan(0.9 * VOL_W);
  });

  it('culls bins outside the visible price range, inclusively at both edges', () => {
    const below = profileBandLayout(input({ lo: 2650, hi: 2700 }));
    expect(volBars(below.bars)).toHaveLength(2); // 2649 is below the window
    expect(volBars(below.bars).map((b) => b.w)).not.toContain(0);

    // Both edges are inclusive, matching `levelsOverlay.ts:26`. A bin sitting exactly ON
    // the top of the visible range is drawn, not dropped.
    const above = profileBandLayout(input({ lo: 2600, hi: 2651 }));
    expect(volBars(above.bars)).toHaveLength(3);
    const under = profileBandLayout(input({ lo: 2600, hi: 2650.5 }));
    expect(volBars(under.bars)).toHaveLength(2); // 2651 is now above it
  });

  it('keeps every bar inside the band when a row is taller than the band itself', () => {
    // Reachable at close zoom on a wide-tick product: one bin's price extent can exceed
    // the pane. The clamp is written as min(max(y, top), bottom - h), which INVERTS when
    // h > band.h -- the lower bound is then above the upper one and the bar is placed
    // above the plot, painting over the chart it sits in front of.
    const short = { x: 800, y: 100, w: 105, h: 4 };
    const { bars } = profileBandLayout(input({ band: short }));
    expect(bars.length).toBeGreaterThan(0);
    for (const b of bars) {
      expect(b.h).toBeGreaterThan(0);
      expect(b.y).toBeGreaterThanOrEqual(short.y);
      expect(b.y + b.h).toBeLessThanOrEqual(short.y + short.h);
    }
  });

  it('names VAH, POC and VAL at the volume sub-band left edge', () => {
    const { tags } = profileBandLayout(input());
    expect(tags.map((t) => t.kind).sort()).toEqual(['poc', 'vah', 'val']);
    const poc = tags.find((t) => t.kind === 'poc');
    expect(poc?.text).toBe('POC');
    expect(poc?.y).toBe(px2y(2650));
    // The study puts the tag 5 px into the band's far end from the bars' anchor
    // (`.ptag { left: 5px }`); §4.3 moves that to the VOLUME sub-band's left edge.
    for (const t of tags) expect(t.x).toBe(BAND_RIGHT - VOL_W + 5);
  });

  it('drops a level tag that is off the visible range', () => {
    // lo 2651 puts POC and VAL (both 2650) below the window; VAH sits exactly ON it and
    // is kept, matching the engine's inclusive `v >= lo && v <= hi` (`levelsOverlay.ts:26`).
    const { tags } = profileBandLayout(input({ lo: 2651, hi: 2700 }));
    expect(tags.map((t) => t.kind)).toEqual(['vah']);
  });

  it('returns an empty band rather than dividing by a zero maximum', () => {
    const { bars, tags, zeroRuleX } = profileBandLayout(input({ bins: [] }));
    expect(bars).toEqual([]);
    expect(tags).toEqual([]);
    expect(zeroRuleX).toBe(820);
  });
});
