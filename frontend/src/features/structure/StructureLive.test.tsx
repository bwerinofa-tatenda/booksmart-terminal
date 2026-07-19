import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { createFakeDataSource } from '../../test/shellHarness';
import type { SessionSpec } from '../../types/hello';
import { useStructureLive } from './useStructureLive';

// STABLE empty sessions ref — an inline `[]` re-runs the sessions-dep effect every
// render (its `tick()` sets state → new `[]` → re-render → infinite loop).
const NO_SESSIONS: readonly SessionSpec[] = [];

function wrapper(ds: ReturnType<typeof createFakeDataSource>) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

function reactionRow(price: number, state: string, ts: number) {
  return { ts, level_price: price, tier: 'A', kind: 'support', state, outcome: null, naked: false };
}
function liveReaction(price: number, state: string, ts: number) {
  return { eventType: 'LEVEL_REACTION', level_price: price, tier: 'A', kind: 'support', state, outcome: null, naked: false, ts };
}
const byLevel = (rs: readonly { levelPrice: number; state: string }[]) =>
  Object.fromEntries(rs.map((r) => [r.levelPrice, r.state]));

describe('useStructureLive — level-reaction seed (round-3 FIX 4b)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
    });

  it('reaction seed fills only absent levels and live replaces by level price', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('level_reactions', {
      rows: [reactionRow(2650, 'SEED_2650', 100), reactionRow(2640, 'SEED_2640', 200)],
    });
    const { result } = renderHook(() => useStructureLive('gc', NO_SESSIONS), { wrapper: wrapper(ds) });

    // A live reaction for 2650 arrives BEFORE the seed reply lands.
    act(() => ds.emit('gc', 'LEVEL_REACTION', liveReaction(2650, 'LIVE_2650', 300)));
    await flush();

    let map = byLevel(result.current.reactions);
    expect(map[2650]).toBe('LIVE_2650'); // seed did NOT overwrite the live level
    expect(map[2640]).toBe('SEED_2640'); // absent level filled from the seed

    // A later live reaction replaces the seed by level price (live-always-wins).
    act(() => ds.emit('gc', 'LEVEL_REACTION', liveReaction(2640, 'LIVE_2640', 400)));
    map = byLevel(result.current.reactions);
    expect(map[2640]).toBe('LIVE_2640');
    expect(map[2650]).toBe('LIVE_2650');
  });
});
