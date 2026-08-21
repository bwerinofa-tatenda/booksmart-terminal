/**
 * The live column mailbox: bounded, newest-wins, drained in arrival order.
 *
 * It exists because the socket delivers at the column cadence and the renderer
 * draws at the frame cadence, and neither waits for the other. A mailbox with
 * no bound would grow through a stalled tab; one that kept the OLDEST would
 * render a tail that recedes further from the present the longer the stall.
 */

import { decodeBkh2 } from './bkh2';
import type { HeatmapHistoryColumn } from './fetchHeatmapHistory';

/**
 * Four, where D13's SERVER mailbox keeps one, and the asymmetry is deliberate.
 * A server holding a backlog for a client that is not draining is holding stale
 * columns, so newest-wins is right there. Here the bytes have already arrived:
 * applying all four in order costs nothing and fills four ring slots that would
 * otherwise render as scars.
 */
export const HEAT_MAILBOX_CAPACITY = 4;

export class HeatMailbox {
  private columns: HeatmapHistoryColumn[] = [];

  /**
   * Decode one transferred frame and hold it.
   *
   * A malformed frame throws out of `decodeBkh2` and is not caught. The codec
   * has already matched the magic, so what is left to fail is a declared
   * `row_count` of zero or a level addressed outside the band, and both mean
   * the two codecs disagree about one artifact. Rendering a plausible
   * half-empty column instead is the outcome that decoder refuses by design.
   *
   * The parameter is an ArrayBuffer and not a view, so `new Uint8Array(frame)`
   * spans all of it by construction and there is no offset to lose here. The
   * offset half of council minor N6 is the PRODUCER's, and it is closed in
   * `frameToWorkerMessage`, which is what decides which buffer arrives.
   */
  accept(frame: ArrayBuffer): void {
    const column = decodeBkh2(new Uint8Array(frame));
    this.columns.push({ ts: column.header.epoch_ms, ...column });
    if (this.columns.length > HEAT_MAILBOX_CAPACITY) {
      this.columns = this.columns.slice(-HEAT_MAILBOX_CAPACITY);
    }
  }

  /** Everything held, oldest first, leaving the mailbox empty. */
  drain(): HeatmapHistoryColumn[] {
    const held = this.columns;
    this.columns = [];
    return held;
  }

  get size(): number {
    return this.columns.length;
  }
}
