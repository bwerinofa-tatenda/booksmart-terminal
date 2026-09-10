/**
 * D17's re-derive trigger: when the newest column stops fitting the texture.
 *
 * `base_row = mid_tick / price_per_row - row_count / 2` is recomputed every
 * column, so the band a column covers walks with price. Every bound in this
 * module is a count of rows, and a row is `price_per_row` ticks wide (D557), so
 * a base tick crossing this seam is converted rather than compared. The
 * texture is twice the band, and
 * the extra height is walking room: a column at offset 0 fills the bottom
 * half, one at offset `DRIFT_BUDGET` fills the top half, and anywhere between
 * the two it is placed whole by `mapColumnIntoScratch`. Outside that band part
 * of the column would be clipped, so the texture is rebuilt from the CPU ring
 * and re-centred.
 *
 * The comparison is strict at both ends because both ends are positions the
 * column still renders perfectly from, and a rebuild is 39.3 MB.
 */

/** Rows in the ring texture. D426 set this at double the band; the fix cycle
 * of 2026-08-30 doubled it again, because the measured union of bands the ring
 * holds over a GC day is 2,568 ticks and 2048 clipped them. W5 doubles the
 * band into that headroom rather than raising this: a wider texture costs
 * `RING_CAPACITY` times the rows in both the staging copy and VRAM, so 8192
 * would be another 78.6 MB for room the measured union does not use. */
export const TEX_ROWS = 4096;

/**
 * Rows in one column of the ring, and the width every column is re-based into.
 *
 * NOT a frame's `row_count`, which is a header field the producer sets per
 * product and the archive keeps at whatever width each frame was written at.
 * This is the client's single stride, so it is the widest any product emits
 * (`ProductSpec.heatmap_band_rows`, W5) and `widenColumn` pads the rest up to
 * it. D426 set it at 1024; W5 doubled it because GC's resting size sits
 * further from the mid than 512 ticks either way.
 */
export const BAND_ROWS = 2048;

/** How far the newest `base_tick` may walk from the texture base, in ROWS. */
export const DRIFT_BUDGET = TEX_ROWS - BAND_ROWS;

/** Rows of walking room the newest column keeps at each end of the texture.
 * A quarter of the budget is 512 rows, which is 51.2 GC points. Replaying
 * five days of stored mids through this rule costs 1.2 rebuilds a day at the
 * wider band against 0.8 at the narrow one (`scripts/heatmap_rederive_rate.py`,
 * 2026-09-06). */
export const MIN_HEADROOM = DRIFT_BUDGET / 4;

/**
 * Whether `baseTick` has left the band the texture can hold whole.
 *
 * The budget is in ROWS and both bases are in ticks, so the offset is converted
 * before it is compared. Subtract first and divide after, per `priceWindow.ts`,
 * and the divide is exact because DQ3 snaps every `base_tick` to the row grid.
 */
export function needsReDerive(
  baseTick: number,
  viewportBaseTick: number,
  pricePerRow: number,
): boolean {
  const offset = (baseTick - viewportBaseTick) / pricePerRow;
  return offset < 0 || offset > DRIFT_BUDGET;
}

/**
 * The texture base a rebuild adopts: the union of the bands the ring can still
 * draw, centred, then held off both texture edges where the union leaves room.
 *
 * Two guarantees compete. A base inside `[unionHi - TEX_ROWS, unionLo]` draws
 * every band the ring holds, so nothing arriving from inside the union
 * re-derives at all. A base keeping the newest column `MIN_HEADROOM` off both
 * edges stops the next tick in either direction rebuilding 39.3 MB.
 *
 * The union wins, and the headroom offset is the target clamped into it: the
 * union is a guarantee about what is drawn where the headroom is a guess about
 * where price goes next, and a base that moves with the newest column
 * re-derives on every alternation. They only compete once the union comes
 * within 1024 rows of the texture. A union wider than the texture cannot be
 * had at all, and there the far end of the history is lost, not the live edge.
 *
 * Every bound above is a count of ROWS, so the three tick arguments are divided
 * into row space on the way in and the answer is multiplied back on the way
 * out. That keeps the returned base an exact multiple of the quantum, which is
 * what DQ3 needs on both sides of a `base_tick` difference.
 *
 * @param newestBase the arriving column's base tick, whose band is held whole.
 * @param pricePerRow ticks spanned by one row; 1 on GC and ES, 4 on NQ (D557).
 * @param unionLo lowest base tick the ring holds a drawable book for.
 * @param unionHi one past the highest tick the ring holds a drawable book for.
 */
export function viewportBaseFor(
  newestBase: number,
  pricePerRow: number,
  unionLo = newestBase,
  unionHi = newestBase + BAND_ROWS * pricePerRow,
): number {
  const newestRow = newestBase / pricePerRow;
  const loRow = unionLo / pricePerRow;
  const hiRow = unionHi / pricePerRow;
  const centred = loRow - Math.floor((TEX_ROWS - (hiRow - loRow)) / 2);
  const preferred = newestRow - Math.min(
    Math.max(newestRow - centred, MIN_HEADROOM),
    DRIFT_BUDGET - MIN_HEADROOM,
  );
  const lowest = hiRow - TEX_ROWS;
  const highest = loRow;
  if (lowest > highest) {
    return preferred * pricePerRow;
  }
  return Math.min(Math.max(preferred, lowest), highest) * pricePerRow;
}
