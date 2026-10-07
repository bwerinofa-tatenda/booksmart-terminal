/**
 * Test support for the intel page's data layer.
 *
 * A `.ts` file, so the react-refresh lint rule doesn't scan it (N52). Each name is
 * added in the red step that first uses it.
 */

import { normalizeHistoryRows } from '../../lib/historyRow';
import type { MarketCalendar } from '../../types/hello';
import {
  buildCycles,
  normalizeFinding,
  normalizeFusion,
  type FusionPanel,
  type SpecialistCycle,
  type SpecialistFinding,
} from './specialists/specialistCycle';

export const NY_CAL: MarketCalendar = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [],
};

/** Friday 2026-10-02 at 11:17 New York (`15:17:00Z`). */
export const NOW_S = 1_790_954_220;

/** The four session opens of that trading day: Thursday 18:00 New York, then 00:00, 07:00 and 13:00 UTC. */
export const SYDNEY_OPEN = 1_790_892_000;
export const ASIA_OPEN = 1_790_899_200;
export const LONDON_OPEN = 1_790_924_400;
export const NY_OPEN = 1_790_946_000;

/** The ISO-8601 UTC text of an epoch second, as `toISOString` writes it. */
function iso(epochS: number): string {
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

/** Every field of `history.specialist_findings`, as the history domain sends it. */
export function findingRow(
  cycleId: string,
  atS: number,
  key: string,
  over: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    generated_at: iso(atS),
    cycle_id: cycleId,
    panel_id: cycleId,
    specialist_key: key,
    bias: 'NEUTRAL',
    state: 'BALANCED',
    trajectory: null,
    confidence: null,
    one_line: 'two-sided',
    primary_level: null,
    primary_level_role: null,
    degraded: false,
    failure_class: null,
    retry_count: null,
    latency_ms: null,
    provider: null,
    model: null,
    cells: null,
    ...over,
  };
}

/** The stored finding `findingRow` for `key` normalizes to, cells and all. */
export function finding(key: string, over: Record<string, unknown> = {}): SpecialistFinding {
  const rows = normalizeHistoryRows([findingRow('c-1100', 1_790_953_205, key, over)], 'generated_at');
  return normalizeFinding(rows[0]);
}

/** Every field of `history.fusion_panels`. */
export function fusionRow(
  cycleId: string,
  atS: number,
  over: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    generated_at: iso(atS),
    cycle_id: cycleId,
    panel_id: cycleId,
    alignment_score: 3,
    dimensions_aligned: 3,
    long_alignment_score: 3,
    short_alignment_score: 1,
    dominant_side: 'LONG',
    shared_level_weight: null,
    flow_vote: { direction: 'LONG', vote: 1, agreement: 'COHERENT', quality: null },
    cycle_mode: 'live_bias',
    cycle_complete: true,
    ...over,
  };
}

/** What `cycleRows` lets a caller change, per specialist key or on the fusion row. */
interface CycleRowsOver {
  bias?: Record<string, string>;
  deferred?: Record<string, string | null>;
  dominant?: string;
  mode?: string;
}

/** One cycle's six findings and its fusion panel. */
export function cycleRows(
  cycleId: string,
  atS: number,
  over: CycleRowsOver = {},
): { findings: Record<string, unknown>[]; fusion: Record<string, unknown> } {
  const keys = ['svi', 'cumulative_delta', 'liquidity', 'large_trades', 'options', 'candles'];
  const findings = keys.map((key) =>
    findingRow(cycleId, atS, key, {
      bias: over.bias?.[key] ?? 'NEUTRAL',
      ...(key in (over.deferred ?? {})
        ? { degraded: true, state: 'DEFER', failure_class: over.deferred?.[key] ?? null }
        : {}),
    }),
  );
  return {
    findings,
    fusion: fusionRow(cycleId, atS, {
      ...(over.dominant === undefined ? {} : { dominant_side: over.dominant }),
      ...(over.mode === undefined ? {} : { cycle_mode: over.mode }),
    }),
  };
}

/** The cycles of any number of `cycleRows` sets, through the page's own readers. */
export function cyclesOf(
  ...sets: { findings: Record<string, unknown>[]; fusion: Record<string, unknown> }[]
): SpecialistCycle[] {
  const rows = normalizeHistoryRows(
    sets.flatMap((set) => [...set.findings, set.fusion]),
    'generated_at',
  );
  const findings: SpecialistFinding[] = [];
  const fusions: FusionPanel[] = [];
  for (const row of rows) {
    if ('specialist_key' in row) findings.push(normalizeFinding(row));
    else fusions.push(normalizeFusion(row));
  }
  return buildCycles(findings, fusions);
}

/** The `generated_at` of a fixture row, as the epoch second a pager's cursor carries. */
function generatedAtS(row: Record<string, unknown>): number {
  return Date.parse(String(row.generated_at)) / 1000;
}

/**
 * A `setHistoryReply` function over a fixed set of rows: the ones the window holds,
 * oldest first, and only the newest `pageSize` of them when a size is given. The
 * pager never stops on a short page, so a short page is how a test drives it.
 */
export function serve(
  rows: Record<string, unknown>[],
  pageSize?: number,
): (params: Record<string, unknown> | undefined) => unknown {
  return (params) => {
    const before = Number(params?.before);
    const since = Number(params?.since);
    const held = rows
      .filter((row) => generatedAtS(row) < before && generatedAtS(row) >= since)
      .sort((a, b) => generatedAtS(a) - generatedAtS(b));
    return { instrument: '', rows: pageSize === undefined ? held : held.slice(-pageSize) };
  };
}

/** The 09:00 cycle, its fusion neutral. */
export const C0900 = cycleRows('c-0900', 1_790_946_005, { dominant: 'NONE' });

/** The 10:00 cycle: flow long, options deferred. */
export const C1000 = cycleRows('c-1000', 1_790_949_605, {
  bias: { svi: 'LONG', cumulative_delta: 'LONG' },
  deferred: { options: 'options_stale' },
  dominant: 'LONG',
});

/** The 10:30 cycle, written by the half-hour cadence. */
export const C1030 = cycleRows('c-1030', 1_790_951_405, { mode: 'half_hour', dominant: 'NONE' });

/** The 11:00 cycle: flow short, options deferred. */
export const C1100 = cycleRows('c-1100', 1_790_953_205, {
  bias: { svi: 'SHORT' },
  deferred: { options: 'options_stale' },
  dominant: 'SHORT',
});
