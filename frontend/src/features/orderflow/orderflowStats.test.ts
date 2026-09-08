import { describe, expect, it } from 'vitest';
import {
  computeStats,
  computeStripMetrics,
  countSessionsInRange,
  fmtAge,
  pct,
} from './orderflowStats';
import type { TapeEvent } from './tapeEvent';

const SESSIONS = [
  { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
  { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
  { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
  { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
];

const D0 = 1_704_067_200; // 2024-01-01T00:00:00Z (clean UTC midnight)
const H = 3600;

function ev(o: Partial<TapeEvent>): TapeEvent {
  return {
    id: 'x', kind: 'ABSORPTION', ts: 0, px: null, size: null, side: null,
    badgeLabel: '', badgeVariant: 'neut', detail: '', bold: false, ftOrig: null, terminal: null,
    ...o,
  };
}

describe('computeStats (stat-tile inputs)', () => {
  it('counts HELD/BROKEN (S1/S2 only), distinct FT orig, large-trade count, total', () => {
    const rows: TapeEvent[] = [
      ev({ kind: 'LEVEL_REACTION', terminal: 'HELD' }),
      ev({ kind: 'LEVEL_REACTION', terminal: 'HELD' }),
      ev({ kind: 'LEVEL_REACTION', terminal: 'BROKEN' }),
      ev({ kind: 'LEVEL_REACTION', terminal: null }), // S3–S6 excluded
      ev({ kind: 'LARGE_TRADE_FT', ftOrig: 'A' }),
      ev({ kind: 'LARGE_TRADE_FT', ftOrig: 'A' }), // same orig, not distinct
      ev({ kind: 'LARGE_TRADE_FT', ftOrig: 'B' }),
      ev({ kind: 'LARGE_TRADE' }),
      ev({ kind: 'LARGE_TRADE' }),
    ];
    const s = computeStats(rows);
    expect(s.held).toBe(2);
    expect(s.broken).toBe(1);
    expect(s.ftDistinct).toBe(2); // A, B
    expect(s.ltCount).toBe(2);
    expect(s.total).toBe(9);
  });
});

describe('computeStripMetrics (live)', () => {
  it('rolling-1h count, ft rate, held%, last-LT age', () => {
    const now = 10_000;
    const rows: TapeEvent[] = [
      ev({ kind: 'LARGE_TRADE', ts: now - 100 }), // last LT 100s ago
      ev({ kind: 'LARGE_TRADE', ts: now - 5000 }), // older than 1h → not in EV/HR
      ev({ kind: 'LARGE_TRADE_FT', ftOrig: 'A', ts: now - 50 }),
      ev({ kind: 'LEVEL_REACTION', terminal: 'HELD', ts: now - 10 }),
      ev({ kind: 'LEVEL_REACTION', terminal: 'BROKEN', ts: now - 10 }),
    ];
    const m = computeStripMetrics(rows, now);
    expect(m.evPerHour).toBe(4); // all but the -5000 one
    expect(m.ftRatePct).toBeCloseTo(50); // 1 distinct orig / 2 large trades
    expect(m.heldPct).toBeCloseTo(50); // 1 held / (1+1)
    expect(m.lastLtAgeS).toBe(100);
  });

  it('guards division: no large trades → null rates, no LT → null age', () => {
    const m = computeStripMetrics([ev({ kind: 'ABSORPTION', ts: 0 })], 100);
    expect(m.ftRatePct).toBeNull();
    expect(m.heldPct).toBeNull();
    expect(m.lastLtAgeS).toBeNull();
  });
});

describe('pct + fmtAge', () => {
  it('pct guards zero denominator', () => {
    expect(pct(1, 4)).toBe(25);
    expect(pct(1, 0)).toBeNull();
  });
  it('fmtAge: seconds then Nm Ss', () => {
    expect(fmtAge(null)).toBe('—');
    expect(fmtAge(5)).toBe('5s');
    expect(fmtAge(65)).toBe('1m 5s');
  });
});

describe('countSessionsInRange (EVENTS/SESSION denominator)', () => {
  it('one session for a 1h window inside LONDON', () => {
    expect(countSessionsInRange(SESSIONS, D0 + 8 * H, D0 + 9 * H)).toBe(1);
  });
  it('four sessions across a full UTC day (prev-day SYDNEY excluded at the boundary)', () => {
    expect(countSessionsInRange(SESSIONS, D0, D0 + 24 * H)).toBe(4);
  });
  it('one session for the SYDNEY 21:00→00:00 window', () => {
    expect(countSessionsInRange(SESSIONS, D0 + 21 * H, D0 + 24 * H)).toBe(1);
  });
  it('zero for empty sessions or a non-positive range', () => {
    expect(countSessionsInRange([], D0, D0 + H)).toBe(0);
    expect(countSessionsInRange(SESSIONS, D0 + H, D0)).toBe(0);
  });
});
