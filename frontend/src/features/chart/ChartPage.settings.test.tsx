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
import { HEATMAP_DEFAULTS, useHeatmapSettingsStore } from '../../store/heatmapSettings';
import type { ChartController } from './ChartController';

const setChartType = vi.fn();
const setCursorMode = vi.fn();
const setWheelMode = vi.fn();
const setMarkerInfo = vi.fn();
const setMarketClosed = vi.fn();
const setPriceHidden = vi.fn();
const setHeatmapShown = vi.fn();
const setChartShift = vi.fn();

const named: Record<string, unknown> = {
  setChartType,
  setCursorMode,
  setWheelMode,
  setMarkerInfo,
  setMarketClosed,
  setPriceHidden,
  setHeatmapShown,
  setChartShift,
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
// The page reads the data source directly to bind the heatmap's client, and the
// real accessor throws outside a provider this file has no reason to mount.
vi.mock('../../app/dataSourceContext', () => ({
  useDataSource: () => ({ request: () => new Promise(() => undefined) }),
}));
// Mutable so the market arms can drive all THREE states. `vi.hoisted` because
// `vi.mock` is hoisted above every other statement in the file, so a plain `let` read
// inside the factory is in its temporal dead zone.
const market = vi.hoisted(() => ({ open: true as boolean | null }));
vi.mock('../../shell/useMarketState', () => ({ useMarketState: () => ({ open: market.open }) }));
// "Hide candles" is gated on what the hook reports, and the real hook reports
// false in jsdom, which has no WebGL2. Mutable for the same reason as `market`.
const heatmap = vi.hoisted(() => ({ live: true }));
// `enabled` is read here rather than stubbed away, because the real hook is not
// live while the map is off and `useChartHeatmap.test.tsx` pins that. Without it
// the arm below asserting the map-off case would pass on this fake alone.
vi.mock('../heatmap/chart/useChartHeatmap', () => ({
  useChartHeatmap: (o: { enabled: boolean }) => heatmap.live && o.enabled,
}));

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
    useHeatmapSettingsStore.setState({
      byProduct: {
        gc: { ...HEATMAP_DEFAULTS },
        es: { ...HEATMAP_DEFAULTS },
        nq: { ...HEATMAP_DEFAULTS },
      },
    });
    market.open = true;
    heatmap.live = true;
    vi.clearAllMocks();
  });

  /*
   * Every setter is asserted with the NON-DEFAULT value, and that is the rule this
   * file runs on rather than a detail of one arm: the engine's own fields carry the
   * same defaults the store does, so a stored default agrees with an engine that was
   * never told anything and the arm passes on a dead wire.
   *
   * F4 (MH phase review): three of the five spies below were declared and asserted
   * nowhere, under this test's own name. Deleting `setChartType`, `setWheelMode` or
   * `setMarketClosed`'s effect left the whole suite green. That is the same seam the
   * dead `setMarkerInfo` wire came through, so the fix is the seam and not the one
   * setter.
   */
  it('hands over every stored setting the controller takes, on mount', () => {
    act(() => {
      useChartSettingsStore
        .getState()
        .set('gc', { markerInfo: false, cursor: 'pointer', type: 'line', wheel: 'pan' });
    });
    renderPage();
    expect(setChartType).toHaveBeenCalledWith('line');
    expect(setCursorMode).toHaveBeenCalledWith('pointer');
    expect(setWheelMode).toHaveBeenCalledWith('pan');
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

  it('hands over the chart shift, off, on mount', () => {
    renderPage();
    expect(setChartShift).toHaveBeenCalledWith(false);
  });

  it('pushes a later change to the chart shift', () => {
    renderPage();
    setChartShift.mockClear();
    act(() => {
      useChartSettingsStore.getState().set('gc', { shift: true });
    });
    expect(setChartShift).toHaveBeenCalledWith(true);
  });

  /*
   * The market watermark is the fifth wire and it does not come from the store, so it
   * needs its own arms. It has THREE states, not two, and the third is the one the
   * effect's comment claims and nothing pinned: `null` means no killzone frame has
   * been seen for this product yet, and it must read as NEUTRAL rather than closed,
   * or a product switch flashes MARKET CLOSED. That is why the effect is
   * `marketOpen === false` and not `!marketOpen`.
   */
  it('watermarks the chart when the market is explicitly closed', () => {
    market.open = false;
    renderPage();
    expect(setMarketClosed).toHaveBeenCalledWith(true);
  });

  it('treats an unknown market state as neutral, not as closed', () => {
    market.open = null;
    renderPage();
    expect(setMarketClosed).toHaveBeenCalledWith(false);
  });

  /*
   * Hide candles (D500) is the sixth wire and the first that reads TWO stores, so it
   * needs its own arms. It is gated on the heatmap being on: with the heatmap off the
   * setting blanks the pane and leaves nothing behind it, which is not what the
   * reference product does with it either.
   */
  it('hides the price layer when the heatmap is on and hide candles is set', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
      useHeatmapSettingsStore.getState().set('gc', { hideCandles: true });
    });
    renderPage();
    expect(setPriceHidden).toHaveBeenCalledWith(true);
  });

  it('keeps the candles while the heatmap is on and hide candles is not set', () => {
    // The default pair, so a gate that reads only the heatmap blanks the pane for
    // everyone who turns the map on and never asked for this.
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    expect(setPriceHidden).toHaveBeenCalledWith(false);
    expect(setPriceHidden).not.toHaveBeenCalledWith(true);
  });

  it('keeps the candles while the heatmap is off, whatever hide candles says', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: false });
      useHeatmapSettingsStore.getState().set('gc', { hideCandles: true });
    });
    renderPage();
    expect(setPriceHidden).toHaveBeenCalledWith(false);
  });

  it('keeps the candles when the heatmap cannot paint, however it is set', () => {
    // No WebGL2 context, or a MAX_TEXTURE_SIZE too small to hold the book: the
    // map is on and draws nothing, so hiding the price empties the pane and
    // leaves no indication why. Recoverable by unticking, which is the only
    // reason this is not the same severity as the gate on the map being on.
    heatmap.live = false;
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
      useHeatmapSettingsStore.getState().set('gc', { hideCandles: true });
    });
    renderPage();
    expect(setPriceHidden).toHaveBeenCalledWith(false);
    expect(setPriceHidden).not.toHaveBeenCalledWith(true);
  });

  it('pushes a later change to hide candles', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    setPriceHidden.mockClear();
    act(() => {
      useHeatmapSettingsStore.getState().set('gc', { hideCandles: true });
    });
    expect(setPriceHidden).toHaveBeenCalledWith(true);
  });

  /*
   * The session veil (D628) is the seventh wire. It is gated on the heatmap PAINTING,
   * the same way hide candles is: a map that is on and cannot draw must keep the veil.
   */
  it('tells the engine the heatmap is shown while it paints', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(true);
  });

  it('tells the engine the heatmap is not shown while it is off', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: false });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(false);
    expect(setHeatmapShown).not.toHaveBeenCalledWith(true);
  });

  it('tells the engine the heatmap is not shown when it is on and cannot paint', () => {
    heatmap.live = false;
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    renderPage();
    expect(setHeatmapShown).toHaveBeenCalledWith(false);
    expect(setHeatmapShown).not.toHaveBeenCalledWith(true);
  });

  it('pushes a later change to the heatmap being shown', () => {
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: false });
    });
    renderPage();
    setHeatmapShown.mockClear();
    act(() => {
      useChartSettingsStore.getState().set('gc', { heatmap: true });
    });
    expect(setHeatmapShown).toHaveBeenCalledWith(true);
  });
});
