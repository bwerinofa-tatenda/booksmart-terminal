/**
 * Which of the four render states a grid slot is in, and the upload that goes
 * with it.
 *
 * The heatmap draws one column per 50 ms slot, and four different things can
 * be true of a slot. Three of them are not "the book, drawn": a sampler that
 * has not started has no book to draw, a column that never arrived is a gap in
 * the record, and a column the sampler distrusts is worse than useless because
 * it looks exactly like liquidity. Only the last of the four is an ordinary
 * upload, so the decision has to be made before the upload rather than after.
 *
 * The treatment is returned rather than painted here. How a treatment reaches
 * the fragment shader is a GPU question and belongs with the shader, in 3.3c;
 * what a slot means is a question about the tape and belongs here.
 */

import {
  FLAG_DIVERGED,
  FLAG_SUSPECT,
  FLAG_UNCONFIRMED,
  FLAG_UNSEEDED,
} from '../bkh2';
import type { RingSlot } from './ring';

export type Treatment = 'normal' | 'unconfirmed' | 'scar' | 'empty';

/**
 * The treatment as the shader reads it, since a string cannot cross into GLSL.
 *
 * It lives beside `Treatment` rather than beside the shader so that adding a
 * fifth state is one edit in one file.
 */
export const TREATMENT_CODE: Record<Treatment, number> = {
  normal: 0,
  unconfirmed: 1,
  scar: 2,
  empty: 3,
};

/** Bits that mean the rows cannot be trusted as liquidity. */
const SCAR_FLAGS = FLAG_SUSPECT | FLAG_DIVERGED;

/** The part of WebGL2 a column upload touches. A real context satisfies it. */
export interface ColumnGl {
  readonly TEXTURE_2D: number;
  readonly RG_INTEGER: number;
  readonly UNSIGNED_SHORT: number;
  texSubImage2D(
    target: number,
    level: number,
    xoffset: number,
    yoffset: number,
    width: number,
    height: number,
    format: number,
    type: number,
    pixels: ArrayBufferView | null,
  ): void;
}

/**
 * Upload `scratch` into the ring texture's `slotIndex` column, if the slot is
 * one that carries a book, and say how it should be drawn.
 *
 * @param slot the ring's answer for this 50 ms grid slot, `null` for a hole.
 * @param scratch `texRows * 2` entries, as `mapColumnIntoScratch` leaves them.
 *   Uploaded by reference, so the caller must not reuse it until the driver
 *   has taken it.
 */
export function writeColumn(
  gl: ColumnGl,
  slotIndex: number,
  slot: RingSlot | null,
  scratch: Uint16Array,
): Treatment {
  if (slot === null) {
    return 'scar';
  }
  if (slot.flags & FLAG_UNSEEDED) {
    return 'empty';
  }
  if (slot.flags & SCAR_FLAGS) {
    return 'scar';
  }

  const texRows = scratch.length / 2;
  gl.texSubImage2D(
    gl.TEXTURE_2D, 0, slotIndex, 0, 1, texRows, gl.RG_INTEGER, gl.UNSIGNED_SHORT, scratch,
  );
  return slot.flags & FLAG_UNCONFIRMED ? 'unconfirmed' : 'normal';
}
