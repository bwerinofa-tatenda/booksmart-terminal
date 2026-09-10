import { describe, expect, it } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { BAND_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * Step 1.4a: the grid period belongs to the engine, not to the module.
 *
 * `absIdxOf` divides by a constant 50 ms, so a history page at any coarser tier
 * lands on the live grid. Measured before this file existed: ten columns four
 * seconds apart occupy ten of 721 slots and the other 711 draw unseeded, and at
 * 64 seconds only two of the ten are still reachable, because `oldestDrawable`
 * clamps at 2,400 slots and 2,400 slots of 50 ms is two minutes.
 *
 * Staged the way 1.1, 1.2 and 1.3 were: the engine ships `setColumnPeriod`
 * inert and `columnPeriodMs` reading the constant, so these arms fail on the
 * counts above rather than on a missing method.
 */

const BASE_TS = 1_800_000_000_000;

function columnAt(ts: number, tier: number): HeatmapHistoryColumn {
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
    tier,
    source_count: 1,
  };
  return { ts, header, dense: new Uint16Array(BAND_ROWS * 2).fill(7) };
}

/** `n` columns ending at `BASE_TS`, `periodMs` apart, oldest first. */
function page(periodMs: number, tier: number, n: number): HeatmapHistoryColumn[] {
  const columns = [];
  for (let i = n - 1; i >= 0; i -= 1) columns.push(columnAt(BASE_TS - i * periodMs, tier));
  return columns;
}

function engineAt(periodMs: number, tier: number, n: number): HeatmapEngine {
  const engine = new HeatmapEngine();
  engine.setColumnPeriod(periodMs);
  engine.ingest(page(periodMs, tier, n));
  return engine;
}

describe('HeatmapEngine.setColumnPeriod', () => {
  it('a four-second page occupies four-second slots', () => {
    expect(engineAt(4_000, 1, 10).columnCount).toBe(10);
  });

  it('a sixty-four-second page keeps every column it was given', () => {
    // The failure that loses data rather than merely spacing it out: at 64 s a
    // ten-column page reaches past the ring's two-minute grid, so eight of the
    // ten fall below `oldestDrawable` and cannot be drawn at all.
    expect(engineAt(64_000, 3, 10).columnCount).toBe(10);
  });

  it('leaves no hole between one column and the next', () => {
    // `columnCount` alone would pass on a grid that merely happened to end in
    // the right place. This reads the ring through `tsAt`, which answers NaN
    // for a slot never written.
    const engine = engineAt(4_000, 1, 10);
    expect(engine.tsAt(1)).toBe(BASE_TS - 8 * 4_000);
  });

  it('spans the window in the tier columns, not the live grid ones', () => {
    const engine = engineAt(4_000, 1, 10);
    engine.setWindow({ fromMs: BASE_TS - 10 * 4_000, toMs: BASE_TS });
    expect(engine.view.windowColumns).toBe(10);
  });

  it('places the window on the tier grid, not merely sizing it there', () => {
    // `windowColumns` above needs only the period. This needs the origin too:
    // a window first index taken on the live grid intersects the tier columns
    // nowhere, so the pane resolves to a count of zero and draws nothing.
    //
    // Both windows here run from the oldest column's bucket START to the newest
    // column's bucket CLOSE, which is what a chart's bar-open times give. The
    // fixture used to end a full period past the newest close, which is
    // self-consistent under either indexing convention and so masked the shift.
    const engine = engineAt(4_000, 1, 10);
    engine.setWindow({ fromMs: BASE_TS - 10 * 4_000, toMs: BASE_TS });
    expect(engine.view.count).toBe(10);
    expect(engine.view.firstOffset).toBe(0);
  });

  it('reports the period it holds, which is what decides a re-base', () => {
    // Step 1.4b compares this against the reply's `tier_seconds`. A getter
    // pinned to the constant answers 50 for every tier, so the comparison
    // either re-bases on every page or never notices the tier moved.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(4_000);
    expect(engine.columnPeriodMs).toBe(4_000);
  });

  it('re-basing the grid clears what the old grid held', () => {
    // A generation recorded at one period means nothing at another: the slot
    // arithmetic that wrote it is not the arithmetic that would read it back.
    const engine = new HeatmapEngine();
    engine.ingest(page(COLUMN_PERIOD_MS, 0, 10));
    engine.setColumnPeriod(4_000);
    expect(engine.columnCount).toBe(0);
  });

  it('defaults to the live period, so the dev route is untouched', () => {
    // Control. `/dev/heatmap` sets no period and the headless gate drives it.
    expect(new HeatmapEngine().columnPeriodMs).toBe(COLUMN_PERIOD_MS);
  });

  it('at the live period a page still lands one column per slot', () => {
    // Control on the path that ships today, which no arm above exercises.
    expect(engineAt(COLUMN_PERIOD_MS, 0, 10).columnCount).toBe(10);
  });

  it('re-basing to the period already in force keeps what is held', () => {
    // Control, and it is the one the clear above could break: a setter that
    // cleared unconditionally would empty the ring on every ingested page.
    const engine = engineAt(COLUMN_PERIOD_MS, 0, 10);
    engine.setColumnPeriod(COLUMN_PERIOD_MS);
    expect(engine.columnCount).toBe(10);
  });
});
