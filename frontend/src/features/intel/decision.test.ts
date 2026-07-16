/**
 * `parseEmissionDecision` (§5W2 P13) — the tolerant parser for BOTH a signal payload's
 * `emission_decision` object and a `signal_attempts` row's `decision_json` STRING. Asserts
 * the REAL `EmissionDecision.to_json()` shape (signals/emission.py) parses, malformed input
 * degrades to null (never throws), and unknown gate/component keys render generically.
 */

import { describe, expect, it } from 'vitest';
import { parseEmissionDecision } from './decision';

/** A REAL-shape decision (matches signals/emission.py `EmissionDecision.to_json()`). */
const REAL = {
  emit: false,
  final_tier: 'LOW',
  net: 1.5,
  gates: { H1: 'PASS', H2: 'PASS', H3: 'FAIL', H4: 'PASS', B1: 'PASS' },
  components: { E1: 2.0, E3: -1.0, E4: 0.5, P1: 0.0, P2: -0.5, TRANSITION_ALIGN: 0.5, FRESH_FLOW: 0.0, UOA_CONFIRM: 0.0 },
  primary_reason: 'H3_ENTRY_FAR',
  mode: 'enforce',
};

describe('parseEmissionDecision — real shape', () => {
  it('parses a decision object', () => {
    const v = parseEmissionDecision(REAL);
    expect(v).not.toBeNull();
    expect(v?.emit).toBe(false);
    expect(v?.finalTier).toBe('LOW');
    expect(v?.net).toBe(1.5);
    expect(v?.primaryReason).toBe('H3_ENTRY_FAR');
    expect(v?.mode).toBe('enforce');
    // gates ordered H1..B1, statuses mapped
    expect(v?.gates.map((g) => g.id)).toEqual(['H1', 'H2', 'H3', 'H4', 'B1']);
    expect(v?.gates.find((g) => g.id === 'H3')?.status).toBe('FAIL');
    expect(v?.gates.find((g) => g.id === 'H1')?.status).toBe('PASS');
    // components ordered E1,E3,E4,P1,P2,then reserved
    expect(v?.components.map((c) => c.id)).toEqual(['E1', 'E3', 'E4', 'P1', 'P2', 'TRANSITION_ALIGN', 'FRESH_FLOW', 'UOA_CONFIRM']);
    expect(v?.components.find((c) => c.id === 'E3')?.value).toBe(-1.0);
  });

  it('parses the SAME shape from a JSON string (decision_json)', () => {
    const v = parseEmissionDecision(JSON.stringify(REAL));
    expect(v?.net).toBe(1.5);
    expect(v?.gates).toHaveLength(5);
  });

  it('maps SKIPPED_NO_PLAN → SKIP', () => {
    const v = parseEmissionDecision({ ...REAL, gates: { H1: 'FAIL', H2: 'SKIPPED_NO_PLAN' } });
    expect(v?.gates.find((g) => g.id === 'H2')?.status).toBe('SKIP');
    expect(v?.gates.find((g) => g.id === 'H1')?.status).toBe('FAIL');
  });
});

describe('parseEmissionDecision — tolerant / defensive', () => {
  it('returns null for null / undefined / non-object', () => {
    expect(parseEmissionDecision(null)).toBeNull();
    expect(parseEmissionDecision(undefined)).toBeNull();
    expect(parseEmissionDecision(42)).toBeNull();
    expect(parseEmissionDecision([])).toBeNull();
  });

  it('returns null for an unparseable JSON string (never throws)', () => {
    expect(parseEmissionDecision('not json {')).toBeNull();
    expect(parseEmissionDecision('')).toBeNull();
  });

  it('returns null for a structurally-empty object (no gates/components/net/tier)', () => {
    expect(parseEmissionDecision({ mode: 'enforce', emit: true })).toBeNull();
  });

  it('renders unknown gate/component keys generically (Plan 1 may evolve)', () => {
    const v = parseEmissionDecision({
      net: 3,
      gates: { H1: 'PASS', H9_FUTURE: 'FAIL' },
      components: { E1: 1, X_NEW: 2 },
    });
    // known first, then the unknown key
    expect(v?.gates.map((g) => g.id)).toEqual(['H1', 'H9_FUTURE']);
    expect(v?.gates.find((g) => g.id === 'H9_FUTURE')?.status).toBe('FAIL');
    expect(v?.components.map((c) => c.id)).toEqual(['E1', 'X_NEW']);
  });

  it('drops non-numeric component values + non-string gate values', () => {
    const v = parseEmissionDecision({ net: 2, gates: { H1: 'PASS', H2: 5 }, components: { E1: 1, E3: 'nan' } });
    expect(v?.gates.map((g) => g.id)).toEqual(['H1']); // H2 (numeric) dropped
    expect(v?.components.map((c) => c.id)).toEqual(['E1']); // E3 (string) dropped
  });
});
