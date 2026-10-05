import { describe, expect, it } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { BAND_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS, RING_CAPACITY, absIdxOfClose } from './ring';

/**
 * Step 1.1's GPU half, pinned on the CPU side of it.
 *
 * `draw()` returns immediately without a context, and jsdom has none, so no arm
 * here can see a pixel. What it can see is the decision `draw()` makes before
 * it touches the GL: which four integers describe the window it is about to
 * render. Publishing that as `engine.view` puts the wiring in reach of a unit
 * suite and leaves only the GLSL to the headless gate.
 *
 * The default matters as much as the windowed case. Nothing sets a window until
 * the chart mount does, and `/dev/heatmap` never will, so an engine with none
 * has to behave exactly as it does today: everything held, flush left, newest
 * against the right edge.
 */

const BASE_TS = 1_800_000_000_000;

function columnAt(ts: number): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: ts,
    base_tick: 20_000,
    row_count: BAND_ROWS,
    scale_ref: 200,
    mid_tick: 21_024,
    level_count: 0,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts, header, dense: new Uint16Array(BAND_ROWS * 2).fill(7) };
}

/** `n` columns ending at `BASE_TS`, oldest first, as `ingest` requires. */
function ingested(n: number): HeatmapEngine {
  const engine = new HeatmapEngine();
  const columns = [];
  for (let i = n - 1; i >= 0; i -= 1) {
    columns.push(columnAt(BASE_TS - i * COLUMN_PERIOD_MS));
  }
  engine.ingest(columns);
  return engine;
}

describe('HeatmapEngine.view', () => {
  it('with no window set, draws everything held flush left', () => {
    const engine = ingested(4);
    // A column's ts is its bucket CLOSE, so the newest one indexes one below
    // the bucket that close also starts.
    const newest = absIdxOfClose(BASE_TS);

    expect(engine.view).toEqual({
      windowColumns: 4,
      firstOffset: 0,
      firstAbsIdx: newest - 3,
      firstSlot: (newest - 3) % RING_CAPACITY,
      count: 4,
      hold: 0,
    });
  });

  it('with a window wider than the ring, holds the columns at the right edge', () => {
    // The mount's ordinary case, and the reason the step exists. Ten columns
    // held inside a window spanning a hundred, so ninety are unseeded and the
    // ten sit last rather than stretched across the pane.
    const engine = ingested(10);
    // A column's ts is its bucket CLOSE, so the newest one indexes one below
    // the bucket that close also starts.
    const newest = absIdxOfClose(BASE_TS);
    // Start of the hundredth bucket back to the close of the newest one, which
    // is the pair of edges a chart's bar-open times give.
    engine.setWindow({
      fromMs: BASE_TS - 100 * COLUMN_PERIOD_MS,
      toMs: BASE_TS,
    });

    expect(engine.view).toEqual({
      windowColumns: 100,
      firstOffset: 90,
      firstAbsIdx: newest - 9,
      firstSlot: (newest - 9) % RING_CAPACITY,
      count: 10,
      hold: 0,
    });
  });

  it('with a window running past the newest column and a hold it reaches, counts the repeats', () => {
    // The chart's right-edge gap: five columns of window after the newest one.
    // The newest column's bucket closes at `BASE_TS`, so a hold from there is reached.
    const engine = ingested(10);
    engine.setWindow({
      fromMs: BASE_TS - 100 * COLUMN_PERIOD_MS,
      toMs: BASE_TS + 5 * COLUMN_PERIOD_MS,
      holdFromMs: BASE_TS,
    });

    expect(engine.view.hold).toBe(5);
  });

  it('clearing the window returns it to the default, so the dev route is unchanged', () => {
    // `/dev/heatmap` is what the headless gate drives and it sets no window.
    // A `setWindow` that could not be undone would make the mount's teardown
    // leave the dev page rendering someone else's viewport.
    const engine = ingested(4);
    engine.setWindow({ fromMs: BASE_TS - 99 * COLUMN_PERIOD_MS, toMs: BASE_TS });
    engine.setWindow(null);

    expect(engine.view.windowColumns).toBe(4);
    expect(engine.view.firstOffset).toBe(0);
  });

  it('an engine holding nothing draws nothing rather than one column', () => {
    // `columnCount` is already 0 here, but the view is separate arithmetic and
    // an off-by-one in it would upload a slot the ring never received.
    const engine = new HeatmapEngine();
    expect(engine.view.count).toBe(0);
    expect(engine.view.windowColumns).toBe(0);
  });
});
