import { describe, expect, it } from 'vitest';
import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { mapColumnIntoScratch } from './mapColumn';

/**
 * Step 3.1 of `docs/heatmap-poc-plan.md`: D16's client-side texture mapping,
 * written before the module it tests.
 *
 * D16 is one memcpy and not a gather, and the whole of it is three lines of
 * arithmetic that decide where a 1024-row column lands inside a 2048-row
 * texture. The council brute-forced 4,225 configurations against it, so what
 * these arms owe is not coverage of that space but a named case for each
 * branch: the two clipped ends, the disjoint case at and past the boundary,
 * and the reusable scratch being clean outside the run.
 *
 * The numbers here are deliberately small. Eight rows makes the expected
 * scratch readable as a literal, and the arithmetic under test has no scale in
 * it: a case that works at texRows 8 works at 2048.
 *
 * No GL. This function never sees bytes either, per Step 3.0: it reads
 * `column.header.base_tick` and `column.dense`, both of which `decodeBkh2`
 * has already produced.
 */

const TEX_ROWS = 8;

/**
 * A column whose payload identifies its own rows.
 *
 * Bid is `100 + row` and ask is `200 + row`, so an assertion on the scratch
 * says which SOURCE row landed at which destination row. A payload of equal
 * values would pass a mapping that copied the right count from the wrong
 * place.
 */
function column(baseTick: number, rowCount: number): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    epoch_ms: 1_700_000_000_000,
    base_tick: baseTick,
    row_count: rowCount,
    scale_ref: 250,
    mid_tick: baseTick + Math.floor(rowCount / 2),
    level_count: rowCount * 2,
    dropped: 0,
    tier: 4,
    source_count: 1,
  };
  const dense = new Uint16Array(rowCount * 2);
  for (let row = 0; row < rowCount; row += 1) {
    dense[row * 2] = 100 + row;
    dense[row * 2 + 1] = 200 + row;
  }
  return { ts: header.epoch_ms, header, dense };
}

/** The scratch as `[bid, ask]` pairs, so a failure names a row and not an offset. */
function rows(scratch: Uint16Array): number[][] {
  const out: number[][] = [];
  for (let row = 0; row * 2 < scratch.length; row += 1) {
    out.push([scratch[row * 2], scratch[row * 2 + 1]]);
  }
  return out;
}

const EMPTY = [0, 0];

describe('mapColumnIntoScratch', () => {
  it('arm 1: full overlap copies every row at its own index', () => {
    const scratch = new Uint16Array(TEX_ROWS * 2);

    const copied = mapColumnIntoScratch(column(100, 8), 100, TEX_ROWS, scratch);

    expect(copied).toBe(8);
    expect(rows(scratch)).toEqual([
      [100, 200],
      [101, 201],
      [102, 202],
      [103, 203],
      [104, 204],
      [105, 205],
      [106, 206],
      [107, 207],
    ]);
  });

  it('arm 2: a column starting below the viewport is clipped at the low end', () => {
    const scratch = new Uint16Array(TEX_ROWS * 2);

    // frameBase 100, viewportBase 103: source rows 0 to 2 are below the band.
    const copied = mapColumnIntoScratch(column(100, 8), 103, TEX_ROWS, scratch);

    expect(copied).toBe(5);
    expect(rows(scratch)).toEqual([
      [103, 203],
      [104, 204],
      [105, 205],
      [106, 206],
      [107, 207],
      EMPTY,
      EMPTY,
      EMPTY,
    ]);
  });

  it('arm 3: a column starting above the viewport is clipped at the high end', () => {
    const scratch = new Uint16Array(TEX_ROWS * 2);

    // frameBase 105, viewportBase 100: the column starts at scratch row 5 and
    // its last three rows fall off the top of the band.
    const copied = mapColumnIntoScratch(column(105, 8), 100, TEX_ROWS, scratch);

    expect(copied).toBe(3);
    expect(rows(scratch)).toEqual([
      EMPTY,
      EMPTY,
      EMPTY,
      EMPTY,
      EMPTY,
      [100, 200],
      [101, 201],
      [102, 202],
    ]);
  });

  it('arm 4: a disjoint column writes nothing, at the boundary and past it', () => {
    const allEmpty = [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY];

    // Exact touch is where an off-by-one shows up as one written row, so both
    // disjoint cases are asserted at the boundary as well as beyond it.
    const cases: Array<[string, number, number]> = [
      ['above, exact touch', 108, 100],
      ['above, well past', 200, 100],
      ['below, exact touch', 100, 108],
      ['below, well past', 100, 200],
    ];

    for (const [name, baseTick, viewportBaseTick] of cases) {
      const scratch = new Uint16Array(TEX_ROWS * 2);

      const copied = mapColumnIntoScratch(column(baseTick, 8), viewportBaseTick, TEX_ROWS, scratch);

      expect(copied, name).toBe(0);
      expect(rows(scratch), name).toEqual(allEmpty);
    }
  });

  it('arm 5: the scratch is cleared outside the run, so a reused one carries nothing', () => {
    // The scratch is reused per column by D16, so the rows a short column does
    // not reach still hold the previous column's liquidity. Nothing else here
    // catches that: every other arm hands over a fresh, already-zero array.
    const scratch = new Uint16Array(TEX_ROWS * 2).fill(0xbeef);

    const copied = mapColumnIntoScratch(column(105, 8), 100, TEX_ROWS, scratch);

    expect(copied).toBe(3);
    expect(rows(scratch)).toEqual([
      EMPTY,
      EMPTY,
      EMPTY,
      EMPTY,
      EMPTY,
      [100, 200],
      [101, 201],
      [102, 202],
    ]);
  });
});
