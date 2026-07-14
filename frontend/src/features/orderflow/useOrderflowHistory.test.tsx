import { describe, expect, it } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import type { ReactNode } from 'react';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource, Unsubscribe } from '../../services/datasource/DataSource';
import type { ContractEventType } from '../../types/events';
import { computeStats } from './orderflowStats';
import { useOrderflowHistory } from './useOrderflowHistory';

/** DS that pages `large_trades` (cursor `ts`) across two pages + a fixed
 *  `level_reactions` page; every other domain is empty. */
class HistDS implements DataSource {
  requests: { action: string; params?: Record<string, unknown> }[] = [];
  subscribe(): Unsubscribe {
    return () => undefined;
  }
  request<T = unknown>(_p: unknown, action: string, params?: Record<string, unknown>): Promise<T> {
    this.requests.push({ action, params });
    if (action !== 'get_history') return Promise.resolve({} as T);
    const domain = params?.domain;
    const before = Number(params?.before);
    if (domain === 'large_trades') {
      if (before > 1999) {
        const rows = Array.from({ length: 1000 }, (_, i) => ({
          ts: 1000 + i, price: 2650, volume: 50, side: 'BUY', threshold: 30, trade_id: `LT${i}`,
        }));
        return Promise.resolve({ instrument: 'GCQ6', rows } as T);
      }
      return Promise.resolve({ instrument: 'GCQ6', rows: [] } as T);
    }
    if (domain === 'level_reactions') {
      // Honor `before` (strictly-older paging) so the second page terminates.
      const all = [
        { ts: 900, level_price: 2650, state: 'S1_CONFIRMED', tier: 'A', kind: 'TEST', outcome: 'HELD', naked: false },
        { ts: 901, level_price: 2651, state: 'S2_CONFIRMED', tier: 'B', kind: 'BREAK', outcome: null, naked: false },
        { ts: 902, level_price: 2652, state: 'APPROACH', tier: 'C', kind: 'TEST', outcome: null, naked: false },
      ];
      return Promise.resolve({ instrument: 'GCQ6', rows: all.filter((r) => r.ts < before) } as T);
    }
    return Promise.resolve({ instrument: 'GCQ6', rows: [] } as T);
  }
  replaceTopics(_p: unknown, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    return Promise.resolve(topics);
  }
  connectionState(): ConnectionSnapshot {
    return { state: 'connected', since: 0, topics: [], lastError: null };
  }
  destroy(): void {}
}

describe('useOrderflowHistory — per-domain cursor paging + stats', () => {
  it('pages large_trades by `ts`, merges level_reactions, and derives stats', async () => {
    const ds = new HistDS();
    const wrapper = ({ children }: { children: ReactNode }) => (
      <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
    );
    const { result } = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper });

    await waitFor(() => {
      expect(result.current.status).toBe('done');
    });

    // 1000 large trades + 3 level reactions
    expect(result.current.rows.length).toBe(1003);

    // second large_trades page used before = oldest `ts` (1000) → proves cursor 'ts'
    const ltBefores = ds.requests
      .filter((r) => r.params?.domain === 'large_trades')
      .map((r) => r.params?.before);
    expect(ltBefores).toContain(1000);

    const stats = computeStats(result.current.rows);
    expect(stats.held).toBe(1);
    expect(stats.broken).toBe(1);
    expect(stats.ltCount).toBe(1000);
    expect(stats.total).toBe(1003);
  });

  it('coerces ISO history-row ts → epoch (rows normalize + tiles populate + cursor advances)', async () => {
    // The REAL backend serializes history-row `ts` as ISO strings; the number-only
    // normalizer would drop every row without coercion (§5 P6 review). Two pages of
    // `large_trades` with ISO `ts` — page 2 must be requested with a NUMERIC `before`
    // (proves the ISO cursor was coerced to epoch, not read as NaN).
    const isoAt = (s: number) => new Date(s * 1000).toISOString();
    class ISODS implements DataSource {
      requests: { action: string; params?: Record<string, unknown> }[] = [];
      subscribe(): Unsubscribe {
        return () => undefined;
      }
      request<T = unknown>(_p: unknown, action: string, params?: Record<string, unknown>): Promise<T> {
        this.requests.push({ action, params });
        if (action !== 'get_history' || params?.domain !== 'large_trades') {
          return Promise.resolve({ instrument: 'GCQ6', rows: [] } as T);
        }
        const before = Number(params?.before);
        const rows =
          before > 2500
            ? [2000, 2001, 2002].map((s) => ({
                ts: isoAt(s), price: 2650, volume: 50, side: 'BUY', threshold: 30, trade_id: `LT${s}`,
              }))
            : []; // page 2: before === coerced oldest (2000) ≤ 2500 → terminal
        return Promise.resolve({ instrument: 'GCQ6', rows } as T);
      }
      replaceTopics(_p: unknown, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
        return Promise.resolve(topics);
      }
      connectionState(): ConnectionSnapshot {
        return { state: 'connected', since: 0, topics: [], lastError: null };
      }
      destroy(): void {}
    }
    const ds = new ISODS();
    const wrapper = ({ children }: { children: ReactNode }) => (
      <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
    );
    const { result } = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper });

    await waitFor(() => expect(result.current.status).toBe('done'));

    // rows normalized (ISO rows would be dropped by the number-only guard without coercion)
    expect(result.current.rows.length).toBe(3);
    expect(result.current.rows.map((r) => r.ts).sort((a, b) => a - b)).toEqual([2000, 2001, 2002]);

    // page 2 paged on the coerced NUMERIC cursor (2000), not on a NaN/ISO cursor
    const ltBefores = ds.requests
      .filter((r) => r.params?.domain === 'large_trades')
      .map((r) => r.params?.before);
    expect(ltBefores).toContain(2000);

    // tiles populate from the normalized rows
    expect(computeStats(result.current.rows).ltCount).toBe(3);
  });

  it('is idle when disabled', async () => {
    const ds = new HistDS();
    const wrapper = ({ children }: { children: ReactNode }) => (
      <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
    );
    const { result } = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, false), { wrapper });
    expect(result.current.status).toBe('idle');
    expect(ds.requests.length).toBe(0);
  });
});
