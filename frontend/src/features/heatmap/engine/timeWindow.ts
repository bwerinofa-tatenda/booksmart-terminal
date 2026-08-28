/**
 * Where a wall-clock window lands in the ring, so the heatmap's x is the chart's x.
 *
 * The shader cannot do this itself. The plan names the uniforms `uFromMs` and
 * `uToMs`, and neither can exist: an epoch millisecond is about 1.8e12 and a
 * GLSL `highp float` holds integers exactly only to 2^24. That is the same wall
 * `HeatmapEngine`'s own shader comment cites for passing a slot rather than an
 * absolute index. So the window is resolved here and four small integers cross
 * into the shader instead.
 *
 * The field that matters is `firstOffset`. A chart showing hours asks for a
 * window far wider than the ring's two minutes, and the answer is not to
 * stretch what is held across the pane: it is to draw those columns at the
 * position the window puts them, which is hard against the right edge, and
 * leave the rest unseeded.
 */

import { COLUMN_PERIOD_MS, absIdxOf } from './ring';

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

/** JS `%` keeps the sign of the dividend, and a negative texture column reads nothing. */
function slotOf(absIdx: number, capacity: number): number {
  return ((absIdx % capacity) + capacity) % capacity;
}

/** Resolve `[fromMs, toMs)` against what the ring holds. */
export function resolveTimeWindow(query: TimeWindowQuery): TimeWindowView {
  const { fromMs, toMs, oldestDrawable, newest, capacity } = query;

  const windowColumns = Math.max(0, Math.ceil((toMs - fromMs) / COLUMN_PERIOD_MS));
  const windowFirst = absIdxOf(fromMs);

  // Both ranges are closed and ascending, so the intersection is one run. An
  // empty or inverted window makes `windowLast` fall below `windowFirst`, which
  // this arithmetic already answers with a count of zero.
  const firstAbsIdx = Math.max(windowFirst, oldestDrawable);
  const lastAbsIdx = Math.min(windowFirst + windowColumns - 1, newest);
  const count = Math.max(0, lastAbsIdx - firstAbsIdx + 1);

  return {
    windowColumns,
    firstOffset: firstAbsIdx - windowFirst,
    firstAbsIdx,
    firstSlot: slotOf(firstAbsIdx, capacity),
    count,
  };
}
