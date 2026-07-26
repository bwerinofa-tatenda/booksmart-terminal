import { describe, expect, it } from 'vitest';
import { currentSessionAnchor, sessionCloses, sessionOpenForTradeDate, sessionOpensBetween, tradingDayStartEpoch } from './tradingDay';

// A fixed wall clock: 2026-07-13T10:00:00Z (before 21:00 UTC → boundary is the
// PREVIOUS day's 21:00).
const NOW = Date.UTC(2026, 6, 13, 10, 0, 0);
const BOUNDARY = Math.floor(Date.UTC(2026, 6, 12, 21, 0, 0) / 1000);

describe('tradingDayStartEpoch', () => {
  it('uses the previous 21:00 UTC before the 21:00 boundary', () => {
    expect(tradingDayStartEpoch(NOW)).toBe(BOUNDARY);
  });
  it('uses today 21:00 UTC once past it', () => {
    const afterOpen = Date.UTC(2026, 6, 13, 22, 0, 0);
    expect(tradingDayStartEpoch(afterOpen)).toBe(Math.floor(Date.UTC(2026, 6, 13, 21, 0, 0) / 1000));
  });
});

describe('currentSessionAnchor (house 18:00 ET trade-date convention)', () => {
  it('EDT afternoon: open = prior 18:00 ET, stamp = midnight-UTC of the current trade date', () => {
    // Fri 2026-07-17 14:00 ET = 18:00 UTC (EDT). Session opened Thu 18:00 ET = Thu 22:00 UTC;
    // trade date Fri 2026-07-17 → stamp Fri 00:00 UTC.
    const { openEpoch, tradeDateEpoch } = currentSessionAnchor(Date.UTC(2026, 6, 17, 18, 0, 0));
    expect(openEpoch).toBe(Math.floor(Date.UTC(2026, 6, 16, 22, 0, 0) / 1000));
    expect(tradeDateEpoch).toBe(Math.floor(Date.UTC(2026, 6, 17, 0, 0, 0) / 1000));
  });

  it('after 18:00 ET: open rolls to today 18:00 ET, trade date to tomorrow', () => {
    // Tue 2026-07-14 18:05 ET = 22:05 UTC (EDT). Session opened Tue 18:00 ET = 22:00 UTC;
    // trade date Wed 2026-07-15 → stamp Wed 00:00 UTC.
    const { openEpoch, tradeDateEpoch } = currentSessionAnchor(Date.UTC(2026, 6, 14, 22, 5, 0));
    expect(openEpoch).toBe(Math.floor(Date.UTC(2026, 6, 14, 22, 0, 0) / 1000));
    expect(tradeDateEpoch).toBe(Math.floor(Date.UTC(2026, 6, 15, 0, 0, 0) / 1000));
  });

  it('EST (winter): the 18:00 ET open is DST-correct at 23:00 UTC', () => {
    // Mon 2026-01-05 12:00 ET = 17:00 UTC (EST, UTC-5). Session opened Sun 18:00 ET = Sun
    // 23:00 UTC; trade date Mon 2026-01-05 → stamp Mon 00:00 UTC.
    const { openEpoch, tradeDateEpoch } = currentSessionAnchor(Date.UTC(2026, 0, 5, 17, 0, 0));
    expect(openEpoch).toBe(Math.floor(Date.UTC(2026, 0, 4, 23, 0, 0) / 1000));
    expect(tradeDateEpoch).toBe(Math.floor(Date.UTC(2026, 0, 5, 0, 0, 0) / 1000));
  });
});

describe('sessionCloses', () => {
  it('prior = the newest row strictly before the trading-day boundary', () => {
    const rows = [
      { time: BOUNDARY - 2 * 86400, close: 2600 },
      { time: BOUNDARY - 86400, close: 2650 }, // newest before boundary → prior
      { time: BOUNDARY + 3600, close: 2700 }, // the developing session's bar
    ];
    expect(sessionCloses(rows, NOW)).toEqual({ last: 2700, prev: 2650, prior: 2650 });
  });

  it('last/prev are the two newest rows regardless of the boundary (market shut)', () => {
    // A weekend: no bar above the boundary, so `prior` collapses onto `last` and only
    // last-vs-prev still describes a session that happened.
    const rows = [
      { time: BOUNDARY - 2 * 86400, close: 2600 },
      { time: BOUNDARY - 86400, close: 2650 },
    ];
    expect(sessionCloses(rows, NOW)).toEqual({ last: 2650, prev: 2600, prior: 2650 });
  });

  it('sorts by time — the wire order is ascending, and unsorted rows must not win', () => {
    const rows = [
      { time: BOUNDARY - 86400, close: 2650 },
      { time: BOUNDARY - 2 * 86400, close: 2600 },
      { time: BOUNDARY - 3 * 86400, close: 2500 },
    ];
    expect(sessionCloses(rows, NOW)).toEqual({ last: 2650, prev: 2600, prior: 2650 });
  });

  it('a single row yields no prev (Δ% dashes rather than a fabricated 0%)', () => {
    expect(sessionCloses([{ time: BOUNDARY - 10, close: 2640 }], NOW)).toEqual({
      last: 2640,
      prev: null,
      prior: 2640,
    });
  });

  it('prior stays null when every row is at/after the boundary', () => {
    expect(sessionCloses([{ time: BOUNDARY + 10, close: 2700 }], NOW).prior).toBeNull();
  });

  it('no usable rows → all null', () => {
    const empty = { last: null, prev: null, prior: null };
    expect(sessionCloses([], NOW)).toEqual(empty);
    expect(sessionCloses(null, NOW)).toEqual(empty);
  });

  it('ignores malformed rows', () => {
    const rows = [{ time: 'x', close: 1 }, { close: 2 }, { time: BOUNDARY - 10, close: 2640 }];
    expect(sessionCloses(rows, NOW)).toEqual({ last: 2640, prev: null, prior: 2640 });
  });
});

describe('sessionOpenForTradeDate (line-extent anchors)', () => {
  it('trade date D -> 18:00 ET on D-1 (EDT: 22:00 UTC)', () => {
    const tradeDate = Math.floor(Date.UTC(2026, 6, 17) / 1000); // Fri Jul 17 trade date
    expect(sessionOpenForTradeDate(tradeDate)).toBe(Math.floor(Date.UTC(2026, 6, 16, 22) / 1000));
  });
  it('EST trade date -> 23:00 UTC open', () => {
    const tradeDate = Math.floor(Date.UTC(2026, 0, 13) / 1000); // Tue Jan 13 (EST)
    expect(sessionOpenForTradeDate(tradeDate)).toBe(Math.floor(Date.UTC(2026, 0, 12, 23) / 1000));
  });
  it('round-trips currentSessionAnchor: open(tradeDateEpoch) === openEpoch', () => {
    const nowMs = Date.UTC(2026, 6, 16, 12, 0, 0); // mid-session
    const { openEpoch, tradeDateEpoch } = currentSessionAnchor(nowMs);
    expect(sessionOpenForTradeDate(tradeDateEpoch)).toBe(openEpoch);
  });
});

describe('sessionOpensBetween (history-layer session walk)', () => {
  it('walks one ET calendar day at a time across the span (EDT: 22:00 UTC opens)', () => {
    const from = Math.floor(Date.UTC(2026, 6, 16, 23) / 1000); // inside the Thu-16th 18:00 ET session
    const to = Math.floor(Date.UTC(2026, 6, 20, 1) / 1000); // inside the Sun-19th 18:00 ET session
    expect(sessionOpensBetween(from, to)).toEqual(
      [16, 17, 18, 19].map((day) => Math.floor(Date.UTC(2026, 6, day, 22) / 1000)),
    );
  });
});
