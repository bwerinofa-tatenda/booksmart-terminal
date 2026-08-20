import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { ChartController, type ChartControllerOptions } from './ChartController';
import { useChartHistory } from './useChartHistory';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ChartTf, MinuteBar } from './engine/types';
import type { ProductId } from '../../products/registry';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { useConnectionStore } from '../../store/connection';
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
  useConnectionStore.getState().reset();
});

const T0 = 1_704_067_200; // 2024-01-01 00:00:00 UTC (60- and 300-aligned)
/**
 * The confirmed contract HELLO carries. Every existing test passes it because
 * the hook no longer loads without one: a load issued before the contract is
 * known would be answered by the server-side resolver, which is exactly the
 * wrong contract for the first day after a roll (D12).
 */
const CONTRACT = 'GCQ6';

describe('useChartHistory — the wire bar axis', () => {
  it('restamps a get_bars row onto the minute it COVERS, not the one it closes', async () => {
    // `minute_bars.timestamp` is the bar's closing edge, so a row labelled T covers
    // [T-60, T). The buffer is on the opening edge, which is what the live-tick bucket,
    // the tf aggregation and the marker snap all assume. If this hook ever went back to
    // the un-shifted `normalizeBarRows`, every marker would draw one slot left of its
    // own candle again. `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '1M', CONTRACT), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: [{ time: T0, open: 10, high: 12, low: 9, close: 11, volume: 5 }] });
    });

    const raw = controller.getRawBars();
    expect(raw).toHaveLength(1);
    expect(raw[0].time).toBe(T0 - 60);
    expect(raw[0]).toMatchObject({ open: 10, high: 12, low: 9, close: 11, volume: 5 });
  });
});

describe('useChartHistory — product-switch generation race', () => {
  it('discards a late old-generation get_bars reply with zero side effects', async () => {
    const { ds, initialCall, nextScrollBack } = makeDataSource();
    const controller = makeController();
    const prependSpy = vi.spyOn(controller, 'prependMinuteHistory');
    const historySpy = vi.spyOn(controller, 'setHistoryState');

    const { rerender } = renderHook(
      ({ product }: { product: ProductId }) => useChartHistory(controller, product, '5M', CONTRACT),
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
      ({ product }: { product: ProductId }) => useChartHistory(controller, product, '1D', CONTRACT),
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
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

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
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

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

    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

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

describe('useChartHistory — saturated seed pages only on an explicit older-history wheel', () => {
  it('a fully-visible 1H seed never auto-pages, but pages once on a wheel past the left edge', async () => {
    const { ds, initialCall, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '1H', CONTRACT), { wrapper: makeWrapper(ds) });

    // 1440 1-min bars → 24 1H bars; the whole buffer fits on screen (always atLive).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 1439 * 60, 1440) });
    });
    // Mount / redraw / live view must NOT auto-page even though off ≤ trigger.
    act(() => controller.jumpToLive());
    expect(controller.getVisibleRange().atLive).toBe(true); // saturated: full buffer visible
    expect(scrollBackCalls()).toHaveLength(0);

    // An explicit zoom-out past the left edge → exactly one page, at the oldest cursor.
    const canvas = document.querySelector('canvas');
    if (!canvas) throw new Error('no canvas');
    act(() => {
      controller.setWheelMode('zoom');
      canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 50, clientX: 100, cancelable: true }));
    });
    expect(scrollBackCalls()).toHaveLength(1);
    // The cursor crosses axes: the buffer is on the minute's opening edge and the server
    // pages on the stored closing-edge stamp, so `before` is one minute AHEAD of the
    // oldest buffered bar. Written as a literal, not as `toWireBarEpoch(...)`, so the
    // assertion cannot agree with a broken converter.
    expect(scrollBackCalls()[0].params?.before).toBe((controller.oldestRawEpoch() as number) + 60);
  });
});

describe('useChartHistory: the control-bar pan buttons page history (U1)', () => {
  it('a saturated seed pages once on a `<` press past the left edge, and never on `>`', async () => {
    const { ds, initialCall, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '1H', CONTRACT), { wrapper: makeWrapper(ds) });

    // 1440 1-min bars → 24 1H bars; the whole buffer fits on screen, so `atLive`
    // never goes false and the ordinary range path is gated off for good.
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 1439 * 60, 1440) });
    });
    act(() => controller.jumpToLive());
    expect(controller.getVisibleRange().atLive).toBe(true);
    expect(scrollBackCalls()).toHaveLength(0);

    // `>` is toward live on a buffer already fully visible: nothing to fetch.
    act(() => controller.panBy(1));
    expect(scrollBackCalls()).toHaveLength(0);

    // `<` past the loaded left edge → exactly one page, at the oldest cursor. Only
    // the older-history intent can produce this; the range path cannot see it.
    act(() => controller.panBy(-1));
    expect(scrollBackCalls()).toHaveLength(1);
    expect(scrollBackCalls()[0].params?.before).toBe((controller.oldestRawEpoch() as number) + 60);
  });

  it('pages through the ordinary range-change path when a pan leaves the live edge', async () => {
    const { ds, initialCall, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) }); // 120 5M bars, opens at live
    });
    act(() => controller.jumpToLive());
    expect(controller.getVisibleRange().atLive).toBe(true);
    expect(scrollBackCalls()).toHaveLength(0);

    // One `<` press steps off the live edge and stops well short of the loaded
    // boundary, so no older-history intent fires. This pages only if the pan runs
    // through `setView`, whose visible-range emit is the ordinary paging seam.
    act(() => controller.panBy(-1));
    const r = controller.getVisibleRange();
    expect(r.atLive).toBe(false);
    expect(r.off).toBeGreaterThan(0); // nowhere near the boundary: intent is not the cause
    expect(scrollBackCalls()).toHaveLength(1);
  });
});

describe('useChartHistory — reconnect re-hydrate preserves the viewport', () => {
  it('routes the first connect through replace (live view) and reconnects through rehydrate (no snap)', async () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    const replaceSpy = vi.spyOn(controller, 'replaceMinuteHistory');
    const rehydrateSpy = vi.spyOn(controller, 'rehydrateMinuteHistory');
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    // First connect (mount is connected) → replaceMinuteHistory (live view).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    expect(replaceSpy).toHaveBeenCalledTimes(1);
    expect(rehydrateSpy).not.toHaveBeenCalled();

    // Scroll away from the live edge.
    act(() => controller.getEngine().setView({ off: 5, cnt: 20 }));
    const scrolled = controller.getVisibleRange();
    expect(scrolled.atLive).toBe(false);

    // Disconnect → reconnect rising edge (drives onEachConnect's reconnect branch).
    act(() => {
      useConnectionStore.getState().setSnapshot('gc', { state: 'reconnecting', since: 0, topics: [], lastError: null });
    });
    act(() => {
      useConnectionStore.getState().setSnapshot('gc', { state: 'connected', since: 0, topics: [], lastError: null });
    });
    await act(async () => {
      const reconnect = initialCall('gc'); // the NEW unsettled no-before request
      if (!reconnect) throw new Error('no reconnect re-hydrate issued');
      reconnect.settled = true;
      reconnect.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    expect(rehydrateSpy).toHaveBeenCalledTimes(1);
    const after = controller.getVisibleRange();
    expect(after.atLive).toBe(false); // did NOT snap to live
    expect(after.fromTs).toBe(scrolled.fromTs); // same first-visible bar
    expect(after.cnt).toBe(scrolled.cnt);
  });
});

describe('useChartHistory — 1D arming is domain-specific (daily cursor, not the minute buffer)', () => {
  it('arms daily paging from the daily cursor while the minute load is outstanding; a late minute reply is inert', async () => {
    const { ds, initialCall, initialDaily, dailyScrollBack } = makeDataSource();
    const controller = makeController();
    const { rerender } = renderHook(
      ({ tf }: { tf: ChartTf }) => useChartHistory(controller, 'gc', tf, CONTRACT),
      { initialProps: { tf: '5M' as ChartTf }, wrapper: makeWrapper(ds) },
    );

    // Minute hydration is issued but left OUTSTANDING (models a slow/failed minute domain).
    const minute = initialCall('gc');
    expect(minute).toBeDefined();

    // Switch to 1D; daily hydration succeeds → 1D arms from the daily cursor.
    act(() => rerender({ tf: '1D' }));
    await act(async () => {
      const daily = initialDaily('gc');
      if (!daily) throw new Error('no initial daily load issued');
      daily.settled = true;
      daily.resolve({ rows: dailyRows(T0 - 30 * 86_400, 30) });
    });

    // A scroll gesture pages the DAILY cursor even though minute never hydrated.
    act(() => controller.getEngine().setView({ off: 0, cnt: 12 }));
    const page = dailyScrollBack();
    expect(page).toBeDefined();
    expect(page?.params?.before).toBe(controller.oldestDailyEpoch());

    // Resolve that page with strictly-older rows (paging stays armed).
    await act(async () => {
      if (!page) throw new Error('no daily page');
      page.settled = true;
      page.resolve({ rows: dailyRows(T0 - 60 * 86_400, 30) });
    });
    // A LATE minute reply lands while 1D is active → must NOT disturb daily arming.
    await act(async () => {
      if (!minute) throw new Error('no minute request');
      minute.settled = true;
      minute.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    // Still armed on the daily domain: a further gesture pages again.
    act(() => controller.getEngine().setView({ off: 1, cnt: 12 }));
    expect(dailyScrollBack()).toBeDefined();
  });

  it('does not page or cycle the loading pill on 1D before daily data has loaded', async () => {
    const { ds, initialCall, initialDaily, dailyScrollBack } = makeDataSource();
    const controller = makeController();
    const historySpy = vi.spyOn(controller, 'setHistoryState');
    renderHook(() => useChartHistory(controller, 'gc', '1D', CONTRACT), { wrapper: makeWrapper(ds) });

    // Minute (raw) load resolves — raw bars exist; DAILY stays unresolved (no daily cursor).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial minute load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    historySpy.mockClear();

    // Scrolling to the buffer start must not page (arming derives from the empty
    // daily domain) and must not flip the pill to loading.
    act(() => controller.getEngine().setView({ off: 0, cnt: 12 }));
    act(() => controller.getEngine().setView({ off: 1, cnt: 12 }));
    expect(dailyScrollBack()).toBeUndefined();
    expect(historySpy.mock.calls.some((c) => c[0] === 'loading')).toBe(false);

    // Once daily hydrates, a scroll gesture pages the daily cursor.
    await act(async () => {
      const daily = initialDaily('gc');
      if (!daily) throw new Error('no initial daily load issued');
      daily.settled = true;
      daily.resolve({ rows: dailyRows(T0 - 30 * 86_400, 30) });
    });
    act(() => controller.getEngine().setView({ off: 0, cnt: 12 }));
    expect(dailyScrollBack()).toBeDefined();
  });
});

describe('useChartHistory — 1D loading pill clears on flip-away (round-3 review #4)', () => {
  it('clears the stranded loading pill when entering a non-1D timeframe before the daily reply lands', async () => {
    const { ds, initialCall, initialDaily } = makeDataSource();
    const controller = makeController();
    const historySpy = vi.spyOn(controller, 'setHistoryState');
    const { rerender } = renderHook(
      ({ tf }: { tf: ChartTf }) => useChartHistory(controller, 'gc', tf, CONTRACT),
      { initialProps: { tf: '1D' as ChartTf }, wrapper: makeWrapper(ds) },
    );

    // Minute load resolves; the DAILY request stays PENDING (1D entry set the pill to loading).
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial minute load');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    expect(initialDaily('gc')).toBeDefined(); // daily in flight, unresolved
    expect(historySpy.mock.calls.some((c) => c[0] === 'loading')).toBe(true);
    historySpy.mockClear();

    // Flip to 5M BEFORE the daily reply lands → the pill would strand on 5M (its owner's
    // success path is guarded on tfRef==='1D'); the fix clears it to idle on TF entry.
    act(() => rerender({ tf: '5M' }));
    expect(historySpy).toHaveBeenCalledWith('idle');
  });
});

describe('useChartHistory — 1D daily paging disarms on zero progress', () => {
  async function seed1D(h: ReturnType<typeof makeDataSource>): Promise<void> {
    await act(async () => {
      const init = h.initialCall('gc');
      if (!init) throw new Error('no minute load');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    await act(async () => {
      const daily = h.initialDaily('gc');
      if (!daily) throw new Error('no daily load');
      daily.settled = true;
      daily.resolve({ rows: dailyRows(T0 - 30 * 86_400, 30) }); // oldest = T0 − 30d
    });
  }

  it('a non-empty daily page with only duplicate rows disarms with start (no re-page loop)', async () => {
    const h = makeDataSource();
    const controller = makeController();
    const historySpy = vi.spyOn(controller, 'setHistoryState');
    renderHook(() => useChartHistory(controller, 'gc', '1D', CONTRACT), { wrapper: makeWrapper(h.ds) });
    await seed1D(h);

    act(() => controller.getEngine().setView({ off: 0, cnt: 12 }));
    const page1 = h.dailyScrollBack();
    if (!page1) throw new Error('no daily page');
    await act(async () => {
      page1.settled = true;
      page1.resolve({ rows: dailyRows(T0 - 30 * 86_400, 5) }); // all duplicate/current → zero progress
    });
    expect(historySpy.mock.calls.some((c) => c[0] === 'start')).toBe(true);
    act(() => controller.getEngine().setView({ off: 1, cnt: 12 }));
    expect(h.dailyScrollBack()).toBeUndefined(); // disarmed — no further page
  });

  it('a daily page that introduces an older row stays armed with the cursor advanced', async () => {
    const h = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '1D', CONTRACT), { wrapper: makeWrapper(h.ds) });
    await seed1D(h);

    act(() => controller.getEngine().setView({ off: 0, cnt: 12 }));
    const page1 = h.dailyScrollBack();
    if (!page1) throw new Error('no daily page');
    await act(async () => {
      page1.settled = true;
      // mixed: duplicates of the existing head PLUS one strictly-older row
      page1.resolve({ rows: [...dailyRows(T0 - 30 * 86_400, 3), ...dailyRows(T0 - 45 * 86_400, 1)] });
    });
    expect(controller.oldestDailyEpoch()).toBe(T0 - 45 * 86_400); // cursor advanced older
    act(() => controller.getEngine().setView({ off: 1, cnt: 12 }));
    expect(h.dailyScrollBack()).toBeDefined(); // still armed
  });
});

describe('useChartHistory — initial minute load seeds the draw gate on completion (P3)', () => {
  it('an EMPTY initial reply still opens the seeded gate (degraded-but-visible, not blank forever)', async () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    // The OHLC sink is fed the last bar on a painted draw, `null` on the empty-pane path —
    // so it reads out whether the P3 seeded gate is open (mirrors ChartController's test).
    const sink = vi.fn();
    controller.setOhlcSink(sink);
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    // A live trade accrues a developing bar BEFORE the reply lands; the gate is still
    // unseeded (product reset), so the buffer paints nothing yet.
    act(() => {
      controller.applyTrade({ trade_id: 'a', price: 100, volume: 1, side: 'BUY', exchange_timestamp: T0 });
    });
    sink.mockClear();
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(null); // unseeded → nothing painted

    // The initial load completes EMPTY (no history exists) → the gate MUST open, or the
    // pane would stay blank forever while live ticks keep accruing.
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: [] });
    });
    sink.mockClear();
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(expect.objectContaining({ time: expect.any(Number) }));
  });

  it('a FAILED initial reply opens the gate too (live bars paint) instead of a permanently blank pane', async () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    const sink = vi.fn();
    controller.setOhlcSink(sink);
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    act(() => {
      controller.applyTrade({ trade_id: 'a', price: 100, volume: 1, side: 'BUY', exchange_timestamp: T0 });
    });

    // The initial get_bars REJECTS (DB hiccup / timeout) while the WS stays connected.
    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.reject(new Error('rpc error'));
    });
    sink.mockClear();
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(expect.objectContaining({ time: expect.any(Number) }));
  });
});

describe('useChartHistory: the confirmed contract (D12)', () => {
  it('names the contract on the initial load', async () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    expect(initialCall('gc')?.params?.instrument).toBe(CONTRACT);
  });

  it('names the contract on a scroll-back page too', async () => {
    const { ds, initialCall, nextScrollBack } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '5M', CONTRACT), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });

    // Pinned separately from the initial load because they are separate call
    // sites: naming the contract on only one of them opens the chart on the
    // right contract and then pages onto the wrong one, or the reverse.
    expect(nextScrollBack()?.params?.instrument).toBe(CONTRACT);
  });

  it('requests nothing at all until the contract is known', () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    // HELLO has not landed yet. Loading now would be answered by the server's
    // volume resolver, which for the whole first day after a roll still names
    // the OUTGOING contract; the chart would then paint the wrong tape and
    // correct itself a moment later, which is worse than waiting.
    renderHook(() => useChartHistory(controller, 'gc', '5M', null), { wrapper: makeWrapper(ds) });

    expect(initialCall('gc')).toBeUndefined();
  });

  it('issues exactly one load when the contract arrives', () => {
    const { ds, initialCall, scrollBackCalls } = makeDataSource();
    const controller = makeController();
    const { rerender } = renderHook(
      ({ contract }: { contract: string | null }) =>
        useChartHistory(controller, 'gc', '5M', contract),
      { initialProps: { contract: null as string | null }, wrapper: makeWrapper(ds) },
    );

    act(() => {
      rerender({ contract: CONTRACT });
    });

    const init = initialCall('gc');
    expect(init?.params?.instrument).toBe(CONTRACT);
    expect(scrollBackCalls()).toHaveLength(0);
  });

  it('a roll clears the buffer and reloads at the new contract', async () => {
    const { ds, initialCall } = makeDataSource();
    const controller = makeController();
    const { rerender } = renderHook(
      ({ contract }: { contract: string | null }) =>
        useChartHistory(controller, 'gc', '5M', contract),
      { initialProps: { contract: CONTRACT as string | null }, wrapper: makeWrapper(ds) },
    );

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    expect(controller.oldestRawEpoch()).not.toBeNull();

    act(() => {
      rerender({ contract: 'GCZ6' });
    });

    // Every buffered bar belongs to the contract that just stopped being front
    // month, so keeping any of it would splice two instruments into one series.
    expect(controller.oldestRawEpoch()).toBeNull();
    expect(initialCall('gc')?.params?.instrument).toBe('GCZ6');
  });

  it('discards a page that was in flight when the roll happened', async () => {
    const { ds, initialCall, nextScrollBack } = makeDataSource();
    const controller = makeController();
    const prependSpy = vi.spyOn(controller, 'prependMinuteHistory');
    const { rerender } = renderHook(
      ({ contract }: { contract: string | null }) =>
        useChartHistory(controller, 'gc', '5M', contract),
      { initialProps: { contract: CONTRACT as string | null }, wrapper: makeWrapper(ds) },
    );

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    act(() => {
      controller.getEngine().setView({ off: 0, cnt: 12 });
    });
    const stale = nextScrollBack();
    if (!stale) throw new Error('no scroll-back page issued');

    act(() => {
      rerender({ contract: 'GCZ6' });
    });
    prependSpy.mockClear();

    // The reply is the old contract's tape and arrives after the roll. A
    // generation bump is the only thing standing between it and the new
    // contract's buffer.
    await act(async () => {
      stale.settled = true;
      stale.resolve({ bars: minuteBars(T0 - 2000 * 60, 300) });
    });

    expect(prependSpy).not.toHaveBeenCalled();
  });

  it('reloads the dailies after a roll on a 1D chart', async () => {
    const { ds, initialCall, initialDaily } = makeDataSource();
    const controller = makeController();
    const { rerender } = renderHook(
      ({ contract }: { contract: string | null }) =>
        useChartHistory(controller, 'gc', '1D', contract),
      { initialProps: { contract: CONTRACT as string | null }, wrapper: makeWrapper(ds) },
    );

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc minute load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });
    await act(async () => {
      const daily = initialDaily('gc');
      if (!daily) throw new Error('no initial gc daily load issued');
      daily.settled = true;
      daily.resolve({ rows: dailyRows(T0 - 30 * 86_400, 30) });
    });

    act(() => {
      rerender({ contract: 'GCZ6' });
    });

    // The reset clears the daily buffer along with the minute buffer, so
    // without a reload the 1D chart is blank from the roll onward rather than
    // merely stale.
    expect(initialDaily('gc')).toBeDefined();
  });

  it('does NOT name the contract on the daily request', async () => {
    const { ds, initialCall, initialDaily } = makeDataSource();
    const controller = makeController();
    renderHook(() => useChartHistory(controller, 'gc', '1D', CONTRACT), { wrapper: makeWrapper(ds) });

    await act(async () => {
      const init = initialCall('gc');
      if (!init) throw new Error('no initial gc minute load issued');
      init.settled = true;
      init.resolve({ bars: minuteBars(T0 - 599 * 60, 600) });
    });

    // The plan puts the 1D path out of scope: `daily_bars` already dedups per
    // date by higher volume, so it spans the roll correctly on its own. This
    // guard passes before the change as well as after it, and is kept because
    // it constrains the branch being written rather than the code as it stands.
    expect(initialDaily('gc')?.params?.instrument).toBeUndefined();
  });
});
