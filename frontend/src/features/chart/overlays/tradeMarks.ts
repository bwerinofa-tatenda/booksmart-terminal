/**
 * D383 - compose the drawable print set out of the two rings the chart holds.
 *
 * `largeTrades` holds the prints that cleared the backend ALERT gate
 * (`threshold_contracts`, GC 20 / ES 25 / NQ 15). `trades` holds raw tape, fetched at a
 * drawing floor the trader chooses, and it is a measured SUPERSET of the alerts at exact
 * (instrument, ts, volume): 100.00 per cent on all three products. So the two rings
 * overlap, and concatenating them would draw every alert twice.
 *
 * The overlap is removed by a VOLUME PARTITION rather than by an identity dedup. The two
 * tables mint `trade_id` from independent counters and share none (measured 0 across
 * 2,130 alerts), and the (ts, price, volume, side) fallback collides on 6.036 per cent of
 * ES prints, so a dedup would silently delete real fills. A partition needs no identity:
 * tape rows strictly below the alert gate are exactly the rows the alert ring cannot hold.
 *
 * Suppressing the alert ring while the tape is on would be simpler and costs two features
 * the tape cannot carry - the enlarged label keys on `volume >= 3 * threshold`, and a tape
 * row has no threshold; the follow-through star keys on `trade_id`, which never matches.
 */

import type { LargeTradeLive } from './data';

export function partitionMarks(
  alerts: LargeTradeLive[],
  tape: LargeTradeLive[],
  floor: number | undefined,
): LargeTradeLive[] {
  // D383 red state: the tape ring is fetched, merged and capped, but not yet drawn.
  // `tradeMarks.test.ts` fails against this on purpose.
  void tape;
  void floor;
  return alerts;
}
