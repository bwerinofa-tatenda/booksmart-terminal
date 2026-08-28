/**
 * Signal lifecycle reducer (§5 P9 pins). CONFIRMATION→ACTIVE (only from WAITING),
 * INVALIDATION|STOP_HIT|REVERSED→INVALIDATED (terminal), TARGET_HIT→hit flag (+ HIT when
 * every target hit), unknown→warn+ignore.
 */

import { afterEach, describe, expect, it, vi } from 'vitest';
import { applySignalUpdate, type SignalCard, useSignalStore } from '../../store/signals';

function signal(over: Partial<SignalCard> = {}): SignalCard {
  return {
    signalId: 'a',
    instrument: 'GCQ6',
    signalType: 'LONG',
    confidence: 0.6,
    timestamp: 1_780_000_000,
    entryPrice: 2650,
    targets: [
      { label: 'T1', price: 2660, hit: false },
      { label: 'T2', price: 2670, hit: false },
    ],
    stopLoss: 2640,
    status: 'ACTIVE',
    biasReasoning: '',
    aiProvider: '',
    aiModel: '',
    hasEmissionDecision: false,
    emissionDecision: undefined,
    declaredConfidence: null,
    placementPath: undefined,
    episodeEmission: false,
    episodeType: null,
    confirmingAt: null,
    levelPrice: null,
    conviction: null,
    convictionThreshold: null,
    ...over,
  };
}

afterEach(() => {
  vi.restoreAllMocks();
  useSignalStore.setState({ byProduct: {} });
});

describe('applySignalUpdate (pinned reducer)', () => {
  it('CONFIRMATION → ACTIVE (from WAITING)', () => {
    const out = applySignalUpdate(signal({ status: 'WAITING' }), {
      signalId: 'a',
      updateType: 'CONFIRMATION',
      targetIndex: null,
    });
    expect(out.status).toBe('ACTIVE');
  });

  it('INVALIDATION and STOP_HIT → INVALIDATED', () => {
    expect(applySignalUpdate(signal(), { signalId: 'a', updateType: 'INVALIDATION', targetIndex: null }).status).toBe(
      'INVALIDATED',
    );
    expect(applySignalUpdate(signal(), { signalId: 'a', updateType: 'STOP_HIT', targetIndex: null }).status).toBe(
      'INVALIDATED',
    );
  });

  it('REVERSED → INVALIDATED (terminal; mirrors the backend opposing-emit invalidation)', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    const out = applySignalUpdate(signal({ status: 'ACTIVE' }), {
      signalId: 'a',
      updateType: 'REVERSED',
      targetIndex: null,
    });
    expect(out.status).toBe('INVALIDATED'); // moves out of ACTIVE; chart pin dimmed like INVALIDATED
    expect(warn).not.toHaveBeenCalled(); // REVERSED is a KNOWN update_type, not the warn default
  });

  it('CONFIRMATION only activates from WAITING — never resurrects a terminal card', () => {
    // A duplicate / reordered CONFIRMATION arriving after a HIT or INVALIDATED must be a no-op.
    const hit = signal({ status: 'HIT' });
    expect(applySignalUpdate(hit, { signalId: 'a', updateType: 'CONFIRMATION', targetIndex: null })).toBe(hit);
    const invalid = signal({ status: 'INVALIDATED' });
    expect(applySignalUpdate(invalid, { signalId: 'a', updateType: 'CONFIRMATION', targetIndex: null })).toBe(invalid);
    // An already-ACTIVE signal is left unchanged too (idempotent).
    const active = signal({ status: 'ACTIVE' });
    expect(applySignalUpdate(active, { signalId: 'a', updateType: 'CONFIRMATION', targetIndex: null })).toBe(active);
  });

  it('TARGET_HIT flips targets[index].hit immutably; status unchanged while others open', () => {
    const original = signal();
    const out = applySignalUpdate(original, { signalId: 'a', updateType: 'TARGET_HIT', targetIndex: 0 });
    expect(out.targets[0].hit).toBe(true);
    expect(out.targets[1].hit).toBe(false);
    expect(out.status).toBe('ACTIVE'); // not every target hit → unchanged
    expect(original.targets[0].hit).toBe(false); // immutable
  });

  it('TARGET_HIT on the last open target → status HIT (every target hit)', () => {
    const s = signal({ targets: [{ label: 'T1', price: 2660, hit: true }, { label: 'T2', price: 2670, hit: false }] });
    const out = applySignalUpdate(s, { signalId: 'a', updateType: 'TARGET_HIT', targetIndex: 1 });
    expect(out.targets.every((t) => t.hit)).toBe(true);
    expect(out.status).toBe('HIT');
  });

  it('out-of-range / null target index is a no-op', () => {
    const s = signal();
    expect(applySignalUpdate(s, { signalId: 'a', updateType: 'TARGET_HIT', targetIndex: 9 })).toBe(s);
    expect(applySignalUpdate(s, { signalId: 'a', updateType: 'TARGET_HIT', targetIndex: null })).toBe(s);
  });

  it('unknown update_type → warns + returns the signal unchanged', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    const s = signal();
    const out = applySignalUpdate(s, { signalId: 'a', updateType: 'MYSTERY', targetIndex: null });
    expect(out).toBe(s);
    expect(warn).toHaveBeenCalledOnce();
  });
});

describe('signal store actions', () => {
  it('loadInitial + upsertCreated key by product; applyUpdated hits only the match', () => {
    const st = useSignalStore.getState();
    st.loadInitial('gc', [signal({ signalId: 'a', timestamp: 1 }), signal({ signalId: 'b', timestamp: 2 })]);
    // newest-first
    expect(useSignalStore.getState().byProduct.gc?.map((s) => s.signalId)).toEqual(['b', 'a']);

    st.upsertCreated('gc', signal({ signalId: 'c', timestamp: 3 }));
    expect(useSignalStore.getState().byProduct.gc?.[0].signalId).toBe('c');

    st.applyUpdated('gc', { signalId: 'a', updateType: 'STOP_HIT', targetIndex: null });
    const gc = useSignalStore.getState().byProduct.gc ?? [];
    expect(gc.find((s) => s.signalId === 'a')?.status).toBe('INVALIDATED');
    expect(gc.find((s) => s.signalId === 'b')?.status).toBe('ACTIVE');
    expect(useSignalStore.getState().byProduct.nq).toBeUndefined(); // product isolation
  });

  it('upsertCreated replaces an existing signal by id (no duplicate)', () => {
    const st = useSignalStore.getState();
    st.upsertCreated('gc', signal({ signalId: 'a', confidence: 0.5, timestamp: 1 }));
    st.upsertCreated('gc', signal({ signalId: 'a', confidence: 0.9, timestamp: 1 }));
    const gc = useSignalStore.getState().byProduct.gc ?? [];
    expect(gc).toHaveLength(1);
    expect(gc[0].confidence).toBe(0.9);
  });

  it('loadInitial is authoritative — a reload REPLACES a stale in-store card by id (Fix 4)', () => {
    const st = useSignalStore.getState();
    // A card sits in the store (e.g. loaded before a product switch away), now STALE.
    st.loadInitial('gc', [signal({ signalId: 'a', status: 'ACTIVE', confidence: 0.5, timestamp: 10 })]);
    // Switch back → a fresh authoritative get_signal reload returns the SAME id, advanced.
    st.loadInitial('gc', [signal({ signalId: 'a', status: 'HIT', confidence: 0.9, timestamp: 10 })]);
    const gc = useSignalStore.getState().byProduct.gc ?? [];
    expect(gc).toHaveLength(1);
    expect(gc[0].status).toBe('HIT'); // incoming (authoritative) wins the id collision
    expect(gc[0].confidence).toBe(0.9);
  });

  it('loadInitial keeps a non-colliding existing card (union) while incoming wins collisions', () => {
    const st = useSignalStore.getState();
    st.loadInitial('gc', [signal({ signalId: 'a', status: 'ACTIVE', timestamp: 1 })]);
    st.loadInitial('gc', [signal({ signalId: 'b', status: 'HIT', timestamp: 2 })]);
    const ids = (useSignalStore.getState().byProduct.gc ?? []).map((s) => s.signalId);
    expect(new Set(ids)).toEqual(new Set(['a', 'b'])); // 'a' retained, 'b' added
  });
});
