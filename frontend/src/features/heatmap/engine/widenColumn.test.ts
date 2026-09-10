import { describe, expect, it } from 'vitest';

import { FLAG_NO_MID, type Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { widenColumn } from './widenColumn';

/**
 * W5's padding rule, at the arithmetic rather than through the engine.
 *
 * `engineBandWidth.test.ts` pins the property a trader can see, which is that a
 * narrow and a wide column read at the same price. This file pins the edges
 * that property cannot reach: the two widths that must come back untouched, and
 * the sign of the base move on a frame that carries no mid.
 */

const BASE_TS = 1_800_000_000_000;
const LEVEL_TICK = 34_007;

/** A `rows`-row column based at `baseTick`, carrying one bid at `LEVEL_TICK`. */
function columnOf(rows: number, baseTick: number, flags = 0): HeatmapHistoryColumn {
  const dense = new Uint16Array(rows * 2);
  const row = LEVEL_TICK - baseTick;
  if (row >= 0 && row < rows) {
    dense[row * 2] = 41;
  }
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: BASE_TS,
    base_tick: baseTick,
    row_count: rows,
    scale_ref: 20,
    mid_tick: baseTick + rows / 2,
    level_count: 1,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts: BASE_TS, header, dense };
}

/** The tick a column's `size` sits at, read back the way the ring reads it. */
function tickOfLevel(column: HeatmapHistoryColumn, size: number): number | null {
  for (let row = 0; row < column.dense.length / 2; row += 1) {
    if (column.dense[row * 2] === size) {
      return column.header.base_tick + row;
    }
  }
  return null;
}

describe('widenColumn', () => {
  it('keeps every level at its own price, centred in the wider band', () => {
    // The whole of it. The payload moves up by half the difference and the base
    // moves down by the same, so a level's absolute tick is unchanged. Either
    // move alone puts resting liquidity 512 ticks from where it rests, which
    // renders perfectly and is wrong.
    const narrow = columnOf(1024, 33_488);
    const wide = widenColumn(narrow, 2048);

    expect(tickOfLevel(narrow, 41)).toBe(LEVEL_TICK);
    expect(tickOfLevel(wide, 41)).toBe(LEVEL_TICK);
    // Skipping BOTH moves also preserves price, so this is the assertion that
    // catches a pad which is not centred and leaves the mid off the middle.
    expect(wide.header.base_tick).toBe(32_976);
    expect(wide.header.row_count).toBe(2048);
    expect(wide.dense.length / 2).toBe(2048);
  });

  it('leaves the padding empty on both sides', () => {
    // A widened column has to read as absent where the producer said nothing,
    // not as a zero-size level and not as whatever the last frame left. The two
    // ends are 512 rows each and this is the only arm that looks at them.
    const wide = widenColumn(columnOf(1024, 33_488), 2048);
    const nonZero = [...wide.dense].filter((v) => v !== 0);

    expect(nonZero).toEqual([41]);
  });

  it('returns a column already at the band width untouched', () => {
    // The live path, 20 times a second: GC and NQ emit at the band width, so
    // every column of a normal session takes this branch. Allocating a second
    // 8 KB buffer per column to copy it onto itself is what the early-out is
    // for, and reference identity is how that is visible from outside.
    const column = columnOf(2048, 33_488);

    expect(widenColumn(column, 2048)).toBe(column);
  });

  it('returns a column wider than the band untouched, rather than cropping it', () => {
    // A product emitting past what the client holds. Cropping here would drop
    // the ends of the book silently; returned as it is, `ring.write` refuses it
    // by name and the width mismatch is in the console instead of in the
    // picture. This is a deliberate no-op, not a missing branch.
    const column = columnOf(4096, 32_000);

    expect(widenColumn(column, 2048)).toBe(column);
  });

  it('moves a header-only column to a negative base', () => {
    // Measured 2026-08-30: a tier-4 frame packs the literal `base_tick 0`, so
    // padding it moves the base below zero. Recorded rather than guarded: the
    // frame carries no mid and no book, so `position` and the upload both skip
    // it, and a branch to spare it here would be dead code.
    const wide = widenColumn(columnOf(1024, 0, FLAG_NO_MID), 2048);

    expect(wide.header.base_tick).toBe(-512);
    expect(wide.header.flags).toBe(FLAG_NO_MID);
  });
});
