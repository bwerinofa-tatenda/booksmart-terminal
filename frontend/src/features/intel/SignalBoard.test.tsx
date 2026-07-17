/**
 * SignalBoard card "▸ Decision" section (§5W2 P13). Asserts: a signal WITHOUT an
 * `emission_decision` renders NO Decision section (byte-identical vs the pre-P13 / P9
 * card); a signal WITH one gains an expandable section rendering the real-shape decision
 * (gates chips + tier badge + `declared X` when it differs); a malformed decision degrades
 * to "decision unavailable" (never a crash).
 */

import { afterEach, describe, expect, it } from 'vitest';
import { fireEvent } from '@testing-library/react';
import { useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { SignalBoard } from './SignalBoard';

const REAL_DECISION = {
  emit: true,
  final_tier: 'MEDIUM',
  net: 4.5,
  gates: { H1: 'PASS', H2: 'PASS', H3: 'PASS', H4: 'PASS', B1: 'PASS' },
  components: { E1: 3, E3: 1.5, E4: 0.5, P1: -0.5, P2: 0, TRANSITION_ALIGN: 0, FRESH_FLOW: 0, UOA_CONFIRM: 0 },
  primary_reason: null,
  mode: 'enforce',
};

function baseRaw(extra: Record<string, unknown> = {}): Record<string, unknown> {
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
    ai_provider: 'anthropic',
    ai_model: 'claude',
    ...extra,
  };
}

function seed(raw: Record<string, unknown>) {
  const card = parseSignalCard(raw);
  if (card === null) throw new Error('parseSignalCard returned null');
  useSignalStore.setState({ byProduct: { gc: [card] } });
}

function board() {
  return renderShell(<SignalBoard product="gc" events={new Map()} decimals={1} />, {
    ds: createFakeDataSource(),
  });
}

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('card Decision section', () => {
  it('absent emission_decision → NO Decision section (byte-identical card)', () => {
    seed(baseRaw());
    const { container } = board();
    expect(container.querySelectorAll('.sig-decision-toggle')).toHaveLength(0);
    expect(container.querySelector('.dec-panel')).toBeNull();
    // the rest of the card still renders (levels / targets / tags)
    expect(container.querySelector('.sig-levels')).not.toBeNull();
    expect(container.innerHTML).not.toContain('dec-');
  });

  it('present emission_decision → expandable section renders the real-shape decision', () => {
    seed(baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'HIGH' }));
    const { container } = board();
    const toggle = container.querySelector('.sig-decision-toggle') as HTMLButtonElement;
    expect(toggle).not.toBeNull();
    // collapsed by default — panel not shown yet
    expect(container.querySelector('.dec-panel')).toBeNull();
    fireEvent.click(toggle);
    const panel = container.querySelector('.dec-panel');
    expect(panel).not.toBeNull();
    // 5 gate chips H1..B1
    expect(panel?.querySelectorAll('.dec-gate')).toHaveLength(5);
    // component bars present
    expect(panel?.querySelectorAll('.dec-comp').length ?? 0).toBeGreaterThan(0);
    // final tier badge + declared annotation (declared HIGH differs from final MEDIUM)
    expect(panel?.textContent).toContain('MEDIUM');
    expect(panel?.textContent).toContain('declared HIGH');
  });

  it('declared == final tier → no declared annotation', () => {
    seed(baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'MEDIUM' }));
    const { container } = board();
    fireEvent.click(container.querySelector('.sig-decision-toggle') as HTMLButtonElement);
    expect(container.querySelector('.dec-panel')?.textContent).not.toContain('declared');
  });

  it('malformed emission_decision → "decision unavailable" (no crash)', () => {
    seed(baseRaw({ emission_decision: 42 }));
    const { container } = board();
    // the KEY is present → the section renders; the value is malformed → degraded row
    fireEvent.click(container.querySelector('.sig-decision-toggle') as HTMLButtonElement);
    expect(container.querySelector('.dec-unavailable')).not.toBeNull();
    expect(container.querySelector('.dec-gates')).toBeNull();
  });

  it('live SIGNAL_CREATED carrying emission_decision → Decision section renders (no refetch)', () => {
    // A live frame IS the serializer's full-branch output; FIX 1 makes that branch forward
    // the emission-decision keys, so a live-emitted signal renders its Decision section
    // straight off the frame via the store's `upsertCreated` reducer — there is NO get_signal
    // refetch path, so without the passthrough the section would never appear all session.
    const liveFrame = baseRaw({ emission_decision: REAL_DECISION, declared_confidence: 'HIGH' });
    const card = parseSignalCard(liveFrame);
    if (card === null) throw new Error('parseSignalCard returned null');
    useSignalStore.getState().upsertCreated('gc', card);
    const { container } = board();
    const toggle = container.querySelector('.sig-decision-toggle') as HTMLButtonElement;
    expect(toggle).not.toBeNull();
    fireEvent.click(toggle);
    const panel = container.querySelector('.dec-panel');
    expect(panel).not.toBeNull();
    expect(panel?.querySelectorAll('.dec-gate')).toHaveLength(5);
    expect(panel?.textContent).toContain('declared HIGH');
  });
});
