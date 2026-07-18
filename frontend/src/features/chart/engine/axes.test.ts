import { describe, expect, it } from 'vitest';
import { computeYRange } from './axes';
import type { MinuteBar } from './types';

const bar = (high: number, low: number): MinuteBar => ({
  time: 0,
  open: low,
  high,
  low,
  close: high,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

describe('computeYRange (candles-fit)', () => {
  it('computeYRange fits visible candle extremes with a 4% range pad', () => {
    const vb = [bar(110, 90), bar(120, 100), bar(115, 95)];
    // extremes hi=120, lo=90, range=30 → pad = 30·0.04 = 1.2 per side.
    const { hi, lo } = computeYRange(vb);
    expect(hi).toBeCloseTo(121.2, 10);
    expect(lo).toBeCloseTo(88.8, 10);
  });

  it('degenerate ranges: empty slice → unit range, flat slice → ±1', () => {
    expect(computeYRange([])).toEqual({ hi: 1, lo: -1 });
    expect(computeYRange([bar(100, 100), bar(100, 100)])).toEqual({ hi: 101, lo: 99 });
  });
});
