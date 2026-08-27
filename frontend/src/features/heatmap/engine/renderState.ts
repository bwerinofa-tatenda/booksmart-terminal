/**
 * Which of the four render states a grid slot is in.
 *
 * The heatmap draws one column per 50 ms slot, and four different things can
 * be true of a slot. Three of them are not "the book, drawn": a sampler that
 * has not started has no book to draw, a column that never arrived is a gap in
 * the record, and a column the sampler distrusts is worse than useless because
 * it looks exactly like liquidity. Only the last of the four carries a book,
 * so the decision has to be made before the payload is staged rather than
 * after.
 *
 * The treatment is returned rather than painted here. How a treatment reaches
 * the fragment shader is a GPU question and belongs with the shader; what a
 * slot means is a question about the tape and belongs here. D440 moved the
 * upload itself out to `uploadRange`, because one call for the range is what
 * makes D17's re-derive affordable and no per-column function can make it.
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

/**
 * How the slot should be drawn.
 *
 * @param slot the ring's answer for this 50 ms grid slot, `null` for a hole.
 */
export function columnTreatment(slot: RingSlot | null): Treatment {
  if (slot === null) {
    return 'scar';
  }
  if (slot.flags & FLAG_UNSEEDED) {
    return 'empty';
  }
  if (slot.flags & SCAR_FLAGS) {
    return 'scar';
  }
  return slot.flags & FLAG_UNCONFIRMED ? 'unconfirmed' : 'normal';
}

/** Whether the treatment is one the shader reads a book for. The other two
 * are painted from the metadata alone and their rows are never sampled. */
export function carriesBook(treatment: Treatment): boolean {
  return treatment === 'normal' || treatment === 'unconfirmed';
}
