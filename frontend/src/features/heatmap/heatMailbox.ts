/**
 * The live column mailbox: bounded, newest-wins, drained in arrival order.
 *
 * STUB for the red commit (S7). `accept` decodes nothing and `drain` returns
 * nothing, so the arms fail on their own assertions.
 */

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
  accept(_frame: ArrayBuffer): void {
    return undefined;
  }

  drain(): HeatmapHistoryColumn[] {
    return [];
  }

  get size(): number {
    return 0;
  }
}
