/**
 * MH3. What each drawn mark says on its card.
 *
 * The time is derived here through `Date.toTimeString` rather than through the
 * formatter the module uses, so an arm pins the VALUE and not the call. Asserting
 * `fmtTs(ts)` against a mapper that calls `fmtTs` agrees with itself in any
 * timezone, including one where both are wrong.
 */

import { describe, expect, it } from 'vitest';
import { markerCardContent } from './markerCardContent';
import type { LqmCluster, MarkHit } from './engine/types';
import type { EventPinLive, LargeTradeLive, ReactionPinLive, SignalPinLive } from './overlays/data';

const TS = 1_700_000_913;
/** Local `HH:MM:SS` for `TS`, derived independently of the module under test. */
const CLOCK = new Date(TS * 1000).toTimeString().slice(0, 8);

/** Geometry is MH1's and the card never reads it; one constant keeps it out of the way. */
const GEOM = { x: 100, y: 200, r: 8 };

function largeTrade(over: Partial<LargeTradeLive> = {}): MarkHit {
  const mark: LargeTradeLive = {
    ts: TS,
    tradeId: 'a1',
    price: 3450.5,
    volume: 120,
    side: 'B',
    threshold: 20,
    ...over,
  };
  return { ...GEOM, kind: 'largeTrade', mark };
}

function eventPin(kind: 'absorption' | 'sweep', over: Partial<EventPinLive> = {}): MarkHit {
  const mark: EventPinLive = { ts: TS, price: 3450.5, side: 'B', volume: 88, ...over };
  return { ...GEOM, kind, mark };
}

function signal(over: Partial<SignalPinLive> = {}): MarkHit {
  const mark: SignalPinLive = { ts: TS, price: 3450.5, dir: 'B', invalidated: false, ...over };
  return { ...GEOM, kind: 'signal', mark };
}

function reaction(over: Partial<ReactionPinLive> = {}): MarkHit {
  const mark: ReactionPinLive = { ts: TS, price: 3450.5, ...over };
  return { ...GEOM, kind: 'reaction', mark };
}

function cluster(over: Partial<LqmCluster> = {}): MarkHit {
  const mark: LqmCluster = { x: 100, ySum: 200, wSum: 1, net: 140, lastSide: 'stack', lastT: TS, ...over };
  return { ...GEOM, kind: 'lqm', mark };
}

/** The card's rows flattened to plain strings; tone is asserted separately where it matters. */
const text = (h: MarkHit, decimals = 1) => markerCardContent(h, decimals).rows.map((r) => r.map((s) => s.text).join(''));

describe('markerCardContent - large trades and the tape', () => {
  it('labels an alert-grade buy LARGE BUY', () => {
    const c = markerCardContent(largeTrade(), 1);
    expect(c.label).toBe('LARGE BUY');
    expect(c.accent).toBe('bull');
    expect(c.rows.map((r) => r.map((s) => s.text).join(''))).toEqual(['120 contracts @ 3450.5']);
    expect(c.time).toBe(CLOCK);
  });

  it('labels an alert-grade sell LARGE SELL', () => {
    const c = markerCardContent(largeTrade({ side: 'S' }), 1);
    expect(c.label).toBe('LARGE SELL');
    expect(c.accent).toBe('bear');
  });

  // D383: the chart draws two trade rings and `largeTrades.ts` draws both. A tape row is
  // minted at a NON-FINITE threshold (`tradeMarks.ts:37`), which is the only thing that
  // separates a print the backend alerted on from one the trader surfaced by lowering a
  // filter. One label across both would say those are the same thing.
  it('labels a sub-gate tape print BUY, not LARGE BUY', () => {
    expect(markerCardContent(largeTrade({ threshold: Infinity }), 1).label).toBe('BUY');
  });

  it('labels a sub-gate tape sell SELL', () => {
    const c = markerCardContent(largeTrade({ side: 'S', threshold: Infinity }), 1);
    expect(c.label).toBe('SELL');
    expect(c.accent).toBe('bear');
  });

  it('formats the price through the product decimals, not a fixed one', () => {
    expect(text(largeTrade({ price: 7751.75 }), 2)).toEqual(['120 contracts @ 7751.75']);
    expect(text(largeTrade({ price: 7751.75 }), 0)).toEqual(['120 contracts @ 7752']);
  });
});

describe('markerCardContent - event pins', () => {
  it('names the event and its side', () => {
    expect(markerCardContent(eventPin('absorption'), 1).label).toBe('ABSORPTION BUY');
    expect(markerCardContent(eventPin('absorption', { side: 'S' }), 1).label).toBe('ABSORPTION SELL');
    expect(markerCardContent(eventPin('sweep'), 1).label).toBe('SWEEP BUY');
    expect(markerCardContent(eventPin('sweep', { side: 'S' }), 1).label).toBe('SWEEP SELL');
  });

  it('carries the size and the price', () => {
    expect(text(eventPin('sweep'))).toEqual(['88 contracts @ 3450.5']);
  });

  it('accents by side', () => {
    expect(markerCardContent(eventPin('sweep'), 1).accent).toBe('bull');
    expect(markerCardContent(eventPin('sweep', { side: 'S' }), 1).accent).toBe('bear');
  });
});

describe('markerCardContent - signal pins', () => {
  it('reads the direction as LONG and SHORT rather than as a side', () => {
    expect(markerCardContent(signal(), 1).label).toBe('SIGNAL LONG');
    expect(markerCardContent(signal({ dir: 'S' }), 1).label).toBe('SIGNAL SHORT');
  });

  it('carries the price with no size, because a signal has none', () => {
    expect(text(signal())).toEqual(['@ 3450.5']);
  });

  // Mutation-driven. The size row is pinned to the product's decimals two describes up,
  // but the price-only row is formatted by a different helper, and every arm above it
  // uses a price whose raw toString already equals its one-decimal form. So a mapper
  // printing the raw number passed all of them.
  it('formats the price-only row through the product decimals too', () => {
    expect(text(signal({ price: 7751.75 }), 2)).toEqual(['@ 7751.75']);
    expect(text(signal({ price: 7751.75 }), 0)).toEqual(['@ 7752']);
  });

  // D75 keeps an invalidated call on the chart at reduced alpha, so the chart stays the
  // record of what was called and how it resolved. Without this line, hovering a dimmed
  // arrow says nothing about why it is dim.
  it('notes an invalidated call, and notes nothing on a live one', () => {
    expect(markerCardContent(signal({ invalidated: true }), 1).note).toBe('INVALIDATED');
    expect(markerCardContent(signal(), 1).note).toBeUndefined();
  });

  it('accents an invalidated call by its direction, the same as a live one', () => {
    // The de-emphasis is the mark's, not the card's: the card is up because the trader
    // asked for this one, so telling them the direction is the whole point of opening it.
    expect(markerCardContent(signal({ dir: 'S', invalidated: true }), 1).accent).toBe('bear');
  });
});

describe('markerCardContent - reaction pins (MH3 layer, expanded in MH3b)', () => {
  it('says what it can from the two fields the wire carries today', () => {
    const c = markerCardContent(reaction(), 1);
    expect(c.label).toBe('REACTION');
    expect(c.accent).toBe('neutral');
    expect(c.rows.map((r) => r.map((s) => s.text).join(''))).toEqual(['@ 3450.5']);
    expect(c.time).toBe(CLOCK);
  });

  it('formats its price through the product decimals', () => {
    expect(text(reaction({ price: 7751.75 }), 0)).toEqual(['@ 7752']);
  });
});

describe('markerCardContent - stack/pull clusters (MH3 layer, expanded in MH4)', () => {
  it('labels from the NET, which is what the marker draws', () => {
    expect(markerCardContent(cluster({ net: 140 }), 1).label).toBe('STACK');
    expect(markerCardContent(cluster({ net: -140 }), 1).label).toBe('PULL');
  });

  // `levelsOverlay.ts:229` draws a zero-net cluster from `lastSide`. The card has to use
  // the same tiebreak or it names a mark the opposite of the colour it was drawn in.
  it('breaks a zero net on lastSide, the same way the mark is drawn', () => {
    expect(markerCardContent(cluster({ net: 0, lastSide: 'stack' }), 1).label).toBe('STACK');
    expect(markerCardContent(cluster({ net: 0, lastSide: 'pull' }), 1).label).toBe('PULL');
  });

  it('accents with the label', () => {
    expect(markerCardContent(cluster({ net: 140 }), 1).accent).toBe('bull');
    expect(markerCardContent(cluster({ net: -140 }), 1).accent).toBe('bear');
  });

  it('carries the net, signed', () => {
    expect(text(cluster({ net: 140 }))).toEqual(['net +140']);
    expect(text(cluster({ net: -140 }))).toEqual(['net −140']);
  });

  it('times the cluster from its last event', () => {
    expect(markerCardContent(cluster(), 1).time).toBe(CLOCK);
  });
});
