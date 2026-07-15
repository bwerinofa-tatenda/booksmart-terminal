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
