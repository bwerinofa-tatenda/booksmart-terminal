import { describe, expect, it } from 'vitest';
import { must } from '../../test/must';
import { tradingDayStartEpoch } from '../../products/tradingDay';
import { lastSessionWithData } from './lastSession';
import type { TapeEvent } from './tapeEvent';

const DAY_S = 86_400;

function ev(ts: number, id = `e${ts}`): TapeEvent {
  return {
    id,
    kind: 'ABSORPTION',
    ts,
    px: 2650,
    size: 100,
    side: 'BUY',
    badgeLabel: 'ABSORB',
    badgeVariant: 'bull',
    fields: '',
    bold: false,
    ftOrig: null,
    terminal: null,
  };
}

// Anchored off the real boundary helper rather than a hard-coded epoch, so the test
// asserts the 21:00-UTC trading-day rule itself and not a date it was written on.
const TODAY = tradingDayStartEpoch();
const FRIDAY = TODAY - 2 * DAY_S; // two boundaries back — the weekend gap

describe('lastSessionWithData', () => {
  it('returns null when the widened query found nothing either', () => {
    expect(lastSessionWithData([])).toBeNull();
  });

  it('pins to the newest trading day and drops the sessions below it', () => {
    const rows = [ev(FRIDAY + 3600), ev(FRIDAY + 60), ev(FRIDAY - 3600), ev(FRIDAY - 2 * DAY_S)];
    // `must` subsumes the `expect(s).not.toBeNull()` that stood here: it throws on
    // null, so reaching the assertions below already proves it.
    const s = must(lastSessionWithData(rows));
    expect(s.rows.map((r) => r.ts)).toEqual([FRIDAY + 3600, FRIDAY + 60]);
    expect(s.sinceS).toBe(FRIDAY);
    expect(s.beforeS).toBe(FRIDAY + DAY_S);
  });

  it('stamps AS OF from the newest row, not the first one handed in', () => {
    // Deliberately unsorted: the caller sorts newest-first, but the bounds must not
    // depend on that — a mis-sorted input would otherwise silently truncate a session.
    const s = must(lastSessionWithData([ev(FRIDAY + 60), ev(FRIDAY + 7200), ev(FRIDAY + 3600)]));
    expect(s.asOfS).toBe(FRIDAY + 7200);
    expect(s.rows).toHaveLength(3);
  });

  it('keeps a row exactly on the 21:00-UTC boundary (the session it opens)', () => {
    const s = must(lastSessionWithData([ev(FRIDAY + 10), ev(FRIDAY), ev(FRIDAY - 1)]));
    expect(s.rows.map((r) => r.ts)).toEqual([FRIDAY + 10, FRIDAY]);
  });

  it('a single row still yields its whole 24h session box for the tile denominator', () => {
    const s = must(lastSessionWithData([ev(FRIDAY + 12 * 3600)]));
    expect(s.beforeS - s.sinceS).toBe(DAY_S);
  });
});
