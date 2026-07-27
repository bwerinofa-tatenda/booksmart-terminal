/**
 * Small formatting + geometry helpers shared by the P4b overlay draw/compose
 * modules. Kept local (not `products/format.ts`, which needs HELLO facts) so the
 * overlay marker labels match the mockup verbatim (`+640` / `−280`, U+2212 minus).
 */

import type { MinuteBar } from '../engine/types';

const MINUS = '−'; // U+2212 (mockup minus glyph)

/** Signed compact magnitude for marker labels — `+640`, `−280`, `+1.2k`, `−3.4M`. */
export function compactSigned(v: number): string {
  const sign = v < 0 ? MINUS : '+';
  return sign + compactMagnitude(Math.abs(v));
}

/** Unsigned compact magnitude — `640`, `1.2k`, `3.4M`, `2.1B`. */
export function compactMagnitude(abs: number): string {
  if (abs >= 1e9) return `${trim(abs / 1e9)}B`;
  if (abs >= 1e6) return `${trim(abs / 1e6)}M`;
  if (abs >= 1e3) return `${trim(abs / 1e3)}k`;
  return String(Math.round(abs));
}

function trim(n: number): string {
  return n.toFixed(1).replace(/\.0$/, '');
}

/**
 * D10 relative marker radius: `clamp(22·sqrt(volume / maxSameKindInView), 6, 22)`.
 * `maxSameKindInView` is the largest same-kind object CURRENTLY IN VIEW; a
 * degenerate max (≤0) collapses to the floor.
 */
export function relativeRadius(volume: number, maxInView: number): number {
  if (!(maxInView > 0) || !(volume > 0)) return 6;
  const r = 22 * Math.sqrt(volume / maxInView);
  return Math.max(6, Math.min(22, r));
}

/**
 * The VISIBLE-slice index of the bar containing `tsEpoch` (epoch seconds) — the
 * greatest bar whose time is ≤ ts. Returns -1 (CULL) when ts is left of the first
 * visible bar OR beyond the LAST visible bar's own time window. Marks WITHIN the
 * last bar's window — including the developing bar at the live edge — still map to
 * `n-1`; marks newer than that window (genuinely off-screen right after a P4a
 * scroll-back) are CULLED rather than stacked onto the rightmost candle (which
 * would also inflate `maxSameKindInView`). Bar spacing is inferred from the last
 * two visible bars; `fallbackSpacing` (tf aggregation seconds) covers the
 * degenerate `n < 2` case. `vb` is ascending by time.
 */
export function visibleIndexForTs(
  vb: readonly MinuteBar[],
  tsEpoch: number,
  fallbackSpacing = 0,
): number {
  const n = vb.length;
  if (n === 0) return -1;
  if (tsEpoch < vb[0].time) return -1;
  const last = vb[n - 1].time;
  const barSpacing = n >= 2 ? last - vb[n - 2].time : fallbackSpacing;
  if (barSpacing > 0 && tsEpoch >= last + barSpacing) return -1; // beyond last bar window → cull
  if (tsEpoch >= last) return n - 1; // within last bar window (incl. developing/live bar)
  let lo = 0;
  let hi = n - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (vb[mid].time <= tsEpoch) lo = mid;
    else hi = mid - 1;
  }
  return lo;
}

/**
 * The FRACTIONAL visible-slice index for `tsEpoch` — for the bar `i` containing it,
 * `i + (ts − t_i)/(t_{i+1} − t_i)`. This is the DRAWING anchor map (spec §3);
 * `visibleIndexForTs` above is left alone on purpose. Snapping to a bar centre is
 * right for point marks (pins, prints) and wrong for a mark the operator placed by
 * eye: `i2x` is index-linear, so the snap is a ±half-slot error at EVERY timeframe
 * (~±3.7 px at a typical 150 slots across 1100 px) — more than half the 6 px hit
 * tolerance, so the endpoint would land visibly away from where the pointer released.
 *
 * NEVER returns −1. Out of range it EXTRAPOLATES on the nearest known interval (or
 * `fallbackSpacing`), so a drawing with one end off-screen clips at the pane edge
 * instead of vanishing — a drawing that disappears when you pan is
 * indistinguishable from a drawing you lost. Bars need not be evenly spaced: a ts
 * inside a session gap interpolates across the two bars bracketing it, which is
 * what the index-based x axis does with the gap anyway. `vb` is ascending by time.
 */
export function tsToFracIndex(
  vb: readonly MinuteBar[],
  tsEpoch: number,
  fallbackSpacing = 0,
): number {
  const n = vb.length;
  // No bars = no time axis. The draw pass bails before overlays run in that state.
  if (n === 0) return 0;
  if (n === 1) {
    return fallbackSpacing > 0 ? (tsEpoch - vb[0].time) / fallbackSpacing : 0;
  }
  if (tsEpoch < vb[0].time) {
    const span = vb[1].time - vb[0].time;
    return span > 0 ? (tsEpoch - vb[0].time) / span : 0;
  }
  const last = vb[n - 1].time;
  if (tsEpoch >= last) {
    const span = last - vb[n - 2].time || fallbackSpacing;
    return span > 0 ? n - 1 + (tsEpoch - last) / span : n - 1;
  }
  let lo = 0;
  let hi = n - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (vb[mid].time <= tsEpoch) lo = mid;
    else hi = mid - 1;
  }
  const span = vb[lo + 1].time - vb[lo].time;
  return span > 0 ? lo + (tsEpoch - vb[lo].time) / span : lo;
}

/**
 * The inverse of `tsToFracIndex` — a fractional visible index back to an epoch
 * second. The drag path needs it and cannot do without it: a pointer x becomes a
 * fractional index through `x2i`, but an anchor is stored in DATA space (§3), so a
 * move has to land back on a time. Extrapolates past both ends on the nearest
 * known interval, mirroring the forward map, so dragging an endpoint beyond the
 * visible window is a real move rather than a silent clamp onto the edge bar.
 */
export function fracIndexToTs(
  vb: readonly MinuteBar[],
  i: number,
  fallbackSpacing = 0,
): number {
  const n = vb.length;
  if (n === 0) return 0;
  if (n === 1) return vb[0].time + (fallbackSpacing > 0 ? i * fallbackSpacing : 0);
  if (i <= 0) return vb[0].time + i * (vb[1].time - vb[0].time);
  if (i >= n - 1) return vb[n - 1].time + (i - (n - 1)) * (vb[n - 1].time - vb[n - 2].time);
  const k = Math.floor(i);
  return vb[k].time + (i - k) * (vb[k + 1].time - vb[k].time);
}

/** Round a price to the product tick grid (stack/pull one-mark-per-tick-price). */
export function roundToTick(price: number, tickSize: number): number {
  if (!(tickSize > 0)) return price;
  return Math.round(price / tickSize) * tickSize;
}
