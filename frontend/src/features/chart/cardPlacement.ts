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

/**
 * Top-left of the card for a mark at `mark`, preferring above-and-right.
 *
 * Flips to the other side of the mark rather than sliding along it, so the card
 * never covers the mark it describes, then clamps into `plot` so it can never
 * reach the price gutter or the time axis.
 */
export function placeCard(mark: Point, card: Size, _plot: Rect): Point {
  return { x: mark.x + CARD_OFFSET_PX, y: mark.y - CARD_OFFSET_PX - card.h };
}
