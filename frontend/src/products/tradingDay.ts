/**
 * Trading-day helpers for the session Δ% (§5 P3 pin). The trading day boundary is
 * 21:00 UTC (HELLO SYDNEY open); `prior_daily_close` is the newest `daily_bars`
 * row whose time is strictly before the CURRENT trading day.
 */

import { finiteNumber, isObject } from '../lib/guard';

const DAY_MS = 86_400_000;

/** Epoch SECONDS of the current trading day's start (most recent 21:00 UTC). */
export function tradingDayStartEpoch(nowMs: number = Date.now()): number {
  const d = new Date(nowMs);
  const todays2100 = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), 21, 0, 0);
  const boundaryMs = nowMs >= todays2100 ? todays2100 : todays2100 - DAY_MS;
  return Math.floor(boundaryMs / 1000);
}

// ── House 18:00 ET session convention (1D developing candle, round-3 FIX 1) ──────
// The daily-bar grid is stamped by the backend's CME/COMEX trade date
// (`websocket/history_api.py` `_session_trade_date`, mirroring
// `ai/specialists/runtime.py` `_session_date`): a session opens 18:00 ET and its trade
// date is the NEXT calendar day, so the daily bar for trade date D lands at midnight-UTC
// of D (`_date_epoch(trade_date)` on the wire). The 1D developing candle MUST anchor to
// THIS boundary — not the 21:00-UTC HELLO-SYDNEY boundary above, which is 17:00 ET (EDT) /
// 16:00 ET (EST) and would re-count the prior session's final bar as a phantom candle.

const ET_TZ = 'America/New_York';
const ET_PARTS_FMT = new Intl.DateTimeFormat('en-US', {
  timeZone: ET_TZ,
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
});

/** ET wall-clock fields of an instant (DST-correct via Intl). */
function etFields(ms: number): { year: number; month: number; day: number; hour: number; minute: number; second: number } {
  const m: Record<string, string> = {};
  for (const p of ET_PARTS_FMT.formatToParts(new Date(ms))) {
    if (p.type !== 'literal') m[p.type] = p.value;
  }
  let hour = parseInt(m.hour, 10);
  if (hour === 24) hour = 0; // some engines emit '24' for ET midnight
  return { year: +m.year, month: +m.month, day: +m.day, hour, minute: +m.minute, second: +m.second };
}

/** ET→UTC offset (ms) at instant `ms` (negative: −4h EDT / −5h EST). */
function etOffsetMs(ms: number): number {
  const f = etFields(ms);
  return Date.UTC(f.year, f.month - 1, f.day, f.hour, f.minute, f.second) - ms;
}

/** Epoch ms of a given ET wall-clock hour on (year, month, day). Guess-then-correct:
 *  exact away from the 02:00 ET DST cutovers, which the 18:00 boundary never straddles. */
function etWallClockToMs(year: number, month: number, day: number, hour: number): number {
  const guess = Date.UTC(year, month - 1, day, hour, 0, 0);
  return guess - etOffsetMs(guess);
}

/**
 * Anchor for the 1D developing candle (round-3 FIX 1). Returns:
 *  - `openEpoch` — epoch SECONDS of the most recent 18:00 ET session open (the
 *    minute-selection cutoff; the prior session's final 17:00 ET bar sits below it and is
 *    NOT re-counted, and a closed weekend yields no bars at/after it → no developing candle);
 *  - `tradeDateEpoch` — midnight-UTC epoch SECONDS of that session's trade date (the
 *    developing candle's stamp — exactly one daily grid step above the last server daily,
 *    aligned with `_date_epoch(trade_date)` on the wire).
 */
export function currentSessionAnchor(nowMs: number = Date.now()): { openEpoch: number; tradeDateEpoch: number } {
  const et = etFields(nowMs);
  // Most recent 18:00 ET: today's ET date if we are at/after 18:00 ET, else the prior ET day.
  let openY = et.year;
  let openMo = et.month;
  let openD = et.day;
  if (et.hour < 18) {
    const prev = new Date(Date.UTC(et.year, et.month - 1, et.day));
    prev.setUTCDate(prev.getUTCDate() - 1);
    openY = prev.getUTCFullYear();
    openMo = prev.getUTCMonth() + 1;
    openD = prev.getUTCDate();
  }
  const openEpoch = Math.floor(etWallClockToMs(openY, openMo, openD, 18) / 1000);
  // Trade date = the calendar day AFTER the open day (18:00 ET → next day, per
  // _session_trade_date); its daily bar is stamped midnight-UTC of that date.
  const trade = new Date(Date.UTC(openY, openMo - 1, openD));
  trade.setUTCDate(trade.getUTCDate() + 1);
  const tradeDateEpoch = Math.floor(
    Date.UTC(trade.getUTCFullYear(), trade.getUTCMonth(), trade.getUTCDate()) / 1000,
  );
  return { openEpoch, tradeDateEpoch };
}

/**
 * Every 18:00 ET session open (epoch seconds) whose session could hold bars in
 * [fromEpochS, toEpochS]: starts at the most recent open at/before `fromEpochS`
 * and steps one ET calendar day at a time (DST-correct — each next open is
 * recomputed from the next ET date, never a flat +24h). Weekends/holidays are
 * NOT skipped here — sessions without bars are skipped by the caller.
 */
export function sessionOpensBetween(fromEpochS: number, toEpochS: number): number[] {
  const out: number[] = [];
  let open = currentSessionAnchor(fromEpochS * 1000).openEpoch;
  while (open <= toEpochS) {
    out.push(open);
    // +26h lands firmly inside the NEXT ET calendar day (19:00-21:00 ET after DST
    // shifts); its 18:00 wall clock is the next session open.
    const et = etFields((open + 26 * 3600) * 1000);
    open = Math.floor(etWallClockToMs(et.year, et.month, et.day, 18) / 1000);
  }
  return out;
}

/**
 * The 18:00 ET session OPEN (epoch seconds) for a daily bar's trade-date stamp
 * (midnight-UTC epoch of trade date D → open = 18:00 ET on D−1, per
 * `_session_trade_date`). Anchors PDH/PDL/weekly level lines at the true session
 * open rather than the midnight-UTC grid stamp. DST-correct via `etWallClockToMs`.
 */
export function sessionOpenForTradeDate(tradeDateEpoch: number): number {
  const d = new Date(tradeDateEpoch * 1000);
  const open = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
  open.setUTCDate(open.getUTCDate() - 1);
  return Math.floor(
    etWallClockToMs(open.getUTCFullYear(), open.getUTCMonth() + 1, open.getUTCDate(), 18) / 1000,
  );
}

/**
 * `prior_daily_close` from a `daily_bars` reply's rows: the close of the newest
 * row with `time` strictly before the current trading-day boundary. `null` when
 * no such row exists (→ Δ% renders "—").
 */
export function priorDailyClose(rows: unknown, nowMs: number = Date.now()): number | null {
  if (!Array.isArray(rows)) return null;
  const boundary = tradingDayStartEpoch(nowMs);
  let best: { time: number; close: number } | null = null;
  for (const r of rows) {
    if (!isObject(r)) continue;
    const time = finiteNumber(r.time);
    const close = finiteNumber(r.close);
    if (time === null || close === null) continue;
    if (time < boundary && (best === null || time > best.time)) best = { time, close };
  }
  return best?.close ?? null;
}
