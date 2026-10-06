import { describe, expect, it } from 'vitest';
import { cycleInForce, gridModel, resolveSelection } from './intelView';
import type { OutlookRunLean } from './outlook/outlookRun';
import { normalizeLeanRun } from './outlook/outlookRun';
import {
  C0900,
  C1000,
  C1030,
  C1100,
  cycleRows,
  cyclesOf,
  leanRun,
  NOW_S,
  NY_CAL,
  onDemandRun,
} from './testFixtures';

type GridInput = Parameters<typeof gridModel>[0];
type Model = ReturnType<typeof gridModel>;

/** The grid model at `NOW_S`, the 30m grain, with the three hourly cycles in force. */
function model(over: Partial<GridInput> = {}): Model {
  return gridModel({
    cal: NY_CAL,
    nowS: NOW_S,
    grain: '30m',
    cycles: cyclesOf(C0900, C1000, C1100),
    runs: [],
    truncated: false,
    ...over,
  });
}

/** One row's cells as `{start, span, vote}`, the seam the plan's rows are written against. */
function cellsOf(rows: Model['rows'], label: string) {
  const row = rows.find((r) => r.label === label);
  return (row?.cells ?? []).map(({ start, span, vote }) => ({ start, span, vote }));
}

function cellAt(rows: Model['rows'], label: string, start: number) {
  return rows.find((r) => r.label === label)?.cells.find((c) => c.start === start);
}

/** A scheduled run of `frame` for `closeS`; the fixture always normalizes, so it never nulls. */
function run(frame: string, closeS: number, over: Record<string, unknown> = {}): OutlookRunLean {
  return stored(leanRun(closeS, frame, closeS, over));
}

/** A stored row as the grid reads it; a fixture that did not normalize would be a broken test. */
function stored(row: Record<string, unknown>): OutlookRunLean {
  const lean = normalizeLeanRun(row);
  if (lean === null) throw new Error('the fixture run does not normalize');
  return lean;
}

describe('the grid model', () => {
  it('the rows are the six specialists, fusion and the two bias frames', () => {
    expect(model().rows.map((r) => r.label)).toEqual([
      'svi',
      'cumulative_delta',
      'liquidity',
      'large_trades',
      'options',
      'candles',
      'fusion',
      'bias 4H',
      'bias 30m',
    ]);
  });

  it('a read that held across two closes is one wide cell', () => {
    expect(cellsOf(model().rows, 'svi')).toEqual([
      { start: 0, span: 19, vote: null },
      { start: 19, span: 2, vote: '·' },
      { start: 21, span: 2, vote: 'L' },
      { start: 23, span: 1, vote: 'S' },
    ]);
  });

  it('a half-hour run splits the cell at its close', () => {
    const m = model({ cycles: cyclesOf(C0900, C1000, C1030, C1100) });
    expect(cellsOf(m.rows, 'svi')).toEqual([
      { start: 0, span: 19, vote: null },
      { start: 19, span: 2, vote: '·' },
      { start: 21, span: 1, vote: 'L' },
      { start: 22, span: 1, vote: '·' },
      { start: 23, span: 1, vote: 'S' },
    ]);
  });

  it('at the 1h grain a half-hour run between two columns is not drawn', () => {
    const m = model({ grain: '1h', cycles: cyclesOf(C0900, C1000, C1030, C1100) });
    expect(cellsOf(m.rows, 'svi')).toEqual([
      { start: 0, span: 21, vote: null },
      { start: 21, span: 1, vote: '·' },
      { start: 22, span: 1, vote: 'L' },
      { start: 23, span: 1, vote: 'S' },
    ]);
  });

  it('two deferred runs stay two cells and are counted by run', () => {
    const m = model();
    expect(cellsOf(m.rows, 'options')).toEqual([
      { start: 0, span: 19, vote: null },
      { start: 19, span: 2, vote: '·' },
      { start: 21, span: 2, vote: 'D' },
      { start: 23, span: 1, vote: 'D' },
    ]);
    expect(m.deferred).toEqual(['options_stale × 2 (options)']);
  });

  it('nothing deferred gives an empty list', () => {
    expect(model({ cycles: cyclesOf(C0900) }).deferred).toEqual([]);
  });

  it('a deferred finding with no class is listed as unlabelled', () => {
    const m = model({
      cycles: cyclesOf(cycleRows('c-1100', 1_790_953_205, { deferred: { options: null } })),
    });
    expect(m.deferred).toEqual(['unlabelled × 1 (options)']);
  });

  it('the fusion row follows the dominant side, and a tie reads as neutral', () => {
    expect(cellsOf(model().rows, 'fusion')).toEqual([
      { start: 0, span: 19, vote: null },
      { start: 19, span: 2, vote: '·' },
      { start: 21, span: 2, vote: 'L' },
      { start: 23, span: 1, vote: 'S' },
    ]);
    const tie = model({
      cycles: cyclesOf(C0900, C1000, cycleRows('c-1100', 1_790_953_205, { dominant: 'TIE' })),
    });
    expect(cellAt(tie.rows, 'fusion', 23)?.vote).toBe('·');
  });

  it('the 4H bias row holds a run until the next four-hour close', () => {
    const m = model({
      runs: [run('4h', 1_790_935_200, { permission: 'SHORT' }), run('4h', 1_790_949_600)],
    });
    expect(cellsOf(m.rows, 'bias 4H')).toEqual([
      { start: 0, span: 13, vote: null },
      { start: 13, span: 8, vote: 'S' },
      { start: 21, span: 3, vote: 'L' },
    ]);
  });

  it('a 30m run with no answer draws as defer, and a close with no run stays blank', () => {
    const m = model({
      runs: [run('30m', 1_790_949_600), run('30m', 1_790_951_400, { status: 'no_answer' })],
    });
    expect(cellsOf(m.rows, 'bias 30m')).toEqual([
      { start: 0, span: 21, vote: null },
      { start: 21, span: 1, vote: 'L' },
      { start: 22, span: 1, vote: 'D' },
      { start: 23, span: 1, vote: null },
    ]);
  });

  it('a run on demand fills no cell', () => {
    const m = model({
      runs: [
        run('30m', 1_790_949_600),
        run('30m', 1_790_951_400, { status: 'no_answer' }),
        stored(onDemandRun(9, '30m', 1_790_953_500, { permission: 'SHORT' })),
      ],
    });
    expect(cellsOf(m.rows, 'bias 30m')).toEqual([
      { start: 0, span: 21, vote: null },
      { start: 21, span: 1, vote: 'L' },
      { start: 22, span: 1, vote: 'D' },
      { start: 23, span: 1, vote: null },
    ]);
  });

  it('a cell names its run, its word and its span', () => {
    const m = model();
    expect(cellAt(m.rows, 'svi', 21)?.aria).toBe(
      'svi, run at 10:00 New York, long, in force for 2 columns',
    );
    expect(cellAt(m.rows, 'options', 23)?.aria).toBe('options, run at 11:00 New York, defer');
    expect(cellAt(m.rows, 'fusion', 19)?.aria).toBe(
      'fusion, run at 09:00 New York, none, in force for 2 columns',
    );
    const with4h = model({
      runs: [run('4h', 1_790_935_200, { permission: 'SHORT' }), run('4h', 1_790_949_600)],
    });
    expect(cellAt(with4h.rows, 'bias 4H', 21)?.aria).toBe(
      'bias 4H, run at 10:02 New York, long, in force for 3 columns',
    );
    expect(cellAt(with4h.rows, 'bias 4H', 0)?.aria).toBeNull();
  });

  it('a column is labelled by its New York hour, and the last one is NOW', () => {
    const m = model();
    expect(m.columns[23].label).toBe('NOW');
    expect(m.columns[22].label).toBe('');
    expect(m.columns[21].label).toBe('10');
    expect(m.columns[21].aria).toBe('Open the 10:00 New York close');
    expect(m.columns[21].closeS).toBe(1_790_949_600);
    expect(model({ grain: '1h' }).columns[22].label).toBe('10');
  });

  it.each([
    { grain: '1h', nowS: NOW_S, groups: [{ label: 'THU 1 OCT', span: 7 }, { label: 'FRI 2 OCT', span: 17 }] },
    {
      grain: '4h',
      nowS: NOW_S,
      groups: [
        { label: 'MON', span: 1 },
        { label: 'TUE 29 SEP', span: 6 },
        { label: 'WED 30 SEP', span: 6 },
        { label: 'THU 1 OCT', span: 6 },
        { label: 'FRI 2 OCT', span: 5 },
      ],
    },
    { grain: '30m', nowS: NOW_S, groups: [{ label: 'FRI 2 OCT', span: 24 }] },
    {
      grain: '1h',
      nowS: 1_790_903_820,
      groups: [{ label: 'THU 1 OCT', span: 21 }, { label: 'FRI 2', span: 3 }],
    },
  ] as const)(
    'the day header is the trading day, shortened when it is narrow ($grain at $nowS)',
    ({ grain, nowS, groups }) => {
      expect(model({ grain, nowS }).dayGroups).toEqual(groups);
    },
  );

  it.each([
    { grain: '1h', truncated: false, line: '24 columns · from THU 1 OCT 11:00 NY' },
    { grain: '30m', truncated: false, line: '24 columns · from THU 1 OCT 23:30 NY' },
    {
      grain: '1h',
      truncated: true,
      line: '24 columns · from THU 1 OCT 11:00 NY · older columns not loaded',
    },
  ] as const)('the span line starts at the first column ($grain)', ({ grain, truncated, line }) => {
    expect(model({ grain, truncated }).spanLine).toBe(line);
  });

  it('the rule line names the grain', () => {
    expect(model({ grain: '4h' }).rule).toBe(
      'One column per 4h candle close on the New York clock; the last column is now. ' +
        'Each cell is the read in force at that close. ' +
        'A read that held across several closes is drawn as one wide cell.',
    );
  });

  it('the NOW column reads up to now and not past the validity window', () => {
    expect(cycleInForce(cyclesOf(C0900), { closeS: 1_790_953_200, isNow: true }, NOW_S)).toBeNull();
    const late = cyclesOf(cycleRows('c-late', 1_790_954_100));
    expect(cycleInForce(late, { closeS: 1_790_953_200, isNow: true }, NOW_S)?.cycleId).toBe('c-late');
  });

  it('a selection that is not a column moves to the newest column before it', () => {
    const columns = model({ grain: '1h' }).columns.map((c) => c.closeS);
    expect(resolveSelection(columns, 1_790_951_400)).toBe(1_790_949_600);
    expect(resolveSelection(columns, 1_790_953_200)).toBeNull();
    expect(resolveSelection(columns, 1_790_800_000)).toBe(1_790_866_800);
    expect(resolveSelection(columns, null)).toBeNull();
  });
});