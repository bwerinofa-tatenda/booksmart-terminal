import { describe, it, expect, beforeEach } from "vitest";
import { useStore } from "@/store";
import { applySignalUpdate } from "./historySlice";
import type { MarketBrief, SignalModel } from "@/types/events";

function brief(id: number | null, ts: string, content = "x"): MarketBrief {
  return { briefId: id, content, timestamp: ts, killzone: "NY1", isWeekly: false };
}

function signal(id: string, ts: string, overrides: Partial<SignalModel> = {}): SignalModel {
  return {
    signal_id: id,
    instrument: "GCQ6",
    signal_type: "LONG",
    confidence: "HIGH",
    timestamp: ts,
    entry_price: 2345,
    targets: [
      { label: "T1", price: 2350, hit: false },
      { label: "T2", price: 2360, hit: false },
    ],
    stop_loss: 2340,
    status: "ACTIVE",
    bias_reasoning: "",
    killzone: "NY1",
    ai_provider: "openrouter",
    ai_model: "qwen",
    ...overrides,
  };
}

beforeEach(() => {
  useStore.setState({ briefs: [], signals: [] });
});

describe("history merge — briefs", () => {
  it("dedupes on briefId and keeps newest-first", () => {
    const { mergeBriefs, addBrief } = useStore.getState();
    mergeBriefs([
      brief(1, "2026-06-20T10:00:00"),
      brief(2, "2026-06-20T12:00:00"),
    ]);
    // Live frame for an existing brief (same id) replaces, doesn't duplicate.
    addBrief(brief(2, "2026-06-20T12:00:00", "updated"));
    const briefs = useStore.getState().briefs;
    expect(briefs).toHaveLength(2);
    expect(briefs[0].briefId).toBe(2); // newest first
    expect(briefs[0].content).toBe("updated"); // live frame won
    expect(briefs[1].briefId).toBe(1);
  });

  it("keeps unkeyed briefs (null briefId) and orders by timestamp", () => {
    const { mergeBriefs } = useStore.getState();
    mergeBriefs([brief(null, "2026-06-20T09:00:00"), brief(5, "2026-06-20T11:00:00")]);
    const briefs = useStore.getState().briefs;
    expect(briefs).toHaveLength(2);
    expect(briefs[0].briefId).toBe(5); // newer timestamp first
  });
});

describe("history merge — signals", () => {
  it("dedupes on signal_id and keeps newest-first", () => {
    const { mergeSignals, addSignal } = useStore.getState();
    mergeSignals([signal("a", "2026-06-20T10:00:00"), signal("b", "2026-06-20T12:00:00")]);
    addSignal(signal("a", "2026-06-20T10:00:00", { status: "INVALIDATED" }));
    const signals = useStore.getState().signals;
    expect(signals).toHaveLength(2);
    expect(signals[0].signal_id).toBe("b");
    const a = signals.find((s) => s.signal_id === "a");
    expect(a?.status).toBe("INVALIDATED");
  });
});

describe("signal reducer (applySignalUpdate)", () => {
  it("STOP_HIT → status INVALIDATED", () => {
    const updated = applySignalUpdate(signal("a", "t"), {
      signal_id: "a",
      update_type: "STOP_HIT",
    });
    expect(updated.status).toBe("INVALIDATED");
  });

  it("TARGET_HIT → targets[index].hit = true (immutably)", () => {
    const original = signal("a", "t");
    const updated = applySignalUpdate(original, {
      signal_id: "a",
      update_type: "TARGET_HIT",
      target_index: 1,
    });
    expect(updated.targets[1].hit).toBe(true);
    expect(updated.targets[0].hit).toBe(false);
    // Original untouched.
    expect(original.targets[1].hit).toBe(false);
  });

  it("CONFIRMATION → ACTIVE; INVALIDATION → INVALIDATED", () => {
    const confirmed = applySignalUpdate(signal("a", "t", { status: "WAITING" }), {
      signal_id: "a",
      update_type: "CONFIRMATION",
    });
    expect(confirmed.status).toBe("ACTIVE");
    const invalidated = applySignalUpdate(signal("a", "t"), {
      signal_id: "a",
      update_type: "INVALIDATION",
    });
    expect(invalidated.status).toBe("INVALIDATED");
  });

  it("out-of-range TARGET_HIT index is a no-op", () => {
    const original = signal("a", "t");
    const updated = applySignalUpdate(original, {
      signal_id: "a",
      update_type: "TARGET_HIT",
      target_index: 99,
    });
    expect(updated).toBe(original);
  });
});

describe("applySignalUpdated store action", () => {
  it("applies STOP_HIT to the matching stored signal only", () => {
    useStore.getState().mergeSignals([signal("a", "t1"), signal("b", "t2")]);
    useStore.getState().applySignalUpdated({ signal_id: "a", update_type: "STOP_HIT" });
    const signals = useStore.getState().signals;
    expect(signals.find((s) => s.signal_id === "a")?.status).toBe("INVALIDATED");
    expect(signals.find((s) => s.signal_id === "b")?.status).toBe("ACTIVE");
  });

  it("TARGET_HIT flips the hit flag on the stored signal", () => {
    useStore.getState().mergeSignals([signal("a", "t1")]);
    useStore.getState().applySignalUpdated({
      signal_id: "a",
      update_type: "TARGET_HIT",
      target_index: 0,
    });
    expect(useStore.getState().signals[0].targets[0].hit).toBe(true);
  });
});
