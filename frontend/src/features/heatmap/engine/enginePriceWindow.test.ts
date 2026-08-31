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

  it('a header-only column still lands in the ring', () => {
    // Only the re-derive is skipped. The column is still a 50 ms grid slot that
    // arrived, so dropping it would open a hole the walk paints as a scar.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, 0, FLAG_NO_MID)]);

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
