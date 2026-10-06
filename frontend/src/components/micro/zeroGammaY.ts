import type { LadderRow } from './LadderBars';

/** y for a zero-gamma price on the rows' ORDINAL axis, or null if unplaceable.
 *
 * Rows are equal-height bands whatever their strikes, so a price is placed by
 * interpolating between the band centres of the two rows that bracket it, and
 * clamped to the end row when it sits outside the ladder. Strike-linear
 * placement reads correctly only on an evenly-spaced ladder (D-A4.1).
 */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  const n = sortedDescending.length;
  if (price === undefined || !Number.isFinite(price) || n < 2) return null;
  const rowH = height / n;
  const centre = (i: number) => i * rowH + rowH / 2;
  if (price >= sortedDescending[0].strike) return centre(0);
  if (price <= sortedDescending[n - 1].strike) return centre(n - 1);
  for (let i = 0; i < n - 1; i += 1) {
    const hi = sortedDescending[i].strike;
    const lo = sortedDescending[i + 1].strike;
    if (price <= hi && price >= lo) {
      const t = hi === lo ? 0 : (hi - price) / (hi - lo);
      return centre(i) + t * rowH;
    }
  }
  return centre(n - 1);
}
