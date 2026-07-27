/**
 * Event + signal pins overlay (§5 P4b "Pins"). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN). Glyph map LOCKED: absorption = square, sweep = diamond, level
 * reaction = flag-triangle (`var(--warn)`), signal = up/down arrow — a BUY is an
 * up-arrow (▲, bull color), a SELL a down-arrow (▼, bear color).
 * Absorption/sweep are side-colored and D10-sizable by volume; reactions/signals
 * have no wire volume → static size. NO hover tooltips on any canvas mark (v2.0 —
 * crosshair only). Signal pins ACTIVATE in P9 (SIGNAL_CREATED carries no price;
 * the P9 signal store supplies `entry_price`) — the `signals` array is empty here.
 *
 * D10 is computed IN-PASS from the visible slice (`dc.vb`); zero React/pixel state.
 */

import type { PinsGear, SizeMode } from '../../../store/overlaySettings';
import type { DrawContext, Overlay } from '../engine/types';
import type { EventPinLive, ReactionPinLive, SignalPinLive } from './data';
import { relativeRadius, visibleIndexForTs } from './format';

export interface PinsState {
  absorption: readonly EventPinLive[];
  sweeps: readonly EventPinLive[];
  reactions: readonly ReactionPinLive[];
  signals: readonly SignalPinLive[];
  gear: PinsGear;
}

const STATIC_PX = 8;
/** Alpha for an INVALIDATED signal arrow (D75). Same glyph, same anchor, same
 *  color — only the opacity says "this call is dead". */
const INVALID_ALPHA = 0.35;

export function makePinsOverlay(getState: () => PinsState): Overlay {
  return {
    draw(dc) {
      if (!dc.ov.pins) return;
      const { absorption, sweeps, reactions, signals, gear } = getState();
      if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'square');
      if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'diamond');
      if (gear.reactions) drawReactionPins(dc, reactions);
      if (gear.signals) drawSignalPins(dc, signals);
    },
  };
}

/** absorption (square) / sweep (diamond) — side color, D10 by volume. */
function drawEventPins(
  dc: DrawContext,
  pins: readonly EventPinLive[],
  sizeMode: SizeMode,
  glyph: 'square' | 'diamond',
): void {
  const { ctx: x, vb, colors: C, px2y, i2x } = dc;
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
    if (glyph === 'square') {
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
  }
}

/** level reaction — warn flag-triangle (no wire volume → static). */
function drawReactionPins(dc: DrawContext, pins: readonly ReactionPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x } = dc;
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
  }
}

/** signal — direction arrow: BUY = up-arrow (▲, bull), SELL = down-arrow (▼, bear).
 *  Same STATIC_PX size + centered (X,Y) anchor + bg-stroke as the retired circle,
 *  so hit-testing / positioning is unchanged (P9 supplies the price).
 *  An INVALIDATED signal draws the SAME arrow at INVALID_ALPHA (D75) — save/restore
 *  around it so the shared post-price pass hands the next overlay alpha=1 back. */
function drawSignalPins(dc: DrawContext, pins: readonly SignalPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x } = dc;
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
  }
}
