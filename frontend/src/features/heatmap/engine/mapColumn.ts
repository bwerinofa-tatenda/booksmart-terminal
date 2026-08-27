/**
 * S7 stub. Step 3.1's red state, and nothing here is the implementation.
 *
 * A test that fails on a missing module has not been seen to fail for its
 * stated reason, so the module exists with its real signature and returns a
 * value the contract can never produce. D16's arithmetic lands in the next
 * commit.
 */

import type { HeatmapHistoryColumn } from '../column';

export function mapColumnIntoScratch(
  column: HeatmapHistoryColumn,
  viewportBaseTick: number,
  texRows: number,
  scratch: Uint16Array,
): number {
  void column;
  void viewportBaseTick;
  void texRows;
  void scratch;
  return -1;
}
