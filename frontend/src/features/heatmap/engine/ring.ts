/**
 * S7 stub. Step 3.2's red state, and nothing here is the implementation.
 *
 * The module exists with its real exports so the red lands on an assertion
 * rather than on a missing import, and `read` returns a slot that no real ring
 * could produce. D17's arrays arrive in the next commit.
 */

import type { HeatmapHistoryColumn } from '../column';

export const COLUMN_PERIOD_MS = 50;
export const RING_CAPACITY = 2400;

export function absIdxOf(ts: number): number {
  return Math.floor(ts / COLUMN_PERIOD_MS);
}

export interface RingSlot {
  absIdx: number;
  ts: number;
  baseTick: number;
  flags: number;
  scaleRef: number;
  dense: Uint16Array;
}

export class ColumnRing {
  constructor(options: { capacity?: number; rowCount?: number } = {}) {
    void options;
  }

  write(column: HeatmapHistoryColumn): void {
    void column;
  }

  read(absIdx: number): RingSlot | null {
    void absIdx;
    return { absIdx: -1, ts: -1, baseTick: -1, flags: 0, scaleRef: 0, dense: new Uint16Array(0) };
  }
}
