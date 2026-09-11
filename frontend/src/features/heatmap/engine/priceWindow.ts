/**
 * Where a price window lands in the ring texture, so the heatmap's y is the chart's y.
 *
 * The counterpart to `timeWindow.ts`, and it exists for the same reason: the
 * shader spreads all 4,096 texture rows over the canvas height, which couples y
 * to nothing outside the engine, while the chart fits y over its own low and
 * high. Behind the candles that reads as a heatmap whose prices do not line up
 * with the price they are drawn beside, which is worse than no heatmap.
 *
 * ⚠️ The row is resolved against the VIEWPORT base tick, not against a column's
 * own `base_tick`. `base_tick = mid_tick - 512` is recomputed every column
 * (`reDerive.ts`), so a column's own base walks with price; resolving against it
 * would give each column a different y for the same price, which is the defect
 * this module removes. The viewport base is the one thing every column in the
 * texture shares.
 *
 * A tick is an absolute index, `round(price / tick_size)`, the same arithmetic
 * the sampler keys its levels by. A ROW is `price_per_row` of those, which is
 * one on GC and ES and four on NQ (D557), so the two spaces are the same space
 * only at quantum one.
 */

import { TEX_ROWS } from './reDerive';

export interface PriceWindow {
  /** Price at the BOTTOM of the pane, where `gl_FragCoord.y` is zero. */
  loPrice: number;
  /** Price at the TOP. */
  hiPrice: number;
  tickSize: number;
}

export interface PriceWindowView {
  /** Texture row at the bottom edge, which the window may put outside the texture. */
  rowAtBottom: number;
  /** Texture rows the pane spans, bottom to top. */
  rowSpan: number;
}

/**
 * The rows to render, with a `null` window meaning the whole texture.
 *
 * That default is what the engine did before this module existed, and it has to
 * survive: `/dev/heatmap` sets no price window and the headless gate drives it.
 * A `null` base tick means nothing has been ingested, so there is no texture to
 * resolve against either way.
 */
export function viewForPrices(
  window: PriceWindow | null,
  viewportBaseTick: number | null,
  pricePerRow: number,
): PriceWindowView {
  if (window === null || viewportBaseTick === null) {
    return { rowAtBottom: 0, rowSpan: TEX_ROWS };
  }
  const { loPrice, hiPrice, tickSize } = window;
  return {
    // Subtracted here rather than in the shader. Both terms are absolute tick
    // indices in the tens of thousands and their difference is in the hundreds,
    // which is the same reason `timeWindow` hands the shader a slot. Only
    // `viewportBaseTick` is on the row grid, so the quotient is fractional
    // wherever the view does not start on a row, and `uRowAtBottom` is a float.
    rowAtBottom: (loPrice / tickSize - viewportBaseTick) / pricePerRow,
    rowSpan: (hiPrice - loPrice) / tickSize / pricePerRow,
  };
}
