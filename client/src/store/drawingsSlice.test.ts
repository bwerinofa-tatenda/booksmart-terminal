/**
 * Phase 6 — Drawings slice persistence round-trip (keyed by symbol).
 *
 * Covers the plan's verification: per-symbol persistence round-trip via
 * localStorage under `booksmart:chart:drawings`.
 */
import { describe, it, expect, beforeEach } from "vitest";
import { createStore } from "zustand/vanilla";
import {
  createDrawingsSlice,
  DRAWINGS_STORAGE_KEY,
  type DrawingsSlice,
  type Drawing,
} from "./drawingsSlice";

function freshStore() {
  return createStore<DrawingsSlice>()((set, get, store) =>
    createDrawingsSlice(set, get, store),
  );
}

const hLine = (id: string, price: number): Drawing => ({
  id,
  kind: "horizontal",
  anchors: [{ time: 0, price }],
  color: "#3b82f6",
});

describe("drawingsSlice — per-symbol persistence", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("persists added drawings to localStorage keyed by symbol id", () => {
    const store = freshStore();
    store.getState().addDrawing("GC", hLine("d1", 2000));
    store.getState().addDrawing("GC", hLine("d2", 2010));
    store.getState().addDrawing("ES", hLine("e1", 5000));

    const raw = localStorage.getItem(DRAWINGS_STORAGE_KEY);
    expect(raw).not.toBeNull();
    const parsed = JSON.parse(raw!);
    expect(parsed.GC).toHaveLength(2);
    expect(parsed.ES).toHaveLength(1);
    expect(parsed.GC[0].anchors[0].price).toBe(2000);
  });

  it("round-trips: a new store loads the persisted per-symbol drawings", () => {
    const store1 = freshStore();
    store1.getState().addDrawing("GC", hLine("d1", 2000));
    store1.getState().addDrawing("ES", hLine("e1", 5000));

    // A fresh store reads the same localStorage on construction.
    const store2 = freshStore();
    expect(store2.getState().drawingsBySymbol.GC).toHaveLength(1);
    expect(store2.getState().drawingsBySymbol.GC[0].id).toBe("d1");
    expect(store2.getState().drawingsBySymbol.ES).toHaveLength(1);
  });

  it("removeDrawing only affects the given symbol and re-persists", () => {
    const store = freshStore();
    store.getState().addDrawing("GC", hLine("d1", 2000));
    store.getState().addDrawing("GC", hLine("d2", 2010));
    store.getState().addDrawing("ES", hLine("e1", 5000));

    store.getState().removeDrawing("GC", "d1");
    expect(store.getState().drawingsBySymbol.GC.map((d) => d.id)).toEqual(["d2"]);
    expect(store.getState().drawingsBySymbol.ES).toHaveLength(1);

    const reloaded = freshStore();
    expect(reloaded.getState().drawingsBySymbol.GC.map((d) => d.id)).toEqual(["d2"]);
  });

  it("updateDrawing replaces anchors and persists (handle-drag round-trip)", () => {
    const store = freshStore();
    store.getState().addDrawing("GC", hLine("d1", 2000));
    store.getState().updateDrawing("GC", "d1", [{ time: 0, price: 2222 }]);
    expect(store.getState().drawingsBySymbol.GC[0].anchors[0].price).toBe(2222);

    const reloaded = freshStore();
    expect(reloaded.getState().drawingsBySymbol.GC[0].anchors[0].price).toBe(2222);
  });

  it("clearDrawings empties only the given symbol", () => {
    const store = freshStore();
    store.getState().addDrawing("GC", hLine("d1", 2000));
    store.getState().addDrawing("ES", hLine("e1", 5000));
    store.getState().clearDrawings("GC");
    expect(store.getState().drawingsBySymbol.GC).toEqual([]);
    expect(store.getState().drawingsBySymbol.ES).toHaveLength(1);
  });

  it("activeDrawTool drives the capture layer (cursor = inactive)", () => {
    const store = freshStore();
    // Default tool is cursor → capture layer must NOT intercept.
    expect(store.getState().activeDrawTool).toBe("cursor");
    store.getState().setActiveDrawTool("trendline");
    expect(store.getState().activeDrawTool).toBe("trendline");
  });
});
