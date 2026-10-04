/**
 * D383 - the tape row's threshold, pinned at the producer.
 *
 * `useOverlayData.hydrate.test.tsx` drives this module through the hook and asserts on
 * `__overlayProbe`, which exposes the ring's LENGTH and its newest `ts` and nothing else.
 * That leaves the one field the partition depends on unobservable from there, so this file
 * calls the exported entry point directly and reads the row it built.
 */

import { describe, expect, it } from 'vitest';
import { applyOverlayHistory, fetchOverlayPages, type OverlayDomainSpec } from './hydrate';
import { createOverlayData, RING_CAPS } from './data';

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

describe('applyOverlayHistory - the absorption square anchors on the tape (D456)', () => {
  const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

  it('anchors an absorption pin on `last_trade_time`, not on the detector stamp', () => {
    // `timestamp` is when `_scan_deadlines` finalised the candidate, which trails the last
    // print by a median of 116 s on ES and by up to 1.8 h on three of four contracts. The
    // field is NOT in EPOCH_FIELDS, so it arrives as an ISO string and stays one.
    const data = createOverlayData();
    const applied = applyOverlayHistory(
      data,
      'absorption',
      reply([
        {
          timestamp: 1_756_103_600,
          last_trade_time: ISO(1_756_100_000),
          price_level: 2650.4,
          volume: 500,
          side: 'SELL',
        },
      ]),
      0.1,
      session,
    );

    expect(applied).toBe(true);
    expect(data.absorption.map((p) => p.ts)).toEqual([1_756_100_000]);
  });

  it('falls back to `timestamp` when the column is null', () => {
    // Nullable in the schema and null in 0 of 1,448 persisted rows, so this arm guards the
    // type rather than the data. Dropping the pin instead would lose the square outright.
    const data = createOverlayData();
    const applied = applyOverlayHistory(
      data,
      'absorption',
      reply([
        { timestamp: 1_756_103_600, last_trade_time: null, price_level: 2650.4, volume: 500, side: 'SELL' },
      ]),
      0.1,
      session,
    );

    expect(applied).toBe(true);
    expect(data.absorption.map((p) => p.ts)).toEqual([1_756_103_600]);
  });

  it('leaves the sweep diamond on `timestamp` even when the row carries the new field', () => {
    // Both domains share `applyEventPins`, and the sweep control measured no scan lag worth
    // correcting (ES p50 1.58 s against absorption's 116.33 s). The branch is on the domain
    // key rather than on which field is present, so putting `last_trade_time` on the sweep
    // wire later cannot move the diamond as a side effect.
    const data = createOverlayData();
    const applied = applyOverlayHistory(
      data,
      'sweeps',
      reply([
        {
          timestamp: 1_756_103_600,
          last_trade_time: ISO(1_756_100_000),
          price_level: 2651.4,
          volume: 700,
          side: 'BUY',
        },
      ]),
      0.1,
      session,
    );

    expect(applied).toBe(true);
    expect(data.sweeps.map((p) => p.ts)).toEqual([1_756_103_600]);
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

  // MH3b. `normalize_level_reaction_history` emits the same field names as the live
  // serializer minus `prev_state`, so a hydrated pin and a live one must be describable
  // by the same card. A pin that drops these on one path only would render one way on a
  // fresh load and another way after a reconnect.
  it('carries the tier, the role and the state onto a hydrated pin', () => {
    const data = createOverlayData();
    applyOverlayHistory(
      data,
      'level_reactions',
      reply([
        {
          ts: 1_756_100_000,
          level_price: 2650.4,
          naked: false,
          tier: 'C',
          kind: 'support',
          state: 'S1_CONFIRMED',
          outcome: 'S1_CONFIRMED',
        },
      ]),
      0.1,
      session,
    );

    expect(data.reactions).toHaveLength(1);
    expect(data.reactions[0]).toMatchObject({ tier: 'C', role: 'support', state: 'S1_CONFIRMED' });
  });

  // Mutation-driven. On a TERMINAL row `state` and `outcome` carry the same word, so the
  // arm above cannot tell which of the two the producer read. `drawsReactionPin` admits
  // TEST, REVERSAL_WATCH and BREAK_TEST on `state` alone with `outcome` null, and reading
  // `outcome` there leaves the card with no label at all.
  it('reads the state, not the outcome, on a pin that has no outcome yet', () => {
    const data = createOverlayData();
    applyOverlayHistory(
      data,
      'level_reactions',
      reply([{ ts: 1_756_100_000, level_price: 2650.4, tier: 'B', kind: 'resistance', state: 'TEST', outcome: null }]),
      0.1,
      session,
    );

    expect(data.reactions[0]).toMatchObject({ tier: 'B', role: 'resistance', state: 'TEST' });
  });

  // Mutation-driven. The history rows are `Record<string, unknown>`, so a field the query
  // did not project arrives undefined; `String(undefined)` would put `Tier undefined` on
  // the card, which the blank-tier path in `markerCardContent` exists to avoid.
  it('leaves a field the row omitted blank rather than stringifying it', () => {
    const data = createOverlayData();
    applyOverlayHistory(
      data,
      'level_reactions',
      reply([{ ts: 1_756_100_000, level_price: 2650.4, state: 'TEST', outcome: null }]),
      0.1,
      session,
    );

    expect(data.reactions[0]).toMatchObject({ tier: '', role: '', state: 'TEST' });
  });
});

describe('applyOverlayHistory - the large-trade ring is bounded', () => {
  it('keeps the newest alerts when a window holds more than the ring', () => {
    const data = createOverlayData();
    const over = 5;
    const total = RING_CAPS.largeTrade + over;
    const rows = Array.from({ length: total }, (_, i) => ({
      ts: 1_756_100_000 + i,
      trade_id: `LT${i}`,
      price: 7700,
      volume: 30,
      side: 'BUY',
      threshold: 25,
    }));

    applyOverlayHistory(data, 'large_trades', reply(rows), 0.25, session);

    expect(data.largeTrades.length, 'alerts held after a window larger than the ring').toBe(RING_CAPS.largeTrade);
    expect(data.largeTrades[0]?.tradeId, 'oldest alert kept').toBe(`LT${over}`);
    expect(data.largeTrades.at(-1)?.tradeId, 'newest alert kept').toBe(`LT${total - 1}`);
  });
});

describe('applyOverlayHistory - the large-trade ring stays in time order', () => {
  it('puts an older page behind the newer alerts already held', () => {
    // A scroll-back extension applies OLDER rows to a ring that already holds newer ones.
    const data = createOverlayData();
    const alert = (ts: number) => ({ ts, trade_id: `LT${ts}`, price: 7700, volume: 30, side: 'BUY', threshold: 25 });

    applyOverlayHistory(data, 'large_trades', reply([alert(1_756_100_300), alert(1_756_100_400)]), 0.25, session);
    applyOverlayHistory(data, 'large_trades', reply([alert(1_756_100_100), alert(1_756_100_200)]), 0.25, session);

    expect(data.largeTrades.map((m) => m.ts), 'alert times after an older page arrived second').toEqual([
      1_756_100_100, 1_756_100_200, 1_756_100_300, 1_756_100_400,
    ]);
  });
});

describe('fetchOverlayPages - paging one overlay domain older', () => {
  const spec: OverlayDomainSpec = { domain: 'large_trades', cursor: 'ts', limit: 2, maxRows: 100 };
  const row = (ts: number) => ({ ts, trade_id: `LT${ts}` });

  it('keeps the pages already read when a later page fails', async () => {
    let calls = 0;
    const fetchPage = () => {
      calls += 1;
      return calls === 1 ? Promise.resolve(reply([row(30), row(40)])) : Promise.reject(new Error('down'));
    };

    const out = await fetchOverlayPages(fetchPage, spec, 100);

    expect(out.rows.map((r) => r.trade_id), 'rows kept after page 2 failed').toEqual(['LT30', 'LT40']);
  });

  it('rejects when the first page fails', async () => {
    const fetchPage = () => Promise.reject(new Error('down'));

    await expect(fetchOverlayPages(fetchPage, spec, 100)).rejects.toThrow('down');
  });

  it('stops asking once it holds maxRows', async () => {
    const befores: number[] = [];
    // Every page is full and new, so only the row bound can end the loop; the tenth call
    // returns nothing, which ends a loop that ignored the bound.
    const fetchPage = (before: number) => {
      befores.push(before);
      return Promise.resolve(reply(befores.length > 9 ? [] : [row(before - 20), row(before - 10)]));
    };

    const out = await fetchOverlayPages(fetchPage, { ...spec, maxRows: 4 }, 1000);

    expect(befores.length, 'requests sent for a 4-row bound at 2 rows a page').toBe(2);
    expect(out.rows.map((r) => r.ts), 'rows returned, ascending').toEqual([961, 971, 980, 990]);
  });

  it('stops when a page brings nothing new', async () => {
    let calls = 0;
    // The same full page every time, as when a page's worth of alerts share one second. The
    // sixth call returns nothing, which ends a loop that ignored the repeat.
    const fetchPage = () => {
      calls += 1;
      return Promise.resolve(reply(calls > 5 ? [] : [row(30), row(40)]));
    };

    const out = await fetchOverlayPages(fetchPage, spec, 100);

    expect(calls, 'requests sent when every page repeats the first').toBe(2);
    expect(out.rows.map((r) => r.trade_id), 'rows kept when every page repeats the first').toEqual(['LT30', 'LT40']);
  });
});
