import { describe, expect, it } from 'vitest';
import {
  MAX_BAR,
  MIN_BAR,
  TEXT_W,
  drawRestingBand,
  formatRestingSize,
  mergeRestingLevels,
  restingBandLayout,
  visibleMax,
  type RestingBandInput,
} from './restingBand';
import { bands } from './bands';
import { defaultOverlayFlags, type BandEntry, type CobLevel, type DrawContext } from './types';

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
    // GC's tick, with the bin off by default so every case written before the zoom bins
    // reads exactly as it did: `binTicks` 1 is the identity on both the list and the
    // geometry, which is the resilience half of this file.
    tickSize: 0.1,
    binTicks: 1,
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

/**
 * The zoom bins (§3.5 of `tasks/heatmap-zoom-bins-2026-09-04.md`, D500). At GC's max
 * zoom-out a tick is about a third of a CSS pixel, so every level within ten pixels
 * stacked on its neighbours and the column read as one smear. Levels sharing a bin now
 * become one bar with the summed size, drawn at the bin CENTRE so two bins cannot
 * overlap whatever their weighted prices are.
 *
 * GC's tick is 0.1, so a price is a tick index times ten throughout: 2650.0 is tick
 * 26500 and 2650.1 is 26501.
 */
describe('mergeRestingLevels', () => {
  const TICK = 0.1;

  it('is the identity at binTicks 1, objects included', () => {
    const cob: CobLevel[] = [
      { px: 2650, size: 100 },
      { px: 2650.1, size: 300 },
    ];
    const merged = mergeRestingLevels(cob, TICK, 1);
    expect(merged).toEqual(cob);
    // Identity and not merely equality: `src` is what the hover card reads, and at
    // binTicks 1 it must still be the level the feed sent.
    expect(merged[0]).toBe(cob[0]);
    expect(merged[1]).toBe(cob[1]);
  });

  it('sums the sizes of levels that share a bin and weights the price by size', () => {
    // Ticks 26500 and 26501, both inside bin 6625, which covers 26500 to 26503.
    const merged = mergeRestingLevels(
      [
        { px: 2650, size: 100 },
        { px: 2650.1, size: 300 },
      ],
      TICK,
      4,
    );
    expect(merged).toHaveLength(1);
    expect(merged[0].size).toBe(400);
    // Size-weighted, so the price leans to the 300 lots: (2650*100 + 2650.1*300) / 400.
    expect(merged[0].px).toBeCloseTo(2650.075, 9);
  });

  /**
   * Bins are cut on the ABSOLUTE tick index (D500 call 3), so which levels merge does not
   * depend on which level happened to arrive first. Ticks 26499 and 26500 are one tick
   * apart and land either side of bin 6625's floor, so they stay two bars; a merge that
   * anchored on the first level in the list would fold them into one.
   */
  it('cuts the bins on the absolute tick, not on the first level in the list', () => {
    const merged = mergeRestingLevels(
      [
        { px: 2649.9, size: 100 },
        { px: 2650, size: 300 },
      ],
      TICK,
      4,
    );
    expect(merged.map((l) => l.size)).toEqual([100, 300]);
  });

  /**
   * `2651.2 / 0.1` is `26511.999999999996` in IEEE 754, so an unrounded index floors into
   * bin 6627 while the level is really on tick 26512, in bin 6628 with its neighbour. 332
   * prices in the 2600 to 2700 gold band divide short like this, so the rounding is
   * load-bearing rather than tidiness.
   */
  it('rounds the tick index, so a price that divides just short still bins with its neighbour', () => {
    const merged = mergeRestingLevels(
      [
        { px: 2651.2, size: 100 },
        { px: 2651.3, size: 300 },
      ],
      TICK,
      4,
    );
    expect(merged).toHaveLength(1);
    expect(merged[0].size).toBe(400);
    expect(merged[0].px).toBeCloseTo(2651.275, 9);
  });

  it('keeps the feed order of the bins, so the printed sizes do not reshuffle', () => {
    const merged = mergeRestingLevels(
      [
        { px: 2650.5, size: 40 },
        { px: 2650, size: 100 },
        { px: 2650.1, size: 300 },
      ],
      TICK,
      4,
    );
    expect(merged.map((l) => l.size)).toEqual([40, 400]);
  });

  /**
   * A bin whose every level carries size 0 has no weight to divide by, and 0/0 is NaN.
   * The price falls back to the bin centre, which is where the bar would have been drawn
   * anyway; a NaN price is culled by the range test and the bar disappears instead.
   */
  it('falls back to the bin centre when a bin carries no size at all', () => {
    const merged = mergeRestingLevels(
      [
        { px: 2650, size: 0 },
        { px: 2650.1, size: 0 },
      ],
      TICK,
      4,
    );
    expect(merged).toHaveLength(1);
    expect(merged[0].size).toBe(0);
    // Bin 6625 covers ticks 26500 to 26503, so its centre is tick 26501.5.
    expect(merged[0].px).toBeCloseTo(2650.15, 9);
  });

  /**
   * `DrawContext.tickSize` is `0` until the HELLO facts land, and its own docstring says
   * an overlay that bins in ticks must fall back rather than divide by it. Dividing gives
   * every level the tick index Infinity, so the whole book merges into one bar at NaN.
   */
  it('falls back to no binning when the tick size has not landed yet', () => {
    const cob: CobLevel[] = [
      { px: 2650, size: 100 },
      { px: 2660, size: 300 },
    ];
    expect(mergeRestingLevels(cob, 0, 4)).toEqual(cob);
  });
});

describe('restingBandLayout under a bin', () => {
  const TICK = 0.1;

  it('draws one bar for a merged bin, at the bin centre, carrying the merged level', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2650, size: 100 },
          { px: 2650.1, size: 300 },
        ],
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    expect(bars).toHaveLength(1);
    expect(bars[0].label).toBe('400');
    // The hover card gets the merged level: summed size at the size-weighted price.
    expect(bars[0].src.size).toBe(400);
    expect(bars[0].src.px).toBeCloseTo(2650.075, 9);
    // The BAR sits at the bin centre and not at that weighted price, which is what makes
    // two bins unable to overlap however their levels are distributed inside them.
    expect(bars[0].y).toBeCloseTo(px2y(2650.15) - bars[0].h / 2, 9);
  });

  /**
   * `visibleMax` runs over the MERGED list, so the longest bar is the biggest merged wall
   * rather than the biggest single level. Two 300-lot levels in one bin outweigh a lone
   * 400 beside them; scaling off the unmerged list would give the 400 the full bar and
   * draw the 600-lot wall shorter than it.
   */
  it('scales the bars off the merged sizes, so the biggest wall gets the full bar', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2650, size: 300 },
          { px: 2650.1, size: 300 },
          { px: 2660, size: 400 },
        ],
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    expect(bars).toHaveLength(2);
    expect(bars[0].label).toBe('600');
    expect(bars[0].w).toBe(MAX_BAR);
    expect(bars[1].w).toBeCloseTo((400 / 600) * MAX_BAR, 9);
  });

  /**
   * The cull and the draw read two different prices. A merged bin's `px` is the
   * size-weighted mean, its bar is drawn at the bin CENTRE, and the two are up to half a
   * bin apart, so a bin whose mean sits exactly on `hi` passes the range test and paints
   * above the top of the plot, over the axis.
   */
  it('culls a merged bin whose drawn row is off the top of the plot', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2700, size: 100 },
          { px: 2650, size: 400 },
        ],
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    // Tick 27,000 opens bin 6,750, whose centre is tick 27,001.5 = 2700.15, above `hi`.
    expect(bars.map((b) => b.src.px)).toEqual([2650]);
    expect(bars[0].y).toBeCloseTo(px2y(2650.15) - bars[0].h / 2, 9);
  });

  /**
   * The same split in the other direction, and this one loses a row rather than
   * misplacing it: a bin whose weighted mean falls just below `lo` while its centre is on
   * screen is dropped, so the bottom row of the book goes missing at exactly the zoom
   * where the bins exist.
   *
   * The lost bin carries the largest size here, because the scale has to read the same
   * rows as the cull. `MAX_BAR` is not clamped anywhere: it holds because every drawn bar
   * is measured against a maximum taken over that same set. Admit a bar the maximum was
   * not taken over and the quotient passes 1, which is a bar out of the ruled column.
   */
  it('draws a merged bin whose row is on screen though its weighted mean is not', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2600, size: 400 },
          { px: 2650, size: 100 },
        ],
        lo: 2600.1,
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    // Tick 26,000 opens bin 6,500, whose centre is tick 26,001.5 = 2600.15, inside `lo`.
    expect(bars.map((b) => b.src.px)).toEqual([2600, 2650]);
    expect(bars[0].y).toBeCloseTo(px2y(2600.15) - bars[0].h / 2, 9);
    expect(bars[0].w).toBe(MAX_BAR);
    expect(bars[1].w).toBeCloseTo((100 / 400) * MAX_BAR, 9);
  });

  /**
   * The tone splits on the last trade, and the bar is drawn at the bin centre, so the
   * split has to be read there too. Reading it on the weighted mean puts the colour
   * boundary somewhere other than the row the price line is drawn on, which shows as a
   * green bar sitting above the line or a red one below it.
   *
   * Bin 6,625 covers 2650.0 to 2650.3 with its centre at 2650.15, and both arms straddle
   * `lastPx` inside that one bin. Each carries a second bar well clear of the line, so an
   * arm cannot be satisfied by a tone that is constant.
   */
  it('tones a bin straddling the last trade by the row it is drawn on', () => {
    const below = restingBandLayout(
      input({
        // Mean 2650.025, under the line; centre 2650.15, over it.
        cob: [
          { px: 2650, size: 300 },
          { px: 2650.1, size: 100 },
          { px: 2640, size: 50 },
        ],
        lastPx: 2650.1,
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    expect(below.bars.map((b) => b.tone)).toEqual(['bear', 'bull']);

    const above = restingBandLayout(
      input({
        // Mean 2650.25, over the line; centre 2650.15, under it.
        cob: [
          { px: 2650.1, size: 100 },
          { px: 2650.3, size: 300 },
          { px: 2660, size: 50 },
        ],
        lastPx: 2650.2,
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    expect(above.bars.map((b) => b.tone)).toEqual(['bull', 'bear']);
  });

  /**
   * The layout throws the merge's bin index away and recovers it from the merged price,
   * and that round-trip holds only because it rounds the way the merge did. `2651.2 /
   * 0.1` is `26511.999999999996`, so a floored index opens bin 6,627 while the level is
   * on tick 26,512 in bin 6,628, and the bar lands a whole bin below the size it is
   * drawn for. 100 of the 251 bin floors in the 2600 to 2700 gold band divide short like
   * this, so it is the ordinary case and not a contrived one.
   *
   * The second level is what the scale is taken over, so the arm turns on the row alone.
   */
  it('keeps a bin whose floor price divides just short on its own row', () => {
    const { bars } = restingBandLayout(
      input({
        cob: [
          { px: 2651.2, size: 100 },
          { px: 2650, size: 400 },
        ],
        tickSize: TICK,
        binTicks: 4,
      }),
    );
    expect(bars).toHaveLength(2);
    expect(bars[0].src.px).toBeCloseTo(2651.2, 9);
    // Bin 6,628 covers ticks 26512 to 26515, so its centre is tick 26513.5 = 2651.35.
    expect(bars[0].y).toBeCloseTo(px2y(2651.35) - bars[0].h / 2, 9);
  });

  /**
   * The resilience arm, stated rather than left to the cases above. Every other case in
   * this file runs at `binTicks` 1 through the fixture, so they already pin that the bin
   * changes nothing when it is off; this one pins the part they cannot see, which is that
   * `src` is still the very object the feed sent and not a copy of it.
   */
  it('leaves the layout and the hover mark exactly as they were at binTicks 1', () => {
    const cob: CobLevel[] = [
      { px: 2660, size: 400 },
      { px: 2650, size: 100 },
    ];
    const { bars } = restingBandLayout(input({ cob, binTicks: 1 }));
    expect(bars).toHaveLength(2);
    expect(bars[0].src).toBe(cob[0]);
    expect(bars[1].src).toBe(cob[1]);
    expect(bars[0].y).toBeCloseTo(px2y(2660) - bars[0].h / 2, 9);
  });
});

/**
 * `drawRestingBand` derives the bin from the pane, and that derivation is the whole of
 * what the trader sees change. The two panes below are the measured ends of GC's zoom
 * range (§2 of the plan): about 0.33 CSS px per tick at max zoom-out, ten and up at max
 * zoom-in. `REST_MIN_ROW_PX` is 10 because the band prints a size beside each bar.
 */
describe('drawRestingBand derives the bin from pixels per tick', () => {
  const B = bands(800, false);
  /** GC max zoom-out: 2,300 ticks over a 750 px plot, so 0.3261 px per tick. */
  const wide = (p: number) => ((2830 - p) / 230) * 750;
  /** Max zoom-in: 20 px per tick, where a tick is already legible on its own. Clear of
   *  `REST_MIN_ROW_PX` rather than exactly on it, because a slope of exactly 10 px per
   *  tick makes `ceil(10 / pxPerTick)` read float noise. */
  const tight = (p: number) => (2651 - p) * 200;

  function run(over: {
    cob: CobLevel[];
    lo: number;
    hi: number;
    px2y: (p: number) => number;
    tickSize?: number;
  }): { rects: { x: number; y: number; w: number; h: number }[]; texts: string[]; pushed: BandEntry[] } {
    const rects: { x: number; y: number; w: number; h: number }[] = [];
    const texts: string[] = [];
    const pushed: BandEntry[] = [];
    const ctx = {
      save() {},
      restore() {},
      fillRect(x: number, y: number, w: number, h: number) {
        rects.push({ x, y, w, h });
      },
      fillText(t: string) {
        texts.push(t);
      },
      fillStyle: '',
      font: '',
      textAlign: '',
    } as unknown as CanvasRenderingContext2D;
    // Only the twelve fields `drawRestingBand` destructures are supplied. The rest of
    // `DrawContext` is canvas geometry this pass never reads, and transcribing it would
    // have to be redone every time an unrelated overlay gains a field.
    const dc = {
      ctx,
      bands: B,
      FS: 9.5,
      hi: over.hi,
      lo: over.lo,
      px2y: over.px2y,
      colors: { bull: '#00ff00', bear: '#ff0000', low: '#555555' },
      mix: (hex: string, a: number) => `rgba(${hex},${a})`,
      levels: { kl: [], gex: [], zg: null, cob: over.cob, lqm: [], lts: [] },
      ov: { ...defaultOverlayFlags(), cob: true },
      lastPx: 2650,
      tickSize: over.tickSize ?? 0.1,
      pushBand: (b: BandEntry) => pushed.push(b),
    } as unknown as DrawContext;
    drawRestingBand(dc);
    return { rects, texts, pushed };
  }

  /**
   * Bin 854 covers ticks 26474 to 26504, so the first three levels share it and the
   * fourth starts bin 855. Without the bin these four draw four bars inside 3.3 px of
   * each other, which is the overlap the operator reported.
   */
  it('merges neighbours at max zoom-out and leaves the bars clear of each other', () => {
    const { rects, texts } = run({
      cob: [
        { px: 2650, size: 100 },
        { px: 2650.1, size: 200 },
        { px: 2650.4, size: 300 },
        { px: 2650.5, size: 50 },
      ],
      lo: 2600,
      hi: 2830,
      px2y: wide,
    });
    expect(rects).toHaveLength(2);
    expect(texts).toEqual(['600', '50']);
    // The whole point: two bars can no longer sit on top of each other. The bin is at
    // least 10 px tall by construction and a bar is 5.
    expect(Math.abs(rects[1].y - rects[0].y)).toBeGreaterThanOrEqual(rects[0].h);
  });

  it('leaves every level its own bar at max zoom-in, drawn at its own price', () => {
    const cob: CobLevel[] = [
      { px: 2650, size: 100 },
      { px: 2650.1, size: 200 },
      { px: 2650.4, size: 300 },
    ];
    const { rects, texts, pushed } = run({ cob, lo: 2649, hi: 2651, px2y: tight });
    expect(rects).toHaveLength(3);
    expect(texts).toEqual(['100', '200', '300']);
    // Unbinned geometry, which is today's: the bar is centred on the level's own price.
    expect(rects[0].y).toBeCloseTo(tight(2650) - rects[0].h / 2, 9);
    expect(pushed.map((b) => b.mark)).toEqual(cob);
  });

  it('draws every level unbinned while the tick size has not landed', () => {
    const cob: CobLevel[] = [
      { px: 2650, size: 100 },
      { px: 2650.1, size: 200 },
    ];
    const { rects, texts } = run({ cob, lo: 2600, hi: 2830, px2y: wide, tickSize: 0 });
    expect(rects).toHaveLength(2);
    expect(texts).toEqual(['100', '200']);
    for (const r of rects) expect(Number.isFinite(r.y)).toBe(true);
  });
});
