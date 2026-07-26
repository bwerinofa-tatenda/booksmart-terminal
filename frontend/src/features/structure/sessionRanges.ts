/**
 * Session hi/lo/range table (§5 P7 "SessionRangesModule") — client-computed. Rows =
 * the 4 HELLO sessions of one trading day (SYDNEY = [21:00 prev UTC, 00:00));
 * HIGH/LOW = extremes of the 1-min buffer within the window; RANGE = hi − lo;
 * STATUS = LIVE / CLOSED / UPCOMING.
 *
 * The buffer is chart-independent (ChartController's is pane-local, not a store):
 * `useStructureLive` seeds it from a `get_bars` page and keeps widening it from live
 * PRICE_TICK. Two consequences the pure logic here has to carry:
 *
 *  - WHICH DAY. When the current trading day holds no bars at all — a weekend, a
 *    holiday, any stretch where the market never opened — four dashes is true but
 *    useless. The rows then describe the newest day the bars DO cover (`fallback`),
 *    the session that actually happened, exactly as the product tiles fall back to
 *    last-vs-prev over a weekend.
 *  - LIVE IS NOT A CLOCK VERDICT. The window containing `now` is only LIVE if the
 *    market is actually open; a wall-clock-only rule labelled NEW_YORK live all
 *    Sunday afternoon (operator 2026-07-26). `marketOpen === false` demotes it to
 *    CLOSED; `null` (no killzone frame yet) is left alone so the row does not flash.
 */

import { tradingDayStartEpoch } from '../../products/tradingDay';
import type { SessionSpec } from '../../types/hello';

/** A 1-min OHLC-lite bucket (only the extremes matter here). `t` = minute epoch (s). */
export interface MinuteBar {
  t: number;
  hi: number;
  lo: number;
}

export type SessionStatus = 'LIVE' | 'CLOSED' | 'UPCOMING';

export interface SessionRangeRow {
  name: string;
  high: number | null;
  low: number | null;
  range: number | null;
  status: SessionStatus;
}

export interface SessionRanges {
  rows: SessionRangeRow[];
  /** Trading-day start (epoch s, a 21:00 UTC boundary) the rows describe. */
  dayStartS: number;
  /** The rows are NOT the current trading day — it holds no bars, so these are the
   *  newest day the buffer covers. The module labels the trade date when set. */
  fallback: boolean;
}

const DAY_MIN = 1440;
const BOUNDARY_MIN = 21 * 60; // 21:00 UTC — SYDNEY open / trading-day start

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
 * Concrete [startS, endS) epoch window of one session on the current trading day.
 * `end <= start` (crosses midnight, or NY's 21:00 close = the next boundary) wraps
 * to the full day end. Returns null on an unparseable spec.
 */
function sessionWindow(spec: SessionSpec, dayStartS: number): { startS: number; endS: number } | null {
  const start = parseHm(spec.start_utc);
  const end = parseHm(spec.end_utc);
  if (start === null || end === null) return null;
  const startOff = offsetFromBoundary(start);
  let endOff = offsetFromBoundary(end);
  if (endOff <= startOff) endOff += DAY_MIN; // 00:00 / 21:00 wrap
  return { startS: dayStartS + startOff * 60, endS: dayStartS + endOff * 60 };
}

/**
 * Per-session hi/lo/range/status for one trading day — the current one, or the
 * newest day `minuteBars` covers when the current one holds none of them (see the
 * header). `minuteBars` is the 1-min buffer (ascending by `t`); `nowMs` drives the
 * status + the LIVE window's right edge; `marketOpen` is `useMarketState().open`
 * (only `false` demotes a clock-live session). A CLOSED session shows extremes only
 * when the buffer covered its open (earliest bar ≤ session start); LIVE shows the
 * developing range; UPCOMING and uncovered CLOSED render "—".
 */
export function computeSessionRanges(
  sessions: readonly SessionSpec[],
  minuteBars: readonly MinuteBar[],
  nowMs: number = Date.now(),
  marketOpen: boolean | null = null,
): SessionRanges {
  const todayStartS = tradingDayStartEpoch(nowMs);
  const nowS = Math.floor(nowMs / 1000);
  const earliestBar = minuteBars.length > 0 ? minuteBars[0].t : null;
  const newestBar = minuteBars.length > 0 ? minuteBars[minuteBars.length - 1].t : null;
  // No bar above today's boundary → the market has not traded this trading day at
  // all; describe the newest day that did trade instead.
  const fallback = newestBar !== null && newestBar < todayStartS;
  const dayStartS = fallback ? tradingDayStartEpoch(newestBar * 1000) : todayStartS;

  const rows = sessions.map((spec): SessionRangeRow => {
    const win = sessionWindow(spec, dayStartS);
    if (win === null) return { name: spec.name, high: null, low: null, range: null, status: 'UPCOMING' };
    const { startS, endS } = win;

    let status: SessionStatus;
    // A fallback day is wholly behind us — every one of its sessions has closed,
    // whatever the wall clock says about the same hours today.
    if (fallback) status = 'CLOSED';
    else if (nowS < startS) status = 'UPCOMING';
    else if (nowS >= endS) status = 'CLOSED';
    else status = marketOpen === false ? 'CLOSED' : 'LIVE';

    if (status === 'UPCOMING') {
      return { name: spec.name, high: null, low: null, range: null, status };
    }
    // CLOSED but the buffer never saw the open → partial coverage → "—".
    if (status === 'CLOSED' && (earliestBar === null || earliestBar > startS)) {
      return { name: spec.name, high: null, low: null, range: null, status };
    }

    const rightS = Math.min(nowS, endS);
    let hi = -Infinity;
    let lo = Infinity;
    for (const bar of minuteBars) {
      if (bar.t < startS) continue;
      if (bar.t >= rightS) break; // ascending — past the window
      if (bar.hi > hi) hi = bar.hi;
      if (bar.lo < lo) lo = bar.lo;
    }
    if (hi === -Infinity) {
      return { name: spec.name, high: null, low: null, range: null, status };
    }
    return { name: spec.name, high: hi, low: lo, range: hi - lo, status };
  });

  return { rows, dayStartS, fallback };
}

/**
 * Trade date of a trading day — the day boundary is 21:00 UTC, so the date the
 * session is booked under is the one THREE hours later (the house 18:00 ET stamp).
 * `YYYY-MM-DD`, matching the volume-profile snapshot label.
 */
export function tradeDateLabel(dayStartS: number): string {
  return new Date((dayStartS + 3 * 3600) * 1000).toISOString().slice(0, 10);
}
