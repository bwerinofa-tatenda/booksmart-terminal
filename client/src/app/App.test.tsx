import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act } from "react";
import type { ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";

// Bypass the real auth gate (no WS): just wrap children in a DataSourceProvider
// backed by the MockDataSource so the header's data-source consumers work.
import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { MockDataSource } from "@/services/data-source/MockDataSource";

const mockDs = new MockDataSource();
// The Briefs/Signal Labs (Phase 7) hydrate via request() on mount; register
// empty handlers so the shell test doesn't log caught request rejections.
mockDs.setRequestHandler("list_briefs", () => []);
mockDs.setRequestHandler("list_signal_sessions", () => []);
mockDs.setRequestHandler("list_signals", () => []);
mockDs.setRequestHandler("get_signal", () => null);
// Chart-history backfill actions (Phase 8): the ChartSection is mocked out here
// so these never fire, but register them so any future real mount stays quiet.
mockDs.setRequestHandler("get_bars", () => ({ instrument: "", bars: [] }));
mockDs.setRequestHandler("get_large_trades", () => []);
vi.mock("./AuthGate", () => ({
  default: ({ children }: { children: ReactNode }) => children,
}));
vi.mock("@/contexts/DataSourceContext", async (orig) => {
  const actual = await orig<typeof import("@/contexts/DataSourceContext")>();
  return actual;
});

// The chart section drags in lightweight-charts; render a stand-in so the
// shell/header test stays light. Other sections are placeholders/Settings.
vi.mock("@/sections/chart/ChartSection", () => ({
  default: () => <div data-testid="chart-section">chart</div>,
}));

import App from "./App";
import { useStore } from "@/store";
import { SECTIONS, type Section } from "@/store/viewSlice";

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  localStorage.clear();
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  localStorage.clear();
});

function renderApp() {
  act(() => {
    root.render(
      <DataSourceProvider dataSource={mockDs}>
        <App />
      </DataSourceProvider>,
    );
  });
}

describe("App shell", () => {
  it("renders the global header (killzone clock) across all 5 sections", () => {
    renderApp();
    for (const section of SECTIONS as readonly Section[]) {
      act(() => {
        useStore.getState().setActiveSection(section);
      });
      // The killzone header is always present (it ticks a date string).
      const header = container.querySelector(".layout-header");
      expect(header, `header missing on section=${section}`).not.toBeNull();
      // The section rail is always present too.
      expect(container.querySelector(".section-rail")).not.toBeNull();
    }
  });

  it("applies the theme to documentElement via the data-theme effect (parity)", () => {
    useStore.setState({ theme: "light" });
    renderApp();
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");

    act(() => {
      useStore.getState().setTheme("dark");
    });
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });
});
