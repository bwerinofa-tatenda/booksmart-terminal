/**
 * Which of the four render states a grid slot is in.
 *
 * The heatmap draws one column per 50 ms slot, and four treatments cover what
 * can be true of one. Two carry no book: a column that never arrived is a
 * scar, and a column with no band to draw is empty, which is either a sampler
 * that has not started or a book with no mid. Those two stay apart because a
 * dropped column and a quiet one mean opposite things. The other two carry a
 * book and differ only in whether the sampler trusts it, so the distrusted one
 * is dimmed rather than hidden. The decision is made before the payload is
 * staged, because it decides whether rows are staged at all.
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

/** Bits that mean the column carries no price band: the sampler had not
 * started, or the book had no mid, in which case the payload is zeros the
 * shader would otherwise paint as an empty book. Exported because the ring
 * denominator has to skip the same columns, for the same reason: a column with
 * no band has no measured `scale_ref` either. */
export const NO_BAND_FLAGS = FLAG_UNSEEDED | FLAG_NO_MID;

/**
 * How the slot should be drawn.
 *
 * @param slot the ring's answer for this 50 ms grid slot, `null` for a hole.
 */
export function columnTreatment(slot: RingSlot | null): Treatment {
  if (slot === null) {
    return 'scar';
  }
  if (slot.flags & NO_BAND_FLAGS) {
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
 * The same bits as the empty treatment, and deliberately the same constant: a
 * column with no band to draw has no band to position the texture with either.
 * The two bits reach that conclusion by different routes, which is why both
 * are named rather than one standing for the pair. A column with no mid packs
 * the literal `base_tick 0` (`column.py`, `encode_column`), so its base is a
 * header field and anchoring on it moves the texture 34,000 ticks off the
 * tape. An unseeded column's base IS a price and it keeps its levels
 * (`sampler.py`, A-D19), but the client draws it empty, so letting it widen
 * the union would spend headroom on rows the shader never reads. Distrust is
 * neither: a DIVERGED column is drawn, dimmed, and still anchors.
 *
 * @param flags the column header's flag word.
 */
export function carriesAnchor(flags: number): boolean {
  return (flags & NO_BAND_FLAGS) === 0;
}
