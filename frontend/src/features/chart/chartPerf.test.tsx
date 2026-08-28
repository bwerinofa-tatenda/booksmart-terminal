/**
 * HARD perf gate (§5 P4a): publish 500 mock TRADEs synchronously and assert
 *   (1) ZERO React re-renders of the ChartPage subtree, and
 *   (2) ≤1 engine draw scheduled per rAF frame.
 * Runs in StrictMode; the single post-flush draw also proves exactly ONE live
 * controller/engine (a leaked StrictMode double would draw twice).
 */

import { Profiler, StrictMode, type ReactNode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { DataSourceContext } from '../../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import type { ConnectionSnapshot, DataSource, Unsubscribe } from '../../services/datasource/DataSource';
import type { ContractEventType } from '../../types/events';
import type { ProductId } from '../../products/registry';
import { ChartEngine } from './engine/ChartEngine';
import { ChartPage } from './ChartPage';

const NOW = 1_704_067_200; // 60-aligned epoch seconds

/** Deterministic 1-min bar rows for the initial `get_bars` load. */
function initialBars(count: number): Record<string, unknown>[] {
  return Array.from({ length: count }, (_, i) => {
    const price = 2650 + Math.sin(i / 9) * 5;
    return {
      time: NOW - (count - 1 - i) * 60,
      open: price,
      high: price + 1,
      low: price - 1,
      close: price,
      volume: 20,
      bidVolume: 10,
      askVolume: 10,
    };
  });
}

/** Hand-rolled DataSource we can pump exactly 500 TRADEs through. */
class TestDataSource implements DataSource {
  private readonly subs = new Map<string, Set<(p: unknown) => void>>();
  subscribe<T = unknown>(product: ProductId, eventType: ContractEventType, cb: (p: T) => void): Unsubscribe {
    const key = `${product}:${eventType}`;
    let set = this.subs.get(key);
    if (!set) {
      set = new Set();
      this.subs.set(key, set);
    }
    const fn = cb as (p: unknown) => void;
    set.add(fn);
    return () => set.delete(fn);
  }
  emit(product: ProductId, eventType: ContractEventType, payload: unknown): void {
    this.subs.get(`${product}:${eventType}`)?.forEach((cb) => cb(payload));
  }
  /** Count of live listeners for a topic (one-live-set assertion). */
  listenerCount(product: ProductId, eventType: ContractEventType): number {
    return this.subs.get(`${product}:${eventType}`)?.size ?? 0;
  }
  request<T = unknown>(_product: ProductId, action: string, params?: Record<string, unknown>): Promise<T> {
    if (action === 'get_bars') {
      const bars = params?.before === undefined ? initialBars(1440) : [];
      return Promise.resolve({ instrument: 'GCQ6', bars } as T);
    }
    if (action === 'get_history') return Promise.resolve({ instrument: 'GCQ6', rows: [] } as T);
    if (action === 'get_hello') return Promise.resolve({ product: MOCK_PRODUCT_FACTS.gc, server: {} } as T);
    return Promise.resolve({} as T);
  }
  replaceTopics(_p: ProductId, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    return Promise.resolve(topics);
  }
  connectionState(): ConnectionSnapshot {
    return { state: 'connected', since: Date.now(), topics: [], lastError: null };
  }
  destroy(): void {}
}

const productValue: ProductContextValue = {
  active: 'gc',
  section: 'chart',
  facts: { gc: MOCK_PRODUCT_FACTS.gc },
  closes: {},
};

function Harness({ ds, onCommit }: { ds: DataSource; onCommit: () => void }): ReactNode {
  return (
    <StrictMode>
      <MemoryRouter>
        <DataSourceContext.Provider value={ds}>
          <ProductContext.Provider value={productValue}>
            <Profiler id="chart" onRender={onCommit}>
              <ChartPage />
            </Profiler>
          </ProductContext.Provider>
        </DataSourceContext.Provider>
      </MemoryRouter>
    </StrictMode>
  );
}

/* -- manual rAF queue (deterministic frames) ------------------------------- */
let rafCbs = new Map<number, FrameRequestCallback>();
let rafId = 0;
const origRaf = globalThis.requestAnimationFrame;
const origCancel = globalThis.cancelAnimationFrame;

function installManualRaf(): void {
  rafCbs = new Map();
  rafId = 0;
  globalThis.requestAnimationFrame = (cb: FrameRequestCallback): number => {
    const id = ++rafId;
    rafCbs.set(id, cb);
    return id;
  };
  globalThis.cancelAnimationFrame = (id: number): void => {
    rafCbs.delete(id);
  };
}
function flushRaf(): number {
  const pending = [...rafCbs.values()];
  rafCbs.clear();
  for (const cb of pending) cb(0);
  return pending.length;
}
function pendingFrames(): number {
  return rafCbs.size;
}

afterEach(() => {
  globalThis.requestAnimationFrame = origRaf;
  globalThis.cancelAnimationFrame = origCancel;
  vi.restoreAllMocks();
});

describe('chart perf gate', () => {
  it('500 TRADEs → 0 ChartPage re-renders and ≤1 draw per rAF frame', async () => {
    installManualRaf();
    // give the canvas a non-zero layout so draw() runs its body
    vi.spyOn(HTMLDivElement.prototype, 'clientWidth', 'get').mockReturnValue(1000);
    vi.spyOn(HTMLDivElement.prototype, 'clientHeight', 'get').mockReturnValue(500);
    const drawSpy = vi.spyOn(ChartEngine.prototype, 'draw');

    const ds = new TestDataSource();
    let commits = 0;

    await act(async () => {
      render(<Harness ds={ds} onCommit={() => (commits += 1)} />);
    });
    // settle: flush promises (history load) + frames until stable
    for (let i = 0; i < 12; i++) {
      await act(async () => {
        await Promise.resolve();
        flushRaf();
      });
    }

    // TWO live TRADE listeners, one per consumer: `useChartData` builds the bars and
    // `useOverlayData` holds D383's raw-tape ring. It was 1 before that ring existed.
    // The StrictMode create/destroy guard this line carried is NOT lost by widening it:
    // a leaked double-mount doubles EVERY subscription, so PRICE_TICK on the next line
    // still catches it with one consumer and no ambiguity.
    expect(ds.listenerCount('gc', 'TRADE')).toBe(2);
    expect(ds.listenerCount('gc', 'PRICE_TICK')).toBe(1);

    // baseline reset — measure only the trade phase
    commits = 0;
    drawSpy.mockClear();

    // publish 500 TRADEs synchronously (unique ids, non-decreasing ts)
    await act(async () => {
      for (let i = 0; i < 500; i++) {
        ds.emit('gc', 'TRADE', {
          eventType: 'TRADE',
          instrument: 'GCQ6',
          exchange_timestamp: NOW + i,
          price: 2650 + (i % 7) * 0.1,
          volume: 3,
          side: i % 2 ? 'BUY' : 'SELL',
          trade_id: `t${i}`,
        });
      }
    });

    // (1) zero React re-renders of the ChartPage subtree
    expect(commits).toBe(0);

    // (2) 500 invalidations coalesced to a SINGLE booking, and that booking is a draw.
    // The two are asserted apart because `pendingFrames` counts rAF callbacks of every
    // kind rather than draws: since MH6b the engine books its own for the marker hover,
    // so the numbers coincide only in a scenario like this one, which never moves the
    // pointer. Read as a draw count it would report a later booking of another kind as
    // an extra draw, which is the opposite of what this gate is for.
    expect(pendingFrames()).toBe(1);
    // Nothing drew synchronously: the trades reached the engine and left a booking, so
    // the count above is a schedule and not a tally of work already done.
    expect(drawSpy).toHaveBeenCalledTimes(0);
    const ran = flushRaf();
    expect(ran).toBe(1);
    // and exactly one draw ran (one live engine — no StrictMode double)
    expect(drawSpy).toHaveBeenCalledTimes(1);
  });
});
