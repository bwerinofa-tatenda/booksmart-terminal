import { describe, expect, it } from 'vitest';
import {
  BIAS_QUERY_FAILED,
  CADENCE_NOT_CHANGED,
  DASH,
  LOADING_ANSWER,
  LOADING_CYCLES,
  LOADING_CYCLES_NOTE,
  marketSuffix,
  NO_CELLS,
  NO_CYCLES_YET,
  NO_FUSED_PANEL,
  NO_READING,
  NO_RUN_IN_FORCE,
  noAnswerYet,
  noStoredAnswer,
  noValidAnswer,
  noValidAnswerOnDemand,
  OLDER_NOT_LOADED_SUFFIX,
  REQUEST_FAILED_SUFFIX,
  runDidNotFinish,
  SPECIALIST_QUERY_FAILED,
  RUN_ON_DEMAND_DID_NOT_FINISH,
  staleSuffix,
  frameLabel,
} from './wording';

describe('the words of the table', () => {
  it('W1 no run is stored yet for the frame', () => {
    expect(noAnswerYet('30m')).toBe('No 30m answer yet.');
    expect(noAnswerYet('4h')).toBe('No 4H answer yet.');
    expect(frameLabel('4h')).toBe('4H');
    expect(frameLabel('30m')).toBe('30m');
  });

  it('W2 the as-of line names the close that has no answer', () => {
    expect(staleSuffix('11:00')).toBe(' · no answer yet for the 11:00 close');
  });

  it('W3 a scheduled run ended with no valid answer', () => {
    expect(noValidAnswer('10:30', '10:32')).toBe(
      'No valid answer for the 10:30 NY close. The facts below are as of 10:32 NY.',
    );
  });

  it('W4 a run on demand ended with no valid answer', () => {
    expect(noValidAnswerOnDemand('11:05')).toBe('No valid answer on demand. The facts below are as of 11:05 NY.');
  });

  it('W6 a scheduled run did not finish', () => {
    expect(runDidNotFinish('10:30')).toBe(
      'The run for the 10:30 NY close did not finish. There is no answer for this close.',
    );
  });

  it('W7 a run on demand did not finish', () => {
    expect(RUN_ON_DEMAND_DID_NOT_FINISH).toBe(
      'The run on demand did not finish. There is no answer from it.',
    );
  });

  it('W8 the market is not open', () => {
    expect(marketSuffix('closed')).toBe(' · market closed');
    expect(marketSuffix('break')).toBe(' · scheduled break');
    expect(marketSuffix('open')).toBe('');
    expect(marketSuffix(null)).toBe('');
  });

  it('W9 no specialist run is in force at the selected close', () => {
    expect(NO_RUN_IN_FORCE).toBe('no specialist run in force');
    expect(NO_READING).toBe('no reading');
    expect(NO_FUSED_PANEL).toBe('no fused panel for this cycle');
    expect(DASH).toBe('—');
  });

  it('W10 the run in force has no cells stored', () => {
    expect(NO_CELLS).toBe('No timeframe cells for this run.');
  });

  it('W11 the request did not go through', () => {
    expect(REQUEST_FAILED_SUFFIX).toBe(' · the request did not go through');
  });

  it('W12 a past close has no stored run for the frame', () => {
    expect(noStoredAnswer('06:00')).toBe('No stored answer for the 06:00 NY close.');
  });

  it('W13 the cadence was not saved', () => {
    expect(CADENCE_NOT_CHANGED).toBe('Specialist cadence not changed.');
  });

  it('W14 loading', () => {
    expect(LOADING_ANSWER).toBe('loading the last answer…');
    expect(LOADING_CYCLES).toBe('loading specialist cycles…');
    expect(LOADING_CYCLES_NOTE).toBe('hydrating the newest panels');
  });

  it('W15 a load failed', () => {
    expect(BIAS_QUERY_FAILED).toBe('bias query failed');
    expect(SPECIALIST_QUERY_FAILED).toBe('specialist query failed');
  });

  it('W16 the window load was cut at its page limit', () => {
    expect(OLDER_NOT_LOADED_SUFFIX).toBe(' · older columns not loaded');
  });

  it('W17 no specialist run is stored at all', () => {
    expect(NO_CYCLES_YET).toBe('no specialist cycles yet');
  });
});
