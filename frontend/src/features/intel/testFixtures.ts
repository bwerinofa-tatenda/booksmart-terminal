/**
 * Test support for the intel page's data layer.
 *
 * A `.ts` file, so the react-refresh lint rule doesn't scan it (N52). Each name is
 * added in the red step that first uses it.
 */

import type { MarketCalendar } from '../../types/hello';

export const NY_CAL: MarketCalendar = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [],
};

/** Friday 2026-10-02 at 11:17 New York (`15:17:00Z`). */
export const NOW_S = 1_790_954_220;

/** The ISO-8601 UTC text of an epoch second, as `toISOString` writes it. */
export function iso(epochS: number): string {
  return new Date(epochS * 1000).toISOString();
}

/** A lean `outlook_runs` row: the ten fields the grid's history domain sends. */
export function leanRun(
  id: number,
  frame: string,
  closeS: number,
  over: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    id,
    frame,
    close_at: iso(closeS),
    as_of: iso(closeS + 151),
    generated_at: iso(closeS + 170),
    trigger: 'scheduled',
    status: 'answered',
    permission: 'LONG',
    confidence: 'MEDIUM',
    model: 'm-1',
    ...over,
  };
}

/** A lean row on demand: no close, and `as_of` the moment of the request. */
export function onDemandRun(
  id: number,
  frame: string,
  asOfS: number,
  over: Record<string, unknown> = {},
): Record<string, unknown> {
  return leanRun(id, frame, 0, {
    close_at: null,
    as_of: iso(asOfS),
    generated_at: iso(asOfS + 20),
    trigger: 'on_demand',
    ...over,
  });
}

/** A full `get_outlook_run` row: the lean fields plus the answer and the facts. */
export function fullRun(
  id: number,
  frame: string,
  closeS: number,
  over: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    ...leanRun(id, frame, closeS),
    contract: 'GCZ6',
    error: null,
    answer: {
      permission: 'LONG',
      confidence: 'MEDIUM',
      summary: 'Buyers hold the 30m.',
      reasons: [
        { stance: 'FOR', text: 'r1', facts: ['C1', 'F2'] },
        { stance: 'AGAINST', text: 'r2', facts: ['B1'] },
      ],
      would_change: [{ text: 'w1', facts: ['C1'] }],
    },
    facts: {
      head: 'FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time',
      facts: [
        { id: 'C1', lean: 'UP', text: 'f1' },
        { id: 'F2', lean: 'NONE', text: 'f2' },
        { id: 'B1', lean: 'DOWN', text: 'f3' },
      ],
    },
    ...over,
  };
}