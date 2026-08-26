/**
 * Tape filter model (§5 P6, single sticky row). Type multi-select · side · MIN
 * SIZE. The word *severity* is DROPPED — no tape event carries it. Size-less
 * events (LEVEL_REACTION, EPISODE) ALWAYS pass the MIN SIZE filter; side-less
 * events (LEVEL_REACTION) ALWAYS pass the side filter. EPISODE is side-BEARING
 * in a different vocabulary and is mapped, not waved through — see `SIDE_ALIASES`.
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

/** LONG/SHORT is the episode layer's word for the direction BUY/SELL selects here.
 *  Mapped rather than passed through: an episode has a real direction, so it belongs
 *  under its own chip and must stay absent under the opposite one. */
const SIDE_ALIASES: Readonly<Record<string, SideFilter>> = { LONG: 'BUY', SHORT: 'SELL' };

function passesSide(ev: TapeEvent, side: SideFilter): boolean {
  if (side === 'ALL') return true;
  if (ev.side === null) return true; // side-less always passes
  const raw = ev.side.toUpperCase();
  return (SIDE_ALIASES[raw] ?? raw) === side;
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
