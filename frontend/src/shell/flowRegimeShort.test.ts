import { describe, expect, it } from 'vitest';
import { flowRegimeShort } from './flowRegimeShort';

describe('flowRegimeShort', () => {
  it('maps trending/drift to short label + directional arrow', () => {
    expect(flowRegimeShort('TRENDING_LONG')).toEqual({ label: 'TREND', arrow: '↑', arrowClass: 'up' });
    expect(flowRegimeShort('TRENDING_SHORT')).toEqual({ label: 'TREND', arrow: '↓', arrowClass: 'dn' });
    expect(flowRegimeShort('DRIFT_LONG')).toEqual({ label: 'DRIFT', arrow: '↑', arrowClass: 'up' });
    expect(flowRegimeShort('DRIFT_SHORT')).toEqual({ label: 'DRIFT', arrow: '↓', arrowClass: 'dn' });
  });

  it('maps the arrow-less regimes', () => {
    expect(flowRegimeShort('ABSORBING').label).toBe('ABSORB');
    expect(flowRegimeShort('CHOPPY').label).toBe('CHOP');
    expect(flowRegimeShort('NEUTRAL').label).toBe('NEUT');
    expect(flowRegimeShort('WARMING_UP').label).toBe('WARM');
    expect(flowRegimeShort('ABSORBING').arrow).toBe('');
  });

  it('renders — for unknown / null', () => {
    expect(flowRegimeShort(null).label).toBe('—');
    expect(flowRegimeShort(undefined).label).toBe('—');
    expect(flowRegimeShort('WHATEVER').label).toBe('—');
  });
});
