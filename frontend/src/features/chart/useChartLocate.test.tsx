/**
 * `useChartLocate` pages backward to reach a `?t=` the buffer does not hold. It is the
 * second `get_bars` consumer, and it crosses the same two axes as `useChartHistory`:
 * the reply's rows are restamped onto the minute they COVER, while the `before` cursor
 * has to go back onto the server's stored closing-edge stamp.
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

/** One page of WIRE rows: `time` is the bar's CLOSING edge, so it covers [time-60, time). */
function wireRows(oldestCovered: number, count: number, price = 100) {
  return Array.from({ length: count }, (_, i) => ({
    time: oldestCovered + i * 60 + 60,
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
  it('restamps a paged row onto the minute it covers, and pages on the wire stamp', async () => {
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
    // The buffer's oldest bar was T0 (opening edge); the row the server stores for that
    // minute is stamped T0 + 60, and paging is STRICTLY BEFORE the cursor. Written as a
    // literal rather than through `toWireBarEpoch`, so a broken converter cannot agree
    // with the assertion that is supposed to catch it.
    expect(page?.params?.before).toBe(T0 + 60);

    // The oldest row of the page carries wire stamp (T0 - 120*60) + 60 and must land on
    // the minute it covers.
    expect(controller.oldestRawEpoch()).toBe(T0 - 120 * 60);
  });
});
