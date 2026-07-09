import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// Chart-overlay slice — Phase 6.
//
// The right gutter is a MUTUALLY-EXCLUSIVE toggle: Volume Profile and Bookmap
// bars both draw against the right price axis and would overdraw each other if
// co-rendered, so exactly one (or neither) is active at a time. There is no
// shared width-budget machinery — `rightGutter` is the single source of truth.
//
// Also holds the small set of VP / Bookmap tuning knobs surfaced in the chart
// settings popover.
// ---------------------------------------------------------------------------

const RIGHT_GUTTER_KEY = "booksmart:chart:right-gutter";
const VP_BIN_MULT_KEY = "booksmart:chart:vp:bin-mult";
const BOOKMAP_PCTL_KEY = "booksmart:chart:bookmap:pctl";

/** GC futures tick size (price increment). VP bins are multiples of this. */
export const GC_TICK_SIZE = 0.1;

/** Which right-axis overlay is active. `off` renders neither. */
export type RightGutter = "off" | "vp" | "bookmap";

function loadRightGutter(): RightGutter {
  const stored = localStorage.getItem(RIGHT_GUTTER_KEY);
  if (stored === "vp" || stored === "bookmap" || stored === "off") return stored;
  return "off";
}

function loadNumber(key: string, fallback: number): number {
  const val = localStorage.getItem(key);
  if (val === null) return fallback;
  const n = Number(val);
  return Number.isFinite(n) ? n : fallback;
}

export interface ChartOverlaySlice {
  /** The active right-gutter overlay (mutually exclusive). */
  rightGutter: RightGutter;
  /** Volume-profile bin size = GC_TICK_SIZE × this multiple. */
  vpBinMultiple: number;
  /** Bookmap percentile cutoff (0..1) for bar-width normalization. */
  bookmapPercentile: number;

  setRightGutter: (g: RightGutter) => void;
  setVpBinMultiple: (m: number) => void;
  setBookmapPercentile: (p: number) => void;
}

export const createChartOverlaySlice: StateCreator<
  ChartOverlaySlice,
  [],
  [],
  ChartOverlaySlice
> = (set) => ({
  rightGutter: loadRightGutter(),
  vpBinMultiple: loadNumber(VP_BIN_MULT_KEY, 1),
  bookmapPercentile: loadNumber(BOOKMAP_PCTL_KEY, 0.95),

  setRightGutter: (g) => {
    localStorage.setItem(RIGHT_GUTTER_KEY, g);
    set({ rightGutter: g });
  },

  setVpBinMultiple: (m) => {
    const clamped = Math.max(1, Math.round(m));
    localStorage.setItem(VP_BIN_MULT_KEY, String(clamped));
    set({ vpBinMultiple: clamped });
  },

  setBookmapPercentile: (p) => {
    const clamped = Math.max(0.5, Math.min(1, p));
    localStorage.setItem(BOOKMAP_PCTL_KEY, String(clamped));
    set({ bookmapPercentile: clamped });
  },
});
