/**
 * Where the marker info card sits relative to the mark it describes (MH6, D453).
 *
 * Pure geometry, so the placement rule is testable without a browser: the engine
 * owns the plot rect and the card owns its measured size, and this decides the
 * top-left corner from the two.
 */

/** Gap between the mark's drawn EDGE and the card's nearest edge, both axes. */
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
 * Flips to the other side rather than sliding along it, then clamps into `plot`,
 * which is what keeps it off the price gutter and the time axis. `mark.r` is the
 * radius the mark was DRAWN at, so the gap runs from its EDGE and the card clears
 * the whole bubble rather than its centre (MH9 C5). The card covers the mark only
 * where no placement inside the plot avoids it, which takes a plot smaller than
 * the card plus its offset on both axes at once.
 */
export function placeCard(mark: MarkPoint, card: Size, plot: Rect): Point {
  // Low edge last, so a card too large for the plot keeps its top-left corner inside:
  // reading starts there. Containment itself is the HOOK's: `useMarkerInfo` caps the
  // host at the plot before measuring, so an oversized card is clipped, not clamped.
  const clampX = (v: number) => Math.max(plot.x, Math.min(plot.x + plot.w - card.w, v));
  const clampY = (v: number) => Math.max(plot.y, Math.min(plot.y + plot.h - card.h, v));

  // From the disc EDGE, not the centre (MH9 C5). A bubble is drawn at `r` and the
  // trader sees all of it, so an offset measured from the centre puts the card's
  // corner inside the mark at every radius above about 8.
  const off = CARD_OFFSET_PX + (mark.r ?? 0);

  const rightX = clampX(mark.x + off);
  const leftX = clampX(mark.x - off - card.w);
  const aboveY = clampY(mark.y - off - card.h);
  const belowY = clampY(mark.y + off);

  const x = mark.x + off + card.w > plot.x + plot.w ? leftX : rightX;
  const y = mark.y - off - card.h < plot.y ? belowY : aboveY;

  // Circle against rect: the nearest point of the card to the centre, compared with the
  // radius. Reduces to the old point test at `r` 0, which is every band anchor.
  const clears = (px: number, py: number) => {
    const dx = mark.x - Math.max(px, Math.min(px + card.w, mark.x));
    const dy = mark.y - Math.max(py, Math.min(py + card.h, mark.y));
    const r = mark.r ?? 0;
    return dx * dx + dy * dy > r * r;
  };
  if (clears(x, y)) return { x, y };

  // The flip is decided against the FAR edge and the clamp then runs against the
  // near one, so a card flipped off the near edge is pushed back over its own mark.
  // Two rects miss on either axis alone, so one of these four clears if any can.
  for (const [cx, cy] of [[x, aboveY], [x, belowY], [leftX, y], [rightX, y]]) {
    if (clears(cx, cy)) return { x: cx, y: cy };
  }
  return { x, y }; // no placement avoids the mark at this size; keep the near corner
}
