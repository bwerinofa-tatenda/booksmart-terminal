/**
 * Volume bars along the bottom of the price pane (operator 2026-09-21). They draw
 * in the engine's single post-price pass like every other registered overlay (D22
 * seam -- a second synced canvas is FORBIDDEN), and in the SAME pane as the
 * candles rather than a split one: the engine's layout is a horizontal band stack
 * with no vertical pane splitting in it, so an overlay is the form the request
 * already had.
 *
 * Two colour modes. RETURN repeats the candle's own `close >= open`, so it says
 * nothing the body does not and carries no sign risk. DELTA is `bidVolume -
 * askVolume`, and that sign is the one thing here that can be silently wrong:
 * `bidVolume` on this wire is the BUY aggressor, not the conventional at-the-bid
 * sell (D578, measured against `delta_metrics` over 1,258 five-minute windows).
 */

import type { VolumeGear } from '../../../store/overlaySettings';
import type { DrawContext, Overlay } from '../engine/types';

/** Share of the plot height the TALLEST visible bar takes. The candles have to stay
 *  readable through the band, which is the whole reason this is an overlay. */
const PANE_FRACTION = 0.18;
/** Fill alpha. Opaque bars would hide the lower part of every candle they sit under. */
const ALPHA = 0.38;
/** Body width as a share of the bar-slot pitch -- the engine's own candle figure, so
 *  a volume bar is exactly as wide as the candle above it at every zoom. */
const BODY_SHARE = 0.62;

/**
 * `getGear` is read on EVERY draw rather than captured: the overlay is registered
 * once per controller, so a captured colour mode would apply the trader's switch
 * only after a remount.
 */
export function makeVolumeBarsOverlay(getGear: () => VolumeGear): Overlay {
  return {
    draw(dc: DrawContext) {
      if (!dc.ov.vol) return;
      const { ctx: x, vb, colors: C, mix, i2x, H, padT, padB } = dc;
      if (vb.length === 0) return;

      let maxVol = 0;
      for (const b of vb) if (b.volume > maxVol) maxVol = b.volume;
      if (maxVol <= 0) return; // a window that never traded; nothing to scale against

      const floor = H - padB;
      const full = (H - padT - padB) * PANE_FRACTION;
      // The engine floors its candle body at 2 px; this floors at 1, because a 2 px
      // translucent bar in every slot under a sub-2 px pitch overlaps its neighbours
      // and compounds into one solid band rather than a row of bars.
      const w = Math.max(1, (i2x(1) - i2x(0)) * BODY_SHARE);
      const byDelta = getGear().colorMode === 'delta';

      x.save();
      for (let i = 0; i < vb.length; i++) {
        const b = vb[i];
        if (b.volume <= 0) continue;
        const h = (b.volume / maxVol) * full;
        const d = b.bidVolume - b.askVolume;
        // A bar carrying no split at all is balanced, not selling: daily rows store
        // both sides as 0 when the split was never recorded, and a window of those
        // painted red reads as distribution that did not happen.
        const hue = byDelta ? (d > 0 ? C.bull : d < 0 ? C.bear : C.mid) : b.close >= b.open ? C.bull : C.bear;
        x.fillStyle = mix(hue, ALPHA);
        x.fillRect(i2x(i) - w / 2, floor - h, w, h);
      }
      x.restore();
    },
  };
}
