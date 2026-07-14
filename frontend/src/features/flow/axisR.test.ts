import { describe, expect, it } from 'vitest';
import type { DeltaTimeframeRow } from '../../types/events';
import { AXIS_R_FLOORS, axisRLong, axisRShort, axisRVerdict } from './axisR';

function row(o: Partial<DeltaTimeframeRow>): DeltaTimeframeRow {
  return {
    delta: 0,
    buy_volume: 0,
    sell_volume: 0,
    imbalance: 0,
    delta_rate: 0,
    trade_count: 0,
    returns_points: null,
    returns_pct: null,
    window_fill_pct: 1,
    window_seconds: 300,
    ...o,
  };
}

describe('axisRVerdict (D15)', () => {
  it('skips when the window is under-filled (<0.5)', () => {
    expect(axisRVerdict('30m', row({ delta: 5000, returns_points: 10, window_fill_pct: 0.49 }))).toEqual({
      kind: 'skip',
    });
  });

  it('is low-signal when |delta| < the tf floor', () => {
    // 30m floor is 300; delta 100 is below it even with a strong return.
    expect(axisRVerdict('30m', row({ delta: 100, returns_points: 10 }))).toEqual({ kind: 'low' });
  });

  it('is low-signal when |returns_points| < 2.0', () => {
    expect(axisRVerdict('30m', row({ delta: 5000, returns_points: 1.9 }))).toEqual({ kind: 'low' });
  });

  it('is low-signal (never coerced to 0) when returns_points is null', () => {
    expect(axisRVerdict('30m', row({ delta: 5000, returns_points: null }))).toEqual({ kind: 'low' });
  });

  it('is REWARDED when delta and returns share a sign above the floors', () => {
    expect(axisRVerdict('30m', row({ delta: 500, returns_points: 4 }))).toEqual({ kind: 'rewarded' });
    expect(axisRVerdict('30m', row({ delta: -500, returns_points: -4 }))).toEqual({ kind: 'rewarded' });
  });

  it('is UNREW (BUY) when a positive delta was not rewarded', () => {
    expect(axisRVerdict('30m', row({ delta: 500, returns_points: -4 }))).toEqual({
      kind: 'unrewarded',
      side: 'BUY',
    });
  });

  it('is UNREW (SELL) when a negative delta was not rewarded', () => {
    expect(axisRVerdict('30m', row({ delta: -500, returns_points: 4 }))).toEqual({
      kind: 'unrewarded',
      side: 'SELL',
    });
  });

  it('uses the pinned per-tf floors', () => {
    expect(AXIS_R_FLOORS).toEqual({
      '5m': 150,
      '10m': 200,
      '15m': 250,
      '30m': 300,
      '1h': 400,
      '4h': 800,
      '8h': 800,
    });
    // A delta of 700 clears 4h's 800 floor? No — it is below, so low-signal.
    expect(axisRVerdict('4h', row({ delta: 700, returns_points: 5 }))).toEqual({ kind: 'low' });
    // 5m's floor is only 150, so the same-magnitude delta is evaluated.
    expect(axisRVerdict('5m', row({ delta: 700, returns_points: 5 }))).toEqual({ kind: 'rewarded' });
  });
});

describe('axisR render forms', () => {
  it('long form matches the mockup cells', () => {
    expect(axisRLong({ kind: 'skip' })).toEqual({ text: '—', cls: 'low' });
    expect(axisRLong({ kind: 'low' })).toEqual({ text: '·', cls: 'low' });
    expect(axisRLong({ kind: 'rewarded' })).toEqual({ text: '✓ REWARDED', cls: 'up vd' });
    expect(axisRLong({ kind: 'unrewarded', side: 'SELL' })).toEqual({
      text: '✗ UNREW (SELL)',
      cls: 'dn vd',
    });
  });

  it('short form for the strip chip', () => {
    expect(axisRShort({ kind: 'skip' }).text).toBe('—');
    expect(axisRShort({ kind: 'low' }).text).toBe('·');
    expect(axisRShort({ kind: 'rewarded' })).toEqual({ text: '✓R', cls: 'up' });
    expect(axisRShort({ kind: 'unrewarded', side: 'BUY' })).toEqual({ text: '✗U', cls: 'dn' });
  });
});
