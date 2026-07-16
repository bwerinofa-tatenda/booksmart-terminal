/**
 * Mock `EmissionDecision.to_json()` builder (§5W2 P13 FORWARD-LOG). Mirrors the REAL
 * serializer shape from `signals/emission.py` — EXACTLY these keys and value types:
 *
 *   { emit: bool, final_tier: "LOW"|"MEDIUM"|"HIGH", net: float,
 *     gates: { H1|H2|H3|H4|B1: "PASS"|"FAIL"|"SKIPPED_NO_PLAN" },
 *     components: { E1,E3,E4,P1,P2,TRANSITION_ALIGN,FRESH_FLOW,UOA_CONFIRM: float },
 *     primary_reason: string|null, mode: string }
 *
 * Used by BOTH the `signal_attempts` history domain (its `decision_json` string) and the
 * mock `get_signal` payloads (their `emission_decision` object) so ONE real shape drives
 * the card decision section, the gated list, and every parser test. Values are coherent
 * (a GATED decision carries a failing gate or a below-floor net; the bars sum to `net`),
 * so the visualisation renders faithfully — but the SHAPE is the contract, not the maths.
 */

import { pick, randFloat, roundTo, type Rng } from './prng';

/** The first-failing hard gate → its reason code (signals/emission.py reasons table). */
const GATE_FAIL_REASON: Record<string, string> = {
  H1: 'H1_PLAN_INCOMPLETE',
  H2: 'H2_STOP_BREACHED',
  H3: 'H3_ENTRY_FAR',
  H4: 'H4_GEOMETRY',
  B1: 'B1_CORROBORATED_OPPOSITION',
};

const EMISSION_FLOOR = 2.0;
const TIER_MEDIUM = 4.0;
const TIER_HIGH = 6.5;

export interface MockDecisionOpts {
  /** Force EMIT vs BLOCK; when omitted the builder mostly emits (like a live desk). */
  emit?: boolean;
  /** The mode stamp (shadow / enforce). */
  mode?: string;
}

export interface MockDecision {
  emit: boolean;
  /** The blocked reason (= the attempt row's `failed_gate`), or null when it emits. */
  primaryReason: string | null;
  finalTier: string;
  net: number;
  json: Record<string, unknown>;
}

function tierForNet(net: number): string {
  if (net >= TIER_HIGH) return 'HIGH';
  if (net >= TIER_MEDIUM) return 'MEDIUM';
  return 'LOW';
}

/** Build ONE coherent real-shape decision. */
export function buildMockDecision(rng: Rng, opts: MockDecisionOpts = {}): MockDecision {
  const mode = opts.mode ?? 'enforce';
  const path =
    opts.emit === true
      ? 'emit'
      : opts.emit === false
        ? pick(rng, ['H2', 'H3', 'H4', 'B1', 'H1', 'FLOOR'] as const)
        : pick(rng, ['emit', 'emit', 'emit', 'H2', 'H3', 'H4', 'B1', 'H1', 'FLOOR'] as const);
  const emit = path === 'emit';

  const gates: Record<string, string> = { H1: 'PASS', H2: 'PASS', H3: 'PASS', H4: 'PASS', B1: 'PASS' };
  let primaryReason: string | null = null;
  if (path === 'H1') {
    // H1 fails → the plan is incomplete, so H2/H3/H4 are SKIPPED_NO_PLAN (B1 still runs).
    gates.H1 = 'FAIL';
    gates.H2 = 'SKIPPED_NO_PLAN';
    gates.H3 = 'SKIPPED_NO_PLAN';
    gates.H4 = 'SKIPPED_NO_PLAN';
    primaryReason = GATE_FAIL_REASON.H1;
  } else if (path === 'H2' || path === 'H3' || path === 'H4' || path === 'B1') {
    gates[path] = 'FAIL';
    primaryReason = GATE_FAIL_REASON[path];
  } else if (path === 'FLOOR') {
    primaryReason = 'SCORE_BELOW_FLOOR';
  }

  // Draw the score components in their real ranges, then pick E1 to land `net` in the
  // band coherent with the path (emit ≥ floor; FLOOR < floor; a hard-gate block: any).
  const e3 = pick(rng, [-3, -1, 0, 0.5, 1.5, 2] as const);
  const e4 = pick(rng, [0, 0.25, 0.5, 1] as const);
  const p1 = pick(rng, [0, -0.5, -1.5, -3] as const);
  const p2 = pick(rng, [0, -0.5, -1.5] as const);
  const transition = pick(rng, [-1, 0, 0, 1] as const);
  const rest = e3 + e4 + p1 + p2 + transition;
  const targetNet =
    emit ? randFloat(rng, EMISSION_FLOOR, 8)
    : path === 'FLOOR' ? randFloat(rng, -1, EMISSION_FLOOR - 0.1)
    : randFloat(rng, -2, 7);
  const e1 = roundTo(Math.max(-6, Math.min(6, targetNet - rest)), 1);
  const net = roundTo(e1 + rest, 1);
  const finalTier = tierForNet(net);

  return {
    emit,
    primaryReason,
    finalTier,
    net,
    json: {
      emit,
      final_tier: finalTier,
      net,
      gates,
      components: {
        E1: e1,
        E3: e3,
        E4: e4,
        P1: p1,
        P2: p2,
        TRANSITION_ALIGN: transition,
        FRESH_FLOW: 0.0,
        UOA_CONFIRM: 0.0,
      },
      primary_reason: primaryReason,
      mode,
    },
  };
}
