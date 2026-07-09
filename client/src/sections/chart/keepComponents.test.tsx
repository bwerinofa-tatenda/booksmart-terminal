/**
 * Phase 5b — KEEP-component re-home verification.
 *
 * The two chart KEEP components re-homed in this phase are CVDChart (delta/CVD,
 * bottom strip) and LargeTradeTracker (large trades). This suite asserts the
 * P5b verification contract:
 *   - both KEEP components mount in the new layout and still SUBSCRIBE to their
 *     live events (DELTA / TRADE)
 *   - CVDChart's `timeWindow` sync is preserved — a store `timeWindow` change
 *     triggers a redraw (the pan-in-sync wiring)
 *
 * The chart core (lightweight-charts) is NOT involved here; these components
 * are canvas/DOM only, so we stub the 2D canvas context jsdom doesn't provide.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

import CVDChart from "@/components/charts/CVDChart";
import LargeTradeTracker from "@/components/panels/LargeTradeTracker";
import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { MockDataSource } from "@/services/data-source/MockDataSource";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store/index.ts";
import type { DeltaUpdate, TimeframeData } from "@/types/events";

// ---- minimal 2D canvas context so CVDChart's draw() runs under jsdom ----
function fakeCtx() {
  const noop = () => {};
  return {
    clearRect: vi.fn(),
    scale: noop,
    beginPath: noop,
    moveTo: noop,
    lineTo: noop,
    stroke: noop,
    fill: noop,
    fillRect: noop,
    arc: noop,
    arcTo: noop,
    closePath: noop,
    save: noop,
    restore: noop,
    fillText: noop,
    measureText: () => ({ width: 0 }),
    setLineDash: noop,
    fillStyle: "",
    strokeStyle: "",
    lineWidth: 1,
    font: "",
    textAlign: "left" as CanvasTextAlign,
    textBaseline: "top" as CanvasTextBaseline,
  };
}

let lastCtx: ReturnType<typeof fakeCtx>;
let container: HTMLDivElement;
let root: Root;
let ds: MockDataSource;
let rafQueue: FrameRequestCallback[];

beforeEach(() => {
  localStorage.clear();
  rafQueue = [];
  vi.stubGlobal("requestAnimationFrame", (cb: FrameRequestCallback) => {
    rafQueue.push(cb);
    return rafQueue.length;
  });
  vi.stubGlobal("cancelAnimationFrame", () => {});
  lastCtx = fakeCtx();
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockImplementation(
    () => lastCtx as unknown as CanvasRenderingContext2D,
  );
  (globalThis as { ResizeObserver?: unknown }).ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
  ds = new MockDataSource();
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  localStorage.clear();
});

function flushRaf() {
  const q = rafQueue;
  rafQueue = [];
  for (const cb of q) cb(0);
}

function tf(): TimeframeData {
  return {
    delta: 0,
    buy_volume: 10,
    sell_volume: 5,
    imbalance: 0,
    delta_rate: 0,
    bias: "BULLISH",
    trade_count: 3,
    returns_pct: 0.001,
  };
}

function deltaUpdate(): DeltaUpdate {
  return {
    instrument: "GC",
    timestamp: "2026-06-20T00:00:00Z",
    timeframes: {
      "5m": tf(),
      "10m": tf(),
      "15m": tf(),
      "30m": tf(),
      "1h": tf(),
      "4h": tf(),
    },
    session_cvd: 100,
    alignment: "ALIGNED_BULLISH",
    alignment_score: 0.8,
  };
}

describe("Phase 5b — KEEP components re-home", () => {
  it("CVDChart mounts and subscribes to DELTA in the new layout", () => {
    const subscribe = vi.spyOn(ds, "subscribe");
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <CVDChart />
        </DataSourceProvider>,
      );
    });
    const subscribedEvents = subscribe.mock.calls.map((c) => c[0]);
    expect(subscribedEvents).toContain(EventType.DELTA);
  });

  it("LargeTradeTracker mounts and subscribes to TRADE in the new layout", () => {
    const subscribe = vi.spyOn(ds, "subscribe");
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <LargeTradeTracker />
        </DataSourceProvider>,
      );
    });
    const subscribedEvents = subscribe.mock.calls.map((c) => c[0]);
    expect(subscribedEvents).toContain(EventType.TRADE);
  });

  it("CVDChart timeWindow sync is preserved — a timeWindow change redraws", () => {
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <CVDChart />
        </DataSourceProvider>,
      );
    });

    // Seed data + flush the initial mount-driven draw.
    act(() => {
      ds.publish(EventType.DELTA, deltaUpdate());
    });
    act(() => flushRaf());

    // Baseline: clear the redraw counter, then pan the chart by changing the
    // store timeWindow (what ChartShell's hooks do as the chart pans).
    lastCtx.clearRect.mockClear();
    act(() => {
      useStore.getState().setTimeWindow(1234);
    });
    act(() => flushRaf());

    // The timeWindow effect scheduled a redraw → draw() ran → clearRect called.
    expect(lastCtx.clearRect).toHaveBeenCalled();
  });
});
