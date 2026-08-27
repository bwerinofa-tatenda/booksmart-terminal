/**
 * D16: placing a column inside the texture is one memcpy, not a gather.
 *
 * A column covers `row_count` ticks starting at its own `base_tick`, and the
 * texture covers `texRows` ticks starting at `viewportBaseTick`. The two bands
 * are contiguous and ascending, so their intersection is a single run and the
 * whole placement is three numbers: where the run starts in the source, where
 * it starts in the destination, and how long it is.
 *
 * The scratch is reused per column, so it is cleared before the run is written.
 * The caller then uploads it whole with one `texSubImage2D`.
 */

/**
 * All placement needs: where the column starts, and its payload.
 *
 * `RingSlot` satisfies this and so does anything else carrying the two, which
 * is the whole of the seam between the ring and the texture. A header is not
 * asked for, because the ring stores its five fields in parallel typed arrays
 * and cannot rebuild one.
 */
export interface PlaceableColumn {
  readonly baseTick: number;
  readonly dense: Uint16Array;
}

/**
 * Write the visible part of `column` into `scratch` and return the row count.
 *
 * @param scratch `texRows * 2` entries, bid at even indices and ask at odd,
 *   matching the layout `decodeBkh2` produces. Cleared here.
 * @returns rows written, 0 when the column and the viewport are disjoint.
 */
export function mapColumnIntoScratch(
  column: PlaceableColumn,
  viewportBaseTick: number,
  texRows: number,
  scratch: Uint16Array,
): number {
  const frameBase = column.baseTick;
  const rowCount = column.dense.length / 2;

  const srcStart = Math.max(0, viewportBaseTick - frameBase);
  const dstStart = Math.max(0, frameBase - viewportBaseTick);
  const count = Math.min(rowCount - srcStart, texRows - dstStart);

  scratch.fill(0);
  if (count <= 0) {
    return 0;
  }
  scratch.set(column.dense.subarray(srcStart * 2, (srcStart + count) * 2), dstStart * 2);
  return count;
}
