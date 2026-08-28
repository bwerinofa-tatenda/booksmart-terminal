/**
 * Hit index for canvas marks (MH1a, D453). Pure geometry: the draw pass pushes one
 * entry per DRAWN mark and this picks at most one of them for a pointer position.
 *
 * Deliberately generic over the payload so the rule can be tested without the wire
 * types. The concrete `MarkHit` and the engine wiring are MH1b.
 */

/** Slop added to a mark's own drawn radius before hit-testing. */
export const HIT_SLOP_PX = 3;
/** Floor under the slopped radius, so a 2px mark is still catchable. */
export const HIT_MIN_PX = 6;

/** The geometry the picker needs: a mark's centre, the radius it drew at, and the
 *  circumradius of its shape where that is a larger number. */
export interface MarkGeom {
  /** mark centre x, CSS px relative to the canvas. */
  x: number;
  /** mark centre y, CSS px relative to the canvas. */
  y: number;
  /** the mark's OWN drawn radius in px, before slop. */
  r: number;
  /** Circumradius of the drawn shape when it is NOT a disc: a square pushes
   *  `r * Math.SQRT2` (MH9 C7). Defaults to `r`, which is exact for a disc and for
   *  anything inscribed in one. Separate from `r` because `placeCard` reads `r` as the
   *  DRAWN size and measures the card gap off the flat edge, not the corner. */
  hitR?: number;
}

export function hitRadius(r: number): number {
  return Math.max(r + HIT_SLOP_PX, HIT_MIN_PX);
}

/**
 * At most one mark for a pointer position, because the card is singular.
 *
 * Nearest centre wins, but only among marks that actually cover the point: a
 * global nearest-centre search would return a mark the pointer is not over. An
 * exact tie goes to the later entry, which is the one drawn on top.
 */
export function pickHit<T extends MarkGeom>(hits: readonly T[], x: number, y: number): T | null {
  let best: T | null = null;
  let bestDist = Infinity;
  for (const h of hits) {
    const dx = h.x - x;
    const dy = h.y - y;
    const dist = Math.hypot(dx, dy);
    if (dist > hitRadius(h.hitR ?? h.r)) continue;
    // `<=` rather than `<`: on a tie the later entry replaces the earlier one.
    if (dist <= bestDist) {
      best = h;
      bestDist = dist;
    }
  }
  return best;
}
