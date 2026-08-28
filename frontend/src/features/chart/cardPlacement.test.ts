import { describe, expect, it } from 'vitest';
import { CARD_OFFSET_PX, placeCard, type Point, type Rect, type Size } from './cardPlacement';

/** The plot rect an 800x400 canvas actually gives: 800 less the 74/90/110 narrow chrome,
 *  and 400 less the 18 top pad and the 26 bottom pad the time axis draws into. */
const PLOT: Rect = { x: 0, y: 18, w: 526, h: 356 };
/** About what the card measures with a two-row body at the shipped type scale. */
const CARD: Size = { w: 160, h: 64 };

const right = (p: { x: number }, c: Size) => p.x + c.w;
const bottom = (p: { y: number }, c: Size) => p.y + c.h;

describe('placeCard — the resting position', () => {
  it('sits above and to the right of the mark, by the offset on both axes', () => {
    const p = placeCard({ x: 300, y: 200 }, CARD, PLOT);
    expect(p.x).toBe(300 + CARD_OFFSET_PX);
    // The card's BOTTOM edge clears the centre by the offset, so the gap the trader
    // sees is the offset whatever the card's height.
    expect(bottom(p, CARD)).toBe(200 - CARD_OFFSET_PX);
  });
});

describe('placeCard — flipping at the plot edges', () => {
  it('flips to the left of the mark rather than crossing the right edge', () => {
    const mark = { x: PLOT.w - 20, y: 200 };
    const p = placeCard(mark, CARD, PLOT);
    expect(right(p, CARD)).toBe(mark.x - CARD_OFFSET_PX);
    expect(right(p, CARD)).toBeLessThanOrEqual(PLOT.x + PLOT.w);
  });

  it('flips below the mark rather than crossing the top edge', () => {
    const mark = { x: 300, y: PLOT.y + 20 };
    const p = placeCard(mark, CARD, PLOT);
    expect(p.y).toBe(mark.y + CARD_OFFSET_PX);
    expect(p.y).toBeGreaterThanOrEqual(PLOT.y);
  });

  it('flips on both axes at once in the top-right corner', () => {
    const mark = { x: PLOT.w - 10, y: PLOT.y + 10 };
    const p = placeCard(mark, CARD, PLOT);
    expect(right(p, CARD)).toBe(mark.x - CARD_OFFSET_PX);
    expect(p.y).toBe(mark.y + CARD_OFFSET_PX);
  });

  it('does NOT flip while the preferred side still fits', () => {
    // The negative control for the two arms above: a flip that fires early would
    // pass them both and put every card on the wrong side of its mark.
    const p = placeCard({ x: PLOT.w - CARD.w - CARD_OFFSET_PX, y: 200 }, CARD, PLOT);
    expect(p.x).toBe(PLOT.w - CARD.w);
  });
});

/*
 * MH9 C5. Every disc hit carries the radius it was DRAWN at, and placement used to
 * discard it and avoid the centre point instead. The centre is the one part of a
 * bubble the offset already clears, so the property held while the card sat on top of
 * everything a trader can actually see of the mark.
 */
describe('placeCard — the mark is a disc, not a point', () => {
  /** Distance from the centre to the nearest point of the card, which is what a rect
   *  and a circle overlap on. Zero while the centre is inside the card. */
  const gap = (p: Point, c: Size, m: Point) =>
    Math.hypot(m.x - Math.max(p.x, Math.min(p.x + c.w, m.x)), m.y - Math.max(p.y, Math.min(p.y + c.h, m.y)));

  it('measures the offset from the disc edge rather than from the centre', () => {
    const p = placeCard({ x: 300, y: 200, r: 22 }, CARD, PLOT);
    expect(p.x).toBe(300 + 22 + CARD_OFFSET_PX);
    expect(bottom(p, CARD)).toBe(200 - 22 - CARD_OFFSET_PX);
  });

  it('leaves the whole disc uncovered, at every radius the overlays draw', () => {
    // The corner is what the point test cannot see: at r 22 the preferred placement's
    // nearest corner is about 17px from the centre, well inside the bubble, while the
    // centre itself is outside the card and so reads as cleared.
    for (const r of [4, 8, 14, 22, 30]) {
      const m = { x: 300, y: 200, r };
      expect({ r, gap: gap(placeCard(m, CARD, PLOT), CARD, m) > r }).toEqual({ r, gap: true });
    }
  });

  it('avoids the disc on the repair path, not only at the preferred placement', () => {
    // Earned by a surviving mutant: `const r = mark.r ?? 0` inside the overlap test cut
    // to `0` killed nothing, because everywhere else `off` has already separated the
    // card from the bubble by 12px, so the first candidate clears whichever radius the
    // test uses. Only the clamp path can put them back together, and every arm that
    // reaches it passed a mark with no radius at all.
    //
    // Here the point test accepts (0, 84), whose right edge at x 160 is 2px from a
    // centre at x 162 and overlaps it on y outright: the C5 defect coming back through
    // the repair. The disc test rejects it and takes (0, 18), 30.07px out.
    const cramped: Rect = { x: 0, y: 18, w: 300, h: 130 };
    const mark = { x: 162, y: 112, r: 22 };
    const p = placeCard(mark, CARD, cramped);

    expect(p).toEqual({ x: 0, y: 18 });
    expect(gap(p, CARD, mark)).toBeGreaterThan(mark.r);
  });

  it('places a radius-less band anchor exactly where it always did', () => {
    // The control. A radius that defaulted to something non-zero would pass both arms
    // above and move every level and resting-block card off its anchor.
    expect(placeCard({ x: 300, y: 200 }, CARD, PLOT)).toEqual(placeCard({ x: 300, y: 200, r: 0 }, CARD, PLOT));
    expect(placeCard({ x: 300, y: 200 }, CARD, PLOT).x).toBe(300 + CARD_OFFSET_PX);
  });
});

describe('placeCard — clamping into the plot', () => {
  it('clamps horizontally when the flipped card would leave the left edge', () => {
    // A card wider than the space either side of the mark: the flip alone cannot save it.
    const wide: Size = { w: 460, h: 64 };
    const p = placeCard({ x: 300, y: 200 }, wide, PLOT);
    expect(p.x).toBe(PLOT.x);
    expect(right(p, wide)).toBeLessThanOrEqual(PLOT.x + PLOT.w);
  });

  it('clamps vertically rather than drawing over the time axis', () => {
    const tall: Size = { w: 160, h: 340 };
    const p = placeCard({ x: 300, y: PLOT.y + PLOT.h - 14 }, tall, PLOT);
    expect(bottom(p, tall)).toBe(PLOT.y + PLOT.h);
    expect(p.y).toBeGreaterThanOrEqual(PLOT.y);
  });

  it('keeps the TOP-LEFT corner inside when the card is larger than the plot', () => {
    // The two arms above cannot see the clamp ORDER, because for any card that fits
    // inside the plot, low-then-high and high-then-low return the same point. Only a
    // card larger than the plot separates them, and that is reachable rather than
    // theoretical: the card is a fixed size while the plot shrinks with the window.
    // The order is a decision - reading starts at the top-left, so an oversized card
    // loses its tail rather than its label - and this is the only arm that pins it.
    const narrow: Rect = { x: 0, y: 18, w: 120, h: 90 };
    const oversized: Size = { w: 160, h: 120 };
    const p = placeCard({ x: 60, y: 60 }, oversized, narrow);
    expect(p.x).toBe(narrow.x);
    expect(p.y).toBe(narrow.y);
  });

  it('does not clamp the card back over the mark it describes', () => {
    // F3 (MH phase review). The flip and the clamp are decided per axis and the
    // clamp runs unconditionally, so a card flipped off the near edge is pushed
    // back across its own mark. One axis is survivable, because two rects still
    // miss each other when they are separated on the other one. Both axes at once
    // is not, and this is the geometry where both happen.
    const cramped: Rect = { x: 0, y: 18, w: 300, h: 130 };
    const mark = { x: 150, y: 88 };
    const p = placeCard(mark, CARD, cramped);

    const coversMark =
      mark.x >= p.x && mark.x <= right(p, CARD) && mark.y >= p.y && mark.y <= bottom(p, CARD);
    expect(coversMark).toBe(false);
  });

  it('repairs on the axis the flip did not decide, moving y before x', () => {
    // Two of the repair's four candidates keep the x the flip chose and move y; the
    // other two put x back on the side the flip rejected. BOTH orders satisfy the
    // never-covers invariant, so no sweep here can see the difference, and they
    // disagree on 110 of the 39,431 marks in this geometry alone.
    //
    // y first is the decision: those candidates repair only what the CLAMP broke,
    // where the x candidates discard the flip's answer as well. Pinned because a
    // mutation pass found the order load-bearing and unheld by anything.
    const cramped: Rect = { x: 0, y: 18, w: 300, h: 130 };
    expect(placeCard({ x: 129, y: 84 }, CARD, cramped)).toEqual({ x: 0, y: 18 });
  });
});

/*
 * F3 (MH phase review). Both sweeps below used to run on the shipped PLOT and CARD
 * alone, and on that one pair the never-covers property is unconditionally true, so
 * the arm was a control that could not fail: 0 of 188,139 marks, and it would have
 * read the same against a `placeCard` that did no flipping at all.
 *
 * The clamp can only push a flipped card back over its own mark when the plot is
 * narrower than `2 * card.w + CARD_OFFSET_PX` AND shorter than `2 * card.h + offset`.
 * At 526x356 with a 160x64 card it is neither, which is why one geometry could never
 * show it. The matrix carries both single-axis cases as well, because either one
 * alone is survivable and only the pair is a defect.
 *
 * The card is a fixed size while the plot shrinks with the window, so the cramped
 * geometries are reachable rather than theoretical.
 */
const GEOMETRIES: { name: string; plot: Rect; card: Size; avoidable: boolean }[] = [
  { name: 'the shipped 800x400 canvas', plot: PLOT, card: CARD, avoidable: true },
  { name: 'a plot too narrow AND too short for the card', plot: { x: 0, y: 18, w: 300, h: 130 }, card: CARD, avoidable: true },
  { name: 'a plot too narrow on x alone', plot: { x: 0, y: 18, w: 300, h: 356 }, card: CARD, avoidable: true },
  { name: 'a plot too short on y alone', plot: { x: 0, y: 18, w: 526, h: 130 }, card: CARD, avoidable: true },
  { name: 'a taller card in a cramped plot', plot: { x: 0, y: 18, w: 300, h: 200 }, card: { w: 160, h: 120 }, avoidable: true },
  { name: 'a card larger than the plot on both axes', plot: { x: 0, y: 18, w: 120, h: 90 }, card: { w: 160, h: 120 }, avoidable: false },
];

const sweepOf = (plot: Rect): Point[] => {
  const marks: Point[] = [];
  for (let x = plot.x; x <= plot.x + plot.w; x += 1) {
    for (let y = plot.y; y <= plot.y + plot.h; y += 1) marks.push({ x, y });
  }
  return marks;
};

const coversMark = (p: Point, m: Point, c: Size) =>
  m.x >= p.x && m.x <= right(p, c) && m.y >= p.y && m.y <= bottom(p, c);

/**
 * Whether ANY placement inside the plot avoids the mark. Two rects miss each other
 * when they are separated on either axis, so a full card's room on one side of one
 * axis is enough. Where this is false the card cannot help covering, and the arm
 * below has nothing to assert.
 *
 * The comparison is STRICT, and the difference is not cosmetic. Room of exactly
 * `card.w` puts the card's edge on the mark centre, which `coversMark` counts as
 * covered because the mark is a disc and not a point, so `>=` claims an avoidance
 * that does not exist. It over-reported by 120 marks in the 300x200 geometry.
 *
 * Checked exhaustively rather than argued: against a search of every integer
 * placement in the plot, this form agrees at all 475,576 marks of the six
 * geometries and the `>=` form disagrees at exactly those 120.
 */
const canAvoid = (m: Point, c: Size, p: Rect) =>
  m.x - p.x > c.w || p.x + p.w - m.x > c.w || m.y - p.y > c.h || p.y + p.h - m.y > c.h;

describe.each(GEOMETRIES)('placeCard — the invariants swept across $name', ({ plot, card, avoidable }) => {
  const marks = sweepOf(plot);

  it('sweeps at single-pixel density, so a narrow band cannot be stepped over', () => {
    expect(marks.length).toBeGreaterThan(10000);
  });

  it('keeps the top-left corner inside the plot', () => {
    const escaped = marks.filter((m) => {
      const p = placeCard(m, card, plot);
      return p.x < plot.x || p.y < plot.y;
    });
    expect(escaped).toEqual([]);
  });

  // MH9 C4. The spec is unconditional (`work-inventory.md:2660,2662`), so there is no
  // size at which the card may reach the price gutter or the time axis. A card too
  // large for the pane is CLIPPED to it and keeps its top-left corner, which loses the
  // tail rather than the label; this used to assert the overrun instead.
  const drawn = { w: Math.min(card.w, plot.w), h: Math.min(card.h, plot.h) };

  it('never returns a rect outside the plot, at any card size', () => {
    const escaped = marks.filter((m) => {
      const p = placeCard(m, card, plot);
      return right(p, drawn) > plot.x + plot.w || bottom(p, drawn) > plot.y + plot.h;
    });
    expect(escaped).toEqual([]);
  });

  it('never covers a mark it could have avoided', () => {
    const inScope = marks.filter((m) => canAvoid(m, card, plot));

    // Positive control on the exemption. `canAvoid` decides what this arm is allowed
    // to skip, so a version of it that was wrong in the permissive direction would
    // empty the sweep and leave the assertion below passing on nothing at all.
    if (avoidable) expect(inScope.length / marks.length).toBeGreaterThan(0.9);
    else expect(inScope).toEqual([]);

    const covered = inScope.filter((m) => coversMark(placeCard(m, card, plot), m, card));
    expect({ n: covered.length, first: covered[0] ?? null }).toEqual({ n: 0, first: null });
  });
});
