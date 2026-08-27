import { describe, expect, it } from 'vitest';
import { FLAG_SUSPECT, FLAG_UNCONFIRMED, FLAG_UNSEEDED } from '../bkh2';
import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { ColumnRing } from './ring';
import { TREATMENT_CODE, type ColumnGl } from './renderState';
import { uploadRange } from './uploadRange';

/**
 * Step 3.3c of `docs/heatmap-poc-plan.md`, the half of it that is not GPU.
 *
 * 3.3a decides WHEN the texture is rebuilt and 3.3b decides WHAT one slot
 * means. Neither of them walks a range, and walking a range is where the three
 * pieces meet: the ring answers for each 50 ms grid slot, `mapColumnIntoScratch`
 * places whatever came back, and `writeColumn` decides whether it is uploaded
 * at all. A defect in the walk shows up as history drawn one column to the left,
 * or as a hole rendered from the slot next to it, and no unit below this level
 * can see either.
 *
 * The second output is the per-column metadata, and it is here rather than in a
 * module of its own because M5's argument is that these two facts about a slot
 * drift apart when they are written in two places. Raw sizes go in the texture
 * and normalisation is one uniform, so a `scale_ref` recompute every 10 s
 * re-colours the whole two-minute history unless each column carries its own.
 *
 * The sizes are small on purpose. `CAPACITY` is 4 rather than 2,400 so a wrap
 * is four columns away instead of two minutes, and `BASE` is chosen so that
 * `BASE % CAPACITY` is 0, which makes every expected texture column a literal
 * rather than a restatement of the arithmetic under test.
 */

const ROW_COUNT = 4;
const TEX_ROWS = 8;
const CAPACITY = 4;

/** Divisible by `CAPACITY`, so slot indices read 0, 1, 2, 3, 0. */
const BASE = 34_000_000_000;

/** A real context has to satisfy the seam. Compile-time only; the engine passes one. */
const satisfiesRealContext: (gl: WebGL2RenderingContext) => ColumnGl = (gl) => gl;
void satisfiesRealContext;

interface Upload {
  xoffset: number;
  yoffset: number;
  height: number;
  width: number;
  /** A copy. The uploads share one scratch by reference, so a live view of it
   * would show every arm the LAST column written rather than its own. */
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
      for (let row = 0; row * 2 < view.length; row += 1) {
        snapshot.push([view[row * 2], view[row * 2 + 1]]);
      }
      uploads.push({ xoffset, yoffset, width, height, snapshot });
    },
  };
}

/** A column whose payload identifies its own rows, so a shift in placement shows. */
function columnAt(
  absIdx: number,
  { flags = 0, scaleRef = 200, baseTick = 20_000 } = {},
): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags,
    symbol_id: 0,
    epoch_ms: absIdx * 50,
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
    scratch: new Uint16Array(TEX_ROWS * 2),
    meta: new Uint16Array(CAPACITY * 2),
    book: new Uint16Array(CAPACITY * TEX_ROWS * 2),
  };
}

/** The metadata for one texture column, as `[scale_ref, treatment code]`. */
function metaAt(meta: Uint16Array, slotIndex: number): number[] {
  return [meta[slotIndex * 2], meta[slotIndex * 2 + 1]];
}

describe('uploadRange', () => {
  it('arm 1: a grid slot the ring never received uploads nothing and is a scar', () => {
    const gl = stubGl();
    const store = staging();

    const treatments = uploadRange(gl, ringWith(), { first: BASE, last: BASE }, 20_000, store);

    expect(treatments).toEqual(['scar']);
    expect(gl.uploads).toHaveLength(0);
    // A hole has no column, so it has no scale_ref of its own to record.
    expect(metaAt(store.meta, 0)).toEqual([0, TREATMENT_CODE.scar]);
  });

  it('arm 2: every column in the range lands in its own texture column', () => {
    const gl = stubGl();
    const store = staging();
    const ring = ringWith(columnAt(BASE), columnAt(BASE + 1), columnAt(BASE + 2));

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, store);

    expect(treatments).toEqual(['normal', 'normal', 'normal']);
    expect(gl.uploads.map((up) => up.xoffset)).toEqual([0, 1, 2]);
    expect(gl.uploads.map((up) => up.width)).toEqual([1, 1, 1]);
    expect(gl.uploads.map((up) => up.height)).toEqual([TEX_ROWS, TEX_ROWS, TEX_ROWS]);
  });

  it('arm 3: a hole between two columns is a scar and its neighbours still upload', () => {
    const gl = stubGl();
    const store = staging();
    // BASE + 1 is never written, and the jump to BASE + 2 is shorter than the
    // capacity, so nothing is refilled and BASE survives to be asked for.
    const ring = ringWith(columnAt(BASE), columnAt(BASE + 2));

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, store);

    expect(treatments).toEqual(['normal', 'scar', 'normal']);
    // The middle slot is skipped, not shifted: the third column must still land
    // at texture column 2 and not slide left into the gap.
    expect(gl.uploads.map((up) => up.xoffset)).toEqual([0, 2]);
  });

  it('arm 4: placement reads the viewport base, so the same column moves with it', () => {
    const ring = ringWith(columnAt(BASE, { baseTick: 20_000 }));
    const rows = [
      [10, 50],
      [11, 51],
      [12, 52],
      [13, 53],
    ];
    const empty = [0, 0];

    const flush = stubGl();
    uploadRange(flush, ring, { first: BASE, last: BASE }, 20_000, staging());
    // Premise, and it is what makes the comparison below a comparison rather
    // than a read of nothing: exactly one column was uploaded each time.
    expect(flush.uploads).toHaveLength(1);
    expect(flush.uploads[0].snapshot).toEqual([...rows, empty, empty, empty, empty]);

    // The viewport base three ticks below the column's own, so the column
    // starts three rows up the texture and nothing else about it changes.
    const shifted = stubGl();
    uploadRange(shifted, ring, { first: BASE, last: BASE }, 19_997, staging());
    expect(shifted.uploads).toHaveLength(1);
    expect(shifted.uploads[0].snapshot).toEqual([empty, empty, empty, ...rows, empty]);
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

    const treatments = uploadRange(gl, ring, { first: BASE, last: BASE + 3 }, 20_000, store);

    expect(treatments).toEqual(['normal', 'unconfirmed', 'scar', 'empty']);
    // Only the two that carry a drawable book reach the texture.
    expect(gl.uploads.map((up) => up.xoffset)).toEqual([0, 1]);
    expect(metaAt(store.meta, 2)).toEqual([200, TREATMENT_CODE.scar]);
    expect(metaAt(store.meta, 3)).toEqual([200, TREATMENT_CODE.empty]);
  });

  it('arm 6: the texture column wraps with the ring, so a range can cross the seam', () => {
    const gl = stubGl();
    const ring = ringWith(columnAt(BASE + 3), columnAt(BASE + 4));

    uploadRange(gl, ring, { first: BASE + 3, last: BASE + 4 }, 20_000, staging());

    // Four slots, so BASE + 4 is back at texture column 0. A walk that let the
    // index run past the capacity would write outside the texture and the
    // driver would drop it silently.
    expect(gl.uploads.map((up) => up.xoffset)).toEqual([3, 0]);
  });

  it('arm 7: the metadata carries each column its own scale_ref', () => {
    const gl = stubGl();
    const store = staging();
    const ring = ringWith(
      columnAt(BASE, { scaleRef: 200 }),
      columnAt(BASE + 1, { scaleRef: 640 }),
      columnAt(BASE + 2, { scaleRef: 1_075 }),
    );

    uploadRange(gl, ring, { first: BASE, last: BASE + 2 }, 20_000, store);

    // M5: the texture holds raw sizes, so normalisation is one number. Taken
    // from the current column it would re-colour the whole two-minute history
    // every time the p99 moves, which is every 10 s.
    expect(metaAt(store.meta, 0)).toEqual([200, TREATMENT_CODE.normal]);
    expect(metaAt(store.meta, 1)).toEqual([640, TREATMENT_CODE.normal]);
    expect(metaAt(store.meta, 2)).toEqual([1_075, TREATMENT_CODE.normal]);
  });

  // D440. The two arms below pin the upload SHAPE, which is what makes D17's
  // re-derive affordable. Measured on Intel Iris Xe: the same 19.7 MB costs
  // 48.20 ms as one call per column and 15.20 ms as one call for the ring, and
  // batching on the old orientation pays a 49.90 ms transpose that gives the
  // saving straight back. So a column has to BE a texture row.
  it('arm 8: a rebuild of the whole ring is one upload, not one per column', () => {
    const gl = stubGl();
    const ring = ringWith(
      columnAt(BASE),
      columnAt(BASE + 1),
      columnAt(BASE + 2),
      columnAt(BASE + 3),
    );

    uploadRange(gl, ring, { first: BASE, last: BASE + CAPACITY - 1 }, 20_000, staging());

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

    uploadRange(gl, ring, { first: BASE + 2, last: BASE + 2 }, 20_000, staging());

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
});
