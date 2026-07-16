/**
 * Emission-decision parsing + view model (§5W2 P13). Both the card's "▸ Decision"
 * section and the #m-gated blocked-attempts list render this — parsed from a signal
 * payload's `emission_decision` (an object, `normalize_signal_full` passthrough) OR a
 * `signal_attempts` row's `decision_json` (a JSON STRING, passed through verbatim).
 *
 * Tolerant + TOTAL (§4.8): an absent / unparseable / non-object input → null (the caller
 * renders a "decision unavailable" degraded row, NEVER a crash); a structurally-present
 * object with unknown gate/component keys renders them GENERICALLY — the REAL
 * `EmissionDecision.to_json()` shape governs (signals/emission.py), and Plan 1 may evolve.
 */

import { bool, finiteNumber, isObject, str } from '../../lib/guard';

// The floor + tier-band thresholds are the emission sheet's LOCKED constants
// (signals/emission.py EmissionParams: floor 2.0 / tier_medium 4.0 / tier_high 6.5). They
// are NOT serialized in `EmissionDecision.to_json()` (only emit/final_tier/net/gates/
// components/primary_reason/mode are), so the net-vs-floor scale reads them from HERE
// (run-report deviation: the JSON carries no band thresholds). Tier order LOW < MED < HIGH.
export const EMISSION_FLOOR = 2.0;
export const EMISSION_TIER_MEDIUM = 4.0;
export const EMISSION_TIER_HIGH = 6.5;

/** Canonical hard/blocking gate order (signals/emission.py `_GATE_ORDER`). */
const GATE_ORDER = ['H1', 'H2', 'H3', 'H4', 'B1'];
/** Canonical score-component order (E-adds, P-penalties, then the reserved rows). */
const COMPONENT_ORDER = ['E1', 'E3', 'E4', 'P1', 'P2', 'TRANSITION_ALIGN', 'FRESH_FLOW', 'UOA_CONFIRM'];
/** The five components always shown as bars; reserved/unknown rows show only when populated. */
export const CORE_COMPONENTS: ReadonlySet<string> = new Set(['E1', 'E3', 'E4', 'P1', 'P2']);

export type GateStatus = 'PASS' | 'FAIL' | 'SKIP' | 'UNKNOWN';

interface GateChip {
  id: string;
  status: GateStatus;
  /** The raw wire value (e.g. `SKIPPED_NO_PLAN`) for the tooltip. */
  raw: string;
}
export interface ComponentBar {
  id: string;
  value: number;
}

export interface EmissionDecisionView {
  emit: boolean | null;
  finalTier: string | null;
  net: number | null;
  gates: GateChip[];
  components: ComponentBar[];
  primaryReason: string | null;
  mode: string | null;
}

function gateStatus(raw: string): GateStatus {
  if (raw === 'PASS') return 'PASS';
  if (raw === 'FAIL') return 'FAIL';
  if (raw === 'SKIPPED_NO_PLAN' || raw === 'SKIP') return 'SKIP';
  return 'UNKNOWN';
}

/** A record's keys in canonical order first, then any unknown keys in insertion order. */
function orderedKeys(obj: Record<string, unknown>, canonical: readonly string[]): string[] {
  const present = Object.keys(obj);
  const head = canonical.filter((k) => present.includes(k));
  const tail = present.filter((k) => !canonical.includes(k));
  return [...head, ...tail];
}

function parseGates(raw: unknown): GateChip[] {
  if (!isObject(raw)) return [];
  const out: GateChip[] = [];
  for (const id of orderedKeys(raw, GATE_ORDER)) {
    const v = str(raw[id]);
    if (v === null) continue;
    out.push({ id, status: gateStatus(v), raw: v });
  }
  return out;
}

function parseComponents(raw: unknown): ComponentBar[] {
  if (!isObject(raw)) return [];
  const out: ComponentBar[] = [];
  for (const id of orderedKeys(raw, COMPONENT_ORDER)) {
    const v = finiteNumber(raw[id]);
    if (v === null) continue;
    out.push({ id, value: v });
  }
  return out;
}

/**
 * Parse an `emission_decision` object OR a `decision_json` STRING into the view, or null
 * when the input is absent / unparseable / not a decision object (→ "decision
 * unavailable"). A structurally-empty object (no gates, components, net, or tier) is not
 * treated as a decision.
 */
export function parseEmissionDecision(raw: unknown): EmissionDecisionView | null {
  if (raw === null || raw === undefined) return null;
  let obj: unknown = raw;
  if (typeof raw === 'string') {
    try {
      obj = JSON.parse(raw);
    } catch {
      return null;
    }
  }
  if (!isObject(obj)) return null;
  const gates = parseGates(obj.gates);
  const components = parseComponents(obj.components);
  const net = finiteNumber(obj.net);
  const finalTier = str(obj.final_tier);
  if (gates.length === 0 && components.length === 0 && net === null && finalTier === null) {
    return null;
  }
  return {
    emit: bool(obj.emit),
    finalTier,
    net,
    gates,
    components,
    primaryReason: str(obj.primary_reason),
    mode: str(obj.mode),
  };
}

export type TierVariant = 'bull' | 'bear' | 'neut';

/** Blocked → bear; emitted → the tier level (HIGH bull / MEDIUM neut / else neut). */
export function tierVariant(emit: boolean | null, tier: string | null): TierVariant {
  if (emit === false) return 'bear';
  if (tier === 'HIGH') return 'bull';
  return 'neut';
}
