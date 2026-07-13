import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { ChartController, type ChartControllerOptions } from './ChartController';
import { useChartHistory } from './useChartHistory';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { MinuteBar } from './engine/types';
import type { ProductId } from '../../products/registry';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import type { RafLike } from './engine/scheduler';

/** rAF that never auto-fires (draw scheduling is irrelevant to history logic). */
const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

interface Pending {
  product: ProductId;
  action: string;
  params: Record<string, unknown> | undefined;
  resolve: (value: unknown) => void;
  reject: (reason?: unknown) => void;
  settled: boolean;
}

/**
 * A DataSource stub whose `request` promises stay pending until the test resolves
 * them by hand — the whole point is to drive the request/reply race deterministically.
 */
function makeDataSource() {
  const pending: Pending[] = [];
  const connected: ConnectionSnapshot = { state: 'connected', since: 0, topics: [], lastError: null };
  const ds = {
    subscribe: () => () => undefined,
    request: (product: ProductId, action: string, params?: Record<string, unknown>) =>
      new Promise((resolve, reject) => {
        pending.push({ product, action, params, resolve, reject, settled: false });
      }),
    replaceTopics: () => Promise.resolve([]),
    connectionState: () => connected,
    destroy: () => undefined,
  } as unknown as DataSource;

  const scrollBackCalls = () =>
    pending.filter((p) => p.action === 'get_bars' && p.params?.before !== undefined);
  const initialCall = (product: ProductId) =>
    pending.find(
      (p) => p.product === product && p.action === 'get_bars' && p.params?.before === undefined && !p.settled,
    );
  const nextScrollBack = () => scrollBackCalls().find((p) => !p.settled);
  const initialDaily = (product: ProductId) =>
    pending.find(
      (p) =>
        p.product === product &&
        p.action === 'get_history' &&
        p.params?.before === undefined &&
        !p.settled,
    );
  const dailyScrollBack = () =>
    pending.find((p) => p.action === 'get_history' && p.params?.before !== undefined && !p.settled);
  return { ds, scrollBackCalls, initialCall, nextScrollBack, initialDaily, dailyScrollBack };
}

let liveController: ChartController | null = null;

function makeController(): ChartController {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const opts: ChartControllerOptions = { canvas, wrap, gutter, raf: noopRaf, decimals: 1 };
  const controller = new ChartController(opts);
  liveController = controller;
  return controller;
}

function minuteBars(startTs: number, count: number, price = 100): MinuteBar[] {
  return Array.from({ length: count }, (_, i) => ({
    time: startTs + i * 60,
    open: price,
    high: price + 1,
    low: price - 1,
    close: price,
    volume: 10,
    bidVolume: 5,
    askVolume: 5,
  }));
}

function dailyRows(startTs: number, count: number, price = 100) {
  return Array.from({ length: count }, (_, i) => ({
    time: startTs + i * 86_400,
    open: price,
    high: price + 1,
    low: price - 1,
    close: price,
    volume: 10,
  }));
}

function makeWrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

afterEach(() => {
  liveController?.destroy();
  liveController = null;
  document.body.innerHTML = '';
});

const T0 = 1_704_067_200; // 2024-01-01 00:00:00 UTC (60- and 300-aligned)

describe('useChartHistory — product-switch generation race', () => {
  it('discards a late old-generation get_bars reply with zero side effects', async () => {
    const { ds, initialCall, nextScrollBack } = makeDataSource();
    const controller = makeController();
    const prependSpy = vi.spyOn(controller, 'prependMinuteHistory');
    const historySpy = vi.spyOn(controller, 'setHistoryState');

    const { rerender } = renderHook(
      ({ product }: { product: ProductId }) => useChartHistory(controller, product, '5M'),
      { initialProps: { product: 'gc' }, wrapper: makeWrapper(ds) },
    );

    // Initial GC load resolves → detector armed.
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });

    // Scroll to the buffer start → fire ONE scroll-back page (now in flight).
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    const stale = nextScrollBack();
    expect(stale).toBeDefined();
    if (!stale) throw new Error('no scroll-back page issued');

    // Product switch mid-flight → bumps the generation token.
    act(() => {
      rerender({ product: 'nq' });
    });

    // Ignore any state churn from the switch itself; watch only the stale reply.
    prependSpy.mockClear();
    historySpy.mockClear();

    // The late reply belongs to the OLD generation → must be fully discarded
    // (no prepend into the NEW product's buffer, no history-pill state change).
    await act(async () => {
      stale.settled = true;
      stale.resolve({ bars: minuteBars(T0 - 2000 * 60, 300) });
    });

    expect(prependSpy).not.toHaveBeenCalled();
    expect(historySpy).not.toHaveBeenCalled();
  });
});

describe('useChartHistory — 1D daily-branch generation race', () => {
  it('discards a late old-generation daily get_history reply with zero side effects', async () => {
    const { ds, initialCall, initialDaily, dailyScrollBack } = makeDataSource();
    const controller = makeController();
    const prependSpy = vi.spyOn(controller, 'prependDailyHistory');
    const historySpy = vi.spyOn(controller, 'setHistoryState');

    const { rerender } = renderHook(
      ({ product }: { product: ProductId }) => useChartHistory(controller, product, '1D'),
      { initialProps: { product: 'gc' }, wrapper: makeWrapper(ds) },
    );

    // Initial GC minute load resolves → detector armed (raw bars present).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc minute load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });

    // Initial daily load resolves → oldestDailyEpoch non-null (scroll-back cursor).
    await act(async () => {
      const daily = initialDaily('gc');
      if (!daily) throw new Error('no initial gc daily load issued');
      daily.settled = true;
      daily.resolve({ rows: dailyRows(T0 - 30 * 86_400, 30) });
    });

    // Scroll to the buffer start → fire ONE daily scroll-back page (now in flight).
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    const stale = dailyScrollBack();
    expect(stale).toBeDefined();
    if (!stale) throw new Error('no daily scroll-back page issued');

    // Product switch mid-flight → bumps the generation token.
    act(() => {
      rerender({ product: 'nq' });
    });

    // Ignore any state churn from the switch itself; watch only the stale reply.
    prependSpy.mockClear();
    historySpy.mockClear();

    // The late daily reply belongs to the OLD generation → must be fully discarded
    // (no prepend into the NEW product's buffer, no history-pill state change).
    await act(async () => {
      stale.settled = true;
      stale.resolve({ rows: dailyRows(T0 - 60 * 86_400, 30) });
    });

    expect(prependSpy).not.toHaveBeenCalled();
    expect(historySpy).not.toHaveBeenCalled();
  });
});

describe('useChartHistory — scroll-back trigger gating', () => {
  it('does NOT auto-page at the live edge; pages only on a genuine leftward scroll', async () => {
    const { ds, initialCall, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '5M'), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) }); // → 120 5M bars, armed
    });

    // A range emit while the newest bar is visible (mount / live edge) must NOT
    // page — `off` is small merely because the seed is < the trigger threshold.
    act(() => {
      controller.jumpToLive(); // emits a range change AT the live edge (atLive)
    });
    expect(scrollBackCalls()).toHaveLength(0);

    // A genuine leftward scroll away from the live edge → one page.
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    expect(scrollBackCalls()).toHaveLength(1);
  });

  it('disarms after a non-empty page that added zero new older bars (no re-page loop)', async () => {
    const { ds, initialCall, nextScrollBack, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '5M'), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });

    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    const page1 = nextScrollBack();
    if (!page1) throw new Error('no scroll-back page issued');

    // The page returns only bars already in the buffer (dedup → zero new older) —
    // treated as start of history, so a further scroll must NOT re-fire.
    await act(async () => {
      page1.settled = true;
      page1.resolve({ bars: minuteBars(T0 - 599 * 60, 10) });
    });
    act(() => {
      controller.getEngine().setView({ off: 5, cnt: 12 });
    });
    expect(scrollBackCalls()).toHaveLength(1);
  });
});

describe('useChartHistory — 168h lookback ceiling', () => {
  it('disarms scroll-back once the raw span exceeds 168h (no empty page needed)', async () => {
    const { ds, initialCall, nextScrollBack, scrollBackCalls } = makeDataSource();
    const controller = makeController();

    renderHook(() => useChartHistory(controller, 'gc', '5M'), { wrapper: makeWrapper(ds) });

    // Initial load: 600 1-min bars ending at T0 (newest RAW epoch = T0).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });

    // Scroll to the buffer start → one scroll-back page.
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    const page1 = nextScrollBack();
    expect(page1).toBeDefined();
    if (!page1) throw new Error('no scroll-back page issued');

    // Reply prepends 1500 older 1-min bars whose oldest RAW epoch is ~172h before
    // the newest RAW bar (T0), yet only ~163h before the newest VISIBLE bar (the
    // view is preserved at the old left edge). The PRE-FIX detector compared the
    // newest VISIBLE bar (range.toTs) against the oldest raw epoch, so it would
    // stay armed here and page again; the fix anchors to newestRawEpoch and fires.
    await act(async () => {
      page1.settled = true;
      page1.resolve({ bars: minuteBars(T0 - 620_000, 1500) });
    });

    // A further scroll-back gesture must NOT issue another page (detector disarmed
    // by the ceiling — no empty page was ever returned).
    act(() => {
      controller.getEngine().setView({ off: 5, cnt: 12 });
    });

    expect(scrollBackCalls()).toHaveLength(1);
  });
});
