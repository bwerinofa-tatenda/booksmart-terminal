/**
 * Event + signal pins overlay (§5 P4b "Pins"). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN). Glyph map LOCKED: absorption = square, sweep = diamond, level
 * reaction = flag-triangle (`var(--warn)`), signal = up/down arrow — a BUY is an
 * up-arrow (▲, bull color), a SELL a down-arrow (▼, bear color).
 * Absorption/sweep are side-colored and D10-sizable by volume; reactions/signals
 * have no wire volume → static size. Every drawn pin pushes one entry into the
 * frame's hit index, which is what the hover card reads (MH1b) — this REVERSES the
 * v2.0 rule of no hover tooltips on a canvas mark, per D453; the crosshair and the
 * OHLC readout are unaffected and the card is additive to both.
 * Signal pins ACTIVATE in P9 (SIGNAL_CREATED carries no price;
 * the P9 signal store supplies `entry_price`) — the `signals` array is empty here.
 *
 * D10 is computed IN-PASS from the visible slice (`dc.vb`); zero React/pixel state.
 */

import type { PinsGear, SizeMode } from '../../../store/overlaySettings';
import type { DrawContext, Overlay } from '../engine/types';
import type { BiasGroup, BiasPinLive, EventPinLive, ReactionPinLive, SignalPinLive } from './data';
import { relativeRadius, visibleIndexForTs } from './format';
import { circumradius } from './hitIndex';
import { getHoveredMark } from '../hoveredMark';

export interface PinsState {
  absorption: readonly EventPinLive[];
  sweeps: readonly EventPinLive[];
  reactions: readonly ReactionPinLive[];
  signals: readonly SignalPinLive[];
  /** Drawn in the bottom pad band at a time only, never at a price. */
  bias: readonly BiasPinLive[];
  gear: PinsGear;
}

const STATIC_PX = 8;
/** The bias capsule, 18 x 13 and FIXED: on a chart where every other mark is sized by
 *  volume, the one that never moves reads as a different kind of object within
 *  seconds. Section 4.2 of the bias-surface plan. */
const BIAS_W = 18;
const BIAS_H = 13;
/**
 * The capsule's row within the bottom axis band: under the axis line, over the 3px ticks
 * (F17). Exported for the collision arm in `ChartEngine.test.ts`, which is the only place
 * this row and the crosshair chip's `TIME_CHIP_ROW` are visible at the same time.
 */
export const BIAS_ROW = { offset: 1, height: BIAS_H } as const;
/** The unfilled part of the capsule, behind the conviction fill. */
const BIAS_GROUND_ALPHA = 0.25;
/** The tether at rest: 1px dotted, 18px, rising out of the band (section 4.2). It is the
 *  only part of a bias mark allowed above `H - padB`. */
const BIAS_TETHER = 18;
const BIAS_DASH = [1, 2];
/** The tick where an extended tether ends, so it stops AT a price and not in mid-plot. */
const BIAS_TERMINUS = 9;
/** Alpha for an INVALIDATED signal arrow (D75). Same glyph, same anchor, same
 *  color — only the opacity says "this call is dead". */
const INVALID_ALPHA = 0.35;

export function makePinsOverlay(getState: () => PinsState): Overlay {
  return {
    draw(dc) {
      if (!dc.ov.pins) return;
      const { absorption, sweeps, reactions, signals, bias, gear } = getState();
      if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
      if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
      if (gear.reactions) drawReactionPins(dc, reactions);
      if (gear.signals) drawSignalPins(dc, signals);
      // Last, so it sits over the other pins. It is also the only one drawn outside
      // the price field, so it competes with none of them for a pixel.
      if (gear.bias) drawBiasPins(dc, bias);
    },
  };
}

/** absorption (square) / sweep (diamond) — side color, D10 by volume. */
function drawEventPins(
  dc: DrawContext,
  pins: readonly EventPinLive[],
  sizeMode: SizeMode,
  kind: 'absorption' | 'sweep',
): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  const inView: { idx: number; p: EventPinLive }[] = [];
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    inView.push({ idx, p });
  }
  if (inView.length === 0) return;
  let maxVol = 1;
  for (const e of inView) if (e.p.volume > maxVol) maxVol = e.p.volume;

  for (const { idx, p } of inView) {
    const X = i2x(idx);
    const Y = px2y(p.price);
    const r = sizeMode === 'relative' ? relativeRadius(p.volume, maxVol) : STATIC_PX;
    x.fillStyle = p.side === 'B' ? C.bull : C.bear;
    x.strokeStyle = C.bg;
    x.lineWidth = 1.5;
    if (kind === 'absorption') {
      x.beginPath();
      x.rect(X - r, Y - r, r * 2, r * 2);
    } else {
      x.beginPath();
      x.moveTo(X, Y - r);
      x.lineTo(X + r, Y);
      x.lineTo(X, Y + r);
      x.lineTo(X - r, Y);
      x.closePath();
    }
    x.fill();
    x.stroke();
    // The square's corner sits at r * SQRT2, outside hitRadius(r) once r passes 7.243.
    // The diamond's vertices are at exactly r, so its circumradius IS r and the number
    // does not move; it is stated anyway, per D468 (MH9 C7).
    const shape = kind === 'absorption' ? 'square' : 'diamond';
    pushHit?.({ x: X, y: Y, r, hitR: circumradius(shape, r), kind, mark: p });
  }
}

/** level reaction — warn flag-triangle (no wire volume → static). */
function drawReactionPins(dc: DrawContext, pins: readonly ReactionPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const X = i2x(idx);
    const Y = px2y(p.price);
    const s = STATIC_PX;
    // flag: a pole with a right-pointing pennant.
    x.strokeStyle = C.warn;
    x.lineWidth = 1.5;
    x.beginPath();
    x.moveTo(X, Y - s);
    x.lineTo(X, Y + s);
    x.stroke();
    x.beginPath();
    x.moveTo(X, Y - s);
    x.lineTo(X + s, Y - s / 2);
    x.lineTo(X, Y);
    x.closePath();
    x.fillStyle = C.warn;
    x.fill();
    // The flag hangs to the right of its anchor, but the anchor IS the price, so the
    // hit disc centres there rather than on the pennant's own middle. The pennant tip is
    // the far corner, at s * sqrt(1.25) (D468).
    pushHit?.({ x: X, y: Y, r: s, hitR: circumradius('flag', s), kind: 'reaction', mark: p });
  }
}

/** signal — direction arrow: BUY = up-arrow (▲, bull), SELL = down-arrow (▼, bear).
 *  Same STATIC_PX size + centered (X,Y) anchor + bg-stroke as the retired circle,
 *  so hit-testing / positioning is unchanged (P9 supplies the price).
 *  An INVALIDATED signal draws the SAME arrow at INVALID_ALPHA (D75) — save/restore
 *  around it so the shared post-price pass hands the next overlay alpha=1 back. */
function drawSignalPins(dc: DrawContext, pins: readonly SignalPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  const s = STATIC_PX;
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const X = i2x(idx);
    const Y = px2y(p.price);
    if (p.invalidated) {
      x.save();
      x.globalAlpha = INVALID_ALPHA;
    }
    x.beginPath();
    if (p.dir === 'B') {
      // up arrow (▲) — apex up, base down.
      x.moveTo(X, Y - s);
      x.lineTo(X + s, Y + s);
      x.lineTo(X - s, Y + s);
    } else {
      // down arrow (▼) — apex down, base up.
      x.moveTo(X, Y + s);
      x.lineTo(X + s, Y - s);
      x.lineTo(X - s, Y - s);
    }
    x.closePath();
    x.fillStyle = p.dir === 'B' ? C.bull : C.bear;
    x.fill();
    x.lineWidth = 1.5;
    x.strokeStyle = C.bg;
    x.stroke();
    if (p.invalidated) x.restore();
    // An invalidated call is dimmed, not erased (D75), so it stays hittable: the card
    // is where the chart says WHY the arrow is dim.
    // Base corners at (+/-s, +/-s), so the arrow escapes its own hit disc exactly as the
    // square does. `s` is STATIC_PX and never volume-sized, so this is always the
    // narrow 0.31px case rather than the square's 6.11px at full size (MH9 C7).
    pushHit?.({ x: X, y: Y, r: s, hitR: circumradius('triangle', s), kind: 'signal', mark: p });
  }
}

/** The stadium outline, centred on (cx, cy). Built from arcs and lines rather than
 *  `roundRect` so the two ends are the same circle the hit circumradius is derived
 *  from, and so the path is one shape for fill, clip and stroke alike. */
function capsulePath(x: CanvasRenderingContext2D, cx: number, cy: number, r: number): void {
  const run = BIAS_W / 2 - r; // the straight section each side of centre
  x.beginPath();
  x.moveTo(cx - run, cy - r);
  x.lineTo(cx + run, cy - r);
  x.arc(cx + run, cy, r, -Math.PI / 2, Math.PI / 2);
  x.lineTo(cx - run, cy + r);
  x.arc(cx - run, cy, r, Math.PI / 2, -Math.PI / 2);
  x.closePath();
}

/**
 * The episode-emission bias mark: a fixed capsule in the bottom pad band, bottom-filled
 * to the conviction, with a side chevron inside.
 *
 * Drawn at a time and never at a price, because an emission is a reading of where the
 * book stands and not a tradeable call (section 4.1). It is never given the accent
 * colour either: gold is this palette's actionable, and withholding it is the single
 * reason a bias mark cannot be misread as a trade.
 */
function drawBiasPins(dc: DrawContext, pins: readonly BiasPinLive[]): void {
  const { ctx: x, vb, colors: C, H, padB, hi, lo, i2x, px2y, mix, pushHit } = dc;
  const r = BIAS_H / 2;
  const top = H - padB + BIAS_ROW.offset;
  const cy = top + r;
  const hovered = getHoveredMark();
  for (const [idx, group] of biasGroups(vb, pins)) {
    const p = group[0];
    const X = i2x(idx);
    const col = p.side === 'B' ? C.bull : C.bear;
    // The level is read off the GROUP LEAD, which is the one the card prints. Culled on
    // the drawn range because `px2y` answers for an off-range price without complaint,
    // and the tether would then run into the axis or off the top of the plot.
    const level = p.code === hovered ? p.levelPrice : null;
    const onScreen = level !== null && level >= lo && level <= hi;
    const tipY = onScreen ? px2y(level) : top - 1 - BIAS_TETHER;
    // Drawn first, so the capsule sits over its own root. Saved and restored around,
    // because a leaked dash would dot every overlay that draws after this pass.
    x.save();
    x.setLineDash(BIAS_DASH);
    x.beginPath();
    x.moveTo(X, top - 1);
    x.lineTo(X, tipY);
    x.strokeStyle = col;
    x.lineWidth = 1;
    x.stroke();
    x.restore();
    if (onScreen) {
      // Solid, so the tether ends AT a price rather than merely stopping in the plot.
      // Restated after the restore rather than inherited: the save that carries the dash
      // carries the stroke style with it, so the colour is gone by here.
      x.strokeStyle = col;
      x.lineWidth = 1;
      x.beginPath();
      x.moveTo(X - BIAS_TERMINUS / 2, tipY);
      x.lineTo(X + BIAS_TERMINUS / 2, tipY);
      x.stroke();
    }
    capsulePath(x, X, cy, r);
    x.fillStyle = mix(col, BIAS_GROUND_ALPHA);
    x.fill();
    if (p.conviction !== null) {
      // Clipped rather than drawn as a rect: a rect would square off the rounded ends
      // at whatever height the conviction lands on.
      const h = BIAS_H * Math.min(Math.max(p.conviction, 0), 1);
      x.save();
      x.beginPath();
      x.rect(X - BIAS_W / 2, top + BIAS_H - h, BIAS_W, h);
      x.clip();
      capsulePath(x, X, cy, r);
      x.fillStyle = col;
      x.fill();
      x.restore();
    }
    capsulePath(x, X, cy, r);
    x.strokeStyle = col;
    x.lineWidth = 1;
    x.stroke();
    drawBiasChevron(x, X, cy, p.side, C.bg);
    // `r` is the half-height and the circumradius reaches the flat end's far corner, so
    // the two differ here more than on any other mark: the capsule is the only one wider
    // than it is tall. D468 keeps them apart because `placeCard` reads `r`.
    pushHit?.({ x: X, y: cy, r, hitR: circumradius('capsule', r), kind: 'bias', mark: group });
  }
}

/**
 * Emissions in view, gathered by the bar they land on and ordered newest first.
 *
 * The collapse rule for L3 step 12, and it has no precedent in this file: nothing else
 * here clusters. It has to exist because the x axis is bar-quantised, so a burst that a
 * trader reads as three readings minutes apart is one pixel column, drawn as three
 * capsules stacked invisibly and pushed as three hit entries the picker cannot separate.
 */
function biasGroups(
  vb: DrawContext['vb'],
  pins: readonly BiasPinLive[],
): Map<number, BiasGroup> {
  const out = new Map<number, [BiasPinLive, ...BiasPinLive[]]>();
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const g = out.get(idx);
    if (g === undefined) out.set(idx, [p]);
    else g.push(p);
  }
  // Sorted, not assumed: the store's order is arrival order, and a hydrate can deliver an
  // older emission after a newer one. `code` breaks the same-second tie, because sort is
  // stable and the store's two entry paths tie oppositely, so ts alone is not a total
  // order and the lead would change on a reload.
  for (const g of out.values()) {
    g.sort((a, b) => b.ts - a.ts || (a.code < b.code ? -1 : a.code > b.code ? 1 : 0));
  }
  return out;
}

/** Up for a long case, down for a short one. Stroked in the background colour so it
 *  reads against both the filled and the unfilled part of the capsule. */
function drawBiasChevron(
  x: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  side: 'B' | 'S',
  stroke: string,
): void {
  const w = 3.5;
  const h = side === 'B' ? -2.5 : 2.5;
  x.beginPath();
  x.moveTo(cx - w, cy - h / 2);
  x.lineTo(cx, cy + h / 2);
  x.lineTo(cx + w, cy - h / 2);
  x.strokeStyle = stroke;
  x.lineWidth = 1.5;
  x.stroke();
}
