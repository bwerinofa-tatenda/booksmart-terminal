/**
 * `useChartLocate` pages backward to reach a `?t=` the buffer does not hold. It is the
 * second `get_bars` consumer, and like `useChartHistory` it works on ONE axis: the reply's
 * rows already carry the minute they cover, and the `before` cursor is a bar stamp on that
 * same axis. Migration 0037 re-based the stored rows; before it, both halves crossed axes.
 *
 * `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { ChartController, type ChartControllerOptions } from './ChartController';
import { useChartLocate } from './useChartLocate';
import { DataSourceContext } from '../../app/dataSourceContext';
import { ToastContext } from '../../components/toastContext';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
import type { RafLike } from './engine/scheduler';

const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };
const T0 = 1_704_067_200; // 2024-01-01 00:00:00 UTC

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

function makeWrapper(ds: FakeDataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>
      <ToastContext.Provider value={() => undefined}>{children}</ToastContext.Provider>
    </DataSourceContext.Provider>
  );
}

/** One page of WIRE rows: `time` is the bar's OPENING edge, so it covers [time, time+60). */
function wireRows(oldestCovered: number, count: number, price = 100) {
  return Array.from({ length: count }, (_, i) => ({
    time: oldestCovered + i * 60,
    open: price,
    high: price + 1,
    low: price - 1,
    close: price,
    volume: 10,
  }));
}

afterEach(() => {
  liveController?.destroy();
  liveController = null;
  document.body.innerHTML = '';
});

describe('useChartLocate — the wire bar axis', () => {
  it('keeps a paged row on the minute it covers, and pages on that same stamp', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_bars', { bars: wireRows(T0 - 120 * 60, 60) });
    const controller = makeController();
    // Seed the buffer with 10 minutes, then ask for a `t` two hours older so the hook
    // has to page. `replaceMinuteHistory` takes CHART-axis bars (it is fed by
    // `useChartHistory`'s already-restamped rows), so these are opening-edge.
    controller.replaceMinuteHistory(
      Array.from({ length: 10 }, (_, i) => ({
        time: T0 + i * 60,
        open: 100,
        high: 101,
        low: 99,
        close: 100,
        volume: 10,
        bidVolume: 5,
        askVolume: 5,
      })),
    );

    await act(async () => {
      renderHook(() => useChartLocate(controller, 'gc', T0 - 90 * 60), { wrapper: makeWrapper(ds) });
      for (let i = 0; i < 8; i++) await Promise.resolve();
    });

    const page = ds.requests.find((r) => r.action === 'get_bars');
    expect(page).toBeDefined();
    // The buffer's oldest bar is T0 and the server stores that minute at T0, so the cursor
    // IS T0: paging is strictly before it, which is exactly the bar already held. Written
    // as a literal so a converter reintroduced on this path cannot agree with the guard
    // meant to catch it.
    expect(page?.params?.before).toBe(T0);

    // The oldest row of the page is stamped T0 - 120*60 and stays on that minute.
    expect(controller.oldestRawEpoch()).toBe(T0 - 120 * 60);
  });
});
