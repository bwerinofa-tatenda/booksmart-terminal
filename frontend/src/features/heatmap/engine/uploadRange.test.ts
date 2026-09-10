import { describe, expect, it } from 'vitest';
import { FLAG_SUSPECT, FLAG_UNCONFIRMED, FLAG_UNSEEDED } from '../bkh2';
import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { COLUMN_PERIOD_MS, ColumnRing } from './ring';
import { TREATMENT_CODE } from './renderState';
import { uploadRange, type ColumnGl } from './uploadRange';

/**
 * Step 3.3c of `docs/heatmap-poc-plan.md`, the half of it that is not GPU.
 *
 * 3.3a decides WHEN the texture is rebuilt and 3.3b decides WHAT one slot
 * means. Neither of them walks a range, and walking a range is where the three
 * pieces meet: the ring answers for each 50 ms grid slot, `columnTreatment`
 * decides whether it is drawn at all, and `mapColumnIntoScratch` places
 * whatever came back. A defect in the walk shows up as history drawn one
 * column to the left, or as a hole rendered from the slot next to it, and no
 * unit below this level can see either.
 *
 * The second output is the per-column metadata, and it is here rather than in a
 * module of its own because M5's argument is that these two facts about a slot
 * drift apart when they are written in two places. Raw sizes go in the texture
 * and normalisation is one uniform, so a `scale_ref` recompute every 10 s
 * re-colours the whole two-minute history unless each column carries its own.
 *
 * D440 turned the texture on its side, so a slot is a texture ROW and the whole
 * range goes up in one call. Every arm therefore reads one upload and slices it
 * by slot, where it used to read one upload per slot.
 *
 * The sizes are small on purpose. `CAPACITY` is 4 rather than 2,400 so a wrap
 * is four columns away instead of two minutes, and `BASE` is chosen so that
 * `BASE % CAPACITY` is 0, which makes every expected texture row a literal
 * rather than a restatement of the arithmetic under test.
 */

const ROW_COUNT = 4;
const TEX_ROWS = 8;
const CAPACITY = 4;

/** Divisible by `CAPACITY`, so slot indices read 0, 1, 2, 3, 0. */
const BASE = 34_000_000_000;

/** Matches `columnAt`'s own `price_per_row`, so a tick offset and a row offset
 *  are the same number in every arm. `engineQuantum.test.ts` drives the case
 *  where they are not. */
const Q = 1;

/** A real context has to satisfy the seam. Compile-time only; the engine passes one. */
const satisfiesRealContext: (gl: WebGL2RenderingContext) => ColumnGl = (gl) => gl;
void satisfiesRealContext;

interface Upload {
  xoffset: number;
  yoffset: number;
  height: number;
  width: number;
  /** A copy, as `[bid, ask]` per texel. The uploads view one staging buffer, so
   * a live view of it would show every arm the LAST state rather than its own. */
  snapshot: number[][];
}

function stubGl(): ColumnGl & { uploads: Upload[] } {
  const uploads: Upload[] = [];
  return {
    TEXTURE_2D: 0x0de1,
    RG_INTEGER: 0x8228,
    UNSIGNED_SHORT: 0x1403,
    uploads,
    texSubImage2D(
      _target: number,
      _level: number,
      xoffset: number,
      yoffset: number,
      width: number,
      height: number,
      _format: number,
      _type: number,
      pixels: ArrayBufferView | null,
    ): void {
      const view = pixels as Uint16Array;
      const snapshot: number[][] = [];
      for (let texel = 0; texel * 2 < view.length; texel += 1) {
        snapshot.push([view[texel * 2], view[texel * 2 + 1]]);
      }
      uploads.push({ xoffset, yoffset, width, height, snapshot });
    },
  };
}

/** The `nth` slot row of an upload, counted from the upload's own `yoffset`. */
function slotRow(up: Upload, nth: number): number[][] {
  return up.snapshot.slice(nth * TEX_ROWS, (nth + 1) * TEX_ROWS);
}

/** A column's ts is its bucket CLOSE, so the one indexing to `absIdx` is one period later. */
const closeOf = (absIdx: number) => (absIdx + 1) * COLUMN_PERIOD_MS;

/** A column whose payload identifies its own rows, so a shift in placement shows. */
function columnAt(
  absIdx: number,
  { flags = 0, scaleRef = 200, baseTick = 20_000 } = {},
): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: closeOf(absIdx),
    base_tick: baseTick,
    row_count: ROW_COUNT,
    scale_ref: scaleRef,
    mid_tick: baseTick + 2,
    level_count: 0,
    dropped: 0,
    tier: 4,
    source_count: 1,
  };
  const dense = new Uint16Array(ROW_COUNT * 2);
  for (let row = 0; row < ROW_COUNT; row += 1) {
    dense[row * 2] = 10 + row;
    dense[row * 2 + 1] = 50 + row;
  }
  return { ts: header.epoch_ms, header, dense };
}

function ringWith(...columns: HeatmapHistoryColumn[]): ColumnRing {
  const ring = new ColumnRing({ capacity: CAPACITY, rowCount: ROW_COUNT });
  for (const column of columns) {
    ring.write(column);
  }
  return ring;
}

function staging() {
  return {
    meta: new Uint16Array(CAPACITY * 2),
    book: new Uint16Array(CAPACITY * TEX_ROWS * 2),
  };
}

/** The metadata for one texture row, as `[scale_ref, treatment code]`. */
function metaAt(meta: Uint16Array, slotIndex: number): number[] {
  return [meta[slotIndex * 2], meta[slotIndex * 2 + 1]];
}

/** What `columnAt` places at a viewport base equal to its own, and a blank. */
const PAYLOAD = [
  [10, 50],
  [11, 51],
  [12, 52],
  [13, 53],
];
const BLANK = [0, 0];
const PLACED = [...PAYLOAD, BLANK, BLANK, BLANK, BLANK];
const EMPTY_ROW = [BLANK, BLANK, BLANK, BLANK, BLANK, BLANK, BLANK, BLANK];

describe('uploadRange', () => {
  it('arm 1: a grid slot the ring never received uploads nothing and is a scar', () => {
    const gl = stubGl();
    const store = staging();

    const treatments = uploadRange(gl, ringWith(), { first: BASE, last: BASE }, 20_000, Q, store);

    expect(treatments).toEqual(['scar']);
    // Nothing in the range carries a book, so there is nothing to send. The
    // scar is painted from the metadata, which is uploaded by the caller.
    expect(gl.uploads).toHaveLength(0);
    // A hole has no column, so it has no scale_ref of its own to record.
    expect(metaAt(store.meta, 0)).toEqual([0, TREATMENT_CODE.scar]);
  });

  it('arm 2: every column in the range lands in its own texture row', () => {
    const gl = stubGl();
    const store = staging();
    const ring = ringWith(columnAt(BASE), columnAt(BASE + 1), columnAt(BASE + 2));

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, Q, store);

    expect(treatments).toEqual(['normal', 'normal', 'normal']);
    expect(gl.uploads).toHaveLength(1);
    expect(gl.uploads[0]).toMatchObject({
      xoffset: 0,
      yoffset: 0,
      width: TEX_ROWS,
      height: 3,
    });
    for (let nth = 0; nth < 3; nth += 1) {
      expect(slotRow(gl.uploads[0], nth)).toEqual(PLACED);
    }
  });

  it('arm 3: a hole between two columns is a scar and its neighbours still upload', () => {
    const gl = stubGl();
    const store = staging();
    // BASE + 1 is never written, and the jump to BASE + 2 is shorter than the
    // capacity, so nothing is refilled and BASE survives to be asked for.
    const ring = ringWith(columnAt(BASE), columnAt(BASE + 2));

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, Q, store);

    expect(treatments).toEqual(['normal', 'scar', 'normal']);
    expect(gl.uploads).toHaveLength(1);
    expect(gl.uploads[0]).toMatchObject({ yoffset: 0, height: 3 });
    // The middle slot is skipped, not shifted: the third column must still land
    // in texture row 2 and not slide up into the gap.
    expect(slotRow(gl.uploads[0], 0)).toEqual(PLACED);
    expect(slotRow(gl.uploads[0], 1)).toEqual(EMPTY_ROW);
    expect(slotRow(gl.uploads[0], 2)).toEqual(PLACED);
  });

  it('arm 4: placement reads the viewport base, so the same column moves with it', () => {
    const ring = ringWith(columnAt(BASE, { baseTick: 20_000 }));

    const flush = stubGl();
    uploadRange(flush, ring, { first: BASE, last: BASE }, 20_000, Q, staging());
    // Premise, and it is what makes the comparison below a comparison rather
    // than a read of nothing: exactly one column was uploaded each time.
    expect(flush.uploads).toHaveLength(1);
    expect(flush.uploads[0]).toMatchObject({ height: 1 });
    expect(flush.uploads[0].snapshot).toEqual(PLACED);

    // The viewport base three ticks below the column's own, so the column
    // starts three rows along the texture and nothing else about it changes.
    const shifted = stubGl();
    uploadRange(shifted, ring, { first: BASE, last: BASE }, 19_997, Q, staging());
    expect(shifted.uploads).toHaveLength(1);
    expect(shifted.uploads[0].snapshot).toEqual([BLANK, BLANK, BLANK, ...PAYLOAD, BLANK]);

    // Hard against the top of the band, so the run ends on the slot's LAST
    // texture row. Nothing else here reaches that row, and a slot view short
    // by a texel stays invisible until a column lands on the edge.
    const topped = stubGl();
    uploadRange(topped, ring, { first: BASE, last: BASE }, 19_996, Q, staging());
    expect(topped.uploads).toHaveLength(1);
    expect(topped.uploads[0].snapshot).toEqual([BLANK, BLANK, BLANK, BLANK, ...PAYLOAD]);
  });

  it('arm 5: each column takes its own treatment from its own flags', () => {
    const gl = stubGl();
    const store = staging();
    const ring = ringWith(
      columnAt(BASE),
      columnAt(BASE + 1, { flags: FLAG_UNCONFIRMED }),
      columnAt(BASE + 2, { flags: FLAG_SUSPECT }),
      columnAt(BASE + 3, { flags: FLAG_UNSEEDED }),
    );

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 3 }, 20_000, Q, store);

    expect(treatments).toEqual(['normal', 'unconfirmed', 'unconfirmed', 'empty']);
    // A distrusted column still carries its book, so it reaches the texture
    // with rows in it and the shader dims it. Only the unseeded one is
    // cleared, because the batch sends it either way and a stale generation
    // under an empty treatment is a book waiting to be drawn.
    expect(gl.uploads).toHaveLength(1);
    expect(slotRow(gl.uploads[0], 0)).toEqual(PLACED);
    expect(slotRow(gl.uploads[0], 1)).toEqual(PLACED);
    expect(slotRow(gl.uploads[0], 2)).toEqual(PLACED);
    expect(slotRow(gl.uploads[0], 3)).toEqual(EMPTY_ROW);
    expect(metaAt(store.meta, 2)).toEqual([200, TREATMENT_CODE.unconfirmed]);
    expect(metaAt(store.meta, 3)).toEqual([200, TREATMENT_CODE.empty]);
  });

  it('arm 6: the texture row wraps with the ring, so a range can cross the seam', () => {
    const gl = stubGl();
    const ring = ringWith(columnAt(BASE + 3), columnAt(BASE + 4));

    uploadRange(gl, ring, { first: BASE + 3, last: BASE + 4 }, 20_000, Q, staging());

    // Four slots, so BASE + 4 is back at texture row 0. A run that let the
    // index carry on past the capacity would write outside the texture and the
    // driver would drop it silently, so a wrapping run goes up whole.
    expect(gl.uploads).toHaveLength(1);
    expect(gl.uploads[0]).toMatchObject({
      xoffset: 0,
      yoffset: 0,
      width: TEX_ROWS,
      height: CAPACITY,
    });
    expect(slotRow(gl.uploads[0], 3)).toEqual(PLACED);
    expect(slotRow(gl.uploads[0], 0)).toEqual(PLACED);
  });

  it('arm 7: the metadata carries each column its own scale_ref', () => {
    const gl = stubGl();
    const store = staging();
    const ring = ringWith(
      columnAt(BASE, { scaleRef: 200 }),
      columnAt(BASE + 1, { scaleRef: 640 }),
      columnAt(BASE + 2, { scaleRef: 1_075 }),
    );

    uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, Q, store);

    // M5: the texture holds raw sizes, so normalisation is one number. Taken
    // from the current column it would re-colour the whole two-minute history
    // every time the p99 moves, which is every 10 s.
    expect(metaAt(store.meta, 0)).toEqual([200, TREATMENT_CODE.normal]);
    expect(metaAt(store.meta, 1)).toEqual([640, TREATMENT_CODE.normal]);
    expect(metaAt(store.meta, 2)).toEqual([1_075, TREATMENT_CODE.normal]);
  });

  // D440. The two arms below pin the upload SHAPE, which is what makes D17's
  // re-derive affordable. Measured on Intel Iris Xe: the same 19.7 MB costs
  // 48.20 ms as 2,400 calls of 1 by 2048 and 15.20 ms as one call for the
  // ring, and batching on the old orientation pays a 49.90 ms transpose that
  // hands the saving straight back. So a column has to BE a texture row.
  it('arm 8: a rebuild of the whole ring is one upload, not one per column', () => {
    const gl = stubGl();
    const ring = ringWith(
      columnAt(BASE),
      columnAt(BASE + 1),
      columnAt(BASE + 2),
      columnAt(BASE + 3),
    );

    uploadRange(gl, ring, { first: BASE, last: BASE + CAPACITY - 1 }, 20_000, Q, staging());

    expect(gl.uploads).toHaveLength(1);
    expect(gl.uploads[0]).toMatchObject({
      xoffset: 0,
      yoffset: 0,
      width: TEX_ROWS,
      height: CAPACITY,
    });
  });

  it('arm 9: one column is a contiguous texture row, not a one-pixel-wide strip', () => {
    const gl = stubGl();
    const ring = ringWith(columnAt(BASE + 2));

    uploadRange(gl, ring, { first: BASE + 2, last: BASE + 2 }, 20_000, Q, staging());

    // Slot 2 of 4, so the column is row 2 and spans the full texture width.
    // The old orientation had this the other way round, at xoffset 2 by one
    // pixel wide, which is the shape that costs 25.4 us a call.
    expect(gl.uploads).toHaveLength(1);
    expect(gl.uploads[0]).toMatchObject({
      xoffset: 0,
      yoffset: 2,
      width: TEX_ROWS,
      height: 1,
    });
  });

  it('arm 10: a slot that stops carrying a book is cleared, not left to the last one', () => {
    const gl = stubGl();
    // One staging across both calls, which is what the engine holds: the book
    // buffer is the texture's mirror and outlives any single range.
    const store = staging();

    const pair = { first: BASE + 1, last: BASE + 2 };

    uploadRange(gl, ringWith(columnAt(BASE + 2)), pair, 20_000, Q, store);
    expect(slotRow(gl.uploads[0], 1)).toEqual(PLACED);

    // The same two slots, with the book now in the first and the second a hole.
    // Before the batch, a hole uploaded nothing and the stale rows under it were
    // never sampled. Now they go up with the run, so leaving them would send a
    // two-minute-old book under a scar and it would draw the moment the slot is
    // reclassified.
    uploadRange(gl, ringWith(columnAt(BASE + 1)), pair, 20_000, Q, store);

    expect(gl.uploads).toHaveLength(2);
    expect(slotRow(gl.uploads[1], 0)).toEqual(PLACED);
    expect(slotRow(gl.uploads[1], 1)).toEqual(EMPTY_ROW);
  });

  it('arm 11: a wrapping range carries slots it never walked, from staging alone', () => {
    const gl = stubGl();
    const store = staging();

    // Slot 1 on its own, so its rows exist in staging and in no later walk.
    uploadRange(
      gl, ringWith(columnAt(BASE + 1)), { first: BASE + 1, last: BASE + 1 }, 20_000, Q, store,
    );
    expect(gl.uploads[0]).toMatchObject({ yoffset: 1, height: 1 });

    // Slots 3 and 0, which wraps, so the whole staging goes up. Slot 1 is in
    // that upload without being walked, and its rows can only have come from the
    // previous call. Arm 10 pins persistence but walks both slots it asserts.
    uploadRange(
      gl,
      ringWith(columnAt(BASE + 3), columnAt(BASE + 4)),
      { first: BASE + 3, last: BASE + 4 },
      20_000,
      Q,
      store,
    );

    expect(gl.uploads).toHaveLength(2);
    expect(gl.uploads[1]).toMatchObject({ yoffset: 0, height: CAPACITY });
    // The one assertion a clear-at-entry or fresh-per-call staging fails.
    expect(slotRow(gl.uploads[1], 1)).toEqual(PLACED);
  });
});
