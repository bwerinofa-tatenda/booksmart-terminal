/**
 * D383 - the tape row's threshold, pinned at the producer.
 *
 * `useOverlayData.hydrate.test.tsx` drives this module through the hook and asserts on
 * `__overlayProbe`, which exposes the ring's LENGTH and its newest `ts` and nothing else.
 * That leaves the one field the partition depends on unobservable from there, so this file
 * calls the exported entry point directly and reads the row it built.
 */

import { describe, expect, it } from 'vitest';
import { applyOverlayHistory } from './hydrate';
import { createOverlayData } from './data';

const session = { tradeDate: 1_756_080_000, contract: 'GCZ6' };

const reply = (rows: Record<string, unknown>[]) => ({ rows });

describe('applyOverlayHistory - the trades domain claims no threshold', () => {
  it('mints every tape row at a NON-FINITE threshold, whatever the wire sent', () => {
    // Two things key off this and both fail silently if it goes finite. The draw loop
    // labels a print at `volume >= 3 * threshold` (`largeTrades.ts`), so a threshold of 0
    // labels the entire tape; and `overlayFloors.observe` rejects a non-finite value
    // (`store/overlayFloors.ts`), which is what stops a tape row publishing itself as the
    // backend ALERT gate and poisoning the partition's own cut.
    //
    // The second row carries a `threshold` off the wire that the real `trades` domain
    // never sends (`normalize_trade_history` projects the TradeModel columns only). It is
    // here because the likely defect is copying `applyLargeTrades`' own
    // `finiteNumber(r.threshold) ?? 0` into this path, and that copy is invisible against
    // rows with no such field.
    const data = createOverlayData();
    const applied = applyOverlayHistory(
      data,
      'trades',
      reply([
        { ts: 1_756_100_000, trade_id: 'GCZ6:1:1', price: 2650.4, volume: 3, side: 'BUY' },
        { ts: 1_756_100_060, trade_id: 'GCZ6:2:1', price: 2650.8, volume: 9, side: 'SELL', threshold: 20 },
      ]),
      0.1,
      session,
    );

    expect(applied).toBe(true);
    expect(data.trades.map((t) => t.threshold)).toEqual([Infinity, Infinity]);
  });
});

describe('applyOverlayHistory - a reactions page that draws nothing still changed something', () => {
  it('reports a change when every row is housekeeping but the shading moved', () => {
    // The return value is the domain's own did-anything-change flag, and the caller ORs it
    // across domains to decide whether to redraw. A page of purely housekeeping reactions
    // pushes no pin and still dresses the naked map, so returning false leaves the level
    // shading sitting in the data with nothing on screen until an unrelated event redraws.
    // Unobservable through `__overlayProbe`, which reads the map directly, so it is pinned
    // here for the same reason the threshold above is.
    const data = createOverlayData();
    const applied = applyOverlayHistory(
      data,
      'level_reactions',
      reply([{ ts: 1_756_100_000, level_price: 2650.4, naked: true, state: 'APPROACH', outcome: null }]),
      0.1,
      session,
    );

    expect(applied).toBe(true);
    expect(data.reactions).toHaveLength(0);
    expect(data.naked.get(2650.4)?.naked).toBe(true);
  });
});
