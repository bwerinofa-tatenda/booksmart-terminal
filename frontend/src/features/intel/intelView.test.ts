import { describe, expect, it } from 'vitest';
import {
  biasView,
  candleVote,
  cycleInForce,
  deltaCount,
  engineName,
  fusionLine,
  gridModel,
  h12Sentence,
  resolveSelection,
  stripModel,
} from './intelView';
import type { OutlookRunLean } from './outlook/outlookRun';
import { normalizeLeanRun } from './outlook/outlookRun';
import type {
  CandleCell,
  CandleCells,
  DeltaCell,
  DeltaCells,
  FusionPanel,
  SpecialistCycle,
} from './specialists/specialistCycle';
import {
  C0900,
  C1000,
  C1030,
  C1100,
  cycleRows,
  cyclesOf,
  findingRow,
  fusionRow,
  leanRun,
  LONDON_OPEN,
  NOW_S,
  NY_CAL,
  NY_OPEN,
  onDemandRun,
  SYDNEY_OPEN,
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

/** A scheduled 30m run for `closeS`, its id the close's own value so two never collide. */
function r(closeS: number, over: Record<string, unknown> = {}): OutlookRunLean {
  return stored(leanRun(closeS, '30m', closeS, over));
}

/** A scheduled run of the 4h frame for `closeS`. */
function r4h(closeS: number, over: Record<string, unknown> = {}): OutlookRunLean {
  return stored(leanRun(closeS, '4h', closeS, over));
}

function panel(cycle: SpecialistCycle): FusionPanel {
  if (cycle.fusion === null) throw new Error('the fixture cycle carries no fusion panel');
  return cycle.fusion;
}

function deltaCellsOf(entries: Partial<DeltaCell>[]): DeltaCells {
  return {
    timeframes: entries.map((entry, i) => ({
      tf: `${i + 1}m`,
      delta: null,
      points: null,
      verdict: null,
      belowFloor: false,
      ...entry,
    })),
    sessionDelta: null,
    sessionPoints: null,
  };
}

function candleCellsOf(entries: Partial<CandleCell>[]): CandleCells {
  return {
    timeframes: entries.map((entry, i) => ({
      tf: `${i + 1}m`,
      state: null,
      flow: null,
      lean: null,
      ...entry,
    })),
  };
}

const c1000 = cyclesOf(C1000)[0];
const c1030 = cyclesOf(C1030)[0];

type BiasInput = Parameters<typeof biasView>[0];

/** The BIAS card at `NOW_S`, live on the 30m frame, with nothing stored. */
function bias(over: Partial<BiasInput> = {}) {
  return biasView({
    cal: NY_CAL,
    nowS: NOW_S,
    frame: '30m',
    runs: [],
    selectedCloseS: null,
    generating: null,
    generatingSinceMs: null,
    busyFrame: null,
    requestFailed: false,
    phase: 'open',
    ...over,
  });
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

  it('the span line starts at the first column', () => {
    expect(model({ grain: '1h' }).spanLine).toBe('24 columns · from THU 1 OCT 11:00 NY');
    expect(model({ grain: '30m' }).spanLine).toBe('24 columns · from THU 1 OCT 23:30 NY');
    expect(model({ grain: '1h', truncated: true }).spanLine).toBe(
      '24 columns · from THU 1 OCT 11:00 NY · older columns not loaded',
    );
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

describe('the strip and the specialists cards', () => {
  it('the strip shows the run in force on both clocks', () => {
    expect(stripModel({ cycle: c1000, closeS: 1_790_949_600, live: false })).toEqual({
      cycT: '10:00 NY',
      cycS: '14:00Z · hourly run',
      viewing: 'VIEWING FRI 2 · 10:00 NY CLOSE',
    });
  });

  it('a run still in force at a later close says so', () => {
    expect(stripModel({ cycle: c1000, closeS: 1_790_951_400, live: false }).cycS).toBe(
      '14:00Z · hourly run · in force at 10:30',
    );
  });

  it('a half-hour run is named as one', () => {
    const strip = stripModel({ cycle: c1030, closeS: 1_790_951_400, live: false });
    expect(strip.cycT).toBe('10:30 NY');
    expect(strip.cycS).toBe('14:30Z · half-hour run');
  });

  it('the word follows the stored mode, not the minute', () => {
    const hourly = cyclesOf(cycleRows('c-x', 1_790_951_405))[0];
    expect(stripModel({ cycle: hourly, closeS: 1_790_951_400, live: false }).cycS).toBe(
      '14:30Z · hourly run',
    );
  });

  it('an unknown mode shows the time alone', () => {
    const shadow = cyclesOf(cycleRows('c-y', 1_790_949_605, { mode: 'shadow_compare' }))[0];
    expect(stripModel({ cycle: shadow, closeS: 1_790_949_600, live: false }).cycS).toBe('14:00Z');
  });

  it('no run in force', () => {
    expect(stripModel({ cycle: null, closeS: 1_790_953_200, live: true })).toEqual({
      cycT: '—',
      cycS: 'no specialist run in force',
      viewing: null,
    });
  });

  it('the viewing chip names the calendar day of the close', () => {
    expect(stripModel({ cycle: null, closeS: 1_790_911_800, live: false }).viewing).toBe(
      'VIEWING THU 1 · 23:30 NY CLOSE',
    );
  });

  it('the fusion line reads the stored fields', () => {
    expect(fusionLine(panel(c1000))).toEqual({
      long: '3',
      short: '1',
      dominant: 'L',
      dimensions: '3 / 5',
      flow: 'COHERENT',
    });
  });

  it('a score keeps one decimal only when it is not whole', () => {
    expect(fusionLine({ ...panel(c1000), longAlignmentScore: 2.5 }).long).toBe('2.5');
    expect(fusionLine({ ...panel(c1000), longAlignmentScore: 3 }).long).toBe('3');
  });

  it('a tie, none and a missing side read as no side, and a missing field draws a dash', () => {
    expect(fusionLine({ ...panel(c1000), dominantSide: 'TIE' }).dominant).toBe('·');
    expect(fusionLine({ ...panel(c1000), dominantSide: 'NONE' }).dominant).toBe('·');
    expect(fusionLine({ ...panel(c1000), dominantSide: null }).dominant).toBe('·');
    expect(fusionLine({ ...panel(c1000), longAlignmentScore: null }).long).toBe('—');
    expect(fusionLine({ ...panel(c1000), flowVote: null }).flow).toBe('—');
    expect(fusionLine({ ...panel(c1000), dimensionsAligned: null }).dimensions).toBe('— / 5');
  });

  it('the counted line leaves out flat cells, cells under the floor and cells with no verdict', () => {
    expect(
      deltaCount(
        deltaCellsOf([
          { verdict: 'REWARDED' },
          { verdict: 'FLAT' },
          { verdict: 'UNREWARDED', belowFloor: true },
          {},
          { verdict: 'DIVERGENT' },
        ]),
      ),
    ).toBe('counted 2 of 5 timeframes');
  });

  it.each([
    { state: 'BUYERS_IN_CONTROL', sentence: 'H12 reads the 15m candle: BUYERS_IN_CONTROL refuses a SHORT. A LONG passes.' },
    { state: 'SELLERS_IN_CONTROL', sentence: 'H12 reads the 15m candle: SELLERS_IN_CONTROL refuses a LONG. A SHORT passes.' },
    { state: 'SELLERS_LEAN', sentence: 'H12 reads the 15m candle: SELLERS_LEAN refuses nothing. Both sides pass.' },
  ])('the H12 sentence follows the 15m state ($state)', ({ state, sentence }) => {
    expect(h12Sentence(candleCellsOf([{ tf: '15m', state }]))).toBe(sentence);
  });

  it('no 15m cell, no H12 sentence', () => {
    expect(h12Sentence(candleCellsOf([{ tf: '30m', state: 'SELLERS_LEAN' }]))).toBeNull();
    expect(h12Sentence(candleCellsOf([{ tf: '15m', state: null }]))).toBeNull();
  });

  it.each([
    { lean: 'UP' as const, line: 'votes the 30m lean: ▲ up' },
    { lean: 'DOWN' as const, line: 'votes the 30m lean: ▼ down' },
    { lean: 'NONE' as const, line: 'votes the 30m lean: ○ none' },
  ])('the vote line reads the 30m lean ($lean)', ({ lean, line }) => {
    expect(candleVote(candleCellsOf([{ tf: '30m', lean }]))).toBe(line);
  });

  it('no 30m cell, no vote line', () => {
    expect(candleVote(candleCellsOf([{ tf: '15m', lean: 'UP' }]))).toBeNull();
    expect(candleVote(candleCellsOf([{ tf: '30m', lean: null }]))).toBeNull();
  });
});

describe('the BIAS card', () => {
  it('live shows the newest run of the frame, whatever started it', () => {
    const v = bias({
      runs: [
        r(1_790_951_400),
        r(1_790_953_200),
        stored(onDemandRun(2, '30m', 1_790_953_500, { permission: 'SHORT' })),
      ],
    });
    expect(v.shown?.id).toBe(2);
    expect(v.status).toBe('as of 17:05 SAST · on demand');
  });

  it('a scheduled run names its close', () => {
    expect(bias({ runs: [r(1_790_953_200), r(1_790_951_400)] }).status).toBe(
      'as of 17:02 SAST · after the 17:00 close',
    );
  });

  it('a past close shows the scheduled run of that close, never a run on demand', () => {
    const v = bias({
      runs: [
        r(1_790_951_400),
        r(1_790_953_200),
        stored(onDemandRun(2, '30m', 1_790_953_500, { permission: 'SHORT' })),
      ],
      selectedCloseS: 1_790_951_400,
    });
    expect(v.shown?.closeAt).toBe(1_790_951_400);
    expect(v.status).toBe('as of 16:32 SAST · return to live to generate');
    expect(v.next).toBeNull();
    expect(v.canGenerate).toBe(false);
    expect(v.live).toBe(false);
  });

  it('a past close with no run', () => {
    const v = bias({ runs: [], selectedCloseS: 1_790_951_400 });
    expect(v.shown).toBeNull();
    expect(v.status).toBe('return to live to generate');
  });

  it('with no run to show, the card is told which words to draw', () => {
    expect(bias({ runs: [] }).empty).toBe('No 30m answer yet.');
    expect(bias({ runs: [], frame: '4h' }).empty).toBe('No 4H answer yet.');
    expect(bias({ runs: [], selectedCloseS: 1_790_951_400 }).empty).toBe(
      'No stored answer for the 16:30 SAST close.',
    );
    expect(bias({ runs: [], frame: '4h', selectedCloseS: 1_790_947_800 }).empty).toBe(
      'No stored answer for the 12:00 SAST close.',
    );
    expect(bias({ runs: [r(1_790_953_200), r(1_790_951_400)] }).empty).toBeNull();
  });

  it('the 4H frame at a past close reads its own latest close', () => {
    const v = bias({ frame: '4h', runs: [r4h(1_790_935_200)], selectedCloseS: 1_790_947_800 });
    expect(v.shown?.closeAt).toBe(1_790_935_200);
  });

  it('each frame button carries its own answer', () => {
    const v = bias({
      runs: [r(1_790_953_200, { permission: 'SHORT' }), r4h(1_790_949_600, { status: 'no_answer' })],
    });
    expect(v.glyphs).toEqual({ '30m': '▼', '4h': null, session: null, day: null });
  });

  it('at a past close each frame button carries the answer of that close', () => {
    const runs = [
      r(1_790_951_400),
      r(1_790_953_200, { permission: 'SHORT' }),
      r4h(1_790_949_600, { permission: 'NONE' }),
    ];
    const none = { session: null, day: null };
    expect(bias({ runs, selectedCloseS: 1_790_951_400 }).glyphs).toEqual({ '30m': '▲', '4h': '○', ...none });
    expect(bias({ runs, selectedCloseS: 1_790_947_800 }).glyphs).toEqual({ '30m': null, '4h': null, ...none });
  });

  it.each([
    { over: {}, line: 'next run 17:29 SAST, in 12 min' },
    { over: { frame: '4h' as const }, line: 'next run 20:02 SAST, in 2 h 45 min' },
    { over: { nowS: 1_790_975_820 }, line: 'next run 23:29 SAST, in 12 min' },
  ])('the next run is told in minutes, then in hours ($line)', ({ over, line }) => {
    expect(bias(over).next).toBe(line);
  });

  it('the 30m next run sits a minute before the half-hour bell, and late means that', () => {
    const runs = [r(1_790_951_400)];
    expect(bias({ runs, nowS: 1_790_955_390 }).status).toBe(
      'as of 16:32 SAST · after the 16:30 close · no answer yet for the 17:00 close',
    );
    expect(bias({ runs, nowS: 1_790_955_389 }).status).toBe(
      'as of 16:32 SAST · after the 16:30 close',
    );
    // The waited close moves off its own bell: the overdue one does too.
    expect(bias({ runs: [], nowS: 1_790_956_580 }).status).toBe(
      'no answer yet for the 17:00 close',
    );
    expect(bias({ runs: [], nowS: 1_790_957_190 }).status).toBe(
      'no answer yet for the 17:30 close',
    );
  });

  it('a run that did not finish still answers for its close', () => {
    expect(
      bias({ runs: [r(1_790_953_200, { status: 'failed' }), r(1_790_951_400)], nowS: 1_790_953_650 })
        .status,
    ).toBe('as of 17:02 SAST · after the 17:00 close');
  });

  it('with no run the line starts at its first part', () => {
    expect(bias({ runs: [], nowS: 1_790_953_650 }).status).toBe(
      'no answer yet for the 16:30 close',
    );
    expect(bias({ runs: [], nowS: 1_790_953_650, phase: 'closed' }).status).toBe(
      'no answer yet for the 16:30 close · market closed',
    );
  });

  it('a run on this frame counts its seconds', () => {
    const v = bias({ generating: '30m', generatingSinceMs: (NOW_S - 7) * 1000 });
    expect(v.status).toBe('Reading the tape and asking the model… 7s');
    expect(v.buttonText).toBe('GENERATING…');
    expect(v.canGenerate).toBe(false);
  });

  it('a run on the other frame is named', () => {
    const runs = [r(1_790_953_200), r(1_790_951_400)];
    const other = bias({ runs, generating: '4h' });
    expect(other.status).toBe(
      'as of 17:02 SAST · after the 17:00 close · a 4H run is in progress',
    );
    expect(other.buttonText).toBe('GENERATE NOW');
    expect(other.canGenerate).toBe(false);
    const busy = bias({ runs, busyFrame: '30m' });
    expect(busy.status?.endsWith(' · a 30m run is in progress')).toBe(true);
    expect(busy.canGenerate).toBe(false);
  });

  it('a request that did not go through says so', () => {
    const v = bias({ runs: [r(1_790_953_200), r(1_790_951_400)], requestFailed: true });
    expect(v.status).toBe(
      'as of 17:02 SAST · after the 17:00 close · the request did not go through',
    );
    expect(v.canGenerate).toBe(true);
  });

  it.each([
    { phase: 'closed' as const, suffix: ' · market closed', can: false },
    { phase: 'break' as const, suffix: ' · scheduled break', can: false },
    { phase: null, suffix: '', can: false },
    { phase: 'open' as const, suffix: '', can: true },
  ])('GENERATE NOW is off while the market is not open ($phase)', ({ phase, suffix, can }) => {
    const v = bias({ runs: [r(1_790_953_200), r(1_790_951_400)], phase });
    expect(v.status).toBe(`as of 17:02 SAST · after the 17:00 close${suffix}`);
    expect(v.canGenerate).toBe(can);
  });
});

describe('the BIAS card on the session frame', () => {
  const session = (over: Partial<BiasInput> = {}) => bias({ frame: 'session', ...over });
  const atOpen = (openS: number, over: Record<string, unknown> = {}) => run('session', openS, over);

  it('a scheduled run is told by the open it ran at, and names its session', () => {
    const v = session({ runs: [atOpen(LONDON_OPEN), atOpen(NY_OPEN)] });
    expect(v.shown?.closeAt).toBe(NY_OPEN);
    expect(v.status).toBe('as of 15:02 SAST · at the New York open');
    expect(v.title).toBe('New York session');
    expect(v.since).toBe('Run at the New York open');
  });

  it('a run on demand is named by the session it was asked in', () => {
    const v = session({
      nowS: NY_OPEN - 300,
      runs: [atOpen(LONDON_OPEN), stored(onDemandRun(2, 'session', NY_OPEN - 600))],
    });
    expect(v.shown?.id).toBe(2);
    expect(v.status).toBe('as of 14:50 SAST · on demand');
    expect(v.title).toBe('London session');
    expect(v.since).toBeNull();
  });

  it('with no run the card names the session open now', () => {
    const v = session();
    expect(v.title).toBe('New York session');
    expect(v.empty).toBe('No session answer yet.');
    expect(session({ nowS: LONDON_OPEN + 60 }).title).toBe('London session');
  });

  it('an open with no run after 450 seconds says so', () => {
    const runs = [atOpen(LONDON_OPEN)];
    const late = session({ runs, nowS: NY_OPEN + 450 });
    expect(late.status).toBe(
      'as of 09:02 SAST · at the London open · no answer yet for the New York open',
    );
    expect(late.title).toBe('London session');
    expect(session({ runs, nowS: NY_OPEN + 449 }).status).toBe('as of 09:02 SAST · at the London open');
  });

  it.each([
    { nowS: NOW_S, line: 'next run 00:02 SAST, in 54 h 45 min' },
    { nowS: LONDON_OPEN - 1_800, line: 'next run 09:02 SAST, in 32 min' },
  ])('the next run is the next session open ($line)', ({ nowS, line }) => {
    expect(session({ nowS }).next).toBe(line);
  });

  it('a past close shows the scheduled run of the session open then', () => {
    const runs = [
      atOpen(LONDON_OPEN),
      atOpen(NY_OPEN, { permission: 'SHORT' }),
      stored(onDemandRun(2, 'session', 1_790_950_000)),
    ];
    expect(session({ runs, selectedCloseS: 1_790_951_400 }).shown?.closeAt).toBe(NY_OPEN);
    const london = session({ runs, selectedCloseS: NY_OPEN - 3_600 });
    expect(london.shown?.closeAt).toBe(LONDON_OPEN);
    expect(london.title).toBe('London session');
    expect(london.since).toBe('Run at the London open');
    expect(london.next).toBeNull();
  });

  it('a past close with no session run names the open', () => {
    const v = session({ selectedCloseS: NY_OPEN - 3_600 });
    expect(v.empty).toBe('No stored answer for the London open.');
    expect(v.title).toBe('London session');
  });

  it('a session run in progress is named on another frame', () => {
    expect(bias({ busyFrame: 'session' }).status.endsWith('a session run is in progress')).toBe(true);
  });
});

describe('the BIAS card on the day frame', () => {
  const day = (over: Partial<BiasInput> = {}) => bias({ frame: 'day', ...over });
  const asked = (id: number, asOfS: number, over: Record<string, unknown> = {}) =>
    stored(onDemandRun(id, 'day', asOfS, over));

  it('live shows the newest run asked in this trading day', () => {
    const v = day({ runs: [asked(1, LONDON_OPEN + 600), asked(2, 1_790_953_500)] });
    expect(v.shown?.id).toBe(2);
    expect(v.status).toBe('as of 17:05 SAST · on demand');
    expect(v.title).toBe('Day');
  });

  it('a run asked in an earlier trading day is not this day\'s answer', () => {
    const v = day({ runs: [asked(1, SYDNEY_OPEN - 7_200)] });
    expect(v.shown).toBeNull();
    expect(v.empty).toBe('No day answer yet.');
    expect(v.glyphs.day).toBeNull();
  });

  it('the day frame has no next run and never calls a close late', () => {
    const v = day({ nowS: 1_790_953_650 });
    expect(v.next).toBeNull();
    expect(v.status).toBe('');
    expect(v.canGenerate).toBe(true);
  });

  it('a past close shows the newest day run asked by then in its trading day', () => {
    const runs = [asked(1, LONDON_OPEN + 600, { permission: 'SHORT' }), asked(2, 1_790_950_000)];
    expect(day({ runs, selectedCloseS: 1_790_951_400 }).shown?.id).toBe(2);
    const earlier = day({ runs, selectedCloseS: 1_790_947_800 });
    expect(earlier.shown?.id).toBe(1);
    expect(earlier.glyphs.day).toBe('▼');
    const before = day({ runs, selectedCloseS: LONDON_OPEN });
    expect(before.shown).toBeNull();
    expect(before.empty).toBe('No stored day answer for this trading day.');
  });

  it('each of the four buttons carries its own answer', () => {
    const v = bias({
      runs: [
        r(1_790_953_200),
        run('session', NY_OPEN, { permission: 'SHORT' }),
        asked(3, 1_790_953_500, { permission: 'NONE' }),
      ],
    });
    expect(v.glyphs).toEqual({ '30m': '▲', '4h': null, session: '▼', day: '○' });
  });
});

describe('the since line', () => {
  /** 10:05 New York, so the 10:00 close is the latest one and its run is the one shown. */
  const at = (over: Partial<BiasInput> = {}) => bias({ nowS: 1_790_949_900, ...over });

  it('a streak of two names its first run', () => {
    expect(at({ runs: [r(1_790_947_800), r(1_790_949_600)] }).since).toBe(
      'Longs only for 2 closes, since 15:32 SAST',
    );
  });

  it('a turn names the answer before it', () => {
    expect(
      at({
        runs: [
          r(1_790_944_200),
          r(1_790_946_000),
          r(1_790_947_800),
          r(1_790_949_600, { permission: 'SHORT' }),
        ],
      }).since,
    ).toBe('Turned from Longs only at 16:02 SAST, after 3 closes long');
  });

  it('a run with no answer neither extends nor breaks a streak', () => {
    expect(
      at({
        runs: [r(1_790_946_000), r(1_790_947_800, { status: 'no_answer' }), r(1_790_949_600)],
      }).since,
    ).toBe('Longs only for 2 closes, since 15:02 SAST');
  });

  it('a run on demand and the other frame do not count', () => {
    expect(
      at({
        runs: [
          r(1_790_947_800),
          r(1_790_949_600),
          stored(onDemandRun(8, '30m', 1_790_948_700, { permission: 'SHORT' })),
          r4h(1_790_949_600, { permission: 'SHORT' }),
        ],
      }).since,
    ).toBe('Longs only for 2 closes, since 15:32 SAST');
  });

  it('stand aside reads as aside', () => {
    expect(
      at({ runs: [r(1_790_947_800, { permission: 'NONE' }), r(1_790_949_600, { permission: 'NONE' })] })
        .since,
    ).toBe('Stand aside for 2 closes, since 15:32 SAST');
    expect(
      at({
        runs: [
          r(1_790_946_000, { permission: 'NONE' }),
          r(1_790_947_800, { permission: 'NONE' }),
          r(1_790_949_600),
        ],
      }).since,
    ).toBe('Turned from Stand aside at 16:02 SAST, after 2 closes aside');
  });

  it('a first run, and every past close, names the close', () => {
    expect(at({ runs: [r(1_790_949_600)] }).since).toBe('Run on the 16:00 SAST close');
    expect(
      at({
        runs: [
          r(1_790_944_200),
          r(1_790_946_000),
          r(1_790_947_800),
          r(1_790_949_600, { permission: 'SHORT' }),
        ],
        selectedCloseS: 1_790_947_800,
      }).since,
    ).toBe('Run on the 15:30 SAST close');
  });

  it('no since line under a run on demand or a run with no answer', () => {
    expect(at({ runs: [stored(onDemandRun(2, '30m', 1_790_949_800))] }).since).toBeNull();
    expect(at({ runs: [r(1_790_949_600, { status: 'no_answer' })] }).since).toBeNull();
  });
});

describe('engineName', () => {
  /** One cycle whose findings store the models given, on the three keys K49 names. */
  function withModels(...models: (string | null)[]): SpecialistCycle {
    const keys = ['svi', 'cumulative_delta', 'liquidity'];
    return cyclesOf({
      findings: models.map((model, i) => findingRow('c-m', 1_790_953_205, keys[i], { model })),
      fusion: fusionRow('c-m', 1_790_953_205),
    })[0];
  }

  it('one model across the panel is the name of the engine', () => {
    expect(
      engineName(withModels('mech-dimensions-v1', 'mech-dimensions-v1', 'mech-dimensions-v1')),
    ).toBe('mech-dimensions-v1');
  });

  it('a finding with no stored model is skipped', () => {
    expect(engineName(withModels('mech-dimensions-v1', null, 'mech-dimensions-v1'))).toBe(
      'mech-dimensions-v1',
    );
  });

  it('two models give no name', () => {
    expect(engineName(withModels('mech-dimensions-v1', 'm-2'))).toBeNull();
  });

  it('no stored model gives no name', () => {
    expect(engineName(cyclesOf(C1100)[0])).toBeNull();
  });

  it('no cycle gives no name', () => {
    expect(engineName(null)).toBeNull();
  });
});
