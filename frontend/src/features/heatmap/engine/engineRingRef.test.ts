import { describe, expect, it } from 'vitest';

import { FLAG_NO_MID, type Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { BAND_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * One denominator across the drawable ring, pinned through `sampleAt`.
 *
 * The builder takes `scaleRef` so the median and the per-column value can
 * differ. Borrowing `engineBins.test.ts`'s builder would make every arm
 * vacuous there, since it hardcodes 1000 and the two coincide.
 */

const BASE_TS = 1_800_000_000_000;
const TICK = 0.1;
const BASE_TICK = 34_000;
const MID_TICK = BASE_TICK + BAND_ROWS / 2;

type Level = readonly [bid: number, ask: number];

function columnAt(
  ts: number,
  levels: ReadonlyMap<number, Level>,
  scaleRef: number,
  flags = 0,
): HeatmapHistoryColumn {
  const dense = new Uint16Array(BAND_ROWS * 2);
  for (const [tick, [bid, ask]] of levels) {
    const row = tick - BASE_TICK;
    dense[row * 2] = bid;
    dense[row * 2 + 1] = ask;
  }
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: ts,
    base_tick: BASE_TICK,
    row_count: BAND_ROWS,
    scale_ref: scaleRef,
    mid_tick: MID_TICK,
    level_count: levels.size,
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

const WINDOW = { loPrice: 3400, hiPrice: 3410, tickSize: TICK };

function percentStyle(level: number) {
  return {
    palette: 'thermal' as const,
    lightMode: false,
    exposure: 1,
    gamma: 1,
    filter: { unit: 'percent' as const, level },
  };
}

/**
 * Columns one at a time, the first at 20 and the rest at 109.
 *
 * Live columns arrive singly, so `columnsSinceRef` counts arrivals rather than
 * batches and the cadence is only observable this way. The first column is what
 * seeds the reference, since a null one refreshes whatever the count says.
 */
function arriveSingly(engine: HeatmapEngine, count: number): void {
  for (let i = 0; i < count; i += 1) {
    engine.ingest([
      columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), i === 0 ? 20 : 109),
    ]);
  }
}

describe('HeatmapEngine.ringRef', () => {
  it('shows a spike-column level under the ring median it hides per column', () => {
    const engine = engineOn(400);
    const columns: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      const scaleRef = i < 32 ? 20 : 109;
      columns.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), scaleRef),
      );
    }
    engine.ingest(columns);
    engine.setPriceWindow(WINDOW);
    // 35 sits between the median share (10/20, 50%) and the mean one
    // (10/37.8, 26%), so this arm separates the two statistics as well as
    // separating the ring reference from the column's own 10/109.
    engine.setStyle(percentStyle(35));

    const spikeTs = BASE_TS + 32 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(spikeTs), 3400.7)?.bid).toBe(10);
  });

  it('follows the rollback switch, so the readout matches the picture', () => {
    const engine = engineOn(400);
    const columns: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      const scaleRef = i < 32 ? 20 : 109;
      columns.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), scaleRef),
      );
    }
    engine.ingest(columns);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(35));
    engine.setRingRefEnabled(false);

    // Off, draw uploads 0 and the shader divides by the column's own 109, so
    // 35 hides this level. sampleAt must reach the same verdict or the hover
    // readout names a level the rolled-back picture does not draw.
    const spikeTs = BASE_TS + 32 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(spikeTs), 3400.7)).toBeNull();
  });

  it('still hides a level below the median boundary', () => {
    const engine = engineOn(400);
    const columns: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      const scaleRef = i < 32 ? 20 : 109;
      columns.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [2, 0]]]), scaleRef),
      );
    }
    engine.ingest(columns);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(20));

    const spikeTs = BASE_TS + 32 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(spikeTs), 3400.7)).toBeNull();
  });

  it('falls back to the column reference after clear', () => {
    const engine = engineOn(400);
    const columns: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      const scaleRef = i < 32 ? 20 : 109;
      columns.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), scaleRef),
      );
    }
    engine.ingest(columns);
    engine.clear();

    const ts = BASE_TS + 200 * COLUMN_PERIOD_MS;
    engine.ingest([columnAt(ts, new Map([[34_007, [10, 0]]]), 109)]);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(20));

    expect(engine.sampleAt(insideBucketOf(ts), 3400.7)).toBeNull();
  });

  it('holds the boundary on a 10 percent move', () => {
    // The threshold is the readout for WHICH denominator is in force, so it has
    // to separate the two candidate shares. Held ring ref 20 gives 10/20 = 50%,
    // the mutant that recomputes gives 10/22 = 45.45%, and W3's fade band means
    // the cut is now level minus 15% of it. 56 cuts at 47.6, which sits between
    // them; the 48 this arm shipped with cuts at 40.8, which sits under both and
    // let the mutant live. Council A1, and literals rather than FILTER_BAND
    // because the assertion would otherwise move with the thing it measures.
    const engine = engineOn(400);
    const first: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 20; i += 1) {
      first.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 20),
      );
    }
    engine.ingest(first);
    const second: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      second.push(
        columnAt(BASE_TS + (20 + i) * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 22),
      );
    }
    engine.ingest(second);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(56));

    const spikeTs = BASE_TS + 20 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(spikeTs), 3400.7)?.bid).toBe(10);
  });

  it('moves the boundary on a 50 percent move', () => {
    const engine = engineOn(400);
    const first: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 20; i += 1) {
      first.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 20),
      );
    }
    engine.ingest(first);
    const second: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 40; i += 1) {
      second.push(
        columnAt(BASE_TS + (20 + i) * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 22),
      );
    }
    engine.ingest(second);
    const third: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 80; i += 1) {
      third.push(
        columnAt(BASE_TS + (60 + i) * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 30),
      );
    }
    engine.ingest(third);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(40));

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();
  });

  it('holds the reference through the twentieth arrival', () => {
    // The cadence was unpinned in both directions: REF_EVERY_COLUMNS 20 to 1
    // left all six arms green, because every one of them ingests its columns in
    // a single batch and a batch refreshes once whatever the constant says.
    //
    // This arm and the next are the pair. Twenty arrivals is one short of the
    // boundary, so the reference is still the 20 the first column seeded and
    // 10 of it is 50 percent, above the 35 the trader set. Refreshing sooner
    // moves it to 109 and hides the level.
    const engine = engineOn(400);
    arriveSingly(engine, 20);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(35));

    const lastTs = BASE_TS + 19 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(lastTs), 3400.7)?.bid).toBe(10);
  });

  it('refreshes on the twenty first, so the reference cannot stick', () => {
    // The other half. A cadence stretched past 20 never picks the move up at
    // all, and the map keeps dividing by a denominator the tape left behind.
    const engine = engineOn(400);
    arriveSingly(engine, 21);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(35));

    const lastTs = BASE_TS + 20 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(lastTs), 3400.7)).toBeNull();
  });

  it('takes no denominator from a column that has no book', () => {
    // A no-mid frame carries `scale_ref = 1` on the wire, because there was no
    // book to take a p99 of and the encoder packs a literal (column.py). It is
    // a placeholder, not a measurement, and averaging it in makes the ring
    // denominator 1 the moment those frames are the majority. Every real level
    // then divides by 1, saturates the shader, and walks straight through
    // whatever percent filter the trader set.
    //
    // Thirty-two empty frames then eight real ones is a book that went away and
    // came back, which is the ordinary shape of a thin overnight session, so
    // this is the case the widened band exists to draw.
    const engine = engineOn(400);
    const columns: HeatmapHistoryColumn[] = [];
    for (let i = 0; i < 32; i += 1) {
      columns.push(columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map(), 1, FLAG_NO_MID));
    }
    for (let i = 32; i < 40; i += 1) {
      columns.push(
        columnAt(BASE_TS + i * COLUMN_PERIOD_MS, new Map([[34_007, [10, 0]]]), 1000),
      );
    }
    engine.ingest(columns);
    engine.setPriceWindow(WINDOW);
    engine.setStyle(percentStyle(20));

    // 10 against the real 1,000 is 1%, well under the 20 the trader asked for.
    // Against the placeholder it is 1,000%, so the level is painted at full
    // intensity and named on hover, which is the ES complaint exactly: a book
    // that is lit end to end.
    const resumedTs = BASE_TS + 32 * COLUMN_PERIOD_MS;
    expect(engine.sampleAt(insideBucketOf(resumedTs), 3400.7)).toBeNull();
  });
});
