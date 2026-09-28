import { describe, expect, it } from 'vitest';
import {
  blocksAtFloor,
  buildKeyLevels,
  fmtAge,
  keyLevelsSummary,
  nearestLevel,
  roleBadge,
  sortKeyLevels,
} from './keyLevels';
import { reactionBadge, TERMINAL_STATES } from './levelReactions';
import { computeSessionRanges, type MinuteBar, type SessionRangeRow } from './sessionRanges';
import { tradeDateLabel } from '../../products/tradingDay';
import { buildMatrix } from './reactionsMatrix';
import type { SessionSpec } from '../../types/hello';

const TICK = 0.1;

function lvl(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    price_zone: 2650,
    zone_width_ticks: 3,
    avg_volume: 5000,
    role: 'support',
    event_type: 'NEW_LEVEL',
    persistence_pct: 0.8,
    distance_ticks: 10,
    timestamp: 1_780_000_000,
    ...overrides,
  };
}

describe('blocksAtFloor (D619)', () => {
  it('keeps only blocks at or above the signal floor', () => {
    const blocks = [
      { price: 1, size: 19 },
      { price: 2, size: 20 },
      { price: 3, size: 640 },
    ];
    expect(blocksAtFloor(blocks, 20).map((b) => b.price)).toEqual([2, 3]);
  });

  it('keeps nothing while the floor or a size is unknown', () => {
    expect(blocksAtFloor([{ price: 1, size: 640 }], null)).toEqual([]);
    expect(blocksAtFloor([{ price: 1, size: null }], 20)).toEqual([]);
  });
});

describe('buildKeyLevels', () => {
  it('dedups by tick-rounded price_zone keeping the newest timestamp', () => {
    const rows = [
      lvl({ price_zone: 2650, timestamp: 100, role: 'support' }),
      lvl({ price_zone: 2650.02, timestamp: 200, role: 'resistance' }), // same tick bucket, newer
    ];
    const out = buildKeyLevels(rows, [], [], TICK);
    expect(out).toHaveLength(1);
    expect(out[0].role).toBe('resistance'); // newer wins
    expect(out[0].ts).toBe(200);
  });

  it('flags BLK for a COB block within ε=3 ticks and NAKED for a naked reaction within 1 tick', () => {
    const rows = [lvl({ price_zone: 2650 })];
    const out = buildKeyLevels(
      rows,
      [{ price: 2650 + 2 * TICK }], // 2 ticks away → BLK ✓
      [{ price: 2650 + TICK, naked: true }], // 1 tick away, naked → NAKED ✓
      TICK,
    );
    expect(out[0].blk).toBe(true);
    expect(out[0].naked).toBe(true);
  });

  it('does not flag BLK beyond ε=3 ticks or NAKED beyond 1 tick / when naked=false', () => {
    const rows = [lvl({ price_zone: 2650 })];
    const out = buildKeyLevels(
      rows,
      [{ price: 2650 + 4 * TICK }], // 4 ticks → no BLK
      [
        { price: 2650 + 2 * TICK, naked: true }, // 2 ticks → too far
        { price: 2650, naked: false }, // in range but not naked
      ],
      TICK,
    );
    expect(out[0].blk).toBe(false);
    expect(out[0].naked).toBe(false);
  });

  it('maps every column field', () => {
    const [row] = buildKeyLevels([lvl({})], [], [], TICK);
    expect(row).toMatchObject({
      price: 2650,
      role: 'support',
      event: 'NEW_LEVEL',
      restVol: 5000,
      persistPct: 0.8,
      distTicks: 10,
      widthTicks: 3,
    });
  });
});

describe('sortKeyLevels + nearestLevel', () => {
  const rows = buildKeyLevels(
    [
      lvl({ price_zone: 2600, distance_ticks: 30 }),
      lvl({ price_zone: 2650, distance_ticks: 5 }),
      lvl({ price_zone: 2700, distance_ticks: 20 }),
    ],
    [],
    [],
    TICK,
  );

  it('sorts ascending / descending by the chosen field', () => {
    const asc = sortKeyLevels(rows, 'distTicks', 'asc').map((r) => r.distTicks);
    expect(asc).toEqual([5, 20, 30]);
    const desc = sortKeyLevels(rows, 'distTicks', 'desc').map((r) => r.distTicks);
    expect(desc).toEqual([30, 20, 5]);
  });

  it('sinks null values to the bottom regardless of direction', () => {
    const withNull = buildKeyLevels([lvl({ price_zone: 2680, distance_ticks: null })], [], [], TICK).concat(rows);
    const asc = sortKeyLevels(withNull, 'distTicks', 'asc');
    expect(asc[asc.length - 1].distTicks).toBeNull();
    const desc = sortKeyLevels(withNull, 'distTicks', 'desc');
    expect(desc[desc.length - 1].distTicks).toBeNull();
  });

  it('nearestLevel picks the smallest |distance_ticks|', () => {
    expect(nearestLevel(rows)?.distTicks).toBe(5);
  });

  it('keyLevelsSummary lists the nearest N levels as price+role-initial, nearest first', () => {
    const summaryRows = buildKeyLevels(
      [
        lvl({ price_zone: 2600, distance_ticks: 30, role: 'support' }),
        lvl({ price_zone: 2650, distance_ticks: 5, role: 'resistance' }),
        lvl({ price_zone: 2700, distance_ticks: -12, role: 'contested' }),
      ],
      [],
      [],
      TICK,
    );
    // nearest by |distTicks|: 5 (R) → -12 (C) → 30 (S); decimals 1
    expect(keyLevelsSummary(summaryRows, 1)).toBe('2650.0R · 2700.0C · 2600.0S');
    expect(keyLevelsSummary(summaryRows, 1, 1)).toBe('2650.0R'); // top-N honored
    expect(keyLevelsSummary([], 1)).toBe(''); // empty → ''
  });

  it('keyLevelsSummary omits the role initial for an unknown (—) role (no glued em-dash)', () => {
    const rows = buildKeyLevels([lvl({ price_zone: 2650, distance_ticks: 5, role: undefined })], [], [], TICK);
    expect(rows[0].role).toBe('—'); // buildKeyLevels fallback
    expect(keyLevelsSummary(rows, 1)).toBe('2650.0'); // price only, no "—" suffix
  });
});

/**
 * B12 — DIST is derived from the live price, not the wire's frozen `distance_ticks`.
 * The fixture IS the measured sweep frame from the register: GC last 4056.2, where
 * levels refreshed 11 s earlier were exact, 10-minute-old levels were off by exactly
 * −11 ticks (all computed when price was 4055.1), and 3-hour-old levels read 0.
 */
describe('buildKeyLevels DIST derivation (B12)', () => {
  const LAST = 4056.2;
  //            price    stale wire value   true distance from LAST
  const FRAME: readonly [number, number, number][] = [
    [4058.0, 18, 18], // 11s old — wire happened to be right
    [4054.0, 22, 22], // 11s old — wire happened to be right
    [4050.0, 51, 62], // 10m old — wire off by −11
    [4042.0, 131, 142], // 10m old — wire off by −11
    [4074.0, 0, 178], // 3h old — wire reads 0
    [4080.0, 0, 238], // 3h old — wire reads 0
  ];
  const rows = FRAME.map(([price_zone, distance_ticks]) => lvl({ price_zone, distance_ticks }));

  it('recomputes every distance against the live price, ignoring the stale wire value', () => {
    const out = buildKeyLevels(rows, [], [], TICK, LAST);
    const byPrice = new Map(out.map((r) => [r.price, r.distTicks]));
    for (const [price, stale, actual] of FRAME) {
      expect(byPrice.get(price)).toBe(actual);
      if (stale !== actual) expect(byPrice.get(price)).not.toBe(stale);
    }
  });

  it('is absolute, so levels above and below both read positive', () => {
    // 4058.0 is above LAST and 4054.0 below; the wire's own convention is unsigned.
    const out = buildKeyLevels(rows, [], [], TICK, LAST);
    for (const r of out) expect(r.distTicks).toBeGreaterThanOrEqual(0);
  });

  it('fixes the ORDERING, not just the number — the nearest level sorts first', () => {
    // The stale frame sorts the two 3h-old levels (wire value 0) to the top, 178 and
    // 238 ticks away, while the genuinely nearest level at 18 ticks sinks below them.
    const stale = sortKeyLevels(buildKeyLevels(rows, [], [], TICK), 'distTicks', 'asc');
    expect(stale[0].price).toBe(4074.0);

    const live = sortKeyLevels(buildKeyLevels(rows, [], [], TICK, LAST), 'distTicks', 'asc');
    expect(live[0].price).toBe(4058.0);
    expect(live[1].price).toBe(4054.0);
  });

  it('corrects the NEAREST LVL chip, which reads the same field', () => {
    expect(nearestLevel(buildKeyLevels(rows, [], [], TICK))?.price).toBe(4074.0);
    expect(nearestLevel(buildKeyLevels(rows, [], [], TICK, LAST))?.price).toBe(4058.0);
  });

  it('falls back to the wire value with no live price, and on a zero tick size', () => {
    const noPrice = buildKeyLevels(rows, [], [], TICK, null);
    expect(noPrice.find((r) => r.price === 4050.0)?.distTicks).toBe(51);
    // tick 0 would make the division meaningless rather than merely wrong.
    const noTick = buildKeyLevels(rows, [], [], 0, LAST);
    expect(noTick.find((r) => r.price === 4050.0)?.distTicks).toBe(51);
  });
});

describe('fmtAge + roleBadge', () => {
  it('formats compact ages from a now clock', () => {
    const now = 1_000_000 * 1000; // ms
    expect(fmtAge(1_000_000 - 30, now)).toBe('30s');
    expect(fmtAge(1_000_000 - 120, now)).toBe('2m');
    expect(fmtAge(1_000_000 - 7200, now)).toBe('2h');
    expect(fmtAge(1_000_000 - 2 * 86400, now)).toBe('2d');
    expect(fmtAge(null, now)).toBe('—');
  });

  it('maps roles to badge variants (contested → warn phase class)', () => {
    expect(roleBadge('support')).toEqual({ variant: 'bull' });
    expect(roleBadge('resistance')).toEqual({ variant: 'bear' });
    expect(roleBadge('contested')).toEqual({ variant: 'neut', cls: 'warn' });
  });
});

describe('reactionBadge vocabularies', () => {
  it('maps the six terminal outcomes', () => {
    expect(reactionBadge('S1_CONFIRMED')).toEqual({ variant: 'bull', label: 'HELD' });
    expect(reactionBadge('S2_CONFIRMED')).toEqual({ variant: 'bear', label: 'BROKEN' });
    expect(reactionBadge('S3_CONFIRMED')).toEqual({ variant: 'neut', cls: 'warn', label: 'TRAP' });
    expect(reactionBadge('S4_BALANCE')).toEqual({ variant: 'neut', label: 'BALANCE' });
    expect(reactionBadge('S5_WATCH')).toEqual({ variant: 'neut', label: 'WATCH' });
    expect(reactionBadge('S6_PHANTOM')).toEqual({ variant: 'neut', cls: 'muted', label: 'PHANTOM' });
  });

  it('maps non-terminal states (TRACKING neut, transitions warn)', () => {
    expect(reactionBadge('TRACKING')).toEqual({ variant: 'neut', label: 'TRACKING' });
    for (const s of ['APPROACH', 'TEST', 'REVERSAL_WATCH', 'BREAK_TEST']) {
      expect(reactionBadge(s)).toEqual({ variant: 'neut', cls: 'warn', label: s });
    }
  });

  it('maps the naked and value-edge terminals, and says which kind of level', () => {
    // The FSM has TEN terminal states and this module named six, so the other four
    // reached the badge's fallback and a trader read the raw `NAKED_HOLD` off the
    // card. `level_reaction.py:56-64` is where all ten are declared.
    //
    // The label repeats what the S1/S2 pair already says, deliberately: the outcome is
    // the first thing asked of a level, and a separate `NAKED_HELD` would make one
    // outcome read as two. What differs is the KIND of level, so that goes in its own
    // field rather than into the word.
    expect(reactionBadge('NAKED_HOLD')).toEqual({ variant: 'bull', label: 'HELD', qualifier: 'naked' });
    expect(reactionBadge('NAKED_BREAK')).toEqual({ variant: 'bear', label: 'BROKEN', qualifier: 'naked' });
    expect(reactionBadge('VALUE_REJECT_CONFIRMED')).toEqual({
      variant: 'bull',
      label: 'REJECTED',
      qualifier: 'value edge',
    });
    expect(reactionBadge('VALUE_BREAK')).toEqual({
      variant: 'bear',
      label: 'BROKEN',
      qualifier: 'value edge',
    });
  });

  it('leaves the six original terminals unqualified', () => {
    // The control on the field. A qualifier defaulted onto every badge would satisfy
    // the arm above while saying nothing about the level, and the six S* outcomes are
    // exactly the ones that carry no such distinction.
    for (const s of TERMINAL_STATES) {
      expect(reactionBadge(s)).not.toHaveProperty('qualifier');
    }
  });
});

describe('computeSessionRanges', () => {
  const sessions: SessionSpec[] = [
    { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
    { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
    { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
    { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
  ];
  // now = 2026-07-14T03:00Z → trading day started 2026-07-13T21:00Z; ASIA is live.
  const nowMs = Date.UTC(2026, 6, 14, 3, 0, 0);
  const dayStart = Math.floor(Date.UTC(2026, 6, 13, 21, 0, 0) / 1000);
  const by = (rows: readonly SessionRangeRow[]): Record<string, SessionRangeRow> =>
    Object.fromEntries(rows.map((r) => [r.name, r]));

  it('classifies status and computes live/closed extremes with partial → "—"', () => {
    const bars: MinuteBar[] = [
      { t: dayStart, hi: 100, lo: 90, delta: null }, // SYDNEY open covered
      { t: dayStart + 3600, hi: 110, lo: 95, delta: null }, // SYDNEY 22:00
      { t: dayStart + 4 * 3600, hi: 120, lo: 100, delta: null }, // ASIA 01:00
    ];
    const out = computeSessionRanges(sessions, bars, nowMs);
    const rows = by(out.rows);

    expect(out.fallback).toBe(false);
    expect(out.dayStartS).toBe(dayStart);

    expect(rows.SYDNEY.status).toBe('CLOSED');
    expect(rows.SYDNEY.high).toBe(110); // covered from the open
    expect(rows.SYDNEY.low).toBe(90);
    expect(rows.SYDNEY.range).toBe(20);

    expect(rows.ASIA.status).toBe('LIVE');
    expect(rows.ASIA.high).toBe(120);
    expect(rows.ASIA.low).toBe(100);

    expect(rows.LONDON.status).toBe('UPCOMING');
    expect(rows.LONDON.high).toBeNull();
    expect(rows.NEW_YORK.status).toBe('UPCOMING');
  });

  it('reports the extremes it has for a CLOSED session, even without the open (U18)', () => {
    const barsAsiaOnly: MinuteBar[] = [{ t: dayStart + 4 * 3600, hi: 120, lo: 100, delta: null }];
    const { rows } = computeSessionRanges(sessions, barsAsiaOnly, nowMs);
    const sydney = rows.find((r) => r.name === 'SYDNEY');
    expect(sydney?.status).toBe('CLOSED');
    expect(sydney?.high).toBeNull(); // no bar in SYDNEY's window at all — nothing to report
  });

  /**
   * U18 (operator 2026-07-27: "session ranges is not showing information for closed
   * sessions"). SYDNEY opens at 21:00 UTC, which is the FIRST minute of the CME/COMEX
   * daily maintenance break (17:00–18:00 ET — `killzones/scheduler.py:138` says so, and
   * eight days of `minute_bars` confirm it: SYDNEY runs 62–67 % covered every single
   * day, the missing 60 minutes always the first hour, while ASIA/LONDON/NEW_YORK run
   * 99–100 %). A guard that demanded a bar at or before the session start could
   * therefore never be satisfied for SYDNEY out of SYDNEY's own tape.
   */
  it('shows SYDNEY through the CME maintenance halt at its open', () => {
    // Measured shape, Monday 2026-07-27 06:50Z: first bar of the trading day 22:01Z,
    // an hour and a minute after the 21:00Z boundary, because 21:00–22:00 is the halt.
    const monNow = Date.UTC(2026, 6, 27, 6, 50, 0);
    const monStart = Math.floor(Date.UTC(2026, 6, 26, 21, 0, 0) / 1000);
    const bars: MinuteBar[] = [
      { t: monStart + 61 * 60, hi: 100, lo: 90, delta: null }, // 22:01 — first tape after the halt
      { t: monStart + 120 * 60, hi: 110, lo: 95, delta: null }, // 23:00
      { t: monStart + 240 * 60, hi: 130, lo: 120, delta: null }, // 01:00, ASIA
    ];
    const rows = by(computeSessionRanges(sessions, bars, monNow, true).rows);
    expect(rows.SYDNEY.status).toBe('CLOSED');
    expect(rows.SYDNEY.high).toBe(110); // was "—": the guard wanted a 21:00 bar
    expect(rows.SYDNEY.low).toBe(90);
    expect(rows.SYDNEY.range).toBe(20);
    expect(rows.ASIA.status).toBe('LIVE'); // the half the operator said already worked
    expect(rows.ASIA.high).toBe(130);
  });

  // Bug A (operator 2026-07-26): the clock alone called NEW_YORK live all Sunday
  // afternoon. `marketOpen === false` is the only thing that can say otherwise —
  // SessionSpec is a killzone table with no weekday or holiday awareness.
  it('a shut market demotes the clock-live session to CLOSED; a neutral market does not', () => {
    const bars: MinuteBar[] = [
      { t: dayStart, hi: 100, lo: 90, delta: null },
      { t: dayStart + 4 * 3600, hi: 120, lo: 100, delta: null },
    ];
    const shut = by(computeSessionRanges(sessions, bars, nowMs, false).rows);
    expect(shut.ASIA.status).toBe('CLOSED');
    expect(shut.ASIA.high).toBe(120); // still reports the extremes it has
    expect(shut.LONDON.status).toBe('UPCOMING'); // an unstarted window is unaffected

    // `null` = no killzone frame YET (a cold boot), not evidence of a shut market —
    // demoting on it would flash CLOSED on every page load.
    expect(by(computeSessionRanges(sessions, bars, nowMs, null).rows).ASIA.status).toBe('LIVE');
    expect(by(computeSessionRanges(sessions, bars, nowMs, true).rows).ASIA.status).toBe('LIVE');
  });

  // Bug B, second half: over a weekend the CURRENT trading day holds no bars at all,
  // and four dashes is true but useless. Describe the day that actually traded.
  it('falls back to the newest day the bars cover when the current trading day has none', () => {
    // now = Sunday 2026-07-26 15:00Z (trading day started Sat 21:00Z, nothing traded);
    // the bars are Friday's trading day (Thu 21:00Z → Fri 21:00Z).
    const sundayMs = Date.UTC(2026, 6, 26, 15, 0, 0);
    const friStart = Math.floor(Date.UTC(2026, 6, 23, 21, 0, 0) / 1000);
    const bars: MinuteBar[] = [
      { t: friStart, hi: 100, lo: 90, delta: null }, // SYDNEY open covered
      { t: friStart + 4 * 3600, hi: 120, lo: 100, delta: null }, // ASIA
      { t: friStart + 17 * 3600, hi: 130, lo: 105, delta: null }, // NEW_YORK 14:00Z
    ];
    const out = computeSessionRanges(sessions, bars, sundayMs, false);
    const rows = by(out.rows);

    expect(out.fallback).toBe(true);
    expect(out.dayStartS).toBe(friStart);
    expect(tradeDateLabel(out.dayStartS)).toBe('2026-07-24'); // the trade date, not the boundary date

    // Every session of a finished day is CLOSED — including the windows whose HOURS
    // are in the future relative to Sunday's clock.
    for (const name of ['SYDNEY', 'ASIA', 'LONDON', 'NEW_YORK']) {
      expect(rows[name].status).toBe('CLOSED');
    }
    expect(rows.SYDNEY.range).toBe(10);
    expect(rows.NEW_YORK.high).toBe(130);
    expect(rows.NEW_YORK.low).toBe(105);
    expect(rows.LONDON.high).toBeNull(); // no bar in its window → "—", not a borrowed one
  });

  it('does not fall back while the current trading day holds even one bar', () => {
    const bars: MinuteBar[] = [
      { t: dayStart - 20 * 3600, hi: 999, lo: 1, delta: null }, // yesterday, still in the buffer
      { t: dayStart + 4 * 3600, hi: 120, lo: 100, delta: null },
    ];
    const out = computeSessionRanges(sessions, bars, nowMs);
    expect(out.fallback).toBe(false);
    expect(out.dayStartS).toBe(dayStart);
    expect(by(out.rows).ASIA.high).toBe(120); // yesterday's 999 is out of window
  });

  it('an empty buffer stays on the current day (nothing to fall back to)', () => {
    const out = computeSessionRanges(sessions, [], nowMs, false);
    expect(out.fallback).toBe(false);
    expect(out.dayStartS).toBe(dayStart);
    expect(out.rows.every((r) => r.high === null)).toBe(true);
  });

  // Part 3 of the 2026-07-24 spec: a DELTA column, ruled to mean the SIGNED VOLUME
  // delta (buy − sell) — the sense "delta" carries everywhere else in the app.
  describe('session volume delta', () => {
    it('sums the signed minute deltas inside each window, and only those', () => {
      const bars: MinuteBar[] = [
        { t: dayStart, hi: 100, lo: 90, delta: 300 }, // SYDNEY
        { t: dayStart + 3600, hi: 110, lo: 95, delta: -120 }, // SYDNEY
        { t: dayStart + 4 * 3600, hi: 120, lo: 100, delta: 45 }, // ASIA
      ];
      const rows = by(computeSessionRanges(sessions, bars, nowMs).rows);
      expect(rows.SYDNEY.delta).toBe(180); // 300 − 120, ASIA's 45 excluded
      expect(rows.ASIA.delta).toBe(45);
    });

    it('an UPCOMING window has no delta', () => {
      const bars: MinuteBar[] = [{ t: dayStart, hi: 100, lo: 90, delta: 300 }];
      const rows = by(computeSessionRanges(sessions, bars, nowMs).rows);
      expect(rows.LONDON.status).toBe('UPCOMING');
      expect(rows.LONDON.delta).toBeNull();
    });

    // The two absences are different and must not collapse into one another: a minute
    // built from PRICE_TICK alone has a price but no size, and reading it as a flat 0
    // would publish "balanced" for a session whose volume is simply unknown.
    it('a window of volume-less minutes reports "—", not a fabricated 0', () => {
      const bars: MinuteBar[] = [
        { t: dayStart, hi: 100, lo: 90, delta: null },
        { t: dayStart + 3600, hi: 110, lo: 95, delta: null },
      ];
      const sydney = by(computeSessionRanges(sessions, bars, nowMs).rows).SYDNEY;
      expect(sydney.high).toBe(110); // the extremes are still known
      expect(sydney.delta).toBeNull(); // the volume is not
    });

    it('a partially-known window reports the delta of the minutes it does know', () => {
      const bars: MinuteBar[] = [
        { t: dayStart, hi: 100, lo: 90, delta: null }, // tick-only
        { t: dayStart + 3600, hi: 110, lo: 95, delta: 250 },
      ];
      expect(by(computeSessionRanges(sessions, bars, nowMs).rows).SYDNEY.delta).toBe(250);
    });

    it('a genuine zero is reported as 0, distinct from unknown', () => {
      const bars: MinuteBar[] = [
        { t: dayStart, hi: 100, lo: 90, delta: 400 },
        { t: dayStart + 3600, hi: 110, lo: 95, delta: -400 },
      ];
      expect(by(computeSessionRanges(sessions, bars, nowMs).rows).SYDNEY.delta).toBe(0);
    });
  });
});

describe('ReactionsDetail buildMatrix (S1–S6 × tier, counts by `outcome`)', () => {
  it('counts terminal outcomes by tier and ignores non-terminal / out-of-vocab rows', () => {
    const matrix = buildMatrix([
      { outcome: 'S1_CONFIRMED', tier: 'A' },
      { outcome: 'S1_CONFIRMED', tier: 'A' },
      { outcome: 'S2_CONFIRMED', tier: 'B' },
      { outcome: null, tier: 'A' }, // non-terminal → ignored
      { outcome: 'S1_CONFIRMED', tier: 'Z' }, // bad tier → ignored
      { outcome: 'WARMING_UP', tier: 'C' }, // out-of-vocab → ignored
    ]);
    expect(matrix.S1_CONFIRMED.A).toBe(2);
    expect(matrix.S2_CONFIRMED.B).toBe(1);
    expect(matrix.S1_CONFIRMED.B).toBe(0);
    expect(matrix.S6_PHANTOM.C).toBe(0);
  });
});
