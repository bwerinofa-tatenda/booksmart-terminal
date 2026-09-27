import { describe, expect, it } from 'vitest';
import {
  DTE_BUCKETS,
  biasSplit,
  dirVariant,
  dteInBucket,
  fmtPremium,
  observedValues,
  parseUoaRow,
  prettyComponentLabel,
  splitComponents,
  uoaMatchesFilters,
  type UoaRow,
} from './optionsLogic';

describe('prettyComponentLabel', () => {
  it('uppercases, underscores→spaces, strips a trailing " SCORE"', () => {
    expect(prettyComponentLabel('wall_gravity')).toBe('WALL GRAVITY');
    expect(prettyComponentLabel('pc_trend')).toBe('PC TREND');
    expect(prettyComponentLabel('oi_shift_score')).toBe('OI SHIFT'); // trailing SCORE stripped
    expect(prettyComponentLabel('zero_gamma')).toBe('ZERO GAMMA');
  });
});

describe('dirVariant', () => {
  it('maps the engine direction set (incl. STRONG_*) to bull/bear/neut', () => {
    expect(dirVariant('STRONG_BULLISH')).toBe('bull');
    expect(dirVariant('BULLISH')).toBe('bull');
    expect(dirVariant('BEARISH')).toBe('bear');
    expect(dirVariant('STRONG_BEARISH')).toBe('bear');
    expect(dirVariant('NEUTRAL')).toBe('neut');
    expect(dirVariant(null)).toBe('neut');
  });
});

describe('splitComponents (dynamic, never hardcoded)', () => {
  it('one gauge per NUMERIC key (incl. the revived oi_shift_score), kv row for non-numeric, key order preserved', () => {
    const { gauges, rows } = splitComponents({
      wall_gravity: 0.4,
      zero_gamma: -0.2,
      pc_trend: 0.1,
      oi_shift_score: 0.6, // revived — must appear WITHOUT a hardcoded list
      note: 'range-bound',
    });
    expect(gauges.map((g) => g.key)).toEqual(['wall_gravity', 'zero_gamma', 'pc_trend', 'oi_shift_score']);
    // signed [−1,1] → (1+v)/2 adapter
    expect(gauges[0].value).toBeCloseTo(0.7);
    expect(gauges[1].value).toBeCloseTo(0.4);
    expect(gauges[0].color).toBe('bull');
    expect(gauges[1].color).toBe('bear');
    expect(gauges[0].valueLabel).toBe('+0.40');
    expect(gauges[1].valueLabel).toBe('−0.20');
    expect(gauges[3].label).toBe('OI SHIFT');
    // non-numeric → kv text row, never a crashing gauge
    expect(rows).toEqual([{ key: 'note', label: 'NOTE', text: 'range-bound' }]);
  });

  it('renders a null component as an n/a row, never the string "null"', () => {
    const { gauges, rows } = splitComponents({ wall_gravity: 0.4, pc_trend_score: null });
    expect(gauges.map((g) => g.key)).toEqual(['wall_gravity']);
    expect(rows).toEqual([{ key: 'pc_trend_score', label: 'PC TREND', text: 'n/a' }]);
  });

  it('clamps out-of-range signed values into the gauge domain', () => {
    const { gauges } = splitComponents({ x: 1.5, y: -3 });
    expect(gauges[0].value).toBe(1); // (1+1)/2
    expect(gauges[1].value).toBe(0); // (1+-1)/2
    // the label keeps the RAW signed value
    expect(gauges[0].valueLabel).toBe('+1.50');
  });
});

describe('fmtPremium', () => {
  it('compacts to $M / $K, "—" when unavailable', () => {
    expect(fmtPremium(5_000_000)).toBe('$5.0M');
    expect(fmtPremium(250_000)).toBe('$250K');
    expect(fmtPremium(500)).toBe('$500');
    expect(fmtPremium(null)).toBe('—');
    expect(fmtPremium(Number.NaN)).toBe('—');
  });
});

describe('parseUoaRow', () => {
  it('parses the shared live/history field set; missing event_id → null', () => {
    const row = parseUoaRow({
      event_id: 'UOA-1',
      timestamp: 1_780_000_000,
      severity: 'HIGH',
      strike_display: '2650',
      option_type: 'CALL',
      dte: 3,
      signal_type: 'SPIKE',
      volume: 4000,
      open_interest: 12000,
      volume_oi_ratio: 2.4,
      premium: 1_200_000,
      bias: 'BULLISH',
      moneyness: 'ATM',
    });
    expect(row).not.toBeNull();
    expect(row?.severity).toBe('HIGH');
    expect(row?.signalType).toBe('SPIKE');
    expect(parseUoaRow({ timestamp: 1 })).toBeNull(); // no event_id
    expect(parseUoaRow(null)).toBeNull();
  });

  it('absent fields degrade to null/"—" (never fabricated)', () => {
    const row = parseUoaRow({ event_id: 'UOA-2' });
    expect(row?.ts).toBeNull();
    expect(row?.severity).toBe('—');
    expect(row?.dte).toBeNull();
  });
});

describe('dte buckets + filters', () => {
  it('dteInBucket classifies 0 / ≤1 / ≤7 / >7', () => {
    expect(dteInBucket(0, '0')).toBe(true);
    expect(dteInBucket(1, '0')).toBe(false);
    expect(dteInBucket(1, '≤1')).toBe(true);
    expect(dteInBucket(5, '≤7')).toBe(true);
    expect(dteInBucket(8, '>7')).toBe(true);
    expect(dteInBucket(null, '0')).toBe(false);
    expect(DTE_BUCKETS).toEqual(['0', '≤1', '≤7', '>7']);
  });

  it('uoaMatchesFilters: empty facet = no filter; active facets AND together', () => {
    const row: UoaRow = {
      id: 'x', ts: 1, severity: 'HIGH', strikeDisplay: '2650', optionType: 'CALL',
      dte: 3, signalType: 'SPIKE', volume: 1, sessionVolume: 1, openInterest: 1,
      volumeOiRatio: 1,
      premium: 1, bias: 'BULLISH', moneyness: 'ATM',
    };
    expect(uoaMatchesFilters(row, { severity: new Set(), dte: new Set(), moneyness: new Set() })).toBe(true);
    expect(uoaMatchesFilters(row, { severity: new Set(['HIGH']), dte: new Set(), moneyness: new Set() })).toBe(true);
    expect(uoaMatchesFilters(row, { severity: new Set(['LOW']), dte: new Set(), moneyness: new Set() })).toBe(false);
    expect(uoaMatchesFilters(row, { severity: new Set(), dte: new Set(['≤7']), moneyness: new Set() })).toBe(true);
    expect(uoaMatchesFilters(row, { severity: new Set(), dte: new Set(['0']), moneyness: new Set() })).toBe(false);
  });
});

describe('observedValues', () => {
  it('distinct, insertion-ordered, skips the "—" placeholder', () => {
    const rows = [
      { severity: 'HIGH' }, { severity: 'LOW' }, { severity: 'HIGH' }, { severity: '—' },
    ] as UoaRow[];
    expect(observedValues(rows, (r) => r.severity)).toEqual(['HIGH', 'LOW']);
  });
});

describe('biasSplit', () => {
  const of = (...biases: string[]) => biases.map((bias) => ({ bias })) as UoaRow[];

  it('tallies the three buckets and reports how many it counted', () => {
    expect(biasSplit(of('BULLISH', 'BEARISH', 'BEARISH', 'NEUTRAL'), 100)).toEqual({
      bull: 1, bear: 2, neut: 1, n: 4,
    });
  });

  it('windows the HEAD of the array — rows are newest-first, so that IS the last N', () => {
    // 3 bullish then 3 bearish; a window of 3 must see only the bullish ones
    expect(biasSplit(of('BULLISH', 'BULLISH', 'BULLISH', 'BEARISH', 'BEARISH', 'BEARISH'), 3)).toEqual({
      bull: 3, bear: 0, neut: 0, n: 3,
    });
  });

  it('n is the real count, never the window, while the feed is shallower', () => {
    expect(biasSplit(of('BULLISH', 'BEARISH'), 100).n).toBe(2);
    expect(biasSplit([], 100)).toEqual({ bull: 0, bear: 0, neut: 0, n: 0 });
  });

  it('buckets through dirVariant, so a row cannot be counted one way and badged another', () => {
    // the engine's only three values, plus the parser's placeholder for a missing one
    expect(biasSplit(of('BULLISH', 'BEARISH', 'NEUTRAL', '—'), 100)).toEqual({
      bull: 1, bear: 1, neut: 2, n: 4,
    });
  });
});
