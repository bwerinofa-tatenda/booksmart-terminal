/**
 * Where the marker info card sits relative to the mark it describes (MH6, D453).
 *
 * Pure geometry, so the placement rule is testable without a browser: the engine
 * owns the plot rect and the card owns its measured size, and this decides the
 * top-left corner from the two.
 */

/** Gap between the mark centre and the card's nearest edge, both axes. */
export const CARD_OFFSET_PX = 12;

export interface Point {
  x: number;
  y: number;
}

export interface Size {
  w: number;
  h: number;
}

/** A rect in canvas CSS px. The plot's, not the canvas's: it excludes the right-hand
 *  chrome and the top and bottom pads that carry the session labels and the time axis. */
export interface Rect extends Point, Size {}

/** The mark a card is placed against. `r` is the radius the disc was DRAWN at; absent
 *  on a band anchor, which is a point and not a disc (MH9 C5). */
export interface MarkPoint extends Point {
  r?: number;
}

/**
 * Top-left of the card for a mark at `mark`, preferring above-and-right.
 *
 * Flips to the other side of the mark rather than sliding along it, then clamps
 * into `plot` so the card can never reach the price gutter or the time axis. The
 * card covers the mark only where no placement inside the plot avoids it, which
 * takes a plot smaller than the card plus its offset on both axes at once.
 */
export function placeCard(mark: MarkPoint, card: Size, plot: Rect): Point {
  // Low edge last, so a card too large for the plot keeps its top-left corner inside:
  // reading starts there, and the alternative loses the label rather than the tail.
  const clampX = (v: number) => Math.max(plot.x, Math.min(plot.x + plot.w - card.w, v));
  const clampY = (v: number) => Math.max(plot.y, Math.min(plot.y + plot.h - card.h, v));

  const rightX = clampX(mark.x + CARD_OFFSET_PX);
  const leftX = clampX(mark.x - CARD_OFFSET_PX - card.w);
  const aboveY = clampY(mark.y - CARD_OFFSET_PX - card.h);
  const belowY = clampY(mark.y + CARD_OFFSET_PX);

  const x = mark.x + CARD_OFFSET_PX + card.w > plot.x + plot.w ? leftX : rightX;
  const y = mark.y - CARD_OFFSET_PX - card.h < plot.y ? belowY : aboveY;

  const clears = (px: number, py: number) =>
    mark.x < px || mark.x > px + card.w || mark.y < py || mark.y > py + card.h;
  if (clears(x, y)) return { x, y };

  // The flip is decided against the FAR edge and the clamp then runs against the
  // near one, so a card flipped off the near edge is pushed back over its own mark.
  // Two rects miss on either axis alone, so one of these four clears if any can.
  for (const [cx, cy] of [[x, aboveY], [x, belowY], [leftX, y], [rightX, y]]) {
    if (clears(cx, cy)) return { x: cx, y: cy };
  }
  return { x, y }; // no placement avoids the mark at this size; keep the near corner
}
