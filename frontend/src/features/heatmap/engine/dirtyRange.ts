/**
 * Which grid slots an arriving column obliges the texture to rewrite.
 *
 * `uploadRange` already knows how to paint a slot the ring never received: it
 * reads `null` and `columnTreatment` returns a scar. What decides whether it is
 * ever asked is the range, and the range is the arrival's question rather than
 * the walk's. A column arriving 300 ms after the last one means five slots the
 * sampler never delivered, and those five are stale in the texture whatever is
 * in the ring.
 *
 * Leaving them out is not a missing scar, it is a wrong picture. Before the
 * ring has wrapped the skipped slots hold zeros, which the shader draws as
 * ground, so a drop reads as a book with no liquidity in it. After it has
 * wrapped they hold the column from two minutes ago, which the shader draws as
 * liquidity that is not there. `ring.ts` closed exactly this on the CPU side
 * with its generation; the texture has no generation, so the fix has to be that
 * the arrival repaints its own gap.
 *
 * It is a module of its own for the same reason the other four are: the
 * decision is arithmetic and belongs in a suite that needs no GPU, while the
 * engine that calls it can only be exercised behind a real context.
 */

import type { AbsRange } from './uploadRange';

export interface Arrival {
  /** Absolute index of the column that just arrived. */
  arriving: number;
  /** Absolute index of the column before it, `null` on the first of a session. */
  previous: number | null;
  /** Oldest absolute index the ring can still answer for. */
  oldestDrawable: number;
  /** True when the texture is being re-derived against a new viewport base. */
  rebuild: boolean;
}

/** The closed range of absolute indices the arrival makes stale. */
export function dirtyRange(arrival: Arrival): AbsRange {
  const { arriving, previous, oldestDrawable, rebuild } = arrival;
  if (rebuild) {
    return { first: oldestDrawable, last: arriving };
  }

  // Clamped at both ends. Below the oldest drawable slot the walk would rewrite
  // each texture column several times over; above the arriving index the range
  // inverts, and a walk of an inverted range draws nothing at all.
  const afterPrevious = previous === null ? arriving : previous + 1;
  return {
    first: Math.max(oldestDrawable, Math.min(afterPrevious, arriving)),
    last: arriving,
  };
}
