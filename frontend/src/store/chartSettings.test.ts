import { describe, expect, it } from 'vitest';
import { withChartDefaults, CHART_DEFAULTS } from './chartSettings';

describe('withChartDefaults — timeframe coercion (persist restore)', () => {
  it('restores a persisted 1M timeframe', () => {
    // A saved 1M (added before 5M) must round-trip through the persist coercion.
    expect(withChartDefaults({ timeframe: '1M' }).timeframe).toBe('1M');
  });

  it('restores every valid timeframe including 1M and 1D', () => {
    for (const tf of ['1M', '5M', '15M', '30M', '1H', '4H', '1D'] as const) {
      expect(withChartDefaults({ timeframe: tf }).timeframe).toBe(tf);
    }
  });

  it('falls back to the default for a bogus timeframe', () => {
    expect(withChartDefaults({ timeframe: 'HACK' as never }).timeframe).toBe(CHART_DEFAULTS.timeframe);
  });
});

describe('withChartDefaults — markerInfo (MH5)', () => {
  it('defaults ON, because a hover feature nobody finds is a feature nobody has', () => {
    expect(CHART_DEFAULTS.markerInfo).toBe(true);
    expect(withChartDefaults().markerInfo).toBe(true);
    expect(withChartDefaults({}).markerInfo).toBe(true);
  });

  it('keeps an explicit false, which is the whole point of the toggle', () => {
    expect(withChartDefaults({ markerInfo: false }).markerInfo).toBe(false);
  });

  it('coerces a malformed value to the default rather than passing it through', () => {
    // The allowlist is what stops a bogus server payload reaching the chart. A
    // boolean field needs its own coercion: `pick` allowlists STRING enums, so a
    // field left off this function is not defended by it, it is simply absent.
    for (const bad of ['yes', 1, null, {}]) {
      expect(withChartDefaults({ markerInfo: bad as never }).markerInfo).toBe(true);
    }
  });
});
