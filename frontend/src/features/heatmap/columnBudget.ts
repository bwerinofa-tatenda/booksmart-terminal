/**
 * The column budget a history request carries, derived from the plot's width.
 *
 * Not a tier rule, and that is the point of it being here rather than there.
 * `select_tier` (`repository.py:65`) records in its own docstring that the
 * client never runs one: only the server knows `TIER_SECONDS`, and
 * `fetchHeatmapHistory`'s cursor exists to pin the server's single choice
 * across pages. What the client owns is the pixel budget that rule is applied
 * to.
 */

import { RING_CAPACITY } from './engine/ring';

/** `MIN_MAX_COLUMNS` and `MAX_MAX_COLUMNS` (`repository.py:35-36`), mirrored so
 *  the client knows the budget it will be served and not merely the one it
 *  asked for. */
export const MIN_COLUMNS = 200;
const SERVER_MAX_COLUMNS = 4096;

/**
 * The tighter of the two ceilings, which is the client's own.
 *
 * The ring holds `RING_CAPACITY` slots and the book texture is that wide, so
 * past it `oldestDrawable` discards the rest however many the server was
 * willing to serve. Derived rather than written out, because a capacity that
 * moved without this moving is a pane whose left edge silently goes blank.
 */
export const MAX_COLUMNS = Math.min(SERVER_MAX_COLUMNS, RING_CAPACITY);

/**
 * Columns to ask for on a plot `cssWidth` wide, or `null` for a plot with no
 * width to spend yet.
 *
 * Device pixels rather than CSS pixels, because one column per device pixel is
 * what "not stretched" means for a texture. `null` rather than a fallback
 * before layout: a zero width clamps up to `MIN_COLUMNS`, and 200 columns over
 * any real span selects the coarsest tier, which is a 256-second bucket
 * answering a two-minute viewport.
 */
export function columnBudget(cssWidth: number, dpr: number): number | null {
  if (!Number.isFinite(cssWidth) || cssWidth <= 0 || !Number.isFinite(dpr) || dpr <= 0) {
    return null;
  }
  // Up rather than to nearest: short by one column is a whole tier coarser at
  // the boundary, and one column of slack costs nothing.
  const devicePixels = Math.ceil(cssWidth * dpr);
  return Math.max(MIN_COLUMNS, Math.min(devicePixels, MAX_COLUMNS));
}
