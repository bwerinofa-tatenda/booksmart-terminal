/**
 * The walk: get a range of 50 ms grid slots into the GPU's two inputs.
 *
 * Everything below this is per-slot. The ring says whether a slot was ever
 * received, `mapColumnIntoScratch` places whatever came back inside the
 * texture's band, and `writeColumn` decides whether it is drawable at all.
 * What this adds is the loop over absolute indices, and the loop is where the
 * grid is either honoured or lost: a slot that was never received has to stay
 * a gap in the row of columns rather than let its neighbour slide into it,
 * because a heatmap with the gaps closed up reads as continuous tape.
 *
 * One call covers both the ordinary case and the rebuild. A new column is a
 * range of one; D17's re-derive is the whole ring against a new viewport base.
 * They are the same walk, so they cannot disagree about placement.
 *
 * The per-column metadata is written here rather than by a module of its own
 * for M5's reason: the texture holds raw sizes, so normalisation is one
 * uniform, and taken from the current column it re-colours the entire visible
 * history each time the p99 moves. Each column therefore carries its own
 * `scale_ref`, and the safest place to write it is the walk that wrote the
 * payload it belongs to.
 */

import { mapColumnIntoScratch } from './mapColumn';
import { TREATMENT_CODE, writeColumn, type ColumnGl, type Treatment } from './renderState';
import type { ColumnRing } from './ring';

/** A closed range of absolute column indices, both ends drawn. */
export interface AbsRange {
  first: number;
  last: number;
}

export interface ColumnStaging {
  /** `texRows * 2` entries, reused per column and cleared by the placement. */
  scratch: Uint16Array;
  /** `capacity * 2` entries: `scale_ref` at even indices, treatment at odd. */
  meta: Uint16Array;
  /** `capacity * texRows * 2` entries, the heap mirror of the book texture (D440). */
  book: Uint16Array;
}

/**
 * Upload every slot in `range`, placed against `viewportBaseTick`.
 *
 * @returns one treatment per slot, in ascending index order.
 */
export function uploadRange(
  gl: ColumnGl,
  ring: ColumnRing,
  range: AbsRange,
  viewportBaseTick: number,
  staging: ColumnStaging,
): Treatment[] {
  const texRows = staging.scratch.length / 2;
  const treatments: Treatment[] = [];

  for (let absIdx = range.first; absIdx <= range.last; absIdx += 1) {
    const slot = ring.read(absIdx);
    const slotIndex = absIdx % ring.capacity;

    if (slot !== null) {
      mapColumnIntoScratch(slot, viewportBaseTick, texRows, staging.scratch);
    }
    const treatment = writeColumn(gl, slotIndex, slot, staging.scratch);

    staging.meta[slotIndex * 2] = slot === null ? 0 : slot.scaleRef;
    staging.meta[slotIndex * 2 + 1] = TREATMENT_CODE[treatment];
    treatments.push(treatment);
  }

  return treatments;
}
