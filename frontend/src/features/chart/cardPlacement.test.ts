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
});

describe('placeCard — the invariants, swept across the plot', () => {
  const marks: Point[] = [];
  for (let x = PLOT.x; x <= PLOT.x + PLOT.w; x += 13) {
    for (let y = PLOT.y; y <= PLOT.y + PLOT.h; y += 11) marks.push({ x, y });
  }

  it('never returns a rect outside the plot', () => {
    const escaped = marks.filter((m) => {
      const p = placeCard(m, CARD, PLOT);
      return p.x < PLOT.x || p.y < PLOT.y || right(p, CARD) > PLOT.x + PLOT.w || bottom(p, CARD) > PLOT.y + PLOT.h;
    });
    expect(marks.length).toBeGreaterThan(1000); // premise: the sweep is dense
    expect(escaped).toEqual([]);
  });

  it('never covers the mark it describes', () => {
    const covered = marks.filter((m) => {
      const p = placeCard(m, CARD, PLOT);
      return m.x >= p.x && m.x <= right(p, CARD) && m.y >= p.y && m.y <= bottom(p, CARD);
    });
    expect(covered).toEqual([]);
  });
});
