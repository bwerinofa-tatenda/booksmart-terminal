/**
 * The intel page's clock rules. Every New York reading goes through `etFields` and the
 * open test is the shared `isOpenIgnoringBreaks`, so a column, a frame close and a next
 * run can't drift from the days the range picker walks. The bias card's readings go
 * through `sastHm`: the operator's local SAST clock.
 */

import { isOpenIgnoringBreaks } from '../../products/tradingCalendar';
import { etFields } from '../../products/tradingDay';
import type { MarketCalendar } from '../../types/hello';
import type { SessionName } from './wording';

/** Seconds between a candle close and the run that reads it. */
export const OUTLOOK_SETTLE_S = 150;
/** Seconds a specialist read stays in force across the columns after its close. */
export const SPECIALIST_VALID_S = 4_500;
/** Seconds past a close with no run stored before the card calls it missing. */
export const STALE_AFTER_S = 450;
/** The 30m frame answers on the desk bell's cadence: one minute before the next half-hour chime. */
export const CHIME_LEAD_S = 1_740;
/** Seconds after a frame's mark when its scheduled run fires. */
export const OUTLOOK_TRIGGER_S: Readonly<Record<Frame, number>> = {
  '30m': CHIME_LEAD_S,
  '4h': OUTLOOK_SETTLE_S,
};

export type Grain = '30m' | '1h' | '4h';
export type Frame = '30m' | '4h';

/** Every walk moves on the half-hour grid, 1,008 steps back (21 days) or forward. */
const STEP_S = 1_800;
const MAX_STEPS = 1_008;

/** The six four-hour close minutes on the New York clock. */
const FOUR_H_MINUTES: ReadonlySet<number> = new Set([120, 360, 600, 840, 1_020, 1_320]);

const COLUMNS = 24;

/** `HH:MM` as minutes since New York midnight. */
function minutesOf(hm: string): number {
  return Number(hm.slice(0, 2)) * 60 + Number(hm.slice(3, 5));
}

function nyMinuteOfDay(epochS: number): number {
  const f = etFields(epochS * 1000);
  return f.hour * 60 + f.minute;
}

function pad2(n: number): string {
  return String(n).padStart(2, '0');
}

/** `HH:MM` on the New York clock, truncated to the minute. */
export function nyHm(epochS: number): string {
  const f = etFields(Math.floor(epochS) * 1000);
  return `${pad2(f.hour)}:${pad2(f.minute)}`;
}

/** `HH:MM` on UTC, truncated to the minute. */
export function utcHm(epochS: number): string {
  const d = new Date(Math.floor(epochS) * 1000);
  return `${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`;
}

/** `HH:MM` on the operator's SAST clock (UTC+2 year round), truncated to the minute. */
export function sastHm(epochS: number): string {
  const d = new Date((Math.floor(epochS) + 7_200) * 1000);
  return `${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}`;
}

/**
 * True when `closeS` is a scheduled candle close: the market was open one second
 * before it, and that second wasn't inside the `[close, open)` daily break.
 */
export function isScheduledClose(cal: MarketCalendar, closeS: number): boolean {
  const before = closeS - 1;
  if (!isOpenIgnoringBreaks(cal, before * 1000)) return false;
  const now = nyMinuteOfDay(before);
  return now < minutesOf(cal.close) || now >= minutesOf(cal.open);
}

function onGrain(closeS: number, grain: Grain): boolean {
  const minute = nyMinuteOfDay(closeS);
  if (grain === '30m') return minute % 30 === 0;
  if (grain === '1h') return minute % 60 === 0;
  return FOUR_H_MINUTES.has(minute);
}

function* walkBack(cal: MarketCalendar, fromS: number, grain: Grain): Generator<number> {
  let at = Math.floor(fromS / STEP_S) * STEP_S;
  for (let step = 0; step < MAX_STEPS; step += 1) {
    if (isScheduledClose(cal, at) && onGrain(at, grain)) yield at;
    at -= STEP_S;
  }
}

function* walkForward(cal: MarketCalendar, fromS: number, grain: Grain): Generator<number> {
  let at = (Math.floor(fromS / STEP_S) + 1) * STEP_S;
  for (let step = 0; step < MAX_STEPS; step += 1) {
    if (isScheduledClose(cal, at) && onGrain(at, grain)) yield at;
    at += STEP_S;
  }
}

/** The newest scheduled close on `grain` at or before `atS`, or null. */
export function latestFrameClose(cal: MarketCalendar, grain: Grain, atS: number): number | null {
  for (const closeS of walkBack(cal, atS, grain)) return closeS;
  return null;
}

/**
 * The 24 columns of the grid, ascending: the newest scheduled 30m close at or
 * before `nowS` (the NOW column), then the 23 newest scheduled closes on `grain`
 * before it.
 */
export function gridColumns(cal: MarketCalendar, nowS: number, grain: Grain): number[] {
  const newest = latestFrameClose(cal, '30m', nowS);
  if (newest === null) return [];
  const columns = [newest];
  for (const closeS of walkBack(cal, newest - 1, grain)) {
    columns.push(closeS);
    if (columns.length === COLUMNS) break;
  }
  return columns.reverse();
}

/** The next run of `frame`: the earliest close whose trigger is still ahead. */
export function nextRunAt(cal: MarketCalendar, frame: Frame, nowS: number): number | null {
  const lag = OUTLOOK_TRIGGER_S[frame];
  // Closes are at least one step apart, so only the newest one at or before `nowS`
  // can still be ahead of it; past that the answer is the first close after.
  const latest = latestFrameClose(cal, frame, nowS);
  if (latest !== null && latest + lag > nowS) return latest + lag;
  for (const closeS of walkForward(cal, nowS, frame)) {
    return closeS + lag;
  }
  return null;
}

const DAY_S = 86_400;
/** Asia, London and New York open on UTC; Sydney opens at 18:00 New York, with the market. */
const UTC_OPENS: ReadonlyArray<readonly [number, SessionName]> = [
  [0, 'Asia'],
  [7 * 3_600, 'London'],
  [13 * 3_600, 'New York'],
];
const SYDNEY_OPEN_NY_S = 18 * 3_600;
/** Opens a walk may cross before it gives up: four a day over the grid's 21 days. */
const MAX_OPENS = 84;

/** The 18:00 New York instant nearest `epochS`, whichever side of a clock change it is on. */
function sydneyOpenNear(epochS: number): number {
  const delta = SYDNEY_OPEN_NY_S - (nyMinuteOfDay(epochS) * 60 + (epochS % 60));
  if (delta > DAY_S / 2) return epochS + delta - DAY_S;
  if (delta < -DAY_S / 2) return epochS + delta + DAY_S;
  return epochS + delta;
}

/** Every session open from the UTC day before `epochS` to the day after it, ascending. */
function sessionOpensNear(epochS: number): { openS: number; name: SessionName }[] {
  const midnight = Math.floor(epochS / DAY_S) * DAY_S;
  const opens: { openS: number; name: SessionName }[] = [];
  for (const day of [midnight - DAY_S, midnight, midnight + DAY_S]) {
    for (const [offset, name] of UTC_OPENS) opens.push({ openS: day + offset, name });
    opens.push({ openS: sydneyOpenNear(day + DAY_S / 2), name: 'Sydney' });
  }
  return opens.sort((a, b) => a.openS - b.openS);
}

function sessionAt(epochS: number): { openS: number; name: SessionName } {
  const opens = sessionOpensNear(epochS);
  let held = opens[0];
  for (const open of opens) {
    if (open.openS > epochS) break;
    held = open;
  }
  return held;
}

/** The open of the session that holds `epochS`: the newest open at or before it. */
export function sessionOpenAt(epochS: number): number {
  return sessionAt(epochS).openS;
}

export function sessionNameAt(epochS: number): SessionName {
  return sessionAt(epochS).name;
}

/** A session open runs a read when the market is open at that instant. */
function isScheduledOpen(cal: MarketCalendar, openS: number): boolean {
  if (!isOpenIgnoringBreaks(cal, openS * 1000)) return false;
  const now = nyMinuteOfDay(openS);
  return now < minutesOf(cal.close) || now >= minutesOf(cal.open);
}

/** The newest scheduled session open at or before `atS`, or null. */
export function latestSessionOpen(cal: MarketCalendar, atS: number): number | null {
  let openS = sessionOpenAt(atS);
  for (let step = 0; step < MAX_OPENS; step += 1) {
    if (isScheduledOpen(cal, openS)) return openS;
    openS = sessionOpenAt(openS - 1);
  }
  return null;
}

/** The next session run: the earliest scheduled open whose run is still ahead. */
export function nextSessionRunAt(cal: MarketCalendar, nowS: number): number | null {
  const latest = latestSessionOpen(cal, nowS);
  if (latest !== null && latest + OUTLOOK_SETTLE_S > nowS) return latest + OUTLOOK_SETTLE_S;
  let after = nowS;
  for (let step = 0; step < MAX_OPENS; step += 1) {
    const ahead = sessionOpensNear(after).find((open) => open.openS > after);
    if (ahead === undefined) return null;
    if (isScheduledOpen(cal, ahead.openS)) return ahead.openS + OUTLOOK_SETTLE_S;
    after = ahead.openS;
  }
  return null;
}

/** Where the stored reads start: the 24th newest four-hour close, less the validity window. */
export function windowStart(cal: MarketCalendar, nowS: number): number {
  let seen = 0;
  let oldest: number | null = null;
  for (const closeS of walkBack(cal, nowS, '4h')) {
    oldest = closeS;
    seen += 1;
    if (seen === COLUMNS) break;
  }
  if (oldest === null) return nowS - SPECIALIST_VALID_S;
  return oldest - SPECIALIST_VALID_S;
}

/** The trading day of `epochS`: the New York date, six hours on, so 18:00 starts the next day. */
function dayParts(shiftS: number, epochS: number): { dow: string; day: number; mon: string } {
  const f = etFields((epochS + shiftS) * 1000);
  return {
    dow: ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'][new Date(Date.UTC(f.year, f.month - 1, f.day)).getUTCDay()],
    day: f.day,
    mon: ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'][f.month - 1],
  };
}

export function tradingDayParts(epochS: number): { dow: string; day: number; mon: string } {
  return dayParts(6 * 3_600, epochS);
}

export function calendarDayParts(epochS: number): { dow: string; day: number; mon: string } {
  return dayParts(0, epochS);
}
