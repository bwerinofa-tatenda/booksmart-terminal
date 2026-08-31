/**
 * Which of the four render states a grid slot is in.
 *
 * The heatmap draws one column per 50 ms slot, and four different things can
 * be true of a slot. Two of them have no book at all: a sampler that has not
 * started, and a column that never arrived, which are opposite meanings and so
 * stay separate treatments. The other two both carry a book and differ only in
 * whether the sampler trusts it, so the distrusted one is dimmed rather than
 * hidden. The decision has to be made before the payload is staged rather than
 * after, because it decides whether rows are staged at all.
 *
 * The treatment is returned rather than painted here. How a treatment reaches
 * the fragment shader is a GPU question and belongs with the shader; what a
 * slot means is a question about the tape and belongs here. D440 moved the
 * upload itself out to `uploadRange`, because one call for the range is what
 * makes D17's re-derive affordable and no per-column function can make it.
 */

import {
  FLAG_DIVERGED,
  FLAG_NO_MID,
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

/** Bits that mean the rows are real but not to be trusted as liquidity.
 * DIVERGED rides the monotone rollup up the tier ladder (`sampler.py`), so a
 * scar here paints over most of a zoomed-out pane. See the fix cycle in
 * `tasks/chart-marker-and-column-diagnosis-2026-08-27.md`. */
const UNCONFIRMED_FLAGS = FLAG_UNCONFIRMED | FLAG_SUSPECT | FLAG_DIVERGED;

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
  return slot.flags & UNCONFIRMED_FLAGS ? 'unconfirmed' : 'normal';
}

/** Whether the treatment is one the shader reads a book for. The other two
 * are painted from the metadata alone and their rows are never sampled. */
export function carriesBook(treatment: Treatment): boolean {
  return treatment === 'normal' || treatment === 'unconfirmed';
}

/**
 * Whether this column's `base_tick` may position the texture.
 *
 * A column with no mid carries `mid_tick 0` and `base_tick 0` (`column.py`
 * packs the literal), which is a header rather than a price. Distrust does not
 * disqualify a band, so a DIVERGED column still anchors.
 *
 * @param flags the column header's flag word.
 */
export function carriesAnchor(flags: number): boolean {
  return (flags & (FLAG_UNSEEDED | FLAG_NO_MID)) === 0;
}
