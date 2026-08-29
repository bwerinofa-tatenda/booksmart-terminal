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
  /** Milliseconds per grid column. Defaults to the live period. */
  periodMs?: number;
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

export interface RingExtent {
  oldestDrawable: number;
  /** `null` before the first column, when nothing is drawable at all. */
  newest: number | null;
  capacity: number;
  /** Milliseconds per grid column. Defaults to the live period. */
  periodMs?: number;
}

/**
 * The view to render, with a `null` window meaning everything held, flush left.
 *
 * That default is the behaviour the engine had before this module existed, and
 * it has to survive: `/dev/heatmap` sets no window and the headless gate drives
 * the dev route.
 */
export function viewForRing(
  window: { fromMs: number; toMs: number } | null,
  ring: RingExtent,
): TimeWindowView {
  const { oldestDrawable, newest, capacity, periodMs } = ring;
  if (newest === null) {
    return {
      windowColumns: 0,
      firstOffset: 0,
      firstAbsIdx: oldestDrawable,
      firstSlot: oldestDrawable % capacity,
      count: 0,
    };
  }
  if (window === null) {
    const count = newest - oldestDrawable + 1;
    return {
      windowColumns: count,
      firstOffset: 0,
      firstAbsIdx: oldestDrawable,
      firstSlot: oldestDrawable % capacity,
      count,
    };
  }
  return resolveTimeWindow({ ...window, oldestDrawable, newest, capacity, periodMs });
}

/** Resolve `[fromMs, toMs)` against what the ring holds. */
export function resolveTimeWindow(query: TimeWindowQuery): TimeWindowView {
  const { fromMs, toMs, oldestDrawable, newest, capacity, periodMs = COLUMN_PERIOD_MS } = query;

  // Both edges resolved against the grid rather than the duration divided by it.
  // A window whose edges are not on the grid spans one more bucket than its own
  // length: 60 s to 180 s at 64 s touches three, and the duration selects two.
  const windowFirst = absIdxOf(fromMs, periodMs);
  const windowLast = Math.ceil(toMs / periodMs) - 1;
  const windowColumns = Math.max(0, windowLast - windowFirst + 1);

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
    // A plain `%`: both inputs to the max above are epoch-derived, so the index
    // is never negative and JS sign-of-the-dividend cannot bite here.
    firstSlot: firstAbsIdx % capacity,
    count,
  };
}
