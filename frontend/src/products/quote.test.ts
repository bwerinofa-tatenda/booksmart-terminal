import { describe, expect, it } from 'vitest';
import { tileQuote } from './quote';
import { tradingDayStartEpoch, type SessionCloses } from './tradingDay';

// A fixed wall clock: 2026-07-26T15:00:00Z (a Sunday — boundary is Sat 21:00 UTC).
const NOW = Date.UTC(2026, 6, 26, 15, 0, 0);
const BOUNDARY = tradingDayStartEpoch(NOW);
const DAY_S = 86_400;

/** Friday's close over Thursday's — the pair the tiles fall back to over a weekend. */
const WEEKEND: SessionCloses = { last: 4055.2, prev: 4052, prior: 4055.2 };
/** Mid-session: a developing bar sits above the boundary, so prior ≠ last. */
const INTRADAY: SessionCloses = { last: 4060, prev: 4055.2, prior: 4055.2 };

describe('tileQuote', () => {
  it('a live tick prices the tile and denominates against prior', () => {
    const q = tileQuote(4070, undefined, INTRADAY, NOW);
    expect(q.price).toBe(4070);
    expect(q.pct).toBeCloseTo(((4070 - 4055.2) / 4055.2) * 100);
  });

  it('no tick falls back to the last two daily closes, NOT to prior (which is last)', () => {
    // The bug this exists for: last-vs-prior over a weekend is 4055.2 vs 4055.2 = 0%.
    const q = tileQuote(null, undefined, WEEKEND, NOW);
    expect(q.price).toBe(4055.2);
    expect(q.pct).toBeCloseTo(((4055.2 - 4052) / 4052) * 100);
    expect(q.pct).not.toBe(0);
  });

  it('drops a restored tick whose DATA predates the current trading day', () => {
    // GC's ring, measured 2026-07-26: a 2026-07-19 PRICE_TICK of 3998.25 against a
    // Friday close of 4055.2 — rendering it would invent a −1.4% move out of a fossil.
    const fossilEpoch = BOUNDARY - 7 * DAY_S;
    const q = tileQuote(3998.25, fossilEpoch, WEEKEND, NOW);
    expect(q.price).toBe(4055.2);
    expect(q.pct).toBeCloseTo(((4055.2 - 4052) / 4052) * 100);
  });

  it('keeps a restored tick from the CURRENT trading day (a mid-session restart)', () => {
    const q = tileQuote(4070, BOUNDARY + 60, INTRADAY, NOW);
    expect(q.price).toBe(4070);
    expect(q.pct).toBeCloseTo(((4070 - 4055.2) / 4055.2) * 100);
  });

  it('a live tick with no prior close dashes the pct rather than pairing with the bars', () => {
    // Mixing a live price with a bar-derived move would date the two differently.
    const q = tileQuote(4070, undefined, { last: 4055.2, prev: 4052, prior: null }, NOW);
    expect(q.price).toBe(4070);
    expect(q.pct).toBeNull();
  });

  it('one close and no tick prices the tile but dashes the pct (never a fake 0%)', () => {
    const q = tileQuote(null, undefined, { last: 4055.2, prev: null, prior: 4055.2 }, NOW);
    expect(q.price).toBe(4055.2);
    expect(q.pct).toBeNull();
  });

  it('nothing at all → both dash', () => {
    expect(tileQuote(null, undefined, { last: null, prev: null, prior: null }, NOW)).toEqual({
      price: null,
      pct: null,
    });
  });
});
