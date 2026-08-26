import { afterEach, describe, expect, it } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import type { ReactNode } from 'react';
import { DataSourceContext } from '../../app/dataSourceContext';
import type {
  ConnectionSnapshot,
  ConnectionState,
  DataSource,
  Unsubscribe,
} from '../../services/datasource/DataSource';
import { useConnectionStore } from '../../store/connection';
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

const wrap =
  (ds: DataSource) =>
  ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );

/**
 * DS modeling the REAL backend for `large_trades`: `before` is coerced to INTEGER
 * seconds (`int(before)`) and rows are filtered STRICTLY-before that whole second
 * (history_api §get_history), then the newest `pageCap` are returned ASCENDING with
 * an ISO `ts`. Microsecond timestamps + a small page cap reproduce the multi-page
 * boundary that the whole-second, single-page production mock hid.
 */
function microPagingDS(series: { trueTs: number; trade_id: string }[], pageCap: number): DataSource {
  return {
    subscribe: () => () => {},
    request: (<T,>(_p: unknown, action: string, params?: Record<string, unknown>) => {
      if (action !== 'get_history' || params?.domain !== 'large_trades') {
        return Promise.resolve({ instrument: 'GCQ6', rows: [] } as T);
      }
      const before = Math.floor(Number(params?.before)); // backend int(before)
      const since = typeof params?.since === 'number' ? params.since : -Infinity;
      let rows = series.filter((r) => r.trueTs < before && r.trueTs >= since).sort((a, b) => a.trueTs - b.trueTs);
      if (rows.length > pageCap) rows = rows.slice(rows.length - pageCap); // newest pageCap, ascending
      const out = rows.map((r) => ({
        ts: new Date(r.trueTs * 1000).toISOString(),
        price: 2650,
        volume: 50,
        side: 'BUY',
        threshold: 30,
        trade_id: r.trade_id,
      }));
      return Promise.resolve({ instrument: 'GCQ6', rows: out } as T);
    }) as DataSource['request'],
    replaceTopics: (_p, topics) => Promise.resolve(topics),
    connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
    destroy: () => {},
  };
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

    // second large_trades page used before = floor(oldest `ts` = 1000) + 1 = 1001
    // (skip-safe over-fetch cursor) → proves the cursor keys on 'ts', not 'timestamp'
    const ltBefores = ds.requests
      .filter((r) => r.params?.domain === 'large_trades')
      .map((r) => r.params?.before);
    expect(ltBefores).toContain(1001);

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
            : []; // page 2: before = floor(coerced oldest 2000) + 1 = 2001 ≤ 2500 → terminal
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

    // page 2 paged on the coerced NUMERIC cursor floor(2000)+1 = 2001, not a NaN/ISO cursor
    const ltBefores = ds.requests
      .filter((r) => r.params?.domain === 'large_trades')
      .map((r) => r.params?.before);
    expect(ltBefores).toContain(2001);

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

  // ── Fix 1 (MAJOR): sub-second, multi-page paging (what the whole-second mock hid) ──

  it('sub-second boundary: over-fetch recovers same-second-older rows (no skip)', async () => {
    // page-1 oldest = 1000.4 (frac < .5). The old `Math.round` cursor rounded DOWN to
    // 1000 and `ts < 1000` SKIPPED the same-second-older 1000.1 / 1000.3 rows.
    const series = [
      { trueTs: 1000.1, trade_id: 'LT1' },
      { trueTs: 1000.3, trade_id: 'LT2' },
      { trueTs: 1000.4, trade_id: 'LT3' },
      { trueTs: 1001.6, trade_id: 'LT4' },
      { trueTs: 1002.2, trade_id: 'LT5' },
    ];
    const { result } = renderHook(() => useOrderflowHistory('gc', 0, 1010, 1, true), {
      wrapper: wrap(microPagingDS(series, 3)),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const ids = result.current.rows.map((r) => r.id).sort();
    expect(ids).toEqual(['LT1', 'LT2', 'LT3', 'LT4', 'LT5']); // nothing skipped
    expect(new Set(ids).size).toBe(5); // each exactly once
    expect(computeStats(result.current.rows).ltCount).toBe(5);
  });

  it('sub-second boundary: re-fetched boundary row is deduped (no dup, stats not double-counted)', async () => {
    // page-1 oldest = 2001.7 (frac ≥ .5). The old `Math.round` cursor rounded UP to 2002
    // and `ts < 2002` RE-FETCHED 2001.7 → a duplicate id (React key collision in
    // TapeList + a double-counted stat). floor(2001.7)+1 = 2002 still over-fetches, but
    // the accumulated rows are deduped by their stable identity.
    const series = [
      { trueTs: 2000.4, trade_id: 'LT1' },
      { trueTs: 2001.7, trade_id: 'LT2' },
      { trueTs: 2002.1, trade_id: 'LT3' },
    ];
    const { result } = renderHook(() => useOrderflowHistory('gc', 0, 2010, 1, true), {
      wrapper: wrap(microPagingDS(series, 2)),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const ids = result.current.rows.map((r) => r.id);
    expect(ids.filter((id) => id === 'LT2').length).toBe(1); // the re-fetched boundary row is deduped
    expect([...ids].sort()).toEqual(['LT1', 'LT2', 'LT3']);
    const stats = computeStats(result.current.rows);
    expect(stats.ltCount).toBe(3); // not 4
    expect(stats.total).toBe(3);
  });

  // ── Fix 2 (MAJOR): truncation keys on 5 non-empty pages, NOT count-full pages ──

  it('flags truncated after five short (byte-trimmed) non-empty pages', async () => {
    // The real 240 KiB byte budget trims wide-row pages well below PAGE_LIMIT, so a
    // page is never count-full — truncation must fire on "five non-empty pages
    // consumed", not `rows.length >= PAGE_LIMIT`. 3 rows/page « PAGE_LIMIT (1000).
    const series = Array.from({ length: 100 }, (_, i) => ({ trueTs: 1000 - i * 10, trade_id: `LT${i}` }));
    const { result } = renderHook(() => useOrderflowHistory('gc', 0, 2000, 1, true), {
      wrapper: wrap(microPagingDS(series, 3)),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
    const ids = result.current.rows.map((r) => r.id);
    expect(new Set(ids).size).toBe(ids.length); // per-page boundary over-fetch still deduped
  });
});

/**
 * Operator item 7 (2026-07-26). This pager was the only hydrate in the app that fired
 * ungated, so a cold load of /{product}/orderflow raced the handshake: `request`
 * rejects INSTANTLY while connecting and the catch has no retry, leaving all six
 * domains permanently empty. Measured against the live desk — not one tape-domain
 * `get_history` reached the server on gc/es/nq.
 */
describe('useOrderflowHistory — D-H1 connection gate', () => {
  function gatedDs(initial: ConnectionState): {
    ds: DataSource;
    requests: Record<string, unknown>[];
    set: (s: ConnectionState) => void;
  } {
    let state = initial;
    const requests: Record<string, unknown>[] = [];
    const ds = {
      subscribe: () => () => {},
      request: ((_p: unknown, action: string, params?: Record<string, unknown>) => {
        if (state !== 'connected') return Promise.reject(new Error('disconnected'));
        if (action === 'get_history' && params) requests.push(params);
        return Promise.resolve({ instrument: 'GCQ6', rows: [] });
      }) as DataSource['request'],
      replaceTopics: (_p: unknown, topics: readonly ContractEventType[]) => Promise.resolve(topics),
      connectionState: (): ConnectionSnapshot => ({ state, since: 0, topics: [], lastError: null }),
      destroy: () => {},
    } as unknown as DataSource;
    return { ds, requests, set: (s) => (state = s) };
  }

  const pushStore = (state: ConnectionState) =>
    useConnectionStore.getState().setSnapshot('gc', { state, since: 0, topics: [], lastError: null });

  afterEach(() => useConnectionStore.getState().reset());

  it('sends NOTHING while connecting, then pages all seven domains on connect', async () => {
    const { ds, requests, set } = gatedDs('connecting');
    const { result } = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), {
      wrapper: wrap(ds),
    });
    expect(requests).toHaveLength(0); // the cold-start race: no request is lost, none is sent
    expect(result.current.status).toBe('loading'); // NOT a silent 'error' with empty tiles

    set('connected');
    act(() => pushStore('connected'));
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(new Set(requests.map((p) => p.domain))).toEqual(
      new Set([
        'absorption',
        'sweeps',
        'large_trades',
        'large_trade_fts',
        'liquidity_markers',
        'level_reactions',
        'pattern_episodes',
      ]),
    );
  });

  it('re-pages on reconnect so a WS outage does not leave a permanent hole', async () => {
    const { ds, requests, set } = gatedDs('connected');
    const { result } = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), {
      wrapper: wrap(ds),
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const afterFirst = requests.length;

    set('disconnected');
    act(() => pushStore('disconnected'));
    set('connected');
    act(() => pushStore('connected'));
    await waitFor(() => expect(requests.length).toBeGreaterThan(afterFirst));
  });
});

/**
 * U17 (operator 2026-07-27: "events and struct load afresh every time they are clicked
 * on"). The rail navigates with `<Link>`, so leaving EVENTS unmounts the page — six
 * domains of paging thrown away, and every return re-paged them behind an empty tape.
 * The reads still happen on every mount; they just no longer blank first.
 */
describe('useOrderflowHistory — the tab-switch cache (U17)', () => {
  /** DS that can PARK its replies, so anything rendered while parked came from the cache. */
  function pausableDs(): {
    ds: DataSource;
    count: () => number;
    hold: () => void;
    release: () => void;
    fail: () => void;
  } {
    let parked: (() => void)[] | null = null;
    let failing = false;
    let count = 0;
    const ds = {
      subscribe: () => () => {},
      request: ((_p: unknown, action: string, params?: Record<string, unknown>) => {
        if (action !== 'get_history') return Promise.resolve({ instrument: 'GCQ6', rows: [] });
        count++;
        if (failing) return Promise.reject(new Error('backend down'));
        const rows =
          params?.domain === 'large_trades'
            ? [{ ts: 1500, price: 2650, volume: 50, side: 'BUY', threshold: 30, trade_id: 'LT1' }]
            : [];
        const reply: unknown = { instrument: 'GCQ6', rows };
        if (!parked) return Promise.resolve(reply);
        return new Promise<unknown>((resolve) => parked?.push(() => resolve(reply)));
      }) as DataSource['request'],
      replaceTopics: (_p: unknown, topics: readonly ContractEventType[]) => Promise.resolve(topics),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    } as unknown as DataSource;
    return {
      ds,
      count: () => count,
      hold: () => (parked = []),
      release: () => {
        const q = parked ?? [];
        parked = null;
        for (const r of q) r();
      },
      fail: () => (failing = true),
    };
  }

  it('a remount renders the cached rows on the FIRST frame — never a loading blank', async () => {
    const first = pausableDs();
    const a = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper: wrap(first.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    expect(a.result.current.rows).toHaveLength(1);
    a.unmount(); // ← what <Link> does to the EVENTS page

    // The remount's own paging is PARKED, so anything rendered here is the cache.
    const second = pausableDs();
    second.hold();
    const b = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper: wrap(second.ds) });
    expect(b.result.current.status).toBe('done'); // first frame, not 'loading'
    expect(b.result.current.rows).toHaveLength(1);

    // …and the refresh really is running behind that content — nothing was made lazier.
    expect(second.count()).toBeGreaterThan(0);
    act(() => second.release());
    await waitFor(() => expect(b.result.current.rows).toHaveLength(1));
  });

  it('a DIFFERENT window does not read the cached rows — the picker must be obeyed', async () => {
    const first = pausableDs();
    const a = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper: wrap(first.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const ranged = pausableDs();
    ranged.hold();
    const b = renderHook(() => useOrderflowHistory('gc', 100, 400, 1, true), { wrapper: wrap(ranged.ds) });
    expect(b.result.current.status).toBe('loading');
    expect(b.result.current.rows).toHaveLength(0);
  });

  it('a refresh that FAILS over a warm cache keeps the rows — no error repaint', async () => {
    const first = pausableDs();
    const a = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper: wrap(first.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const dead = pausableDs();
    dead.fail();
    const b = renderHook(() => useOrderflowHistory('gc', 500, 3000, 1, true), { wrapper: wrap(dead.ds) });
    await waitFor(() => expect(dead.count()).toBeGreaterThan(0)); // the failure DID happen…
    await act(async () => undefined); // …let the rejection settle
    expect(b.result.current.status).toBe('done'); // …and the operator still sees the tape
    expect(b.result.current.rows).toHaveLength(1);
  });
});
