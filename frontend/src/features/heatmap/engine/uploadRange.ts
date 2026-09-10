/**
 * The walk: get a range of 50 ms grid slots into the GPU's two inputs.
 *
 * Everything below this is per-slot. The ring says whether a slot was ever
 * received, `columnTreatment` decides whether it carries a book at all, and
 * `mapColumnIntoScratch` places whatever came back inside the texture's band.
 * What this adds is the loop over absolute indices, and the loop is where the
 * grid is either honoured or lost: a slot that was never received has to stay
 * a gap in the row of columns rather than let its neighbour slide into it,
 * because a heatmap with the gaps closed up reads as continuous tape.
 *
 * One call covers both the ordinary case and the rebuild. A new column is a
 * range of one; D17's re-derive is the whole ring against a new viewport base.
 * They are the same walk, so they cannot disagree about placement.
 *
 * D440: the range goes up in ONE `texSubImage2D`, which is why a column is a
 * texture ROW rather than a texture column. Measured on Intel Iris Xe, the
 * same 19.7 MB costs 48.20 ms as 2,400 one-pixel-wide calls and 15.20 ms as
 * one, and staging that one call on the old orientation would have to
 * transpose, at 49.90 ms against 3.70 ms to append. So the texture is turned
 * on its side and `staging.book` is its heap mirror, laid out row-major by
 * slot, which makes both the run and the whole ring a contiguous subarray.
 *
 * The per-column metadata is written here rather than by a module of its own
 * for M5's reason: the texture holds raw sizes, so normalisation is one
 * uniform, and taken from the current column it re-colours the entire visible
 * history each time the p99 moves. Each column therefore carries its own
 * `scale_ref`, and the safest place to write it is the walk that wrote the
 * payload it belongs to.
 */

import { mapColumnIntoScratch } from './mapColumn';
import { TREATMENT_CODE, carriesBook, columnTreatment, type Treatment } from './renderState';
import type { ColumnRing } from './ring';

/** A closed range of absolute column indices, both ends drawn. */
export interface AbsRange {
  first: number;
  last: number;
}

/** The part of WebGL2 the book upload touches. A real context satisfies it. */
export interface ColumnGl {
  readonly TEXTURE_2D: number;
  readonly RG_INTEGER: number;
  readonly UNSIGNED_SHORT: number;
  texSubImage2D(
    target: number,
    level: number,
    xoffset: number,
    yoffset: number,
    width: number,
    height: number,
    format: number,
    type: number,
    pixels: ArrayBufferView | null,
  ): void;
}

export interface ColumnStaging {
  /** `capacity * 2` entries: `scale_ref` at even indices, treatment at odd. */
  meta: Uint16Array;
  /** `capacity * texRows * 2` entries, the heap mirror of the book texture,
   * slot by slot. It outlives the call because a wrapping range uploads the
   * whole of it, including slots this call did not walk (D440). */
  book: Uint16Array;
}

/**
 * Upload every slot in `range`, placed against `viewportBaseTick`.
 *
 * The quantum is passed rather than read per slot because the ring stores no
 * header, and DQ4 makes one value right for every slot in it: a change of
 * quantum clears the ring, so what is held is always at the caller's.
 *
 * @returns one treatment per slot, in ascending index order.
 */
export function uploadRange(
  gl: ColumnGl,
  ring: ColumnRing,
  range: AbsRange,
  viewportBaseTick: number,
  pricePerRow: number,
  staging: ColumnStaging,
): Treatment[] {
  const texRows = staging.book.length / (2 * ring.capacity);
  const treatments: Treatment[] = [];
  let anyBook = false;

  for (let absIdx = range.first; absIdx <= range.last; absIdx += 1) {
    const slot = ring.read(absIdx);
    const slotIndex = absIdx % ring.capacity;
    const treatment = columnTreatment(slot);
    const row = staging.book.subarray(slotIndex * texRows * 2, (slotIndex + 1) * texRows * 2);

    // The null test is what narrows the slot; a hole is always a scar, so it
    // never reaches the second half of the condition on its own account.
    if (slot !== null && carriesBook(treatment)) {
      mapColumnIntoScratch(slot, viewportBaseTick, texRows, pricePerRow, row);
      anyBook = true;
    } else {
      // The shader never samples these rows, but the batch uploads them, so
      // clearing keeps the buffer a function of the ring rather than of
      // whatever generation last occupied the slot.
      row.fill(0);
    }

    staging.meta[slotIndex * 2] = slot === null ? 0 : slot.scaleRef;
    staging.meta[slotIndex * 2 + 1] = TREATMENT_CODE[treatment];
    treatments.push(treatment);
  }

  if (anyBook) {
    uploadBook(gl, staging.book, texRows, ring.capacity, range);
  }
  return treatments;
}

/** The single call. Full texture when the run wraps the seam, otherwise the
 * contiguous run of slot rows, which is the same shape the metadata path uses
 * one texel high. */
function uploadBook(
  gl: ColumnGl,
  book: Uint16Array,
  texRows: number,
  capacity: number,
  range: AbsRange,
): void {
  const firstSlot = range.first % capacity;
  const span = Math.min(range.last - range.first + 1, capacity);

  if (firstSlot + span > capacity) {
    gl.texSubImage2D(
      gl.TEXTURE_2D, 0, 0, 0, texRows, capacity, gl.RG_INTEGER, gl.UNSIGNED_SHORT, book,
    );
    return;
  }
  gl.texSubImage2D(
    gl.TEXTURE_2D, 0, 0, firstSlot, texRows, span, gl.RG_INTEGER, gl.UNSIGNED_SHORT,
    book.subarray(firstSlot * texRows * 2, (firstSlot + span) * texRows * 2),
  );
}
