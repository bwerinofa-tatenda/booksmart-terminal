import { describe, expect, it } from 'vitest';
import {
  axisDateFormatter,
  axisStampFormatter,
  axisStampSample,
  axisTimeFormatter,
  computeYRange,
  isMajorRow,
  LADDER,
  priceRows,
  rowStep,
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

// G2 of `docs/chart-gutter-redesign-plan.md`, section 6. The ruled rule is "hold the row
// height at a legibility floor of about 16 px, then take the finest step from a fixed
// ladder that still fills the available height".
describe('rowStep (GD11: the ladder is filtered for tick legality)', () => {
  // The golden pane: H 820 less the two pads is 776 (`ChartEngine.ts:47-48`). A round 800
  // is used where the arithmetic should be legible instead: at the 16 px floor the
  // threshold is then range/50.
  const PLOT_H = 800;
  const FLOOR = 16;

  it('is the ruled seven on a quarter tick', () => {
    expect(LADDER).toEqual([0.25, 0.5, 1, 2, 5, 10, 25]);
    // threshold = 16 * range / 800 = range / 50, so each range below sits just under the
    // step it must select. ES and NQ reproduce the ruled ladder exactly.
    const table: [number, number][] = [
      [10, 0.25],
      [20, 0.5],
      [40, 1],
      [80, 2],
      [200, 5],
      [400, 10],
      [1000, 25],
    ];
    for (const [range, step] of table) {
      expect(rowStep(range, PLOT_H, 0.25, FLOOR)).toBe(step);
    }
  });

  it('takes a candidate that exactly meets the floor, rather than the next one up', () => {
    // The comparison is inclusive. Exclusive, these two step up one rung and every row is
    // then wider than it needs to be, which costs rows off an axis whose whole point is
    // that it is dense. Both thresholds are exact in floating point: 16*12.5/800 is 0.25,
    // 16*97/776 is 2. The work item expected the floor sweep to catch this and it does
    // not, because a coarser step still clears the floor.
    expect(rowStep(12.5, PLOT_H, 0.25, FLOOR)).toBe(0.25);
    expect(rowStep(97, 776, 0.25, FLOOR)).toBe(2);
  });

  it('keeps 0.5 and drops 0.25 on a tenth tick (the float trap)', () => {
    // 0.5 % 0.1 is 0.09999999999999998, not zero, so a modulo test rejects 0.5 on GC and
    // the ladder collapses to the tick alone. The quotient-with-epsilon test accepts it:
    // 0.5 / 0.1 is 4.999999999999999, about 1e-15 from an integer, while 0.25 / 0.1 is
    // 2.4999999999999996, half a row away, and is correctly rejected.
    // Same threshold of 0.2 for both products; only the ladder differs.
    expect(rowStep(10, PLOT_H, 0.25, FLOOR)).toBe(0.25);
    expect(rowStep(10, PLOT_H, 0.1, FLOOR)).toBe(0.5);
  });

  it('falls back to the tick itself when nothing finer is legal', () => {
    // A very small range: the tick is always in the candidate set, so GC gets 0.10 and
    // never the 0.25 the ruled ladder would have offered.
    expect(rowStep(1, PLOT_H, 0.1, FLOOR)).toBe(0.1);
    expect(rowStep(0.4, PLOT_H, 0.1, FLOOR)).toBe(0.1);
  });

  it('never names a price that cannot trade', () => {
    for (const tick of [0.25, 0.1]) {
      for (let range = 1; range <= 3000; range += 7) {
        const v = rowStep(range, 776, tick, FLOOR);
        expect(Math.abs(v / tick - Math.round(v / tick))).toBeLessThan(1e-6);
      }
    }
  });

  it('never returns a step that puts a row under the legibility floor', () => {
    // Above 1,212.5 points at the golden height the ladder is exhausted and the largest
    // candidate doubles: 25, 50, 100, 200. The sweep runs through that boundary.
    for (let range = 1; range <= 3000; range += 1) {
      const v = rowStep(range, 776, 0.25, FLOOR);
      // The tolerance is float slack on the boundary case where the step IS the
      // threshold, not room for a genuinely short row.
      expect((v * 776) / range).toBeGreaterThanOrEqual(FLOOR - 1e-9);
    }
    expect(rowStep(2000, 776, 0.25, FLOOR)).toBe(50);
    expect(rowStep(4000, 776, 0.25, FLOOR)).toBe(100);
  });

  it('scales with the row floor, not just the range', () => {
    // GD12 grows the floor with the text step: 16 at the default and `s` and below, 17 at
    // `l`, 18.5 at `xl`. At one range the taller row must take the coarser step, or a
    // 12.5 px glyph ends up filling its own row.
    expect(rowStep(240, PLOT_H, 0.25, 16)).toBe(5);
    expect(rowStep(240, PLOT_H, 0.25, 18.5)).toBe(10);
    expect(rowStep(600, PLOT_H, 0.25, 16)).toBe(25);
  });

  // F2 of `docs/chart-gutter-redesign-g1-g4-review.md`. The degenerate-height guard tested
  // `!Number.isFinite(threshold)`, which is true for a zero height and FALSE for every
  // negative one: there the threshold is a finite negative number, the first candidate
  // already clears it, and the FINEST step comes back. That is the exact outcome the guard
  // was written to prevent, on half its own domain.
  //
  // `plotH` is `H - padT - padB`, so any pane height under 44 is negative, including the
  // zero a hidden or freshly mounted pane reports. It reached only `debugState()` until
  // G5 put `priceRows` in the draw loop; now a 20 px pane iterates about 1,600 rows a
  // frame, each one measured and painted.
  it('returns the coarsest step for a pane with no height, and for a NEGATIVE one', () => {
    expect(rowStep(400, 0, 0.25, 16)).toBe(25);
    expect(rowStep(400, -44, 0.25, 16)).toBe(25);
    expect(rowStep(400, 776, 0.25, 16)).toBe(10); // control: a real pane still answers
  });
});

describe('priceRows (rows anchored in absolute price)', () => {
  it('starts at the first legal row inside the range', () => {
    const rows = priceRows(29907.3, 29929.7, 1);
    expect(rows[0]).toBe(29908);
    expect(rows[rows.length - 1]).toBe(29929);
    for (const p of rows) expect(Math.abs(p - Math.round(p))).toBeLessThan(1e-6);
  });

  it('does not slide when the pane is panned', () => {
    // The anchoring guard. If the first row were `lo` itself, every row would move on
    // every frame and the numbers would churn while panning.
    const a = priceRows(29907.3, 29929.7, 1);
    const b = priceRows(29907.6, 29930.0, 1);
    const shared = a.filter((p) => p >= 29907.6 && p <= 29929.7);
    expect(shared.length).toBeGreaterThan(15);
    for (const p of shared) expect(b).toContain(p);
  });

  it('keeps a row that lands exactly on the range edge', () => {
    // Measured, not theorised, and both directions are reachable on GC's 0.1 tick.
    //
    // Bottom edge: 3260.1000000000004 / 0.1 is 32601.000000000004, so a bare `Math.ceil`
    // rounds up to 32602 and drops the row sitting on `lo`. 21,965 of 1.2M random
    // on-ladder prices do this, all of them on the 0.1 tick.
    expect(priceRows(3260.1000000000004, 3261, 0.1)[0]).toBeCloseTo(3260.1, 9);
    // Top edge, the mirror: 2048.1 / 0.1 is 20480.999999999996, so a bare `Math.floor`
    // rounds down to 20480 and drops the row sitting on `hi`. 25,393 cases in the same
    // sweep. Either one flickers the edge row as the pane is panned.
    const rows = priceRows(2047, 2048.1, 0.1);
    expect(rows[rows.length - 1]).toBeCloseTo(2048.1, 9);
  });

  it('returns nothing rather than looping forever on a degenerate step', () => {
    expect(priceRows(100, 200, 0)).toEqual([]);
    expect(priceRows(100, 200, -1)).toEqual([]);
    expect(priceRows(200, 100, 1)).toEqual([]);
  });
});

describe('isMajorRow (GD13: the cadence is in absolute price, not in row index)', () => {
  it('marks every fourth row and lands on the prices the plan names', () => {
    // Plan section 6.7 states the majors at step 1 near 29,911 explicitly.
    expect([29908, 29909, 29910, 29911, 29912].map((p) => isMajorRow(p, 1))).toEqual([
      true, false, false, false, true,
    ]);
  });

  it('does not move when the pane pans, which is the whole point of the decision', () => {
    // The rejected form is the artifact's `i % LABEL_EVERY === 1`, a ROW INDEX. Two
    // ranges that overlap produce row lists offset from each other, so an index-based
    // rule re-labels the shared rows on every pan. Classify the shared rows through
    // both windows and require the same answer.
    const step = 1;
    const lower = priceRows(29906, 29915, step);
    const upper = priceRows(29909, 29918, step);
    expect(lower.filter((v) => isMajorRow(v, step))).toEqual([29908, 29912]);
    expect(upper.filter((v) => isMajorRow(v, step))).toEqual([29912, 29916]);
    // 29912 is a major in both, and it sits at row 6 of one window and row 3 of the
    // other. Those are different residues mod 4, so no rule reading the row index can
    // agree with both lines above at once.
    expect(lower.indexOf(29912) % 4).not.toBe(upper.indexOf(29912) % 4);
  });

  it('holds the cadence on a fractional step', () => {
    // GC's 0.1 tick at step 0.1: 32600 and 32604 are the majors, so 3260.0 and 3260.4.
    expect(isMajorRow(3260, 0.1)).toBe(true);
    expect(isMajorRow(3260.1, 0.1)).toBe(false);
    expect(isMajorRow(3260.4, 0.1)).toBe(true);
  });

  it('rounds the quotient rather than truncating it', () => {
    // 2048.1 / 0.1 is 20480.999999999996 in binary floating point. `Math.floor` reads
    // that as 20480, which is a multiple of 4, and paints a minor row bright; the row
    // is really 20481. This is the same class of error `priceRows` guards with ROW_EPS,
    // and it is reachable on the 0.1 tick in 25,393 of 1.2M sampled prices.
    expect(isMajorRow(2048.1, 0.1)).toBe(false);
    expect(isMajorRow(2048, 0.1)).toBe(true);
  });
});
