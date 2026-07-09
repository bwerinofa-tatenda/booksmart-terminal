import { describe, it, expect } from 'vitest';
import {
  getSessionActivity,
  scaleCadence,
  sampleScaledCadence,
} from './sessionActivity';

// April 2026 reference dates (EDT = UTC-4):
//   Sat Apr 18, Sun Apr 19, Mon Apr 20, Tue Apr 21, Fri Apr 24

describe('getSessionActivity — weekday windows', () => {
  it('peak multiplier during London/NY overlap (Tue 10:00 ET)', () => {
    const d = new Date('2026-04-21T14:00:00Z'); // 10:00 ET
    const a = getSessionActivity(d);
    expect(a.label).toBe('London/NY Overlap');
    expect(a.multiplier).toBe(2.5);
    expect(a.isOpen).toBe(true);
  });

  it('COMEX Settle spike at 13:30 ET Tuesday', () => {
    const d = new Date('2026-04-21T17:30:00Z'); // 13:30 ET
    const a = getSessionActivity(d);
    expect(a.label).toBe('COMEX Settle');
    expect(a.multiplier).toBeCloseTo(2.3, 5);
  });

  it('daily break between 17:00–18:00 ET', () => {
    const d = new Date('2026-04-21T21:30:00Z'); // 17:30 ET
    const a = getSessionActivity(d);
    expect(a.label).toBe('Daily Break');
    expect(a.multiplier).toBeCloseTo(0.15, 5);
    expect(a.isOpen).toBe(false);
  });

  it('Asian session low activity at 22:00 ET Tuesday', () => {
    const d = new Date('2026-04-22T02:00:00Z'); // Wed 22:00 UTC = Tue 22:00 ET — wait Wed 02:00 UTC = Tue 22:00 ET
    const a = getSessionActivity(d);
    expect(a.label).toBe('Asian Session');
    expect(a.multiplier).toBe(0.5);
  });

  it('London Open elevated at 04:00 ET Tuesday', () => {
    const d = new Date('2026-04-21T08:00:00Z'); // 04:00 ET
    const a = getSessionActivity(d);
    expect(a.label).toBe('London Open');
    expect(a.multiplier).toBe(1.4);
  });
});

describe('getSessionActivity — weekend closure', () => {
  it('returns closed on Saturday', () => {
    const d = new Date('2026-04-18T16:00:00Z'); // Sat, any time
    const a = getSessionActivity(d);
    expect(a.isOpen).toBe(false);
    expect(a.label).toMatch(/Weekend/);
  });

  it('returns closed on Sunday morning', () => {
    const d = new Date('2026-04-19T14:00:00Z'); // Sun 10:00 ET
    const a = getSessionActivity(d);
    expect(a.isOpen).toBe(false);
  });

  it('returns open on Sunday evening after 18:00 ET', () => {
    const d = new Date('2026-04-19T23:00:00Z'); // Sun 19:00 ET
    const a = getSessionActivity(d);
    expect(a.isOpen).toBe(true);
    expect(a.label).toBe('Asian Open');
  });

  it('returns closed on Friday after 17:00 ET', () => {
    const d = new Date('2026-04-24T22:00:00Z'); // Fri 18:00 ET
    const a = getSessionActivity(d);
    expect(a.isOpen).toBe(false);
  });

  it('returns open on Friday just before 17:00 ET', () => {
    const d = new Date('2026-04-24T20:30:00Z'); // Fri 16:30 ET
    const a = getSessionActivity(d);
    expect(a.isOpen).toBe(true);
    expect(a.label).toBe('NY Afternoon');
  });
});

describe('scaleCadence', () => {
  it('shortens cadence at peak activity', () => {
    const d = new Date('2026-04-21T14:00:00Z'); // 2.5x
    expect(scaleCadence(1000, d)).toBeCloseTo(400, 5);
  });

  it('lengthens cadence during pre-London (0.7x)', () => {
    const d = new Date('2026-04-21T06:30:00Z'); // 02:30 ET
    expect(scaleCadence(1000, d)).toBeCloseTo(1000 / 0.7, 1);
  });

  it('clamps cadence during weekend closure', () => {
    const d = new Date('2026-04-18T16:00:00Z'); // Saturday
    // Weekend multiplier is 0.1 → scaled = base / 0.1 = 10 × base.
    expect(scaleCadence(1000, d)).toBe(10_000);
  });
});

describe('sampleScaledCadence', () => {
  it('returns a value inside [min, max] / multiplier range', () => {
    const d = new Date('2026-04-21T14:00:00Z'); // 2.5x
    for (let i = 0; i < 50; i++) {
      const v = sampleScaledCadence(1000, 2000, d);
      expect(v).toBeGreaterThanOrEqual(1000 / 2.5 - 1);
      expect(v).toBeLessThanOrEqual(2000 / 2.5 + 1);
    }
  });
});
