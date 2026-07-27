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
 *
 * A row reports the extremes of whatever tape falls inside its window, and asks for
 * nothing more. There used to be a further guard — a CLOSED session showed its
 * extremes only if the buffer's earliest bar was at or before the session start,
 * otherwise "—" — and it was removed for U18 (operator 2026-07-27: "session ranges is
 * not showing information for closed sessions"). It could not do its job, for a reason
 * specific to this session table: SYDNEY opens at 21:00 UTC, the first minute of the
 * CME/COMEX daily maintenance break (17:00–18:00 ET, `killzones/scheduler.py:138`), so
 * SYDNEY's own tape can never contain a 21:00 bar. Eight days of `minute_bars` measured
 * on the live DB: SYDNEY 62–67 % covered EVERY day, the missing 60 minutes always the
 * first hour; ASIA/LONDON/NEW_YORK 99–100 %. The guard was satisfied only by the
 * PREVIOUS day's tail surviving in the buffer — which the 48h retention drops after a
 * weekend or a holiday, so the module went blank every Monday, on the one session whose
 * "missing" hour was never traded in the first place.
 */

import { tradingDayStartEpoch } from '../../products/tradingDay';
import type { SessionSpec } from '../../types/hello';

/**
 * A 1-min bucket: the extremes, plus the minute's signed volume delta (buy − sell).
 * `t` = minute epoch (s). `delta` is `null` for a minute whose volume is unknown —
 * a minute built from PRICE_TICK alone, since a tick carries no size. A null minute
 * is skipped rather than counted as zero, so a partially-known session reports the
 * delta of what it does know instead of silently understating it.
 */
export interface MinuteBar {
  t: number;
  hi: number;
  lo: number;
  delta: number | null;
}

export type SessionStatus = 'LIVE' | 'CLOSED' | 'UPCOMING';

export interface SessionRangeRow {
  name: string;
  high: number | null;
  low: number | null;
  range: number | null;
  /** Session volume delta (buy − sell) summed over the window; `null` when no minute
   *  in the window carried volume at all. */
  delta: number | null;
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
 * (only `false` demotes a clock-live session). CLOSED and LIVE report the extremes of
 * the bars inside the window — LIVE's right edge is `now`, so it develops. UPCOMING, and
 * any window the buffer holds no bar for at all, render "—".
 */
export function computeSessionRanges(
  sessions: readonly SessionSpec[],
  minuteBars: readonly MinuteBar[],
  nowMs: number = Date.now(),
  marketOpen: boolean | null = null,
): SessionRanges {
  const todayStartS = tradingDayStartEpoch(nowMs);
  const nowS = Math.floor(nowMs / 1000);
  const newestBar = minuteBars.length > 0 ? minuteBars[minuteBars.length - 1].t : null;
  // No bar above today's boundary → the market has not traded this trading day at
  // all; describe the newest day that did trade instead.
  const fallback = newestBar !== null && newestBar < todayStartS;
  const dayStartS = fallback ? tradingDayStartEpoch(newestBar * 1000) : todayStartS;

  const rows = sessions.map((spec): SessionRangeRow => {
    const win = sessionWindow(spec, dayStartS);
    if (win === null) {
      return { name: spec.name, high: null, low: null, range: null, delta: null, status: 'UPCOMING' };
    }
    const { startS, endS } = win;

    let status: SessionStatus;
    // A fallback day is wholly behind us — every one of its sessions has closed,
    // whatever the wall clock says about the same hours today.
    if (fallback) status = 'CLOSED';
    else if (nowS < startS) status = 'UPCOMING';
    else if (nowS >= endS) status = 'CLOSED';
    else status = marketOpen === false ? 'CLOSED' : 'LIVE';

    if (status === 'UPCOMING') {
      return { name: spec.name, high: null, low: null, range: null, delta: null, status };
    }

    const rightS = Math.min(nowS, endS);
    let hi = -Infinity;
    let lo = Infinity;
    // Summed separately from the extremes: a minute can have a price but no known
    // volume (PRICE_TICK-only), so "no bars at all" and "no volume at all" are
    // different absences and get different nulls.
    let delta = 0;
    let sawVolume = false;
    for (const bar of minuteBars) {
      if (bar.t < startS) continue;
      if (bar.t >= rightS) break; // ascending — past the window
      if (bar.hi > hi) hi = bar.hi;
      if (bar.lo < lo) lo = bar.lo;
      if (bar.delta !== null) {
        delta += bar.delta;
        sawVolume = true;
      }
    }
    if (hi === -Infinity) {
      return { name: spec.name, high: null, low: null, range: null, delta: null, status };
    }
    return {
      name: spec.name,
      high: hi,
      low: lo,
      range: hi - lo,
      delta: sawVolume ? delta : null,
      status,
    };
  });

  return { rows, dayStartS, fallback };
}
