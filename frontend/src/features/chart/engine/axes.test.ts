import { describe, expect, it } from 'vitest';
import {
  axisDateFormatter,
  axisStampFormatter,
  axisStampSample,
  axisTimeFormatter,
  computeYRange,
  sessionBandLabel,
} from './axes';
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

describe('axisStampFormatter (MetaTrader stamp, operator 2026-07-28)', () => {
  it('stamps date AND time, in CAT, with a space separator', () => {
    // The exact label from the operator's MetaTrader screenshot.
    const t = new Date(Date.UTC(2026, 6, 17, 2, 40)); // 02:40 UTC -> 04:40 CAT
    expect(axisStampFormatter()(t)).toBe('17 Jul 04:40');
  });

  it('carries the date on EVERY tick, not only the one that crosses midnight', () => {
    // The defect this supersedes: the 2026-07-19 scheme printed the date on the
    // first tick of a new day and bare HH:MM on all the rest, so a label only told
    // you WHEN if you first read its neighbours. Three consecutive same-day ticks
    // must each be self-contained — a formatter that reverted to day-boundary
    // behaviour would return '05:20'/'06:00' for the second and third.
    const stamp = axisStampFormatter();
    const ticks = [
      new Date(Date.UTC(2026, 6, 17, 2, 40)),
      new Date(Date.UTC(2026, 6, 17, 3, 20)),
      new Date(Date.UTC(2026, 6, 17, 4, 0)),
    ];
    expect(ticks.map(stamp)).toEqual(['17 Jul 04:40', '17 Jul 05:20', '17 Jul 06:00']);
  });

  it('axisStampSample() is at least as wide as any stamp the formatter can emit', () => {
    // Load-bearing: the axis measures this string to decide how many labels fit, so
    // a sample shorter than a real stamp under-measures and the labels overlap. The
    // axis font is monospace, hence length is the width proxy. Swept against the
    // production formatter across every month and every day width — a hand-written
    // '30 Sep 00:00' passes a spot check and still fails here, because current CLDR
    // abbreviates September to 'Sept' in en-GB.
    const stamp = axisStampFormatter();
    const sample = axisStampSample();
    for (let m = 0; m < 12; m++) {
      const lastDay = new Date(Date.UTC(2026, m + 1, 0)).getUTCDate();
      for (const day of [1, 9, 28, lastDay]) {
        // 12:00 UTC keeps the CAT (UTC+2) calendar day equal to the UTC one.
        const s = stamp(new Date(Date.UTC(2026, m, day, 12, 0)));
        expect(s.length).toBeLessThanOrEqual(sample.length);
      }
    }
    // ...and not needlessly wide either: the sample IS a stamp the formatter emits.
    expect(sample).toMatch(/^\d{2} [A-Za-z]+ \d{2}:\d{2}$/);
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
