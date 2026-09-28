import { describe, expect, it } from 'vitest';
import { composeLevels } from './compose';
import { createOverlayData, type OverlayLiveData, type VpLive } from './data';
import { withOverlayDefaults, type ProductOverlaySettings } from '../../../store/overlaySettings';

/**
 * V6 — the `vpBand` gate. It lives in compose, where every other gear is resolved, and
 * it returns **null** rather than an empty spec when the band is off. That null is
 * load-bearing for a second plan: the gutter redesign's revised GD2 reads
 * `levels.vpBand !== null && W >= PROFILE_MIN_W` to decide the 379 px layout, so an
 * empty-but-present spec would give it a wide gutter with nothing drawn in it.
 */

const VP: VpLive = {
  poc: 2650,
  vah: 2651,
  val: 2649,
  sessionHigh: 2660,
  sessionLow: 2640,
  priorDay: null,
  bins: [
    { price: 2649, volume: 10, delta: -6 },
    { price: 2650, volume: 30, delta: 20 },
  ],
};

function data(over: Partial<OverlayLiveData> = {}): OverlayLiveData {
  return { ...createOverlayData(), vp: VP, vpBinWidth: 1, cobSignalFloor: 20, ...over };
}

function settings(gear: Partial<ProductOverlaySettings['keyLevelsGear']> = {}): ProductOverlaySettings {
  const s = withOverlayDefaults({});
  return { ...s, keyLevelsGear: { ...s.keyLevelsGear, ...gear } };
}

const compose = (d: OverlayLiveData, s: ProductOverlaySettings) =>
  composeLevels({ data: d, settings: s, tickSize: 0.1, lastPrice: 2650, nowSec: 1_800_000_000 });

describe('composeLevels — the vpBand gate (V6)', () => {
  it('builds the spec from the resolved profile and the gear', () => {
    const band = compose(data(), settings()).vpBand;
    expect(band).not.toBeNull();
    expect(band?.bins).toEqual(VP.bins);
    expect(band?.binSize).toBe(1);
    expect(band?.poc).toBe(2650);
    expect(band?.vah).toBe(2651);
    expect(band?.val).toBe(2649);
    expect(band?.tags).toBe(true);
  });

  it('carries the tag toggle through, and treats an absent one as on', () => {
    expect(compose(data(), settings({ vpTags: false })).vpBand).toMatchObject({ tags: false });
    const noField = settings();
    delete (noField.keyLevelsGear as { vpTags?: boolean }).vpTags;
    expect(compose(data(), noField).vpBand).toMatchObject({ tags: true });
  });

  it('returns null — not an empty spec — when the gear is off', () => {
    expect(compose(data(), settings({ vpProfileBand: false })).vpBand).toBeNull();
  });

  it('returns null when the profile carries no bins', () => {
    expect(compose(data({ vp: { ...VP, bins: [] } }), settings()).vpBand).toBeNull();
  });

  it('returns null when the bin width is unknown', () => {
    // Without it a row has no price extent, so there is no height to draw.
    expect(compose(data({ vpBinWidth: null }), settings()).vpBand).toBeNull();
  });

  it('treats an ABSENT band flag as on, matching the store default', () => {
    // The gear field is optional (`overlaySettings.ts`), so compose has to carry the
    // same default the coercer does. Reading absent as OFF passes every other test
    // here, because they all go through `withOverlayDefaults`, which fills the field.
    const gear = { ...withOverlayDefaults({}).keyLevelsGear };
    delete (gear as { vpProfileBand?: boolean }).vpProfileBand;
    const s = { ...withOverlayDefaults({}), keyLevelsGear: gear };
    expect(compose(data(), s).vpBand).not.toBeNull();
  });

  it('returns null when there is no profile at all', () => {
    expect(compose(data({ vp: null }), settings()).vpBand).toBeNull();
  });

  it('reads the caller-resolved profile, not `data.vp`, when one is passed', () => {
    // The non-SESSION lookback arrives as `input.vp` (round-3 FIX 4) and the band has
    // to follow it, or the bars and the POC/VAH/VAL lines describe different windows.
    const client: VpLive = { ...VP, poc: 2649, bins: [{ price: 2649, volume: 5, delta: 1 }] };
    const band = composeLevels({
      data: data(),
      settings: settings(),
      tickSize: 0.1,
      lastPrice: 2650,
      nowSec: 1_800_000_000,
      vp: client,
    }).vpBand;
    expect(band?.poc).toBe(2649);
    expect(band?.bins).toEqual(client.bins);
  });
});

/**
 * A COB block within the dedup epsilon of a key level merges into that level (D9 clause
 * (d), `docs/frontend-v2-sprint-plan.md:530`) and was then skipped from the ruled resting
 * column. D9 was pinned while COB drew its own gutter chip, "RESTING {size}"; G7 moved
 * COB into the column and deleted that chip, and the suppression outlived the surface it
 * was written for. `cob.ts:9` still claims "the size reaches the trader once, from the
 * band", which its own line 34 contradicts for exactly the blocks D9 catches.
 */
describe('composeLevels — a merged COB block still reaches the resting column', () => {
  // 2650.05 is 0.5 tick from the POC, inside the default epsilon of 3; 2655 is 40 ticks
  // from the nearest level and is the control, so a composeCob that had stopped emitting
  // altogether cannot read as a pass here.
  const near = () => data({ cobBlocks: [{ price: 2650.05, size: 640 }, { price: 2655, size: 100 }] });

  it('carries the coincident block into `cob` with its own size', () => {
    expect(compose(near(), settings()).cob).toEqual([
      { px: 2650.05, size: 640 },
      { px: 2655, size: 100 },
    ]);
  });

  it('still annotates the level it sits on, so the merge detection is unchanged', () => {
    const poc = compose(near(), settings()).kl.find((l) => l.d.startsWith('POC'));
    expect(poc?.d).toBe('POC +RESTING');
  });

  it('carries a whole cluster into the column while the level takes ONE suffix', () => {
    // A book cluster is the ordinary shape, not a corner case: all three of these are
    // inside the 3-tick epsilon of the POC. Deduping the SUFFIX must not dedup the bars.
    const cluster = data({
      cobBlocks: [
        { price: 2650.05, size: 640 },
        { price: 2650.15, size: 400 },
        { price: 2649.9, size: 320 },
      ],
    });
    const out = compose(cluster, settings());
    expect(out.cob.map((c) => c.px)).toEqual([2650.05, 2650.15, 2649.9]);
    expect(out.kl.find((l) => l.d.startsWith('POC'))?.d).toBe('POC +RESTING');
  });

  it('draws a block under the frame floor in the column but leaves the level bare (D619)', () => {
    const small = data({ cobBlocks: [{ price: 2650.05, size: 5 }], cobSignalFloor: 20 });
    const out = compose(small, settings());
    expect(out.cob).toEqual([{ px: 2650.05, size: 5 }]);
    expect(out.kl.find((l) => l.d.startsWith('POC'))?.d).toBe('POC');
  });
});
