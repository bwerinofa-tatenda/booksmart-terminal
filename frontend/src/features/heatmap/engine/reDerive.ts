/**
 * D17's re-derive trigger: when the newest column stops fitting the texture.
 *
 * `base_tick = mid_tick - 512` is recomputed every column, so the band a
 * column covers walks with price. The texture is four times a column's
 * height, and the extra height is walking room: a column at offset 0 fills
 * the bottom quarter, one at offset `DRIFT_BUDGET` fills the top quarter,
 * and anywhere between the two it is placed whole by `mapColumnIntoScratch`.
 * Outside that band part of the column would be clipped, so the texture is
 * rebuilt from the CPU ring and re-centred.
 *
 * The comparison is strict at both ends because both ends are positions the
 * column still renders perfectly from, and a rebuild is 39.3 MB.
 */

/** Rows in the ring texture. D426 set this at double `COLUMN_ROWS`; the fix
 * cycle of 2026-08-30 doubled it again, because the measured union of bands
 * the ring holds over a GC day is 2,568 ticks and 2048 clipped them. */
export const TEX_ROWS = 4096;

/** Rows in one column, which is BKH2's `row_count`. D426. */
export const COLUMN_ROWS = 1024;

/** How far the newest `base_tick` may walk from the texture base, in ticks. */
export const DRIFT_BUDGET = TEX_ROWS - COLUMN_ROWS;

/** Ticks of walking room the newest column keeps at each end of the texture.
 * A quarter of the budget is 768 ticks, which is 76.8 GC points, about half
 * the whole mid travel of the 36 hours the fix cycle measured. */
export const MIN_HEADROOM = DRIFT_BUDGET / 4;

/** Whether `baseTick` has left the band the texture can hold whole. */
export function needsReDerive(baseTick: number, viewportBaseTick: number): boolean {
  const offset = baseTick - viewportBaseTick;
  return offset < 0 || offset > DRIFT_BUDGET;
}

/**
 * The texture base a rebuild adopts: the union of the bands the ring can still
 * draw, centred, then held off both texture edges.
 *
 * The offset is what every guarantee here is about, so all of them are made on
 * it. Inside `[MIN_HEADROOM, DRIFT_BUDGET - MIN_HEADROOM]` the newest column
 * is whole and has room to walk in both directions; outside it the column
 * renders but the next tick rebuilds 39.3 MB. A union wider than what is left
 * loses its far end rather than the live edge.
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
  const centred = unionLo - Math.floor((TEX_ROWS - (unionHi - unionLo)) / 2);
  const offset = Math.min(
    Math.max(newestBase - centred, MIN_HEADROOM),
    DRIFT_BUDGET - MIN_HEADROOM,
  );
  return newestBase - offset;
}
