/**
 * The history/live seam, one rule stated once.
 *
 * The stored history supplies `ts <= t_join` and the live ring supplies
 * `ts > t_join`. The pair is a partition: every timestamp belongs to exactly
 * one side, a column whose `ts` is exactly `t_join` belongs to history, and
 * the two ranges are complementary and exhaustive, so there is no gap to bound
 * and no instant that can appear twice.
 *
 * The same inequality is asserted on the server side in
 * `src/booksmart/heatmap/repository.py`, where every window is `(from, to]`.
 * Rev 1 of the plan specified a half-open range in its decision and a closed
 * one in its test, so two of its own tests required opposite behaviour; that
 * is what one rule in one place prevents.
 */

export interface ColumnAt {
  /** Epoch millisecond of the bucket close. */
  readonly ts: number;
}

/**
 * Join stored history to the live ring at `tJoinMs`.
 *
 * Both inputs are expected ascending by `ts`, which the read contract
 * guarantees for history and the ring gives by construction. The result is
 * then ascending without sorting, because every retained history column is at
 * or below `tJoinMs` and every retained live column is above it.
 */
export function joinColumns<T extends ColumnAt>(
  history: readonly T[],
  live: readonly T[],
  tJoinMs: number,
): T[] {
  return [
    ...history.filter((column) => column.ts <= tJoinMs),
    ...live.filter((column) => column.ts > tJoinMs),
  ];
}
