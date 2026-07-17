/**
 * `useRegimeTransitions` (§5W2 P14) — the #m-regime-transitions data plane. Asserts the LIVE
 * 24h hydrate (domain `regime_transitions`, ISO `created_at` coerced to epoch), the live
 * REGIME_TRANSITION append + STANDARD dedup guard (a duplicate frame, and a frame that
 * duplicates a hydrated transition, are both dropped), the DISTINCT error state, and that
 * RANGE mode pages via the shared history pager (no live).
 */

import type { ReactNode } from 'react';
import { act, renderHook, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource } from '../../test/shellHarness';
import type { TimeContext } from '../../components/RangePicker';
import { useRegimeTransitions } from './useRegimeTransitions';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();
const LIVE: TimeContext = { mode: 'LIVE' };

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

function row(epoch: number, over: Partial<Record<string, unknown>> = {}): Record<string, unknown> {
  return {
    created_at: ISO(epoch),
    axis: 'PRICE',
    window: '15m',
    previous_label: 'BALANCED',
    new_label: 'DRIFT_UP',
    kind: 'ONSET',
    magnitude: 3.0,
    vol_regime: 'ELEVATED',
    window_fill_pct: 0.9,
    confirmed_minutes: 3,
    grade: 'WATCH',
    conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: true, C4_BRIEF: false, grade: 'WATCH' }),
    advisory_sent: false,
    ...over,
  };
}

describe('useRegimeTransitions — LIVE hydrate + append', () => {
  it('hydrates regime_transitions with cursor created_at (ISO→epoch), status done', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [row(1_780_000_000)] });
    const { result } = renderHook(() => useRegimeTransitions('gc', LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const req = ds.requests.find((r) => r.action === 'get_history');
    expect(req?.params?.domain).toBe('regime_transitions');
    expect(result.current.rows).toHaveLength(1);
    expect(result.current.rows[0].createdAt).toBe(1_780_000_000); // ISO coerced to epoch
    expect(result.current.rows[0].direction).toBe('UP');
  });

  it('a live REGIME_TRANSITION frame appends (coerced), and a duplicate is DEDUPED', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [] });
    const { result } = renderHook(() => useRegimeTransitions('gc', LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    // First frame (a new transition) appends.
    act(() => {
      ds.emit('gc', 'REGIME_TRANSITION', {
        eventType: 'REGIME_TRANSITION',
        ...row(1_780_000_600, { new_label: 'TRENDING_DOWN', kind: 'REVERSAL', previous_label: 'TRENDING_UP' }),
      });
    });
    await waitFor(() => expect(result.current.rows).toHaveLength(1));
    expect(result.current.rows[0].createdAt).toBe(1_780_000_600); // ISO frame coerced
    expect(result.current.rows[0].kind).toBe('REVERSAL');
    // The SAME transition again (same created_at/axis/window/edge) is dropped.
    act(() => {
      ds.emit('gc', 'REGIME_TRANSITION', {
        eventType: 'REGIME_TRANSITION',
        ...row(1_780_000_600, { new_label: 'TRENDING_DOWN', kind: 'REVERSAL', previous_label: 'TRENDING_UP' }),
      });
    });
    await new Promise((r) => setTimeout(r, 0));
    expect(result.current.rows).toHaveLength(1);
  });

  it('a live frame duplicating a HYDRATED transition is dropped (hydrated advisory_sent wins)', async () => {
    const ds = createFakeDataSource();
    // Hydrated row carries advisory_sent=true (the persisted send decision).
    ds.setReply('get_history', { instrument: 'GC', rows: [row(1_780_000_000, { advisory_sent: true })] });
    const { result } = renderHook(() => useRegimeTransitions('gc', LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.rows).toHaveLength(1));
    expect(result.current.rows[0].advisorySent).toBe(true);
    // A live frame for the SAME transition (advisory_sent=false, the read-only bridge default).
    act(() => {
      ds.emit('gc', 'REGIME_TRANSITION', { eventType: 'REGIME_TRANSITION', ...row(1_780_000_000, { advisory_sent: false }) });
    });
    await new Promise((r) => setTimeout(r, 0));
    // Still ONE row, and it keeps the hydrated advisory_sent=true (not clobbered to false).
    expect(result.current.rows).toHaveLength(1);
    expect(result.current.rows[0].advisorySent).toBe(true);
  });

  it('a rejected hydrate → status error (DISTINCT from empty)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('ws cold start')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { result } = renderHook(() => useRegimeTransitions('gc', LIVE), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.rows).toHaveLength(0);
  });
});

describe('useRegimeTransitions — RANGE mode pages via the shared history pager', () => {
  it('returns the paged rows (no live) for a RANGE context', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GC',
      rows: [row(1_779_990_000, { kind: 'ESCALATION', new_label: 'TRENDING_UP', previous_label: 'DRIFT_UP', grade: null, conjunction_json: null }),
             row(1_779_995_000)],
    });
    const ctx: TimeContext = {
      mode: 'RANGE',
      start: new Date(1_779_900_000 * 1000),
      end: new Date(1_780_000_000 * 1000),
    };
    const { result } = renderHook(() => useRegimeTransitions('gc', ctx), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows.length).toBe(2);
    // ascending by createdAt
    expect(result.current.rows[0].createdAt).toBe(1_779_990_000);
    const req = ds.requests.find((r) => r.action === 'get_history');
    expect(req?.params?.domain).toBe('regime_transitions');
  });
});
