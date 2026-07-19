import { describe, expect, it } from 'vitest';
import { buildHistorySegments } from './historyLevels';
import { currentSessionAnchor, sessionOpenForTradeDate } from '../../../products/tradingDay';
import type { MinuteBar } from '../engine/types';
import type { KeyLevelLive, LiqSample } from './data';

const bar = (time: number, px: number, vol = 10): MinuteBar => ({
  time,
  open: px,
  high: px + 1,
  low: px - 1,
  close: px,
  volume: vol,
  bidVolume: 5,
  askVolume: 5,
});

// Real session opens (EDT): trade date Thu Jul 16 2026 → open Wed 15th 18:00 ET, etc.
const openA = sessionOpenForTradeDate(Math.floor(Date.UTC(2026, 6, 16) / 1000));
const openB = sessionOpenForTradeDate(Math.floor(Date.UTC(2026, 6, 17) / 1000));
// Sunday Jul 19 12:00 UTC → current session open = Sat Jul 18 18:00 ET; A/B are completed.
const NOW_MS = Date.UTC(2026, 6, 19, 12);

const empty = {
  samples: new Map<number, LiqSample[]>(),
  keyLevels: new Map<number, KeyLevelLive>(),
  firstSeen: new Map<number, number>(),
};

describe('buildHistorySegments — per-session structural segments', () => {
  it('bounds each completed session [open → next open] with PDH/PDL-in-effect', () => {
    const bars = [
      bar(openA + 60, 100),
      bar(openA + 120, 105), // session A: high 106, low 99, close 105
      bar(openB + 60, 110),
      bar(openB + 120, 108), // session B (newest loaded)
    ];
    const lines = buildHistorySegments({ bars, binWidth: 1, mode: 'structural', nowMs: NOW_MS, ...empty });
    const sA = lines.filter((l) => l.fromTime === openA);
    const sB = lines.filter((l) => l.fromTime === openB);

    // session A: extremes + client VP trio; NO PDH (nothing before it).
    expect(sA.map((l) => l.d)).toEqual(expect.arrayContaining(['S-HIGH', 'S-LOW', 'POC', 'VAH', 'VAL']));
    expect(sA.find((l) => l.d === 'PDH')).toBeUndefined();
    expect(sA.every((l) => l.toTime === openB)).toBe(true); // ends at the next open
    expect(sA.every((l) => l.alpha === 0.3)).toBe(true);
    // classes resolve vs the session close (105): high above → res, low below → sup.
    expect(sA.find((l) => l.d === 'S-HIGH')?.cls).toBe('res');
    expect(sA.find((l) => l.d === 'S-LOW')?.cls).toBe('sup');

    // session B: PDH/PDL = session A's extremes ("as traders lived it").
    expect(sB.find((l) => l.d === 'PDH')?.px).toBe(106);
    expect(sB.find((l) => l.d === 'PDL')?.px).toBe(99);
    // last session in the buffer (no next open) → ends at its last bar +1m.
    expect(sB.every((l) => l.toTime === openB + 180)).toBe(true);

    // nothing at/after the current session open (the live layer owns it).
    expect(lines.every((l) => l.fromTime === openA || l.fromTime === openB)).toBe(true);
  });

  it('skips empty sessions (weekend hole) and carries PDH across the gap', () => {
    // Thu-trade-date session, an empty Sat session between, then the Sun-open session.
    const openSun = sessionOpenForTradeDate(Math.floor(Date.UTC(2026, 6, 20) / 1000)); // Sun 19th 18:00 ET
    const nowTue = Date.UTC(2026, 6, 21, 12); // current open = Mon 20th 18:00 ET → Sun session completed
    const bars = [bar(openB + 60, 100), bar(openSun + 60, 120)];
    const lines = buildHistorySegments({ bars, binWidth: 1, mode: 'structural', nowMs: nowTue, ...empty });
    const sundays = lines.filter((l) => l.fromTime === openSun);
    expect(sundays.find((l) => l.d === 'PDH')?.px).toBe(101); // Thu session high carried across
    // no segments anchored at the empty in-between opens.
    expect(lines.every((l) => l.fromTime === openB || l.fromTime === openSun)).toBe(true);
  });

  it('binWidth null → extremes render, VP trio omitted', () => {
    const bars = [bar(openA + 60, 100), bar(openB + 60, 110)];
    const lines = buildHistorySegments({ bars, binWidth: null, mode: 'structural', nowMs: NOW_MS, ...empty });
    expect(lines.some((l) => l.d === 'S-HIGH')).toBe(true);
    expect(lines.some((l) => l.d === 'POC')).toBe(false);
  });
});

describe('buildHistorySegments — dead-zone liquidity lifespans', () => {
  const currentOpen = currentSessionAnchor(NOW_MS).openEpoch;

  it('structural_liq adds spans for zones whose newest sample predates the current session', () => {
    const samples = new Map<number, LiqSample[]>([
      [2646, [{ ts: openA + 60, vol: 50 }, { ts: openA + 300, vol: 80 }]], // dead
      [2657, [{ ts: currentOpen + 10, vol: 40 }]], // alive → the live layer draws it
    ]);
    const keyLevels = new Map<number, KeyLevelLive>([
      [2646, { price: 2646.2, role: 'support', persistencePct: 0.9, avgVolume: 80 }],
    ]);
    const firstSeen = new Map<number, number>([[2646, openA + 30]]);
    const bars = [bar(openA + 60, 100)];
    const lines = buildHistorySegments({
      bars,
      binWidth: null,
      mode: 'structural_liq',
      samples,
      keyLevels,
      firstSeen,
      nowMs: NOW_MS,
    });
    const span = lines.find((l) => l.px === 2646.2);
    expect(span).toBeDefined();
    expect(span?.fromTime).toBe(openA + 30); // firstSeen wins over the first sample
    expect(span?.toTime).toBe(openA + 300); // ends at the last sample
    expect(span?.alpha).toBe(0.25);
    expect(span?.cls).toBe('sup');
    expect(span?.d).toBe(''); // no label — the span itself is the information
    expect(lines.some((l) => l.px === 2657)).toBe(false); // alive zone excluded
  });

  it("mode 'structural' renders no lifespans", () => {
    const samples = new Map<number, LiqSample[]>([[2646, [{ ts: openA + 60, vol: 50 }, { ts: openA + 300, vol: 80 }]]]);
    const bars = [bar(openA + 60, 100)];
    const lines = buildHistorySegments({
      bars,
      binWidth: null,
      mode: 'structural',
      samples,
      keyLevels: new Map(),
      firstSeen: new Map(),
      nowMs: NOW_MS,
    });
    expect(lines.some((l) => l.px === 2646)).toBe(false);
  });
});
