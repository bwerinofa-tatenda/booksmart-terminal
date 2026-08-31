import { describe, expect, it } from 'vitest';

import { FLAG_NO_MID, type Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { COLUMN_ROWS, TEX_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * Step 1.2's GPU half, pinned on the CPU side of it, the way `engineWindow`
 * pins step 1.1's.
 *
 * The engine owns `viewportBaseTick` privately and recomputes it on re-derive,
 * so nothing outside can supply it. That is the whole reason this seam has to
 * live on the engine rather than in the caller: a mount that resolved the rows
 * itself would be resolving against a base it cannot see move.
 */

const BASE_TS = 1_800_000_000_000;
const TICK = 0.1;

/**
 * A column whose mid is `midTick`, so its base is `midTick - 512`.
 *
 * A column with no mid packs the literal `base_tick 0` rather than a computed
 * one (`column.py:114-115` returns before `:118`), so the fixture packs it the
 * same way: a NO_MID base is a header field, not a price minus half a band.
 */
function columnAt(ts: number, midTick: number, flags = 0): HeatmapHistoryColumn {
  const noMid = (flags & FLAG_NO_MID) !== 0;
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    epoch_ms: ts,
    base_tick: noMid ? 0 : midTick - 512,
    row_count: COLUMN_ROWS,
    scale_ref: 200,
    mid_tick: midTick,
    level_count: 0,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts, header, dense: new Uint16Array(COLUMN_ROWS * 2).fill(7) };
}

describe('HeatmapEngine.priceView', () => {
  it('with no price window, spreads the whole texture over the pane', () => {
    // The control. `/dev/heatmap` sets none and the headless gate drives it.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);

    expect(engine.priceView).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });

  it('resolves the pane against the viewport base, not the column base', () => {
    // A column with mid 34,512 has base 34,000, and one column is its own
    // union, so `viewportBaseFor` centres the spare 3,072 rows evenly and
    // returns 32,464. A pane opening at price 3348.8 opens on tick 33,488,
    // which is row 33,488 - 32,464 = 1,024.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });

    expect(engine.priceView).toEqual({ rowAtBottom: 1024, rowSpan: 100 });
  });

  it('the base moves to the union when a column walks out of the texture', () => {
    // The property that makes this a seam on the engine. Price walks far enough
    // to force a re-derive, the texture re-centres, and the SAME pane now maps
    // to different rows. A mount holding its own base would be stale here.
    //
    // The rebuild centres what the RING holds, not the arriving column alone:
    // union [34,000, 37,024) spans 3,024, so the centring wants 34,000 - 536 =
    // 33,464. That is an offset of 2,536 from the newest base, past the 2,304
    // the headroom floor allows, so the base is 36,000 - 2,304 = 33,696 and the
    // pane's tick 33,488 is row -208. Centring on the newest column alone would
    // give 34,464 and drop the older band off the bottom.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });
    const before = engine.priceView.rowAtBottom;

    // 2,000 ticks up. The offset from 32,464 is 3,536, past the 3,072 budget.
    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, 36_512)]);

    expect(before).toBe(1024);
    expect(engine.priceView.rowAtBottom).toBe(-208);

    // A negative row is a pane below everything the ring holds, and the shader
    // paints those rows unseeded. The union itself is on the texture: a pane
    // opening at the oldest band's own base tick 34,000 is row 304.
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    expect(engine.priceView.rowAtBottom).toBe(304);
  });

  it('a union wider than the texture keeps the live edge and loses both far ends', () => {
    // Every other arm here drives a union that FITS, so the centring is always
    // dividing a positive spare. Past 4,096 the spare goes negative and the
    // arithmetic inverts: a wider union pushes the base UP, toward the union's
    // middle, which costs the newest column room below and buys it room above.
    // Nothing pinned that, and it is the direction the measured 2,568-tick GC
    // union was heading in.
    //
    // Bases 34,000 and 38,072 with the newest at 36,000, so the union is
    // [34,000, 39,096) and spans 5,096. The spare is 4,096 - 5,096 = -1,000, so
    // the centring wants 34,000 + 500 = 34,500 and the offset is 1,500. That is
    // inside [768, 2,304], so NEITHER clamp binds and this arm reads the
    // centring itself: the base is 36,000 - 1,500 = 34,500.
    const engine = new HeatmapEngine();
    engine.ingest([
      columnAt(BASE_TS, 34_512),
      columnAt(BASE_TS + COLUMN_PERIOD_MS, 38_584),
      columnAt(BASE_TS + 2 * COLUMN_PERIOD_MS, 36_512),
    ]);

    engine.setPriceWindow({ loPrice: 3600, hiPrice: 3610, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(1500);

    // The whole point of the clamp: the newest band is held ENTIRE, at rows
    // [1,500, 2,524), with 1,500 rows of room below it and 4,096 - 2,524 =
    // 1,572 above. Both are past the 768 floor, which is what says the texture
    // is placed rather than merely not crashing.
    engine.setPriceWindow({ loPrice: 3702.4, hiPrice: 3712.4, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(2524);

    // And what a union this wide gives up. Its bottom is 500 rows below the
    // texture and its top 500 above it, so both far ends are clipped while the
    // live edge is whole. Losing the far end is the documented trade; losing
    // the live edge would be the defect.
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(-500);
    engine.setPriceWindow({ loPrice: 3909.6, hiPrice: 3919.6, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(4596);
  });

  it('a falling market on a wide union keeps exactly the headroom floor', () => {
    // The other half, and the one the floor exists for. Price opens at base
    // 40,000 and falls to 34,000, so the union is [34,000, 41,024), spans
    // 7,024, and the newest column is at its BOTTOM. The centring wants
    // 34,000 + 1,464 = 35,464, which is ABOVE the newest base: an offset of
    // -1,464, meaning the live edge would hang off the bottom of the texture
    // and be clipped. The floor is what refuses that.
    const engine = new HeatmapEngine();
    engine.ingest([
      columnAt(BASE_TS, 40_512),
      columnAt(BASE_TS + COLUMN_PERIOD_MS, 34_512),
    ]);

    // Clamped to 768, so the base is 34,000 - 768 = 33,232 and the newest band
    // sits at rows [768, 1,792). The 768 is exact, not approximate: it is the
    // floor binding, and it is the room the next tick down has before this
    // costs another 39.3 MB rebuild.
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(768);
    engine.setPriceWindow({ loPrice: 3502.4, hiPrice: 3512.4, tickSize: TICK });
    expect(engine.priceView.rowAtBottom).toBe(1792);
  });

  it('a header-only column never anchors the viewport', () => {
    // Measured 2026-08-30: tier-4 GC columns carry FLAG_NO_MID with `mid_tick
    // 0` and `base_tick 0`. Anchoring on that re-centres the texture roughly
    // 34,000 ticks below the tape and blanks the pane. The viewport has to read
    // as though only the second column had arrived.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 0, FLAG_NO_MID)]);
    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });

    expect(engine.priceView.rowAtBottom).toBe(1024);
  });

  it('a header-only column never anchors a batch it arrives in', () => {
    // The arm above ingests the two columns separately, so the ring walk is
    // what excludes the header-only one. A live drain hands over two to four
    // columns at once, and a header-only one landing LAST in that batch is the
    // case only the pre-pass filter can catch: it would otherwise be the
    // newest base, anchoring the texture on a header field.
    const engine = new HeatmapEngine();
    engine.ingest([
      columnAt(BASE_TS, 34_512),
      columnAt(BASE_TS + COLUMN_PERIOD_MS, 0, FLAG_NO_MID),
    ]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });

    // The same 1,024 the single normal column resolves to above: the batch has
    // to read as though only that column had arrived.
    expect(engine.priceView.rowAtBottom).toBe(1024);
  });

  it('a header-only column lands in the ring without moving the viewport', () => {
    // The arrival order the tape actually produced, and the one the two arms
    // above miss: the viewport is already valid and the header-only column
    // lands BEHIND it. That path never reaches the `viewportBaseTick === null`
    // branch, so the anchor filter is the only thing standing in front of it,
    // and what it holds off is the base walking onto a header field: -768,
    // which puts the pane's tick 33,488 at row 34,256 rather than 1,024.
    //
    // The column itself still lands. Only the re-derive is skipped, because it
    // is a 50 ms slot that arrived and a hole is drawn as a scar.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });
    const before = engine.priceView.rowAtBottom;

    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, 0, FLAG_NO_MID)]);

    expect(before).toBe(1024);
    expect(engine.priceView.rowAtBottom).toBe(1024);
    expect(engine.columnCount).toBe(2);
  });

  it('clearing the price window returns it to the default', () => {
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });
    engine.setPriceWindow(null);

    expect(engine.priceView).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });

  it('an engine holding nothing has no base to resolve against', () => {
    // Control. `viewportBaseTick` is null until the first column lands.
    const engine = new HeatmapEngine();
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });

    expect(engine.priceView).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });
});
