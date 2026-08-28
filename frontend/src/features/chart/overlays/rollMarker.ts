/**
 * D13: the contract roll marker. One vertical line at the moment the confirmed
 * front month moved, drawn in the engine's single post-price pass like every
 * other registered overlay (D22 seam -- a second synced canvas is FORBIDDEN).
 *
 * It exists because a roll is a discontinuity the tape does not explain. The
 * chart re-seeds against a different contract, so the price steps by the spread
 * between the two months and the volume profile restarts; without a mark there,
 * the trader is reading that step as something the market did.
 *
 * The epoch is the SERVER's (`HELLO.product.roll_epoch`), not this browser's.
 * The gate fires on a 21:15 UTC cron with nobody watching, so a client-side
 * "when did I see the contract change" would render almost never and would be
 * absent on the cold load the next morning, which is when the chart is actually
 * opened.
 */

import type { DrawContext, Overlay } from '../engine/types';
import { tsToFracIndex } from './format';

const DASH: readonly number[] = [4, 4];
const LABEL = 'ROLL';
/** Gap between the line's top and the caption's baseline. */
const LABEL_DY = 10;

/**
 * `getEpoch` is read on EVERY draw rather than captured: a roll arrives mid-
 * session as a fresh HELLO the client never asked for (D11), and this overlay is
 * registered once per controller, so a captured epoch would surface the marker
 * only after a remount.
 */
export function makeRollMarkerOverlay(getEpoch: () => number | null): Overlay {
  return {
    draw(dc: DrawContext) {
      const epoch = getEpoch();
      if (epoch === null) return;

      const { ctx: x, vb, colors: C, i2x, W, H, gut, padT, padB, FS, pushBand } = dc;
      if (vb.length === 0) return;

      const X = i2x(tsToFracIndex(vb, epoch));
      // `tsToFracIndex` extrapolates past both ends rather than returning a
      // sentinel, which is what a moment in time needs and what a bar index does
      // not, so the culling is this bound and nothing else. Without it a roll
      // older than the loaded window draws at a negative x, and one newer than
      // the view paints over the price axis chrome.
      if (X < 0 || X > W - gut) return;

      x.save();
      x.strokeStyle = C.mid;
      x.lineWidth = 1;
      x.setLineDash([...DASH]);
      x.beginPath();
      x.moveTo(X, padT);
      x.lineTo(X, H - padB);
      x.stroke();

      // Cleared here rather than left to `restore`: the engine hands ONE canvas
      // to every registered overlay in one pass, so a dash still set is
      // inherited by whatever draws next.
      x.setLineDash([]);

      // Named, because an unlabelled vertical line is not distinguishable from
      // the Locate flash or from a drawing the trader placed, and explaining the
      // discontinuity is the entire job.
      x.fillStyle = C.mid;
      x.font = `${FS}px ui-monospace, monospace`;
      x.textAlign = 'left';
      x.fillText(LABEL, X + 3, padT + LABEL_DY);
      x.restore();

      // MH7d. The only VERTICAL band in the index, and the only one that is a moment
      // rather than a price. The epoch is all this overlay is given, so it is all the
      // card can say: which contract the front month rolled from is not on the wire.
      pushBand?.({ x0: X, x1: X, y0: padT, y1: H - padB, axis: 'v', kind: 'roll', mark: { t: epoch } });
    },
  };
}
