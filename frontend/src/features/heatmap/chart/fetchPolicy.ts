/**
 * When the mounted heatmap has to ask the server for history again. Panning inside what
 * the ring already holds must not fetch, or every frame of a drag is a request; but the
 * server picks the TIER from the span, so a zoom past a quarter is a different grid and
 * the ring cannot be extended into it.
 */

/** What the ring holds contiguously, as of the last reply plus the live columns since. */
export interface Coverage {
  /** the OLDEST the ring can still address, which walks right as live columns evict. */
  fromMs: number;
  /** the newest column the ring holds, so it is ahead of the reply that seeded it. */
  toMs: number;
  /** the tier the reply came back at, in ms. */
  periodMs: number;
  /** the span REQUESTED at that fetch, which is what the server chose the tier from. */
  spanMs: number;
  /** the budget SENT at that fetch, which is the other half of what it chose from. */
  maxColumns: number;
}

export const REFETCH_SPAN_RATIO = 0.25;

/**
 * How much wider a plot has to get before the coarser grid is worth a request.
 *
 * One-sided by design: a narrower plot is already being served a grid finer
 * than it can draw, so only growth is a reason to ask again.
 */
export const REFETCH_BUDGET_RATIO = 1.5;

export function needsRefetch(
  cov: Coverage | null,
  req: { fromMs: number; toMs: number; maxColumns: number },
): boolean {
  if (cov === null) return true;
  if (req.fromMs < cov.fromMs - cov.periodMs) return true;
  if (req.toMs > cov.toMs + cov.periodMs) return true;
  // The budget is the other input the server picks the tier from, and it moves
  // with the plot rather than with the window, so no clause below can see it.
  if (req.maxColumns > REFETCH_BUDGET_RATIO * cov.maxColumns) return true;
  // A zoom changes the span, and the span is what the server picks the tier from, so the
  // ring's grid is wrong however much of the window it still covers.
  return Math.abs(req.toMs - req.fromMs - cov.spanMs) > REFETCH_SPAN_RATIO * cov.spanMs;
}
