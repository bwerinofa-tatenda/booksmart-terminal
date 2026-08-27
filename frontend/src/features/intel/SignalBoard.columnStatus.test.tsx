/**
 * U4 follow-up: a card's status must survive the badge removal for a screen reader.
 *
 * U4 removed the status badge from the INVALIDATED column on the argument that the column
 * header already says it (`SignalBoard.tsx:142-146`). That argument holds for a sighted
 * reader, who sees the header and the card at once. It does NOT hold programmatically: the
 * column was a plain `<div>` with a plain `<div>` header, so nothing associated the two and
 * the status became conveyed by visual position alone.
 *
 * The fix is the column, not the card: label the group once and every card inside it inherits
 * the context, which is also what makes the fix a fix rather than an INVALIDATED special case.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { EMPTY_RANGE } from './useSignalRange';
import { SignalBoard } from './SignalBoard';

function raw(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    signal_id: 'SIG-1',
    instrument: 'GCQ6',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: 2650,
    targets: [{ label: 'T1', price: 2660, hit: false }],
    stop_loss: 2645,
    status: 'ACTIVE',
    bias_reasoning: '',
    ...extra,
  };
}

function seed(rows: Record<string, unknown>[]) {
  const cards = rows.map((r) => {
    const c = parseSignalCard(r);
    if (c === null) throw new Error('parseSignalCard returned null');
    return c;
  });
  useSignalStore.setState({ byProduct: { gc: cards } });
}

function board() {
  return renderShell(<SignalBoard
      product="gc"
      events={new Map()}
      decimals={1}
      ctx={{ mode: 'LIVE' }}
      onCtxChange={() => {}}
      range={EMPTY_RANGE}
    />, {
    ds: createFakeDataSource(),
  });
}

/** The accessible name of a group, resolved through `aria-labelledby` the way an AT would. */
function groupName(col: Element): string | null {
  const id = col.getAttribute('aria-labelledby');
  if (id === null) return null;
  return col.ownerDocument.getElementById(id)?.textContent ?? null;
}

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('board columns carry their status programmatically', () => {
  it('the INVALIDATED column is a group whose accessible name says INVALIDATED', () => {
    seed([raw({ status: 'INVALIDATED' })]);
    const { container } = board();
    const cols = container.querySelectorAll('.sig-col');
    const dead = cols[2];
    // The card really is in this column, so the name below is the one it inherits.
    expect(dead.querySelectorAll('.sig-card')).toHaveLength(1);
    expect(dead.getAttribute('role')).toBe('group');
    expect(groupName(dead)).toContain('INVALIDATED');
  });

  it('every column is labelled, so the fix is not an INVALIDATED special case', () => {
    seed([raw({ signal_id: 'SIG-A', status: 'ACTIVE' })]);
    const { container } = board();
    const cols = [...container.querySelectorAll('.sig-col')];
    expect(cols).toHaveLength(3);
    for (const col of cols) {
      expect(col.getAttribute('role')).toBe('group');
      // A dangling aria-labelledby is worse than none: it resolves to no name at all.
      expect(groupName(col)).not.toBeNull();
      expect(groupName(col)?.trim()).not.toBe('');
    }
  });

  it('the three labels are distinct, so the name actually identifies the column', () => {
    seed([raw()]);
    const { container } = board();
    const names = [...container.querySelectorAll('.sig-col')].map((c) => groupName(c));
    expect(new Set(names).size).toBe(3);
  });
});
