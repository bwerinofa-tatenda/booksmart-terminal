/**
 * Phase 6 — Bookmap normalization tests.
 *
 * Covers the plan's verification: percentile cutoff + bid/ask side
 * classification against a synthetic DEPTH_SNAPSHOT.
 */
import { describe, it, expect } from "vitest";
import { buildBookmapBars, percentileCap } from "./bookmapMath";
import type { DepthLevel } from "@/types/events";

describe("percentileCap", () => {
  it("returns the nearest-rank value at the percentile", () => {
    const vals = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
    // 95th percentile, nearest-rank: ceil(0.95*10)=10 → vals[9]=10
    expect(percentileCap(vals, 0.95)).toBe(10);
    // 50th percentile: ceil(0.5*10)=5 → vals[4]=5
    expect(percentileCap(vals, 0.5)).toBe(5);
  });

  it("returns 0 for an empty list", () => {
    expect(percentileCap([], 0.95)).toBe(0);
  });
});

describe("buildBookmapBars — side classification", () => {
  const levels: DepthLevel[] = [
    { p: 99.0, bs: 10, as: 0 },
    { p: 99.5, bs: 5, as: 0 },
    { p: 100.5, bs: 0, as: 8 },
    { p: 101.0, bs: 0, as: 12 },
  ];

  it("classifies levels below mid as bids, above mid as asks", () => {
    const bars = buildBookmapBars(100.0, levels, 0.95);
    const byPrice = Object.fromEntries(bars.map((b) => [b.price, b.side]));
    expect(byPrice[99.0]).toBe("bid");
    expect(byPrice[99.5]).toBe("bid");
    expect(byPrice[100.5]).toBe("ask");
    expect(byPrice[101.0]).toBe("ask");
  });

  it("falls back to bs/as magnitude when mid is null", () => {
    const ambiguous: DepthLevel[] = [
      { p: 50, bs: 9, as: 1 }, // more bid → bid
      { p: 51, bs: 1, as: 9 }, // more ask → ask
    ];
    const bars = buildBookmapBars(null, ambiguous, 0.95);
    expect(bars.find((b) => b.price === 50)!.side).toBe("bid");
    expect(bars.find((b) => b.price === 51)!.side).toBe("ask");
  });
});

describe("buildBookmapBars — width normalization (percentile cutoff)", () => {
  it("normalizes widths to the percentile cap and saturates the outlier wall", () => {
    // One huge wall + several small levels. With pctl ~0.8 the cap is a small
    // level, so the wall saturates to width 1 instead of flattening the rest.
    const levels: DepthLevel[] = [
      { p: 100, bs: 10, as: 0 },
      { p: 101, bs: 12, as: 0 },
      { p: 102, bs: 14, as: 0 },
      { p: 103, bs: 16, as: 0 },
      { p: 104, bs: 1000, as: 0 }, // the wall
    ];
    const bars = buildBookmapBars(99, levels, 0.8);
    const wall = bars.find((b) => b.price === 104)!;
    const small = bars.find((b) => b.price === 100)!;

    // The wall saturates at the clamp.
    expect(wall.width).toBe(1);
    // The small levels keep meaningful (non-zero, non-collapsed) widths because
    // the cap is NOT the 1000 wall.
    expect(small.width).toBeGreaterThan(0);
    expect(small.width).toBeLessThanOrEqual(1);
  });

  it("drops levels with zero total size and returns empty for no levels", () => {
    const levels: DepthLevel[] = [
      { p: 100, bs: 0, as: 0 },
      { p: 101, bs: 5, as: 0 },
    ];
    const bars = buildBookmapBars(100, levels, 0.95);
    expect(bars.length).toBe(1);
    expect(bars[0].price).toBe(101);
    expect(buildBookmapBars(100, [], 0.95)).toEqual([]);
  });

  it("uses bs + as for the total width", () => {
    const levels: DepthLevel[] = [{ p: 100, bs: 4, as: 6 }];
    const bars = buildBookmapBars(100, levels, 1);
    expect(bars[0].total).toBe(10);
  });
});
