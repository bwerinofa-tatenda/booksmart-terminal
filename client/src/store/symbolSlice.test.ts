import { describe, expect, it } from "vitest";
import { create } from "zustand";
import {
  createSymbolSlice,
  GC_FRONT_MONTH,
  AVAILABLE_SYMBOLS,
  type SymbolSlice,
} from "./symbolSlice";

function newStore() {
  return create<SymbolSlice>()((set, get, store) => ({
    ...createSymbolSlice(set, get, store),
  }));
}

describe("symbolSlice", () => {
  it("defaults activeSymbol to the front-month GC instrument", () => {
    expect(newStore().getState().activeSymbol).toBe(GC_FRONT_MONTH);
    expect(newStore().getState().activeSymbol.root).toBe("GC");
  });

  it("lists only GC in the available-symbols scaffold", () => {
    expect(AVAILABLE_SYMBOLS).toHaveLength(1);
    expect(AVAILABLE_SYMBOLS[0]).toBe(GC_FRONT_MONTH);
  });

  it("setActiveSymbol updates activeSymbol", () => {
    const store = newStore();
    const next = {
      id: "GC2",
      root: "GC",
      label: "Gold Futures (next month)",
      exchange: "COMEX",
    };
    store.getState().setActiveSymbol(next);
    expect(store.getState().activeSymbol).toBe(next);
  });
});
