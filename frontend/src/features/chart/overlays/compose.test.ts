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
  return { ...createOverlayData(), vp: VP, vpBinWidth: 1, ...over };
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
    expect(band?.grey).toBe(false);
    expect(band?.deltaGrey).toBe(false);
  });

  it('carries both greyscale flags through independently', () => {
    expect(compose(data(), settings({ vpGrey: true })).vpBand).toMatchObject({
      grey: true,
      deltaGrey: false,
    });
    expect(compose(data(), settings({ vpDeltaGrey: true })).vpBand).toMatchObject({
      grey: false,
      deltaGrey: true,
    });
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
