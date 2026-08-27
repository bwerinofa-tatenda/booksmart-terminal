/**
 * U5: the card must name WHO DECIDED to emit, and be readable as that rather than as a
 * model badge.
 *
 * Step 1 of U5 established that no new field is needed. `ai_provider` already IS the
 * decision source: `orchestrator.py:1659-1672` synthesises `micro_result` with
 * `provider="mech"` when the mechanical candidate built the signal (no LLM ran at all), and
 * on the other branch `micro_result` is the SIGNAL call, not the brief call, so it names the
 * signal's author either way. The brief's own provenance is the separate
 * `macro_provider` / `macro_model`.
 *
 * What was missing is that the value rendered as a bare unlabelled tag beside the model, so
 * `[11 AUG] [deepseek] [deepseek-v4-pro]` read as two model badges and answered a question
 * nobody was asking. These tests pin the label, and the absent state.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { EMPTY_RANGE } from './useSignalRange';
import { SignalBoard } from './SignalBoard';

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

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('card decision source', () => {
  it('a mech-decided signal names the mechanical decider, labelled', () => {
    seed(baseRaw({ ai_provider: 'mech', ai_model: 'mech-directive-v1' }));
    const { container } = board();
    const chip = container.querySelector('.sig-decider');
    expect(chip).not.toBeNull();
    // The label is what stops this reading as a model badge.
    expect(chip?.querySelector('.sig-decider-label')?.textContent).toBe('decided');
    expect(chip?.textContent).toContain('mech');
    // The model still renders, separately: it answers a different question.
    expect(container.textContent).toContain('mech-directive-v1');
  });

  it('an LLM-decided signal names the provider as the decider', () => {
    seed(baseRaw({ ai_provider: 'deepseek', ai_model: 'deepseek-v4-pro' }));
    const { container } = board();
    const chip = container.querySelector('.sig-decider');
    expect(chip?.querySelector('.sig-decider-label')?.textContent).toBe('decided');
    expect(chip?.textContent).toContain('deepseek');
  });

  it('the decider appears EXACTLY once, so it is not also rendered as a bare tag', () => {
    seed(baseRaw({ ai_provider: 'deepseek', ai_model: 'x' }));
    const { container } = board();
    const tags = [...container.querySelectorAll('.sig-tags .sig-tag')];
    const bare = tags.filter((t) => t.textContent === 'deepseek');
    expect(bare).toHaveLength(0);
    expect(container.querySelectorAll('.sig-decider')).toHaveLength(1);
  });

  // The defined absent state. A pre-field or malformed signal has no recorded decider, and
  // the two things it must NOT do are render an empty chip and guess "LLM".
  it('no recorded provider → NO decider chip at all, and no guess', () => {
    seed(baseRaw({ ai_provider: undefined, ai_model: undefined }));
    const { container } = board();
    expect(container.querySelectorAll('.sig-decider')).toHaveLength(0);
    expect(container.textContent?.toLowerCase()).not.toContain('decided');
    expect(container.textContent?.toLowerCase()).not.toContain('llm');
    // ...and the card itself still renders.
    expect(container.querySelector('.sig-levels')).not.toBeNull();
  });
});
