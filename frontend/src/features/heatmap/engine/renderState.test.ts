import { describe, expect, it } from 'vitest';
import {
  FLAG_DIVERGED,
  FLAG_SUSPECT,
  FLAG_UNCONFIRMED,
  FLAG_UNSEEDED,
} from '../bkh2';
import type { RingSlot } from './ring';
import { type ColumnGl, writeColumn } from './renderState';

/**
 * Step 3.3b of `docs/heatmap-poc-plan.md`: the four render states, told apart
 * on a stub GL context rather than on a GPU.
 *
 * The bar the plan sets is that the states are distinguishable **from each
 * other**, not that each one runs. So every arm reads two observables: whether
 * the column was uploaded at all, and which treatment came back. A state that
 * merely ran would pass an assertion on one of those and fail the pair.
 *
 * The flags are `bkh2.ts`'s exported constants, so the render rule reads the
 * same bit the sampler set rather than a name re-declared on the client. They
 * are a bitfield and they co-occur in the tape, which is why the last arm is
 * about precedence.
 */

const TEX_ROWS = 8;
const SLOT_INDEX = 37;

/** A real context has to satisfy the seam. Compile-time only; 3.3c passes one. */
const satisfiesRealContext: (gl: WebGL2RenderingContext) => ColumnGl = (gl) => gl;
void satisfiesRealContext;

interface Upload {
  target: number;
  xoffset: number;
  yoffset: number;
  width: number;
  height: number;
  format: number;
  type: number;
  pixels: ArrayBufferView | null;
}

function stubGl(): ColumnGl & { uploads: Upload[] } {
  const uploads: Upload[] = [];
  return {
    TEXTURE_2D: 0x0de1,
    RG_INTEGER: 0x8228,
    UNSIGNED_SHORT: 0x1403,
    uploads,
    texSubImage2D(
      target: number,
      _level: number,
      xoffset: number,
      yoffset: number,
      width: number,
      height: number,
      format: number,
      type: number,
      pixels: ArrayBufferView | null,
    ): void {
      uploads.push({ target, xoffset, yoffset, width, height, format, type, pixels });
    },
  };
}

function slotWith(flags: number): RingSlot {
  return {
    absIdx: 34_000_000_000,
    ts: 1_700_000_000_000,
    baseTick: 20_000,
    flags,
    scaleRef: 200,
    dense: new Uint16Array(TEX_ROWS * 2),
  };
}

const scratch = (): Uint16Array => new Uint16Array(TEX_ROWS * 2);

describe('writeColumn', () => {
  it('arm 1: a plain column uploads once and takes the normal treatment', () => {
    const gl = stubGl();
    const rows = scratch();

    expect(writeColumn(gl, SLOT_INDEX, slotWith(0), rows)).toBe('normal');

    expect(gl.uploads).toHaveLength(1);
    const [up] = gl.uploads;
    expect(up.xoffset).toBe(SLOT_INDEX);
    expect(up.yoffset).toBe(0);
    expect(up.width).toBe(1);
    expect(up.height).toBe(TEX_ROWS);
    expect(up.format).toBe(gl.RG_INTEGER);
    expect(up.type).toBe(gl.UNSIGNED_SHORT);
    // Identity, not equality: the upload is of the scratch itself, which is
    // what makes it zero-copy.
    expect(up.pixels).toBe(rows);
  });

  it('arm 2: UNSEEDED uploads nothing and takes the empty treatment', () => {
    const gl = stubGl();

    expect(writeColumn(gl, SLOT_INDEX, slotWith(FLAG_UNSEEDED), scratch())).toBe('empty');

    expect(gl.uploads).toHaveLength(0);
  });

  it('arm 3: UNCONFIRMED uploads and takes a treatment of its own', () => {
    const gl = stubGl();

    const treatment = writeColumn(gl, SLOT_INDEX, slotWith(FLAG_UNCONFIRMED), scratch());

    expect(treatment).toBe('unconfirmed');
    expect(treatment).not.toBe('normal');
    expect(gl.uploads).toHaveLength(1);
  });

  it('arm 4: a missing grid slot uploads nothing and takes the scar treatment', () => {
    const gl = stubGl();

    const treatment = writeColumn(gl, SLOT_INDEX, null, scratch());

    expect(treatment).toBe('scar');
    // A hole and an unseeded column both draw no book, and they mean opposite
    // things: one is data that never arrived, the other is a sampler that has
    // not started. Collapsing them hides a dropped column behind a startup
    // state.
    expect(treatment).not.toBe('empty');
    expect(gl.uploads).toHaveLength(0);
  });

  it('arm 5 (beyond the plans three): SUSPECT and DIVERGED are scars too', () => {
    // Step 3.3c requires both to render as scars and the plan's three arms
    // reach neither, so without this they would be normal columns.
    for (const flag of [FLAG_SUSPECT, FLAG_DIVERGED]) {
      const gl = stubGl();
      expect(writeColumn(gl, SLOT_INDEX, slotWith(flag), scratch())).toBe('scar');
      expect(gl.uploads).toHaveLength(0);
    }
  });

  it('arm 6 (beyond the plans three): the flags are a bitfield and precedence is fixed', () => {
    // An unseeded column is necessarily unconfirmed as well, so this pair is
    // the ordinary state at startup rather than a contrived one. Nothing to
    // draw beats a distinct treatment for something that is not there.
    const gl = stubGl();
    const both = slotWith(FLAG_UNSEEDED | FLAG_UNCONFIRMED);

    expect(writeColumn(gl, SLOT_INDEX, both, scratch())).toBe('empty');
    expect(gl.uploads).toHaveLength(0);

    // A suspect column carries real rows, so it outranks a distinct treatment
    // but not an absent book.
    const suspect = stubGl();
    expect(writeColumn(suspect, SLOT_INDEX, slotWith(FLAG_SUSPECT | FLAG_UNCONFIRMED), scratch()))
      .toBe('scar');
    expect(suspect.uploads).toHaveLength(0);
  });
});
