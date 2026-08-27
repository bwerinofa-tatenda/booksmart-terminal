/**
 * Hit index for canvas marks (MH1a, D453). Pure geometry: the draw pass pushes one
 * entry per DRAWN mark and this picks at most one of them for a pointer position.
 *
 * Deliberately generic over the payload so the rule can be tested without the wire
 * types. The concrete `MarkHit` and the engine wiring are MH1b.
 *
 * NULL STUB. The behaviour is unimplemented on purpose so the red state is in git
 * history; `hitIndex.test.ts` is committed with it and fails on all eight rules.
 */

/** Slop added to a mark's own drawn radius before hit-testing. */
export const HIT_SLOP_PX = 3;
/** Floor under the slopped radius, so a 2px mark is still catchable. */
export const HIT_MIN_PX = 6;

/** The geometry the picker needs: a mark's centre and its own drawn radius. */
export interface MarkGeom {
  /** mark centre x, CSS px relative to the canvas. */
  x: number;
  /** mark centre y, CSS px relative to the canvas. */
  y: number;
  /** the mark's OWN drawn radius in px, before slop. */
  r: number;
}

export function hitRadius(_r: number): number {
  return 0;
}

export function pickHit<T extends MarkGeom>(_hits: readonly T[], _x: number, _y: number): T | null {
  return null;
}
