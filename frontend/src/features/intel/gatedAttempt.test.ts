/**
 * `parseGatedAttempt` + the P13 FORWARD-LOG divergence sweep (§5W2 P13).
 *
 * Sweep: field-by-field mock↔serializer↔contract for the new `signal_attempts` domain, and
 * the real-vs-mock decision-JSON shape. The mock's `decision_json` is built from the SHARED
 * `buildMockDecision` (mirrors `EmissionDecision.to_json()`), so it MUST parse through the
 * production `parseEmissionDecision` into a coherent view — the same view the real backend's
 * serialized decision produces. If they ever diverge, this fails.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { getMockHistory } from '../../services/mock/history';
import { parseEmissionDecision } from './decision';
import { parseGatedAttempt } from './gatedAttempt';

const contract = JSON.parse(readFileSync(join(process.cwd(), 'contract', 'ws_contract.json'), 'utf8')) as {
  history: Record<string, string[]>;
};

describe('parseGatedAttempt', () => {
  it('maps a GATED row + parses its decision_json for net', () => {
    const decisionJson = JSON.stringify({
      emit: false,
      final_tier: 'LOW',
      net: 1.0,
      gates: { H1: 'PASS', H2: 'PASS', H3: 'FAIL', H4: 'PASS', B1: 'PASS' },
      components: { E1: 1, E3: 0, E4: 0, P1: 0, P2: 0 },
      primary_reason: 'H3_ENTRY_FAR',
      mode: 'enforce',
    });
    const a = parseGatedAttempt({
      created_at: 1_780_000_000,
      outcome: 'GATED',
      signal_id: null,
      signal_type: 'SHORT',
      confidence: 'LOW',
      failed_gate: 'H3_ENTRY_FAR',
      veto_reason: null,
      bias_status: 'HOLDS',
      suppressed_duplicate: false,
      decision_json: decisionJson,
    });
    expect(a.createdAt).toBe(1_780_000_000);
    expect(a.side).toBe('SHORT');
    expect(a.failedGate).toBe('H3_ENTRY_FAR');
    expect(a.net).toBe(1.0);
    expect(a.decision).not.toBeNull();
    expect(a.decision?.gates).toHaveLength(5);
  });

  it('null / malformed decision_json → decision null, net null (never throws)', () => {
    const base = {
      created_at: 1, outcome: 'GATED', signal_id: null, signal_type: 'LONG', confidence: null,
      failed_gate: 'SCORE_BELOW_FLOOR', veto_reason: null, bias_status: null, suppressed_duplicate: null,
    };
    const nullDj = parseGatedAttempt({ ...base, decision_json: null });
    expect(nullDj.decision).toBeNull();
    expect(nullDj.net).toBeNull();
    const badDj = parseGatedAttempt({ ...base, decision_json: 'not json {' });
    expect(badDj.decision).toBeNull();
    expect(badDj.net).toBeNull();
  });
});

describe('FORWARD-LOG sweep — signal_attempts mock ↔ contract ↔ real decision shape', () => {
  it('mock rows carry EXACTLY the 10 contract fields (no extras)', () => {
    const required = new Set(contract.history.signal_attempts);
    const { rows } = getMockHistory('signal_attempts', 'gc', { limit: 20 });
    expect(rows.length).toBeGreaterThan(0);
    for (const row of rows) expect(new Set(Object.keys(row))).toEqual(required);
  });

  it('mock created_at is an ISO string (real-backend parity — reads NaN if left numeric)', () => {
    const { rows } = getMockHistory('signal_attempts', 'gc', { limit: 5 });
    expect(typeof rows[0].created_at).toBe('string');
    expect(Number.isNaN(Date.parse(rows[0].created_at as string))).toBe(false);
  });

  it('the params.outcome filter returns ONLY that outcome (mirrors the backend filter)', () => {
    const { rows } = getMockHistory('signal_attempts', 'gc', { outcome: 'GATED', limit: 100 });
    expect(rows.length).toBeGreaterThan(0);
    for (const r of rows) expect(r.outcome).toBe('GATED');
    // every GATED row carries a failed_gate + a parseable decision_json (real shape)
    for (const r of rows) {
      expect(typeof r.failed_gate).toBe('string');
      const view = parseEmissionDecision(r.decision_json);
      expect(view).not.toBeNull();
      expect(view?.emit).toBe(false);
      // gates + components are the REAL keys the production parser recognises
      expect(view?.gates.map((g) => g.id)).toContain('H1');
      expect(view?.components.map((c) => c.id)).toEqual(
        expect.arrayContaining(['E1', 'E3', 'E4', 'P1', 'P2']),
      );
      // the row's failed_gate == the decision's primary reason (orchestrator invariant)
      expect(r.failed_gate).toBe(view?.primaryReason);
    }
  });

  it('EMITTED rows exist and SOME carry a null decision_json (pre-shadow attempts)', () => {
    const { rows } = getMockHistory('signal_attempts', 'gc', { outcome: 'EMITTED', limit: 100 });
    expect(rows.length).toBeGreaterThan(0);
    const nullDj = rows.filter((r) => r.decision_json === null);
    const withDj = rows.filter((r) => typeof r.decision_json === 'string');
    expect(nullDj.length).toBeGreaterThan(0); // pre-shadow-mode attempts
    expect(withDj.length).toBeGreaterThan(0);
    for (const r of withDj) expect(parseEmissionDecision(r.decision_json)?.emit).toBe(true);
  });
});
