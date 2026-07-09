import { useState } from "react";
import NotesLayout from "@/components/labs/NotesLayout";
import SuiteLiveReadout from "./SuiteLiveReadout";
import SuiteContribution from "./SuiteContribution";
import {
  SUITE_DESCRIPTORS,
  SUITE_ROSTER,
  type SuiteId,
} from "./suiteDimensionMap";

// IndicatorSuites — Phase 8.
//
// Reuses NotesLayout: left pane = the 8-suite roster selector; main view = TWO
// divider-separated blocks:
//   (1) SuiteLiveReadout   — live per-suite event readout (rolling list)
//   (2) SuiteContribution  — the suite's contribution to the latest signal
//                            (Signal-Lab-link fallback; structured ledger = 8b)

export default function IndicatorSuites() {
  // Default to the first suite in the roster. Unlike the Labs (newest-first
  // history selection), the roster is a fixed list, so a plain selection
  // suffices — no useLatestSelection.
  const [selectedId, setSelectedId] = useState<SuiteId>(SUITE_ROSTER[0].id);

  const suite = SUITE_DESCRIPTORS[selectedId];

  const menuItems = SUITE_ROSTER.map((s) => ({
    id: s.id,
    title: s.label,
    subtitle: s.dimension,
  }));

  return (
    <NotesLayout
      menuTitle="Suites"
      items={menuItems}
      selectedId={selectedId}
      onSelect={(id) => setSelectedId(id as SuiteId)}
    >
      <div style={{ display: "flex", flexDirection: "column" }}>
        {/* Block (1): live readout. */}
        <div style={{ paddingBottom: 20, borderBottom: "1px solid var(--border-subtle)" }}>
          {/* Keyed by suite so switching suites remounts with an empty list. */}
          <SuiteLiveReadout key={suite.id} suite={suite} />
        </div>
        {/* Block (2): contribution to the latest signal. */}
        <div style={{ paddingTop: 20 }}>
          <SuiteContribution suite={suite} />
        </div>
      </div>
    </NotesLayout>
  );
}
