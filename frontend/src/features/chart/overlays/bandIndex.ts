/**
 * Band index for canvas overlays that are LINES rather than point events (MH7a, D453).
 *
 * A second tier, consulted only when `pickHit` misses, because the two shapes cannot
 * share one nearest-centre rule: measured from its midpoint a band loses to every disc
 * by accident, and measured on its thin axis it beats a disc whose centre is plainly
 * the thing being reached for. Discs first, then this, keeps both right.
 *
 * Deliberately generic over the payload, the same way `hitIndex` is. The producers and
 * the engine wiring are MH7b and MH7d.
 *
 * NULL STUB. Unimplemented on purpose so the red state is in git history;
 * `bandIndex.test.ts` is committed with it.
 */

/** Slop added to a band's THIN axis before hit-testing, so a 1px line is catchable. */
export const BAND_SLOP_PX = 3;

/** The geometry the picker needs: a rect, and which way round it is thin. */
export interface BandGeom {
  /** left edge, CSS px relative to the canvas. */
  x0: number;
  /** right edge, CSS px relative to the canvas. */
  x1: number;
  /** top edge, CSS px relative to the canvas. */
  y0: number;
  /** bottom edge, CSS px relative to the canvas. */
  y1: number;
  /** 'h' for a horizontal band (thin in y), 'v' for a vertical one (thin in x). */
  axis: 'h' | 'v';
}

export function pickBand<T extends BandGeom>(
  _bands: readonly T[],
  _x: number,
  _y: number,
): T | null {
  return null;
}
