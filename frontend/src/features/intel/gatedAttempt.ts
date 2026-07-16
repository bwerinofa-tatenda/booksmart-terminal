/**
 * Blocked-attempt domain model (§5W2 P13). One GATED `signal_attempts` row → the #m-gated
 * list shape: time · side · `failed_gate` (primary reason) · `net` (from the parsed
 * `decision_json`). Each attempt also carries the fully-parsed decision for the expanded
 * row's DecisionPanel. Everything is defensive (`lib/guard` + `parseEmissionDecision`): a
 * malformed / null `decision_json` → `decision: null` (the expanded panel shows "decision
 * unavailable"), never a throw.
 */

import { finiteNumber, str } from '../../lib/guard';
import { type EmissionDecisionView, parseEmissionDecision } from './decision';

export interface GatedAttempt {
  createdAt: number | null; // epoch seconds (coerced ISO→epoch by lib/historyRow)
  signalId: string | null;
  side: string | null; // signal_type (LONG / SHORT)
  failedGate: string | null; // the primary blocked reason (== decision.primary_reason)
  confidence: string | null; // Text TIER label
  net: number | null; // from the parsed decision_json (null when absent/malformed)
  decision: EmissionDecisionView | null; // parsed decision_json for the expanded panel
}

/** Parse a normalized `signal_attempts` row (cursor already coerced) → a GatedAttempt. */
export function parseGatedAttempt(row: Record<string, unknown>): GatedAttempt {
  const decision = parseEmissionDecision(row.decision_json);
  return {
    createdAt: finiteNumber(row.created_at),
    signalId: str(row.signal_id),
    side: str(row.signal_type),
    failedGate: str(row.failed_gate),
    confidence: str(row.confidence),
    net: decision?.net ?? null,
    decision,
  };
}
