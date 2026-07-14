/**
 * Orderflow stat computations (§5 P6, pinned formulas). All pure — the tiles run
 * these over the `get_history` rows in the visible range; the strip runs the live
 * variants over the accumulated live tape.
 */

import type { SessionSpec } from '../../types/hello';
import type { TapeEvent } from './tapeEvent';

export interface OrderflowStats {
  held: number;
  broken: number;
  /** distinct FT originating_trade_id. */
  ftDistinct: number;
  /** count of LARGE_TRADE rows. */
  ltCount: number;
  /** total tape events in the range (all six domains). */
  total: number;
}

/** HELD = S1_CONFIRMED terminals, BROKEN = S2_CONFIRMED (S3–S6 excluded). */
function heldBroken(rows: readonly TapeEvent[]): { held: number; broken: number } {
  let held = 0;
  let broken = 0;
  for (const r of rows) {
    if (r.terminal === 'HELD') held++;
    else if (r.terminal === 'BROKEN') broken++;
  }
  return { held, broken };
}

/** distinct FT originating_trade_id ÷ LARGE_TRADE count. */
function ftAndLt(rows: readonly TapeEvent[]): { ftDistinct: number; ltCount: number } {
  const orig = new Set<string>();
  let ltCount = 0;
  for (const r of rows) {
    if (r.kind === 'LARGE_TRADE_FT' && r.ftOrig !== null) orig.add(r.ftOrig);
    else if (r.kind === 'LARGE_TRADE') ltCount++;
  }
  return { ftDistinct: orig.size, ltCount };
}

export function computeStats(rows: readonly TapeEvent[]): OrderflowStats {
  const { held, broken } = heldBroken(rows);
  const { ftDistinct, ltCount } = ftAndLt(rows);
  return { held, broken, ftDistinct, ltCount, total: rows.length };
}

/** Percent or `null` (guarded division) — caller renders "—" for null. */
export function pct(numer: number, denom: number): number | null {
  return denom > 0 ? (numer / denom) * 100 : null;
}

export interface StripMetrics {
  /** events in the last rolling hour. */
  evPerHour: number;
  ftRatePct: number | null;
  heldPct: number | null;
  /** seconds since the last LARGE_TRADE, or `null`. */
  lastLtAgeS: number | null;
}

/** Live strip metrics over the accumulated tape (`nowS` = current epoch seconds). */
export function computeStripMetrics(rows: readonly TapeEvent[], nowS: number): StripMetrics {
  const { held, broken } = heldBroken(rows);
  const { ftDistinct, ltCount } = ftAndLt(rows);
  let evPerHour = 0;
  let lastLtTs: number | null = null;
  for (const r of rows) {
    if (r.ts >= nowS - 3600) evPerHour++;
    if (r.kind === 'LARGE_TRADE' && (lastLtTs === null || r.ts > lastLtTs)) lastLtTs = r.ts;
  }
  return {
    evPerHour,
    ftRatePct: pct(ftDistinct, ltCount),
    heldPct: pct(held, held + broken),
    lastLtAgeS: lastLtTs === null ? null : Math.max(0, nowS - lastLtTs),
  };
}

/** "Ns" under a minute, else "Nm Ss" (mockup marker-age convention). */
export function fmtAge(seconds: number | null): string {
  if (seconds === null) return '—';
  if (seconds < 60) return `${Math.round(seconds)}s`;
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds % 60);
  return `${m}m ${s}s`;
}

const HHMM = /^(\d{1,2}):(\d{2})$/;

/** Parse `HH:MM` UTC to seconds-since-midnight; 0 on malformed input. */
function hhmmToSec(v: string): number {
  const m = HHMM.exec(v);
  if (!m) return 0;
  return Number(m[1]) * 3600 + Number(m[2]) * 60;
}

const DAY_S = 86_400;

/**
 * Count HELLO session instances that intersect `[sinceS, beforeS]` (EVENTS/SESSION
 * denominator). Each of the 4 daily windows is anchored on every UTC day the range
 * touches; a window whose `end <= start` (SYDNEY 21:00→00:00) spans into the next
 * day. Instances are keyed by (session, dayStart) so midnight-spanning windows are
 * never double-counted.
 */
export function countSessionsInRange(
  sessions: readonly SessionSpec[],
  sinceS: number,
  beforeS: number,
): number {
  if (sessions.length === 0 || beforeS <= sinceS) return 0;
  const firstDay = Math.floor(sinceS / DAY_S) * DAY_S - DAY_S; // -1 day covers midnight spillover
  const lastDay = Math.floor(beforeS / DAY_S) * DAY_S;
  let count = 0;
  for (let day = firstDay; day <= lastDay; day += DAY_S) {
    for (const s of sessions) {
      const start = day + hhmmToSec(s.start_utc);
      const rawEnd = day + hhmmToSec(s.end_utc);
      const end = rawEnd <= start ? rawEnd + DAY_S : rawEnd; // spans midnight
      // overlap test against [sinceS, beforeS]
      if (start < beforeS && end > sinceS) count++;
    }
  }
  return count;
}
