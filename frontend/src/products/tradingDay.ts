/**
 * Trading-day helpers for the session Δ% (§5 P3 pin). The trading day boundary is
 * 21:00 UTC (HELLO SYDNEY open); `sessionCloses` reduces a `daily_bars` reply to the
 * closes a Δ% can be denominated against, open market or shut.
 */

import { finiteNumber, isObject } from '../lib/guard';
import type { SessionSpec } from '../types/hello';

const DAY_MS = 86_400_000;
const DAY_MIN = 1440;
const BOUNDARY_MIN = 21 * 60; // 21:00 UTC — SYDNEY open / trading-day start

/** Epoch SECONDS of the current trading day's start (most recent 21:00 UTC). */
export function tradingDayStartEpoch(nowMs: number = Date.now()): number {
  const d = new Date(nowMs);
  const todays2100 = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), 21, 0, 0);
  const boundaryMs = nowMs >= todays2100 ? todays2100 : todays2100 - DAY_MS;
  return Math.floor(boundaryMs / 1000);
}

/**
 * Trade date of the trading day CONTAINING `epochS`, as `YYYY-MM-DD` — the day
 * boundary is 21:00 UTC, so the date a session is booked under is the one three
 * hours later (the house 18:00 ET stamp). The label every surface uses when it is
 * showing a past session rather than the current one.
 */
export function tradeDateLabel(epochS: number): string {
  return new Date((tradingDayStartEpoch(epochS * 1000) + 3 * 3600) * 1000).toISOString().slice(0, 10);
}

/** True when `epochS` falls before the current trading day — i.e. whatever carries
 *  that stamp is from a PAST session, however recently it was restored or read. */
export function isPastSession(epochS: number, nowMs: number = Date.now()): boolean {
  return epochS < tradingDayStartEpoch(nowMs);
}

/** "HH:MM" → minutes of day, or null. */
function parseHm(hm: string): number | null {
  const m = /^(\d{2}):(\d{2})$/.exec(hm);
  if (!m) return null;
  const h = Number(m[1]);
  const min = Number(m[2]);
  if (h > 23 || min > 59) return null;
  return h * 60 + min;
}

/** Minutes-of-day → offset from the 21:00 trading-day boundary (0..1439). */
function offsetFromBoundary(mins: number): number {
  return (((mins - BOUNDARY_MIN) % DAY_MIN) + DAY_MIN) % DAY_MIN;
}

/**
 * Concrete `[startS, endS)` epoch window of one HELLO session on the trading day
 * starting at `dayStartS`. `end <= start` (crosses midnight, or NY's 21:00 close =
 * the next boundary) wraps to the full day end. Returns null on an unparseable spec.
 *
 * Shared by the STRUCT session-range table and the FLOW prior-session-CVD lookup —
 * both need the same boundary arithmetic and it must not drift between them, since
 * the backend derives its own session buckets from ONE hardcoded table
 * (`killzones/scheduler.py:144`) that HELLO's `SESSIONS` mirrors.
 */
export function sessionWindowEpoch(
  spec: SessionSpec,
  dayStartS: number,
): { startS: number; endS: number } | null {
  const start = parseHm(spec.start_utc);
  const end = parseHm(spec.end_utc);
  if (start === null || end === null) return null;
  const startOff = offsetFromBoundary(start);
  let endOff = offsetFromBoundary(end);
  if (endOff <= startOff) endOff += DAY_MIN; // 00:00 / 21:00 wrap
  return { startS: dayStartS + startOff * 60, endS: dayStartS + endOff * 60 };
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
export function etFields(ms: number): { year: number; month: number; day: number; hour: number; minute: number; second: number } {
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
export function etWallClockToMs(year: number, month: number, day: number, hour: number): number {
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
 * The closes a session Δ% can be built from (§5 P3 pin) — three, because no single
 * one is right in every market state:
 *
 *  - `prior` — the newest close STRICTLY BEFORE the current trading day. The
 *    denominator for a LIVE tick, and the only one that holds in the first minutes of
 *    a session, before the developing bar exists.
 *  - `last` / `prev` — the two newest closes, whatever day they fall on. With the
 *    market SHUT there is no bar above the boundary, so `prior` collapses onto `last`
 *    and `last vs prior` would render a false 0%; this pair is the session that
 *    actually happened.
 *
 * Every field is `null` when the rows cannot supply it (→ the caller renders "—",
 * never a fabricated 0%).
 */
export interface SessionCloses {
  last: number | null;
  prev: number | null;
  prior: number | null;
}

/** Stable empty value for a product whose `daily_bars` seed has not landed. */
export const NO_CLOSES: SessionCloses = { last: null, prev: null, prior: null };

/** `SessionCloses` from a `daily_bars` reply's rows (any order; the backend sends
 *  ascending). Rows without a finite `time`/`close` pair are skipped. */
export function sessionCloses(rows: unknown, nowMs: number = Date.now()): SessionCloses {
  if (!Array.isArray(rows)) return NO_CLOSES;
  const bars: { time: number; close: number }[] = [];
  for (const r of rows) {
    if (!isObject(r)) continue;
    const time = finiteNumber(r.time);
    const close = finiteNumber(r.close);
    if (time === null || close === null) continue;
    bars.push({ time, close });
  }
  if (bars.length === 0) return NO_CLOSES;
  bars.sort((a, b) => b.time - a.time); // newest first
  const boundary = tradingDayStartEpoch(nowMs);
  return {
    last: bars[0].close,
    prev: bars[1]?.close ?? null,
    prior: bars.find((b) => b.time < boundary)?.close ?? null,
  };
}
