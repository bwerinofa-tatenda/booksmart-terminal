import { describe, expect, it } from 'vitest';
import type { MinuteBar } from '../engine/types';
import {
  compactMagnitude,
  compactSigned,
  fracIndexToTs,
  relativeRadius,
  roundToTick,
  tsToFracIndex,
  visibleIndexForTs,
} from './format';

const bar = (time: number): MinuteBar => ({
  time,
  open: 1,
  high: 1,
  low: 1,
  close: 1,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

describe('compact formatters', () => {
  it('signs + suffixes magnitudes (mockup +640 / −280)', () => {
    expect(compactSigned(640)).toBe('+640');
    expect(compactSigned(-280)).toBe('−280'); // U+2212
    expect(compactSigned(1500)).toBe('+1.5k');
    expect(compactSigned(-3_400_000)).toBe('−3.4M');
    expect(compactSigned(2_100_000_000)).toBe('+2.1B');
  });
  it('trims trailing .0', () => {
    expect(compactMagnitude(1000)).toBe('1k');
    expect(compactMagnitude(640)).toBe('640');
  });
});

describe('relativeRadius (D10)', () => {
  it('clamp(22·sqrt(v/max), 6, 22)', () => {
    expect(relativeRadius(100, 100)).toBe(22); // full → ceiling
    expect(relativeRadius(25, 100)).toBeCloseTo(11, 5); // 22·0.5
    expect(relativeRadius(1, 1_000_000)).toBe(6); // tiny → floor
    expect(relativeRadius(200, 100)).toBe(22); // over-max clamps to ceiling
  });
  it('degenerate max/volume → floor', () => {
    expect(relativeRadius(50, 0)).toBe(6);
    expect(relativeRadius(0, 100)).toBe(6);
  });
});

describe('visibleIndexForTs', () => {
  const vb = [bar(100), bar(200), bar(300)];
  it('greatest bar with time ≤ ts', () => {
    expect(visibleIndexForTs(vb, 150)).toBe(0);
    expect(visibleIndexForTs(vb, 200)).toBe(1);
    expect(visibleIndexForTs(vb, 250)).toBe(1);
  });
  it('left of first → -1; culls beyond the last visible bar; keeps live-edge marks', () => {
    expect(visibleIndexForTs(vb, 99)).toBe(-1);
    expect(visibleIndexForTs(vb, 300)).toBe(2); // exactly on the last visible bar
    expect(visibleIndexForTs(vb, 350)).toBe(2); // within its window (developing/live bar)
    expect(visibleIndexForTs(vb, 400)).toBe(-1); // start of the next (off-screen) bar → culled
    expect(visibleIndexForTs(vb, 999)).toBe(-1); // scrolled-back off-screen-right → culled
    expect(visibleIndexForTs([], 100)).toBe(-1);
  });
});

/**
 * The drawing anchor map (spec §3, ruling 2C). Its whole reason to exist is that
 * `visibleIndexForTs` SNAPS, which is right for pins and wrong for a freehand mark.
 */
describe('tsToFracIndex', () => {
  const vb = [bar(100), bar(200), bar(300)];

  it('agrees with the snapping map exactly ON a bar', () => {
    expect(tsToFracIndex(vb, 100)).toBe(0);
    expect(tsToFracIndex(vb, 200)).toBe(1);
    expect(tsToFracIndex(vb, 300)).toBe(2);
  });

  it('interpolates BETWEEN bars instead of snapping', () => {
    expect(tsToFracIndex(vb, 150)).toBeCloseTo(0.5, 9);
    expect(tsToFracIndex(vb, 275)).toBeCloseTo(1.75, 9);
    expect(visibleIndexForTs(vb, 275)).toBe(1); // what the snap would have given
  });

  it('extrapolates past the ends — never −1, so a drawing clips instead of vanishing', () => {
    expect(tsToFracIndex(vb, 400)).toBeCloseTo(3, 9); // one nominal bar past the last
    expect(tsToFracIndex(vb, 999)).toBeCloseTo(8.99, 9);
    expect(tsToFracIndex(vb, 50)).toBeCloseTo(-0.5, 9); // left of the first bar
    expect(visibleIndexForTs(vb, 999)).toBe(-1); // the snap map culls both of those
    expect(visibleIndexForTs(vb, 50)).toBe(-1);
  });

  it('interpolates across an uneven gap using the bracketing bars', () => {
    // A session gap: [0, 60] then a jump to 600. The x axis compresses the gap,
    // so a ts inside it belongs proportionally between the two bars either side.
    const gapped = [bar(0), bar(60), bar(600)];
    expect(tsToFracIndex(gapped, 330)).toBeCloseTo(1.5, 9);
  });

  it('degenerates safely: no bars, one bar, and a zero span', () => {
    expect(tsToFracIndex([], 100)).toBe(0);
    expect(tsToFracIndex([bar(100)], 130)).toBe(0); // no spacing known
    expect(tsToFracIndex([bar(100)], 130, 60)).toBeCloseTo(0.5, 9); // tf spacing given
    expect(tsToFracIndex([bar(100), bar(100)], 100)).toBe(1);
  });
});

describe('fracIndexToTs', () => {
  const vb = [bar(100), bar(200), bar(300), bar(400)];

  it('round-trips tsToFracIndex across the window, gaps included', () => {
    // uneven spacing on purpose — a session gap must not break the inverse
    const gapped = [bar(100), bar(200), bar(500), bar(600)];
    for (const ts of [100, 150, 200, 275, 350, 500, 560, 600]) {
      expect(fracIndexToTs(gapped, tsToFracIndex(gapped, ts))).toBeCloseTo(ts, 6);
    }
  });

  it('is the inverse in the other direction too', () => {
    for (const i of [0, 0.5, 1, 2.25, 3]) {
      expect(tsToFracIndex(vb, fracIndexToTs(vb, i))).toBeCloseTo(i, 9);
    }
  });

  it('extrapolates past both ends instead of clamping — a drag off-window is a real move', () => {
    expect(fracIndexToTs(vb, -1)).toBe(0); // one bar before the first
    expect(fracIndexToTs(vb, -2.5)).toBe(-150);
    expect(fracIndexToTs(vb, 5)).toBe(600); // two bars past the last
  });

  it('degenerates safely', () => {
    expect(fracIndexToTs([], 3)).toBe(0);
    expect(fracIndexToTs([bar(100)], 3)).toBe(100); // no spacing known
    expect(fracIndexToTs([bar(100)], 3, 60)).toBe(280); // tf spacing given
  });
});

describe('roundToTick', () => {
  it('rounds to the tick grid; tickSize ≤ 0 is a no-op', () => {
    expect(roundToTick(2650.07, 0.1)).toBeCloseTo(2650.1, 6);
    expect(roundToTick(2650.07, 0)).toBe(2650.07);
  });
});
