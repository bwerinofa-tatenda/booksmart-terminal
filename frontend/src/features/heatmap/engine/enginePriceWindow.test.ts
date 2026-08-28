import { describe, expect, it } from 'vitest';

import type { Bkh2Header } from '../bkh2';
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

/** A column whose mid is `midTick`, so its base is `midTick - 512`. */
function columnAt(ts: number, midTick: number): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    epoch_ms: ts,
    base_tick: midTick - 512,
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
    // A column with mid 34,512 has base 34,000, and `viewportBaseFor` centres
    // the texture half a drift budget below that, at 33,488. A pane opening at
    // price 3348.8 therefore opens on row 0.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });

    expect(engine.priceView).toEqual({ rowAtBottom: 0, rowSpan: 100 });
  });

  it('the base moves when a column walks out of the texture', () => {
    // The property that makes this a seam on the engine. Price walks far enough
    // to force a re-derive, the texture re-centres, and the SAME pane now maps
    // to different rows. A mount holding its own base would be stale here.
    const engine = new HeatmapEngine();
    engine.ingest([columnAt(BASE_TS, 34_512)]);
    engine.setPriceWindow({ loPrice: 3348.8, hiPrice: 3358.8, tickSize: TICK });
    const before = engine.priceView.rowAtBottom;

    // 2,000 ticks up, well past the 1,024-row drift budget.
    engine.ingest([columnAt(BASE_TS + COLUMN_PERIOD_MS, 36_512)]);

    expect(before).toBe(0);
    expect(engine.priceView.rowAtBottom).toBe(-2000);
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
