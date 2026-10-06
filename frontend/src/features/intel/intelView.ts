/**
 * The intel grid's model: the columns, the nine rows of merged cells, and the
 * three lines the page prints around them.
 *
 * Pure. Every time comes from `./intelTime` and every word from `./wording`, so a
 * column, a cell and the card below cannot drift from one another.
 */

import type { MarketCalendar } from '../../types/hello';
import {
  OUTLOOK_SETTLE_S,
  SPECIALIST_VALID_S,
  calendarDayParts,
  gridColumns,
  latestFrameClose,
  nyHm,
  tradingDayParts,
  type Frame,
  type Grain,
} from './intelTime';
import { OLDER_NOT_LOADED_SUFFIX, frameLabel } from './wording';
import type { OutlookRunLean } from './outlook/outlookRun';
import type { SpecialistCycle, SpecialistFinding } from './specialists/specialistCycle';

/** What one cell of the grid shows: a side, a neutral, or a defer. */
export type Vote = 'L' | 'S' | '·' | 'D';

/** The six specialist rows, in the order the page draws them. */
const SPECIALIST_KEYS = ['svi', 'cumulative_delta', 'liquidity', 'large_trades', 'options', 'candles'] as const;

/** The two bias frames, the wider first. */
const BIAS_FRAMES = ['4h', '30m'] as const;

export function voteOf(finding: SpecialistFinding): Vote {
  if (finding.degraded) return 'D';
  if (finding.bias === 'LONG') return 'L';
  if (finding.bias === 'SHORT') return 'S';
  return '·';
}

/**
 * The read a column shows: the newest cycle stored between the close's settle
 * delay and its validity window. The NOW column bounds against the clock instead.
 */
export function cycleInForce(
  cycles: readonly SpecialistCycle[],
  column: { closeS: number; isNow: boolean },
  nowS: number,
): SpecialistCycle | null {
  const newest = column.isNow ? nowS : column.closeS + OUTLOOK_SETTLE_S;
  const oldest = column.isNow ? nowS - SPECIALIST_VALID_S : column.closeS - SPECIALIST_VALID_S;
  let inForce: SpecialistCycle | null = null;
  for (const cycle of cycles) {
    const at = cycle.generatedAt;
    if (at === null || at > newest || at < oldest) continue;
    if (inForce === null || (inForce.generatedAt ?? 0) < at) inForce = cycle;
  }
  return inForce;
}

/**
 * The scheduled run of `frame` that reads the close in force at `atS`. A run on
 * demand is never one, so it fills no cell of a grid row.
 */
export function biasRunAt(
  runs: readonly OutlookRunLean[],
  cal: MarketCalendar,
  frame: Frame,
  atS: number,
): OutlookRunLean | null {
  const closeAt = latestFrameClose(cal, frame, atS);
  if (closeAt === null) return null;
  let run: OutlookRunLean | null = null;
  for (const candidate of runs) {
    if (candidate.frame !== frame || candidate.trigger !== 'scheduled') continue;
    if (candidate.closeAt !== closeAt) continue;
    if (run === null || run.generatedAt < candidate.generatedAt) run = candidate;
  }
  return run;
}

/**
 * Where a selection lands on `columns`: a column stays put, anything else falls
 * back to the newest column at or before it, and the newest column is the live
 * view, which `selectedCloseS` calls null.
 */
export function resolveSelection(
  columns: readonly number[],
  selectedCloseS: number | null,
): number | null {
  if (selectedCloseS === null || columns.length === 0) return null;
  let picked = columns[0];
  for (const closeS of columns) {
    if (closeS > selectedCloseS) break;
    picked = closeS;
  }
  return picked === columns[columns.length - 1] ? null : picked;
}

export interface GridColumn {
  closeS: number;
  isNow: boolean;
  label: string;
  aria: string;
}

export interface GridDayGroup {
  label: string;
  span: number;
}

export interface GridCell {
  start: number;
  span: number;
  vote: Vote | null;
  aria: string | null;
}

export interface GridRow {
  label: string;
  cells: GridCell[];
}

export interface GridInput {
  cal: MarketCalendar;
  nowS: number;
  grain: Grain;
  cycles: readonly SpecialistCycle[];
  runs: readonly OutlookRunLean[];
  truncated: boolean;
}

export interface GridModel {
  columns: GridColumn[];
  dayGroups: GridDayGroup[];
  rows: GridRow[];
  spanLine: string;
  deferred: string[];
  rule: string;
}

/** The hour of a column, or nothing on a half hour, which the 30m row's own label carries. */
function columnOf(closeS: number, isNow: boolean, grain: Grain): GridColumn {
  const hm = nyHm(closeS);
  return {
    closeS,
    isNow,
    label: isNow ? 'NOW' : grain === '30m' && hm.endsWith(':30') ? '' : hm.slice(0, 2),
    aria: `Open the ${hm} New York close`,
  };
}

function dayLabel(dow: string, day: number, mon: string, span: number): string {
  if (span >= 5) return `${dow} ${day} ${mon}`;
  if (span >= 2) return `${dow} ${day}`;
  return dow;
}

/** The columns' trading days, one group per run of adjacent columns. */
function dayGroupsOf(columns: readonly GridColumn[]): GridDayGroup[] {
  const days: { dow: string; day: number; mon: string; span: number }[] = [];
  for (const column of columns) {
    const p = tradingDayParts(column.closeS);
    const last = days[days.length - 1];
    if (last !== undefined && last.dow === p.dow && last.day === p.day && last.mon === p.mon) {
      last.span += 1;
      continue;
    }
    days.push({ ...p, span: 1 });
  }
  return days.map((d) => ({ label: dayLabel(d.dow, d.day, d.mon, d.span), span: d.span }));
}

/** One column's cell, before the adjacent columns have been merged into it. */
interface ColumnValue {
  vote: Vote | null;
  /** What holds the cell: a cycle key, a run id, or null when the column is blank. */
  runKey: string | null;
  at: number | null;
  /** Whether a `·` on this row reads as neutral rather than none. */
  neutral: boolean;
}

const BLANK: ColumnValue = { vote: null, runKey: null, at: null, neutral: false };

function specialistValue(
  cycles: readonly SpecialistCycle[],
  column: GridColumn,
  nowS: number,
  key: string,
): ColumnValue {
  const cycle = cycleInForce(cycles, column, nowS);
  if (cycle === null) return BLANK;
  const finding = cycle.findings.get(key);
  if (finding === undefined) return BLANK;
  return { vote: voteOf(finding), runKey: cycle.key, at: cycle.generatedAt, neutral: true };
}

function fusionValue(cycles: readonly SpecialistCycle[], column: GridColumn, nowS: number): ColumnValue {
  const cycle = cycleInForce(cycles, column, nowS);
  if (cycle === null || cycle.fusion === null) return BLANK;
  const side = cycle.fusion.dominantSide;
  return {
    vote: side === 'LONG' ? 'L' : side === 'SHORT' ? 'S' : '·',
    runKey: cycle.key,
    at: cycle.generatedAt,
    neutral: false,
  };
}

function biasValue(
  runs: readonly OutlookRunLean[],
  cal: MarketCalendar,
  frame: Frame,
  column: GridColumn,
): ColumnValue {
  const run = biasRunAt(runs, cal, frame, column.closeS);
  if (run === null) return BLANK;
  const permission = run.status === 'answered' ? run.permission : null;
  return {
    vote: permission === 'LONG' ? 'L' : permission === 'SHORT' ? 'S' : permission === 'NONE' ? '·' : 'D',
    runKey: String(run.id),
    at: run.asOf,
    neutral: false,
  };
}

function ariaOf(label: string, value: ColumnValue, span: number): string | null {
  if (value.vote === null || value.at === null) return null;
  const word =
    value.vote === 'L' ? 'long' : value.vote === 'S' ? 'short' : value.vote === 'D' ? 'defer' : value.neutral ? 'neutral' : 'none';
  const wide = span > 1 ? `, in force for ${span} columns` : '';
  return `${label}, run at ${nyHm(value.at)} New York, ${word}${wide}`;
}

/** One row: the columns' values, merged where the same read holds. */
function rowOf(label: string, values: readonly ColumnValue[]): GridRow {
  const merged: { start: number; span: number; value: ColumnValue }[] = [];
  values.forEach((value, start) => {
    const held = merged[merged.length - 1];
    if (held !== undefined && (held.value.runKey === value.runKey || (held.value.vote === null && value.vote === null))) {
      held.span += 1;
      return;
    }
    merged.push({ start, span: 1, value });
  });
  return {
    label,
    cells: merged.map(({ start, span, value }) => ({ start, span, vote: value.vote, aria: ariaOf(label, value, span) })),
  };
}

function rowsOf(input: GridInput, columns: readonly GridColumn[]): GridRow[] {
  const { cal, nowS, cycles, runs } = input;
  const specialists = SPECIALIST_KEYS.map((key) =>
    rowOf(key, columns.map((column) => specialistValue(cycles, column, nowS, key))),
  );
  const fusion = rowOf('fusion', columns.map((column) => fusionValue(cycles, column, nowS)));
  const bias = BIAS_FRAMES.map((frame) =>
    rowOf(`bias ${frameLabel(frame)}`, columns.map((column) => biasValue(runs, cal, frame, column))),
  );
  return [...specialists, fusion, ...bias];
}

function spanLineOf(columns: readonly GridColumn[], truncated: boolean): string {
  const first = columns[0];
  if (first === undefined) return '';
  const p = calendarDayParts(first.closeS);
  const line = `${columns.length} columns · from ${p.dow} ${p.day} ${p.mon} ${nyHm(first.closeS)} NY`;
  return truncated ? line + OLDER_NOT_LOADED_SUFFIX : line;
}

/** What the window's own runs failed at, counted by run rather than by column. */
function deferredOf(input: GridInput, columns: readonly GridColumn[]): string[] {
  const distinct: SpecialistCycle[] = [];
  const seen = new Set<string>();
  for (const column of columns) {
    const cycle = cycleInForce(input.cycles, column, input.nowS);
    if (cycle === null || seen.has(cycle.key)) continue;
    seen.add(cycle.key);
    distinct.push(cycle);
  }
  const lines: string[] = [];
  for (const key of SPECIALIST_KEYS) {
    const counts = new Map<string, number>();
    for (const cycle of distinct) {
      const finding = cycle.findings.get(key);
      if (finding === undefined || !finding.degraded) continue;
      const failure = finding.failureClass ?? 'unlabelled';
      counts.set(failure, (counts.get(failure) ?? 0) + 1);
    }
    for (const [failure, n] of counts) lines.push(`${failure} × ${n} (${key})`);
  }
  return lines;
}

const RULE =
  'One column per {grain} candle close on the New York clock; the last column is now. ' +
  'Each cell is the read in force at that close. ' +
  'A read that held across several closes is drawn as one wide cell.';

export function gridModel(input: GridInput): GridModel {
  const { cal, nowS, grain, truncated } = input;
  const closes = gridColumns(cal, nowS, grain);
  const columns = closes.map((closeS, i) => columnOf(closeS, i === closes.length - 1, grain));
  return {
    columns,
    dayGroups: dayGroupsOf(columns),
    rows: rowsOf(input, columns),
    spanLine: spanLineOf(columns, truncated),
    deferred: deferredOf(input, columns),
    rule: RULE.replace('{grain}', grain),
  };
}