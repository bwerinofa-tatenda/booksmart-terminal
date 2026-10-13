import { describe, expect, it } from 'vitest';
import {
  calendarDayParts,
  gridColumns,
  isScheduledClose,
  latestFrameClose,
  latestSessionOpen,
  nextRunAt,
  nextSessionRunAt,
  nyHm,
  sastHm,
  sessionNameAt,
  sessionOpenAt,
  tradingDayParts,
  utcHm,
  windowStart,
} from './intelTime';
import { ASIA_OPEN, LONDON_OPEN, NOW_S, NY_CAL, NY_OPEN, SYDNEY_OPEN } from './testFixtures';

/** Saturday 2026-10-03 at 12:00Z, and the Sunday 18:00 New York reopen after it. */
const SATURDAY_NOON = 1_791_028_800;
const SUNDAY_REOPEN = 1_791_151_200;

describe('the page clock rules', () => {
  it('clock text is HH:MM on each clock', () => {
    expect(nyHm(1_790_949_750)).toBe('10:02');
    expect(nyHm(1_790_953_649)).toBe('11:07');
    expect(utcHm(1_790_949_750)).toBe('14:02');
    expect(sastHm(1_790_949_750)).toBe('16:02');
    expect(sastHm(1_790_953_649)).toBe('17:07');
  });

  it.each([
    [1_790_888_400, true],
    [1_790_893_800, true],
    [1_790_974_800, true],
    [1_791_153_000, true],
    [1_790_890_200, false],
    [1_790_892_000, false],
    [1_790_976_600, false],
    [1_791_151_200, false],
  ] as const)('a close is scheduled when the market was open one second before it (%i)', (closeS, expected) => {
    expect(isScheduledClose(NY_CAL, closeS)).toBe(expected);
  });

  it.each([{ grain: '30m' }, { grain: '1h' }, { grain: '4h' }] as const)(
    'every grain gives 24 columns that end at the newest 30m close ($grain)',
    ({ grain }) => {
      const cols = gridColumns(NY_CAL, NOW_S, grain);
      expect(cols).toHaveLength(24);
      expect(cols[cols.length - 1]).toBe(1_790_953_200);
    },
  );

  it('the 30m columns are consecutive half hours', () => {
    const cols = gridColumns(NY_CAL, NOW_S, '30m');
    expect(cols[0]).toBe(1_790_911_800);
    expect(cols[22]).toBe(1_790_951_400);
  });

  it('the 1h columns skip the closed hour', () => {
    const cols = gridColumns(NY_CAL, NOW_S, '1h');
    expect(cols[0]).toBe(1_790_866_800);
    expect(cols).toContain(1_790_888_400);
    expect(cols).toContain(1_790_895_600);
    expect(cols).not.toContain(1_790_892_000);
  });

  it('the 4h columns sit on the six four-hour closes', () => {
    const cols = gridColumns(NY_CAL, NOW_S, '4h');
    expect(cols[0]).toBe(1_790_629_200);
    expect(cols[1]).toBe(1_790_647_200);
    expect(cols[22]).toBe(1_790_949_600);
  });

  it('the latest close of a frame includes a close at that very second', () => {
    expect(latestFrameClose(NY_CAL, '30m', NOW_S)).toBe(1_790_953_200);
    expect(latestFrameClose(NY_CAL, '4h', NOW_S)).toBe(1_790_949_600);
    expect(latestFrameClose(NY_CAL, '4h', 1_790_949_600)).toBe(1_790_949_600);
    expect(latestFrameClose(NY_CAL, '30m', 1_791_039_600)).toBe(1_790_974_800);
  });

  it.each([
    { frame: '30m', nowS: NOW_S, at: 1_790_954_940 },
    { frame: '4h', nowS: NOW_S, at: 1_790_964_150 },
    { frame: '30m', nowS: 1_790_953_300, at: 1_790_954_940 },
    { frame: '30m', nowS: 1_790_954_940, at: 1_790_956_740 },
    { frame: '30m', nowS: 1_790_975_820, at: 1_790_976_540 },
  ] as const)('the next run is the close plus its trigger lag ($frame at $nowS)', ({ frame, nowS, at }) => {
    expect(nextRunAt(NY_CAL, frame, nowS)).toBe(at);
  });

  it('the 30m run sits on the minute before the next half-hour bell', () => {
    const at = nextRunAt(NY_CAL, '30m', NOW_S);
    expect(at).toBe(1_790_954_940);
    expect(utcHm(at ?? 0)).toBe('15:29');
    expect(sastHm(at ?? 0)).toBe('17:29');
  });

  it('the window starts 4,500 seconds before the 24th four-hour close', () => {
    expect(windowStart(NY_CAL, NOW_S)).toBe(1_790_613_900);
  });

  it('a day label follows the trading day or the calendar day', () => {
    expect(tradingDayParts(1_790_911_800)).toEqual({ dow: 'FRI', day: 2, mon: 'OCT' });
    expect(calendarDayParts(1_790_911_800)).toEqual({ dow: 'THU', day: 1, mon: 'OCT' });
    expect(tradingDayParts(1_790_629_200)).toEqual({ dow: 'MON', day: 28, mon: 'SEP' });
  });

  it.each([
    { label: 'inside New York', atS: NOW_S, openS: NY_OPEN, name: 'New York' },
    { label: 'the New York open itself', atS: NY_OPEN, openS: NY_OPEN, name: 'New York' },
    { label: 'the last second of London', atS: NY_OPEN - 1, openS: LONDON_OPEN, name: 'London' },
    { label: 'the last second of Asia', atS: LONDON_OPEN - 1, openS: ASIA_OPEN, name: 'Asia' },
    { label: 'the last second of Sydney', atS: ASIA_OPEN - 1, openS: SYDNEY_OPEN, name: 'Sydney' },
    { label: 'the daily break', atS: SYDNEY_OPEN - 1, openS: NY_OPEN - 86_400, name: 'New York' },
    {
      label: 'Sydney on winter time',
      atS: Date.UTC(2026, 0, 15, 23, 30) / 1000,
      openS: Date.UTC(2026, 0, 15, 23, 0) / 1000,
      name: 'Sydney',
    },
    {
      label: 'New York on winter time',
      atS: Date.UTC(2026, 0, 15, 22, 30) / 1000,
      openS: Date.UTC(2026, 0, 15, 13, 0) / 1000,
      name: 'New York',
    },
  ])('a session is the one whose open is the newest at or before the instant ($label)', ({ atS, openS, name }) => {
    expect(sessionOpenAt(atS)).toBe(openS);
    expect(sessionNameAt(atS)).toBe(name);
  });

  it('the latest session open is one the market was open at', () => {
    expect(latestSessionOpen(NY_CAL, NOW_S)).toBe(NY_OPEN);
    expect(latestSessionOpen(NY_CAL, SATURDAY_NOON)).toBe(NY_OPEN);
    expect(latestSessionOpen(NY_CAL, SUNDAY_REOPEN + 300)).toBe(SUNDAY_REOPEN);
  });

  it.each([
    { label: 'the open is still settling', nowS: LONDON_OPEN + 100, at: LONDON_OPEN + 150 },
    { label: 'the run instant has come', nowS: LONDON_OPEN + 150, at: NY_OPEN + 150 },
    { label: 'Friday, with no open before Sunday', nowS: NOW_S, at: SUNDAY_REOPEN + 150 },
  ])('the next session run is the open plus the settle delay ($label)', ({ nowS, at }) => {
    expect(nextSessionRunAt(NY_CAL, nowS)).toBe(at);
  });

  it('a calendar closed for a month gives no column and no next run', () => {
    const holidays: string[] = [];
    const d = new Date(Date.UTC(2026, 8, 1));
    while (d.getUTCMonth() === 8 || d.getUTCMonth() === 9) {
      holidays.push(d.toISOString().slice(0, 10));
      d.setUTCDate(d.getUTCDate() + 1);
    }
    const cal = { ...NY_CAL, holidays };
    expect(gridColumns(cal, NOW_S, '1h')).toEqual([]);
    expect(latestFrameClose(cal, '30m', NOW_S)).toBeNull();
    expect(nextRunAt(cal, '30m', NOW_S)).toBeNull();
    expect(latestSessionOpen(cal, NOW_S)).toBeNull();
    expect(nextSessionRunAt(cal, NOW_S)).toBeNull();
    expect(windowStart(cal, NOW_S)).toBe(NOW_S - 4_500);
  });
});
