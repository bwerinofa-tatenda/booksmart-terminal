import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook, waitFor } from '@testing-library/react';
import { DataSourceContext } from '../../../app/dataSourceContext';
import type { ContractEventType } from '../../../types/events';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { ProductId } from '../../../products/registry';
import { useSpecialistCycles } from './useSpecialistCycles';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

/** A DataSource double that answers `get_history` PER domain (the real backend has
 *  three distinct domains behind one action) and can emit live frames. */
function makeDs(rowsByDomain: Record<string, Record<string, unknown>[]>) {
  const subs = new Map<string, Set<(p: unknown) => void>>();
  let requests = 0;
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
      return Promise.resolve({ instrument: '', rows: rowsByDomain[domain] ?? [] }) as never;
    },
    replaceTopics: (_p, topics) => Promise.resolve(topics),
    connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
    destroy() {},
  };
  return {
    ds,
    emit(product: ProductId, event: ContractEventType, payload: Record<string, unknown>) {
      subs.get(`${product}:${event}`)?.forEach((cb) => cb(payload));
    },
    requestCount: () => requests,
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
