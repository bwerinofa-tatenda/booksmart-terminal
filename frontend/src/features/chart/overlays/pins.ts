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
import type { BiasPinLive, EventPinLive, ReactionPinLive, SignalPinLive } from './data';
import { relativeRadius, visibleIndexForTs } from './format';
import { circumradius } from './hitIndex';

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
/** Alpha for an INVALIDATED signal arrow (D75). Same glyph, same anchor, same
 *  color — only the opacity says "this call is dead". */
const INVALID_ALPHA = 0.35;

export function makePinsOverlay(getState: () => PinsState): Overlay {
  return {
    draw(dc) {
      if (!dc.ov.pins) return;
      const { absorption, sweeps, reactions, signals, gear } = getState();
      if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
      if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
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
