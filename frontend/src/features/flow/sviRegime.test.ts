import { describe, expect, it } from 'vitest';
import { sviRegimeRender } from './sviRegime';

describe('sviRegimeRender (LOCKED map)', () => {
  it('maps TRENDING/DRIFT long/short to bull/bear + arrows', () => {
    expect(sviRegimeRender('TRENDING_LONG')).toEqual({
      word: 'TRENDING',
      arrow: '↑',
      arrowClass: 'up',
      variant: 'bull',
    });
    expect(sviRegimeRender('TRENDING_SHORT')).toEqual({
      word: 'TRENDING',
      arrow: '↓',
      arrowClass: 'dn',
      variant: 'bear',
    });
    expect(sviRegimeRender('DRIFT_LONG')).toMatchObject({ word: 'DRIFT', arrow: '↑', variant: 'bull' });
    expect(sviRegimeRender('DRIFT_SHORT')).toMatchObject({ word: 'DRIFT', arrow: '↓', variant: 'bear' });
  });

  it('maps ABSORBING → warn, CHOPPY/NEUTRAL → neut, WARMING_UP → muted', () => {
    expect(sviRegimeRender('ABSORBING').variant).toBe('warn');
    expect(sviRegimeRender('CHOPPY').variant).toBe('neut');
    expect(sviRegimeRender('NEUTRAL').variant).toBe('neut');
    expect(sviRegimeRender('WARMING_UP').variant).toBe('muted');
  });

  it('renders unknown / null as an em-dash muted badge', () => {
    expect(sviRegimeRender(null)).toEqual({ word: '—', arrow: '', arrowClass: '', variant: 'muted' });
    expect(sviRegimeRender('SOMETHING_NEW').word).toBe('—');
  });
});
