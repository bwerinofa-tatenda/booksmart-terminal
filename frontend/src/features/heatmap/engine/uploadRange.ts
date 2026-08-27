/**
 * S7 stub for step 3.3c. Returns a wrong answer on purpose, so the arms in
 * `uploadRange.test.ts` are seen to fail on their own assertions rather than on
 * a missing module. Replaced by the walk in the next commit.
 */

import type { ColumnGl, Treatment } from './renderState';
import type { ColumnRing } from './ring';

export interface AbsRange {
  first: number;
  last: number;
}

export interface ColumnStaging {
  scratch: Uint16Array;
  meta: Uint16Array;
}

export function uploadRange(
  gl: ColumnGl,
  ring: ColumnRing,
  range: AbsRange,
  viewportBaseTick: number,
  staging: ColumnStaging,
): Treatment[] {
  void gl;
  void ring;
  void range;
  void viewportBaseTick;
  void staging;
  return [];
}
