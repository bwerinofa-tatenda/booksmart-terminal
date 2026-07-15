/**
 * Large-trade overlay (§5 P4b "large trades", D10). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN): side-colored bubbles with a 2px surface ring, D10 relative-in-view
 * OR static sizing, a size label when `volume ≥ 3 × threshold`
 * (calculations.md, supersedes the mock's absolute 150), and an optional FT badge.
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
          x.fillStyle = C.acc;
          x.font = '7.5px Consolas,monospace';
          x.textAlign = 'center';
          x.fillText('FT', X, Y + r + 8);
        }
      }
    },
  };
}
