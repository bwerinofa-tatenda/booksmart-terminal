/**
 * Phase 6 — Right-gutter mutually-exclusive toggle.
 *
 * Covers the plan's verification: the right-gutter toggle is mutually exclusive
 * (VP and Bookmap never co-render). `rightGutter` is a single enum, so at most
 * one of VP / Bookmap can be selected; selecting one replaces the other.
 */
import { describe, it, expect, beforeEach } from "vitest";
import { createStore } from "zustand/vanilla";
import {
  createChartOverlaySlice,
  GC_TICK_SIZE,
  type ChartOverlaySlice,
} from "./chartOverlaySlice";

function freshStore() {
  return createStore<ChartOverlaySlice>()((set, get, store) =>
    createChartOverlaySlice(set, get, store),
  );
}

describe("chartOverlaySlice — mutually-exclusive right gutter", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("defaults to off", () => {
    expect(freshStore().getState().rightGutter).toBe("off");
  });

  it("selecting VP, then Bookmap, never leaves both active", () => {
    const store = freshStore();
    store.getState().setRightGutter("vp");
    expect(store.getState().rightGutter).toBe("vp");

    // Selecting bookmap REPLACES vp — they are mutually exclusive.
    store.getState().setRightGutter("bookmap");
    const g: string = store.getState().rightGutter;
    expect(g).toBe("bookmap");
    // The gutter is a single value; VP and Bookmap can never both be active.
    const vpActive = g === "vp";
    const bookmapActive = g === "bookmap";
    expect(vpActive && bookmapActive).toBe(false);
  });

  it("can turn the gutter fully off", () => {
    const store = freshStore();
    store.getState().setRightGutter("vp");
    store.getState().setRightGutter("off");
    expect(store.getState().rightGutter).toBe("off");
  });

  it("persists the selection across store reloads", () => {
    freshStore().getState().setRightGutter("bookmap");
    expect(freshStore().getState().rightGutter).toBe("bookmap");
  });

  it("clamps the VP bin multiple to >= 1 and rounds it", () => {
    const store = freshStore();
    store.getState().setVpBinMultiple(0);
    expect(store.getState().vpBinMultiple).toBe(1);
    store.getState().setVpBinMultiple(2.7);
    expect(store.getState().vpBinMultiple).toBe(3);
  });

  it("clamps the bookmap percentile into [0.5, 1]", () => {
    const store = freshStore();
    store.getState().setBookmapPercentile(2);
    expect(store.getState().bookmapPercentile).toBe(1);
    store.getState().setBookmapPercentile(0.1);
    expect(store.getState().bookmapPercentile).toBe(0.5);
  });

  it("exposes the GC tick size used for VP bins", () => {
    expect(GC_TICK_SIZE).toBe(0.1);
  });
});
