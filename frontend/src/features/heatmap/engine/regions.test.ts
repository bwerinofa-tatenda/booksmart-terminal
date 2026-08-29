import { describe, expect, it, vi } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { COLUMN_ROWS } from './reDerive';

/**
 * Step 1.5.2: the engine's CPU half of drawing one window per bar run.
 *
 * Two of the four changes are reachable without a GPU and are pinned here:
 * `clear`, which the fetch loop calls before every reply, and the backwards
 * guard, which keeps a late column out of `ring.write` (`ring.ts:118`), where
 * it wipes every slot and leaves `firstAbsIdx` above `lastAbsIdx`.
 *
 * The other two are the shader's origin uniform and the per-region loop.
 * jsdom returns null from `getContext('webgl2')` (D349), so `draw` returns at
 * its first guard here and no assertion in this file can reach either one. The
 * two `draw` arms below say so rather than pretending otherwise; the
 * instrument that sees them is the two-region phase in
 * `scripts/headless-heatmap.mjs`.
 *
 * Staged the way 1.4a was: `clear` ships as an empty body and
 * `droppedBackwards` as a counter nothing increments, so each arm fails on a
 * count rather than on a missing method.
 */

const PERIOD = 100;

function columnAt(ts: number): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    epoch_ms: ts,
    base_tick: 20_000,
    row_count: COLUMN_ROWS,
    scale_ref: 200,
    mid_tick: 20_512,
    level_count: 0,
    dropped: 0,
    tier: 0,
    source_count: 1,
  };
  return { ts, header, dense: new Uint16Array(COLUMN_ROWS * 2).fill(7) };
}

/** An engine on a 100 ms grid holding a column at each of `stamps`. */
function engineWith(...stamps: number[]): HeatmapEngine {
  const engine = new HeatmapEngine();
  engine.setColumnPeriod(PERIOD);
  engine.ingest(stamps.map(columnAt));
  return engine;
}

describe('HeatmapEngine.clear', () => {
  it('empties the engine', () => {
    const engine = engineWith(1000, 1100, 1200);
    expect(engine.columnCount).toBe(3);
    engine.clear();
    expect(engine.columnCount).toBe(0);
  });

  it('keeps the grid period, which is what separates it from a re-base', () => {
    // The fetch loop clears on every reply and re-bases only when the tier
    // moved. A clear that reset the period would put the next page on 50 ms.
    const engine = engineWith(1000, 1100);
    engine.clear();
    expect(engine.columnPeriodMs).toBe(PERIOD);
  });

  it('lets the next column land on the cleared grid', () => {
    // `columnCount` reads two fields. This reads the ring, which a clear that
    // only nulled the two indices would leave holding its old generations.
    const engine = engineWith(1000, 1100, 1200);
    engine.clear();
    engine.ingest([columnAt(1100)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.tsAt(0)).toBe(1100);
  });

  it('is what setColumnPeriod clears through', () => {
    const engine = engineWith(1000, 1100);
    const spy = vi.spyOn(engine, 'clear');
    engine.setColumnPeriod(4_000);
    expect(spy).toHaveBeenCalledTimes(1);
  });

  it('is not called when the period has not moved', () => {
    // Control on the arm above, and the one D461's lesson applies to: a setter
    // clearing unconditionally would empty the ring on every ingested page.
    const engine = engineWith(1000, 1100);
    const spy = vi.spyOn(engine, 'clear');
    engine.setColumnPeriod(PERIOD);
    expect(spy).not.toHaveBeenCalled();
  });
});

describe('HeatmapEngine backwards guard', () => {
  it('drops a backwards column and keeps what the ring holds', () => {
    const engine = engineWith(1000, 1100);
    engine.ingest([columnAt(500)]);
    expect(engine.columnCount).toBe(2);
    expect(engine.droppedBackwards).toBe(1);
  });

  it('keeps the two it held readable, not merely counted', () => {
    // `columnCount` is derived from two indices, and the wipe this guard exists
    // to prevent moves both of them. `tsAt` answers NaN for a wiped slot.
    const engine = engineWith(1000, 1100);
    engine.ingest([columnAt(500)]);
    expect(engine.tsAt(0)).toBe(1000);
    expect(engine.tsAt(1)).toBe(1100);
  });

  it('does not drop a column that overwrites the newest bucket', () => {
    // The live path: at a coarse tier every 50 ms column falls in the bucket
    // already held, and dropping those would freeze the right edge. A ts is a
    // bucket CLOSE, so the pair sharing bucket 9 at this period is 950 and 1000.
    const engine = engineWith(950);
    engine.ingest([columnAt(1000)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.droppedBackwards).toBe(0);
    expect(engine.tsAt(0)).toBe(1000);
  });

  it('does not drop the first column of a fresh engine', () => {
    // Control: with no newest index there is nothing to be behind.
    const engine = engineWith(1000);
    expect(engine.columnCount).toBe(1);
    expect(engine.droppedBackwards).toBe(0);
  });

  it('takes a column behind the newest after a clear', () => {
    // Control, and the pair to the guard: history for an earlier window is
    // exactly a backwards page, so the fetch loop clears first and the guard
    // must not then refuse the reply.
    const engine = engineWith(1000, 1100);
    engine.clear();
    engine.ingest([columnAt(500)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.tsAt(0)).toBe(500);
  });
});

describe('HeatmapEngine.draw regions, under jsdom', () => {
  // The DOCUMENTED GAP, stated rather than dressed up. jsdom has no WebGL2, so
  // `draw` returns at its context guard whatever it is passed and nothing here
  // reaches the loop, the origin uniform or the clear. The same property with a
  // context is asserted in the headless gate's phase 5, which is the instrument
  // that can see all four.
  it('leaves the held window alone, with regions', () => {
    const engine = engineWith(1000, 1100);
    engine.setWindow({ fromMs: 1000, toMs: 1200 });
    const before = engine.view;
    engine.draw([{ x0: 0, x1: 100, fromMs: 5000, toMs: 6000 }]);
    expect(engine.view).toEqual(before);
  });

  it('leaves the held window alone, with no regions', () => {
    const engine = engineWith(1000, 1100);
    engine.setWindow({ fromMs: 1000, toMs: 1200 });
    const before = engine.view;
    engine.draw();
    expect(engine.view).toEqual(before);
  });
});
