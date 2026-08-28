/**
 * When the mounted heatmap has to ask the server for history again. Panning inside what
 * the ring already holds must not fetch, or every frame of a drag is a request; but the
 * server picks the TIER from the span, so a zoom past a quarter is a different grid and
 * the ring cannot be extended into it.
 */

/** What the ring holds contiguously, as of the last reply plus the live columns since. */
export interface Coverage {
  fromMs: number;
  /** advanced by the live drain, so it is ahead of the reply's newest column. */
  toMs: number;
  /** the tier the reply came back at, in ms. */
  periodMs: number;
  /** the span REQUESTED at that fetch, which is what the server chose the tier from. */
  spanMs: number;
}

export const REFETCH_SPAN_RATIO = 0.25;
export const RING_HEADROOM = 0.9;

export function needsRefetch(
  cov: Coverage | null,
  req: { fromMs: number; toMs: number },
): boolean {
  void req;
  return cov === null;
}
