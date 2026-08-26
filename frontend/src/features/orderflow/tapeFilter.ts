/**
 * Tape filter model (§5 P6, single sticky row). Type multi-select · side · MIN
 * SIZE. The word *severity* is DROPPED — no tape event carries it. Size-less
 * events (LEVEL_REACTION) ALWAYS pass the MIN SIZE filter; side-less events
 * (LEVEL_REACTION) ALWAYS pass the side filter.
 */

import { TAPE_KINDS, type TapeEvent, type TapeKind } from './tapeEvent';

export type SideFilter = 'ALL' | 'BUY' | 'SELL';

export interface TapeFilter {
  /** selected types — an empty set matches nothing. */
  kinds: ReadonlySet<TapeKind>;
  side: SideFilter;
  /** minimum normalized size; `0` = no minimum. */
  minSize: number;
}

/** Default filter: every type on, side ALL, no size floor. Derived from `TAPE_KINDS`,
 *  so a kind added later is on by default here; the PERSISTED store is the one that
 *  needs a migration (see `store/eventFilters`). */
export function defaultTapeFilter(): TapeFilter {
  return { kinds: new Set(TAPE_KINDS), side: 'ALL', minSize: 0 };
}

function passesSide(ev: TapeEvent, side: SideFilter): boolean {
  if (side === 'ALL') return true;
  if (ev.side === null) return true; // side-less always passes
  return ev.side.toUpperCase() === side;
}

function passesSize(ev: TapeEvent, minSize: number): boolean {
  if (minSize <= 0) return true;
  if (ev.size === null) return true; // size-less always passes
  return ev.size >= minSize;
}

export function applyTapeFilter(rows: readonly TapeEvent[], filter: TapeFilter): TapeEvent[] {
  return rows.filter(
    (ev) => filter.kinds.has(ev.kind) && passesSide(ev, filter.side) && passesSize(ev, filter.minSize),
  );
}
