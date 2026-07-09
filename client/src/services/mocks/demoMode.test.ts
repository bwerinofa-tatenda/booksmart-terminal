import { describe, it, expect, afterEach, vi } from 'vitest';
import {
  DEMO_MULTIPLIER,
  isDemoMode,
  setDemoMode,
} from './demoMode';
import { getSessionActivity, scaleCadence } from './sessionActivity';

afterEach(() => {
  // Reset to default so later tests don't inherit demo mode.
  setDemoMode(false);
  vi.restoreAllMocks();
});

describe('demoMode flag', () => {
  it('defaults to off', () => {
    expect(isDemoMode()).toBe(false);
  });

  it('toggles on and off', () => {
    setDemoMode(true);
    expect(isDemoMode()).toBe(true);
    setDemoMode(false);
    expect(isDemoMode()).toBe(false);
  });

  it('logs when transitioning between states', () => {
    const spy = vi.spyOn(console, 'info').mockImplementation(() => undefined);
    setDemoMode(true);
    setDemoMode(true); // no-op, shouldn't log again
    setDemoMode(false);
    expect(spy.mock.calls.length).toBe(2);
    expect(String(spy.mock.calls[0][0])).toMatch(/ENABLED/);
    expect(String(spy.mock.calls[1][0])).toMatch(/disabled/);
  });
});

describe('demoMode short-circuits session activity', () => {
  it('returns DEMO_MULTIPLIER on a weekend when demo mode is on', () => {
    setDemoMode(true);
    // Saturday — would normally be Weekend Closed (multiplier 0.1).
    const d = new Date('2026-04-18T16:00:00Z');
    const a = getSessionActivity(d);
    expect(a.multiplier).toBe(DEMO_MULTIPLIER);
    expect(a.label).toBe('Demo Mode');
    expect(a.isOpen).toBe(true);
  });

  it('returns DEMO_MULTIPLIER during the daily break', () => {
    setDemoMode(true);
    // 17:30 ET Tue — normally Daily Break (0.15).
    const d = new Date('2026-04-21T21:30:00Z');
    const a = getSessionActivity(d);
    expect(a.multiplier).toBe(DEMO_MULTIPLIER);
    expect(a.label).toBe('Demo Mode');
  });

  it('falls back to live schedule once demo mode is turned off', () => {
    // Flip on then off — live schedule must resume.
    setDemoMode(true);
    setDemoMode(false);
    const d = new Date('2026-04-21T14:00:00Z'); // London/NY overlap
    const a = getSessionActivity(d);
    expect(a.label).toBe('London/NY Overlap');
    expect(a.multiplier).toBe(2.5);
  });

  it('scaleCadence uses DEMO_MULTIPLIER when demo mode is on', () => {
    setDemoMode(true);
    // Any clock — demo mode overrides the schedule.
    expect(scaleCadence(900, new Date('2026-04-18T16:00:00Z'))).toBeCloseTo(
      900 / DEMO_MULTIPLIER,
      5,
    );
  });
});
