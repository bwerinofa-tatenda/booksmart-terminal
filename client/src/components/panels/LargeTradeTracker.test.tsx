/**
 * LargeTradeTracker — historical hydration + history/live dedup.
 *
 * No testing-library in the repo: render via createRoot against a MockDataSource
 * (same harness as App.test.tsx / ChartShell.test.tsx). The tracker hydrates
 * `get_large_trades` once the store's `resolvedInstrument` is set (the chart's
 * backfill publishes it), filters below-threshold rows, and dedups history rows
 * against live TRADE frames on `trade_id`.
 */
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { MockDataSource } from "@/services/data-source/MockDataSource";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store";
import type { TradeEvent } from "@/types/events";
import LargeTradeTracker from "./LargeTradeTracker";

let container: HTMLDivElement;
let root: Root;
let ds: MockDataSource;

function histRow(
  id: string,
  volume: number,
  side: "BUY" | "SELL" = "BUY",
  ts = "2026-06-20T00:00:00Z",
): TradeEvent {
  return {
    instrument: "GCQ6",
    exchange_timestamp: ts,
    price: 4850,
    volume,
    side,
    trade_id: id,
  };
}

async function flushMicrotasks() {
  await act(async () => {
    await Promise.resolve();
    await Promise.resolve();
  });
}

beforeEach(() => {
  // Threshold 20; resolvedInstrument set so the hydrate effect fires on mount.
  useStore.setState({ threshold: 20, resolvedInstrument: "GCQ6" });
  ds = new MockDataSource();
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  useStore.setState({ resolvedInstrument: "" });
});

function mount() {
  act(() => {
    root.render(
      <DataSourceProvider dataSource={ds}>
        <LargeTradeTracker />
      </DataSourceProvider>,
    );
  });
}

describe("LargeTradeTracker — history hydration", () => {
  it("renders only at/above-threshold history rows on mount, newest-first", async () => {
    ds.setRequestHandler("get_large_trades", () => [
      histRow("h1", 100, "BUY", "2026-06-20T00:03:00Z"),
      histRow("h2", 50, "SELL", "2026-06-20T00:02:00Z"),
      histRow("h3", 5, "BUY", "2026-06-20T00:01:00Z"), // below threshold → dropped
    ]);

    mount();
    await flushMicrotasks();

    const text = container.textContent ?? "";
    // The two >= threshold rows render; the below-threshold one does not.
    expect(text).toContain("100");
    expect(text).toContain("50");
    // The 5-lot row was filtered out (the panel header shows the threshold "20",
    // so assert the volume cell "5 " is absent by checking row count instead).
    const rows = container.querySelectorAll('[style*="height: 28px"]');
    expect(rows.length).toBe(2);
  });

  it("does not double-insert a live TRADE whose trade_id matches a history row", async () => {
    ds.setRequestHandler("get_large_trades", () => [
      histRow("dup", 80, "BUY", "2026-06-20T00:03:00Z"),
    ]);

    mount();
    await flushMicrotasks();

    expect(container.querySelectorAll('[style*="height: 28px"]').length).toBe(1);

    // A live TRADE with the SAME trade_id must not add a second row.
    act(() => {
      ds.publish(
        EventType.TRADE,
        histRow("dup", 80, "BUY", "2026-06-20T00:03:01Z"),
      );
    });
    expect(container.querySelectorAll('[style*="height: 28px"]').length).toBe(1);

    // A live TRADE with a NEW id does add a row.
    act(() => {
      ds.publish(
        EventType.TRADE,
        histRow("live1", 90, "SELL", "2026-06-20T00:04:00Z"),
      );
    });
    expect(container.querySelectorAll('[style*="height: 28px"]').length).toBe(2);
  });

  it("does not hydrate until a resolved instrument is available", async () => {
    let called = false;
    ds.setRequestHandler("get_large_trades", () => {
      called = true;
      return [];
    });
    useStore.setState({ resolvedInstrument: "" });

    mount();
    await flushMicrotasks();

    expect(called).toBe(false);
  });
});
