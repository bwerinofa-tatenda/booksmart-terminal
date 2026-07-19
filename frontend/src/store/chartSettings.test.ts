import { describe, expect, it } from 'vitest';
import { withChartDefaults, CHART_DEFAULTS } from './chartSettings';

describe('withChartDefaults — timeframe coercion (persist restore)', () => {
  it('restores a persisted 1M timeframe', () => {
    // A saved 1M (added before 5M) must round-trip through the persist coercion.
    expect(withChartDefaults({ timeframe: '1M' }).timeframe).toBe('1M');
  });

  it('restores every valid timeframe including 1M and 1D', () => {
    for (const tf of ['1M', '5M', '15M', '1H', '4H', '1D'] as const) {
      expect(withChartDefaults({ timeframe: tf }).timeframe).toBe(tf);
    }
  });

  it('falls back to the default for a bogus timeframe', () => {
    expect(withChartDefaults({ timeframe: 'HACK' as never }).timeframe).toBe(CHART_DEFAULTS.timeframe);
  });
});
