/**
 * The AXIS R render map.
 *
 * This file used to test a predicate. It does not any more, and that is the
 * point of the change: the verdict is computed once, in
 * `src/booksmart/indicators/delta/reward.py`, against the per-product floors
 * the backend resolves from `config/templates/*.yaml`, and arrives on the DELTA
 * payload as `axis_r`. A browser cannot know those floors. The copy that lived
 * here ran an uncalibrated product-blind table and disagreed with the signal
 * prompt on live data.
 *
 * So what is left to test is the map from verdict to glyph, and the one rule
 * that gives the column two dimensions: the WORD says what happened, the COLOUR
 * says whether the flow was big enough to trade.
 */

import { describe, expect, it } from 'vitest';
import type { AxisR } from '../../types/events';
import { axisRLong, axisRShort } from './axisR';

function ax(o: Partial<AxisR>): AxisR {
  return { verdict: 'REWARDED', side: 'BUY', below_floor: false, ...o };
}

describe('axisRLong — the table cell', () => {
  it('renders all three verdict words, each in its own colour', () => {
    expect(axisRLong(ax({ verdict: 'REWARDED', side: 'BUY' }))).toEqual({
      text: '✓ REWARDED',
      cls: 'up vd',
    });
    expect(axisRLong(ax({ verdict: 'UNREWARDED', side: 'BUY' }))).toEqual({
      text: '~ UNREWARDED (BUY)',
      cls: 'muted vd',
    });
    expect(axisRLong(ax({ verdict: 'DIVERGENT', side: 'SELL' }))).toEqual({
      text: '✗ DIVERGENT (SELL)',
      cls: 'dn vd',
    });
  });

  it('UNREWARDED is not DIVERGENT, and both are rendered', () => {
    // The old UI had two labels and its `✗ UNREW` was this backend's
    // DIVERGENT, so the real UNREWARDED — aggressors right, price has not paid
    // yet — could not be read off the screen at all.
    const unrew = axisRLong(ax({ verdict: 'UNREWARDED', side: 'SELL' }));
    const div = axisRLong(ax({ verdict: 'DIVERGENT', side: 'SELL' }));
    expect(unrew.text).not.toBe(div.text);
    expect(unrew.cls).not.toBe(div.cls);
  });

  it('below the delta floor the word stays and the colour goes', () => {
    // D-A3. The floor is the p95 of |net delta|, so it answers whether the
    // reading is big enough to trade, not whether it is true. Dropping the row
    // is what left the column blank on 44% of GC renders.
    expect(axisRLong(ax({ verdict: 'REWARDED', below_floor: true }))).toEqual({
      text: '✓ REWARDED',
      cls: 'low',
    });
    expect(axisRLong(ax({ verdict: 'DIVERGENT', side: 'SELL', below_floor: true }))).toEqual({
      text: '✗ DIVERGENT (SELL)',
      cls: 'low',
    });
  });

  it('separates the two dots the column used to overload', () => {
    // `·` is a window that nets exactly zero: real, readable, no side.
    // `—` is a row the axis cannot be evaluated on at all.
    expect(axisRLong(ax({ verdict: 'FLAT', side: null }))).toEqual({ text: '·', cls: 'low' });
    expect(axisRLong(null)).toEqual({ text: '—', cls: 'low' });
  });

  it('FLAT is dim whether or not the delta cleared the floor', () => {
    expect(axisRLong(ax({ verdict: 'FLAT', side: null, below_floor: false })).cls).toBe('low');
    expect(axisRLong(ax({ verdict: 'FLAT', side: null, below_floor: true })).cls).toBe('low');
  });
});

describe('axisRShort — the strip chip', () => {
  it('gives each verdict its own chip', () => {
    expect(axisRShort(ax({ verdict: 'REWARDED' }))).toEqual({ text: '✓R', cls: 'up vd' });
    expect(axisRShort(ax({ verdict: 'UNREWARDED' }))).toEqual({ text: '~U', cls: 'muted vd' });
    expect(axisRShort(ax({ verdict: 'DIVERGENT', side: 'SELL' }))).toEqual({
      text: '✗D',
      cls: 'dn vd',
    });
    expect(axisRShort(ax({ verdict: 'FLAT', side: null }))).toEqual({ text: '·', cls: 'low' });
    expect(axisRShort(null)).toEqual({ text: '—', cls: 'low' });
  });

  it('carries the same below-floor rule as the long form', () => {
    expect(axisRShort(ax({ verdict: 'REWARDED', below_floor: true })).cls).toBe('low');
  });

  it('never carries the side, which has no room on a chip', () => {
    expect(axisRShort(ax({ verdict: 'DIVERGENT', side: 'BUY' })).text).toBe(
      axisRShort(ax({ verdict: 'DIVERGENT', side: 'SELL' })).text,
    );
  });
});

describe('the two forms agree', () => {
  const cases: AxisR[] = [
    ax({ verdict: 'REWARDED' }),
    ax({ verdict: 'UNREWARDED' }),
    ax({ verdict: 'DIVERGENT', side: 'SELL' }),
    ax({ verdict: 'FLAT', side: null }),
    ax({ verdict: 'REWARDED', below_floor: true }),
  ];

  it('a chip and a cell for the same verdict never differ in colour', () => {
    for (const v of cases) {
      expect(axisRShort(v).cls).toBe(axisRLong(v).cls);
    }
    expect(axisRShort(null).cls).toBe(axisRLong(null).cls);
  });
});
