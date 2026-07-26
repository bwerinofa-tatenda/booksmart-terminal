/**
 * Closed-market fallback for the tape (operator item 7, 2026-07-26).
 *
 * The LIVE window is "today since 21:00 UTC". On a Sunday afternoon that boundary is
 * SATURDAY 21:00 — an empty box sitting one step above Friday's session — so the
 * Events page rendered "no events" while the six tape domains held a full Friday in
 * the database. The page then widens its query; this picks the newest TRADING DAY
 * inside the widened result so the tape shows ONE session rather than a week smeared
 * together, and hands back the bounds that session's stat tiles must be denominated
 * over (the widened window would divide EVENTS/SESSION by ~28 instead of ~4).
 */

import { tradingDayStartEpoch } from '../../products/tradingDay';
import type { TapeEvent } from './tapeEvent';

const DAY_S = 86_400;

export interface LastSession {
  /** rows inside the newest trading day, in the caller's order. */
  rows: readonly TapeEvent[];
  /** that trading day's 21:00-UTC start. */
  sinceS: number;
  /** its 21:00-UTC end — a whole closed session, NOT `now`. */
  beforeS: number;
  /** newest row ts — the "AS OF" stamp and the in-session clock for the strip. */
  asOfS: number;
}

/**
 * The newest trading day present in `rows`. `null` when there are no rows at all,
 * i.e. the widened query found nothing either — the caller says so rather than
 * leaving a bounded search silent. Scans for the max instead of trusting `rows[0]`
 * so the result does not depend on the caller's sort.
 */
export function lastSessionWithData(rows: readonly TapeEvent[]): LastSession | null {
  if (rows.length === 0) return null;
  let newest = rows[0].ts;
  for (const r of rows) if (r.ts > newest) newest = r.ts;
  const sinceS = tradingDayStartEpoch(newest * 1000);
  return {
    rows: rows.filter((r) => r.ts >= sinceS),
    sinceS,
    beforeS: sinceS + DAY_S,
    asOfS: newest,
  };
}
