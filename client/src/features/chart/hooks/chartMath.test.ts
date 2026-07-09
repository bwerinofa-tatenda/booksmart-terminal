/**
 * Phase 5a — ported pure-helper parity tests.
 *
 * `applyTimeframeRange` and `aggregateTicksToBars` were lifted VERBATIM out of
 * `PriceChart.tsx` into `useChartInstance`. These tests pin their behaviour so
 * the extraction is provably unchanged.
 */
import { describe, it, expect } from "vitest";
import {
  applyTimeframeRange,
  aggregateTicksToBars,
  aggregateBarsToBars,
  isOHLCMode,
  RIGHT_PADDING_FRACTION,
  MIN_RIGHT_OFFSET_BARS,
} from "./useChartInstance";

describe("isOHLCMode", () => {
  it("is true for bar and candle, false for line", () => {
    expect(isOHLCMode("bar")).toBe(true);
    expect(isOHLCMode("candle")).toBe(true);
    expect(isOHLCMode("line")).toBe(false);
  });
});

describe("aggregateBarsToBars (history OHLC re-bucketing)", () => {
  const bars = [
    { time: 0, open: 10, high: 12, low: 9, close: 11 },
    { time: 60, open: 11, high: 15, low: 11, close: 14 },
    { time: 120, open: 14, high: 14, low: 8, close: 9 },
    { time: 180, open: 9, high: 10, low: 7, close: 8 },
  ];

  it("passes 1-min bars through unchanged at a 60s period", () => {
    expect(aggregateBarsToBars(bars, 60)).toEqual(bars);
  });

  it("re-buckets finer OHLC into a coarser period (open=first, high=max, low=min, close=last)", () => {
    const out = aggregateBarsToBars(bars, 120);
    expect(out).toEqual([
      { time: 0, open: 10, high: 15, low: 9, close: 14 }, // bars[0]+bars[1]
      { time: 120, open: 14, high: 14, low: 7, close: 8 }, // bars[2]+bars[3]
    ]);
  });

  it("returns [] for empty input or non-positive period", () => {
    expect(aggregateBarsToBars([], 60)).toEqual([]);
    expect(aggregateBarsToBars(bars, 0)).toEqual([]);
  });
});

describe("applyTimeframeRange (verbatim)", () => {
  it("computes from/to with the 5% right padding (min 5s)", () => {
    let captured: { from: number; to: number } | null = null;
    const fakeChart = {
      timeScale: () => ({
        setVisibleRange: (r: { from: number; to: number }) => {
          captured = r;
        },
      }),
    } as never;

    const timeframeSec = 30 * 60; // 30m
    const lastTime = 1_000_000;
    applyTimeframeRange(fakeChart, timeframeSec, lastTime);

    const padding = Math.max(5, timeframeSec * RIGHT_PADDING_FRACTION);
    expect(captured).not.toBeNull();
    expect(captured!.from).toBe(lastTime - timeframeSec + padding);
    expect(captured!.to).toBe(lastTime + padding);
  });

  it("floors padding at 5 seconds for tiny timeframes", () => {
    let captured: { from: number; to: number } | null = null;
    const fakeChart = {
      timeScale: () => ({
        setVisibleRange: (r: { from: number; to: number }) => {
          captured = r;
        },
      }),
    } as never;

    const timeframeSec = 10; // 10 * 0.05 = 0.5 → floored to 5
    applyTimeframeRange(fakeChart, timeframeSec, 100);
    expect(captured!.to).toBe(105);
    expect(captured!.from).toBe(100 - 10 + 5);
  });
});

describe("aggregateTicksToBars (verbatim)", () => {
  it("returns [] for empty ticks or non-positive period", () => {
    expect(aggregateTicksToBars([], 60)).toEqual([]);
    expect(aggregateTicksToBars([{ time: 1, value: 1 }], 0)).toEqual([]);
  });

  it("buckets ticks into OHLC bars on period boundaries", () => {
    const ticks = [
      { time: 0, value: 10 },
      { time: 30, value: 12 },
      { time: 59, value: 8 },
      { time: 60, value: 9 },
      { time: 90, value: 11 },
    ];
    const bars = aggregateTicksToBars(ticks, 60);
    expect(bars).toHaveLength(2);
    // First bucket [0,60): open 10, high 12, low 8, close 8
    expect(bars[0]).toEqual({ time: 0, open: 10, high: 12, low: 8, close: 8 });
    // Second bucket [60,120): open 9, high 11, low 9, close 11
    expect(bars[1]).toEqual({ time: 60, open: 9, high: 11, low: 9, close: 11 });
  });
});

describe("constants (verbatim)", () => {
  it("preserves the dynamic-rightOffset minimum", () => {
    expect(MIN_RIGHT_OFFSET_BARS).toBe(12);
  });
});
