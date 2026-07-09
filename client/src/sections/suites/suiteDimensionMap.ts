import { EventType } from "@/services/data-source/DataSource";

// ---------------------------------------------------------------------------
// Suite → dimension → producer matrix (Phase 8).
//
// The roster is FROZEN at 8 suites (absorption folds into liquidity per
// SPECIALIST:liquidity). Each suite resolves to a real, wired event source OR a
// named client-side aggregation — there is NO suite without a producer.
//
// The six CONFLUENCE DIMENSIONS mirror the legend in
// `src/booksmart/ai/prompt_builder.py:_dimensions_legend` (CRB 0.1 / Contract 3):
//
//   1. FLOW (collinear, ONE vote): delta + program + svi
//   2. BOOK-LIQUIDITY:             heatmap + liquidity_markers + liquidity_targets
//   3. ABSORPTION-AT-LEVEL:        absorption + absorption_sweeps + absorption_at_levels
//   4. OPTIONS/GAMMA:              options + hedging_pressure
//   5. LARGE-PRINTS:               large_trades
//   6. VOLUME-PROFILE VALUE:       volume_profile (semi-independent of dim 2)
//
// Absorption (dim 3) is not a standalone suite: its events (ABSORPTION, SWEEP)
// fold into the liquidity suite's readout, matching the backend roster of 8.
// ---------------------------------------------------------------------------

/** The six independent confluence dimensions from prompt_builder.py. */
export const CONFLUENCE_DIMENSIONS = [
  "FLOW",
  "BOOK-LIQUIDITY",
  "ABSORPTION-AT-LEVEL",
  "OPTIONS/GAMMA",
  "LARGE-PRINTS",
  "VOLUME-PROFILE VALUE",
] as const;

export type ConfluenceDimension = (typeof CONFLUENCE_DIMENSIONS)[number];

/** Stable ids for the 8 frozen suites. */
export const SUITE_IDS = [
  "liquidity",
  "volume-profile",
  "key-levels",
  "hedging",
  "delta",
  "options",
  "svi",
  "large-trades",
] as const;

export type SuiteId = (typeof SUITE_IDS)[number];

// How a suite's live readout is fed:
//   - "event": subscribe one or more wired EventType frames directly.
//   - "aggregation": a named client-side derivation (no dedicated backend event).
export type SuiteSource =
  | { kind: "event"; events: EventType[] }
  | { kind: "aggregation"; name: string; from: EventType[] };

export interface SuiteDescriptor {
  id: SuiteId;
  /** Selector / header label. */
  label: string;
  /** Which confluence dimension this suite contributes to. */
  dimension: ConfluenceDimension;
  /** The ONE real wired source (or named client aggregation). */
  source: SuiteSource;
}

// The frozen roster. Every entry MUST have a producer (event or aggregation);
// the suiteDimensionMap test fails if any suite resolves to no source.
export const SUITE_DESCRIPTORS: Record<SuiteId, SuiteDescriptor> = {
  liquidity: {
    id: "liquidity",
    label: "Liquidity",
    dimension: "BOOK-LIQUIDITY",
    // Absorption folds in: ABSORPTION + SWEEP ride alongside LIQUIDITY_MARKER.
    source: {
      kind: "event",
      events: [
        EventType.LIQUIDITY_MARKER,
        EventType.ABSORPTION,
        EventType.SWEEP,
      ],
    },
  },
  "volume-profile": {
    id: "volume-profile",
    label: "Volume Profile",
    dimension: "VOLUME-PROFILE VALUE",
    // Computed client-side (the Phase 6 VP) by binning TRADE frames — there is
    // no backend volume-profile event.
    source: { kind: "aggregation", name: "client-side VP", from: [EventType.TRADE] },
  },
  "key-levels": {
    id: "key-levels",
    label: "Key Levels",
    dimension: "BOOK-LIQUIDITY",
    source: { kind: "event", events: [EventType.LIQUIDITY_KEY_LEVEL] },
  },
  hedging: {
    id: "hedging",
    label: "Hedging",
    dimension: "OPTIONS/GAMMA",
    source: { kind: "event", events: [EventType.HEDGING_PRESSURE] },
  },
  delta: {
    id: "delta",
    label: "Delta / CVD",
    dimension: "FLOW",
    source: { kind: "event", events: [EventType.DELTA] },
  },
  options: {
    id: "options",
    label: "Options / UOA",
    dimension: "OPTIONS/GAMMA",
    source: { kind: "event", events: [EventType.UOA] },
  },
  svi: {
    id: "svi",
    label: "SVI",
    dimension: "FLOW",
    source: { kind: "event", events: [EventType.SVI, EventType.SVI_ALERT] },
  },
  "large-trades": {
    id: "large-trades",
    label: "Large Trades",
    dimension: "LARGE-PRINTS",
    // No dedicated event — aggregated client-side off the TRADE stream.
    source: { kind: "aggregation", name: "large-trade aggregation", from: [EventType.TRADE] },
  },
};

/** The roster, in display order. */
export const SUITE_ROSTER: SuiteDescriptor[] = SUITE_IDS.map(
  (id) => SUITE_DESCRIPTORS[id],
);

/** The EventType(s) a suite subscribes to for its live readout. */
export function suiteEvents(id: SuiteId): EventType[] {
  const src = SUITE_DESCRIPTORS[id].source;
  return src.kind === "event" ? src.events : src.from;
}
