import { describe, it, expect } from "vitest";
import { buildSignalSections } from "./signalSections";
import type { SignalModel } from "@/types/events";

function makeSignal(overrides: Partial<SignalModel> = {}): SignalModel {
  return {
    signal_id: "200626NY1",
    instrument: "GCQ6",
    signal_type: "LONG",
    confidence: "HIGH",
    timestamp: "2026-06-20T13:30:00",
    entry_price: 2345.5,
    targets: [
      { label: "T1", price: 2350, hit: false },
      { label: "T2", price: 2360, hit: false },
    ],
    stop_loss: 2340,
    status: "ACTIVE",
    bias_reasoning: "Buyers accumulating at 2345 into NY open.",
    killzone: "NY1",
    ai_provider: "openrouter",
    ai_model: "qwen3.7-max",
    ...overrides,
  };
}

describe("buildSignalSections — presence & order", () => {
  it("emits the canonical ordered sections for an ACTIVE HIGH signal", () => {
    const sections = buildSignalSections(makeSignal());
    const kinds = sections.map((s) => s.kind);
    // Status is ACTIVE → omitted; HIGH → no lowWarning.
    expect(kinds).toEqual([
      "header",
      "confidence",
      "killzone",
      "time",
      "prices",
      "reasoning",
    ]);
  });

  it("header reads 'SIGNAL {id} - {type} {instrument}' for non-LOW", () => {
    const sections = buildSignalSections(makeSignal());
    const header = sections.find((s) => s.kind === "header");
    expect(header?.text).toBe("SIGNAL 200626NY1 - LONG GCQ6");
  });

  it("LOW confidence flips the header to 'LOW SIGNAL …' and adds the warning", () => {
    const sections = buildSignalSections(makeSignal({ confidence: "LOW" }));
    const kinds = sections.map((s) => s.kind);
    expect(kinds).toContain("lowWarning");
    // Warning sits after time, before prices.
    expect(kinds.indexOf("lowWarning")).toBeGreaterThan(kinds.indexOf("time"));
    expect(kinds.indexOf("lowWarning")).toBeLessThan(kinds.indexOf("prices"));
    const header = sections.find((s) => s.kind === "header");
    expect(header?.text).toBe("LOW SIGNAL 200626NY1 - LONG GCQ6");
  });

  it("shows Status only when not ACTIVE", () => {
    const active = buildSignalSections(makeSignal({ status: "ACTIVE" }));
    expect(active.find((s) => s.kind === "status")).toBeUndefined();

    const invalidated = buildSignalSections(makeSignal({ status: "INVALIDATED" }));
    const status = invalidated.find((s) => s.kind === "status");
    expect(status?.text).toBe("INVALIDATED");
    // Status is last.
    expect(invalidated[invalidated.length - 1].kind).toBe("status");
  });

  it("omits confidence/killzone sections when absent", () => {
    const sections = buildSignalSections(
      makeSignal({ confidence: undefined, killzone: "" }),
    );
    const kinds = sections.map((s) => s.kind);
    expect(kinds).not.toContain("confidence");
    expect(kinds).not.toContain("killzone");
    // Header for an absent-confidence signal is plain SIGNAL.
    expect(sections[0].text).toBe("SIGNAL 200626NY1 - LONG GCQ6");
  });
});

describe("buildSignalSections — price rows", () => {
  it("builds Entry/Stop/T1..Tn rows with hit flags", () => {
    const sections = buildSignalSections(
      makeSignal({
        targets: [
          { label: "T1", price: 2350, hit: true },
          { label: "T2", price: 2360, hit: false },
        ],
      }),
    );
    const prices = sections.find((s) => s.kind === "prices");
    const labels = prices?.rows?.map((r) => r.label);
    expect(labels).toEqual(["Entry", "Stop", "T1", "T2"]);
    const t1 = prices?.rows?.find((r) => r.label === "T1");
    expect(t1?.hit).toBe(true);
    const entry = prices?.rows?.find((r) => r.label === "Entry");
    expect(entry?.price).toBe(2345.5);
  });
});
