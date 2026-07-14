/**
 * Session hi/lo/range table (§5 P7 "SessionRangesModule") — client-computed,
 * LIVE-only (no history). Rows = the 4 HELLO sessions of the CURRENT trading day
 * (SYDNEY = [21:00 prev UTC, 00:00)); HIGH/LOW = extremes of a live 1-min buffer
 * within the window; RANGE = hi − lo; STATUS = LIVE / CLOSED / UPCOMING.
 *
 * NOTE (flagged): the plan says "the shared 24h 1-min buffer", but that buffer is
 * chart-local (inside ChartController, not a global store). Since the module is
 * live-only, the buffer here is built from live PRICE_TICK from mount forward — so a
 * CLOSED session whose open predates mount is partially covered and renders "—",
 * exactly as the pin's "partial coverage → —" prescribes.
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
 * Per-session hi/lo/range/status for the current trading day. `minuteBars` is the
 * live 1-min buffer (ascending by `t`); `nowMs` drives the status + the LIVE
 * window's right edge. A CLOSED session shows extremes only when the buffer covered
 * its open (earliest bar ≤ session start); LIVE shows the developing range; UPCOMING
 * and uncovered CLOSED render "—".
 */
export function computeSessionRanges(
  sessions: readonly SessionSpec[],
  minuteBars: readonly MinuteBar[],
  nowMs: number = Date.now(),
): SessionRangeRow[] {
  const dayStartS = tradingDayStartEpoch(nowMs);
  const nowS = Math.floor(nowMs / 1000);
  const earliestBar = minuteBars.length > 0 ? minuteBars[0].t : null;

  return sessions.map((spec): SessionRangeRow => {
    const win = sessionWindow(spec, dayStartS);
    if (win === null) return { name: spec.name, high: null, low: null, range: null, status: 'UPCOMING' };
    const { startS, endS } = win;

    let status: SessionStatus;
    if (nowS < startS) status = 'UPCOMING';
    else if (nowS >= endS) status = 'CLOSED';
    else status = 'LIVE';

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
}
