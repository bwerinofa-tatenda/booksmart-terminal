/**
 * Bookmap bars — pure normalization math (Phase 6).
 *
 * Split out from the canvas overlay so the percentile-normalization + bid/ask
 * side classification can be unit-tested against a synthetic DEPTH_SNAPSHOT
 * without React / LWC / canvas.
 *
 * Each depth level becomes one axis-pinned horizontal bar. The bar width is
 * proportional to `bs + as` (total resting size at that price), normalized to
 * the percentile cutoff so a single outlier wall does not flatten every other
 * bar. A level is a BID when its price sits below the mid, an ASK when above.
 */

import type { DepthLevel } from "@/types/events";

export type BookmapSide = "bid" | "ask";

export interface BookmapBar {
  price: number;
  /** bs + as at this price. */
  total: number;
  /** Normalized width fraction in [0, 1] (relative to the percentile cap). */
  width: number;
  side: BookmapSide;
}

/**
 * Compute the percentile cap from a list of values. `pctl` ∈ (0,1]; the cap is
 * the value at that rank (nearest-rank). Returns 0 when the list is empty so
 * callers can guard the divide.
 */
export function percentileCap(values: number[], pctl: number): number {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const clampedPctl = Math.max(0, Math.min(1, pctl));
  // nearest-rank: rank in [1, n]
  const rank = Math.max(1, Math.ceil(clampedPctl * sorted.length));
  return sorted[rank - 1];
}

/**
 * Build the normalized bookmap bars from the latest snapshot.
 *
 * @param mid   The snapshot midpoint. When null, the bid/ask split falls back
 *              to the levels' own `bs`/`as` magnitude (a level is a bid if it
 *              has more bid size than ask size).
 * @param levels The depth levels of the LATEST snapshot only.
 * @param pctl  Percentile cutoff for width normalization (e.g. 0.95).
 */
export function buildBookmapBars(
  mid: number | null,
  levels: readonly DepthLevel[],
  pctl: number,
): BookmapBar[] {
  if (levels.length === 0) return [];

  const totals: number[] = [];
  for (const lvl of levels) {
    totals.push((lvl.bs ?? 0) + (lvl.as ?? 0));
  }

  const cap = percentileCap(totals, pctl);
  const denom = cap > 0 ? cap : 1;

  const bars: BookmapBar[] = [];
  for (let i = 0; i < levels.length; i++) {
    const lvl = levels[i];
    const total = totals[i];
    if (total <= 0) continue;

    let side: BookmapSide;
    if (mid !== null && Number.isFinite(mid)) {
      side = lvl.p < mid ? "bid" : "ask";
    } else {
      side = (lvl.bs ?? 0) >= (lvl.as ?? 0) ? "bid" : "ask";
    }

    bars.push({
      price: lvl.p,
      total,
      // Clamp to 1 so the values above the percentile cap saturate rather than
      // overflow the plot width.
      width: Math.min(1, total / denom),
      side,
    });
  }

  return bars;
}
