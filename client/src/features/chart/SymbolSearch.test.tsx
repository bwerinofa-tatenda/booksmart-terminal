/**
 * Phase 5b — `SymbolSearch` (GC-only scaffold) tests.
 *
 *   - renders and lists ONLY GC when focused
 *   - selecting a result sets `activeSymbol` in the store
 */
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

import SymbolSearch from "./SymbolSearch";
import { useStore } from "@/store/index.ts";
import { GC_FRONT_MONTH } from "@/store/symbolSlice";

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  localStorage.clear();
  // Reset to a non-GC sentinel so we can prove selection flips it back to GC.
  useStore.setState({
    activeSymbol: {
      id: "SENTINEL",
      root: "XX",
      label: "sentinel",
      exchange: "NONE",
    },
  });
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  useStore.setState({ activeSymbol: GC_FRONT_MONTH });
  localStorage.clear();
});

function render() {
  act(() => {
    root.render(<SymbolSearch />);
  });
}

describe("SymbolSearch — GC-only scaffold", () => {
  it("renders a search input", () => {
    render();
    const input = container.querySelector('input[aria-label="Search symbol"]');
    expect(input).not.toBeNull();
  });

  it("lists only GC when focused", () => {
    render();
    const input = container.querySelector(
      'input[aria-label="Search symbol"]',
    ) as HTMLInputElement;
    act(() => {
      input.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    });
    const options = container.querySelectorAll('[role="option"]');
    expect(options).toHaveLength(1);
    expect(options[0].textContent).toContain("GC");
  });

  it("selecting the GC result sets activeSymbol to the front-month GC descriptor", () => {
    render();
    const input = container.querySelector(
      'input[aria-label="Search symbol"]',
    ) as HTMLInputElement;
    act(() => {
      input.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    });
    const option = container.querySelector('[role="option"]') as HTMLElement;
    act(() => {
      option.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    });
    expect(useStore.getState().activeSymbol).toBe(GC_FRONT_MONTH);
  });
});
