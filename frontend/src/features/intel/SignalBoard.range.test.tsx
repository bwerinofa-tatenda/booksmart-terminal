/**
 * SignalBoard RANGE mode (§5 P9 follow-up). Pins the card SOURCE switch — the shared store in
 * LIVE, the `useSignalRange` result in RANGE — the picker's presence, and the DISTINCT
 * loading / error / empty / truncated states (the P12 F3 lesson).
 */

import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import { useSignalStore, type SignalCard } from '../../store/signals';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { type TimeContext } from '../../components/RangePicker';
import { EMPTY_RANGE, RANGE_CARD_CAP, type SignalRangeResult } from './useSignalRange';
import { parseSignalCard } from './signalCard';
import { SignalBoard } from './SignalBoard';

const LIVE: TimeContext = { mode: 'LIVE' };
const RANGE: TimeContext = {
  mode: 'RANGE',
  start: new Date(1_779_000_000_000),
  end: new Date(1_780_000_000_000),
};

function card(id: string, entry: number): SignalCard {
  const parsed = parseSignalCard({
    signal_id: id,
    instrument: 'GCQ6',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: entry,
    targets: [{ label: 'T1', price: entry + 10, hit: false }],
    stop_loss: entry - 5,
    status: 'ACTIVE',
  });
  if (parsed === null) throw new Error('parseSignalCard returned null');
  return parsed;
}

function board(ctx: TimeContext, range: SignalRangeResult, onCtxChange = () => {}) {
  return renderShell(
    <SignalBoard
      product="gc"
      events={new Map()}
      decimals={1}
      ctx={ctx}
      onCtxChange={onCtxChange}
      range={range}
    />,
    // The presets need the product's HELLO calendar in context.
    { ds: createFakeDataSource(), product: { facts: { gc: MOCK_PRODUCT_FACTS.gc } } },
  );
}

const ranged = (over: Partial<SignalRangeResult> = {}): SignalRangeResult => ({
  ...EMPTY_RANGE,
  status: 'done',
  ...over,
});

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('SignalBoard card source', () => {
  it('LIVE renders the STORE`s cards and ignores the range result', () => {
    useSignalStore.setState({ byProduct: { gc: [card('LIVE-1', 2650)] } });
    board(LIVE, ranged({ cards: [card('RANGED-1', 1111)] }));
    expect(screen.getByText('2650.0')).toBeTruthy();
    expect(screen.queryByText('1111.0')).toBeNull();
  });

  it('RANGE renders the RANGE result and ignores the store', () => {
    useSignalStore.setState({ byProduct: { gc: [card('LIVE-1', 2650)] } });
    board(RANGE, ranged({ cards: [card('RANGED-1', 1111)] }));
    expect(screen.getByText('1111.0')).toBeTruthy();
    expect(screen.queryByText('2650.0')).toBeNull();
  });
});

describe('SignalBoard range picker', () => {
  it('renders the time-range control and reports a preset back', () => {
    board(LIVE, EMPTY_RANGE, () => {});
    expect(screen.getByRole('group', { name: 'Time range' })).toBeTruthy();
  });

  it('picking a preset calls onCtxChange with a RANGE context', () => {
    const onCtxChange = vi.fn();
    board(LIVE, EMPTY_RANGE, onCtxChange);
    fireEvent.click(screen.getByRole('button', { name: '1W' }));
    expect(onCtxChange).toHaveBeenCalledTimes(1);
    expect(onCtxChange.mock.calls[0][0].mode).toBe('RANGE');
  });
});

describe('SignalBoard range states stay distinct', () => {
  it('loading is NOT the empty state', () => {
    board(RANGE, ranged({ status: 'loading' }));
    expect(screen.getByText(/loading signals/i)).toBeTruthy();
  });

  it('a failed range query is NOT the empty state', () => {
    board(RANGE, ranged({ status: 'error' }));
    expect(screen.getByText(/range query failed/i)).toBeTruthy();
  });

  it('an empty range says so, rather than reading as "no signals yet"', () => {
    board(RANGE, ranged({ cards: [] }));
    expect(screen.getByText(/no signals in this range/i)).toBeTruthy();
  });

  it('truncation is reported, never silent, and it counts what it rendered', () => {
    // M5: the banner printed the CAP, so a board rendering one card claimed 120.
    // The cap is what was fetched; the count a trader can check is what is on screen.
    board(RANGE, ranged({ cards: [card('R-1', 1111)], truncated: true }));
    expect(screen.getByText(/newest 1\b/i)).toBeTruthy();
    expect(screen.queryByText(new RegExp(`newest ${RANGE_CARD_CAP}`, 'i'))).toBeNull();
  });

  it('an untruncated range shows no truncation note', () => {
    board(RANGE, ranged({ cards: [card('R-1', 1111)] }));
    expect(screen.queryByText(/older signals in this range truncated/i)).toBeNull();
  });
});
