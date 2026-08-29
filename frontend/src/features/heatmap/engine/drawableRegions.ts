/**
 * Which regions a frame actually draws, and the bound on how many.
 *
 * The chart makes one region per run of time-contiguous bars, so a long
 * timeframe zoomed out over a tape with real holes can ask for thousands, each
 * costing its own draw call. This is the CPU half of `HeatmapEngine.draw`, kept
 * in its own module so it can be pinned without a WebGL context: jsdom has no
 * WebGL2, so `draw` itself returns at its context guard and reaches no loop.
 */

import type { DrawRegion } from './HeatmapEngine';

/**
 * The most regions one frame will draw.
 *
 * About seven is the worst case at a 168 hour lookback, so this is an order of
 * magnitude of headroom and still bounds the frame.
 */
export const MAX_DRAW_REGIONS = 64;

/**
 * The regions worth a draw call, or none at all past the cap.
 *
 * Past the cap nothing is drawn rather than the first `MAX_DRAW_REGIONS`, since
 * a partly drawn heatmap is a directional lie about the part it did not reach
 * and a blank pane is at least honest.
 *
 * @param dpr device pixel ratio: the width that decides is the device one a
 *   region rounds to, not its CSS width.
 */
export function drawableRegions(
  regions: readonly DrawRegion[],
  dpr: number,
): readonly DrawRegion[] {
  const wide = regions.filter(
    (r) => Math.round(r.x1 * dpr) - Math.round(r.x0 * dpr) > 0,
  );
  return wide.length > MAX_DRAW_REGIONS ? [] : wide;
}
