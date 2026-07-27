import { describe, expect, it } from 'vitest';
import { axisDateFormatter, axisTimeFormatter, computeYRange, sessionBandLabel } from './axes';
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

describe('axis display formatters (operator-local CAT, 2026-07-20)', () => {
  it('formats epoch times in Africa/Harare (UTC+2, no DST)', () => {
    const t = new Date(Date.UTC(2026, 6, 16, 22, 0)); // 22:00 UTC -> 00:00 CAT Jul 17
    expect(axisTimeFormatter().format(t)).toBe('00:00');
    expect(axisDateFormatter().format(t)).toBe('17 Jul');
  });
});

describe('sessionBandLabel (operator 2026-07-27)', () => {
  it('abbreviates SYDNEY and leaves the other three sessions alone', () => {
    // SYDNEY is the only 3-hour band, so it is the only label that outgrew its own
    // shading and ran into ASIA's. The rest were not reported and are not touched.
    expect(sessionBandLabel('SYDNEY')).toBe('SYD');
    expect(['ASIA', 'LONDON', 'NEW_YORK'].map(sessionBandLabel)).toEqual([
      'ASIA',
      'LONDON',
      'NEW_YORK',
    ]);
  });

  it('passes an unknown session name straight through', () => {
    // The gear gate keys on the WIRE name, so the label map must never invent one —
    // a session the backend adds should render as itself, not vanish.
    expect(sessionBandLabel('TOKYO')).toBe('TOKYO');
  });
});
