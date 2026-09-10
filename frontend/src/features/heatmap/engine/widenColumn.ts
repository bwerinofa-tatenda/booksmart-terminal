/**
 * W5: re-base a stored column into the client's single band.
 *
 * `row_count` is a BKH2 header field and the producer's width is per product,
 * so the archive holds frames at whatever width each was written at and one
 * history page can carry two. The ring is a flat buffer with one stride, so
 * every column reaching it has to be the same width. Normalising to a fixed
 * maximum rather than to each product's own width is what removes the deploy
 * transition, the product switch and the mixed page as three separate cases.
 */

import type { HeatmapHistoryColumn } from '../column';

/**
 * Pad `column` to `rows`, centred, so no level changes price.
 *
 * The payload moves up by half the difference in ROWS and `base_tick` moves
 * down by the same distance in TICKS, so the two cancel and no level changes
 * price. The quantum comes off this column's own header, which is the one place
 * it cannot be stale: a widening is per column, and DQ4 has already cleared the
 * ring if the arriving quantum differs from what the ring holds. Any equal pair
 * cancels, zero included; half is the one that also leaves the mid centred,
 * which is the band `viewportBaseFor` reads. A column already at or past
 * `rows` is returned as it is: equal is the live path 20 times a second, and
 * wider is a product emitting past what the client can hold, which `ring.write`
 * refuses by name rather than being cropped into silence here.
 *
 * A column with no mid packs the literal `base_tick 0`, so widening moves it to
 * a negative one. Nothing reads it: `carriesAnchor` and `carriesBook` are both
 * false for that frame, and the branch to skip it would be dead code.
 */
export function widenColumn(
  column: HeatmapHistoryColumn,
  rows: number,
): HeatmapHistoryColumn {
  const have = column.dense.length / 2;
  if (have >= rows) {
    return column;
  }

  const offset = Math.floor((rows - have) / 2);
  const dense = new Uint16Array(rows * 2);
  dense.set(column.dense, offset * 2);
  return {
    ...column,
    header: {
      ...column.header,
      base_tick: column.header.base_tick - offset * column.header.price_per_row,
      row_count: rows,
    },
    dense,
  };
}
