/**
 * Phase 5a — ChartShell + hooks parity / behaviour / perf tests.
 *
 * `lightweight-charts` is mocked with a fake chart (jsdom has no canvas) so the
 * VERBATIM-ported create/feed/timeframe logic runs unchanged while we inspect
 * what it did. Overlays are mocked out so these tests isolate the chart-core
 * seam (overlays are re-homed in Phase 6).
 *
 * Covers the Phase 5a verification list:
 *   - ChartContext.adjustTime PARITY (known series → identical coordinates)
 *   - usePriceFeed: BBO-vs-TRADE watchdog fallback, monotonic dedup,
 *     theme-rebuild buffer replay
 *   - useTimeframeView / live-edge: free-zoom guard + live-edge hysteresis
 *   - PERF: a tick does NOT re-render ChartShell
 */
import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

import {
  lightweightChartsMock,
  lastFakeChart,
  resetFakeChart,
} from "./testFakeChart";

vi.mock("lightweight-charts", () => lightweightChartsMock());

// Isolate the chart-core seam. After Phase 5b the only KEPT overlay is
// LargeTradeMarkers; its mock does double duty — it captures the ChartContext
// (it renders INSIDE the provider) so the parity test can read `adjustTime`,
// and its render count tracks ChartShell re-renders for the perf gate.
const ctxHolder: { adjustTime: ((raw: number) => number) | null } = {
  adjustTime: null,
};

/** Read the captured adjustTime, breaking TS control-flow narrowing from the
 *  `ctxHolder.adjustTime = null` reset lines (the value is set asynchronously
 *  by the mocked overlay during mount). */
function capturedAdjustTime(): (raw: number) => number {
  const fn = ctxHolder.adjustTime;
  if (!fn) throw new Error("adjustTime not captured");
  return fn;
}

const overlayRenderCounter = { count: 0 };
// The LargeTradeMarkers v5 primitive (Phase 6) doubles as the perf-gate /
// context-capture probe: it renders inside the provider, so it sees ChartShell
// re-renders and can read `adjustTime`.
vi.mock("./drawing/LargeTradeMarkersPrimitive.tsx", async () => {
  const { useChartContext } = await import("./chartContext");
  const { useEffect } = await import("react");
  function CaptureContext() {
    // Count every render of this in-provider child as a proxy for ChartShell
    // re-renders (perf gate). Direct outer-var mutation in a component body is
    // exactly what the perf test needs to observe, hence the disable.
    // eslint-disable-next-line react-hooks/immutability
    overlayRenderCounter.count += 1;
    const { adjustTime } = useChartContext();
    useEffect(() => {
      ctxHolder.adjustTime = adjustTime;
    }, [adjustTime]);
    return null;
  }
  return { default: CaptureContext };
});

// The other Phase 6 visualizations attach canvas overlays / series primitives
// that jsdom + the fake chart cannot host; mock them inert so the chart-core
// seam stays isolated (they have their own dedicated tests).
vi.mock("./primitives/VolumeProfile.tsx", () => ({ default: () => null }));
vi.mock("./primitives/BookmapDepthBars.tsx", () => ({ default: () => null }));
vi.mock("./drawing/DrawingLayer.tsx", () => ({ default: () => null }));
vi.mock("./drawing/DrawingToolbar.tsx", () => ({ default: () => null }));

// SymbolSearch + the toolbar's settings popover are not under test here; the
// toolbar itself renders (it reads chart refs) but its lucide icons + store
// reads are inert in jsdom. No mocks needed.

import ChartShell from "./ChartShell";
import { adjustTimeMonotonic } from "@/components/charts/timeUtils";
import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { MockDataSource } from "@/services/data-source/MockDataSource";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store/index.ts";

// ---- jsdom polyfills the ported lifecycle needs ----
class FakeResizeObserver {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}

let rafQueue: FrameRequestCallback[] = [];
function flushRaf() {
  const q = rafQueue;
  rafQueue = [];
  for (const cb of q) cb(0);
}

let container: HTMLDivElement;
let root: Root;
let ds: MockDataSource;

beforeEach(() => {
  vi.useFakeTimers();
  (globalThis as { ResizeObserver?: unknown }).ResizeObserver =
    FakeResizeObserver;
  rafQueue = [];
  vi.stubGlobal("requestAnimationFrame", (cb: FrameRequestCallback) => {
    rafQueue.push(cb);
    return rafQueue.length;
  });
  vi.stubGlobal("cancelAnimationFrame", () => {});
  // Deterministic store baseline.
  useStore.setState({
    theme: "dark",
    chartType: "line",
    chartTimeframe: "30m",
    bottomOverlay: "none",
    isFreeZoom: false,
    wheelMode: "zoom",
    resolvedInstrument: "",
    // useHistoryBackfill gates its get_bars request on a live connection; the
    // happy-path tests assume the socket is already open. The cold-socket race
    // is covered by its own test below.
    connectionStatus: "connected",
  });
  resetFakeChart();
  ds = new MockDataSource();
  // ChartShell now backfills via get_bars on mount; register a default empty
  // reply so the non-backfill tests don't log a caught request rejection. The
  // backfill tests override this handler with canned bars.
  ds.setRequestHandler("get_bars", () => ({ instrument: "", bars: [] }));
  container = document.createElement("div");
  // Give the container non-zero dimensions for clientWidth/Height reads.
  Object.defineProperty(container, "clientWidth", { value: 800, configurable: true });
  Object.defineProperty(container, "clientHeight", { value: 600, configurable: true });
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function mountShell() {
  act(() => {
    root.render(
      <DataSourceProvider dataSource={ds}>
        <ChartShell />
      </DataSourceProvider>,
    );
  });
  // buildChart runs inside requestAnimationFrame.
  act(() => {
    flushRaf();
  });
}

function tradeEvent(isoTs: string, price: number, volume = 1, side: "BUY" | "SELL" = "BUY") {
  return {
    instrument: "GC",
    exchange_timestamp: isoTs,
    price,
    volume,
    side,
    trade_id: `${isoTs}-${price}`,
  };
}

// Flush the microtask queue (request() resolves on a microtask). Wrapped in act
// so React state updates from the resolved hook are applied. Fake timers do not
// gate microtasks, so a couple of awaited Promise.resolve() turns suffice.
async function flushMicrotasks() {
  await act(async () => {
    await Promise.resolve();
    await Promise.resolve();
  });
}

/** Build N ascending synthetic minute bars ending at `endEpoch` (UTC seconds). */
function makeBars(n: number, endEpoch: number, startPrice = 100) {
  const bars = [];
  for (let i = 0; i < n; i++) {
    const time = endEpoch - (n - 1 - i) * 60;
    bars.push({
      time,
      open: startPrice + i,
      high: startPrice + i + 0.5,
      low: startPrice + i - 0.5,
      close: startPrice + i,
      volume: 100,
    });
  }
  return bars;
}

describe("ChartShell — chart lifecycle", () => {
  it("creates a chart + line series and a live price line on mount", () => {
    mountShell();
    expect(lastFakeChart).not.toBeNull();
    // Line series + (no bottom overlay) = exactly one series.
    expect(lastFakeChart!.series.length).toBe(1);
    expect(lastFakeChart!.series[0].priceLineOptions.length).toBe(1);
  });
});

describe("chart-type switch — series swap (no chart rebuild)", () => {
  it("swaps only the price series on the SAME chart (no rebuild)", () => {
    mountShell();
    const chart = lastFakeChart!;
    // Seed a couple of ticks so seedSeriesFromBuffer has data to setData on the
    // new series after the swap.
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:01Z", 100));
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:02Z", 101));
    });
    const seriesBefore = chart.series.length;

    act(() => {
      useStore.getState().setChartType("candle");
    });

    // SAME chart object — createChart was NOT called again (no full rebuild) and
    // the chart was never removed.
    expect(lastFakeChart).toBe(chart);
    expect(chart.removed).toBe(false);
    // A new price series was added (fake removeSeries is a no-op, so the array
    // grows by one).
    expect(chart.series.length).toBe(seriesBefore + 1);

    // The newest series got the buffer replay (setData) + a recreated price line.
    const newSeries = chart.series.at(-1)!;
    expect(newSeries.setDataCalls.length).toBeGreaterThan(0);
    expect(newSeries.priceLineOptions.length).toBe(1);
  });

  it("does NOT swap on first mount (skips the initial run)", () => {
    mountShell();
    // chartType is "line" at mount; exactly one price series exists (line series
    // + no bottom overlay). A spurious initial swap would have added a second.
    expect(lastFakeChart!.series.length).toBe(1);
  });

  it("line → candle → bar → line keeps the live feed targeting the new series", () => {
    mountShell();
    const chart = lastFakeChart!;

    const cycle: Array<["candle" | "bar" | "line", "ohlc" | "line"]> = [
      ["candle", "ohlc"],
      ["bar", "ohlc"],
      ["line", "line"],
    ];
    let ts = 0;
    for (const [type, shape] of cycle) {
      act(() => {
        useStore.getState().setChartType(type);
      });
      const series = chart.series.at(-1)!;
      const before = series.updates.length;
      ts += 1;
      act(() => {
        ds.publish(EventType.PRICE_TICK, {
          price: 200 + ts,
          timestamp: `2026-06-20T01:00:${String(ts).padStart(2, "0")}Z`,
        });
      });
      // The live tick landed on the CURRENT (newest) series.
      expect(series.updates.length).toBe(before + 1);
      const last = series.updates.at(-1)!;
      if (shape === "ohlc") {
        expect(last).toHaveProperty("open");
        expect(last).toHaveProperty("close");
      } else {
        expect(last).toHaveProperty("value");
      }
    }
    // Still the same chart for the whole cycle (no rebuild on any switch).
    expect(lastFakeChart).toBe(chart);
    expect(chart.removed).toBe(false);
  });

  it("fans out chartReady on a switch but a tick burst still does not re-render", () => {
    overlayRenderCounter.count = 0;
    mountShell();
    const baseline = overlayRenderCounter.count;

    act(() => {
      useStore.getState().setChartType("candle");
    });
    // The chartReady bump re-renders the in-provider overlay probe at least once.
    const afterSwap = overlayRenderCounter.count;
    expect(afterSwap).toBeGreaterThan(baseline);

    // PERF invariant survives the swap: a hot-path tick burst adds no renders.
    act(() => {
      for (let i = 1; i <= 50; i++) {
        ds.publish(EventType.PRICE_TICK, {
          price: 300 + i,
          timestamp: `2026-06-20T02:00:${String(i).padStart(2, "0")}Z`,
        });
      }
    });
    expect(overlayRenderCounter.count).toBe(afterSwap);
  });
});

describe("usePriceFeed — BBO priority + watchdog fallback", () => {
  it("PRICE_TICK drives the line and suppresses TRADE while BBO is active", () => {
    mountShell();
    const series = lastFakeChart!.series[0];

    act(() => {
      ds.publish(EventType.PRICE_TICK, { price: 100, timestamp: "2026-06-20T00:00:00Z" });
    });
    const afterBbo = series.updates.length;
    expect(afterBbo).toBeGreaterThan(0);

    // While BBO is active, a TRADE must NOT add a price-line update.
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:01Z", 101));
    });
    expect(series.updates.length).toBe(afterBbo);
  });

  it("falls back to TRADE-driven pricing after 5s of BBO silence", () => {
    mountShell();
    const series = lastFakeChart!.series[0];

    act(() => {
      ds.publish(EventType.PRICE_TICK, { price: 100, timestamp: "2026-06-20T00:00:00Z" });
    });
    const afterBbo = series.updates.length;

    // Advance past the 5s watchdog → hasBbo flips false.
    act(() => {
      vi.advanceTimersByTime(5001);
    });

    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:10Z", 105));
    });
    // TRADE now drives the line again.
    expect(series.updates.length).toBe(afterBbo + 1);
  });
});

describe("usePriceFeed — monotonic dedup", () => {
  it("skips a same-price tick at an equal/earlier time (dedup)", () => {
    mountShell();
    const series = lastFakeChart!.series[0];

    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:05Z", 100));
    });
    const afterFirst = series.updates.length;

    // Same price, SAME timestamp → deduped (no new update).
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:05Z", 100));
    });
    expect(series.updates.length).toBe(afterFirst);

    // Different price at the same timestamp → emitted at lastTime+1 (monotonic).
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:05Z", 101));
    });
    expect(series.updates.length).toBe(afterFirst + 1);
  });
});

describe("usePriceFeed — theme-rebuild buffer replay", () => {
  it("replays the 200k backing buffer into the new series on theme change", () => {
    mountShell();
    // Seed a few ticks into the backing buffer.
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:01Z", 100));
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:02Z", 101));
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:03Z", 102));
    });

    // Flip theme → chart rebuilds (new fake chart + series).
    act(() => {
      useStore.getState().setTheme("light");
    });
    act(() => {
      flushRaf();
    });

    const newSeries = lastFakeChart!.series[0];
    // The buffer was replayed via setData on the freshly-created series.
    expect(newSeries.setDataCalls.length).toBeGreaterThan(0);
    const replayed = newSeries.setDataCalls[0] as Array<{ value: number }>;
    expect(replayed.length).toBe(3);
    expect(replayed.map((p) => p.value)).toEqual([100, 101, 102]);
  });
});

describe("live-edge hysteresis + free-zoom guard", () => {
  it("does NOT flip into free-zoom on a programmatic range change (slide)", () => {
    mountShell();
    // A live tick triggers a programmatic applyTimeframeRange (sets the guard).
    act(() => {
      ds.publish(EventType.TRADE, tradeEvent("2026-06-20T00:00:01Z", 100));
    });
    // The visible-range subscription fires during the programmatic change.
    // Simulate the chart reporting a scrolled-back range *while* the
    // programmatic flag would have been set — here we assert that a normal
    // at-edge range never trips free-zoom.
    const cb = lastFakeChart!.rangeCb!;
    act(() => {
      cb({ from: 0, to: 0 }); // dataLength small → atEdge true → no free-zoom
    });
    expect(useStore.getState().isFreeZoom).toBe(false);
  });

  it("hysteresis: leaving the live edge requires scrolling back beyond the wide tolerance", () => {
    mountShell();
    // Build up a backing buffer so dataLength is meaningful.
    act(() => {
      for (let i = 1; i <= 60; i++) {
        ds.publish(
          EventType.TRADE,
          tradeEvent(`2026-06-20T00:${String(i).padStart(2, "0")}:00Z`, 100 + i),
        );
      }
    });
    const cb = lastFakeChart!.rangeCb!;
    const dataLength = 60;

    // Start at edge (to >= dataLength - 2). Then report a small scroll-back
    // (within the 20-bar tolerance): should STAY at edge → no free-zoom.
    act(() => {
      cb({ from: dataLength - 30, to: dataLength - 5 });
    });
    expect(useStore.getState().isFreeZoom).toBe(false);

    // Now scroll back BEYOND the 20-bar tolerance → leaves edge → free-zoom on.
    act(() => {
      cb({ from: 0, to: dataLength - 25 });
    });
    expect(useStore.getState().isFreeZoom).toBe(true);
  });
});

describe("ChartContext.adjustTime — PARITY", () => {
  it("maps a known input series to coordinates identical to adjustTimeMonotonic", () => {
    ctxHolder.adjustTime = null;
    mountShell();

    expect(ctxHolder.adjustTime).toBeTypeOf("function");
    const adjustTime = capturedAdjustTime();

    // No feed has run, so the shared lastTimeRef is 0; each call is independent
    // and must mirror the pure helper against last=0 (the pre-port behaviour).
    const raws = [
      1_744_780_800,
      1_744_780_800.25,
      1_744_780_801,
      1_744_780_800.5, // backwards relative to 0? no — all > 0, so passthrough
      1_744_780_802.75,
    ];
    for (const raw of raws) {
      expect(adjustTime(raw)).toBe(adjustTimeMonotonic(raw, 0));
    }

    // And the clamp branch: a raw that local-shifts to <= lastTimeRef returns
    // lastTimeRef. With lastTimeRef==0, only a raw shifting to <=0 clamps;
    // the pure helper is the single source of truth either way.
    expect(adjustTime(0)).toBe(adjustTimeMonotonic(0, 0));
  });

  it("advances with the live feed's lastTimeRef (overlay markers stay aligned)", () => {
    ctxHolder.adjustTime = null;
    mountShell();
    const adjustTime = capturedAdjustTime();

    // Drive the feed so lastTimeRef advances to a known local-shifted value.
    act(() => {
      ds.publish(EventType.PRICE_TICK, {
        price: 100,
        timestamp: "2026-06-20T00:00:10Z",
      });
    });

    // A raw timestamp EARLIER than the feed's last tick must clamp to the same
    // value the feed clamped to — proving overlays read the shared monotonic
    // clock, identical to the monolith.
    const earlierRaw = Math.floor(
      new Date("2026-06-20T00:00:05Z").getTime() / 1000,
    );
    const out = adjustTime(earlierRaw);
    const expectedLast = adjustTimeMonotonic(
      Math.floor(new Date("2026-06-20T00:00:10Z").getTime() / 1000),
      0,
    );
    expect(out).toBe(expectedLast);
  });
});

describe("useHistoryBackfill — past bars seed the chart + scroll-back", () => {
  it("seeds the line series from get_bars (past data precedes live)", async () => {
    const endEpoch = Math.floor(
      new Date("2026-06-20T00:00:00Z").getTime() / 1000,
    );
    const bars = makeBars(120, endEpoch, 200);
    ds.setRequestHandler("get_bars", () => ({ instrument: "GCQ6", bars }));

    mountShell();
    await flushMicrotasks();

    const series = lastFakeChart!.series[0];
    // The backfill seeded the buffer via setData on the freshly-built series.
    expect(series.setDataCalls.length).toBeGreaterThan(0);
    const seeded = series.setDataCalls[series.setDataCalls.length - 1] as Array<{
      time: number;
      value: number;
    }>;
    expect(seeded.length).toBe(120);
    // Local-shifted but strictly ascending, and the values are the bar closes.
    for (let i = 1; i < seeded.length; i++) {
      expect(seeded[i].time).toBeGreaterThan(seeded[i - 1].time);
    }
    expect(seeded[0].value).toBe(200);

    // resolved instrument was published to the store for the trade tracker.
    expect(useStore.getState().resolvedInstrument).toBe("GCQ6");
  });

  it("joins live ticks AFTER history (monotonic, no rejection)", async () => {
    const endEpoch = Math.floor(
      new Date("2026-06-20T00:00:00Z").getTime() / 1000,
    );
    const bars = makeBars(60, endEpoch, 200);
    ds.setRequestHandler("get_bars", () => ({ instrument: "GCQ6", bars }));

    mountShell();
    await flushMicrotasks();

    const series = lastFakeChart!.series[0];
    // Capture the last HISTORY time the backfill seeded (before any live tick).
    const seededHistory = series.setDataCalls[
      series.setDataCalls.length - 1
    ] as Array<{ time: number }>;
    const lastHistoryTime = seededHistory[seededHistory.length - 1].time;
    const updatesBefore = series.updates.length;

    // A live tick AFTER the last history bar's time must be accepted.
    act(() => {
      ds.publish(EventType.PRICE_TICK, {
        price: 999,
        timestamp: "2026-06-20T00:05:00Z",
      });
    });
    expect(series.updates.length).toBe(updatesBefore + 1);
    const lastUpdate = series.updates[series.updates.length - 1] as {
      time: number;
      value: number;
    };
    expect(lastUpdate.value).toBe(999);
    // The live point's time is strictly greater than the last history time
    // (monotonic join: lastTimeRef was seeded from history).
    expect(lastUpdate.time).toBeGreaterThan(lastHistoryTime);
  });

  it("scroll-back: dragging left into history flips off the live edge", async () => {
    const endEpoch = Math.floor(
      new Date("2026-06-20T00:00:00Z").getTime() / 1000,
    );
    const bars = makeBars(120, endEpoch, 200);
    ds.setRequestHandler("get_bars", () => ({ instrument: "GCQ6", bars }));

    mountShell();
    await flushMicrotasks();

    const cb = lastFakeChart!.rangeCb!;
    const dataLength = 120;

    // Start at the live edge.
    act(() => {
      cb({ from: dataLength - 30, to: dataLength - 1 });
    });
    expect(useStore.getState().isFreeZoom).toBe(false);

    // Drag left into the historical region (beyond the 20-bar tolerance):
    // leaves the live edge → free-zoom on, and the buffer still holds history.
    act(() => {
      cb({ from: 0, to: dataLength - 60 });
    });
    expect(useStore.getState().isFreeZoom).toBe(true);
    // History was not dropped — the series still reflects the seeded points.
    const seeded = lastFakeChart!.series[0].setDataCalls.at(-1) as unknown[];
    expect(seeded.length).toBe(120);
  });

  it("cold socket: defers get_bars until the connection is live, then seeds", async () => {
    // Mount while the socket is still CONNECTING (the real cold-load order:
    // ChartShell is the landing view and mounts before onopen). Count handler
    // hits so we can prove the request is not fired before the gate opens.
    let calls = 0;
    const endEpoch = Math.floor(
      new Date("2026-06-20T00:00:00Z").getTime() / 1000,
    );
    const bars = makeBars(120, endEpoch, 200);
    ds.setRequestHandler("get_bars", () => {
      calls += 1;
      return { instrument: "GCQ6", bars };
    });
    useStore.setState({ connectionStatus: "connecting" });

    mountShell();
    await flushMicrotasks();

    // Gate closed: no request, no seed, instrument unresolved.
    expect(calls).toBe(0);
    expect(lastFakeChart!.series[0].setDataCalls.length).toBe(0);
    expect(useStore.getState().resolvedInstrument).toBe("");

    // Connection opens (worker posts "connected" → setConnectionStatus).
    await act(async () => {
      useStore.setState({ connectionStatus: "connected" });
    });
    await flushMicrotasks();

    // Gate opened: the request fired exactly once and seeded the chart.
    expect(calls).toBe(1);
    const series = lastFakeChart!.series[0];
    expect(series.setDataCalls.length).toBeGreaterThan(0);
    const seeded = series.setDataCalls.at(-1) as Array<{ value: number }>;
    expect(seeded.length).toBe(120);
    expect(useStore.getState().resolvedInstrument).toBe("GCQ6");
  });

  it("degrades to no seed when get_bars returns empty", async () => {
    ds.setRequestHandler("get_bars", () => ({ instrument: "", bars: [] }));
    mountShell();
    await flushMicrotasks();
    // No history → series got no setData (line buffer empty on a fresh mount).
    const series = lastFakeChart!.series[0];
    expect(series.setDataCalls.length).toBe(0);
    expect(useStore.getState().resolvedInstrument).toBe("");
  });
});

describe("PERF — a tick does not re-render ChartShell", () => {
  it("never re-renders the shell tree on TRADE/PRICE_TICK", () => {
    overlayRenderCounter.count = 0;
    mountShell();

    const baseline = overlayRenderCounter.count;
    expect(baseline).toBeGreaterThan(0);

    // Fire a burst of hot-path ticks.
    act(() => {
      for (let i = 1; i <= 50; i++) {
        ds.publish(
          EventType.PRICE_TICK,
          { price: 100 + i, timestamp: `2026-06-20T00:00:${String(i).padStart(2, "0")}Z` },
        );
        ds.publish(
          EventType.TRADE,
          tradeEvent(`2026-06-20T00:01:${String(i).padStart(2, "0")}Z`, 200 + i),
        );
      }
    });

    // Hot-path state lives in refs → no React re-render of ChartShell's tree.
    expect(overlayRenderCounter.count).toBe(baseline);
  });
});
