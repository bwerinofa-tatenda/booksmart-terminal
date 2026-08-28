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

/**
 * The band under a pointer, or null.
 *
 * Containment first, then nearest to the band's own centre on its thin axis, with a
 * tie going to the later entry because that is the one drawn on top. The long axis
 * takes no slop: it runs for hundreds of px, and a level line that stops at its
 * `toTime` has to stop there or the card claims a stretch it was never measured over.
 */
export function pickBand<T extends BandGeom>(
  bands: readonly T[],
  x: number,
  y: number,
): T | null {
  let best: T | null = null;
  let bestD = Infinity;
  for (const b of bands) {
    const h = b.axis === 'h';
    const sx = h ? 0 : BAND_SLOP_PX;
    const sy = h ? BAND_SLOP_PX : 0;
    if (x < b.x0 - sx || x > b.x1 + sx) continue;
    if (y < b.y0 - sy || y > b.y1 + sy) continue;
    const d = h ? Math.abs(y - (b.y0 + b.y1) / 2) : Math.abs(x - (b.x0 + b.x1) / 2);
    if (d <= bestD) {
      bestD = d;
      best = b;
    }
  }
  return best;
}
