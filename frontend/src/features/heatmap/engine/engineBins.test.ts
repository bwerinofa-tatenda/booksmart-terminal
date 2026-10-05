import { describe, expect, it } from 'vitest';

import { FLAG_UNSEEDED, type Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from './HeatmapEngine';
import { BAND_ROWS } from './reDerive';
import { COLUMN_PERIOD_MS } from './ring';

/**
 * The zoom-driven price bin, pinned on the CPU side of a GPU decision.
 *
 * The bin is a shader uniform, so the pixels it changes are only reachable
 * through the headless gate. What is reachable here is the pair of numbers the
 * engine hands the shader and the sample the hover reads back, and those two
 * have to agree: `sampleAt` reports the tick the pixel drew, so a bin that
 * disagreed with the uniform would put a readout on a row it did not colour.
 */

const BASE_TS = 1_800_000_000_000;
const TICK = 0.1;
/** `base_tick = mid_tick - row_count / 2`, so the band is [34000, 36048). */
const BASE_TICK = 34_000;
const MID_TICK = BASE_TICK + BAND_ROWS / 2;
/** One column centres the texture, leaving 1,024 spare rows below its band. */
const VIEWPORT_BASE = 32_976;

type Level = readonly [bid: number, ask: number];

function columnAt(
  ts: number,
  levels: ReadonlyMap<number, Level> = new Map(),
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
    scale_ref: 1000,
    mid_tick: MID_TICK,
    level_count: levels.size,
    dropped: 0,
    tier: 1,
    source_count: 1,
  };
  return { ts, header, dense };
}

/**
 * An engine whose canvas reports a CSS height, which jsdom otherwise leaves 0.
 *
 * The height is what the bin is computed from, so a test that did not set it
 * would be measuring the fallback rather than the arithmetic.
 */
function engineOn(heightPx: number): HeatmapEngine {
  const canvas = document.createElement('canvas');
  Object.defineProperty(canvas, 'clientHeight', { value: heightPx });
  return new HeatmapEngine(canvas);
}

/** Inside the bucket whose CLOSE is `ts`, which is how a column is keyed. */
const insideBucketOf = (ts: number): number => ts - COLUMN_PERIOD_MS / 2;

describe('HeatmapEngine.binRows', () => {
  it('draws one tick per row while a tick clears the four-pixel floor', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    // 100 ticks over 400 px is 4 px each, exactly the floor.
    expect(engine.binRows).toBe(1);
  });

  it('merges ticks as the pane zooms out, so a row never goes under the floor', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3500, tickSize: TICK });

    // 1,000 ticks over 400 px is 0.4 px each, so ten of them make a 4 px row.
    expect(engine.binRows).toBe(10);
  });

  it('stops at the ceiling that bounds the shader loop', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 7496, tickSize: TICK });

    // 40,960 ticks would want 410 rows aggregated. The loop is bounded at 64.
    expect(engine.binRows).toBe(64);
  });

  it('bins the whole-texture default too, which is what /dev/heatmap drives', () => {
    // No price window, so the shader spreads all 4,096 texture rows over the
    // pane and 40 of every 41 rows are unreachable. The headless gate runs in
    // exactly this mode, so it bins as well; the plan's premise that the gate
    // always sees a bin of 1 does not hold.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);

    expect(engine.binRows).toBe(41);
  });

  it('falls back to a single tick on a pane with no height', () => {
    // A detached or unmounted canvas. Left to divide by zero the bin would go
    // to the ceiling, which paints a 64-tick block on the first frame after a
    // mount.
    const engine = engineOn(0);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    expect(engine.binRows).toBe(1);
  });
});

describe('HeatmapEngine.binPhase', () => {
  it('anchors the shader bin on absolute ticks, not on the texture', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3500, tickSize: TICK });

    // The shader takes `binStart = row - ((row + phase) % binRows)`, and row r
    // is absolute tick VIEWPORT_BASE + r. A bin boundary therefore has to land
    // on tick 34,000, which is row 1,024: (1024 + 6) % 10 is 0.
    expect(engine.binPhase).toBe(6);
    expect((BASE_TICK - VIEWPORT_BASE + engine.binPhase) % engine.binRows).toBe(0);
  });

  it('is zero while every tick keeps its own row', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS)]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    expect(engine.binPhase).toBe(0);
  });
});

describe('HeatmapEngine.sampleAt', () => {
  const window = { loPrice: 3400, hiPrice: 3500, tickSize: TICK };

  it('has nothing to report before a column has landed', () => {
    const engine = engineOn(400);
    engine.setPriceWindow(window);

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.2)).toBeNull();
  });

  it('has no tick size without a price window, so it reports nothing', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();
  });

  it('reports nothing where the ring holds no column', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);
    engine.setPriceWindow(window);

    expect(engine.sampleAt(insideBucketOf(BASE_TS + COLUMN_PERIOD_MS), 3400.7)).toBeNull();
  });

  it('reports nothing for a column the shader paints without reading a book', () => {
    // An unseeded column is drawn from its metadata alone, so its rows are
    // zeros the hover must not read as an empty book at that price.
    const engine = engineOn(400);
    const levels = new Map([[34_007, [100, 900] as Level]]);
    engine.ingest([
      columnAt(BASE_TS, levels),
      columnAt(BASE_TS + COLUMN_PERIOD_MS, levels, FLAG_UNSEEDED),
    ]);
    engine.setPriceWindow(window);

    expect(engine.sampleAt(insideBucketOf(BASE_TS + COLUMN_PERIOD_MS), 3400.7)).toBeNull();
  });

  it('reports the tick under the pointer while each tick has its own row', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 3400.7);

    expect(sample).not.toBeNull();
    expect(sample?.bid).toBe(100);
    expect(sample?.ask).toBe(900);
    expect(sample?.price).toBeCloseTo(3400.7, 9);
    // A bin of one tick is its own extent, which is what lets the readout drop
    // the range entirely.
    expect(sample?.binLo).toBeCloseTo(3400.7, 9);
    expect(sample?.binHi).toBeCloseTo(3400.7, 9);
  });

  it('resolves the pointer the way the shader does, from a price between two ticks', () => {
    // The shader floors `price / tickSize`; every arm above hovers on a tick
    // centre, where floor and round agree. 3400.75 is inside tick 34,007 and
    // rounds to the empty 34,008, so the readout blanks over a coloured row.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 3400.75);

    expect(sample?.bid).toBe(100);
    expect(sample?.ask).toBe(900);
    expect(sample?.price).toBeCloseTo(3400.7, 9);
  });

  it('reports the largest tick in the bin, which is the one the pixel drew', () => {
    // The aggregate is MAX rather than SUM, so the pixel is as hot as its
    // hottest tick and the hover has to name that tick. Ticks 34,000 to 34,009
    // are one bin; 34,007 carries 1,000 against 34,003's 500.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map<number, Level>([
      [34_003, [500, 0]],
      [34_007, [100, 900]],
    ]))]);
    engine.setPriceWindow(window);

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 3400.2);

    expect(sample?.bid).toBe(100);
    expect(sample?.ask).toBe(900);
    expect(sample?.price).toBeCloseTo(3400.7, 9);
    expect(sample?.binLo).toBeCloseTo(3400.0, 9);
    expect(sample?.binHi).toBeCloseTo(3400.9, 9);
  });

  /**
   * The volume filter paints a bin below the threshold `uGround`, so nothing
   * from a book is drawn there and the docstring's `null` promise covers it.
   * The fixture's `scale_ref` is 1,000, so a 100-lot level is 10 per cent of
   * the ramp and the percent arms bracket it either side of that.
   */
  it('reports nothing for a bin the volume filter has painted out', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'percent', level: 20 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();
  });

  it('still reports a bin the filter leaves on screen', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'percent', level: 5 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(100);
  });

  it('measures the contract filter against the raw size, the way the shader does', () => {
    // Percent is compared against `t * 100` and contracts against the size
    // itself, so a unit read in the wrong scale hides or shows the wrong rows.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });

    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'contracts', level: 500 },
    });
    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();

    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'contracts', level: 50 },
    });
    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(100);
  });

  /**
   * On the threshold itself, which is the one value where `<` and `<=` differ and
   * the only thing a boundary is. The shader compares strictly, so a bin sitting
   * exactly at the level is painted and the hover has to name it; the arms above
   * bracket the threshold and pass under either comparison.
   *
   * Both numbers are exact in IEEE754 rather than nearly so: 250 against the
   * fixture's 1,000 scale_ref is a `t` of 0.25 and a percent of exactly 25, and a
   * contract level equal to the size compares two integers.
   */
  it('reports a bin whose share sits exactly on the percent threshold', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [250, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'percent', level: 25 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(250);
  });

  it('reports a bin whose size sits exactly on the contract threshold', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'contracts', level: 100 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(100);
  });

  it('hides a bin sitting exactly on the fade band lower edge', () => {
    // Council A4, Codex. The shader is `smoothstep(85.0, 100.0, size)`, which is
    // exactly 0.0 at 85, so that bin is painted pure ground; a hover naming it
    // reports a level nothing drew. Contracts, deliberately: every number here
    // is an exact integer, so this is a real off-by-one and not the float
    // disagreement the percent boundary has.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [85, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'contracts', level: 100 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();
  });

  it('reports a bin one contract above the fade band lower edge', () => {
    // The positive control for the arm above. Hiding on `<=` alone could be a
    // panel that hides everything under the threshold, which is the pre-W3
    // hard cut and would take the whole fade band with it.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [86, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'contracts', level: 100 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(86);
  });

  it('reports a bin inside the filter fade band', () => {
    // W3 red: 200 of 1000 is 20%, inside [18.7, 22] at level 22, so the
    // partly drawn level must be reported. Literals, not FILTER_BAND,
    // which the assertion would otherwise be computed from. Fails red.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [200, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'percent', level: 22 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)?.bid).toBe(200);
  });

  it('reports nothing for a bin below the filter fade band', () => {
    // Guard: 20% sits below the lower edge 21.25 at level 25, so the level
    // stays hidden. Passes red and must keep passing green; it stops the
    // green half widening the band too far.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [200, 0] as Level]]))]);
    engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
    engine.setStyle({
      palette: 'thermal',
      lightMode: false,
      exposure: 1,
      gamma: 1,
      filter: { unit: 'percent', level: 25 },
    });

    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3400.7)).toBeNull();
  });

  it('reports nothing where the whole bin is empty', () => {
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);
    engine.setPriceWindow(window);

    // Ticks 34,010 to 34,019, all zero, one bin above the level.
    expect(engine.sampleAt(insideBucketOf(BASE_TS), 3401.2)).toBeNull();
  });

  it('skips the rows the column has no band for', () => {
    // The band runs [34000, 36048) and this bin runs to 36,049, so two of its
    // ten rows are off the end of the column. `ring.read` hands out a subarray,
    // so reading one is undefined rather than the next column's book.
    //
    // This sampled 3502.0 and said the band ended at 35,024, which was the
    // 1,024-row figure and left the whole bin inside the band after W5. Note
    // what the arm can and cannot do: past the end there is nothing to find, so
    // the bound is only got wrong by cutting it SHORT, and the arm for that is
    // the ask above the mid in engineBandWidth.test.ts.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map<number, Level>([
      [36_044, [3, 4]],
      [36_046, [1, 1]],
    ]))]);
    engine.setPriceWindow({ loPrice: 3450, hiPrice: 3550, tickSize: TICK });

    const sample = engine.sampleAt(insideBucketOf(BASE_TS), 3604.8);

    expect(sample?.bid).toBe(3);
    expect(sample?.ask).toBe(4);
    expect(sample?.price).toBeCloseTo(3604.4, 9);
  });

  it('keeps the bin where it is when the pane pans by a tick', () => {
    // The bin is cut on absolute ticks, so panning must not re-cut it. Cut it
    // on the pane instead and the same price falls in a different bin every
    // frame, which is the flicker this anchoring exists to prevent.
    const engine = engineOn(400);
    engine.ingest([columnAt(BASE_TS, new Map<number, Level>([
      [34_003, [500, 0]],
      [34_007, [100, 900]],
    ]))]);

    engine.setPriceWindow(window);
    const before = engine.sampleAt(insideBucketOf(BASE_TS), 3400.2);
    engine.setPriceWindow({ loPrice: 3400.1, hiPrice: 3500.1, tickSize: TICK });
    const after = engine.sampleAt(insideBucketOf(BASE_TS), 3400.2);

    expect(before?.price).toBeCloseTo(3400.7, 9);
    expect(after?.price).toBeCloseTo(before?.price ?? 0, 9);
    expect(after?.binLo).toBeCloseTo(before?.binLo ?? 0, 9);
    expect(after?.binHi).toBeCloseTo(before?.binHi ?? 0, 9);
  });

  describe('after the newest column (D629)', () => {
    const later = insideBucketOf(BASE_TS + 3 * COLUMN_PERIOD_MS);

    function held(): HeatmapEngine {
      const engine = engineOn(400);
      engine.ingest([columnAt(BASE_TS, new Map([[34_007, [100, 900] as Level]]))]);
      engine.setPriceWindow({ loPrice: 3400, hiPrice: 3410, tickSize: TICK });
      return engine;
    }

    it('reads the newest column while the hold reaches it', () => {
      const engine = held();
      // The column answers at its own time, so a later `null` is the hold's doing.
      const own = engine.sampleAt(insideBucketOf(BASE_TS), 3400.7);
      expect(own).not.toBeNull();

      const sample = engine.sampleAt(later, 3400.7, BASE_TS);
      expect(sample).toEqual(own);
    });

    it('reports nothing without a holdFromMs', () => {
      expect(held().sampleAt(later, 3400.7)).toBeNull();
    });

    it('reports nothing when the newest column closed before the hold began', () => {
      expect(held().sampleAt(later, 3400.7, BASE_TS + 1)).toBeNull();
    });
  });
});
