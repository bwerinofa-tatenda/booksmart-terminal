import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { create } from "zustand";
import {
  createViewSlice,
  loadSection,
  SECTIONS,
  type ViewSlice,
} from "./viewSlice";

const SECTION_KEY = "booksmart:section";

function newStore() {
  return create<ViewSlice>()((set, get, store) => ({
    ...createViewSlice(set, get, store),
  }));
}

beforeEach(() => {
  localStorage.clear();
});

afterEach(() => {
  localStorage.clear();
});

describe("viewSlice", () => {
  it("defaults to chart when nothing persisted", () => {
    expect(loadSection()).toBe("chart");
    expect(newStore().getState().activeSection).toBe("chart");
  });

  it("persists activeSection to localStorage under booksmart:section", () => {
    const store = newStore();
    store.getState().setActiveSection("signals");
    expect(store.getState().activeSection).toBe("signals");
    expect(localStorage.getItem(SECTION_KEY)).toBe("signals");
  });

  it("restores a persisted section on load", () => {
    localStorage.setItem(SECTION_KEY, "suites");
    expect(newStore().getState().activeSection).toBe("suites");
  });

  it("ignores an invalid persisted value", () => {
    localStorage.setItem(SECTION_KEY, "bogus");
    expect(newStore().getState().activeSection).toBe("chart");
  });

  it("exposes exactly the 5 sections", () => {
    expect(SECTIONS).toEqual([
      "chart",
      "briefs",
      "signals",
      "suites",
      "settings",
    ]);
  });
});
