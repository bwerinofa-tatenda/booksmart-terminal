/**
 * Level-reaction FSM vocabularies (§5 P7; level_reaction.py:43-52). The live
 * serializer emits `state` verbatim (the FSM state) and `outcome` = the terminal
 * S* scenario (null on non-terminal). The module badges off `state`; the detail
 * matrix counts off `outcome` (the terminal scenario — its own field, well-defined
 * against the real backend, `outcome = event.scenario`).
 */

/** The six S* scenarios. The FSM has TEN terminal states (`level_reaction.py:69-82`);
 *  the naked and value-edge four are badged below but stay out of this list, which is
 *  the detail matrix's row set and so a product decision rather than a vocabulary one. */
export const TERMINAL_STATES = [
  'S1_CONFIRMED',
  'S2_CONFIRMED',
  'S3_CONFIRMED',
  'S4_BALANCE',
  'S5_WATCH',
  'S6_PHANTOM',
] as const;
export type TerminalState = (typeof TERMINAL_STATES)[number];

/** Non-terminal transition states (warn), plus TRACKING (neutral). */
const NON_TERMINAL_WARN: ReadonlySet<string> = new Set([
  'APPROACH',
  'TEST',
  'REVERSAL_WATCH',
  'BREAK_TEST',
]);

export interface ReactionBadge {
  variant: 'bull' | 'bear' | 'neut';
  /** Extra phase CSS class on a neutral Badge (warn/muted) — the built Badge is bull/bear/neut only. */
  cls?: string;
  label: string;
  /** The kind of level, where two kinds share one outcome word. Absent on the S* six,
   *  which draw no such distinction. */
  qualifier?: string;
}

/**
 * `state` → Badge. Terminal outcomes carry their pinned label (HELD/BROKEN/TRAP/…);
 * non-terminal transitions render the state verbatim (TRACKING neut, the rest warn).
 * An unknown state falls back to a neutral Badge of the raw value.
 */
export function reactionBadge(state: string): ReactionBadge {
  switch (state) {
    case 'S1_CONFIRMED':
      return { variant: 'bull', label: 'HELD' };
    case 'S2_CONFIRMED':
      return { variant: 'bear', label: 'BROKEN' };
    case 'S3_CONFIRMED':
      return { variant: 'neut', cls: 'warn', label: 'TRAP' };
    case 'S4_BALANCE':
      return { variant: 'neut', label: 'BALANCE' };
    case 'S5_WATCH':
      return { variant: 'neut', label: 'WATCH' };
    case 'S6_PHANTOM':
      return { variant: 'neut', cls: 'muted', label: 'PHANTOM' };
    // A naked level and a value edge reach the same two outcomes as S1/S2 by a
    // size-independent geometry (`level_reaction.py:53-64`). They repeat the outcome
    // word and differ in the qualifier, because a trader asks what the level did
    // before asking what kind of level it was.
    case 'NAKED_HOLD':
      return { variant: 'bull', label: 'HELD', qualifier: 'naked' };
    case 'NAKED_BREAK':
      return { variant: 'bear', label: 'BROKEN', qualifier: 'naked' };
    case 'VALUE_REJECT_CONFIRMED':
      return { variant: 'bull', label: 'REJECTED', qualifier: 'value edge' };
    case 'VALUE_BREAK':
      return { variant: 'bear', label: 'BROKEN', qualifier: 'value edge' };
    case 'TRACKING':
      return { variant: 'neut', label: 'TRACKING' };
    default:
      if (NON_TERMINAL_WARN.has(state)) return { variant: 'neut', cls: 'warn', label: state };
      return { variant: 'neut', label: state };
  }
}

/** Short label for the detail-matrix row header (strip the `S#_` prefix). */
export function terminalLabel(state: TerminalState): string {
  const badge = reactionBadge(state);
  return badge.label;
}
