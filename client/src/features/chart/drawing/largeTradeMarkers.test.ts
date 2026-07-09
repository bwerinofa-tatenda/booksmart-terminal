/**
 * Phase 6 — LargeTradeMarkers primitive: marker → drawable projection.
 *
 * Covers the plan's verification: the LargeTradeMarkers primitive renders at the
 * correct (time, price). We assert the pure `buildMarkerDrawables` produces one
 * `marker` drawable per above-threshold trade, anchored at the trade's
 * (timestamp, price) — the value the DrawingPrimitive then re-projects each
 * paint.
 */
import { describe, it, expect } from "vitest";
import { buildMarkerDrawables } from "./markerMath";

interface M {
  trade_id: string;
  timestamp: number;
  price: number;
  volume: number;
  side: "BUY" | "SELL";
}

const m = (
  trade_id: string,
  timestamp: number,
  price: number,
  volume: number,
  side: "BUY" | "SELL",
): M => ({ trade_id, timestamp, price, volume, side });

describe("buildMarkerDrawables", () => {
  it("anchors each marker at its (time, price)", () => {
    const markers = [m("a", 1500, 2000.5, 10, "BUY")];
    const drawables = buildMarkerDrawables(markers, 1, 10, 30, "#0f0", "#f00");
    expect(drawables).toHaveLength(1);
    expect(drawables[0].kind).toBe("marker");
    expect(drawables[0].anchors).toEqual([{ time: 1500, price: 2000.5 }]);
  });

  it("colors BUY bullish and SELL bearish", () => {
    const markers = [
      m("a", 1, 100, 5, "BUY"),
      m("b", 2, 101, 5, "SELL"),
    ];
    const drawables = buildMarkerDrawables(markers, 1, 10, 30, "#0f0", "#f00");
    expect(drawables.find((d) => d.id === "a")!.color).toBe("#0f0");
    expect(drawables.find((d) => d.id === "b")!.color).toBe("#f00");
  });

  it("filters out trades below the threshold", () => {
    const markers = [
      m("small", 1, 100, 2, "BUY"),
      m("big", 2, 101, 50, "BUY"),
    ];
    const drawables = buildMarkerDrawables(markers, 5, 10, 30, "#0f0", "#f00");
    expect(drawables.map((d) => d.id)).toEqual(["big"]);
  });

  it("sqrt-scales the radius between min and max px by volume", () => {
    const markers = [
      m("lo", 1, 100, 1, "BUY"),
      m("hi", 2, 101, 100, "BUY"),
    ];
    const drawables = buildMarkerDrawables(markers, 1, 10, 30, "#0f0", "#f00");
    const lo = drawables.find((d) => d.id === "lo")!;
    const hi = drawables.find((d) => d.id === "hi")!;
    // min volume → min radius (10/2=5); max volume → max radius (30/2=15).
    expect(lo.radius).toBeCloseTo(5, 6);
    expect(hi.radius).toBeCloseTo(15, 6);
  });

  it("returns empty when no trade clears the threshold", () => {
    const markers = [m("a", 1, 100, 1, "BUY")];
    expect(buildMarkerDrawables(markers, 100, 10, 30, "#0f0", "#f00")).toEqual([]);
  });
});
