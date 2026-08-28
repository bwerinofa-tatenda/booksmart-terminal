/**
 * What the page hands the heatmap hook.
 *
 * The hook's own file pins what it does with these; nothing pinned where they
 * come from, and the instrument is the one that fails silently. The server
 * resolves the product from that string by PREFIX, so a root symbol resolves
 * without error, and then filters the store by exact equality, so the reply
 * comes back empty. A heatmap that draws nothing looks exactly like a heatmap
 * whose product has no stored columns.
 *
 * A new file rather than an arm in `ChartPage.settings.test.tsx`, which the
 * marker-hover sprint owns.
 */
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ProductContext, type ProductContextValue } from '../../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import type { ChartHeatmapOptions } from '../heatmap/chart/useChartHeatmap';

const seen: ChartHeatmapOptions[] = [];
vi.mock('../heatmap/chart/useChartHeatmap', () => ({
  useChartHeatmap: (options: ChartHeatmapOptions) => {
    seen.push(options);
  },
}));

// One object for the whole file, because a fresh one per render would break the
// client's identity through the accessor rather than through the page.
const ds = vi.hoisted(() => ({ request: vi.fn(() => new Promise(() => undefined)) }));
vi.mock('../../app/dataSourceContext', () => ({ useDataSource: () => ds }));

vi.mock('./useChartController', () => ({ useChartController: () => null }));
vi.mock('./useChartData', () => ({ useChartData: () => undefined }));
vi.mock('./useChartHistory', () => ({ useChartHistory: () => undefined }));
vi.mock('./useChartLocate', () => ({ useChartLocate: () => undefined }));
vi.mock('./useDrawings', () => ({ useDrawings: () => undefined }));
vi.mock('./useOverlayData', () => ({ useOverlayData: () => undefined }));
vi.mock('../../shell/useMarketState', () => ({ useMarketState: () => ({ open: true }) }));

const { ChartPage } = await import('./ChartPage');

const productValue: ProductContextValue = {
  active: 'es',
  section: 'chart',
  facts: { es: MOCK_PRODUCT_FACTS.es },
  closes: {},
};

function renderPage(path = '/chart?heat=1') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <ProductContext.Provider value={productValue}>
        <ChartPage />
      </ProductContext.Provider>
    </MemoryRouter>,
  );
}

describe('ChartPage feeds the heatmap hook', () => {
  beforeEach(() => {
    useChartSettingsStore.setState({
      byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
    });
    seen.length = 0;
    ds.request.mockClear();
  });

  it('passes the contract, not the root symbol', () => {
    renderPage();

    // Premise: the two differ in the fixture, so the assertion below is reading
    // a choice rather than a string that happens to be spelled twice.
    expect(MOCK_PRODUCT_FACTS.es.root_symbol).not.toBe(MOCK_PRODUCT_FACTS.es.contract);
    expect(seen.at(-1)?.instrument).toBe('ESU6');
  });

  it('passes the active product and its tick size', () => {
    renderPage();

    expect(seen.at(-1)?.product).toBe('es');
    expect(seen.at(-1)?.tickSize).toBe(MOCK_PRODUCT_FACTS.es.tick_size);
  });

  it('passes the timeframe in seconds', () => {
    renderPage();

    // The default is 5M, and the hook tells a run from a gap with this.
    expect(seen.at(-1)?.tfSec).toBe(300);
  });

  it('binds the client to the active product', () => {
    renderPage();

    void seen.at(-1)?.client?.request('get_heatmap_columns', { from_ms: 1 });

    expect(ds.request).toHaveBeenCalledWith('es', 'get_heatmap_columns', { from_ms: 1 });
  });

  it('mounts on the chart setting, with no flag in the URL', () => {
    // The setting is the gate on the MOUNT from 1.7 on. The URL keeps its own
    // job, which is subscribing the live column for the dev route.
    useChartSettingsStore.getState().set('es', { heatmap: true });
    renderPage('/chart');

    expect(seen.at(-1)?.enabled).toBe(true);
  });

  it('does not mount on the URL flag while the setting is off', () => {
    // The other side, and the one that says which of the two is the gate. Left
    // reading the URL, a trader who turned the heatmap off still gets one on any
    // link that carries the flag.
    renderPage('/chart?heat=1');

    expect(seen.at(-1)?.enabled).toBe(false);
  });

  it('keeps one client across renders, so the hook does not remount', () => {
    const view = renderPage();
    const first = seen.at(-1)?.client;
    view.rerender(
      <MemoryRouter initialEntries={['/chart?heat=1']}>
        <ProductContext.Provider value={productValue}>
          <ChartPage />
        </ProductContext.Provider>
      </MemoryRouter>,
    );

    expect(seen.length).toBeGreaterThan(1);
    expect(seen.at(-1)?.client).toBe(first);
  });
});
