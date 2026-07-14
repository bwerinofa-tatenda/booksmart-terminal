import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { renderHook, waitFor } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { DataSource } from '../../services/datasource/DataSource';
import type { TimeContext } from '../../components/RangePicker';
import { createFakeDataSource } from '../../test/shellHarness';
import { useRangeHistory } from './useRangeHistory';

/** DataSource that pages a synthetic `timestamp` series, capping each response at
 *  2 rows (simulating server pages) so the hook must page more than once. */
function makePagingDS(series: number[]): DataSource {
  return {
    subscribe: () => () => {},
    request: (<T,>(_p: unknown, action: string, params?: Record<string, unknown>) => {
      if (action !== 'get_history') return Promise.resolve({} as T);
      const before = Number(params?.before);
      const since = typeof params?.since === 'number' ? params.since : -Infinity;
      let rows = series.filter((ts) => ts < before && ts >= since);
      if (rows.length > 2) rows = rows.slice(rows.length - 2); // newest 2 (ascending)
      return Promise.resolve({ instrument: 'GC', rows: rows.map((ts) => ({ timestamp: ts })) } as T);
    }) as DataSource['request'],
    replaceTopics: () => Promise.resolve([]),
    connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
    destroy: () => {},
  };
}

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

const range = (startS: number, endS: number): TimeContext => ({
  mode: 'RANGE',
  start: new Date(startS * 1000),
  end: new Date(endS * 1000),
});

describe('useRangeHistory', () => {
  it('is idle in LIVE mode (no fetch)', () => {
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', { mode: 'LIVE' }), {
      wrapper: wrapper(makePagingDS([100, 200])),
    });
    expect(result.current.status).toBe('idle');
    expect(result.current.rows).toEqual([]);
  });

  it('pages older until empty, accumulating rows ascending', async () => {
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(0, 1000)), {
      wrapper: wrapper(makePagingDS([100, 200, 300, 400, 500])),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows.map((r) => r.timestamp)).toEqual([100, 200, 300, 400, 500]);
    expect(result.current.truncated).toBe(false);
  });

  it('coerces ISO history-row timestamps → epoch (real-backend RANGE shape, P5/P6 shared path)', async () => {
    // The real backend serializes `timestamp` as ISO; the TS column + cumsum + `before`
    // cursor are number-only, so without coercion the RANGE detail is dead (§5 P6 review).
    const isoAt = (s: number) => new Date(s * 1000).toISOString();
    const ds: DataSource = {
      subscribe: () => () => {},
      request: (<T,>(_p: unknown, action: string, params?: Record<string, unknown>) => {
        if (action !== 'get_history') return Promise.resolve({} as T);
        const before = Number(params?.before);
        const since = typeof params?.since === 'number' ? params.since : -Infinity;
        let rows = [100, 200, 300].filter((ts) => ts < before && ts >= since);
        if (rows.length > 2) rows = rows.slice(rows.length - 2); // force multi-page
        return Promise.resolve({ instrument: 'GC', rows: rows.map((ts) => ({ timestamp: isoAt(ts) })) } as T);
      }) as DataSource['request'],
      replaceTopics: () => Promise.resolve([]),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(0, 1000)), {
      wrapper: wrapper(ds),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    // All three coerced to numeric epoch (ISO ts would break paging after page 1 AND
    // render "—"): proves both coercion and cursor advance across ISO pages.
    expect(result.current.rows.map((r) => r.timestamp)).toEqual([100, 200, 300]);
  });

  it('respects the `since` lower bound', async () => {
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(250, 1000)), {
      wrapper: wrapper(makePagingDS([100, 200, 300, 400, 500])),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows.map((r) => r.timestamp)).toEqual([300, 400, 500]);
  });

  // Fix A: extraParams threads the server-side delta TF filter (params.timeframes).
  it('threads extraParams into the get_history payload (delta TF filter)', async () => {
    const ds = createFakeDataSource();
    renderHook(
      () => useRangeHistory('gc', 'delta', range(0, 1000), { params: { timeframes: ['5m'] } }),
      { wrapper: wrapper(ds) },
    );
    await waitFor(() => expect(ds.requests.length).toBeGreaterThanOrEqual(1));
    const payload = ds.requests[0].params as Record<string, unknown>;
    expect(payload.domain).toBe('delta');
    expect(payload.params).toEqual({ timeframes: ['5m'] });
  });

  it('re-pages when the TF filter changes (extraParams in effect deps)', async () => {
    const ds = createFakeDataSource();
    const { rerender } = renderHook(
      ({ tf }: { tf: string }) =>
        useRangeHistory('gc', 'delta', range(0, 1000), { params: { timeframes: [tf] } }),
      { wrapper: wrapper(ds), initialProps: { tf: '5m' } },
    );
    await waitFor(() => expect(ds.requests.length).toBeGreaterThanOrEqual(1));
    const afterFirst = ds.requests.length;
    expect((ds.requests[afterFirst - 1].params as Record<string, unknown>).params).toEqual({
      timeframes: ['5m'],
    });

    rerender({ tf: '15m' });
    await waitFor(() => expect(ds.requests.length).toBeGreaterThan(afterFirst));
    const last = ds.requests[ds.requests.length - 1].params as Record<string, unknown>;
    expect(last.params).toEqual({ timeframes: ['15m'] });
  });

  it('omits `params` when extraParams is not passed (svi byte-identity)', async () => {
    const ds = createFakeDataSource();
    renderHook(() => useRangeHistory('gc', 'svi', range(0, 1000)), { wrapper: wrapper(ds) });
    await waitFor(() => expect(ds.requests.length).toBeGreaterThanOrEqual(1));
    const payload = ds.requests[0].params as Record<string, unknown>;
    expect(Object.keys(payload).sort()).toEqual(['before', 'domain', 'limit', 'since']);
    expect(payload.domain).toBe('svi');
  });
});
