import { describe, expect, it } from 'vitest';
import { EventType } from './DataSource';

// Phase 2 — contract-drift cleanup. The wire contract is the source of truth
// (serializers.py): VPIN/VPIN_ALERT became SVI/SVI_ALERT and the unproduced
// LIQUIDITY_DYNAMICS event was dropped. These tests pin the contract so a
// regression that re-introduces the old names fails loudly.

describe('EventType contract', () => {
  it('no longer exposes the retired VPIN event types', () => {
    const keys = Object.keys(EventType);
    expect(keys).not.toContain('VPIN');
    expect(keys).not.toContain('VPIN_ALERT');
    const values = Object.values(EventType);
    expect(values).not.toContain('VPIN');
    expect(values).not.toContain('VPIN_ALERT');
  });

  it('drops LIQUIDITY_DYNAMICS (no producer on the wire)', () => {
    expect(Object.keys(EventType)).not.toContain('LIQUIDITY_DYNAMICS');
    expect(Object.values(EventType)).not.toContain('LIQUIDITY_DYNAMICS');
  });

  it('adds the SVI replacements matching serializers.py', () => {
    expect(EventType.SVI).toBe('SVI');
    expect(EventType.SVI_ALERT).toBe('SVI_ALERT');
  });

  it('keeps liquidity flowing as marker + key-level events', () => {
    expect(EventType.LIQUIDITY_MARKER).toBe('LIQUIDITY_MARKER');
    expect(EventType.LIQUIDITY_KEY_LEVEL).toBe('LIQUIDITY_KEY_LEVEL');
  });

  it('adds the REPLY envelope event type', () => {
    expect(EventType.REPLY).toBe('REPLY');
  });
});
