/**
 * Price binning, shared by the heatmap shader, the resting band and the profile.
 *
 * The bin follows CSS pixels per tick rather than the timeframe, because the y-fit
 * changes row height on a fixed timeframe whenever the visible range changes. D500.
 */

/** Smallest row height the heatmap and the profile band keep, in CSS px. */
export const MIN_ROW_PX = 4;

/** The resting band prints a size beside each bar, so its floor is the glyph height. */
export const REST_MIN_ROW_PX = 10;

/** Bounds the shader loop and the merge; never binding on a 4096-row texture. */
export const MAX_BIN_TICKS = 64;

/** Ticks per bin so that one bin is at least `minPx` tall. 1 when a tick already is. */
export function binTicksFor(pxPerTick: number, minPx: number): number {
  if (!Number.isFinite(pxPerTick) || pxPerTick <= 0) return 1;
  return Math.min(MAX_BIN_TICKS, Math.max(1, Math.ceil(minPx / pxPerTick)));
}

/** Bins are aligned on ABSOLUTE tick index, so they do not move under a pan or a
 *  texture re-derive: bin `g` covers ticks `[g*binTicks, (g+1)*binTicks)`. */
export function binIndex(tick: number, binTicks: number): number {
  return Math.floor(tick / binTicks);
}

/** The price at the centre of bin `g`. */
export function binCentrePrice(g: number, binTicks: number, tickSize: number): number {
  return (g * binTicks + (binTicks - 1) / 2) * tickSize;
}

/** Pixels per tick from any monotonic price-to-y map. */
export function pxPerTickOf(px2y: (p: number) => number, lo: number, tickSize: number): number {
  return Math.abs(px2y(lo) - px2y(lo + tickSize));
}
