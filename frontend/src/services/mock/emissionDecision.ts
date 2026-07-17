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

import { pick, randFloat, randInt, roundTo, type Rng } from './prng';

/** The first-failing hard gate → its reason code (signals/emission.py reasons table). */
const GATE_FAIL_REASON: Record<string, string> = {
  H1: 'H1_PLAN_INCOMPLETE',
  H2: 'H2_STOP_BREACHED',
  H3: 'H3_ENTRY_FAR',
  H4: 'H4_GEOMETRY',
  B1: 'B1_CORROBORATED_OPPOSITION',
};

/** Plan-4 construction gates — serialized INSIDE `gates` on EVERY decision (SKIPPED_DISABLED
 *  when construction is legacy, real PASS/FAIL when active; emission.py to_json §169-170). */
const CONSTRUCTION_GATES = ['H5', 'H6', 'H7', 'H8', 'H9', 'H10', 'H11'] as const;
/** Canonical construction recipe ids (signals/construction.py recipe menu). */
const RECIPE_IDS = ['S3_TRAP_REVERSAL', 'S1_DEFENDED_REVERSAL', 'S2_BREAK_ACCEPT_CONTINUATION'] as const;

const EMISSION_FLOOR = 2.0;
const TIER_MEDIUM = 4.0;
const TIER_HIGH = 6.5;

export interface MockDecisionOpts {
  /** Force EMIT vs BLOCK; when omitted the builder mostly emits (like a live desk). */
  emit?: boolean;
  /** The mode stamp (shadow / enforce). */
  mode?: string;
  /** Attach the Plan-4 construction telemetry: real H5–H11 PASS gates + P3/P4 penalties, the
   *  nested `construction` object (with a recipe id), and the counterfactual scalars. When
   *  omitted, the decision is construction-legacy — H5–H11 = SKIPPED_DISABLED, P3/P4 = 0. */
  construction?: boolean;
}

export interface MockDecision {
  emit: boolean;
  /** The blocked reason (= the attempt row's `failed_gate`), or null when it emits. */
  primaryReason: string | null;
  finalTier: string;
  net: number;
  /** The construction recipe identity when `opts.construction`, else null. */
  recipeId: string | null;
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

  // Plan 4 construction rows/penalties ride EVERY decision (SKIPPED_DISABLED + 0 when legacy,
  // real when active). `net` stays the BEHAVIORAL (shadow) net; the counterfactual folds P3/P4.
  const withConstruction = opts.construction ?? false;
  let p3 = 0.0;
  let p4 = 0.0;
  let recipeId: string | null = null;
  let construction: Record<string, unknown> | null = null;
  let counterfactualNet: number | null = null;
  let counterfactualTier: string | null = null;
  if (withConstruction) {
    for (const g of CONSTRUCTION_GATES) gates[g] = 'PASS';
    p3 = pick(rng, [0, 0, -0.5, -1] as const);
    p4 = pick(rng, [0, 0, -0.5] as const);
    recipeId = pick(rng, RECIPE_IDS);
    counterfactualNet = roundTo(net + p3 + p4, 1);
    counterfactualTier = tierForNet(counterfactualNet);
    construction = {
      menu_status: 'PASS',
      recipe_status: 'PASS',
      selected_recipe_id: recipeId,
      selected_direction: pick(rng, ['LONG', 'SHORT'] as const),
      selected_anchor: null,
      selected_scenario: null,
      selected_story: pick(rng, ['VALUE_EDGE', 'POC', 'DEFENDED_LEVEL'] as const),
      stop_status: 'PASS',
      stop_boundary: null,
      void_status: 'NO_VOID',
      stop_hunt_status: 'PASS',
      target_status: 'PASS',
      t1_status: 'PASS',
      story_magnet_status: 'PASS',
      story_magnet_price: null,
      target_count: randInt(rng, 2, 3),
      risk_ticks: null,
      low_stop_too_wide: false,
      target_matches: [],
      declaration: null,
      declaration_present: false,
      p3,
      p4,
    };
  } else {
    for (const g of CONSTRUCTION_GATES) gates[g] = 'SKIPPED_DISABLED';
  }

  return {
    emit,
    primaryReason,
    finalTier,
    net,
    recipeId,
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
        P3: p3,
        P4: p4,
      },
      primary_reason: primaryReason,
      mode,
      ...(construction !== null
        ? {
            construction,
            counterfactual_net: counterfactualNet,
            counterfactual_tier: counterfactualTier,
            construction_would_block: false,
            construction_primary_reason: null,
          }
        : {}),
    },
  };
}
