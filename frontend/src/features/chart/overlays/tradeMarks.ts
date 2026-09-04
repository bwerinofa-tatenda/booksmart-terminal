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
 * Suppressing the alert ring while the tape is on would be simpler and costs a feature the
 * tape cannot carry: the enlarged label keys on `volume >= 3 * threshold`, and a tape row
 * has no threshold. That read "two features" until 2026-09-04; the second was the
 * follow-through star, which keyed on `trade_id` and so never matched, and which is gone.
 */

import type { LargeTradeLive } from './data';

/**
 * A tape row, minted at a NON-FINITE threshold.
 *
 * Both producers go through here - the history apply (`hydrate.ts` applyTrades) and the
 * live TRADE subscribe (`useOverlayData.ts`) - so the invariant has ONE definition. It had
 * two identical copies, and a mutation pass killed only the copy a test could reach; this
 * is the fix for that, not a convenience wrapper.
 *
 * `Infinity` is load-bearing twice over, and both failures are silent. `largeTrades.ts`
 * draws the enlarged size label at `volume >= 3 * threshold`, so a finite value labels the
 * whole tape rather than the outliers. And `store/overlayFloors.observe` rejects a
 * non-finite value, which is what stops a tape row publishing ITSELF as the backend alert
 * gate and moving the cut this module partitions on.
 */
export function tapeMark(row: Omit<LargeTradeLive, 'threshold'>): LargeTradeLive {
  return { ...row, threshold: Infinity };
}

/**
 * The prints to draw: every alert, plus the tape strictly below `floor`.
 *
 * `floor` is the OBSERVED backend gate from `store/overlayFloors`, never a frontend
 * constant. Unknown (`undefined`) cuts nothing, which is deliberate: the floor is unknown
 * only while no alert row has carried a threshold, so the alert ring is empty and there is
 * nothing to double-draw. That is precisely the quiet Asian session this exists for, and it
 * self-corrects on the first alert, whose parse publishes the floor before its row draws.
 *
 * The alert ring is returned by IDENTITY when the tape adds nothing, so the gear-off path
 * (the default, `minPrintSize` 0) allocates nothing per frame.
 */
export function partitionMarks(
  alerts: LargeTradeLive[],
  tape: LargeTradeLive[],
  floor: number | undefined,
): LargeTradeLive[] {
  if (tape.length === 0) return alerts;
  const cut = floor ?? Infinity;
  const below = tape.filter((t) => t.volume < cut);
  if (below.length === 0) return alerts;
  // Both rings are ascending on their own; interleaving them is what needs the sort, and
  // the draw loop reads left to right. `toSorted` is not available at this tsconfig target.
  return [...alerts, ...below].sort((a, b) => a.ts - b.ts);
}
