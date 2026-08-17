import { describe, expect, it } from 'vitest';
import {
  MAX_BAR,
  MIN_BAR,
  TEXT_W,
  formatRestingSize,
  restingBandLayout,
  visibleMax,
  type RestingBandInput,
} from './restingBand';

/**
 * G6 of `docs/chart-gutter-redesign-plan.md` (`:658-684`), the resting-size band.
 *
 * The band is the ruled 90 px column between the price axis and the label gutter, and
 * the fixture puts it at 900 to 990 so every expected x is a small sum rather than a
 * transcription of `bands()`. Section 3.1's four pieces fill it exactly:
 * 24 text + 4 gap + 58 bar + 4 inset.
 *
 * `px2y` is the same linear fixture the profile band's spec uses: price 2700 at y 0 and
 * 2600 at y 800, so `px2y(p) = (2700 - p) * 8`.
 */

const BAND = { x0: 900, x1: 990 };
const px2y = (price: number) => (2700 - price) * 8;

function input(over: Partial<RestingBandInput> = {}): RestingBandInput {
  return {
    band: BAND,
    cob: [
      { px: 2660, size: 400 },
      { px: 2650, size: 100 },
      { px: 2640, size: 200 },
    ],
    lo: 2600,
    hi: 2700,
    lastPx: 2650,
    px2y,
    ...over,
  };
}

describe('formatRestingSize (G6: a 24px field holds four characters)', () => {
  it('prints the integer below 1000 and one decimal with a k above it', () => {
    expect(formatRestingSize(0)).toBe('0');
    expect(formatRestingSize(7)).toBe('7');
    expect(formatRestingSize(999)).toBe('999');
    expect(formatRestingSize(1000)).toBe('1.0k');
    expect(formatRestingSize(1250)).toBe('1.3k');
  });

  /**
   * The third tier, which the plan's two-tier rule does not have and its own
   * four-character constraint requires; see the module docstring. `99500` is the plan's
   * own last test case, and under its rule it would print `99.5k`, at five.
   */
  it('drops the decimal once the thousands reach double figures', () => {
    expect(formatRestingSize(9949)).toBe('9.9k');
    expect(formatRestingSize(9950)).toBe('10k'); // and NOT 10.0k, which is five
    expect(formatRestingSize(9999)).toBe('10k');
    expect(formatRestingSize(10_000)).toBe('10k');
    expect(formatRestingSize(99_500)).toBe('100k');
  });

  it('never exceeds the four characters the field was sized for', () => {
    // The field is 24px at the default 9.5px monospace, which is four glyphs. The
    // formatter is the only thing keeping the number inside it, so the width is
    // asserted across the range rather than only at the cases named above.
    for (const n of [0, 1, 9, 10, 99, 100, 999, 1000, 9949, 9950, 9999, 10_000, 99_999, 999_499]) {
      expect(formatRestingSize(n).length).toBeLessThanOrEqual(4);
    }
  });
});

describe('visibleMax (the scale is RELATIVE to what is on screen)', () => {
  it('ignores levels outside the candles-fit range', () => {
    const cob = [
      { px: 2650, size: 100 },
      { px: 2900, size: 9_000 }, // above hi
      { px: 2400, size: 8_000 }, // below lo
    ];
    expect(visibleMax(cob, 2600, 2700)).toBe(100);
  });

  it('counts a level sitting exactly on either edge', () => {
    const cob = [
      { px: 2600, size: 40 },
      { px: 2700, size: 70 },
    ];
    expect(visibleMax(cob, 2600, 2700)).toBe(70);
  });

  it('is 0 when nothing is in range, so the caller can tell empty from small', () => {
    expect(visibleMax([{ px: 2900, size: 9_000 }], 2600, 2700)).toBe(0);
    expect(visibleMax([], 2600, 2700)).toBe(0);
  });
});

describe('restingBandLayout', () => {
  it('right-anchors every bar inside the ruled column, the largest at full length', () => {
    const { bars } = restingBandLayout(input());
    expect(bars).toHaveLength(3);
    for (const b of bars) {
      expect(b.x + b.w).toBe(BAND.x1 - 4); // the 4px right inset
      expect(b.x).toBeGreaterThanOrEqual(BAND.x0 + TEXT_W); // never into the text field
    }
    // Relative scale: 400 is the visible maximum, so it gets the whole 58.
    expect(bars[0].w).toBe(MAX_BAR);
    expect(bars[1].w).toBeCloseTo((100 / 400) * MAX_BAR, 9);
    expect(bars[2].w).toBeCloseTo((200 / 400) * MAX_BAR, 9);
  });

  /**
   * The scale is recomputed per frame against what is visible, which is the whole point
   * of GD-G6 and its accepted cost: the same 100 lots is a short bar beside a 400 and a
   * full one on its own. An absolute scale cannot produce both from one input.
   */
  it('rescales when the largest level leaves the range', () => {
    const wide = restingBandLayout(input());
    const narrow = restingBandLayout(input({ lo: 2645, hi: 2655 }));
    expect(wide.bars[1].w).toBeCloseTo((100 / 400) * MAX_BAR, 9);
    expect(narrow.bars).toHaveLength(1); // only the 2650 level is still in range
    expect(narrow.bars[0].w).toBe(MAX_BAR);
  });

  it('never draws a bar shorter than 3px or longer than 58px', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2660, size: 100_000 },
          { px: 2650, size: 1 },
          { px: 2640, size: 0 },
        ],
      }),
    );
    for (const b of bars) {
      expect(b.w).toBeGreaterThanOrEqual(MIN_BAR);
      expect(b.w).toBeLessThanOrEqual(MAX_BAR);
    }
    expect(bars[1].w).toBe(MIN_BAR); // 1 of 100,000 rounds to nothing without the floor
    expect(bars[2].w).toBe(MIN_BAR);
  });

  /**
   * The case above looks like it covers an all-zero book and does not: its fixture also
   * carries a 100,000 level, so `max > 0` and every bar takes the quotient branch. The
   * `max === 0` fallback has its own branch, and since the per-bar anchor landed it
   * decides `textX` as well as `w`, so a wrong fallback moves every number 55px left onto
   * the price-axis boundary rather than merely drawing a wrong-length bar.
   */
  it('falls back to the minimum bar when every visible level carries size 0', () => {
    const { bars } = restingBandLayout(
      input({ cob: [{ px: 2650, size: 0 }, { px: 2640, size: 0 }] }),
    );
    expect(bars).toHaveLength(2);
    for (const b of bars) {
      expect(b.w).toBe(MIN_BAR);
      expect(b.textX).toBe(BAND.x1 - 4 - MIN_BAR - 4);
      expect(b.label).toBe('0');
    }
  });

  it('culls levels outside the range rather than pinning them to an edge', () => {
    const { bars } = restingBandLayout(
      input({ cob: [{ px: 2650, size: 100 }, { px: 2900, size: 100 }] }),
    );
    expect(bars).toHaveLength(1);
    expect(bars[0].y).toBeCloseTo(px2y(2650) - bars[0].h / 2, 9);
  });

  /**
   * `docs/heatmap-architecture-decisions.md:1644-1660`, "Red above the last trade, green
   * below". A level exactly ON the last price is green: the split is `>`, so the boundary
   * belongs to the bid side. The three cases are one test because the middle one is what
   * makes the other two mean anything.
   */
  it('colours above the last price bear and at-or-below it bull', () => {
    const { bars } = restingBandLayout(
      input({
        lastPx: 2650,
        cob: [
          { px: 2660, size: 100 },
          { px: 2650, size: 100 },
          { px: 2640, size: 100 },
        ],
      }),
    );
    expect(bars.map((b) => b.tone)).toEqual(['bear', 'bull', 'bull']);
  });

  /**
   * Section 1 of the plan: "with the size printed immediately to the left of the bar".
   * The anchor is PER BAR: each number right-aligns 4px left of its own bar's left
   * edge, operator-ruled 2026-08-17 over the fixed 24px column this first shipped
   * with, which was the other honest reading of that sentence and is the layout the
   * G14 trace pass reported as the misread.
   */
  it('right-aligns each printed size against its own bar, not against a fixed column', () => {
    const { bars } = restingBandLayout(input());
    for (const b of bars) expect(b.textX).toBe(b.x - 4);
    // The full-length bar's anchor lands exactly where the old column sat, which is
    // the check that the ruled 90 still sums: 24 text + 4 gap + 58 bar + 4 inset.
    // `TEXT_W` is the worst case the geometry reserves, reached only at MAX_BAR.
    expect(bars[0].textX).toBe(BAND.x0 + TEXT_W);
    // A short bar's number tracks ITS OWN edge: 100 of 400 is a 14.5px bar, so its
    // anchor sits 43.5px right of the full-length bar's, where the column would have
    // pinned it at BAND.x0 + TEXT_W regardless.
    expect(bars[1].textX).toBe(BAND.x1 - 4 - (100 / 400) * MAX_BAR - 4);
    expect(bars.map((b) => b.label)).toEqual(['400', '100', '200']);
  });
});
