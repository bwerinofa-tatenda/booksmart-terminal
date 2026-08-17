import { describe, expect, it } from 'vitest';
import { computeClientVp, deriveBinWidth, parseVpBins } from './vpProfile';
import type { MinuteBar } from '../engine/types';

// Single-sided bars (all volume on the buy side) keep the POC/VA fixtures identical under
// the per-side spread — buy=volume, sell=0 folds to the same distribution as one total.
function bar(low: number, high: number, close: number, volume: number): MinuteBar {
  return { time: 0, open: close, high, low, close, volume, bidVolume: volume, askVolume: 0 };
}

describe('deriveBinWidth', () => {
  it('returns the minimum positive consecutive price delta (grid step)', () => {
    // Only bins with volume are present, so a gap of 8 (skipped empty bins) must NOT be
    // taken as the step — the min delta of 4 is the true bin width.
    const buckets = [{ price: 2650, volume: 1 }, { price: 2654, volume: 1 }, { price: 2662, volume: 1 }];
    expect(deriveBinWidth(buckets)).toBe(4);
  });
  it('returns null for < 2 usable prices or malformed input', () => {
    expect(deriveBinWidth([{ price: 2650, volume: 1 }])).toBeNull();
    expect(deriveBinWidth('nope')).toBeNull();
    expect(deriveBinWidth([{ volume: 1 }, { price: 'x' }])).toBeNull();
  });
});

describe('parseVpBins', () => {
  it('converts the wire two-field shape to a signed delta at the boundary', () => {
    // `{price, volume, buy_volume, sell_volume}` is what `tracker._price_buckets` writes
    // to BOTH the live frame and the stored snapshot, so this one function is the whole
    // of the conversion and nothing downstream has to know the wire shape.
    expect(
      parseVpBins([
        { price: 2650, volume: 10, buy_volume: 7, sell_volume: 3 },
        { price: 2651, volume: 4, buy_volume: 1, sell_volume: 3 },
        { price: 2652, volume: 6, buy_volume: 3, sell_volume: 3 },
      ]),
    ).toEqual([
      { price: 2650, volume: 10, delta: 4 },
      { price: 2651, volume: 4, delta: -2 },
      { price: 2652, volume: 6, delta: 0 },
    ]);
  });

  it('takes `volume` from the producer instead of re-deriving it from the two sides', () => {
    // The tracker's `Side` is binary today, so total and buy+sell agree and a fixture
    // where they agree cannot tell the two implementations apart. `volume` is the field
    // the producer publishes as the total and is what the stored snapshot carries, so it
    // is what the band draws; a bin holding volume with no resolvable aggressor would
    // otherwise be drawn shorter than it is.
    expect(parseVpBins([{ price: 2650, volume: 12, buy_volume: 7, sell_volume: 3 }])).toEqual([
      { price: 2650, volume: 12, delta: 4 },
    ]);
  });

  it('drops a malformed bucket rather than putting NaN on the chart', () => {
    // Mirrors `parseBuckets` (useStructureHistory.ts:89-100): the payload crosses the
    // wire, so a missing or non-numeric field is a real shape. One NaN price or height
    // is enough to break the whole band's layout, and it fails silently at draw time.
    expect(
      parseVpBins([
        { price: 2650, volume: 10, buy_volume: 7, sell_volume: 3 },
        { price: '2651', volume: 4, buy_volume: 1, sell_volume: 3 },
        { price: 2652, volume: 4, buy_volume: 1 },
        { price: 2653, volume: 4, sell_volume: 1 },
        { price: 2654, buy_volume: 1, sell_volume: 3 },
        'not a bucket',
        null,
      ]),
    ).toEqual([{ price: 2650, volume: 10, delta: 4 }]);
  });

  it('is an empty array for anything that is not a list of buckets', () => {
    // `VpLive.bins` is always an array, so no consumer distinguishes absent from empty.
    expect(parseVpBins(undefined)).toEqual([]);
    expect(parseVpBins(null)).toEqual([]);
    expect(parseVpBins('nope')).toEqual([]);
    // A plain object is the case that needs `Array.isArray` specifically. A null check
    // alone passes every other input here (a string iterates to characters, which are
    // not objects, and yields the same empty list), and then throws "is not iterable"
    // inside the live frame handler on a payload that only has to be a serializer bug
    // away. Measured: it is the one mutant this group did not otherwise kill.
    expect(parseVpBins({})).toEqual([]);
    expect(parseVpBins([])).toEqual([]);
  });
});

describe('computeClientVp — mirrors the house POC/value-area math', () => {
  it('known single-bin bars → known POC/VAH/VAL (70% expand-from-POC, ties favour upper)', () => {
    // bin10=100, bin11=50, bin12=30; total=180, target=126. POC=10 (max). Expand to the
    // heavier adjacent side (11 has 50 vs none below) → VAL=10, VAH=11 (150 ≥ 126).
    const vp = computeClientVp([bar(10, 10, 10, 100), bar(11, 11, 11, 50), bar(12, 12, 12, 30)], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.poc).toBe(10);
    expect(vp.val).toBe(10);
    expect(vp.vah).toBe(11);
    expect(vp.sessionHigh).toBe(12);
    expect(vp.sessionLow).toBe(10);
    expect(vp.priorDay).toBeNull();
  });

  it('spreads a wide bar uniformly across its H-L grid bins (POC ties → lowest price)', () => {
    // low=10,high=12,close=11,vol=9,bin=1 → bins [10,11,12] each get 3 → POC ties → 10.
    const vp = computeClientVp([bar(10, 12, 11, 9)], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.poc).toBe(10);
  });

  it('returns null when the window is empty or the bin width is unknown', () => {
    expect(computeClientVp([], 1)).toBeNull();
    expect(computeClientVp([bar(10, 10, 10, 100)], null)).toBeNull();
    expect(computeClientVp([bar(10, 10, 10, 100)], 0)).toBeNull();
  });

  it('spreads each side separately: per-side remainder lands on the close bin (review #6b)', () => {
    // low=10,high=12,close=11,bin=1 → bins [10,11,12]. buy=2 and sell=2 each floor-share to 0
    // and drop their whole remainder (2) on the close bin (11) → bin11=4, bins 10/12 empty.
    // The pre-fix single divmod over total(4) would instead seed 10/11/12 = 1/2/1.
    const b: MinuteBar = { time: 0, open: 11, high: 12, low: 10, close: 11, volume: 4, bidVolume: 2, askVolume: 2 };
    const vp = computeClientVp([b], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.poc).toBe(11);
    expect(vp.val).toBe(11); // the single populated bin
    expect(vp.vah).toBe(11);
  });

  // ── per-bin volume and delta on the client profile (VP/DP sprint V2) ─────────────
  //
  // The POC and value area keep operating on the TOTAL and do not change, so the five
  // cases above stay exactly as written; these three only add what the band needs.

  it('emits one bin per populated grid price with volume = buy + sell and delta = buy - sell', () => {
    // Single bin at 10: buy 6 and sell 3 both floor-share their whole volume to the one
    // bin with no remainder, so the bin holds 9 with a +3 lean.
    //
    // The sides are 6/3 rather than the 6/2 the sprint plan named, and the reason is
    // measured: at 6/2 the true delta of 4 is exactly half the total of 8, so a mutant
    // deriving delta from the bin TOTAL survives this case. At 6/3 the total is 9 and
    // half of it is not 3, so the coincidence is gone and the mutant dies here too.
    const b: MinuteBar = { time: 0, open: 10, high: 10, low: 10, close: 10, volume: 9, bidVolume: 6, askVolume: 3 };
    const vp = computeClientVp([b], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.bins).toEqual([{ price: 10, volume: 9, delta: 3 }]);
  });

  it('keeps the per-side spread: a bin the spread never reaches is ABSENT, not zero (F12c)', () => {
    // The same fixture as the review #6b case above, which is the point: buy=2 and sell=2
    // each floor-share to 0 across bins [10,11,12] and drop their whole remainder on the
    // close bin, so 11 holds 4 and 10/12 were never touched. An implementation that summed
    // the two sides BEFORE spreading would produce three bins of 1, 2, 1 instead.
    //
    // The #6b case above does also catch that mutant, through VAH rather than the POC, so
    // this is not the only guard on it. What this case adds is that it fails on the
    // DISTRIBUTION itself, which is what the band draws, rather than on a derived statistic
    // that can coincide; a producer computing the bins on a different path from the POC and
    // value area would leave #6b green.
    const b: MinuteBar = { time: 0, open: 11, high: 12, low: 10, close: 11, volume: 4, bidVolume: 2, askVolume: 2 };
    const vp = computeClientVp([b], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.bins).toEqual([{ price: 11, volume: 4, delta: 0 }]);
  });

  it('carries delta PER BIN through the spread, not derived from the bar total', () => {
    // bins [10,11,12], close 11. buy=3 floor-shares 1 to each with remainder 0; sell=1
    // floor-shares 0 and drops its whole remainder of 1 on the close bin. So the lean is
    // +1 / 0 / +1, which no bar-level delta of (3-1)=2 spread uniformly can produce.
    const b: MinuteBar = { time: 0, open: 11, high: 12, low: 10, close: 11, volume: 4, bidVolume: 3, askVolume: 1 };
    const vp = computeClientVp([b], 1);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.bins).toEqual([
      { price: 10, volume: 1, delta: 1 },
      { price: 11, volume: 2, delta: 0 },
      { price: 12, volume: 1, delta: 1 },
    ]);
  });

  it('rounds half-bin prices to even (Python banker’s, not JS half-up) (review #6a)', () => {
    // 5 / bin(2) = 2.5 → banker’s rounds to 2 → bin 4 (JS Math.round would give 3 → bin 6).
    const b: MinuteBar = { time: 0, open: 5, high: 5, low: 5, close: 5, volume: 10, bidVolume: 10, askVolume: 0 };
    const vp = computeClientVp([b], 2);
    if (vp === null) throw new Error('expected a profile');
    expect(vp.poc).toBe(4);
  });
});
