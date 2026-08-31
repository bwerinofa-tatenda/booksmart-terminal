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

/** The shapes the overlays draw. A push names one of these rather than computing a raw
 *  number, so the geometry lives in one place and a NEW shape is a compile error in
 *  `CIRCUMRADIUS` until someone states what its corners do (MH9 C7, D468). */
export type MarkShape =
  | 'disc'
  | 'diamond'
  | 'square'
  | 'triangle'
  | 'flag'
  | 'capsule'
  | 'tablet';

/** Each shape's circumradius as a multiple of the radius it drew at. */
const CIRCUMRADIUS: Record<MarkShape, number> = {
  disc: 1,
  // Vertices at exactly (0, +/-r) and (+/-r, 0), so the drawn disc already covers them.
  diamond: 1,
  // Corner at (r, r).
  square: Math.SQRT2,
  // Base corners at (+/-r, +/-r). The apex is nearer, so the base is what decides.
  triangle: Math.SQRT2,
  // Pole ends at (0, +/-r), pennant tip at (r, r/2), and the tip is the farther of the two.
  flag: Math.sqrt(1.25),
  // The one ASPECT-dependent entry. Every other multiple is shape-intrinsic and holds at
  // any size; this one is 18 x 13 divided by its half-height. It cannot import those two
  // numbers, because `pins.ts` imports THIS file, so the contract arm in `draw.test.ts`
  // is what stops a re-proportioned capsule invalidating it silently.
  // budget: the number is arbitrary without the aspect, and unsafe without the arm.
  capsule: Math.hypot(9, 6.5) / 6.5,
  // The second aspect-dependent entry, 11 x 15 over its half-height, held by the same
  // arm. It is the one mark TALLER than it is wide, so the half-height is the larger of
  // the two half-axes and the corner escapes it by only 1.8px.
  tablet: Math.hypot(5.5, 7.5) / 7.5,
};

/** The radius beyond which a pointer is definitely NOT on this mark, so the slop that
 *  `hitRadius` adds sits OUTSIDE the drawn shape rather than being spent covering it. */
export function circumradius(shape: MarkShape, r: number): number {
  return r * CIRCUMRADIUS[shape];
}

/** The geometry the picker needs: a mark's centre, the radius it drew at, and the
 *  circumradius of its shape where that is a larger number. */
export interface MarkGeom {
  /** mark centre x, CSS px relative to the canvas. */
  x: number;
  /** mark centre y, CSS px relative to the canvas. */
  y: number;
  /** the mark's OWN drawn radius in px, before slop. */
  r: number;
  /** Circumradius of the drawn shape, from `circumradius()` (MH9 C7, D468). EVERY
   *  production push states it, disc and diamond included, so an omission cannot be read
   *  as a shape nobody considered. Optional only because this type is deliberately
   *  generic, and it then defaults to `r`. Separate from `r` because `placeCard` reads
   *  `r` as the DRAWN size and measures the card gap off the flat edge, not the corner. */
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
