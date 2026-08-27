/**
 * The declarative settings wire: store value -> controller setter.
 *
 * Every other link in this chain is already pinned and all of them pass while the
 * chain is broken. `chartSettings.test.ts` pins the default and the store's
 * validation, `ChartToolbar.test.tsx` pins the button writing the store, and the
 * engine's own arms pin what it does once it is told. Nothing pins the one step
 * between the store and the engine, which is a single `useEffect` in `ChartPage`,
 * and a setting that is simply never handed over fails no test anywhere.
 *
 * Measured 2026-08-28: `markerInfo` was exactly that. The MH5 toolbar toggle wrote
 * the store, the store held the value, and the engine never heard about it.
 */
import { render } from '@testing-library/react';
import { act } from 'react';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ProductContext, type ProductContextValue } from '../../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import type { ChartController } from './ChartController';

const setChartType = vi.fn();
const setCursorMode = vi.fn();
const setWheelMode = vi.fn();
const setMarkerInfo = vi.fn();
const setMarketClosed = vi.fn();

const named: Record<string, unknown> = {
  setChartType,
  setCursorMode,
  setWheelMode,
  setMarkerInfo,
  setMarketClosed,
};

// The named spies are the subject; everything else the page and toolbar happen to
// call on mount is a no-op, so this file fails on a missing WIRE rather than on a
// stub that has fallen behind the controller's surface.
const spare = new Map<string, () => void>();
const controller = new Proxy(named, {
  get(target, key: string) {
    if (key in target) return target[key];
    let fn = spare.get(key);
    if (!fn) {
      fn = () => undefined;
      spare.set(key, fn);
    }
    return fn;
  },
}) as unknown as ChartController;

vi.mock('./useChartController', () => ({ useChartController: () => controller }));
vi.mock('./useChartData', () => ({ useChartData: () => undefined }));
vi.mock('./useChartHistory', () => ({ useChartHistory: () => undefined }));
vi.mock('./useChartLocate', () => ({ useChartLocate: () => undefined }));
vi.mock('./useDrawings', () => ({ useDrawings: () => undefined }));
vi.mock('./useOverlayData', () => ({ useOverlayData: () => undefined }));
vi.mock('../../shell/useMarketState', () => ({ useMarketState: () => ({ open: true }) }));

const { ChartPage } = await import('./ChartPage');

const productValue: ProductContextValue = {
  active: 'gc',
  section: 'chart',
  facts: { gc: MOCK_PRODUCT_FACTS.gc },
  closes: {},
};

function renderPage() {
  return render(
    <MemoryRouter>
      <ProductContext.Provider value={productValue}>
        <ChartPage />
      </ProductContext.Provider>
    </MemoryRouter>,
  );
}

describe('ChartPage — declarative settings reach the controller', () => {
  beforeEach(() => {
    useChartSettingsStore.setState({
      byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
    });
    vi.clearAllMocks();
  });

  it('hands over every stored setting on mount, marker info included', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { markerInfo: false, cursor: 'pointer' });
    });
    renderPage();
    expect(setCursorMode).toHaveBeenCalledWith('pointer');
    // The one that was missing. Asserted with the NON-default value, because the
    // engine's own field defaults to true: a stored `true` would agree with an
    // engine that was never told anything and the arm would pass on a dead wire.
    expect(setMarkerInfo).toHaveBeenCalledWith(false);
  });

  it('pushes a later change to marker info', () => {
    renderPage();
    setMarkerInfo.mockClear();
    act(() => {
      useChartSettingsStore.getState().set('gc', { markerInfo: false });
    });
    expect(setMarkerInfo).toHaveBeenCalledWith(false);
  });
});
