/**
 * Phase 6 — Drawing projection + hit-test tests.
 *
 * Covers the plan's verification: logical-anchor → coordinate projection +
 * hit-test handle select, AND the explicit off-screen clamp branch when
 * `timeToCoordinate` returns null (a time scrolled off the ~200k buffer).
 */
import { describe, it, expect } from "vitest";
import {
  projectAnchor,
  hitTestDrawings,
  type VisibleTimeRange,
  type HitTestableDrawing,
} from "./drawingMath";

const visible: VisibleTimeRange = {
  from: 1000,
  to: 2000,
  fromX: 0,
  toX: 800,
};

describe("projectAnchor — direct projection", () => {
  it("projects a logical (time, price) anchor to pixels", () => {
    const timeToCoord = (t: number) => (t === 1500 ? 400 : null);
    const priceToCoord = (p: number) => (p === 100 ? 250 : null);
    const pt = projectAnchor(1500, 100, timeToCoord, priceToCoord, visible);
    expect(pt).not.toBeNull();
    expect(pt!.x).toBe(400);
    expect(pt!.y).toBe(250);
    expect(pt!.clamped).toBe(false);
  });

  it("returns null when the PRICE cannot be projected", () => {
    const timeToCoord = () => 400;
    const priceToCoord = () => null;
    expect(projectAnchor(1500, 100, timeToCoord, priceToCoord, visible)).toBeNull();
  });
});

describe("projectAnchor — OFF-SCREEN clamp branch (timeToCoordinate null)", () => {
  it("clamps an anchor scrolled off the LEFT edge to fromX (line stays drawn)", () => {
    // time=500 is before the visible window → timeToCoordinate returns null.
    const timeToCoord = (t: number) => (t >= 1000 && t <= 2000 ? (t - 1000) * 0.8 : null);
    const priceToCoord = () => 300;
    const pt = projectAnchor(500, 100, timeToCoord, priceToCoord, visible);
    expect(pt).not.toBeNull();
    expect(pt!.clamped).toBe(true);
    expect(pt!.x).toBe(visible.fromX); // clamped to the left edge, NOT dropped
    expect(pt!.y).toBe(300);
  });

  it("clamps an anchor scrolled off the RIGHT edge to toX", () => {
    const timeToCoord = (t: number) => (t >= 1000 && t <= 2000 ? (t - 1000) * 0.8 : null);
    const priceToCoord = () => 300;
    const pt = projectAnchor(2500, 100, timeToCoord, priceToCoord, visible);
    expect(pt!.clamped).toBe(true);
    expect(pt!.x).toBe(visible.toX);
  });

  it("returns null when off-screen AND no visible range is available to clamp against", () => {
    const timeToCoord = () => null;
    const priceToCoord = () => 300;
    expect(projectAnchor(500, 100, timeToCoord, priceToCoord, null)).toBeNull();
  });
});

describe("hitTestDrawings — handle select", () => {
  it("hits a horizontal line within tolerance of its y (any x)", () => {
    const drawings: HitTestableDrawing[] = [
      {
        id: "h1",
        kind: "horizontal",
        points: [{ x: 0, y: 200, clamped: false }],
      },
    ];
    expect(hitTestDrawings(500, 203, drawings, 6)).toBe("h1");
    expect(hitTestDrawings(500, 220, drawings, 6)).toBeNull();
  });

  it("hits a trendline within tolerance of the segment", () => {
    const drawings: HitTestableDrawing[] = [
      {
        id: "t1",
        kind: "trendline",
        points: [
          { x: 0, y: 0, clamped: false },
          { x: 100, y: 100, clamped: false },
        ],
      },
    ];
    // Point on the line (50,50) → hit.
    expect(hitTestDrawings(50, 50, drawings, 6)).toBe("t1");
    // Far from the segment → miss.
    expect(hitTestDrawings(50, 90, drawings, 6)).toBeNull();
  });

  it("returns the topmost (last-drawn) drawing on overlap", () => {
    const drawings: HitTestableDrawing[] = [
      { id: "below", kind: "horizontal", points: [{ x: 0, y: 200, clamped: false }] },
      { id: "above", kind: "horizontal", points: [{ x: 0, y: 201, clamped: false }] },
    ];
    expect(hitTestDrawings(400, 200, drawings, 6)).toBe("above");
  });

  it("selects a clamped (off-screen-anchored) trendline by its projected pixels", () => {
    // Even after clamping, the projected pixel endpoints are what hit-test uses,
    // so a panned line stays selectable.
    const drawings: HitTestableDrawing[] = [
      {
        id: "clamped",
        kind: "trendline",
        points: [
          { x: 0, y: 100, clamped: true }, // left endpoint clamped to edge
          { x: 800, y: 100, clamped: false },
        ],
      },
    ];
    expect(hitTestDrawings(400, 102, drawings, 6)).toBe("clamped");
  });
});
