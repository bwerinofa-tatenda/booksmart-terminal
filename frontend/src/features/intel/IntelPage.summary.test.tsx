/**
 * IntelPage summary-strip parity (final-review Fix 2). The strip's ACTIVE count + LAST OUTCOME
 * must agree with the SignalBoard buckets: both now route through the shared `derivedStatus`,
 * so an all-targets-hit signal the backend still persists as status=ACTIVE reads as HIT
 * (excluded from ACTIVE, surfaced as the last outcome) instead of the strip reading the raw
 * ACTIVE status (counting it live and omitting it from LAST OUTCOME) while the board shows HIT.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { IntelPage } from './IntelPage';

/** Seed one signal whose every target is hit but whose wire status is still ACTIVE. */
function seedAllTargetsHitStaleActive() {
  const card = parseSignalCard({
    signal_id: 'SIG-1',
    instrument: 'GCQ6',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: 2650,
    targets: [{ label: 'T1', price: 2660, hit: true }], // every target hit…
    stop_loss: 2645,
    status: 'ACTIVE', // …but the backend never flipped the wire status off ACTIVE
    bias_reasoning: '',
    ai_provider: 'anthropic',
    ai_model: 'claude',
  });
  if (card === null) throw new Error('parseSignalCard returned null');
  useSignalStore.setState({ byProduct: { gc: [card] } });
}

/** A strip Chip's value with its `k` label stripped ("ACTIVE0" → "0"). */
function chipValue(container: HTMLElement, key: string): string {
  const chip = Array.from(container.querySelectorAll('.chip')).find(
    (c) => c.querySelector('.k')?.textContent === key,
  );
  if (!chip) throw new Error(`chip "${key}" not found`);
  return (chip.textContent ?? '').replace(key, '');
}

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('IntelPage summary strip — derived-status parity with the board', () => {
  it('an all-targets-hit stale-ACTIVE signal reads HIT: ACTIVE count 0, LAST OUTCOME HIT', async () => {
    seedAllTargetsHitStaleActive();
    const { container } = renderShell(<IntelPage />, {
      ds: createFakeDataSource(),
      product: { active: 'gc', section: 'intel' },
    });
    // Flush the child hooks' get_history microtasks (briefs / events / gated) inside act.
    await act(async () => {});

    expect(chipValue(container, 'ACTIVE')).toBe('0'); // derived HIT → excluded from ACTIVE
    expect(chipValue(container, 'LAST OUTCOME')).toBe('HIT'); // surfaced as the terminal outcome
  });
});
