/**
 * Range presets in market time. A preset spans N TRADING days off the product's
 * HELLO calendar: weekends and exchange holidays are skipped, and an `end` in
 * closed time clamps back to the last close. Intraday breaks are ignored, since
 * a break does not close a trading day.
 */
import type { MarketCalendar } from '../types/hello';
import {
  currentSessionAnchor,
  etFields,
  etWallClockToMs,
  sessionOpenForTradeDate,
} from './tradingDay';

const DAY_S = 86_400;

/** `HH:MM` as minutes since exchange-local midnight. */
function minutes(hm: string): number {
  return Number(hm.slice(0, 2)) * 60 + Number(hm.slice(3, 5));
}

/** `YYYY-MM-DD` of a UTC-midnight trade-date stamp (epoch SECONDS). */
function tradeDateKey(tradeDateEpoch: number): string {
  return new Date(tradeDateEpoch * 1000).toISOString().slice(0, 10);
}

/** A trade date the exchange trades: Monday to Friday and not a holiday. */
function isTradingDate(cal: MarketCalendar, tradeDateEpoch: number): boolean {
  const weekday = new Date(tradeDateEpoch * 1000).getUTCDay();
  if (weekday === 0 || weekday === 6) return false;
  return !cal.holidays.includes(tradeDateKey(tradeDateEpoch));
}

/**
 * `MarketHoursSpec.is_open` MINUS its two break clauses: holiday, Saturday,
 * Friday at/after close, Sunday before open. Ported clause for clause so the
 * client and the server agree on what a closed DAY is.
 */
export function isOpenIgnoringBreaks(cal: MarketCalendar, ms: number): boolean {
  const f = etFields(ms);
  const pad = (n: number) => String(n).padStart(2, '0');
  if (cal.holidays.includes(`${f.year}-${pad(f.month)}-${pad(f.day)}`)) return false;
  const weekday = new Date(Date.UTC(f.year, f.month - 1, f.day)).getUTCDay();
  const now = f.hour * 60 + f.minute;
  if (weekday === 6) return false;
  if (weekday === 5 && now >= minutes(cal.close)) return false;
  if (weekday === 0 && now < minutes(cal.open)) return false;
  return true;
}

/** The newest session close at or before `ms`; `ms` itself if the walk runs out. */
export function lastCloseMs(cal: MarketCalendar, ms: number): number {
  const f = etFields(ms);
  const close = minutes(cal.close);
  let date = Date.UTC(f.year, f.month - 1, f.day) / 1000;
  for (let i = 0; i < 40; i += 1) {
    if (isTradingDate(cal, date)) {
      const d = new Date(date * 1000);
      // Adding the minutes to the exact hour is safe: the ET DST cutover is at
      // 02:00, which no session close is within an hour of.
      const at =
        etWallClockToMs(
          d.getUTCFullYear(),
          d.getUTCMonth() + 1,
          d.getUTCDate(),
          Math.floor(close / 60),
        ) +
        (close % 60) * 60_000;
      if (at <= ms) return at;
    }
    date -= DAY_S;
  }
  return ms;
}

/** The trade date `n` trading days before `tradeDateEpoch` (epoch SECONDS). */
export function stepBackTradingDates(
  cal: MarketCalendar,
  tradeDateEpoch: number,
  n: number,
): number {
  let date = tradeDateEpoch;
  for (let i = 0; i < n; i += 1) {
    date -= DAY_S;
    for (let guard = 0; guard < 30 && !isTradingDate(cal, date); guard += 1) date -= DAY_S;
  }
  return date;
}

/**
 * The `[start, end]` a preset of `tradingDays` sessions resolves to at `nowMs`.
 * `end` keeps its offset into the open session or clamps to the last close, and
 * `start` carries that same offset into the session `tradingDays` back.
 */
export function presetRange(
  cal: MarketCalendar,
  tradingDays: number,
  nowMs: number,
): { start: Date; end: Date } {
  const endMs = isOpenIgnoringBreaks(cal, nowMs) ? nowMs : lastCloseMs(cal, nowMs);
  const { openEpoch, tradeDateEpoch } = currentSessionAnchor(endMs);
  const offsetMs = endMs - openEpoch * 1000;
  const from = sessionOpenForTradeDate(stepBackTradingDates(cal, tradeDateEpoch, tradingDays));
  return { start: new Date(from * 1000 + offsetMs), end: new Date(endMs) };
}
