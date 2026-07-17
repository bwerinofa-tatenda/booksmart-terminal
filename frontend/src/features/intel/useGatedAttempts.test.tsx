/**
 * `useGatedAttempts` (§5W2 P13) — the #m-gated data plane. Asserts the outcome-filtered
 * request, the ISO `created_at` coercion + newest-first mapping, the malformed decision_json
 * guard, and the DISTINCT loading/error/empty/truncated states (the P12 F3 lesson).
 */

import type { ReactNode } from 'react';
import { act, renderHook, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource } from '../../test/shellHarness';
import { useGatedAttempts } from './useGatedAttempts';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

function gatedRow(epoch: number, net: number, gate: string, side = 'SHORT'): Record<string, unknown> {
  return {
    created_at: ISO(epoch),
    outcome: 'GATED',
    signal_id: null,
    signal_type: side,
    confidence: 'LOW',
    failed_gate: gate,
    veto_reason: null,
    bias_status: 'HOLDS',
    suppressed_duplicate: false,
    decision_json: JSON.stringify({
      emit: false, final_tier: 'LOW', net,
      gates: { H1: 'PASS', H2: 'PASS', H3: gate === 'H3_ENTRY_FAR' ? 'FAIL' : 'PASS', H4: 'PASS', B1: 'PASS' },
      components: { E1: 1, E3: 0, E4: 0, P1: 0, P2: 0 },
      primary_reason: gate, mode: 'enforce',
    }),
  };
}

describe('useGatedAttempts', () => {
  it('requests signal_attempts with params.outcome="GATED", cursor created_at', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [gatedRow(1_780_000_000, 1.0, 'SCORE_BELOW_FLOOR')] });
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const req = ds.requests.find((r) => r.action === 'get_history');
    expect(req?.params?.domain).toBe('signal_attempts');
    expect((req?.params?.params as Record<string, unknown>)?.outcome).toBe('GATED');
  });

  it('coerces the ISO created_at and returns attempts newest-first with parsed net', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [
        gatedRow(1_780_000_000, 0.5, 'H3_ENTRY_FAR'), // older
        gatedRow(1_780_000_600, 1.8, 'SCORE_BELOW_FLOOR'), // newer
      ],
    });
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.attempts.length).toBe(2));
    expect(result.current.attempts[0].createdAt).toBe(1_780_000_600); // newest-first
    expect(result.current.attempts[0].net).toBe(1.8);
    expect(result.current.attempts[0].failedGate).toBe('SCORE_BELOW_FLOOR');
    expect(result.current.attempts[1].decision).not.toBeNull();
  });

  it('a malformed decision_json degrades to decision null (never throws)', async () => {
    const ds = createFakeDataSource();
    const row = { ...gatedRow(1_780_000_000, 1, 'H4_GEOMETRY'), decision_json: 'not json {' };
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [row] });
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.attempts.length).toBe(1));
    expect(result.current.attempts[0].decision).toBeNull();
    expect(result.current.attempts[0].net).toBeNull();
    expect(result.current.attempts[0].failedGate).toBe('H4_GEOMETRY'); // still readable
  });

  it('empty rows → status done + empty attempts (NOT error)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [] });
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.attempts).toHaveLength(0);
    expect(result.current.truncated).toBe(false);
  });

  it('a full page marks truncated', async () => {
    const ds = createFakeDataSource();
    const rows = Array.from({ length: 100 }, (_, i) => gatedRow(1_780_000_000 + i, 1, 'SCORE_BELOW_FLOOR'));
    ds.setReply('get_history', { instrument: 'GCQ6', rows });
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
  });

  it('periodically soft-refetches ONLY while expanded (FIX 3), cleared on collapse', async () => {
    vi.useFakeTimers();
    try {
      const ds = createFakeDataSource();
      ds.setReply('get_history', { instrument: 'GCQ6', rows: [gatedRow(1_780_000_000, 1, 'H4_GEOMETRY')] });
      const countHistory = () => ds.requests.filter((r) => r.action === 'get_history').length;
      const { rerender } = renderHook(({ e }: { e: boolean }) => useGatedAttempts('gc', e), {
        wrapper: wrapper(ds),
        initialProps: { e: true },
      });
      // Initial connection-gated hydrate fired synchronously on mount.
      const initial = countHistory();
      expect(initial).toBeGreaterThanOrEqual(1);
      // One 60s interval tick → exactly one more soft-refetch.
      await act(async () => {
        await vi.advanceTimersByTimeAsync(60_000);
      });
      expect(countHistory()).toBe(initial + 1);
      // Collapse → the interval is cleared; advancing time makes NO further requests.
      rerender({ e: false });
      const afterCollapse = countHistory();
      await act(async () => {
        await vi.advanceTimersByTimeAsync(180_000);
      });
      expect(countHistory()).toBe(afterCollapse);
    } finally {
      vi.useRealTimers();
    }
  });

  it('a rejected request → status error (DISTINCT from empty)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('ws cold start')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { result } = renderHook(() => useGatedAttempts('gc'), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.attempts).toHaveLength(0);
  });
});
