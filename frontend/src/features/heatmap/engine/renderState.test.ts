import { describe, expect, it } from 'vitest';
import {
  FLAG_DIVERGED,
  FLAG_NO_MID,
  FLAG_SUSPECT,
  FLAG_UNCONFIRMED,
  FLAG_UNSEEDED,
} from '../bkh2';
import type { RingSlot } from './ring';
import { carriesAnchor, carriesBook, columnTreatment } from './renderState';

/**
 * Step 3.3b of `docs/heatmap-poc-plan.md`: the four render states, told apart.
 *
 * The bar the plan sets is that the states are distinguishable **from each
 * other**, not that each one runs. So every arm reads two observables: which
 * treatment came back, and whether that treatment is one the shader samples a
 * book for. A state that merely ran would pass an assertion on one of those
 * and fail the pair.
 *
 * The flags are `bkh2.ts`'s exported constants, so the render rule reads the
 * same bit the sampler set rather than a name re-declared on the client. They
 * are a bitfield and they co-occur in the tape, which is why the last arm is
 * about precedence.
 *
 * D440 moved the upload out to `uploadRange`, so the GL stub these arms used
 * to carry moved with it. What is left here is the decision, and the decision
 * was always the subject.
 */

const TEX_ROWS = 8;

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

describe('columnTreatment', () => {
  it('arm 1: a plain column carries a book and takes the normal treatment', () => {
    const treatment = columnTreatment(slotWith(0));

    expect(treatment).toBe('normal');
    expect(carriesBook(treatment)).toBe(true);
  });

  it('arm 2: UNSEEDED carries no book and takes the empty treatment', () => {
    const treatment = columnTreatment(slotWith(FLAG_UNSEEDED));

    expect(treatment).toBe('empty');
    expect(carriesBook(treatment)).toBe(false);
  });

  it('arm 3: UNCONFIRMED carries a book and takes a treatment of its own', () => {
    const treatment = columnTreatment(slotWith(FLAG_UNCONFIRMED));

    expect(treatment).toBe('unconfirmed');
    expect(treatment).not.toBe('normal');
    expect(carriesBook(treatment)).toBe(true);
  });

  it('arm 4: a missing grid slot carries no book and takes the scar treatment', () => {
    const treatment = columnTreatment(null);

    expect(treatment).toBe('scar');
    // A hole and an unseeded column both draw no book, and they mean opposite
    // things: one is data that never arrived, the other is a sampler that has
    // not started. Collapsing them hides a dropped column behind a startup
    // state.
    expect(treatment).not.toBe('empty');
    expect(carriesBook(treatment)).toBe(false);
  });

  it('arm 5 (beyond the plans three): SUSPECT dims, it does not scar', () => {
    // A suspect column still HAS a book, and scarring it paints an opaque band
    // over real liquidity.
    const treatment = columnTreatment(slotWith(FLAG_SUSPECT));

    expect(treatment).toBe('unconfirmed');
    expect(treatment).not.toBe('scar');
    expect(carriesBook(treatment)).toBe(true);
  });

  it('arm 12: DIVERGED draws as a normal column, neither dimmed nor scarred', () => {
    // D620: the rollup ORs the bit up the tier ladder, so a dim drew grey bands
    // over the zoomed-out pane; the heatmap is to read smooth and continuous.
    const treatment = columnTreatment(slotWith(FLAG_DIVERGED));

    expect(treatment).toBe('normal');
    expect(carriesBook(treatment)).toBe(true);

    // The bit must not mask a distrust bit it arrives with.
    const both = columnTreatment(slotWith(FLAG_DIVERGED | FLAG_UNCONFIRMED));

    expect(both).toBe('unconfirmed');
  });

  it('arm 6 (beyond the plans three): the flags are a bitfield and precedence is fixed', () => {
    // An unseeded column is necessarily unconfirmed as well, so this pair is
    // the ordinary state at startup rather than a contrived one. Nothing to
    // draw beats a distinct treatment for something that is not there.
    const both = columnTreatment(slotWith(FLAG_UNSEEDED | FLAG_UNCONFIRMED));

    expect(both).toBe('empty');
    expect(carriesBook(both)).toBe(false);

    // Both bits now mean the same thing, so this pair collapses onto the one
    // treatment rather than needing an order between them.
    const suspect = columnTreatment(slotWith(FLAG_SUSPECT | FLAG_UNCONFIRMED));

    expect(suspect).toBe('unconfirmed');
    expect(carriesBook(suspect)).toBe(true);

    // The pair the other two do not reach, and the one the order is actually
    // about: a sampler that has not started whose book also diverged. There is
    // no book to dim, so the absent book still wins.
    const neither = columnTreatment(slotWith(FLAG_UNSEEDED | FLAG_DIVERGED));

    expect(neither).toBe('empty');
    expect(neither).not.toBe('unconfirmed');
  });

  it('arm 11: NO_MID has no book to draw, so it is empty and not normal', () => {
    // Numbered after the anchor arms because it was added later; the numbers
    // are labels, and renumbering them would move every citation.
    //
    // Measured 2026-08-30: 14 tier-4 GC columns carry this bit. The payload is
    // zeros, which the shader draws as GROUND, so the pane says "book present,
    // nothing resting" where the tape said "no mid". UNSEEDED already has the
    // honest reading of that, and this is the same absence.
    const treatment = columnTreatment(slotWith(FLAG_NO_MID));

    expect(treatment).toBe('empty');
    expect(treatment).not.toBe('normal');
    expect(carriesBook(treatment)).toBe(false);

    // No book beats distrust, the same way it does for UNSEEDED in arm 6.
    const distrusted = columnTreatment(slotWith(FLAG_NO_MID | FLAG_UNCONFIRMED));

    expect(distrusted).toBe('empty');
    expect(distrusted).not.toBe('unconfirmed');
  });
});

describe('carriesAnchor', () => {
  it('arm 7: a plain column anchors the texture', () => {
    expect(carriesAnchor(0)).toBe(true);
  });

  it('arm 8: UNSEEDED does not anchor', () => {
    expect(carriesAnchor(FLAG_UNSEEDED)).toBe(false);
  });

  it('arm 9: NO_MID does not anchor', () => {
    // Measured 2026-08-30: 14 tier-4 GC columns carry this bit with `mid_tick
    // 0`, so their `base_tick` is the packed literal 0. That is a header, not a
    // price, and centring the texture on it blanks the pane.
    expect(carriesAnchor(FLAG_NO_MID)).toBe(false);
  });

  it('arm 10: a distrusted column still anchors', () => {
    // DIVERGED says the book disagreed with an independent BBO, not that the
    // band is fictional, so the rows it covers are still rows to hold.
    expect(carriesAnchor(FLAG_DIVERGED)).toBe(true);
  });
});
