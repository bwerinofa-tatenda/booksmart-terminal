import { describe, expect, it } from 'vitest';
import { PROFILE_W, bands } from './bands';
import {
  drawProfileBand,
  profileBandLayout,
  rebinVp,
  type ProfileBandInput,
  type ProfileBandRect,
} from './profileBand';
import { defaultOverlayFlags, type DrawContext } from './types';
import type { VpBin } from '../overlays/data';

/**
 * The band layout as the operator ruled it on 2026-08-17 and 2026-08-18, replacing the
 * 65/40 two-sub-band arrangement of §4.3. Ruling 1: one bar per row, right-anchored,
 * whose full length is the unsigned volume total, with the delta profile drawn
 * COINCIDENT inside it at `|delta|`. Rulings 2 and 8: the volume remainder is grey
 * always, the delta segment takes the chart's own up and down colours, and there is no
 * greyscale option to change either. Spec: `tasks/vp-band-redraw.md` R1 to R4.
 *
 * The fixture pins a linear price to y map so every row extent is exactly 8 px: price
 * 2700 sits at y 0 and 2600 at y 800, so `px2y(p) = (2700 - p) * 8` and one bin
 * (binSize 1) spans 8 px. Bar lengths are compared with `toBeCloseTo` because the shared
 * scale is `0.9 * 105 / maxVolume`, which is not a binary-exact quotient.
 */

const BAND = { x: 800, y: 0, w: 105, h: 800 };
const BAND_RIGHT = BAND.x + BAND.w; // 905
const px2y = (price: number) => (2700 - price) * 8;

/**
 * Three bins, POC at 2650, value area [2650, 2651] so 2649 is outside it.
 *
 * The two deltas are 20 % and 17 % of their own bins, which is deliberate and is where the
 * tape actually sits: per-bin `|buy-sell|/volume` over 21 days of stored snapshots reads a
 * median of 0.047 (ESU6), 0.071 (GCZ6) and 0.048 (NQU6), with p90 at 0.170 / 0.239 / 0.187.
 * They were 60 % and 67 % until `DELTA_SCALE` landed, at which point both saturated against
 * the clamp and every "the grey remainder continues left" assertion in this file went
 * vacuously true. A fixture past the saturation threshold cannot see the tip's length at all.
 */
const BINS: VpBin[] = [
  { price: 2649, volume: 10, delta: -2 },
  { price: 2650, volume: 30, delta: 5 },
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
    // The reserved column is the default here because it is the arm every other case in
    // this file was written against; the in-plot arm is opted into per case.
    inline: false,
    ...over,
  };
}

const volBars = (bars: readonly ProfileBandRect[]) => bars.filter((b) => b.kind === 'vol');
const deltaBars = (bars: readonly ProfileBandRect[]) => bars.filter((b) => b.kind === 'delta');

describe('a withheld value area', () => {
  // The tracker ships price_buckets ungated and withholds only the band below
  // `min_occupied_bins` (`tracker.py:304-306`, `:359-363`), so below the floor the layout
  // owes the trader every bar and none of the three names.
  it('draws every bar, shades none of them, and names nothing', () => {
    const { bars, tags } = profileBandLayout(input({ poc: null, vah: null, val: null }));

    expect(volBars(bars)).toHaveLength(3);
    expect(bars.some((b) => b.strong)).toBe(false);
    expect(tags).toHaveLength(0);
  });
});

describe('profileBandLayout', () => {
  it('draws one volume bar per bin across the whole band, right-anchored', () => {
    const { bars } = profileBandLayout(input());
    const vol = volBars(bars);
    expect(vol).toHaveLength(3);

    // Right-anchored: every bar ENDS at the band's right edge and grows left.
    for (const b of vol) expect(b.x + b.w).toBeCloseTo(BAND_RIGHT, 9);

    // Ruling 1 gives the volume profile the whole 105 px: with the delta drawn inside
    // the bar there is no sub-band to share it with. The scale is 0.9 * 105 / 30.
    const perContract = (0.9 * PROFILE_W) / 30;
    expect(vol[0].w).toBeCloseTo(10 * perContract, 9);
    expect(vol[1].w).toBeCloseTo(30 * perContract, 9);
    expect(vol[2].w).toBeCloseTo(20 * perContract, 9);
    expect(vol[1].w).toBeCloseTo(0.9 * PROFILE_W, 9);

    // The POC row is the study's 0.88 of the row against 0.74 for the rest.
    expect(vol[1].h).toBeCloseTo(8 * 0.88 - 1, 9);
    expect(vol[0].h).toBeCloseTo(8 * 0.74 - 1, 9);
    expect(vol[1].h).toBeGreaterThan(vol[0].h);
  });

  // A7-M1, the axes 2 and 7 review's only major. `docs/gutter-contention.html:1129` is
  // `Math.max(2, Math.round(90 * m.VOL[i] / m.MAXVOL))` and the implementation cites that
  // exact line twice for the 0.9; the floor from the same expression never came across, and
  // it is in neither the six-divergence table nor the deliberately-not-carried paragraph.
  // Without it a bin under about 1.06 % of the profile maximum draws sub-pixel and reads as
  // grey noise rather than as a row, and D268 made that strictly worse by targeting about
  // 80 bars a session against a measured 16.8 (ES), 26.9 (NQ) and 38.4 (GC).
  it('floors the volume bar at the study 2 %, so a thin tail bin still draws', () => {
    // 1 against 30 is 3.3 % of the maximum on the shared scale, which is 3.15 px; 0.2 is
    // 0.67 %, which is 0.63 px and vanishes. Both sit under the floor's own 2.1 px.
    const thin: VpBin[] = [
      { price: 2649, volume: 0.2, delta: -0.1 },
      { price: 2650, volume: 30, delta: 20 },
      { price: 2651, volume: 1, delta: 1 },
    ];
    const { bars } = profileBandLayout(input({ bins: thin }));
    const vol = volBars(bars);
    expect(vol).toHaveLength(3);

    const floor = 0.02 * PROFILE_W; // 2.1 px
    for (const b of vol) expect(b.w).toBeGreaterThanOrEqual(floor);
    // Right-anchored still, so the floor lengthens the bar leftward and moves nothing else.
    for (const b of vol) expect(b.x + b.w).toBeCloseTo(BAND_RIGHT, 9);

    // The POC bar is far above the floor, so the floor must not touch it: a floor that
    // clamped every bar would pass the loop above and destroy the profile's whole point.
    expect(vol[1].w).toBeCloseTo(0.9 * PROFILE_W, 9);

    // The tip is NOT floored. Ruling 1 draws it at `|delta|`, now times `DELTA_SCALE`, and
    // flooring it would make a near-balanced row read as a lean. It stays inside its own bar
    // either way, because the clamp is what puts it there.
    //
    // 0.1 against a maximum of 30 is 0.945 px even at 3x, so the multiplier does NOT rescue a
    // tip this thin, and that is the point: the scale exists to make an ordinary tip legible,
    // not to give the tail a floor by the back door.
    const delta = deltaBars(bars);
    expect(delta[0].w).toBeLessThan(floor);
    expect(delta[0].w).toBeLessThanOrEqual(vol[0].w);
  });

  // A7-X1. The study's row fill is per arm and the implementation applied the gutter-only
  // value on both: `.pbar { height: 66% }` is the base (`:357`) and `.profile.gutter .pbar
  // { height: 74% }` is the override (`:360`), and `profileBand()` gives the overlay variant
  // the classes `rows profile` and never `gutter`. The POC row is NOT arm-scoped: its rule
  // is four classes against the gutter rule's three, so it wins on both arms.
  it('takes the row fill from the arm, and the POC row from neither', () => {
    const reserved = volBars(profileBandLayout(input({ inline: false })).bars);
    const plot = volBars(profileBandLayout(input({ inline: true })).bars);

    // Index 0 is the 2649 bin, an ordinary row; index 1 is the POC at 2650.
    expect(reserved[0].h).toBeCloseTo(8 * 0.74 - 1, 9);
    expect(plot[0].h).toBeCloseTo(8 * 0.66 - 1, 9);
    expect(plot[0].h).toBeLessThan(reserved[0].h);

    expect(reserved[1].h).toBeCloseTo(8 * 0.88 - 1, 9);
    expect(plot[1].h).toBeCloseTo(8 * 0.88 - 1, 9);

    // The arm changes the height and nothing else in the layout: same anchor, same length.
    expect(plot[0].w).toBeCloseTo(reserved[0].w, 9);
    expect(plot[0].x + plot[0].w).toBeCloseTo(BAND_RIGHT, 9);
  });

  it('rows sit at the bin price, spanning one bin, centred in that extent', () => {
    const { bars } = profileBandLayout(input());
    const top = px2y(2650 + 0.5); // 2649.5 -> y 404
    const bottom = px2y(2650 - 0.5); // 2650.5 -> y 396 (y grows downward)
    const extent = Math.abs(bottom - top);
    const poc = volBars(bars)[1];
    expect(extent).toBe(8);
    expect(poc.y).toBeCloseTo(Math.min(top, bottom) + (extent - poc.h) / 2, 9);
  });

  // Ruling 1, and this is the assertion the retired arrangement fails: the two profiles
  // share ONE anchor and one row, so the delta is a tip on the axis end of the volume bar
  // rather than a second bar in a sub-band of its own.
  it('draws the delta coincident inside the volume bar, from the same edge', () => {
    const { bars } = profileBandLayout(input());
    const vol = volBars(bars);
    const delta = deltaBars(bars);
    expect(delta).toHaveLength(2); // the 2651 bin's delta is 0

    for (const d of delta) expect(d.x + d.w).toBeCloseTo(BAND_RIGHT, 9);

    const perContract = (0.9 * PROFILE_W) / 30;
    expect(delta[0].w).toBeCloseTo(2 * perContract * 3, 9); // |-2|, at DELTA_SCALE
    expect(delta[1].w).toBeCloseTo(5 * perContract * 3, 9);

    // And the multiplier itself, stated as the ratio rather than as two more numbers, so
    // dropping `* DELTA_SCALE` fails here and not only on the two magnitudes above. It is
    // exactly three times what the shared volume scale alone would give the same bin.
    expect(delta[0].w / (2 * perContract)).toBeCloseTo(3, 9);
    expect(delta[1].w / (5 * perContract)).toBeCloseTo(3, 9);

    // The tip is shorter than its own bar, so the grey remainder continues left. Both bins
    // are under the one-third threshold where the clamp takes over; the case below owns that.
    expect(delta[0].w).toBeLessThan(vol[0].w);
    expect(delta[1].w).toBeLessThan(vol[1].w);
    // Same row: the delta shares the volume bar's y and height exactly.
    expect({ y: delta[1].y, h: delta[1].h }).toEqual({ y: vol[1].y, h: vol[1].h });
  });

  // The layout half of the same guard. `bars` is consumed in array order, so the order it
  // is built in IS the paint order, and the module says so at its own draw loop. Read off
  // the unfiltered array on purpose: `volBars` and `deltaBars` each preserve order within
  // their kind and throw away the interleaving between them, which is the only thing a
  // swapped push changes.
  it('emits each row volume first, which is the order the draw loop relies on', () => {
    const { bars } = profileBandLayout(input());
    const deltas = bars.filter((b) => b.kind === 'delta');
    expect(deltas.length).toBeGreaterThan(0); // premise: there is an order to check
    for (const d of deltas) {
      const vol = bars.find((b) => b.kind === 'vol' && b.y === d.y);
      if (!vol) throw new Error('a delta tip laid out on a row with no volume bar'); // premise
      expect(bars.indexOf(vol)).toBeLessThan(bars.indexOf(d));
    }
  });

  // There is no zero rule any more, so the sign has nowhere structural to sit and lands in
  // the colour. Ruling 8 then removed the greyscale option, so the colour is never absent.
  // That is NOT the same as never unreadable, and D274 struck the sentence that said it
  // was; see the module docstring for the states where it is present and hard to read.
  //
  // This case used to assert a `sign` field alongside the tone, and D274 deleted both the
  // field and those two assertions. The reason is the finding rather than tidiness:
  // flipping `sign: positive ? 1 : -1` failed the assertion while changing no drawn pixel,
  // because nothing read the field, so it guarded the fixture and not the product. The
  // tone assertion below is the real guard and always was.
  it('carries the delta sign in the segment colour, over a grey volume remainder', () => {
    const { bars } = profileBandLayout(input());

    expect(deltaBars(bars).map((b) => b.tone)).toEqual(['bear', 'bull']);
    // Grey always, with the POC row lifted to the full ink. This was the `vpGrey` branch
    // and it is now the only one.
    expect(volBars(bars).map((b) => b.tone)).toEqual(['mid', 'ink', 'mid']);
  });

  it('marks the value area strong and everything outside it weak', () => {
    const { bars } = profileBandLayout(input());
    // val 2650, vah 2651 -> the 2649 row is outside on BOTH its bars.
    expect(bars.filter((b) => !b.strong).map((b) => b.kind).sort()).toEqual(['delta', 'vol']);
    expect(volBars(bars).map((b) => b.strong)).toEqual([false, true, true]);
    expect(deltaBars(bars).map((b) => b.strong)).toEqual([false, true]);
  });

  // VD3 survives the redraw and survives `DELTA_SCALE` too, because the two are different
  // things and only one of them was ever the decision. VD3 forbids normalising the delta by
  // its OWN maximum, which is what would make a balanced session draw a large lean: under
  // that rule the largest tip in the window fills its bar whatever the session did. A
  // constant multiplier is not that. It preserves every ratio between one row and the next,
  // so the profile still says which rows leaned hardest and by how much relative to each
  // other, and it is set once rather than per window. What it costs is the top of the range,
  // which the case below owns.
  it('scales both profiles by the volume maximum', () => {
    // Two ONE-SIDED bins: |delta| === volume, so each delta segment covers its whole bar
    // and the grey remainder disappears. That is the true reading of a one-sided bin.
    const oneSided: VpBin[] = [
      { price: 2649, volume: 6, delta: 6 },
      { price: 2650, volume: 30, delta: 30 },
    ];
    const { bars } = profileBandLayout(input({ bins: oneSided, poc: 2650, val: 2649, vah: 2650 }));
    const [smallVol, bigVol] = volBars(bars);
    const [smallDelta, bigDelta] = deltaBars(bars);

    expect(smallDelta.w).toBeCloseTo(smallVol.w, 9);
    expect(bigDelta.w).toBeCloseTo(bigVol.w, 9);
    expect(bigVol.w).toBeCloseTo(0.9 * PROFILE_W, 9);
    // Under independent normalisation the small bin would draw at 6/6 of the band.
    expect(smallDelta.w).toBeLessThan(bigDelta.w);
  });

  // The price of `DELTA_SCALE`, asserted rather than left in a comment, because it is the one
  // thing the multiplier gives up: past one-third imbalance the clamp binds and two rows that
  // leaned differently draw the same. The threshold is `1 / DELTA_SCALE` by construction, so
  // this case moves the moment the constant does and says so when it fails.
  //
  // It is measured to be cheap rather than assumed to be: over 21 days of stored snapshots,
  // the share of bins at or past one third is 3.4 % (ESU6), 5.8 % (GCZ6) and 3.7 % (NQU6).
  // A row that far one-sided reading as a full bar is close to the truth anyway.
  it('saturates a tip at its own bar once the row is one-third one-sided', () => {
    const atAndUnder: VpBin[] = [
      { price: 2649, volume: 30, delta: 9 }, // 0.30, under the threshold
      { price: 2650, volume: 30, delta: 10 }, // 0.333..., exactly on it
    ];
    const { bars } = profileBandLayout(
      input({ bins: atAndUnder, poc: 2650, val: 2649, vah: 2650 }),
    );
    const [underVol, atVol] = volBars(bars);
    const [underDelta, atDelta] = deltaBars(bars);

    // On the threshold the tip IS the bar, so the grey remainder is gone.
    expect(atDelta.w).toBeCloseTo(atVol.w, 9);
    // Just under it the tip is still a share: 0.30 * 3 = 0.90 of the bar.
    expect(underDelta.w).toBeLessThan(underVol.w);
    expect(underDelta.w / underVol.w).toBeCloseTo(0.9, 9);
  });

  // The containment is what "drawn coincident inside it" MEANS, so it is asserted rather
  // than assumed. `parseVpBins` takes `volume` from the wire instead of summing the two
  // sides (`vpProfile.ts:110-113`), so a producer that reported a bin's total short of
  // its own sides would otherwise put the tip outside the bar and, at the maximum, past
  // the band's left edge and onto the plot.
  it('clamps a delta that is longer than its own bar to that bar', () => {
    const impossible: VpBin[] = [{ price: 2650, volume: 10, delta: 40 }];
    const { bars } = profileBandLayout(input({ bins: impossible, poc: 2650, val: 2650, vah: 2650 }));
    const [vol] = volBars(bars);
    const [delta] = deltaBars(bars);
    expect(delta.w).toBeCloseTo(vol.w, 9);
    expect(delta.x).toBeGreaterThanOrEqual(BAND.x);
  });

  // VD3's other half, and this is the one the viewport reading gets wrong: the scale is
  // set by the volume maximum in the LOOKBACK window (§4.2), not by the bins that survive
  // the price cull. Reading it off the survivors reflows every bar on a vertical pan.
  it('scales off the whole profile, not off what survived the price cull', () => {
    const uncut = volBars(profileBandLayout(input()).bars);
    const top = uncut[2]; // price 2651, 20 contracts
    const { bars } = profileBandLayout(input({ lo: 2651, hi: 2700 }));
    const cut = volBars(bars);
    expect(cut).toHaveLength(1);
    expect(cut[0].w).toBeCloseTo(top.w, 9);
    expect(cut[0].w).toBeCloseTo((20 * (0.9 * PROFILE_W)) / 30, 9);
    expect(cut[0].w).toBeLessThan(0.9 * PROFILE_W);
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
    // h > band.h: the lower bound is then above the upper one and the bar is placed above
    // the plot, painting over the chart it sits in front of.
    const short = { x: 800, y: 100, w: 105, h: 4 };
    const { bars } = profileBandLayout(input({ band: short }));
    expect(bars.length).toBeGreaterThan(0);
    for (const b of bars) {
      expect(b.h).toBeGreaterThan(0);
      expect(b.y).toBeGreaterThanOrEqual(short.y);
      expect(b.y + b.h).toBeLessThanOrEqual(short.y + short.h);
    }
  });

  it('names VAH, POC and VAL 5 px inside the band left edge', () => {
    const { tags } = profileBandLayout(input());
    expect(tags.map((t) => t.kind).sort()).toEqual(['poc', 'vah', 'val']);
    const poc = tags.find((t) => t.kind === 'poc');
    expect(poc?.text).toBe('POC');
    expect(poc?.y).toBe(px2y(2650));
    // Ruling 3 returns the tags to the study's own `.ptag { left: 5px }`, which §4.3 had
    // moved 45 px in to clear the delta sub-band. With that sub-band gone it is the
    // band's own left edge again.
    for (const t of tags) expect(t.x).toBe(BAND.x + 5);
  });

  it('drops a level tag that is off the visible range', () => {
    // lo 2651 puts POC and VAL (both 2650) below the window; VAH sits exactly ON it and
    // is kept, matching the engine's inclusive `v >= lo && v <= hi` (`levelsOverlay.ts:26`).
    const { tags } = profileBandLayout(input({ lo: 2651, hi: 2700 }));
    expect(tags.map((t) => t.kind)).toEqual(['vah']);
  });

  // Renamed to what it actually reaches. It used to claim the `maxVolume > 0` divide
  // guard, which this fixture returns thirteen lines above: `bins: []` empties `visible`
  // and the function is already gone. That guard is unreachable by construction, for the
  // reason written beside it, and no test can honestly claim it while the volume filter
  // below stands.
  it('returns an empty band when no bin is in the profile at all', () => {
    const { bars, tags } = profileBandLayout(input({ bins: [] }));
    expect(bars).toEqual([]);
    expect(tags).toEqual([]);
  });

  it('never draws a row shorter than a pixel, however thin the bin gets', () => {
    // The floor in `Math.max(1, extent * fill - 1)`, which every other fixture is too tall
    // to reach: it binds below an extent of 2.70 px, and one bin's price span falls under
    // that on a full-session profile at a zoomed-out vertical range, which is exactly when
    // the profile is densest. Without it those rows come out at h <= 0, canvas paints
    // nothing for a non-positive height, and the busiest part of the band silently stops
    // rendering while the sparse rows above and below stay. Same class as the ground
    // mutation: invisible to the suite, plain to a trader.
    const { bars } = profileBandLayout(input({ binSize: 0.25 })); // extent 2 px
    expect(bars.length).toBeGreaterThan(0); // premise: there are rows to measure
    for (const b of bars) expect(b.h).toBeGreaterThanOrEqual(1);
  });

  it('drops a bin that traded nothing, before it can reach the scale', () => {
    // The `b.volume > 0` half of the visible filter. A zero-volume bin would otherwise lay
    // out a zero-width volume rect, and a zero-width delta rect besides if its delta is
    // non-zero, which is why the fixture gives it one.
    const withEmpty = [...BINS, { price: 2648, volume: 0, delta: 5 }];
    const { bars } = profileBandLayout(input({ bins: withEmpty }));
    expect(volBars(bars)).toHaveLength(3);
    expect(deltaBars(bars)).toHaveLength(2);
    expect(bars.map((b) => b.w)).not.toContain(0);
  });
});

/**
 * Zoom-driven re-binning, D500. A house bin is `cluster_ticks * tick_size` wide and the
 * server never widens it, so at a range where one bin is under `MIN_ROW_PX` the profile
 * draws sub-pixel rows and reads as noise. `rebinVp` folds whole groups of house bins
 * together before the layout sees them, and the layout is otherwise untouched.
 */
describe('rebinVp', () => {
  const HOUSE: VpBin[] = [
    { price: 2648, volume: 4, delta: -1 },
    { price: 2649, volume: 10, delta: -2 },
    { price: 2650, volume: 30, delta: 5 },
    { price: 2651, volume: 20, delta: 3 },
  ];

  /**
   * The identity has to be exact, not merely equal. Running the merge path at factor 1
   * rebuilds each price as `g * binSize + off`, and that round trip drifts 3,200 of 10,000
   * gold prices by about 4.5e-13, which is enough to move a bin across a POC containment
   * or a cull edge. So the guard returns the caller's own bins, objects included.
   */
  it('is the identity at factor 1, objects included', () => {
    const out = rebinVp(HOUSE, 1, 1);
    expect(out.bins).toEqual(HOUSE);
    expect(out.binSize).toBe(1);
    expect(out.bins[0]).toBe(HOUSE[0]);
    expect(out.bins[3]).toBe(HOUSE[3]);
  });

  it('is the identity on an empty profile, whatever the factor', () => {
    const out = rebinVp([], 1, 8);
    expect(out.bins).toEqual([]);
    expect(out.binSize).toBe(1);
  });

  it('sums volume and delta over the merged group and widens the bin', () => {
    // House indices 2648..2651 at factor 2 give groups floor(k/2): 1324 holds 2648 and
    // 2649, 1325 holds 2650 and 2651.
    const out = rebinVp(HOUSE, 1, 2);
    expect(out.binSize).toBe(2);
    expect(out.bins.map((b) => b.volume)).toEqual([14, 50]);
    expect(out.bins.map((b) => b.delta)).toEqual([-3, 8]);
  });

  it('prices the merged bin at the group centre, keeping the house grid alignment', () => {
    const out = rebinVp(HOUSE, 1, 2);
    // Group 1324 spans 2648 and 2649, so its centre is 2648.5; group 1325 spans 2650 and
    // 2651. The centre is the GROUP's, not the members' average, so a group holding one
    // bin still sits where the group sits.
    expect(out.bins.map((b) => b.price)).toEqual([2648.5, 2650.5]);
  });

  it('keeps a half-bin grid offset instead of snapping the merged bin to a round price', () => {
    // The server centres bins at k*binSize + off, and off is not always 0. Every merged
    // price has to stay on that same grid or the rows drift off the prices they hold.
    const shifted: VpBin[] = [
      { price: 2648.25, volume: 4, delta: 0 },
      { price: 2648.75, volume: 6, delta: 0 },
      { price: 2649.25, volume: 8, delta: 0 },
      { price: 2649.75, volume: 2, delta: 0 },
    ];
    const out = rebinVp(shifted, 0.5, 2);
    expect(out.binSize).toBe(1);
    // The grid phase here is 0.25, so the merged centres land on the halves. Dropping the
    // offset and cutting on round multiples of the merged width gives 2648.25 with 4,
    // 2649.25 with 14 and 2650.25 with 2: three rows rather than two, and the volume split
    // across the wrong boundary rather than merely shifted down a quarter of a bin.
    expect(out.bins.map((b) => b.price)).toEqual([2648.5, 2649.5]);
    expect(out.bins.map((b) => b.volume)).toEqual([10, 10]);
  });

  /**
   * The grid phase is derived with a floor, and `2600.2 / 0.1` is `26001.999999999996`, so
   * without the epsilon that floor reads one house bin low and `off` comes back a whole
   * `binSize` out. Every index then shifts by one, which re-cuts the groups: two rows
   * become three, each half the merged width below the volume it holds.
   */
  it('keeps the grid phase when the first bin price divides just short', () => {
    const out = rebinVp(
      [
        { price: 2600.2, volume: 4, delta: -1 },
        { price: 2600.3, volume: 10, delta: -2 },
        { price: 2600.4, volume: 30, delta: 5 },
        { price: 2600.5, volume: 20, delta: 3 },
      ],
      0.1,
      2,
    );
    // Without the epsilon: three rows at 2600.15, 2600.35 and 2600.55, carrying 4, 40, 20.
    expect(out.bins).toHaveLength(2);
    expect(out.bins.map((b) => b.volume)).toEqual([14, 50]);
    expect(out.bins.map((b) => b.delta)).toEqual([-3, 8]);
    expect(out.bins[0].price).toBeCloseTo(2600.25, 9);
    expect(out.bins[1].price).toBeCloseTo(2600.45, 9);
  });

  /**
   * The house index divides short as well, and this one is quieter, because the prices stay
   * right and only the volume moves. On a phase of exactly 0, `(2600.2 - off) / 0.1` is
   * `26001.999999999996`; index 26,002 is even so it OPENS group 13,001, but unrounded it
   * floors into 13,000 and takes its 30 lots into the row below.
   *
   * A short division only bites where the true index is a multiple of the factor. 2600.1
   * divides short too and lands in group 13,000 either way, which is why an arm that does
   * not sit on a group boundary cannot see this at all.
   */
  it('rounds the house index, so a bin that divides just short opens its own group', () => {
    const out = rebinVp(
      [
        { price: 2600, volume: 4, delta: -1 },
        { price: 2600.1, volume: 10, delta: -2 },
        { price: 2600.2, volume: 30, delta: 5 },
        { price: 2600.3, volume: 20, delta: 3 },
      ],
      0.1,
      2,
    );
    // Unrounded: the same two prices carrying 44 and 20 instead of 14 and 50.
    expect(out.bins.map((b) => b.price)).toEqual([2600.05, 2600.25]);
    expect(out.bins.map((b) => b.volume)).toEqual([14, 50]);
    expect(out.bins.map((b) => b.delta)).toEqual([-3, 8]);
  });

  /**
   * Bins are cut on the ABSOLUTE house index (D500 call 3). A grouping anchored on the
   * first bin in the list would re-cut every row the moment the session traded a new low,
   * so the profile would reshuffle under the trader between one frame and the next.
   */
  it('anchors the groups on the absolute house index, not on the first bin in the list', () => {
    const withLower = rebinVp([{ price: 2647, volume: 7, delta: 0 }, ...HOUSE], 1, 2);
    // 2647 is index 2647, an ODD index, so it opens group 1323 alone and does not drag
    // 2648 out of group 1324 with it.
    expect(withLower.bins.map((b) => b.price)).toEqual([2646.5, 2648.5, 2650.5]);
    expect(withLower.bins.map((b) => b.volume)).toEqual([7, 14, 50]);
  });

  it('returns the merged bins ascending by price whatever order they arrived in', () => {
    const scrambled = [HOUSE[2], HOUSE[0], HOUSE[3], HOUSE[1]];
    const out = rebinVp(scrambled, 1, 2);
    expect(out.bins.map((b) => b.price)).toEqual([2648.5, 2650.5]);
  });

  it('leaves the caller its own bins, so a re-bin cannot mutate the profile it read', () => {
    const before = HOUSE.map((b) => ({ ...b }));
    rebinVp(HOUSE, 1, 2);
    expect(HOUSE).toEqual(before);
  });
});

/**
 * The POC row is the widest row in the band (0.88 of the extent against 0.74) and the only
 * one drawn in the full ink. `bin.price === poc` finds it while the drawn bin IS a house
 * bin; no merged bin's centre equals a house price, so under a re-bin the equality test
 * silently loses the POC row altogether.
 */
describe('the POC row under a merged bin', () => {
  it('marks the merged bin that CONTAINS the POC, which no equality test would find', () => {
    const { bins, binSize } = rebinVp(
      [
        { price: 2648, volume: 4, delta: 0 },
        { price: 2649, volume: 10, delta: 0 },
        { price: 2650, volume: 30, delta: 0 },
        { price: 2651, volume: 20, delta: 0 },
      ],
      1,
      2,
    );
    // 2648.5 and 2650.5, neither of which equals the POC at 2650.
    expect(bins.map((b) => b.price)).not.toContain(2650);
    const { bars } = profileBandLayout(input({ bins, binSize, poc: 2650, val: 2648, vah: 2651 }));
    const vol = volBars(bars);
    expect(vol.map((b) => b.tone)).toEqual(['mid', 'ink']);
    // The row extent is now 2 * 8 px, so the POC row is 0.88 of 16 and the other 0.74.
    expect(vol[1].h).toBeCloseTo(16 * 0.88 - 1, 9);
    expect(vol[0].h).toBeCloseTo(16 * 0.74 - 1, 9);
  });

  it('still marks exactly one row at the house width, where the POC is a bin price', () => {
    const { bars } = profileBandLayout(input());
    expect(volBars(bars).map((b) => b.tone)).toEqual(['mid', 'ink', 'mid']);
  });

  it('marks no row when the POC is outside every drawn bin', () => {
    // A containment test that forgot the null check, or one written on the wrong width,
    // would flag a neighbour here. 2649 and 2651 are a full bin away from 2650.
    const { bars } = profileBandLayout(input({ poc: 2645 }));
    expect(volBars(bars).map((b) => b.tone)).toEqual(['mid', 'mid', 'mid']);
    const withheld = profileBandLayout(input({ poc: null, vah: null, val: null }));
    expect(volBars(withheld.bars).map((b) => b.tone)).toEqual(['mid', 'mid', 'mid']);
  });
});

/**
 * The factor comes from CSS pixels per HOUSE BIN, measured off `px2y` directly, so the
 * product's tick size never enters and a tick that has not landed yet cannot divide
 * anything. `MIN_ROW_PX` is 4 here rather than the resting band's 10: a profile row
 * carries no text of its own.
 */
describe('drawProfileBand derives the re-bin factor from pixels per house bin', () => {
  const B = bands(1400, true);
  /** GC max zoom-out: 230 points over a 750 px plot, so 3.26 px per point. */
  const wide = (p: number) => ((2830 - p) / 230) * 750;
  /** Max zoom-in: 200 px per point, where a 0.5 house bin is 100 px on its own. */
  const tight = (p: number) => (2651 - p) * 200;

  const HOUSE: VpBin[] = [
    { price: 2650, volume: 10, delta: 0 },
    { price: 2650.5, volume: 12, delta: 0 },
    { price: 2651, volume: 30, delta: 0 },
    { price: 2651.5, volume: 14, delta: 0 },
    { price: 2652, volume: 16, delta: 0 },
    { price: 2652.5, volume: 18, delta: 0 },
  ];

  function run(over: { lo: number; hi: number; px2y: (p: number) => number }): {
    rects: { x: number; y: number; w: number; h: number }[];
  } {
    const rects: { x: number; y: number; w: number; h: number }[] = [];
    const ctx = {
      save() {},
      restore() {},
      fillRect(x: number, y: number, w: number, h: number) {
        rects.push({ x, y, w, h });
      },
      fillText() {},
      measureText: () => ({ width: 20 }),
      fillStyle: '',
      font: '',
      textAlign: '',
    } as unknown as CanvasRenderingContext2D;
    // Only the fields `drawProfileBand` destructures. Transcribing the rest of DrawContext
    // would have to be redone every time an unrelated overlay gains one.
    const dc = {
      ctx,
      H: 800,
      bands: B,
      padT: 0,
      padB: 0,
      hi: over.hi,
      lo: over.lo,
      px2y: over.px2y,
      colors: { bg: '#000', mid: '#888', ink: '#fff', bull: '#0f0', bear: '#f00' },
      mix: (hex: string, a: number) => `rgba(${hex},${a})`,
      levels: {
        kl: [],
        gex: [],
        zg: null,
        cob: [],
        lqm: [],
        lts: [],
        // The POC is a house price that no merged centre equals, which is the case the
        // containment exists for and the one a house-width test loses.
        vpBand: { bins: HOUSE, binSize: 0.5, poc: 2650.5, vah: 2652, val: 2650, tags: false },
      },
      ov: defaultOverlayFlags(),
    } as unknown as DrawContext;
    drawProfileBand(dc);
    // The reserved arm paints the column's ground first, before any bar; every rect after
    // it is a bar.
    return { rects: rects.slice(1) };
  }

  /**
   * At 3.26 px per point a 0.5 house bin is 1.63 px, so ceil(4 / 1.63) is 3 and the six
   * bins fold into three rows on the absolute grid: {5300}, {5301,5302,5303},
   * {5304,5305}. Unbinned they would be six 1.2 px bars inside 10 px of column.
   */
  it('folds house bins into rows of at least MIN_ROW_PX at max zoom-out', () => {
    const { rects } = run({ lo: 2600, hi: 2830, px2y: wide });
    expect(rects).toHaveLength(3);
    const ys = rects.map((r) => r.y).sort((a, b) => a - b);
    const pitch = ys[1] - ys[0];
    expect(pitch).toBeGreaterThanOrEqual(4);
    expect(ys[2] - ys[1]).toBeGreaterThanOrEqual(4);

    // The row has to be drawn at the MERGED width too, not merely placed at the merged
    // centre: a merged row drawn at the house height leaves the band mostly empty and is
    // the same unreadable profile by another route.
    for (const r of rects) expect(r.h).toBeGreaterThan(pitch / 2);

    // And exactly one row is the POC row, which is taller than the rest. On the house
    // width the POC at 2650.5 sits in no drawn bin at all and every row comes out equal.
    const tallest = [...rects].map((r) => r.h).sort((a, b) => b - a);
    expect(tallest[0]).toBeGreaterThan(tallest[1]);
    expect(tallest[1]).toBeCloseTo(tallest[2], 9);
  });

  it('draws every house bin on its own row at max zoom-in', () => {
    const { rects } = run({ lo: 2649, hi: 2653, px2y: tight });
    expect(rects).toHaveLength(6);
  });
});
