/**
 * Drawing primitive — pure projection + hit-test math (Phase 6).
 *
 * Anchors live in the store as LOGICAL `(time, price)` pairs. The primitive
 * re-projects them to pixels on EVERY paint via the two converters the chart
 * gives us:
 *   - `timeToCoordinate(time): number | null`  (null = time is off-screen,
 *     e.g. scrolled past the ~200k backing buffer)
 *   - `priceToCoordinate(price): number | null`
 *
 * The off-screen branch is the load-bearing detail: a naive renderer that
 * skips a line whenever `timeToCoordinate` returns null makes lines VANISH on
 * pan. Instead we CLAMP an off-screen time-anchor to the nearest visible edge
 * (using a known visible time range) so the line stays drawn, just extended to
 * the edge — matching how trading platforms keep trendlines visible.
 */

export type CoordConverter = (value: number) => number | null;

/** A projected endpoint in pixel space, with whether it had to be clamped. */
export interface ProjectedPoint {
  x: number;
  y: number;
  clamped: boolean;
}

/** The visible time range (logical chart time, unix seconds) the chart reports. */
export interface VisibleTimeRange {
  from: number;
  to: number;
  /** Pixel x for `from`. */
  fromX: number;
  /** Pixel x for `to`. */
  toX: number;
}

/**
 * Project a logical `(time, price)` anchor to pixels.
 *
 * When `timeToCoordinate` returns null (the time scrolled off the buffer), the
 * anchor's time is clamped into the visible range and re-projected against the
 * visible-range edge pixels. This is the explicit off-screen/clamp branch the
 * Phase 6 contract calls out: the point is still returned (never dropped), with
 * `clamped: true`, so the line keeps rendering on pan.
 *
 * Returns null only when the PRICE cannot be projected (vertical off-screen is
 * not recoverable without a price-range edge, and price scales rarely scroll
 * a fixed anchor fully off the visible band the way time does).
 */
export function projectAnchor(
  time: number,
  price: number,
  timeToCoordinate: CoordConverter,
  priceToCoordinate: CoordConverter,
  visibleRange: VisibleTimeRange | null,
): ProjectedPoint | null {
  const y = priceToCoordinate(price);
  if (y === null) return null;

  const xDirect = timeToCoordinate(time);
  if (xDirect !== null) {
    return { x: xDirect, y, clamped: false };
  }

  // Off-screen time → clamp into the visible range and re-project against the
  // visible-range edge pixels. Without a visible range we cannot clamp, so the
  // point is unrenderable.
  if (!visibleRange) return null;

  const { from, to, fromX, toX } = visibleRange;
  let clampedX: number;
  if (time <= from) {
    clampedX = fromX;
  } else if (time >= to) {
    clampedX = toX;
  } else {
    // Interpolate within the range (defensive — should be projectable directly).
    const span = to - from;
    const frac = span === 0 ? 0 : (time - from) / span;
    clampedX = fromX + frac * (toX - fromX);
  }
  return { x: clampedX, y, clamped: true };
}

/** Squared distance from a point to a line segment (for trendline hit-test). */
function distSqToSegment(
  px: number,
  py: number,
  ax: number,
  ay: number,
  bx: number,
  by: number,
): number {
  const dx = bx - ax;
  const dy = by - ay;
  const lenSq = dx * dx + dy * dy;
  if (lenSq === 0) {
    const ex = px - ax;
    const ey = py - ay;
    return ex * ex + ey * ey;
  }
  let t = ((px - ax) * dx + (py - ay) * dy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  const cx = ax + t * dx;
  const cy = ay + t * dy;
  const ex = px - cx;
  const ey = py - cy;
  return ex * ex + ey * ey;
}

export interface HitTestableDrawing {
  id: string;
  kind: "horizontal" | "trendline";
  /** Already-projected pixel endpoints (post `projectAnchor`). */
  points: ProjectedPoint[];
}

/**
 * Hit-test a pointer `(x, y)` against projected drawings. A horizontal line is
 * hit when the cursor's y is within `tolerance` of the line's y (any x). A
 * trendline is hit when the cursor is within `tolerance` of the segment.
 * Returns the id of the topmost (last-drawn) hit, or null.
 */
export function hitTestDrawings(
  x: number,
  y: number,
  drawings: HitTestableDrawing[],
  tolerance = 6,
): string | null {
  const tolSq = tolerance * tolerance;
  // Iterate newest-first so the most-recently-drawn line wins overlaps.
  for (let i = drawings.length - 1; i >= 0; i--) {
    const d = drawings[i];
    if (d.kind === "horizontal") {
      const p = d.points[0];
      if (p && Math.abs(y - p.y) <= tolerance) return d.id;
    } else {
      const a = d.points[0];
      const b = d.points[1];
      if (a && b && distSqToSegment(x, y, a.x, a.y, b.x, b.y) <= tolSq) {
        return d.id;
      }
    }
  }
  return null;
}
