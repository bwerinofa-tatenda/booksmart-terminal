import { describe, expect, it } from 'vitest';
import {
  fmtDeltaCompact,
  fmtDeltaFull,
  fmtPct,
  fmtPrice,
  fmtTs,
  sessionChangePct,
} from './format';

const M = '−'; // U+2212 minus
const EM = '—'; // U+2014 em dash

describe('fmtPrice', () => {
  it('formats to the product decimals', () => {
    expect(fmtPrice(4187.3, 1)).toBe('4187.3');
    expect(fmtPrice(7557.25, 2)).toBe('7557.25');
  });
  it('renders — for null / non-finite', () => {
    expect(fmtPrice(null, 1)).toBe(EM);
    expect(fmtPrice(undefined, 1)).toBe(EM);
    expect(fmtPrice(Number.NaN, 1)).toBe(EM);
  });
});

describe('fmtDeltaCompact', () => {
  it('signs and abbreviates ≥1000 with one decimal', () => {
    expect(fmtDeltaCompact(3400)).toBe('+3.4k');
    expect(fmtDeltaCompact(-3400)).toBe(`${M}3.4k`);
    expect(fmtDeltaCompact(1000)).toBe('+1.0k');
  });
  it('signs sub-1000 integers', () => {
    expect(fmtDeltaCompact(999)).toBe('+999');
    expect(fmtDeltaCompact(-42)).toBe(`${M}42`);
    expect(fmtDeltaCompact(0)).toBe('+0');
  });
  it('renders — for null', () => {
    expect(fmtDeltaCompact(null)).toBe(EM);
  });
});

describe('fmtDeltaFull', () => {
  it('always signs and thousands-separates', () => {
    expect(fmtDeltaFull(1240)).toBe('+1,240');
    expect(fmtDeltaFull(-210)).toBe(`${M}210`);
    expect(fmtDeltaFull(0)).toBe('+0');
  });
  it('renders — for null', () => {
    expect(fmtDeltaFull(undefined)).toBe(EM);
  });
});

describe('fmtPct', () => {
  it('signs to 2dp with a % suffix', () => {
    expect(fmtPct(0.3)).toBe('+0.30%');
    expect(fmtPct(-0.42)).toBe(`${M}0.42%`);
  });
  it('renders — for null', () => {
    expect(fmtPct(null)).toBe(EM);
  });
});

describe('sessionChangePct', () => {
  it('computes (last − prior)/prior × 100', () => {
    expect(sessionChangePct(105, 100)).toBeCloseTo(5);
    expect(sessionChangePct(95, 100)).toBeCloseTo(-5);
  });
  it('returns null when an input is missing or prior is 0', () => {
    expect(sessionChangePct(null, 100)).toBeNull();
    expect(sessionChangePct(100, null)).toBeNull();
    expect(sessionChangePct(100, 0)).toBeNull();
  });
});

describe('fmtTs', () => {
  it('renders — for null', () => {
    expect(fmtTs(null)).toBe(EM);
  });
  it('renders CAT regardless of the host timezone', () => {
    // Same arm as SignalBoard.test.tsx:216. 1_789_000_000 is
    // 2026-09-10T00:26:40Z, so a host in New York must still read the CAT
    // 02:26:40 rather than 20:26:40.
    const hostZone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    try {
      process.env.TZ = 'America/New_York';
      expect(fmtTs(1_789_000_000)).toBe('02:26:40');
    } finally {
      process.env.TZ = hostZone;
    }
  });
});
