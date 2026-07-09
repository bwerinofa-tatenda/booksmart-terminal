/**
 * Phase 5a test harness — a fake `lightweight-charts` instance.
 *
 * jsdom has no canvas, so the real `createChart` cannot run under vitest. These
 * fakes capture the exact API surface `useChartInstance` / `usePriceFeed` /
 * `useTimeframeView` call, so the VERBATIM-ported logic executes unchanged while
 * tests inspect what it did (series updates, visible-range calls, the captured
 * visible-logical-range subscription, applied options).
 *
 * Imported by the chart hook tests via `vi.mock('lightweight-charts', …)`.
 */
import { vi } from "vitest";

export interface FakeSeries {
  updates: Array<Record<string, unknown>>;
  setDataCalls: unknown[][];
  priceLineOptions: Array<Record<string, unknown>>;
  update: (p: Record<string, unknown>) => void;
  setData: (d: unknown[]) => void;
  createPriceLine: (o: Record<string, unknown>) => {
    applyOptions: (o: Record<string, unknown>) => void;
    optionsLog: Array<Record<string, unknown>>;
  };
}

export interface FakeChart {
  // captured visible-logical-range subscription callback
  rangeCb: ((range: { from: number; to: number } | null) => void) | null;
  setVisibleRangeCalls: Array<{ from: number; to: number }>;
  timeScaleAppliedOptions: Array<Record<string, unknown>>;
  chartAppliedOptions: Array<Record<string, unknown>>;
  scrollToRealTimeCount: number;
  removed: boolean;
  series: FakeSeries[];
  addSeries: (type: unknown, opts?: Record<string, unknown>) => FakeSeries;
  removeSeries: (s: FakeSeries) => void;
  remove: () => void;
  applyOptions: (o: Record<string, unknown>) => void;
  priceScale: (id: string) => { applyOptions: (o: Record<string, unknown>) => void };
  timeScale: () => {
    setVisibleRange: (r: { from: number; to: number }) => void;
    applyOptions: (o: Record<string, unknown>) => void;
    subscribeVisibleLogicalRangeChange: (
      cb: (range: { from: number; to: number } | null) => void,
    ) => void;
    scrollToRealTime: () => void;
  };
}

function makeSeries(): FakeSeries {
  const s: FakeSeries = {
    updates: [],
    setDataCalls: [],
    priceLineOptions: [],
    update(p) {
      s.updates.push(p);
    },
    setData(d) {
      s.setDataCalls.push(d);
    },
    createPriceLine(o) {
      s.priceLineOptions.push(o);
      const optionsLog: Array<Record<string, unknown>> = [];
      return {
        optionsLog,
        applyOptions(opts) {
          optionsLog.push(opts);
        },
      };
    },
  };
  return s;
}

/** The most-recently-created fake chart (the chart under test). */
export let lastFakeChart: FakeChart | null = null;

export function resetFakeChart(): void {
  lastFakeChart = null;
}

export function makeFakeChart(): FakeChart {
  const chart: FakeChart = {
    rangeCb: null,
    setVisibleRangeCalls: [],
    timeScaleAppliedOptions: [],
    chartAppliedOptions: [],
    scrollToRealTimeCount: 0,
    removed: false,
    series: [],
    addSeries(_type, _opts) {
      const s = makeSeries();
      chart.series.push(s);
      return s;
    },
    removeSeries(_s) {
      // no-op for the fake
    },
    remove() {
      chart.removed = true;
    },
    applyOptions(o) {
      chart.chartAppliedOptions.push(o);
    },
    priceScale(_id) {
      return { applyOptions() {} };
    },
    timeScale() {
      return {
        setVisibleRange(r) {
          chart.setVisibleRangeCalls.push(r);
        },
        applyOptions(o) {
          chart.timeScaleAppliedOptions.push(o);
        },
        subscribeVisibleLogicalRangeChange(cb) {
          chart.rangeCb = cb;
        },
        scrollToRealTime() {
          chart.scrollToRealTimeCount += 1;
        },
      };
    },
  };
  return chart;
}

/**
 * The mock module factory for `vi.mock('lightweight-charts', …)`. Returns the
 * series-type sentinels + enums the ported code imports, plus a `createChart`
 * that records the produced chart in `lastFakeChart`.
 */
export function lightweightChartsMock() {
  return {
    createChart: vi.fn(() => {
      const c = makeFakeChart();
      lastFakeChart = c;
      return c;
    }),
    LineSeries: "LineSeries",
    BarSeries: "BarSeries",
    CandlestickSeries: "CandlestickSeries",
    HistogramSeries: "HistogramSeries",
    LineStyle: { Dashed: 1, Solid: 0 },
    CrosshairMode: { Normal: 0 },
  };
}
