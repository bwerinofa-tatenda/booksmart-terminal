import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router';
import { ToastProvider } from '../../../components/Toast';
import { DataSourceContext } from '../../../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../../../products/productContext';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { ProductId } from '../../../products/registry';
import { MOCK_PRODUCT_FACTS } from '../../../services/mock/fixtures/events';
import { SpecialistsPage } from './SpecialistsPage';
import { useSpecialistCache } from './specialistCache';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

// Cycles survive an unmount now (U12) — clear between tests or a warm entry hides
// the loading and error states these assert.
beforeEach(() => {
  useSpecialistCache.getState().clear();
});

function makeDs(rowsByDomain: Record<string, Record<string, unknown>[]>): DataSource {
  return {
    subscribe: () => () => {},
    request: (_p: ProductId, _a: string, params?: Record<string, unknown>) =>
      Promise.resolve({ instrument: '', rows: rowsByDomain[String(params?.domain ?? '')] ?? [] }) as never,
    replaceTopics: (_p, topics) => Promise.resolve(topics),
    connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
    destroy() {},
  };
}

function findingRows() {
  const rows: Record<string, unknown>[] = [];
  for (const [i, cycle] of (['CYC-1', 'CYC-2'] as const).entries()) {
    for (const key of ['svi', 'cumulative_delta', 'liquidity', 'options', 'large_trades', 'volume_profile']) {
      rows.push({
        generated_at: ISO(1_780_000_000 + i * 3600), cycle_id: cycle, panel_id: `PAN-${i}`,
        specialist_key: key, bias: 'LONG', state: 'TRENDING_LONG', confidence: 0.7,
        degraded: false, latency_ms: 1000, retry_count: 0, provider: 'anthropic', model: 'claude-opus-4',
      });
    }
  }
  return rows;
}
function panelRows() {
  return (['CYC-1', 'CYC-2'] as const).map((cycle, i) => ({
    generated_at: ISO(1_780_000_000 + i * 3600), cycle_id: cycle, panel_id: `PAN-${i}`,
    dominant_side: 'LONG', dimensions_aligned: 3, long_alignment_score: 3, short_alignment_score: 1,
    shared_level_weight: 1.5, flow_vote: '{"direction":"LONG","vote":1,"agreement":"COHERENT","quality":"x"}',
  }));
}
function briefRows() {
  return (['CYC-1', 'CYC-2'] as const).map((cycle, i) => ({
    generated_at: ISO(1_780_000_000 + i * 3600), cycle_id: cycle, panel_id: `PAN-${i}`, session: 'NEW_YORK',
    dimensions_aligned: 3, code_dimensions_aligned: 3, directive_ok: true, directive_repaired: false,
    content: '<brief_directive>\nbias: LONG\n</brief_directive>',
  }));
}

function renderPage(ds: DataSource) {
  const value: ProductContextValue = {
    active: 'gc',
    section: 'intel',
    facts: { gc: MOCK_PRODUCT_FACTS.gc },
    closes: {},
  };
  return render(
    <MemoryRouter initialEntries={['/gc/intel/specialists']}>
      <ToastProvider>
        <DataSourceContext.Provider value={ds}>
          <ProductContext.Provider value={value}>
            <Routes>
              <Route path="/:product/intel/specialists" element={<SpecialistsPage />} />
            </Routes>
          </ProductContext.Provider>
        </DataSourceContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

describe('SpecialistsPage', () => {
  it('renders the four modules + tab strip', async () => {
    const ds = makeDs({ specialist_findings: findingRows(), fusion_panels: panelRows(), staging_market_briefs: briefRows() });
    const { container } = renderPage(ds);
    await waitFor(() => expect(container.querySelector('#m-panel-now')).not.toBeNull());
    expect(container.querySelector('#m-fusion')).not.toBeNull();
    expect(container.querySelector('#m-panel-history')).not.toBeNull();
    expect(container.querySelector('#m-spec-health')).not.toBeNull();
    expect(container.querySelector('.spc-tabs')).not.toBeNull();
  });

  it('time-travels on a timeline column click and returns to live', async () => {
    const ds = makeDs({ specialist_findings: findingRows(), fusion_panels: panelRows(), staging_market_briefs: briefRows() });
    const { container } = renderPage(ds);
    await waitFor(() => expect(container.querySelectorAll('.spc-tl-col').length).toBe(2));
    // default: newest cycle → PANEL NOW.
    expect(container.querySelector('#m-panel-now .t')?.textContent).toBe('PANEL NOW');
    // click the OLDER column (index 0) → time-travel.
    fireEvent.click(container.querySelectorAll('.spc-tl-col')[0]);
    await waitFor(() => expect(container.querySelector('#m-panel-now .t')?.textContent).toBe('PANEL · TIME-TRAVEL'));
    // RETURN → back to newest/live.
    fireEvent.click(container.querySelector('.spc-live-dot') as Element);
    await waitFor(() => expect(container.querySelector('#m-panel-now .t')?.textContent).toBe('PANEL NOW'));
  });

  it('renders the honest empty state (real write-trigger, no phantom flag) when domains return zero rows', async () => {
    const ds = makeDs({ specialist_findings: [], fusion_panels: [], staging_market_briefs: [] });
    const { container } = renderPage(ds);
    await waitFor(() => expect(container.querySelector('#m-panel-now')).not.toBeNull());
    const text = container.querySelector('#m-panel-now')?.textContent ?? '';
    expect(text).toContain('no specialist cycles yet');
    expect(text).toContain('hourly cycle'); // the real write-trigger
    expect(text).not.toContain('AI_SPECIALIST_ENABLED'); // the flag does not gate the writes
  });

  it('renders a DISTINCT error state (not the empty state) when the query rejects', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('ws cold start')) as never,
      replaceTopics: (_p, topics) => Promise.resolve(topics),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy() {},
    };
    const { container } = renderPage(ds);
    await waitFor(() => expect(container.textContent).toContain('specialist query failed'));
    // A rejected request must NOT read as "no cycles / not enabled".
    expect(container.querySelector('#m-panel-now')).toBeNull();
    expect(container.textContent).not.toContain('no specialist cycles yet');
  });

  it('renders a loading state (not the empty state) while the hydrate is in flight', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => new Promise(() => {}) as never, // never settles → status stays loading
      replaceTopics: (_p, topics) => Promise.resolve(topics),
      connectionState: () => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy() {},
    };
    const { container } = renderPage(ds);
    await waitFor(() => expect(container.textContent).toContain('loading specialist cycles'));
    expect(container.querySelector('#m-panel-now')).toBeNull();
    expect(container.textContent).not.toContain('no specialist cycles yet');
  });
});
