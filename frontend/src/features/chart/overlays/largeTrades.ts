/**
 * Large-trade overlay (§5 P4b "large trades", D10). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN): side-colored bubbles with a 2px surface ring, D10 relative-in-view
 * OR static sizing, a size label when `volume ≥ 3 × threshold`
 * (calculations.md, supersedes the mock's absolute 150), and an optional
 * follow-through star at the bubble's centre.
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
 *  the two themes sit at #F4F4F1 and #0A0B0D, so the threshold is not delicate. */
function isLightSurface(hex: string): boolean {
  if (!hex.startsWith('#') || hex.length < 7) return false;
  const n = parseInt(hex.slice(1, 7), 16);
  if (Number.isNaN(n)) return false;
  return 0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 140;
}

/** Push `#rrggbb` toward black (`t < 0`) or white (`t > 0`) by `|t|`. Returns the
 *  input untouched when it is not a hex token, so a themeless test double or a
 *  missing custom property degrades to the plain side colour rather than to grey. */
function shade(hex: string, t: number): string {
  if (!hex.startsWith('#') || hex.length < 7) return hex;
  const n = parseInt(hex.slice(1, 7), 16);
  if (Number.isNaN(n)) return hex;
  const target = t > 0 ? 255 : 0;
  const k = Math.abs(t);
  const ch = (v: number) => Math.round(v + (target - v) * k);
  return `rgb(${ch((n >> 16) & 255)},${ch((n >> 8) & 255)},${ch(n & 255)})`;
}

export function makeLargeTradesOverlay(getState: () => LargeTradesState): Overlay {
  return {
    draw(dc) {
      if (!dc.ov.lt) return;
      const { marks, ftIds, gear } = getState();
      const { ctx: x, vb, colors: C, mix, px2y, i2x } = dc;

      const inView: { idx: number; m: LargeTradeLive }[] = [];
      for (const m of marks) {
        if (m.volume < gear.minPrintSize) continue;
        const idx = visibleIndexForTs(vb, m.ts);
        if (idx < 0) continue;
        inView.push({ idx, m });
      }
      if (inView.length === 0) return;

      let maxVol = 1;
      for (const e of inView) if (e.m.volume > maxVol) maxVol = e.m.volume;

      for (const { idx, m } of inView) {
        const X = i2x(idx);
        const Y = px2y(m.price);
        const r = gear.sizeMode === 'relative' ? relativeRadius(m.volume, maxVol) : Math.max(1, gear.staticPx);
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
        if (gear.ftBadges && ftIds.has(m.tradeId)) {
          // Same hue as the bubble it sits on, driven hard AWAY from the page: much
          // darker on a light theme, much lighter on a dark one (operator
          // 2026-07-26 — "the same colour would make it hard to see"). Taking the
          // side colour rather than the accent keeps FT reading as a property of
          // THIS print instead of as a separate mark laid over it.
          x.fillStyle = shade(m.side === 'B' ? C.bull : C.bear, isLightSurface(C.bg) ? -0.55 : 0.6);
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
