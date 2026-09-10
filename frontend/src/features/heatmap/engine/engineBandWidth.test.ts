import { describe, expect, it } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * W5: a history page that straddles a band-width change draws both halves at
 * the same prices.
 *
 * The archive keeps whatever width each frame was written at, and `row_count`
 * is a header field rather than a constant, so the first page after GC widens
 * carries 1,024-row frames and 2,048-row ones in one array. The client holds
 * exactly one width, because the ring is a flat buffer with a single stride, so
 * something has to re-base the narrow frames into it. What has to survive that
 * is the only thing a trader reads off the hover: the PRICE a level sits at.
 */

const BASE_TS = 1_800_000_000_000;
const TICK = 0.1;
const MID_TICK = 34_512;
const LEVEL_TICK = 34_007;
const WINDOW = { loPrice: 3400, hiPrice: 3410, tickSize: TICK };

/** A `rows`-row column centred on `MID_TICK`, carrying one bid at `LEVEL_TICK`. */
function columnOf(ts: number, rows: number, size: number): HeatmapHistoryColumn {
  const baseTick = MID_TICK - rows / 2;
  const dense = new Uint16Array(rows * 2);
  dense[(LEVEL_TICK - baseTick) * 2] = size;
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: ts,
    base_tick: baseTick,
    row_count: rows,
    scale_ref: 20,
    mid_tick: MID_TICK,
    level_count: 1,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts, header, dense };
}

function engineOn(heightPx: number): HeatmapEngine {
  const canvas = document.createElement('canvas');
  Object.defineProperty(canvas, 'clientHeight', { value: heightPx });
  return new HeatmapEngine(canvas);
}

const insideBucketOf = (ts: number): number => ts - COLUMN_PERIOD_MS / 2;

describe('HeatmapEngine band width', () => {
  it('reads a narrow and a wide column at the same price', () => {
    const engine = engineOn(400);
    engine.ingest([
      columnOf(BASE_TS, 1024, 11),
      columnOf(BASE_TS + COLUMN_PERIOD_MS, 2048, 22),
    ]);
    engine.setPriceWindow(WINDOW);

    // Both frames put their level on tick 34,007 and that is price 3400.7 at
    // either width. The sizes differ only so the two columns are told apart:
    // one placement rule serving both would otherwise be indistinguishable
    // from the newest column being read twice.
    const narrow = engine.sampleAt(insideBucketOf(BASE_TS), 3400.7);
    const wide = engine.sampleAt(insideBucketOf(BASE_TS + COLUMN_PERIOD_MS), 3400.7);

    expect(narrow?.bid).toBe(11);
    expect(wide?.bid).toBe(22);
    // The failure this arm exists for is silent rather than loud. A narrow
    // frame left at its own base inside a wider band still renders, with every
    // level half a band low: 3400.7 would read 3349.5 and nothing would raise.
    expect(narrow?.price).toBeCloseTo(3400.7, 6);
    expect(wide?.price).toBeCloseTo(3400.7, 6);
  });

  it('reads an ask in the half of the band only the wide frame reaches', () => {
    // Every other sampling arm in the suite puts its level below the mid, so
    // rows 1,024 to 2,047 of the widened band are read by nothing: the council
    // cut `sampleAt`'s bound from BAND_ROWS to 1,024 and 401 tests stayed
    // green. That is the whole ask side of a GC column going unnamed on hover
    // while it draws correctly, which is the operator's complaint with the
    // picture right and the readout wrong.
    //
    // Tick 34,600 is row 1,112 of a band based at 33,488, so it exists only at
    // the wider width. Ask side for the same reason: it is the half that a
    // bound left at the old constant drops.
    const engine = engineOn(400);
    const column = columnOf(BASE_TS, 2048, 22);
    column.dense[(34_600 - column.header.base_tick) * 2 + 1] = 33;
    column.header.level_count = 2;
    engine.ingest([column]);
    engine.setPriceWindow(WINDOW);

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 3460);

    expect(sample?.ask).toBe(33);
    expect(sample?.price).toBeCloseTo(3460, 6);
  });
});
