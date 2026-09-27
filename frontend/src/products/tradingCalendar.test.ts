import { describe, expect, it } from 'vitest';
import type { MarketCalendar } from '../types/hello';
import { presetRange } from './tradingCalendar';

const CAL: MarketCalendar = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [
    '2026-01-01', '2026-01-19', '2026-02-16', '2026-04-03', '2026-05-25',
    '2026-07-03', '2026-09-07', '2026-11-26', '2026-12-25',
  ],
};

const at = (iso: string) => Date.parse(iso);
const range = (n: number, iso: string) => presetRange(CAL, n, at(iso));

describe('presetRange', () => {
  it('counts trading days, so Monday 1D reaches back to Friday', () => {
    const r = range(1, '2026-09-21T08:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-21T08:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-18T08:00:00.000Z');
  });

  it('clamps an end inside the closed weekend back to the last close', () => {
    const r = range(1, '2026-09-19T12:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-17T21:00:00.000Z');
  });

  it('clamps an end an hour after the Friday close back to the close', () => {
    const r = range(1, '2026-09-18T22:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
  });

  it('clamps an end on Sunday before the open back to the Friday close', () => {
    const r = range(1, '2026-09-20T16:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
  });

  it('keeps an end inside the open Sunday-evening session', () => {
    const r = range(1, '2026-09-20T23:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-20T23:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-17T23:00:00.000Z');
  });

  it('skips an exchange holiday inside the span', () => {
    const now = '2026-09-08T14:00:00Z';
    const withHoliday = range(3, now);
    const without = presetRange({ ...CAL, holidays: [] }, 3, at(now));
    expect(withHoliday.start.toISOString()).toBe('2026-09-02T14:00:00.000Z');
    expect(without.start.toISOString()).toBe('2026-09-03T14:00:00.000Z');
  });

  it('spans seven calendar days for five sessions on a clean week', () => {
    const r = range(5, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-09-14T08:00:00.000Z');
  });

  it('reaches 32 calendar days for a 21-session month', () => {
    const r = range(21, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-08-20T08:00:00.000Z');
  });

  it('reaches 91 calendar days for a 63-session quarter', () => {
    const r = range(63, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-06-22T08:00:00.000Z');
  });
});
