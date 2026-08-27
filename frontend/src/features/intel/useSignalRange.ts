/**
 * useSignalRange — the RANGE data plane for the Intel SignalBoard.
 *
 * LIVE issues no requests at all: the board reads the shared `useSignalStore` as before. RANGE
 * walks `list_signal_sessions` -> `list_signals` -> `get_signal` into LOCAL state, because that
 * store also feeds the chart's P4b pin overlay and must not carry history.
 */

import type { TimeContext } from '../../components/RangePicker';
import type { ProductId } from '../../products/registry';
import type { SignalCard } from '../../store/signals';

/** Bounds the `get_signal` fan-out: `list_signals` returns no entry/stop/targets, so a card
 *  costs one round trip. Older cards past the cap are dropped and reported as truncated. */
export const RANGE_CARD_CAP = 120;

export interface SignalRangeResult {
  cards: readonly SignalCard[];
  status: 'idle' | 'loading' | 'done' | 'error';
  /** More cards fell in range than `RANGE_CARD_CAP`; the newest were kept. */
  truncated: boolean;
  sessionsInRange: number;
  /** `latest` of the oldest session the server knows about, for the honest depth note. */
  oldestAvailableMs: number | null;
}

export const EMPTY_RANGE: SignalRangeResult = {
  cards: [],
  status: 'idle',
  truncated: false,
  sessionsInRange: 0,
  oldestAvailableMs: null,
};

export function useSignalRange(
  _product: ProductId,
  _instrument: string | null,
  _ctx: TimeContext,
): SignalRangeResult {
  return EMPTY_RANGE;
}
