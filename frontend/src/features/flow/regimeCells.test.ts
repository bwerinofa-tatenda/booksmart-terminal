import { describe, expect, it } from 'vitest';
import type { RegimeRow, RegimeTimeframes } from '../../types/events';
import {
  NULL_CELL,
  priceCell,
  priceRegimeSign,
  shortestNonNullRung,
  volCell,
} from './regimeCells';

function rrow(o: Partial<RegimeRow>): RegimeRow {
  return { price_regime: null, vol_regime: null, returns_points: null, range_points: null, ...o };
}

describe('regime cell classification', () => {
  it('maps price regimes to the mockup classes + glyphs', () => {
    expect(priceCell('TRENDING_UP')).toEqual({ cls: 'rgp-tu', glyph: '▲', label: 'TRENDING_UP' });
    expect(priceCell('DRIFT_UP')).toEqual({ cls: 'rgp-du', glyph: '▲', label: 'DRIFT_UP' });
    expect(priceCell('BALANCED')).toEqual({ cls: 'rgp-bal', glyph: '—', label: 'BALANCED' });
    expect(priceCell('DRIFT_DOWN')).toEqual({ cls: 'rgp-dd', glyph: '▼', label: 'DRIFT_DOWN' });
    expect(priceCell('TRENDING_DOWN')).toEqual({ cls: 'rgp-td', glyph: '▼', label: 'TRENDING_DOWN' });
  });

  it('maps vol regimes; EXPANDED uses the bear class (no --critical token)', () => {
    expect(volCell('QUIET')).toEqual({ cls: 'rgv-q', glyph: '○', label: 'QUIET' });
    expect(volCell('ELEVATED')).toEqual({ cls: 'rgv-e', glyph: '●', label: 'ELEVATED' });
    expect(volCell('EXPANDED')).toEqual({ cls: 'rgv-x', glyph: '◆', label: 'EXPANDED' });
  });

  it('renders null / unknown as the `·` placeholder, never coerced', () => {
    expect(priceCell(null)).toBe(NULL_CELL);
    expect(volCell(null)).toBe(NULL_CELL);
    expect(priceCell('WHAT')).toBe(NULL_CELL);
    expect(NULL_CELL.label).toBe('·');
  });

  it('priceRegimeSign gives the inline up/dn color for the strip word', () => {
    expect(priceRegimeSign('TRENDING_UP')).toBe('up');
    expect(priceRegimeSign('DRIFT_UP')).toBe('up');
    expect(priceRegimeSign('TRENDING_DOWN')).toBe('dn');
    expect(priceRegimeSign('DRIFT_DOWN')).toBe('dn');
    expect(priceRegimeSign('BALANCED')).toBe('');
    expect(priceRegimeSign(null)).toBe('');
  });
});

describe('shortestNonNullRung', () => {
  it('returns the first 5m→24h rung whose price is non-null', () => {
    const tfs: RegimeTimeframes = {
      '5m': rrow({ price_regime: null, vol_regime: null }),
      '10m': rrow({ price_regime: 'DRIFT_UP', vol_regime: 'ELEVATED' }),
      '15m': rrow({ price_regime: 'TRENDING_UP', vol_regime: 'QUIET' }),
    };
    expect(shortestNonNullRung(tfs)).toEqual({ tf: '10m', price: 'DRIFT_UP', vol: 'ELEVATED' });
  });

  it('returns null when every rung is unfilled or absent', () => {
    expect(shortestNonNullRung(null)).toBeNull();
    expect(shortestNonNullRung({})).toBeNull();
    expect(shortestNonNullRung({ '5m': rrow({ price_regime: null }) })).toBeNull();
  });
});
