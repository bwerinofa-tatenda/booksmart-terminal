/**
 * Phase 6 — Volume Profile binning tests.
 *
 * Covers the plan's verification: POC / VAH / VAL computation + session reset
 * clears the bins.
 */
import { describe, it, expect } from "vitest";
import { VolumeProfileAccumulator } from "./volumeProfileMath";

describe("VolumeProfileAccumulator — binning", () => {
  it("bins trades by Math.round(price / binSize)", () => {
    const acc = new VolumeProfileAccumulator(0.1);
    acc.add(2000.02, 5, "BUY"); // → index round(20000.2)=20000 → price 2000.0
    acc.add(2000.04, 3, "BUY"); // → same bin (round(20000.4)=20000)
    const r = acc.compute();
    expect(r.bins.length).toBe(1);
    expect(r.bins[0].buyVolume).toBe(8);
    expect(r.bins[0].price).toBeCloseTo(2000.0, 6);
  });

  it("separates buy and sell volume per bin", () => {
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 4, "BUY");
    acc.add(100, 6, "SELL");
    const r = acc.compute();
    expect(r.bins[0].buyVolume).toBe(4);
    expect(r.bins[0].sellVolume).toBe(6);
  });

  it("ignores non-positive / non-finite volumes and prices", () => {
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 0, "BUY");
    acc.add(100, -5, "SELL");
    acc.add(Number.NaN, 5, "BUY");
    expect(acc.binCount).toBe(0);
  });

  it("rejects a non-positive bin size", () => {
    expect(() => new VolumeProfileAccumulator(0)).toThrow();
    expect(() => new VolumeProfileAccumulator(-1)).toThrow();
  });
});

describe("VolumeProfileAccumulator — POC / VAH / VAL", () => {
  it("computes POC as the highest-total bin", () => {
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 10, "BUY");
    acc.add(101, 50, "BUY"); // POC here
    acc.add(102, 20, "BUY");
    const r = acc.compute();
    expect(r.pocIndex).toBe(101);
    expect(r.maxBinVolume).toBe(50);
  });

  it("grows the 70% value area outward from the POC", () => {
    // Totals: 100→10, 101→50(POC), 102→30, 103→5, 104→5. Total=100, target=70.
    // Start at POC (50). Add larger neighbour: above(102)=30 → 80 ≥ 70 → stop.
    // VAL=101, VAH=102.
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 10, "BUY");
    acc.add(101, 50, "BUY");
    acc.add(102, 30, "BUY");
    acc.add(103, 5, "BUY");
    acc.add(104, 5, "BUY");
    const r = acc.compute(0.7);
    expect(r.pocIndex).toBe(101);
    expect(r.val).toBe(101);
    expect(r.vah).toBe(102);
  });

  it("returns null POC/VAH/VAL for an empty profile", () => {
    const acc = new VolumeProfileAccumulator(1);
    const r = acc.compute();
    expect(r.pocIndex).toBeNull();
    expect(r.vah).toBeNull();
    expect(r.val).toBeNull();
    expect(r.bins.length).toBe(0);
  });

  it("value area spans the whole profile when one bin already exceeds the target", () => {
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 1, "BUY");
    acc.add(101, 100, "BUY"); // POC dominates → already > 70%
    acc.add(102, 1, "BUY");
    const r = acc.compute(0.7);
    expect(r.pocIndex).toBe(101);
    expect(r.val).toBe(101);
    expect(r.vah).toBe(101);
  });
});

describe("VolumeProfileAccumulator — session reset", () => {
  it("reset() clears all bins (session boundary)", () => {
    const acc = new VolumeProfileAccumulator(1);
    acc.add(100, 10, "BUY");
    acc.add(101, 20, "SELL");
    expect(acc.binCount).toBe(2);

    acc.reset();
    expect(acc.binCount).toBe(0);
    const r = acc.compute();
    expect(r.bins.length).toBe(0);
    expect(r.pocIndex).toBeNull();

    // The accumulator is reusable after reset — the new session starts clean.
    acc.add(200, 7, "BUY");
    expect(acc.binCount).toBe(1);
    expect(acc.compute().pocIndex).toBe(200);
  });
});
