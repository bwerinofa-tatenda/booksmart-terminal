/**
 * D17's re-derive trigger: when the newest column stops fitting the texture.
 *
 * `base_tick = mid_tick - 512` is recomputed every column, so the band a
 * column covers walks with price. The texture is deliberately double a
 * column's height, and the whole of that extra height is walking room: a
 * column sitting at offset 0 fills the bottom half of the texture, one at
 * offset `DRIFT_BUDGET` fills the top half, and anywhere between the two it
 * is placed whole by `mapColumnIntoScratch`. Outside that band part of the
 * column would be clipped, so the texture is rebuilt from the CPU ring and
 * re-centred on the column that left.
 *
 * The comparison is strict at both ends because both ends are positions the
 * column still renders perfectly from, and a rebuild is 19.7 MB.
 */

/** Rows in the ring texture. D426 fixed this at double `COLUMN_ROWS`. */
export const TEX_ROWS = 2048;

/** Rows in one column, which is BKH2's `row_count`. D426. */
export const COLUMN_ROWS = 1024;

/** How far the newest `base_tick` may walk from the texture base, in ticks. */
export const DRIFT_BUDGET = TEX_ROWS - COLUMN_ROWS;

/** Whether `baseTick` has left the band the texture can hold whole. */
export function needsReDerive(baseTick: number, viewportBaseTick: number): boolean {
  const offset = baseTick - viewportBaseTick;
  return offset < 0 || offset > DRIFT_BUDGET;
}

/**
 * The texture base a rebuild adopts, centred so the walk starts again with
 * equal room in both directions.
 *
 * @param newestBase the arriving column's base tick, whose band is held whole.
 * @param unionLo lowest base tick the ring holds a drawable book for.
 * @param unionHi one past the highest row the ring holds a drawable book for.
 */
export function viewportBaseFor(
  newestBase: number,
  unionLo = newestBase,
  unionHi = newestBase + COLUMN_ROWS,
): number {
  return Math.min(newestBase, Math.max(unionLo, unionHi)) - DRIFT_BUDGET / 2;
}
