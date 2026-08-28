/**
 * Where a wall-clock window lands in the ring, so the heatmap's x is the chart's x.
 *
 * The body below is DELIBERATELY the behaviour being replaced: it ignores the
 * window and hands back everything the ring holds, flush left, which is what
 * `HeatmapEngine`'s shader does today with `uNewestSlot` and `uVisibleColumns`.
 * It is here so the red arms in `timeWindow.test.ts` fail on the arithmetic
 * rather than on a missing import, which would demonstrate nothing.
 */

export interface TimeWindowQuery {
  /** Inclusive left edge of the chart's visible span, epoch ms. */
  fromMs: number;
  /** Exclusive right edge, epoch ms. */
  toMs: number;
  /** Oldest absolute grid index the ring can still answer for. */
  oldestDrawable: number;
  /** Newest absolute grid index written. */
  newest: number;
  capacity: number;
}

export interface TimeWindowView {
  /** Grid columns the window spans, which is what the shader divides x by. */
  windowColumns: number;
  /** Columns of the window that sit left of the ring's oldest held column. */
  firstOffset: number;
  /** Absolute index of the leftmost DRAWN column. */
  firstAbsIdx: number;
  /** `firstAbsIdx` modulo capacity: the shader's starting texture column. */
  firstSlot: number;
  /** Columns drawn, left to right. Zero when the window misses the ring. */
  count: number;
}

export function resolveTimeWindow(query: TimeWindowQuery): TimeWindowView {
  const { oldestDrawable, newest, capacity } = query;
  const count = newest - oldestDrawable + 1;
  return {
    windowColumns: count,
    firstOffset: 0,
    firstAbsIdx: oldestDrawable,
    firstSlot: ((oldestDrawable % capacity) + capacity) % capacity,
    count,
  };
}
