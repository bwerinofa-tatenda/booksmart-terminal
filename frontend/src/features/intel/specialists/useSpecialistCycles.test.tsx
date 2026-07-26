import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook, waitFor } from '@testing-library/react';
import { DataSourceContext } from '../../../app/dataSourceContext';
import { useConnectionStore } from '../../../store/connection';
import type { ContractEventType } from '../../../types/events';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { ProductId } from '../../../products/registry';
import { useSpecialistCycles } from './useSpecialistCycles';
import { useSpecialistCache } from './specialistCache';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

// The result now lives in an app-session cache (U12), so a warm entry from the
// previous test would suppress the very loading/error states some of these assert.
beforeEach(() => {
  useSpecialistCache.getState().clear();
});

/** A DataSource double that answers `get_history` PER domain (the real backend has
 *  three distinct domains behind one action) and can emit live frames. Extras for
 *  the cold-open resilience tests: `setFailing` (requests reject), `hold`/`release`
 *  (park requests in flight), and a mutable connection state. */
function makeDs(
  rowsByDomain: Record<string, Record<string, unknown>[]>,
  initialState: 'connected' | 'connecting' = 'connected',
) {
  const subs = new Map<string, Set<(p: unknown) => void>>();
  let requests = 0;
  let failing = false;
  let parked: (() => void)[] | null = null;
  let connState: 'connected' | 'connecting' = initialState;
  const ds: DataSource = {
    subscribe<T = unknown>(product: ProductId, event: ContractEventType, cb: (p: T) => void) {
      const key = `${product}:${event}`;
      const set = subs.get(key) ?? new Set<(p: unknown) => void>();
      const fn = cb as (p: unknown) => void;
      set.add(fn);
      subs.set(key, set);
      return () => {
        set.delete(fn);
      };
    },
    request(_product: ProductId, _action: string, params?: Record<string, unknown>) {
      requests++;
      const domain = String(params?.domain ?? '');
      const settle = () =>
        failing
          ? Promise.reject(
              Object.assign(new Error('request timeout'), { name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
            )
          : Promise.resolve({ instrument: '', rows: rowsByDomain[domain] ?? [] });
      if (parked === null) return settle() as never;
      return new Promise((res, rej) => {
        parked?.push(() => void settle().then(res, rej));
      }) as never;
    },
    replaceTopics: (_p, topics) => Promise.resolve(topics),
    connectionState: () => ({ state: connState, since: 0, topics: [], lastError: null }),
    destroy() {},
  };
  return {
    ds,
    emit(product: ProductId, event: ContractEventType, payload: Record<string, unknown>) {
      subs.get(`${product}:${event}`)?.forEach((cb) => cb(payload));
    },
    requestCount: () => requests,
    setFailing: (v: boolean) => {
      failing = v;
    },
    hold: () => {
      parked = [];
    },
    release: () => {
      const q = parked ?? [];
      parked = null;
      q.forEach((f) => f());
    },
    setConnState: (s: 'connected' | 'connecting') => {
      connState = s;
    },
  };
}

function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

const FINDINGS = [
  { generated_at: ISO(1_780_000_000), cycle_id: 'CYC-1', panel_id: 'PAN-1', specialist_key: 'svi', bias: 'LONG', state: 'TRENDING_LONG', confidence: 0.8, degraded: false, latency_ms: 1000, retry_count: 0 },
  { generated_at: ISO(1_780_000_000), cycle_id: 'CYC-1', panel_id: 'PAN-1', specialist_key: 'liquidity', bias: 'SHORT', state: 'ABSORPTION_WALL', confidence: 0.6, degraded: false, latency_ms: 900, retry_count: 0 },
];
const FUSION = [
  { generated_at: ISO(1_780_000_000), cycle_id: 'CYC-1', panel_id: 'PAN-1', dominant_side: 'LONG', dimensions_aligned: 3, long_alignment_score: 3, short_alignment_score: 1, shared_level_weight: 1.5, flow_vote: '{"direction":"LONG","vote":1,"agreement":"COHERENT","quality":"x"}' },
];
const BRIEFS = [
  { generated_at: ISO(1_780_000_000), cycle_id: 'CYC-1', panel_id: 'PAN-1', session: 'NEW_YORK', dimensions_aligned: 3, code_dimensions_aligned: 3, directive_ok: true, directive_repaired: false, content: '<brief_directive>\nbias: LONG\n</brief_directive>' },
];
const MECH = [
  { generated_at: ISO(1_780_000_000), cycle_id: 'CYC-1', panel_id: 'PAN-1', brief_mode: 'mech_shadow', bias: 'SHORT', brain_bias: 'LONG', match_bias: false },
];

describe('useSpecialistCycles (LIVE hydrate)', () => {
  it('gated hydrate folds the three domains into one cycle (ISO generated_at coerced)', async () => {
    const { ds } = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cycles).toHaveLength(1);
    const cyc = result.current.cycles[0];
    expect(cyc.findings.size).toBe(2);
    expect(cyc.generatedAt).toBe(1_780_000_000); // ISO → epoch seconds
    expect(cyc.fusion?.dominantSide).toBe('LONG');
    expect(cyc.brief?.directiveBias).toBe('LONG');
  });

  it('folds the mech directive into the cycle (mech bias + brain diff + match flag)', async () => {
    const { ds } = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS, mech_directives: MECH });
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const cyc = result.current.cycles[0];
    expect(cyc.mech?.bias).toBe('SHORT');
    expect(cyc.mech?.brainBias).toBe('LONG');
    expect(cyc.mech?.matchBias).toBe(false);
    expect(cyc.mech?.briefMode).toBe('mech_shadow');
  });

  it('a live MARKET_BRIEF triggers a re-hydrate (refetch)', async () => {
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    const before = h.requestCount();
    act(() => h.emit('gc', 'MARKET_BRIEF', { eventType: 'MARKET_BRIEF', briefId: '7', content: 'x' }));
    await waitFor(() => expect(h.requestCount()).toBeGreaterThan(before));
  });

  it('zero rows → empty cycles, status done (the empty-state path)', async () => {
    const { ds } = makeDs({ specialist_findings: [], fusion_panels: [], staging_market_briefs: [] });
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cycles).toEqual([]);
  });
});

describe('useSpecialistCycles — cold-open resilience (2026-07-20)', () => {
  afterEach(() => {
    useConnectionStore.getState().reset();
    vi.restoreAllMocks();
  });

  it('a failed hard hydrate paints error AND logs a structured reason (never silent)', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const h = makeDs({});
    h.setFailing(true);
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(result.current.status).toBe('error'));
    expect(spy).toHaveBeenCalledWith(
      '[specialists] query failed',
      expect.objectContaining({ product: 'gc', mode: 'LIVE', soft: false, name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9' }),
    );
  });

  it('a failed SOFT refresh keeps the last good cycles (no error repaint)', async () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    h.setFailing(true);
    act(() => h.emit('gc', 'MARKET_BRIEF', { eventType: 'MARKET_BRIEF' }));
    await waitFor(() => expect(spy).toHaveBeenCalled());
    expect(result.current.status).toBe('done'); // NOT error
    expect(result.current.cycles).toHaveLength(1); // last good data retained
  });

  it('single-flight: a brief wave during the gate hydrate coalesces into ONE trailing refresh', async () => {
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    h.hold();
    const { result } = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(h.requestCount()).toBe(1)); // serialized: domain 1 issued + parked
    act(() => {
      h.emit('gc', 'MARKET_BRIEF', { eventType: 'MARKET_BRIEF' });
      h.emit('gc', 'MARKET_BRIEF', { eventType: 'MARKET_BRIEF' });
      h.emit('gc', 'MARKET_BRIEF', { eventType: 'MARKET_BRIEF' });
    });
    expect(h.requestCount()).toBe(1); // the wave is absorbed — no overlapping runs
    act(() => h.release());
    await waitFor(() => expect(result.current.status).toBe('done'));
    // 4 hydrate requests + ONE coalesced trailing soft refresh (4) — not 4 + 3×4.
    await waitFor(() => expect(h.requestCount()).toBe(8));
  });

  it('RANGE mounted while disconnected defers, then hydrates on connect', async () => {
    const h = makeDs(
      { specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS },
      'connecting',
    );
    const ctx = { mode: 'RANGE' as const, start: new Date(0), end: new Date(2_000_000_000_000) };
    const { result } = renderHook(() => useSpecialistCycles('gc', ctx), { wrapper: wrapper(h.ds) });
    expect(h.requestCount()).toBe(0); // gated — no ungated instant-reject on a cold start
    h.setConnState('connected');
    act(() => {
      useConnectionStore.getState().setSnapshot('gc', { state: 'connected', since: 0, topics: [], lastError: null });
    });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.cycles).toHaveLength(1);
  });
});

describe('useSpecialistCycles — the tab-switch cache (U12, operator item 10)', () => {
  it('a remount renders the cached cycles on the FIRST frame — never a loading blank', async () => {
    const first = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const a = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(first.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount(); // ← what <Link> does to the Specialists page

    // The remount's own hydrate is PARKED, so anything rendered here is the cache.
    const second = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    second.hold();
    const b = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(second.ds) });
    expect(b.result.current.status).toBe('done'); // first frame, not 'loading'
    expect(b.result.current.cycles).toHaveLength(1);

    // …and the refresh really is running behind that content.
    expect(second.requestCount()).toBeGreaterThan(0);
    act(() => second.release());
    await waitFor(() => expect(b.result.current.cycles).toHaveLength(1));
  });

  it('a DIFFERENT product does not read the cached cycles', async () => {
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const a = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const other = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    other.hold();
    const b = renderHook(() => useSpecialistCycles('es', { mode: 'LIVE' }), { wrapper: wrapper(other.ds) });
    expect(b.result.current.status).toBe('loading');
    expect(b.result.current.cycles).toHaveLength(0);
  });

  it('a RANGE mount does not read the cached LIVE cycles — the picker must be obeyed', async () => {
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const a = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const ranged = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    ranged.hold();
    const ctx = { mode: 'RANGE' as const, start: new Date(0), end: new Date(2_000_000_000_000) };
    const b = renderHook(() => useSpecialistCycles('gc', ctx), { wrapper: wrapper(ranged.ds) });
    expect(b.result.current.status).toBe('loading');
  });

  it('a refresh that FAILS over a warm cache keeps the cycles — no error repaint', async () => {
    const h = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    const a = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(h.ds) });
    await waitFor(() => expect(a.result.current.status).toBe('done'));
    a.unmount();

    const dead = makeDs({ specialist_findings: FINDINGS, fusion_panels: FUSION, staging_market_briefs: BRIEFS });
    dead.setFailing(true);
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const b = renderHook(() => useSpecialistCycles('gc', { mode: 'LIVE' }), { wrapper: wrapper(dead.ds) });
    await waitFor(() => expect(spy).toHaveBeenCalled()); // the failure DID happen…
    expect(b.result.current.status).toBe('done'); // …and the operator still sees the panels
    expect(b.result.current.cycles).toHaveLength(1);
    spy.mockRestore();
  });
});

describe('useSpecialistCycles (RANGE truncation)', () => {
  /** A DS that answers `specialist_findings` with a fresh, cursor-decreasing page on
   *  EVERY call (older domains empty) so the pager consumes all five pages → truncated. */
  function truncatingDs(): DataSource {
    let call = 0;
    return {
      subscribe: () => () => {},
      request(_p: ProductId, _a: string, params?: Record<string, unknown>) {
        if (String(params?.domain ?? '') !== 'specialist_findings') {
          return Promise.resolve({ instrument: '', rows: [] }) as never;
        }
        call++;
        const ts = 1_780_000_000 - call * 3600; // strictly decreasing → cursor keeps advancing
        return Promise.resolve({
          instrument: '',
          rows: [{ generated_at: ISO(ts), cycle_id: `CYC-${call}`, panel_id: `PAN-${call}`, specialist_key: 'svi', bias: 'LONG', page: call }],
        }) as never;
      },
      replaceTopics: (_p, topics) => Promise.resolve(topics),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy() {},
    };
  }

  it('sets truncated once the five-page cap is hit', async () => {
    const ctx = { mode: 'RANGE' as const, start: new Date(0), end: new Date(2_000_000_000_000) };
    const { result } = renderHook(() => useSpecialistCycles('gc', ctx), { wrapper: wrapper(truncatingDs()) });
    await waitFor(() => expect(result.current.status).toBe('done'));
    expect(result.current.truncated).toBe(true);
  });
});
