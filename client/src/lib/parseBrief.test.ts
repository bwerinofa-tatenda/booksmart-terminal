import { describe, it, expect } from "vitest";
import { parseBrief } from "./parseBrief";

const FULL_BRIEF = `## PRIMARY HYPOTHESIS
Buyers accumulating at 2345 into NY open; continuation higher.
Confidence: HIGH · Probability: 0.62

## ALTERNATIVE HYPOTHESES
- Continuation despite warning signals — P: 0.25 — Invalidates primary if: price closes below 2340

## KEY EVIDENCE
- SVI TRENDING_LONG + 4 HELD absorptions at 2345 → supports A
- Delta aligned bullish across 5m/15m → supports A

## KEY LEVELS & TRIGGERS
- 2345 — support (heatmap key level) — bounce confirms continuation
- 2360 — resistance (options wall) — break extends

## ACTION WINDOW
Watch for acceptance above 2350 in the next 30-60 minutes.`;

// Mid-section truncation: stops in the middle of KEY EVIDENCE.
const TRUNCATED_BRIEF = `## PRIMARY HYPOTHESIS
Sellers distributing at 2400; reversal pending break of 2390.
Confidence: MEDIUM · Probability: 0.55

## ALTERNATIVE HYPOTHESES
- Continuation higher — P: 0.30

## KEY EVIDENCE
- SVI flipping to TRENDING_SHORT and prog`;

// Header drift: the model emitted a different header casing/wording.
const HEADER_DRIFT_BRIEF = `## Primary Hypothesis
Two-sided rotational auction bracketed by 2340/2360; stand aside.
Confidence: low · Probability: 0.40

## Some Other Heading
This narrative section has a header we do not recognize.

## Action Window
Acceptance outside the bracket ends the balance.`;

const WEEKLY_BRIEF = `# Weekly Recap

Gold spent the week balancing between 2330 and 2375. Flow was two-sided
with no sustained directional conviction. The options surface held a put
wall at 2330 that absorbed every probe lower.

Into next week, watch for acceptance outside that range.`;

describe("parseBrief — narrative always renders", () => {
  it("always returns the full content as narrative", () => {
    for (const content of [FULL_BRIEF, TRUNCATED_BRIEF, HEADER_DRIFT_BRIEF, WEEKLY_BRIEF]) {
      const parsed = parseBrief(content);
      expect(parsed.narrative).toBe(content);
      expect(parsed.narrative.trim().length).toBeGreaterThan(0);
    }
  });

  it("never throws on odd input and degrades to empty narrative", () => {
    for (const bad of [null, undefined, 42, {}, [], ""]) {
      const parsed = parseBrief(bad as unknown);
      expect(parsed.sections).toEqual([]);
      expect(parsed.confidence).toBeNull();
      expect(parsed.probability).toBeNull();
      expect(typeof parsed.narrative).toBe("string");
    }
  });

  it("never emits a blank-body section", () => {
    for (const content of [FULL_BRIEF, TRUNCATED_BRIEF, HEADER_DRIFT_BRIEF, WEEKLY_BRIEF]) {
      const parsed = parseBrief(content);
      for (const section of parsed.sections) {
        expect(section.body.trim().length).toBeGreaterThan(0);
      }
    }
  });
});

describe("parseBrief — layered structure (best-effort enhancement)", () => {
  it("extracts all five sections + confidence/probability from a full brief", () => {
    const parsed = parseBrief(FULL_BRIEF);
    const titles = parsed.sections.map((s) => s.title);
    expect(titles).toEqual([
      "PRIMARY HYPOTHESIS",
      "ALTERNATIVE HYPOTHESES",
      "KEY EVIDENCE",
      "KEY LEVELS & TRIGGERS",
      "ACTION WINDOW",
    ]);
    expect(parsed.confidence).toBe("HIGH");
    expect(parsed.probability).toBe("0.62");
    // The PRIMARY HYPOTHESIS body carries the hypothesis text.
    expect(parsed.sections[0].body).toContain("accumulating at 2345");
  });

  it("degrades a truncated brief to the sections it does have (non-empty)", () => {
    const parsed = parseBrief(TRUNCATED_BRIEF);
    const titles = parsed.sections.map((s) => s.title);
    expect(titles).toContain("PRIMARY HYPOTHESIS");
    expect(titles).toContain("KEY EVIDENCE");
    // It never had KEY LEVELS & TRIGGERS / ACTION WINDOW.
    expect(titles).not.toContain("ACTION WINDOW");
    expect(parsed.confidence).toBe("MEDIUM");
    // Every section that IS present still has a body.
    for (const s of parsed.sections) expect(s.body.trim().length).toBeGreaterThan(0);
  });

  it("matches headers case-insensitively and drops unknown headers", () => {
    const parsed = parseBrief(HEADER_DRIFT_BRIEF);
    const titles = parsed.sections.map((s) => s.title);
    expect(titles).toContain("PRIMARY HYPOTHESIS");
    expect(titles).toContain("ACTION WINDOW");
    // "Some Other Heading" is not a known schema header → not extracted.
    expect(titles.every((t) => t === t.toUpperCase())).toBe(true);
    expect(titles).not.toContain("SOME OTHER HEADING");
    expect(parsed.confidence).toBe("LOW");
  });

  it("renders a weekly brief as narrative with no structured sections", () => {
    const parsed = parseBrief(WEEKLY_BRIEF);
    expect(parsed.narrative).toBe(WEEKLY_BRIEF);
    expect(parsed.sections).toEqual([]);
    expect(parsed.confidence).toBeNull();
    expect(parsed.probability).toBeNull();
  });
});
