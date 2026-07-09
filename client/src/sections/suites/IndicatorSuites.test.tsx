/**
 * Phase 8 — Indicator Suites verification.
 *
 *   - suiteDimensionMap covers the frozen roster (8 suites), every dimension is
 *     a real prompt_builder dimension, and EVERY suite has a producer (event or
 *     named aggregation) — the matrix test FAILS if a suite has no source.
 *   - SuiteLiveReadout subscribes the suite's mapped event(s) and renders the
 *     rolling list as live frames arrive.
 *   - useLatestSignal tracks the newest SIGNAL_CREATED from the history store.
 *   - SuiteContribution renders the Signal-Lab link and the jump sets
 *     activeSection='signals'.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

import IndicatorSuites from "./IndicatorSuites";
import SuiteLiveReadout from "./SuiteLiveReadout";
import SuiteContribution from "./SuiteContribution";
import {
  CONFLUENCE_DIMENSIONS,
  SUITE_DESCRIPTORS,
  SUITE_IDS,
  SUITE_ROSTER,
  suiteEvents,
} from "./suiteDimensionMap";
import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { MockDataSource } from "@/services/data-source/MockDataSource";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store";
import type { SignalModel } from "@/types/events";

let container: HTMLDivElement;
let root: Root;
let ds: MockDataSource;

beforeEach(() => {
  localStorage.clear();
  ds = new MockDataSource();
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
  // Reset shared store state touched by these tests.
  act(() => {
    useStore.setState({ signals: [], activeSection: "suites" });
  });
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.restoreAllMocks();
  localStorage.clear();
});

function signal(overrides: Partial<SignalModel> = {}): SignalModel {
  return {
    signal_id: "200626NY1",
    instrument: "GC",
    signal_type: "LONG",
    confidence: "HIGH",
    timestamp: "2026-06-20T10:00:00Z",
    entry_price: 2400,
    targets: [],
    stop_loss: 2390,
    status: "ACTIVE",
    bias_reasoning: "x",
    killzone: "NY1",
    ai_provider: "p",
    ai_model: "m",
    ...overrides,
  };
}

// ── suiteDimensionMap / producer-to-wire matrix ───────────────────────────────

describe("suiteDimensionMap", () => {
  it("freezes the roster at exactly 8 suites", () => {
    expect(SUITE_IDS).toHaveLength(8);
    expect(SUITE_ROSTER).toHaveLength(8);
  });

  it("maps every suite to one of the six prompt_builder dimensions", () => {
    for (const suite of SUITE_ROSTER) {
      expect(CONFLUENCE_DIMENSIONS).toContain(suite.dimension);
    }
  });

  it("EVERY roster suite has a producer (event or named aggregation)", () => {
    for (const id of SUITE_IDS) {
      const src = SUITE_DESCRIPTORS[id].source;
      if (src.kind === "event") {
        // A real, wired EventType must back the suite.
        expect(src.events.length).toBeGreaterThan(0);
        for (const ev of src.events) {
          expect(Object.values(EventType)).toContain(ev);
        }
      } else {
        // A named client-side aggregation off a real EventType.
        expect(src.name.length).toBeGreaterThan(0);
        expect(src.from.length).toBeGreaterThan(0);
        for (const ev of src.from) {
          expect(Object.values(EventType)).toContain(ev);
        }
      }
      // suiteEvents always resolves to a non-empty subscription set.
      expect(suiteEvents(id).length).toBeGreaterThan(0);
    }
  });

  it("includes SWEEP in the client EventType (serialized but previously missing)", () => {
    expect(EventType.SWEEP).toBe("SWEEP");
  });

  it("folds absorption (ABSORPTION + SWEEP) into the liquidity suite", () => {
    const events = suiteEvents("liquidity");
    expect(events).toContain(EventType.ABSORPTION);
    expect(events).toContain(EventType.SWEEP);
    expect(events).toContain(EventType.LIQUIDITY_MARKER);
  });

  it("feeds volume-profile and large-trades by client aggregation off TRADE", () => {
    for (const id of ["volume-profile", "large-trades"] as const) {
      const src = SUITE_DESCRIPTORS[id].source;
      expect(src.kind).toBe("aggregation");
      expect(suiteEvents(id)).toContain(EventType.TRADE);
    }
  });
});

// ── SuiteLiveReadout ──────────────────────────────────────────────────────────

describe("SuiteLiveReadout", () => {
  it("subscribes the suite's mapped events", () => {
    const subscribe = vi.spyOn(ds, "subscribe");
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <SuiteLiveReadout suite={SUITE_DESCRIPTORS.delta} />
        </DataSourceProvider>,
      );
    });
    const subscribed = subscribe.mock.calls.map((c) => c[0]);
    expect(subscribed).toContain(EventType.DELTA);
  });

  it("renders a rolling list as live frames arrive", () => {
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <SuiteLiveReadout suite={SUITE_DESCRIPTORS.svi} />
        </DataSourceProvider>,
      );
    });

    // Before any frame: empty-state copy.
    expect(container.textContent).toContain("Waiting for live");

    act(() => {
      ds.publish(EventType.SVI, {
        instrument: "GC",
        timestamp: "2026-06-20T10:00:00Z",
        flow_regime: "BUY_PRESSURE",
        signed_pressure_short: 0.42,
      });
    });

    const readout = container.querySelector(
      '[data-testid="suite-live-readout"]',
    );
    expect(readout).not.toBeNull();
    expect(readout?.textContent).toContain("SVI");
    expect(readout?.textContent).toContain("BUY_PRESSURE");
  });
});

// ── useLatestSignal + SuiteContribution ───────────────────────────────────────

describe("SuiteContribution", () => {
  it("shows the no-signal state when the store has no signals", () => {
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <SuiteContribution suite={SUITE_DESCRIPTORS.liquidity} />
        </DataSourceProvider>,
      );
    });
    expect(container.textContent).toContain("No signal yet");
    expect(
      container.querySelector('[data-testid="signal-lab-link"]'),
    ).toBeNull();
  });

  it("renders the Signal-Lab link for the latest signal and jumps to signals", () => {
    act(() => {
      useStore.getState().addSignal(signal());
    });
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <SuiteContribution suite={SUITE_DESCRIPTORS.liquidity} />
        </DataSourceProvider>,
      );
    });

    const link = container.querySelector<HTMLButtonElement>(
      '[data-testid="signal-lab-link"]',
    );
    expect(link).not.toBeNull();
    expect(link?.textContent).toContain("Open in Signal Lab");
    expect(container.textContent).toContain("200626NY1");

    act(() => {
      link?.click();
    });
    expect(useStore.getState().activeSection).toBe("signals");
  });

  it("useLatestSignal tracks the NEWEST SIGNAL_CREATED", () => {
    act(() => {
      useStore.getState().addSignal(
        signal({ signal_id: "old", timestamp: "2026-06-20T09:00:00Z" }),
      );
      useStore.getState().addSignal(
        signal({ signal_id: "new", timestamp: "2026-06-20T11:00:00Z" }),
      );
    });
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <SuiteContribution suite={SUITE_DESCRIPTORS.liquidity} />
        </DataSourceProvider>,
      );
    });
    // Newest-first ordering means "new" is the tracked signal.
    expect(container.textContent).toContain("new");
    expect(container.textContent).not.toContain("· old ·");
  });
});

// ── IndicatorSuites composition ───────────────────────────────────────────────

describe("IndicatorSuites", () => {
  it("renders the 8-suite roster and both divider blocks", () => {
    act(() => {
      root.render(
        <DataSourceProvider dataSource={ds}>
          <IndicatorSuites />
        </DataSourceProvider>,
      );
    });
    for (const suite of SUITE_ROSTER) {
      expect(container.textContent).toContain(suite.label);
    }
    expect(
      container.querySelector('[data-testid="suite-live-readout"]'),
    ).not.toBeNull();
    expect(
      container.querySelector('[data-testid="suite-contribution"]'),
    ).not.toBeNull();
  });
});
