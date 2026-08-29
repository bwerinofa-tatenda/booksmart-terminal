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
 * Set by the daily timeframe, not by session breaks: the producer closes a run
 * at any missing bar, so a weekend is a gap, a run is a trading week, and a
 * decade of view is about 520 regions. Intraday is nowhere near it, at 10 to 16
 * measured feed holes per 168 hours. A region narrower than a device pixel is
 * dropped before the count, so the plot's own width bounds this above.
 */
export const MAX_DRAW_REGIONS = 512;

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
