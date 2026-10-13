/**
 * The intel grid's model: the columns, the nine rows of merged cells, and the
 * three lines the page prints around them.
 *
 * Pure. Every time comes from `./intelTime` and every word from `./wording`, so a
 * column, a cell and the card below cannot drift from one another.
 */

import { currentSessionAnchor } from '../../products/tradingDay';
import type { MarketCalendar } from '../../types/hello';
import {
  CHIME_LEAD_S,
  OUTLOOK_SETTLE_S,
  SPECIALIST_VALID_S,
  STALE_AFTER_S,
  calendarDayParts,
  gridColumns,
  latestFrameClose,
  latestSessionOpen,
  nextRunAt,
  nextSessionRunAt,
  nyHm,
  sastHm,
  sessionNameAt,
  tradingDayParts,
  utcHm,
  type Frame,
  type Grain,
} from './intelTime';
import {
  DASH,
  NO_RUN_IN_FORCE,
  NO_STORED_DAY_ANSWER,
  OLDER_NOT_LOADED_SUFFIX,
  PERMISSION_HEADS,
  REQUEST_FAILED_SUFFIX,
  atSessionOpen,
  frameLabel,
  frameWord,
  marketSuffix,
  noAnswerYet,
  noStoredAnswer,
  noStoredSessionAnswer,
  ranAtSessionOpen,
  sessionTitle,
  staleSessionSuffix,
  staleSuffix,
  type BiasFrame,
  type MarketPhase,
} from './wording';
import type { OutlookRunLean } from './outlook/outlookRun';
import type {
  CandleCell,
  CandleCells,
  DeltaCells,
  FusionPanel,
  SpecialistCycle,
  SpecialistFinding,
} from './specialists/specialistCycle';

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
 * The engine the run named: the one distinct non-null `model` of the cycle's
 * findings (K49). None, or more than one, is no name.
 */
export function engineName(cycle: SpecialistCycle | null): string | null {
  if (cycle === null) return null;
  const models = new Set<string>();
  for (const finding of cycle.findings.values()) {
    if (finding.model !== null) models.add(finding.model);
  }
  if (models.size !== 1) return null;
  return [...models][0];
}

/**
 * The scheduled run of `frame` that reads the close in force at `atS`. A run on
 * demand is never one, so it fills no cell of a grid row.
 */
function biasRunAt(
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

interface GridDayGroup {
  label: string;
  span: number;
}

export interface GridCell {
  start: number;
  span: number;
  vote: Vote | null;
  aria: string | null;
}

interface GridRow {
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

/** The run in force's own two clocks, its cadence, and the chip for a viewed close. */
export function stripModel(input: {
  cycle: SpecialistCycle | null;
  closeS: number;
  live: boolean;
}): { cycT: string; cycS: string; viewing: string | null } {
  const { cycle, closeS, live } = input;
  const viewing = live ? null : viewingChip(closeS);
  if (cycle === null || cycle.generatedAt === null) {
    return { cycT: DASH, cycS: NO_RUN_IN_FORCE, viewing };
  }
  const atHm = nyHm(cycle.generatedAt);
  const mode = cycle.fusion?.cycleMode;
  const cadence = mode === 'live_bias' ? ' · hourly run' : mode === 'half_hour' ? ' · half-hour run' : '';
  const held = atHm === nyHm(closeS) ? '' : ` · in force at ${nyHm(closeS)}`;
  return { cycT: `${atHm} NY`, cycS: `${utcHm(cycle.generatedAt)}Z${cadence}${held}`, viewing };
}

function viewingChip(closeS: number): string {
  const p = calendarDayParts(closeS);
  return `VIEWING ${p.dow} ${p.day} · ${nyHm(closeS)} NY CLOSE`;
}

/** An alignment score keeps one decimal only when it carries a fraction. */
function score(n: number | null): string {
  if (n === null) return DASH;
  return Number.isInteger(n) ? String(n) : n.toFixed(1);
}

export function fusionLine(fusion: FusionPanel): {
  long: string;
  short: string;
  dominant: string;
  dimensions: string;
  flow: string;
} {
  const side = fusion.dominantSide;
  return {
    long: score(fusion.longAlignmentScore),
    short: score(fusion.shortAlignmentScore),
    dominant: side === 'LONG' ? 'L' : side === 'SHORT' ? 'S' : '·',
    dimensions: `${fusion.dimensionsAligned === null ? DASH : fusion.dimensionsAligned} / 5`,
    flow: fusion.flowVote?.agreement ?? DASH,
  };
}

export function deltaCount(cells: DeltaCells): string {
  const counted = cells.timeframes.filter(
    (cell) => cell.verdict !== null && cell.verdict !== 'FLAT' && !cell.belowFloor,
  ).length;
  return `counted ${counted} of ${cells.timeframes.length} timeframes`;
}

function cellOf(cells: CandleCells, tf: string): CandleCell | null {
  return cells.timeframes.find((cell) => cell.tf === tf) ?? null;
}

export function h12Sentence(cells: CandleCells): string | null {
  const state = cellOf(cells, '15m')?.state;
  if (state === null || state === undefined) return null;
  const refused = state === 'BUYERS_IN_CONTROL' ? 'refuses a SHORT. A LONG passes.' : state === 'SELLERS_IN_CONTROL' ? 'refuses a LONG. A SHORT passes.' : 'refuses nothing. Both sides pass.';
  return `H12 reads the 15m candle: ${state} ${refused}`;
}

export function candleVote(cells: CandleCells): string | null {
  const lean = cellOf(cells, '30m')?.lean;
  if (lean === null || lean === undefined) return null;
  const word = lean === 'UP' ? '▲ up' : lean === 'DOWN' ? '▼ down' : '○ none';
  return `votes the 30m lean: ${word}`;
}

/** The fact family each specialist key cites; `options` cites none, so it is absent. */
export const FAMILY: Readonly<Record<string, string>> = {
  svi: 'F',
  cumulative_delta: 'F',
  liquidity: 'B',
  large_trades: 'P',
  candles: 'C',
};

export interface BiasInput {
  cal: MarketCalendar;
  nowS: number;
  frame: BiasFrame;
  runs: readonly OutlookRunLean[];
  selectedCloseS: number | null;
  generating: BiasFrame | null;
  generatingSinceMs: number | null;
  busyFrame: BiasFrame | null;
  requestFailed: boolean;
  phase: MarketPhase | null;
}

export interface BiasView {
  live: boolean;
  shown: OutlookRunLean | null;
  /** The card's head: the frame, or the session the answer is for. */
  title: string;
  glyphs: Record<BiasFrame, string | null>;
  status: string;
  next: string | null;
  since: string | null;
  empty: string | null;
  canGenerate: boolean;
  buttonText: string;
}

const GENERATING_LINE = 'Reading the tape and asking the model…';

const GLYPHS: Record<'LONG' | 'SHORT' | 'NONE', string> = { LONG: '▲', SHORT: '▼', NONE: '○' };

/** The newest run of `frame`, whatever started it and whatever it answered. */
function newestRun(runs: readonly OutlookRunLean[], frame: BiasFrame): OutlookRunLean | null {
  let newest: OutlookRunLean | null = null;
  for (const run of runs) {
    if (run.frame !== frame) continue;
    if (newest === null || newest.generatedAt < run.generatedAt) newest = run;
  }
  return newest;
}

/** The scheduled session run of the session open in force at `atS`. */
function sessionRunAt(
  runs: readonly OutlookRunLean[],
  cal: MarketCalendar,
  atS: number,
): OutlookRunLean | null {
  const openS = latestSessionOpen(cal, atS);
  if (openS === null) return null;
  return newestRun(
    runs.filter((run) => run.trigger === 'scheduled' && run.closeAt === openS),
    'session',
  );
}

/** The newest day run asked in the trading day of `atS`, at or before `atS`. */
function dayRunAt(runs: readonly OutlookRunLean[], atS: number): OutlookRunLean | null {
  const dayOpenS = currentSessionAnchor(atS * 1000).openEpoch;
  return newestRun(
    runs.filter((run) => run.asOf >= dayOpenS && run.asOf <= atS),
    'day',
  );
}

/** The run a frame shows: live, its newest; at a past close, the one in force then. */
function frameRunAt(input: BiasInput, frame: BiasFrame): OutlookRunLean | null {
  const { runs, cal, nowS, selectedCloseS } = input;
  if (frame === 'day') return dayRunAt(runs, selectedCloseS ?? nowS);
  if (selectedCloseS === null) return newestRun(runs, frame);
  if (frame === 'session') return sessionRunAt(runs, cal, selectedCloseS);
  return biasRunAt(runs, cal, frame, selectedCloseS);
}

/** The instant whose session the card names: the shown run's, else the view's own. */
function sessionInstant(input: BiasInput, shown: OutlookRunLean | null): number {
  if (shown !== null) return shown.trigger === 'scheduled' && shown.closeAt !== null ? shown.closeAt : shown.asOf;
  if (input.selectedCloseS === null) return input.nowS;
  return latestSessionOpen(input.cal, input.selectedCloseS) ?? input.selectedCloseS;
}

/**
 * The missing-answer words for `frame`, or null when every expected run is stored.
 * The 30m frame's run fires one minute before the next bell, so its close counts as
 * missing only once that trigger and the settle grace have gone by; the other frames
 * keep the close-and-settle rule.
 */
function latestDue(input: BiasInput): string | null {
  const { cal, frame, nowS, runs } = input;
  const stored = (mark: number) =>
    runs.some((run) => run.frame === frame && run.trigger === 'scheduled' && run.closeAt === mark);
  if (frame === 'day') return null;
  if (frame === 'session') {
    const openS = latestSessionOpen(cal, nowS);
    return openS !== null && !stored(openS) && nowS >= openS + STALE_AFTER_S
      ? staleSessionSuffix(sessionNameAt(openS))
      : null;
  }
  if (frame === '30m') {
    const bound = latestFrameClose(cal, '30m', nowS - CHIME_LEAD_S - STALE_AFTER_S);
    return bound !== null && !stored(bound) ? staleSuffix(sastHm(bound)) : null;
  }
  const closeS = latestFrameClose(cal, frame, nowS);
  return closeS !== null && !stored(closeS) && nowS >= closeS + STALE_AFTER_S
    ? staleSuffix(sastHm(closeS))
    : null;
}

function scheduledTail(frame: BiasFrame, closeAt: number | null): string {
  if (closeAt === null) return 'after the  close';
  return frame === 'session' ? atSessionOpen(sessionNameAt(closeAt)) : `after the ${sastHm(closeAt)} close`;
}

/** What a frame's button carries: the newest run's own verdict, or nothing. */
function glyphOf(run: OutlookRunLean | null): string | null {
  return run !== null && run.status === 'answered' && run.permission !== null
    ? GLYPHS[run.permission]
    : null;
}

function permissionOf(run: OutlookRunLean): 'LONG' | 'SHORT' | 'NONE' {
  return run.permission ?? 'NONE';
}

/**
 * How long the view has been waiting on the model, in whole seconds. The page's
 * clock is seconds and the request's start is milliseconds.
 */
function secondsSince(nowS: number, sinceMs: number | null): number {
  if (sinceMs === null) return 0;
  return Math.max(0, Math.floor((nowS * 1000 - sinceMs) / 1000));
}

function statusLine(input: BiasInput, shown: OutlookRunLean | null, live: boolean): string {
  const { nowS, frame, generating, generatingSinceMs, busyFrame, requestFailed, phase } = input;
  if (!live) {
    return shown === null
      ? 'return to live to generate'
      : `as of ${sastHm(shown.asOf)} SAST · return to live to generate`;
  }
  if (generating === frame) return `${GENERATING_LINE} ${secondsSince(nowS, generatingSinceMs)}s`;
  const base =
    shown === null
      ? ''
      : shown.trigger === 'on_demand'
        ? `as of ${sastHm(shown.asOf)} SAST · on demand`
        : `as of ${sastHm(shown.asOf)} SAST · ${scheduledTail(frame, shown.closeAt)}`;
  const due = latestDue(input);
  const parts: string[] = [];
  if (due !== null) parts.push(due);
  const other = generating !== null && generating !== frame ? generating : busyFrame;
  if (other !== null) parts.push(` · a ${frameWord(other)} run is in progress`);
  if (requestFailed) parts.push(REQUEST_FAILED_SUFFIX);
  parts.push(marketSuffix(phase));
  const tail = parts.filter((p) => p !== '').join('');
  return base === '' ? (tail === '' ? '' : tail.replace(/^ · /, '')) : base + tail;
}

function nextLine(input: BiasInput, live: boolean): string | null {
  const { cal, frame, nowS } = input;
  if (!live || frame === 'day') return null;
  const at = frame === 'session' ? nextSessionRunAt(cal, nowS) : nextRunAt(cal, frame, nowS);
  if (at === null) return null;
  const minutes = Math.floor((at - input.nowS) / 60);
  const when = `${sastHm(at)} SAST`;
  if (minutes < 60) return `next run ${when}, in ${minutes} min`;
  return `next run ${when}, in ${Math.floor(minutes / 60)} h ${minutes % 60} min`;
}

function sinceLine(input: BiasInput, shown: OutlookRunLean | null, live: boolean): string | null {
  if (shown === null || shown.status !== 'answered' || shown.trigger !== 'scheduled' || shown.closeAt === null) return null;
  const closeAt = shown.closeAt;
  if (input.frame === 'session') return ranAtSessionOpen(sessionNameAt(closeAt));
  const onClose = `Run on the ${sastHm(closeAt)} SAST close`;
  if (!live) return onClose;
  const answer = permissionOf(shown);
  const before = input.runs
    .filter((run) => run.frame === input.frame && run.trigger === 'scheduled' && run.status === 'answered' && run.closeAt !== null && run.closeAt <= closeAt)
    .sort((a, b) => (a.closeAt ?? 0) - (b.closeAt ?? 0));
  const previous = before[before.length - 2];
  if (previous === undefined) return onClose;
  const was = permissionOf(previous);
  if (was === answer) {
    let k = 0;
    for (let i = before.length - 1; i >= 0 && permissionOf(before[i]) === answer; i -= 1) k += 1;
    return `${PERMISSION_HEADS[answer]} for ${k} closes, since ${sastHm(before[before.length - k].asOf)} SAST`;
  }
  let j = 0;
  for (let i = before.length - 2; i >= 0 && permissionOf(before[i]) === was; i -= 1) j += 1;
  const tail = was === 'LONG' ? 'long' : was === 'SHORT' ? 'short' : 'aside';
  return `Turned from ${PERMISSION_HEADS[was]} at ${sastHm(shown.asOf)} SAST, after ${j} closes ${tail}`;
}

/** The words for a frame with no run to show. */
function emptyLine(input: BiasInput): string {
  const { cal, frame, selectedCloseS } = input;
  if (selectedCloseS === null) return noAnswerYet(frame);
  if (frame === 'day') return NO_STORED_DAY_ANSWER;
  if (frame === 'session') return noStoredSessionAnswer(sessionNameAt(sessionInstant(input, null)));
  const viewedClose = latestFrameClose(cal, frame, selectedCloseS);
  return viewedClose === null ? noAnswerYet(frame) : noStoredAnswer(sastHm(viewedClose));
}

export function biasView(input: BiasInput): BiasView {
  const live = input.selectedCloseS === null;
  const shown = frameRunAt(input, input.frame);
  const glyph = (frame: BiasFrame) => glyphOf(frameRunAt(input, frame));
  return {
    live,
    shown,
    title:
      input.frame === 'session'
        ? sessionTitle(sessionNameAt(sessionInstant(input, shown)))
        : frameLabel(input.frame),
    glyphs: { '30m': glyph('30m'), '4h': glyph('4h'), session: glyph('session'), day: glyph('day') },
    status: statusLine(input, shown, live),
    next: nextLine(input, live),
    since: sinceLine(input, shown, live),
    empty: shown !== null ? null : emptyLine(input),
    canGenerate: live && input.phase === 'open' && input.generating === null && input.busyFrame === null,
    buttonText: input.generating === input.frame ? 'GENERATING…' : 'GENERATE NOW',
  };
}
