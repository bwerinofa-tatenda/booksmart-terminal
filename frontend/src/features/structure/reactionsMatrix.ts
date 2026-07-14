/**
 * Level-reaction outcome × tier matrix (§5 P7 detail). Counts `level_reactions`
 * history rows by (`outcome` ∈ S1..S6, `tier` ∈ A/B/C) — the persisted `outcome`
 * field is the terminal scenario (backend `outcome = event.scenario`, null on
 * non-terminal). Pure so the detail route stays a component-only module.
 */

import { str } from '../../lib/guard';
import { TERMINAL_STATES } from './levelReactions';

const TIERS = ['A', 'B', 'C'] as const;
type Tier = (typeof TIERS)[number];

const TERMINAL_SET: ReadonlySet<string> = new Set(TERMINAL_STATES);
const TIER_SET: ReadonlySet<string> = new Set(TIERS);

type OutcomeMatrix = Record<string, Record<Tier, number>>;

/** Count level_reaction rows by (outcome ∈ S1..S6, tier ∈ A/B/C). */
export function buildMatrix(rows: readonly Record<string, unknown>[]): OutcomeMatrix {
  const matrix: OutcomeMatrix = {};
  for (const s of TERMINAL_STATES) matrix[s] = { A: 0, B: 0, C: 0 };
  for (const row of rows) {
    const outcome = str(row.outcome);
    const tier = str(row.tier);
    if (outcome === null || tier === null) continue;
    if (!TERMINAL_SET.has(outcome) || !TIER_SET.has(tier)) continue;
    matrix[outcome][tier as Tier] += 1;
  }
  return matrix;
}
