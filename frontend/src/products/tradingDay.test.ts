import { describe, expect, it } from 'vitest';
import { priorDailyClose, tradingDayStartEpoch } from './tradingDay';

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

describe('priorDailyClose', () => {
  it('takes the newest row strictly before the trading-day boundary', () => {
    const rows = [
      { time: BOUNDARY - 2 * 86400, close: 2600 },
      { time: BOUNDARY - 86400, close: 2650 }, // newest before boundary → picked
      { time: BOUNDARY + 3600, close: 2700 }, // after boundary → ignored
    ];
    expect(priorDailyClose(rows, NOW)).toBe(2650);
  });

  it('returns null when no row precedes the boundary', () => {
    expect(priorDailyClose([{ time: BOUNDARY + 10, close: 2700 }], NOW)).toBeNull();
    expect(priorDailyClose([], NOW)).toBeNull();
    expect(priorDailyClose(null, NOW)).toBeNull();
  });

  it('ignores malformed rows', () => {
    const rows = [{ time: 'x', close: 1 }, { close: 2 }, { time: BOUNDARY - 10, close: 2640 }];
    expect(priorDailyClose(rows, NOW)).toBe(2640);
  });
});
