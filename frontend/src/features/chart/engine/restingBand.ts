/**
 * The resting-size band (G6, `docs/chart-gutter-redesign-plan.md` `:658-684`).
 *
 * Resting order size at a price, drawn as a horizontal bar in the ruled 90 px column
 * between the price axis and the label gutter. It used to be drawn inside the plot,
 * right-anchored at the candles' edge, by `levelsOverlay.ts`; GD1 gives it a column of
 * its own and this module owns what goes in it, because a new concern gets its own
 * module rather than another branch in an existing one.
 *
 * Geometry is DERIVED, not transcribed. The layout study's band is a CSS flex row with
 * percentage widths (`gutter-contention.html:996-1004`) and those do not transfer to a
 * canvas. The four pieces fill the ruled 90 exactly, at the worst case:
 *
 *   | size 24 | gap 4 | bar 58 | inset 4 |
 *   restX0                          restX1
 *
 * The printed size right-aligns 4px left of ITS OWN bar, per section 1's "printed
 * immediately to the left of the bar" (operator ruling 2026-08-17, over the fixed
 * 24px column this first shipped with). The table above is therefore the layout of
 * the full-length bar only; a shorter bar's number sits further right, and the 24px
 * field is what the geometry RESERVES, reached exactly when a bar is at `MAX_BAR`.
 *
 * The scale is RELATIVE and the cost is accepted by the design: each bar is measured
 * against the largest resting size CURRENTLY IN VIEW, so a bar's length means nothing
 * across two frames. The absolute number is what the printed size carries, which is why
 * the ruling puts it there.
 *
 * The per-bar anchor has a second accepted cost, and it is one the fixed column could not
 * have had. A short bar's number now sits inside the horizontal span that longer bars
 * occupy, so two levels close enough in y can put one number over another's bar. Under the
 * column every number was left of `restX0 + TEXT_W` and every bar started at or right of
 * it, which made the overlap impossible by construction. It needs the two prices within
 * about 7 px of each other, so it is a wide-range or dense-book case rather than the common
 * one, and it follows from the ruling rather than contradicting it. Recorded here so it is
 * read as a known consequence and not rediscovered as a defect.
 */

import { REST_MIN_ROW_PX, binCentrePrice, binIndex, binTicksFor, pxPerTickOf } from './priceBins';
import type { CobLevel, DrawContext } from './types';

/** Clear of the label gutter, so a full-length bar does not touch it. Not exported: the
 *  spec asserts the inset as a literal on purpose, so that changing this number fails
 *  there rather than moving the assertion with it. */
const RIGHT_INSET = 4;
/** The longest bar, which the visible maximum always gets. */
export const MAX_BAR = 58;
/** Between each printed size and its own bar's left edge. Not exported, for the
 *  reason above. */
const TEXT_GAP = 4;
/** What the ruled 90 leaves for the size field once the other three are taken, and four
 *  glyphs at the default 9.5 px monospace. Not used to POSITION anything: each bar's
 *  `textX` is derived from that bar's own left edge. The spec asserts the full-length
 *  bar's anchor lands at `restX0 + TEXT_W`, so a change to any of the four that stops
 *  them summing to the ruled width fails there rather than silently overlapping. */
export const TEXT_W = 24;
/** `gutter-contention.html:996-1004`. Below this a bar reads as nothing at all, and a
 *  level with resting size on it is never nothing. */
export const MIN_BAR = 3;
/** Bar thickness, unchanged from the in-plot form it replaces. */
const BAR_H = 5;

/**
 * Compact size for the 24 px field, in THREE tiers, where the plan (`:676`) writes two.
 * Its rule is "the integer below 1000 and one decimal with a `k` suffix at or above it",
 * and its constraint is "at most four characters". Those two disagree from 10,000 up:
 * `10.0k` is five characters and `99.5k`, which the plan lists as a test case, is five as
 * well. The constraint is the one derived from the ruled geometry, so the rule is what
 * gives: the decimal is dropped once the thousands are into double figures, which is
 * exactly where it stops fitting.
 *
 *   0 to 999        999     the integer
 *   1,000 to 9,949  9.9k    one decimal
 *   9,950 up        100k    the rounded integer
 *
 * The middle tier ends at 9,950 rather than 10,000 because `9.999` rounds UP to `10.0`,
 * so a cut at 10,000 would emit the five-character form for the last fifty lots below it.
 * Four characters hold to 999,499; the text is right-aligned and grows left, so anything
 * past that bleeds into the price axis rather than being clipped, and no product here has
 * a million lots resting at one price.
 */
export function formatRestingSize(size: number): string {
  if (size < 1000) return String(Math.round(size));
  const k = size / 1000;
  return k < 9.95 ? `${k.toFixed(1)}k` : `${Math.round(k)}k`;
}

/**
 * The largest resting size inside the candles-fit range. Off-range levels are excluded
 * for the same reason they draw nothing (operator order A/D1): the y-range is fit to the
 * candles, so a level outside it is not on screen, and letting one set the scale would
 * flatten every visible bar against something the trader cannot see.
 *
 * 0 when nothing is in range, which the caller reads as "no bars" rather than dividing
 * by it.
 */
export function visibleMax(cob: readonly CobLevel[], lo: number, hi: number): number {
  let max = 0;
  for (const l of cob) {
    if (l.px < lo || l.px > hi) continue;
    if (l.size > max) max = l.size;
  }
  return max;
}

/**
 * Levels sharing a price bin become one bar: summed size, hover price at the size-weighted
 * mean. Identity at `binTicks` 1, and at a tick size that has not landed yet, which
 * `DrawContext.tickSize` reports as 0 and which would otherwise divide every level to the
 * same infinite tick index.
 *
 * Bins are cut on the ABSOLUTE tick index (D500), so which levels merge does not move
 * under a pan and does not depend on what happened to arrive first. The feed's order of
 * first appearance is kept, so the printed sizes do not reshuffle between frames.
 */
export function mergeRestingLevels(
  cob: readonly CobLevel[],
  tickSize: number,
  binTicks: number,
): CobLevel[] {
  if (binTicks <= 1 || !(tickSize > 0)) return [...cob];
  const byBin = new Map<number, { size: number; weighted: number }>();
  for (const l of cob) {
    const g = binIndex(Math.round(l.px / tickSize), binTicks);
    const acc = byBin.get(g) ?? { size: 0, weighted: 0 };
    acc.size += l.size;
    acc.weighted += l.px * l.size;
    byBin.set(g, acc);
  }
  return [...byBin].map(([g, a]) => ({
    // A bin with no size at all has nothing to weight by, and 0/0 is a NaN price that the
    // range cull would silently drop.
    px: a.size > 0 ? a.weighted / a.size : binCentrePrice(g, binTicks, tickSize),
    size: a.size,
  }));
}

export interface RestingBandInput {
  /** The ruled column, `bands().restX0` and `restX1`. */
  band: { x0: number; x1: number };
  cob: readonly CobLevel[];
  lo: number;
  hi: number;
  /** The newest close. Above it is offered size, below it is bid. */
  lastPx: number;
  px2y: (v: number) => number;
  /** The product's tick, `DrawContext.tickSize`. `0` until the HELLO facts land. */
  tickSize: number;
  /** Ticks per bar row, from `binTicksFor`. 1 leaves the list and the geometry as they
   *  were, which is every zoom-in case. */
  binTicks: number;
}

interface RestingBar {
  x: number;
  y: number;
  w: number;
  h: number;
  /** `docs/heatmap-architecture-decisions.md:1644-1660`, red above the last trade and
   *  green below. Resolved to a token by the draw pass. */
  tone: 'bull' | 'bear';
  label: string;
  /** Right edge of the printed size: `TEXT_GAP` left of THIS bar's own left edge
   *  (section 1, operator ruling 2026-08-17). Moves with the bar as the relative scale
   *  moves it, which is the study's own flex-row behaviour. */
  textX: number;
  /** The row this bar was laid out from (MH7d). The layout otherwise keeps only the
   *  geometry, and the hover card needs the size and the price, not the pixels. */
  src: CobLevel;
}

export interface RestingBandLayout {
  bars: RestingBar[];
}

export function restingBandLayout(input: RestingBandInput): RestingBandLayout {
  const { band, lo, hi, lastPx, px2y, tickSize, binTicks } = input;
  // Merged FIRST, so the relative scale is set by the biggest merged wall rather than by
  // the biggest single level inside one.
  const cob = mergeRestingLevels(input.cob, tickSize, binTicks);
  const binned = binTicks > 1 && tickSize > 0;
  // Drawn at the bin CENTRE while `src.px` stays the weighted mean the hover reads: a bar
  // whose row shifts with where the size happened to sit would not tile the column.
  const rows = cob.map((l) => ({
    l,
    px: binned
      ? binCentrePrice(binIndex(Math.round(l.px / tickSize), binTicks), binTicks, tickSize)
      : l.px,
    size: l.size,
  }));
  // The cull and the scale both read that drawn row, never the weighted mean. The two sit
  // up to half a bin apart, and a bar the scale was not taken over is the one case whose
  // quotient can pass 1, which the length arithmetic below has no clamp for.
  const max = visibleMax(rows, lo, hi);
  const right = band.x1 - RIGHT_INSET;
  const bars: RestingBar[] = [];
  for (const r of rows) {
    if (r.px < lo || r.px > hi) continue;
    // `max > 0` is not a formality: every visible level can carry size 0, and 0/0 would
    // put NaN through both clamps and out the far side as a NaN width.
    // No ceiling clamp: `max` is the largest size in this same list, so the quotient is
    // at most 1 and the product at most `MAX_BAR` by construction. A `Math.min` here
    // would be unreachable, and the mutation round proves it, since removing it changes
    // no test. `MAX_BAR` still bounds the drawing; it is arithmetic rather than a clamp.
    const len = max > 0 ? (r.size / max) * MAX_BAR : MIN_BAR;
    const w = Math.max(MIN_BAR, len);
    bars.push({
      x: right - w,
      y: px2y(r.px) - BAR_H / 2,
      w,
      h: BAR_H,
      tone: r.l.px > lastPx ? 'bear' : 'bull',
      label: formatRestingSize(r.size),
      textX: right - w - TEXT_GAP,
      src: r.l,
    });
  }
  return { bars };
}

/** Paint the layout above. Nothing is decided here; see `restingBandLayout`. */
export function drawRestingBand(dc: DrawContext): void {
  const { ctx: x, bands: b, FS, hi, lo, px2y, colors: C, mix, levels, ov, lastPx, pushBand } = dc;
  if (!ov.cob || !levels) return;
  // REST_MIN_ROW_PX rather than MIN_ROW_PX: a bar carries a printed size and a 5 px glyph
  // row, so it needs more height than a heatmap cell before neighbours have to merge.
  const binTicks = binTicksFor(pxPerTickOf(px2y, lo, dc.tickSize), REST_MIN_ROW_PX);
  const { bars } = restingBandLayout({
    band: { x0: b.restX0, x1: b.restX1 },
    cob: levels.cob,
    lo,
    hi,
    lastPx,
    px2y,
    tickSize: dc.tickSize,
    binTicks,
  });
  if (bars.length === 0) return;
  x.save();
  x.font = `${FS - 1}px Consolas,monospace`;
  x.textAlign = 'right';
  for (const bar of bars) {
    const col = bar.tone === 'bear' ? C.bear : C.bull;
    x.fillStyle = mix(col, 0.55);
    x.fillRect(bar.x, bar.y, bar.w, bar.h);
    x.fillStyle = C.low;
    x.fillText(bar.label, bar.textX, bar.y + bar.h / 2 + 3);
    // MH7d, over the bar and not over the printed size: the number sits left of its own
    // bar and moves with the relative scale, so a band spanning both would reach across
    // whatever a shorter neighbour's bar occupies.
    pushBand?.({
      x0: bar.x,
      x1: bar.x + bar.w,
      y0: bar.y,
      y1: bar.y + bar.h,
      axis: 'h',
      kind: 'cob',
      mark: bar.src,
    });
  }
  x.restore();
}
