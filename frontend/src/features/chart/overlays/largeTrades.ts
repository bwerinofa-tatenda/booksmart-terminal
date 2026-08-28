/**
 * Large-trade overlay (§5 P4b "large trades", D10). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN): side-colored bubbles with a 2px surface ring, D10 relative-in-view
 * OR static sizing, a size label when `volume ≥ 3 × threshold`
 * (calculations.md, supersedes the mock's absolute 150), and an optional
 * follow-through star at the bubble's centre.
 *
 * Registered TWICE, as two `layer`s (D77): `base` under the pins overlay, `ft`
 * over it, so a follow-through print is never buried by an absorption square or a
 * sweep diamond landing on the same price and minute. Both layers still size from
 * the SAME in-view maximum — the split is z-order only and must not become a
 * second D10 denominator.
 *
 * D10 is computed IN-PASS from the visible slice (`dc.vb`) — `maxSameKindInView`
 * is the largest in-view large-trade volume — so it recomputes on every draw (i.e.
 * on visible-range change AND data update), rAF-coalesced by the P4a scheduler,
 * with ZERO React/pixel state (§0 lesson + D10).
 */

import type { LargeTradesGear } from '../../../store/overlaySettings';
import type { Overlay } from '../engine/types';
import type { LargeTradeLive } from './data';
import { relativeRadius, visibleIndexForTs } from './format';
import { circumradius } from './hitIndex';

export interface LargeTradesState {
  marks: readonly LargeTradeLive[];
  ftIds: ReadonlySet<string | number>;
  gear: LargeTradesGear;
}

/**
 * Follow-through marker: a five-point star at the bubble's CENTRE, sized as a
 * FRACTION of that bubble (operator 2026-07-26, revising the flat 4.2px it shipped
 * with the same morning — the star was unreadable on the large prints that matter
 * most). A star scaled by its own bubble is not a second magnitude channel: it
 * carries no information the bubble does not already carry, so it cannot disagree
 * with it — which is what the earlier "static by design" note was guarding against.
 *
 * 0.7 is derived, not chosen. `relativeRadius` floors bubbles at 6, so `0.7 × 6`
 * is exactly the 4.2 this replaced — the smallest prints keep the star they have
 * and every larger one grows, up to 15.4 at the 22px ceiling. It is also the
 * largest ratio that still leaves the bubble visible around the star: the bubble's
 * fill ends at `r − 1` under its 2px background stroke, which at the minimum radius
 * is 5px against a 4.2px star. No clamp is needed — a ratio below 1 cannot exceed
 * the bubble, including when "Static size (px)" is typed down to 1.
 */
const FT_RATIO = 0.7;
const FT_INNER_RATIO = 0.42;

/** `#rrggbb` → true when the token is a LIGHT surface. Read off `--bg0`, so the
 *  star follows the theme without the draw pass needing to know which one is
 *  active (D25 — tokens are re-read per draw, never cached). BT.601 weights;
 *  the two themes sit at #F4F4F1 and #0A0B0D, so the threshold is not delicate.
 *  A non-hex token (missing custom property, themeless test double) reads as
 *  DARK — the star then draws white, which is the pre-theme default. */
function isLightSurface(hex: string): boolean {
  if (!hex.startsWith('#') || hex.length < 7) return false;
  const n = parseInt(hex.slice(1, 7), 16);
  if (Number.isNaN(n)) return false;
  return 0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 140;
}

/** Which z-layer of the split registration this instance draws (D77). */
export type LargeTradeLayer = 'base' | 'ft';

export function makeLargeTradesOverlay(
  getState: () => LargeTradesState,
  layer: LargeTradeLayer,
): Overlay {
  return {
    draw(dc) {
      if (!dc.ov.lt) return;
      const { marks, ftIds, gear } = getState();
      const { ctx: x, vb, colors: C, mix, px2y, i2x, pushHit } = dc;

      const inView: { idx: number; m: LargeTradeLive; ft: boolean }[] = [];
      for (const m of marks) {
        if (m.volume < gear.minPrintSize) continue;
        const idx = visibleIndexForTs(vb, m.ts);
        if (idx < 0) continue;
        inView.push({ idx, m, ft: gear.ftBadges && ftIds.has(m.tradeId) });
      }
      if (inView.length === 0) return;

      // Over EVERY in-view print, not just this layer's share — the two layers must
      // agree on `maxSameKindInView` or the same print would change radius when it
      // gains a follow-through.
      let maxVol = 1;
      for (const e of inView) if (e.m.volume > maxVol) maxVol = e.m.volume;

      for (const { idx, m, ft } of inView) {
        if (ft !== (layer === 'ft')) continue;
        const X = i2x(idx);
        const Y = px2y(m.price);
        const r = gear.sizeMode === 'relative' ? relativeRadius(m.volume, maxVol) : Math.max(1, gear.staticPx);
        // The radius that DREW, not a nominal one: D10 sizes from the visible slice, so a
        // card anchored on anything else sits off the bubble it describes. A disc's
        // circumradius IS that radius; stated rather than omitted, per D468.
        pushHit?.({ x: X, y: Y, r, hitR: circumradius('disc', r), kind: 'largeTrade', mark: m });
        x.beginPath();
        x.arc(X, Y, r, 0, 7);
        x.fillStyle = mix(m.side === 'B' ? C.bull : C.bear, 0.78);
        x.fill();
        x.lineWidth = 2;
        x.strokeStyle = C.bg;
        x.stroke();
        if (m.volume >= 3 * m.threshold) {
          x.fillStyle = C.ink;
          x.font = '8px Consolas,monospace';
          x.textAlign = 'center';
          x.fillText(String(Math.round(m.volume)), X, Y - r - 3);
        }
        if (ft) {
          // Achromatic, one colour per theme: white on dark, black on light (operator
          // 2026-07-27). Supersedes the side-hue shading of the day before — a star
          // is only ever drawn INSIDE a bubble, so it always has a saturated backdrop
          // and never needs the hue to say which side it belongs to; the bubble
          // already does. One tone also stops FT reading as two different marks.
          x.fillStyle = isLightSurface(C.bg) ? '#000000' : '#ffffff';
          const sr = r * FT_RATIO;
          x.beginPath();
          for (let i = 0; i < 10; i++) {
            const rr = i % 2 === 0 ? sr : sr * FT_INNER_RATIO;
            const a = -Math.PI / 2 + (i * Math.PI) / 5;
            const sx = X + rr * Math.cos(a);
            const sy = Y + rr * Math.sin(a);
            if (i === 0) x.moveTo(sx, sy);
            else x.lineTo(sx, sy);
          }
          x.closePath();
          x.fill();
        }
      }
    },
  };
}
