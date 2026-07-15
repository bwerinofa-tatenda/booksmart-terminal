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

/** DS modeling the REAL backend: `before` truncates to INTEGER seconds and rows are
 *  filtered STRICTLY-before that whole second, newest `pageCap` returned ascending
 *  with an ISO `timestamp`. Sub-second timestamps + a small page cap reproduce the
 *  multi-page boundary the whole-second single-page mock hid. */
function flowMicroDS(series: { trueTs: number; delta: number }[], pageCap: number): DataSource {
  return {
    subscribe: () => () => {},
    request: (<T,>(_p: unknown, action: string, params?: Record<string, unknown>) => {
      if (action !== 'get_history') return Promise.resolve({} as T);
      const before = Math.floor(Number(params?.before)); // backend int(before)
      const since = typeof params?.since === 'number' ? params.since : -Infinity;
      let rows = series.filter((r) => r.trueTs < before && r.trueTs >= since).sort((a, b) => a.trueTs - b.trueTs);
      if (rows.length > pageCap) rows = rows.slice(rows.length - pageCap);
      return Promise.resolve({
        instrument: 'GC',
        rows: rows.map((r) => ({ timestamp: new Date(r.trueTs * 1000).toISOString(), delta: r.delta, timeframe: '5m' })),
      } as T);
    }) as DataSource['request'],
    replaceTopics: () => Promise.resolve([]),
    connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
    destroy: () => {},
  };
}

/** DS modeling the REAL `level_reactions` history shape: rows serialize their cursor
 *  as an ISO `ts` field (backend `normalize_level_reaction_history`), NOT `timestamp`.
 *  Same integer-second `before` truncation + small page cap as `flowMicroDS` so paging
 *  MUST advance past page 1 — the shape the single-page 240-row mock hides. */
function reactionTsDS(series: { trueTs: number; outcome: string }[], pageCap: number): DataSource {
  return {
    subscribe: () => () => {},
    request: (<T,>(_p: unknown, action: string, params?: Record<string, unknown>) => {
      if (action !== 'get_history') return Promise.resolve({} as T);
      const before = Math.floor(Number(params?.before)); // backend int(before)
      const since = typeof params?.since === 'number' ? params.since : -Infinity;
      let rows = series.filter((r) => r.trueTs < before && r.trueTs >= since).sort((a, b) => a.trueTs - b.trueTs);
      if (rows.length > pageCap) rows = rows.slice(rows.length - pageCap);
      return Promise.resolve({
        instrument: 'GC',
        rows: rows.map((r) => ({ ts: new Date(r.trueTs * 1000).toISOString(), outcome: r.outcome })),
      } as T);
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

  // ── Fix 1 (MAJOR): sub-second, multi-page paging → cumsum integrity ──
  it('sub-second multi-page: no skip, no dup → cumsum not double-counted', async () => {
    // page-1 oldest 1000.4 has a same-second-older sibling 1000.1: the old whole-second
    // cursor either skipped it (rounds down) or re-fetched the boundary (double-counts
    // the DeltaRange cumsum). Each second holds fewer rows than the page cap, so the
    // `floor(oldest)+1` over-fetch drains cleanly and dedup drops the boundary re-fetch.
    const series = [
      { trueTs: 998.5, delta: 1 },
      { trueTs: 1000.1, delta: 2 },
      { trueTs: 1000.4, delta: 3 },
      { trueTs: 1001.7, delta: 4 },
      { trueTs: 1002.2, delta: 5 },
    ];
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(0, 1010)), {
      wrapper: wrapper(flowMicroDS(series, 3)),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows.length).toBe(5); // nothing skipped, nothing duplicated
    const sum = result.current.rows.reduce((acc, r) => acc + (r.delta as number), 0);
    expect(sum).toBe(15); // 1+2+3+4+5 — a duplicated boundary row would inflate this
  });

  // ── Fix 2 (MAJOR): truncation keys on 5 non-empty pages, NOT count-full pages ──
  it('flags truncated after five short (byte-trimmed) non-empty pages', async () => {
    // The real 240 KiB byte budget trims wide-row pages below PAGE_LIMIT, so a page is
    // never count-full; truncation must key on "five non-empty pages consumed".
    const series = Array.from({ length: 100 }, (_, i) => ({ trueTs: 1000 - i * 10, delta: i }));
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(0, 2000)), {
      wrapper: wrapper(flowMicroDS(series, 3)),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
  });

  // ── P7 MAJOR: cursorField='ts' pages the `level_reactions` domain (wire cursor `ts`) ──
  it('cursorField "ts" pages across >1 page of ISO level_reactions rows (page 2+ fetched, rows accumulate)', async () => {
    // level_reactions history serializes its cursor as `ts` (not `timestamp`); with a
    // page cap of 2 the hook MUST derive the next `before` from `ts` and fetch pages 2+.
    const series = [
      { trueTs: 100.2, outcome: 'S1' },
      { trueTs: 200.4, outcome: 'S2' },
      { trueTs: 300.7, outcome: 'S3' },
      { trueTs: 400.1, outcome: 'S4' },
      { trueTs: 500.9, outcome: 'S5' },
    ];
    const { result } = renderHook(
      () => useRangeHistory('gc', 'level_reactions', range(0, 1000), undefined, 'ts'),
      { wrapper: wrapper(reactionTsDS(series, 2)) },
    );
    await waitFor(() => expect(result.current.status).toBe('done'));
    // A null cursor after page 1 (the bug) would strand this at the newest 2 rows.
    expect(result.current.rows.length).toBe(5);
    expect(result.current.rows.map((r) => r.outcome)).toEqual(['S1', 'S2', 'S3', 'S4', 'S5']);
    expect(result.current.truncated).toBe(false);
  });

  it('cursorField "ts": flags truncated after five non-empty `ts`-cursor pages', async () => {
    // >5 pages of distinct-second `ts` rows: the cursor must keep advancing off `ts`
    // through the five-page cap for `truncated` to set (the S1–S6 matrix's overflow flag).
    const series = Array.from({ length: 100 }, (_, i) => ({ trueTs: 1000 - i * 10, outcome: 'S1' }));
    const { result } = renderHook(
      () => useRangeHistory('gc', 'level_reactions', range(0, 2000), undefined, 'ts'),
      { wrapper: wrapper(reactionTsDS(series, 3)) },
    );
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
  });

  it('default cursorField "timestamp" cannot page `ts`-keyed rows past page 1 (guards the fix)', async () => {
    // Proof the field is load-bearing: the SAME ts-keyed rows under the default
    // 'timestamp' cursor strand after page 1 (absent `timestamp` → null cursor) — the
    // exact under-count ReactionsDetail's `undefined, 'ts'` arg repairs. Meanwhile the
    // delta/svi tests above (wire field `timestamp`) confirm the default path is unchanged.
    const series = [
      { trueTs: 100.2, outcome: 'S1' },
      { trueTs: 200.4, outcome: 'S2' },
      { trueTs: 300.7, outcome: 'S3' },
      { trueTs: 400.1, outcome: 'S4' },
      { trueTs: 500.9, outcome: 'S5' },
    ];
    const { result } = renderHook(
      () => useRangeHistory('gc', 'level_reactions', range(0, 1000)),
      { wrapper: wrapper(reactionTsDS(series, 2)) },
    );
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.rows.length).toBe(2); // stranded at the newest page
  });

  // ── Fix 3 (MINOR): a rejected page surfaces status "error" (distinct from empty) ──
  it('surfaces status "error" when a page request rejects (rpc timeout / BadRequest)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: (() => Promise.reject(new Error('rpc timeout'))) as DataSource['request'],
      replaceTopics: () => Promise.resolve([]),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { result } = renderHook(() => useRangeHistory('gc', 'delta', range(0, 1000)), {
      wrapper: wrapper(ds),
    });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(result.current.rows).toEqual([]);
  });
});
