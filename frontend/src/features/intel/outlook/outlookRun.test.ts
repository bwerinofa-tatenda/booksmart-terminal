import { describe, expect, it } from 'vitest';
import { fullRun, leanRun, onDemandRun } from '../testFixtures';
import { isOutlookFrame, normalizeLeanRun, normalizeRun } from './outlookRun';

const CLOSE_S = 1_790_949_600;

describe('a stored bias run', () => {
  it('a lean row becomes a run with its times in epoch seconds', () => {
    expect(normalizeLeanRun(leanRun(7, '30m', CLOSE_S))).toEqual({
      id: 7,
      generatedAt: 1_790_949_770,
      asOf: 1_790_949_751,
      frame: '30m',
      closeAt: 1_790_949_600,
      trigger: 'scheduled',
      status: 'answered',
      permission: 'LONG',
      confidence: 'MEDIUM',
      model: 'm-1',
    });
  });

  it('a time already in epoch seconds is kept', () => {
    const run = normalizeLeanRun(leanRun(7, '30m', CLOSE_S, { generated_at: 1_790_949_770 }));
    expect(run?.generatedAt).toBe(1_790_949_770);
  });

  it('a run on demand has no close', () => {
    const run = normalizeLeanRun(onDemandRun(8, '4h', 1_790_953_500));
    expect(run?.closeAt).toBeNull();
    expect(run?.asOf).toBe(1_790_953_500);
    expect(run?.trigger).toBe('on_demand');
  });

  it('a session run and a day run are kept', () => {
    expect(normalizeLeanRun(leanRun(7, 'session', CLOSE_S))?.frame).toBe('session');
    expect(normalizeLeanRun(onDemandRun(8, 'day', 1_790_953_500))?.frame).toBe('day');
  });

  it.each(['30m', '4h', 'session', 'day'])('%s is a frame a run can be in flight on', (frame) => {
    expect(isOutlookFrame(frame)).toBe(true);
  });

  it.each(['1h', null, 4])('%s is not a frame', (frame) => {
    expect(isOutlookFrame(frame)).toBe(false);
  });

  it.each([
    { label: 'not an object', row: 'x' as unknown },
    { label: 'an id that is not an integer', row: leanRun(7, '30m', CLOSE_S, { id: 'a' }) },
    { label: 'a frame outside the two', row: leanRun(7, '1h', CLOSE_S) },
    { label: 'a status outside the four', row: leanRun(7, '30m', CLOSE_S, { status: 'odd' }) },
    { label: 'a trigger outside the two', row: leanRun(7, '30m', CLOSE_S, { trigger: 'odd' }) },
    { label: 'an as_of that is not a time', row: leanRun(7, '30m', CLOSE_S, { as_of: 'not a time' }) },
    { label: 'a null generated_at', row: leanRun(7, '30m', CLOSE_S, { generated_at: null }) },
    { label: 'a scheduled row with no close', row: leanRun(7, '30m', CLOSE_S, { close_at: null }) },
  ])('a row the page cannot place is dropped ($label)', ({ row }) => {
    expect(normalizeLeanRun(row)).toBeNull();
  });

  it('a run with no answer carries no permission', () => {
    const run = normalizeLeanRun(leanRun(9, '30m', CLOSE_S, { status: 'no_answer' }));
    expect(run?.permission).toBeNull();
    expect(run?.confidence).toBeNull();
  });

  it('an answered run with an unknown permission is dropped', () => {
    expect(normalizeLeanRun(leanRun(9, '30m', CLOSE_S, { status: 'answered', permission: 'UP' }))).toBeNull();
  });
});

describe('a full stored run', () => {
  it('a full row carries the answer, the facts and the contract', () => {
    const run = normalizeRun(fullRun(7, '30m', CLOSE_S));
    expect(run?.contract).toBe('GCZ6');
    expect(run?.error).toBeNull();
    expect(run?.answer?.summary).toBe('Buyers hold the 30m.');
    expect(run?.answer?.reasons).toEqual([
      { stance: 'FOR', text: 'r1', facts: ['C1', 'F2'] },
      { stance: 'AGAINST', text: 'r2', facts: ['B1'] },
    ]);
    expect(run?.answer?.wouldChange).toEqual([{ text: 'w1', facts: ['C1'] }]);
    expect(run?.facts?.head).toBe(
      'FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time',
    );
    expect(run?.facts?.facts).toEqual([
      { id: 'C1', lean: 'UP', text: 'f1' },
      { id: 'F2', lean: 'NONE', text: 'f2' },
      { id: 'B1', lean: 'DOWN', text: 'f3' },
    ]);
  });

  it('a malformed answer or fact sheet reads as null and the run is kept', () => {
    const run = normalizeRun(fullRun(7, '30m', CLOSE_S, { answer: 'x', facts: [] }));
    expect(run).not.toBeNull();
    expect(run?.answer).toBeNull();
    expect(run?.facts).toBeNull();
  });

  it('a reason with an unknown stance and a fact with no id are dropped', () => {
    const run = normalizeRun(
      fullRun(7, '30m', CLOSE_S, {
        answer: {
          permission: 'LONG',
          confidence: 'MEDIUM',
          summary: 'Buyers hold the 30m.',
          reasons: [
            { stance: 'FOR', text: 'r1', facts: ['C1', 'F2'] },
            { stance: 'AGAINST', text: 'r2', facts: ['B1'] },
            { stance: 'MAYBE', text: 'r3', facts: [] },
          ],
          would_change: [{ text: 'w1', facts: ['C1'] }],
        },
        facts: {
          head: 'FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time',
          facts: [
            { id: 'C1', lean: 'UP', text: 'f1' },
            { id: 'F2', lean: 'NONE', text: 'f2' },
            { id: 'B1', lean: 'DOWN', text: 'f3' },
            { lean: 'UP', text: 'f4' },
          ],
        },
      }),
    );
    expect(run?.answer?.reasons).toHaveLength(2);
    expect(run?.facts?.facts).toHaveLength(3);
  });

  it('the error sentence of a run that could not start is kept', () => {
    const run = normalizeRun(
      fullRun(7, '30m', CLOSE_S, { status: 'unavailable', answer: null, error: 'The market is closed.' }),
    );
    expect(run?.error).toBe('The market is closed.');
    expect(run?.answer).toBeNull();
  });
});
