import { describe, expect, it } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { BAND_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * W6 step 2: the client places and reads a column in ROWS, not in ticks.
 *
 * Every arm here drives NQ's case, four ticks to a row, through the public
 * engine seam and asserts a number a viewer can see: where the pane's rows
 * land, how many rows a drawn row aggregates, and what price the hover names.
 * Nothing asserts a module signature, because which function takes the quantum
 * as a parameter is B4's choice and this file must not have to move when that
 * choice is made.
 *
 * The identity these arms remove is one row is one tick. It holds today at
 * every site, so each arm below currently returns the tick-space answer, which
 * is wrong by exactly a factor of the quantum wherever the two spaces meet.
 */

/** NQ's tick. A row is four of them, so a row is one index point. */
const TICK = 0.25;
const Q = 4;
const BASE_TS = 1_800_000_000_000;

/**
 * The band, derived the way DQ3 makes the producer derive it.
 *
 *   base_row  = mid_tick // price_per_row - row_count // 2
 *   base_tick = base_row * price_per_row
 *
 * so `base_tick` is a multiple of the quantum and every difference of two base
 * ticks divides by it exactly. `mid_tick` 80,000 is price 20,000.
 */
const MID_TICK = 80_000;
const BASE_ROW = MID_TICK / Q - BAND_ROWS / 2; // 18,976
const BASE_TICK = BASE_ROW * Q; // 75,904

/**
 * The texture base one column puts the viewport on, computed in ROW space.
 *
 * `viewportBaseFor(18976, 18976, 18976 + 2048)`: the union is centred at
 * 18,976 - (4096 - 2048) / 2 = 17,952, the headroom target clamps to the same
 * 17,952, and the union bounds [16,928, 18,976] leave it there. In ticks that
 * is 71,808. Today the same call is made with the base TICK, so it answers
 * 74,880, and every row this file asserts is off by the difference.
 */
const VIEWPORT_BASE_ROW = 17_952;

/** One column of the band, with levels keyed by ROW inside it. */
function columnAt(
  ts: number,
  levels: ReadonlyMap<number, readonly [bid: number, ask: number]> = new Map(),
  { rows = BAND_ROWS, baseTick = BASE_TICK, pricePerRow = Q } = {},
): HeatmapHistoryColumn {
  const dense = new Uint16Array(rows * 2);
  for (const [row, [bid, ask]] of levels) {
    dense[row * 2] = bid;
    dense[row * 2 + 1] = ask;
  }
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    price_per_row: pricePerRow,
    epoch_ms: ts,
    base_tick: baseTick,
    row_count: rows,
    scale_ref: 1000,
    mid_tick: MID_TICK,
    level_count: levels.size,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts, header, dense };
}

/** jsdom leaves `clientHeight` at 0, and the bin is computed from it. */
function engineOn(heightPx: number): HeatmapEngine {
  const canvas = document.createElement('canvas');
  Object.defineProperty(canvas, 'clientHeight', { value: heightPx });
  return new HeatmapEngine(canvas);
}

const insideBucketOf = (ts: number): number => ts - COLUMN_PERIOD_MS / 2;

describe('the price window resolves to rows at a quantum above one', () => {
  it('spans the pane in rows, so a 100 point window is 100 rows and not 400', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 19_000, hiPrice: 19_100, tickSize: TICK });

    // 100 points is 400 ticks, which is 100 rows at four ticks each.
    expect(engine.priceView.rowSpan).toBe(100);
    // 19,000 is tick 76,000, which is row 19,000. Off the texture base that is
    // 19,000 - 17,952 = 1,048. The subtraction happens in ticks and the divide
    // after it, per P10, because both terms are in the tens of thousands.
    expect(engine.priceView.rowAtBottom).toBe(1048);
  });

  it('aggregates fewer rows per drawn row, which is what DQ7 predicted', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 19_000, hiPrice: 19_100, tickSize: TICK });

    // 100 rows over 400 px is 4 px a row, exactly the floor, so nothing merges.
    // In tick space the same pane is 400 rows at 1 px and merges four, which is
    // the number this arm currently returns.
    expect(engine.binRows).toBe(1);
  });

  it('anchors the shader bin grid on absolute ROWS', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 19_000, hiPrice: 20_000, tickSize: TICK });

    // 1,000 points is 1,000 rows over 400 px, so 0.4 px a row and ten merge.
    expect(engine.binRows).toBe(10);
    // The shader takes `binStart = row - ((row + phase) % binRows)` on a
    // TEXTURE row, so the phase has to be the texture base counted in rows:
    // 17,952 % 10.
    expect(engine.binPhase).toBe(2);
    // Restating it as the property rather than the value: absolute row 17,960
    // is a bin boundary, and it sits at texture row 8.
    expect((17_960 - VIEWPORT_BASE_ROW + engine.binPhase) % engine.binRows).toBe(0);
  });
});

describe('the hover names the row it coloured, not the tick under the pointer', () => {
  const window = { loPrice: 19_000, hiPrice: 19_100, tickSize: TICK };

  it('reports the price of the row the pointer is inside', () => {
    const engine = engineOn(400);
    // Row 50 of the column is absolute row 19,026, which covers ticks 76,104
    // to 76,107 and so prices 19,026.00 up to 19,027.00.
    //
    // Row 200 carries a second level for one reason: in tick space the loop
    // reads rows 200 to 203 of this column for the same pointer, so without it
    // the arm would fail by finding nothing, and a null cannot tell a wrong row
    // apart from an empty book. With it, today's answer is a wrong PRICE.
    const levels = new Map<number, readonly [number, number]>([
      [50, [100, 900]],
      [200, [700, 300]],
    ]);
    engine.ingest([columnAt(BASE_TS, levels)]);
    engine.setPriceWindow(window);

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 19_026.5);

    expect(sample).not.toBeNull();
    expect(sample?.bid).toBe(100);
    expect(sample?.ask).toBe(900);
    expect(sample?.price).toBeCloseTo(19_026, 9);
  });

  it('reports the row extent, which is four ticks wide even undrawn', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[50, [100, 900] as const]]))]);
    engine.setPriceWindow(window);

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 19_026.5);

    // `binRows` is 1 here, and a row is still four ticks, so the extent is the
    // row's own span rather than a single price. `binHi` stays the LAST TICK in
    // the bin, which is the convention a bin of one tick already follows.
    expect(sample?.binLo).toBeCloseTo(19_026, 9);
    expect(sample?.binHi).toBeCloseTo(19_026.75, 9);
  });
});

describe('placement holds price fixed across a quantum', () => {
  it('pads a narrow column by rows, moving base_tick by rows times the quantum', () => {
    const engine = engineOn(400);
    // A 1,024-row frame on the same mid: base_row 19,488, base_tick 77,952.
    // Widening to 2,048 pads 512 rows below, so `base_tick` drops 512 * 4 =
    // 2,048 ticks to 75,904 and no level changes price. Moving it by 512, which
    // is what tick space does, puts every level 1,536 ticks high.
    const narrowBase = (MID_TICK / Q - 512) * Q;
    // Row 50 of the narrow frame is absolute row 19,538, price 19,538.
    engine.ingest([
      columnAt(BASE_TS, new Map([[50, [100, 900] as const]]), {
        rows: 1024,
        baseTick: narrowBase,
      }),
    ]);
    engine.setPriceWindow({ loPrice: 19_500, hiPrice: 19_600, tickSize: TICK });

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 19_538.5);

    expect(sample).not.toBeNull();
    expect(sample?.price).toBeCloseTo(19_538, 9);
    expect(sample?.bid).toBe(100);
  });

  it('spends the drift budget in rows, so the same walk costs a quarter as much', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    const settled = engine.rebuilds;

    // 900 rows is 3,600 ticks. Off the texture base that is 18,976 + 900 -
    // 17,952 = 1,924 rows, inside the 2,048-row budget, so nothing rebuilds.
    // Compared in ticks the same column is 4,624 past the base and restages
    // 39.3 MB it did not need to.
    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, new Map(), {
      baseTick: BASE_TICK + 900 * Q,
    })]);

    expect(engine.rebuilds).toBe(settled);
  });

  it('unions the band the RING holds in rows, so a return to it does not restage', () => {
    const engine = engineOn(400);
    // Base row 18,500, then a fall to 17,000. That is 1,904 ticks below the
    // texture base, so it re-derives, and the rebuild has to keep the first
    // column's band. A band's top is 2,048 ROWS above its base, which is 8,192
    // ticks and not 2,048: read as ticks the union collapses onto the arriving
    // column and the held band goes off the top of the texture.
    //
    // Arm 7 cannot reach this. It stays inside the budget, so it returns before
    // the ring is walked at all, and arm 8 clears the ring instead of unioning
    // it.
    engine.ingest([columnAt(BASE_TS, new Map(), { baseTick: 18_500 * Q })]);
    engine.ingest([
      columnAt(BASE_TS + COLUMN_PERIOD_MS, new Map(), { baseTick: 17_000 * Q }),
    ]);
    engine.setPriceWindow({ loPrice: 19_000, hiPrice: 19_100, tickSize: TICK });

    // Texture base row 16,488. 19,000 is tick 76,000, row 19,000, so the pane
    // sits at 19,000 - 16,488 = 2,512. The collapsed union answers 3,024.
    expect(engine.priceView.rowAtBottom).toBe(2512);

    const settled = engine.rebuilds;
    // And the held band is whole, which is what unioning it was for: a column
    // back at 18,500 is 2,012 rows off the base, inside the budget. Against the
    // collapsed base it is 2,524 and restages 39.3 MB.
    engine.ingest([
      columnAt(BASE_TS + 2 * COLUMN_PERIOD_MS, new Map(), { baseTick: 18_500 * Q }),
    ]);

    expect(engine.rebuilds).toBe(settled);
  });
});

describe('a change of quantum discards what the ring holds', () => {
  it('clears rather than drawing two quanta against one row grid', () => {
    // DQ4. `widenColumn` pads at one quantum and cannot bridge two, because
    // that is a resample. The same `base_tick` addresses a different price span
    // either side of the change, which is `setColumnPeriod`'s case exactly.
    const engine = engineOn(400);
    engine.ingest([
      columnAt(BASE_TS, new Map(), { pricePerRow: 1, baseTick: MID_TICK - BAND_ROWS / 2 }),
    ]);
    expect(engine.columnCount).toBe(1);

    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS)]);

    // The one-tick column is gone, so the count is the arriving column alone
    // rather than the two the grid would otherwise hold.
    expect(engine.columnCount).toBe(1);
  });

  it('drops the other quantum from a MIXED page, not only the page before it', () => {
    // One history page can carry both, because the quantum is a per-frame
    // header field like `row_count`. The arm above changes quantum BETWEEN two
    // ingests, where the clear alone is enough; inside one batch the clear has
    // already run and the arriving array still holds the frame it discarded.
    const engine = engineOn(400);
    engine.ingest([
      columnAt(BASE_TS, new Map([[50, [700, 300] as const]]), {
        pricePerRow: 1,
        baseTick: MID_TICK - BAND_ROWS / 2,
      }),
      columnAt(BASE_TS + COLUMN_PERIOD_MS, new Map([[50, [100, 900] as const]])),
    ]);
    engine.setPriceWindow({ loPrice: 19_000, hiPrice: 19_100, tickSize: TICK });

    expect(engine.columnCount).toBe(1);

    // WHICH one survived, because a count of one is also what keeping the
    // one-tick frame and dropping the arriving one would report.
    const sample = engine.sampleAt(insideBucketOf(BASE_TS + COLUMN_PERIOD_MS), 19_026.5);
    expect(sample?.bid).toBe(100);
    expect(sample?.price).toBeCloseTo(19_026, 9);
  });
});
