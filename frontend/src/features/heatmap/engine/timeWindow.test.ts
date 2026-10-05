import { describe, expect, it } from 'vitest';

import { COLUMN_PERIOD_MS, absIdxOf } from './ring';
import { holdsNewest, resolveTimeWindow } from './timeWindow';

/**
 * Step 1.1 of the item 5 mount: the heatmap's x becomes the chart's x.
 *
 * Today the shader pins the newest column to the right edge and walks one slot
 * left per column (`HeatmapEngine.ts`, `uNewestSlot` with `uVisibleColumns`), so
 * it always fills its canvas with whatever it holds however long a span the
 * chart is showing. Behind candles covering hours that paints two minutes of
 * book across the whole pane, and a price level's x lands nowhere near the
 * liquidity that made it.
 *
 * The plan names the replacement `uFromMs` / `uToMs`, and neither can be a
 * uniform: an epoch millisecond is about 1.8e12 and a GLSL `highp float` holds
 * integers exactly only to 2^24, about 1.7e7. That is the same precision wall
 * the current shader's own comment cites for using a slot rather than an
 * absolute index. So the time arithmetic stays on the CPU, here, and what
 * crosses into the shader is four small integers. This module is where the
 * window becomes those four, and the arms below are the whole of the mapping.
 *
 * `BASE_TS` sits where the grid actually is rather than near zero, so an arm
 * cannot pass through a `Math.abs`, an `Int32Array` or a float32 anywhere.
 */

/** Well past 2^24 columns and 2^31 milliseconds, as production is. */
const BASE_TS = 1_800_000_000_000;
const NEWEST = absIdxOf(BASE_TS);

/** Small enough that a wrap is reachable in an arm. */
const CAPACITY = 8;

const held = { oldestDrawable: NEWEST - (CAPACITY - 1), newest: NEWEST, capacity: CAPACITY };

/** `n` grid columns as milliseconds, so an arm reads in columns. */
const cols = (n: number) => n * COLUMN_PERIOD_MS;

describe('resolveTimeWindow', () => {
  it('a window inside the ring draws every column of it, flush left', () => {
    expect(
      resolveTimeWindow({ fromMs: BASE_TS - cols(3), toMs: BASE_TS + cols(1), ...held }),
    ).toEqual({
      windowColumns: 4,
      firstOffset: 0,
      firstAbsIdx: NEWEST - 3,
      firstSlot: (NEWEST - 3) % CAPACITY,
      count: 4,
      hold: 0,
    });
  });

  it('a window wider than the ring holds its columns at the RIGHT, not stretched', () => {
    // The ordinary case rather than an edge one: the chart shows hours and the
    // ring holds two minutes. `firstOffset` is the whole point of the module.
    // Stretching 8 columns over a 21-column window is exactly today's bug.
    const view = resolveTimeWindow({
      fromMs: BASE_TS - cols(20),
      toMs: BASE_TS + cols(1),
      ...held,
    });

    expect(view).toEqual({
      windowColumns: 21,
      firstOffset: 13,
      firstAbsIdx: NEWEST - 7,
      firstSlot: (NEWEST - 7) % CAPACITY,
      count: 8,
      hold: 0,
    });
    // The right edge of the data is the right edge of the window: the newest
    // column occupies the last slot of it and nothing is drawn past that.
    expect(view.firstOffset + view.count).toBe(view.windowColumns - 1 + 1);
  });

  it('the slot is the absolute index modulo capacity, across the wrap', () => {
    // A window whose first column sits on the far side of the seam. The shader
    // walks slots forward from `firstSlot`, so getting this wrong shifts the
    // whole picture by a whole ring rather than failing visibly.
    const oldest = NEWEST - (CAPACITY - 1);
    const view = resolveTimeWindow({
      fromMs: BASE_TS - cols(CAPACITY - 1),
      toMs: BASE_TS + cols(1),
      ...held,
    });

    expect(view.firstAbsIdx).toBe(oldest);
    expect(view.firstSlot).toBe(((oldest % CAPACITY) + CAPACITY) % CAPACITY);
    expect(view.firstSlot).toBeGreaterThanOrEqual(0);
    expect(view.firstSlot).toBeLessThan(CAPACITY);
  });

  it('a window entirely before the ring draws nothing', () => {
    const view = resolveTimeWindow({
      fromMs: BASE_TS - cols(100),
      toMs: BASE_TS - cols(50),
      ...held,
    });
    expect(view.count).toBe(0);
  });

  it('a window entirely after the ring draws nothing', () => {
    // The control for the arm above: a `count` forced to zero by a sign error
    // rather than by the window would pass one of these two and not both.
    const view = resolveTimeWindow({
      fromMs: BASE_TS + cols(50),
      toMs: BASE_TS + cols(100),
      ...held,
    });
    expect(view.count).toBe(0);
  });

  it('a span that is not a whole number of columns keeps the last partial one', () => {
    // Every real viewport is this: a chart's edges are wherever the user left
    // them, not on the 50 ms grid. Rounding the span DOWN drops the rightmost
    // partial column, which is the newest one, so the live edge disappears.
    const view = resolveTimeWindow({
      fromMs: BASE_TS - 175,
      toMs: BASE_TS + 30,
      ...held,
    });

    expect(view.windowColumns).toBe(5);
    expect(view.firstAbsIdx).toBe(NEWEST - 4);
    expect(view.count).toBe(5);
  });

  it('a window off the grid keeps its last partial bucket', () => {
    // The arm above lands its right edge inside the last column by 30 ms of
    // 50, so the duration rounds up to the same answer the grid gives. At a
    // history tier the two come apart: 60 s to 180 s at 64 s touches buckets
    // 0, 1 and 2, and the duration alone selects 2 and drops the newest.
    const view = resolveTimeWindow({
      fromMs: 60_000,
      toMs: 180_000,
      oldestDrawable: 0,
      newest: 2,
      capacity: CAPACITY,
      periodMs: 64_000,
    });

    expect(view.windowColumns).toBe(3);
    expect(view.count).toBe(3);
  });

  it('an inverted or empty window draws nothing rather than inverting the walk', () => {
    // `count` is fed straight to a loop over texture columns, so a negative one
    // is not a blank frame, it is a walk that runs off the end of the ring.
    const empty = resolveTimeWindow({ fromMs: BASE_TS, toMs: BASE_TS, ...held });
    const inverted = resolveTimeWindow({ fromMs: BASE_TS, toMs: BASE_TS - cols(10), ...held });

    expect(empty.count).toBe(0);
    expect(inverted.count).toBe(0);
    // And the SPAN is clamped too, separately from the count. The shader
    // divides x by it and tier selection divides a pixel budget by it, so a
    // negative one is a nonsense column index rather than an empty frame.
    expect(empty.windowColumns).toBe(0);
    expect(inverted.windowColumns).toBe(0);
  });
});

/**
 * D629: a window that runs past the newest column repeats it while it is still live.
 * Column `NEWEST` is the bucket `(NEWEST * 50, NEWEST * 50 + 50]`, so it closes at
 * `NEWEST_CLOSE`, and a hold from any instant up to that one is reached.
 */
describe('resolveTimeWindow - the hold', () => {
  const NEWEST_CLOSE = (NEWEST + 1) * COLUMN_PERIOD_MS;
  /** Four columns up to the newest, then `n` past it. */
  const past = (n: number) => ({ fromMs: BASE_TS - cols(3), toMs: BASE_TS + cols(n + 1), ...held });

  it('repeats the newest column across the window columns that follow it', () => {
    const plain = resolveTimeWindow(past(5));
    const view = resolveTimeWindow({ ...past(5), holdFromMs: BASE_TS });

    expect(view.hold).toBe(5);
    // The hold is extra to what is drawn from the ring, never a change to it.
    expect({ ...view, hold: 0 }).toEqual({ ...plain, hold: 0 });
    expect(view.count).toBe(4);
  });

  it('holds nothing for a window that carries no holdFromMs', () => {
    expect(resolveTimeWindow(past(5)).hold).toBe(0);
  });

  it('holds while the newest column closes at the instant, and not one millisecond after', () => {
    expect(resolveTimeWindow({ ...past(5), holdFromMs: NEWEST_CLOSE }).hold).toBeGreaterThan(0);
    expect(resolveTimeWindow({ ...past(5), holdFromMs: NEWEST_CLOSE + 1 }).hold).toBe(0);
  });

  it('holds nothing when the window ends at or before the newest column', () => {
    expect(resolveTimeWindow({ ...past(0), holdFromMs: BASE_TS }).hold).toBe(0);
    expect(
      resolveTimeWindow({ fromMs: BASE_TS - cols(3), toMs: BASE_TS - cols(1), ...held, holdFromMs: BASE_TS }).hold,
    ).toBe(0);
  });

  it('holds nothing when the window is entirely after the ring', () => {
    const view = resolveTimeWindow({
      fromMs: BASE_TS + cols(50),
      toMs: BASE_TS + cols(100),
      ...held,
      holdFromMs: BASE_TS,
    });
    expect(view.count).toBe(0);
    expect(view.hold).toBe(0);
  });
});

describe('holdsNewest', () => {
  it('is false when no holdFromMs is given', () => {
    expect(holdsNewest(NEWEST, undefined, COLUMN_PERIOD_MS)).toBe(false);
  });
});
