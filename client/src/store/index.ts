import { create } from "zustand";
import type { UOAEvent } from "@/types/events";
import { createThemeSlice, type ThemeSlice } from "./themeSlice";
import { createViewSlice, type ViewSlice } from "./viewSlice";
import { createAuthSlice, type AuthSlice } from "./authSlice";
import { createSymbolSlice, type SymbolSlice } from "./symbolSlice";
import {
  createChartOverlaySlice,
  type ChartOverlaySlice,
} from "./chartOverlaySlice";
import { createDrawingsSlice, type DrawingsSlice } from "./drawingsSlice";
import { createHistorySlice, type HistorySlice } from "./historySlice";

export { GC_TICK_SIZE } from "./chartOverlaySlice";
export type { RightGutter } from "./chartOverlaySlice";

// ---------------------------------------------------------------------------
// UI Slice
// ---------------------------------------------------------------------------

const COLLAPSED_PREFIX = "booksmart:sidebar:";

function loadCollapsed(): Record<string, boolean> {
  const keys = ["program", "vpin", "signals", "brief"];
  const collapsed: Record<string, boolean> = {};
  for (const key of keys) {
    const val = localStorage.getItem(`${COLLAPSED_PREFIX}${key}:collapsed`);
    collapsed[key] = val === "true";
  }
  return collapsed;
}

interface UiSlice {
  collapsed: Record<string, boolean>;
  toggleCollapsed: (panelKey: string) => void;
}

// ---------------------------------------------------------------------------
// Chart Slice
// ---------------------------------------------------------------------------

const THRESHOLD_KEY = "booksmart:chart:threshold";
const LTM_MIN_KEY = "booksmart:chart:marker:ltm-min";
const LTM_MAX_KEY = "booksmart:chart:marker:ltm-max";
const LTM_VISIBLE_KEY = "booksmart:chart:show:ltm";
const TIMEFRAME_KEY = "booksmart:chart:timeframe";
const BOTTOM_OVERLAY_KEY = "booksmart:chart:bottom-overlay";
const WHEEL_MODE_KEY = "booksmart:chart:wheel-mode";
const CHART_TYPE_KEY = "booksmart:chart:type";
const BAR_PERIOD_KEY = "booksmart:chart:bar-period";

export type ChartTimeframe = "30m" | "1h" | "4h" | "12h" | "1D" | "1W" | "1M";

export const TIMEFRAME_SECONDS: Record<ChartTimeframe, number> = {
  "30m": 30 * 60,
  "1h": 60 * 60,
  "4h": 4 * 60 * 60,
  "12h": 12 * 60 * 60,
  "1D": 24 * 60 * 60,
  "1W": 7 * 24 * 60 * 60,
  "1M": 30 * 24 * 60 * 60,
};

export type BottomOverlay = "volume" | "delta" | "none";
export type WheelMode = "zoom" | "scroll";
export type ChartType = "line" | "bar" | "candle";
export type BarPeriodSec = 60 | 300 | 900 | 3600;

export const BAR_PERIOD_OPTIONS: Array<{ value: BarPeriodSec; label: string }> = [
  { value: 60, label: "1m" },
  { value: 300, label: "5m" },
  { value: 900, label: "15m" },
  { value: 3600, label: "1h" },
];

function loadWheelMode(): WheelMode {
  return localStorage.getItem(WHEEL_MODE_KEY) === "scroll" ? "scroll" : "zoom";
}

function loadChartType(): ChartType {
  const stored = localStorage.getItem(CHART_TYPE_KEY);
  return stored === "bar" || stored === "candle" ? stored : "line";
}

function loadBarPeriod(): BarPeriodSec {
  const stored = localStorage.getItem(BAR_PERIOD_KEY);
  const n = Number(stored);
  if (n === 60 || n === 300 || n === 900 || n === 3600) return n;
  return 60;
}

function loadBottomOverlay(): BottomOverlay {
  const stored = localStorage.getItem(BOTTOM_OVERLAY_KEY);
  if (stored === "volume" || stored === "delta") return stored;
  return "none";
}

function loadTimeframe(): ChartTimeframe {
  const stored = localStorage.getItem(TIMEFRAME_KEY);
  const valid: ChartTimeframe[] = ["30m", "1h", "4h", "12h", "1D", "1W", "1M"];
  return valid.includes(stored as ChartTimeframe)
    ? (stored as ChartTimeframe)
    : "30m";
}

interface MarkerSizes {
  ltmMin: number;
  ltmMax: number;
}

interface Visibility {
  ltm: boolean;
}

function loadNumber(key: string, fallback: number): number {
  const val = localStorage.getItem(key);
  if (val === null) return fallback;
  const n = Number(val);
  return Number.isFinite(n) ? n : fallback;
}

function loadVisibility(): Visibility {
  const val = localStorage.getItem(LTM_VISIBLE_KEY);
  return { ltm: val === null ? true : val !== "false" };
}

interface ChartSlice {
  threshold: number;
  timeWindow: number | null;
  markerSizes: MarkerSizes;
  visibility: Visibility;
  chartTimeframe: ChartTimeframe;
  bottomOverlay: BottomOverlay;
  wheelMode: WheelMode;
  isFreeZoom: boolean;
  chartType: ChartType;
  barPeriodSec: BarPeriodSec;
  setThreshold: (threshold: number) => void;
  setTimeWindow: (timeWindow: number | null) => void;
  setMarkerSizes: (sizes: Partial<MarkerSizes>) => void;
  setVisibility: (update: Partial<Visibility>) => void;
  setChartTimeframe: (tf: ChartTimeframe) => void;
  setBottomOverlay: (v: BottomOverlay) => void;
  setWheelMode: (m: WheelMode) => void;
  setIsFreeZoom: (v: boolean) => void;
  setChartType: (t: ChartType) => void;
  setBarPeriodSec: (p: BarPeriodSec) => void;
}

// ---------------------------------------------------------------------------
// Combined Store
// ---------------------------------------------------------------------------

// ---------------------------------------------------------------------------
// UOA Slice
// ---------------------------------------------------------------------------

const UOA_FILTER_KEY = "booksmart:uoa:filter";
const UOA_DTE_FILTER_KEY = "booksmart:uoa:dte-filter";

export type UOAFilter = "ALL" | "CALLS" | "PUTS";
// DTE filter semantics: 1DTE means "expires within 1 day" (i.e. dte ≤ 1),
// so 0DTE is included in every non-ALL bucket — matches how Unusual Whales,
// OptionsFlow etc. present the same filter.
export type UOADteFilter = "ALL" | "1DTE" | "2DTE" | "3DTE";

function loadUOAFilter(): UOAFilter {
  const stored = localStorage.getItem(UOA_FILTER_KEY);
  if (stored === "CALLS" || stored === "PUTS") return stored;
  return "ALL";
}

function loadUOADteFilter(): UOADteFilter {
  const stored = localStorage.getItem(UOA_DTE_FILTER_KEY);
  if (stored === "1DTE" || stored === "2DTE" || stored === "3DTE") return stored;
  return "ALL";
}

interface UOASlice {
  uoaEvents: UOAEvent[];
  uoaFilter: UOAFilter;
  uoaDteFilter: UOADteFilter;
  addUOAEvent: (event: UOAEvent) => void;
  setUOAFilter: (filter: UOAFilter) => void;
  setUOADteFilter: (filter: UOADteFilter) => void;
  clearUOAEvents: () => void;
}

const MAX_UOA_EVENTS = 100;

// ---------------------------------------------------------------------------
// Connection Slice
// ---------------------------------------------------------------------------

export type ConnectionStatus =
  | "connected"
  | "connecting"
  | "disconnected"
  | "reconnecting";

interface ConnectionSlice {
  connectionStatus: ConnectionStatus;
  setConnectionStatus: (status: ConnectionStatus) => void;
}

type BooksmartStore = UiSlice &
  ChartSlice &
  UOASlice &
  ConnectionSlice &
  ThemeSlice &
  ViewSlice &
  AuthSlice &
  SymbolSlice &
  ChartOverlaySlice &
  DrawingsSlice &
  HistorySlice;

export const useStore = create<BooksmartStore>()((set, get, store) => ({
  // --- Theme / View / Auth / Symbol (sliced) ---
  ...createThemeSlice(set, get, store),
  ...createViewSlice(set, get, store),
  ...createAuthSlice(set, get, store),
  ...createSymbolSlice(set, get, store),
  ...createChartOverlaySlice(set, get, store),
  ...createDrawingsSlice(set, get, store),
  ...createHistorySlice(set, get, store),

  // --- UI ---
  collapsed: loadCollapsed(),

  toggleCollapsed: (panelKey) =>
    set((state) => {
      const next = !state.collapsed[panelKey];
      localStorage.setItem(
        `${COLLAPSED_PREFIX}${panelKey}:collapsed`,
        String(next),
      );
      return { collapsed: { ...state.collapsed, [panelKey]: next } };
    }),

  // --- Chart ---
  // Default large-trade threshold tuned for GC futures — typical trades are
  // 1-10 contracts, so 5+ is already a meaningful aggregation event.
  threshold: loadNumber(THRESHOLD_KEY, 5),
  timeWindow: null,
  markerSizes: {
    ltmMin: loadNumber(LTM_MIN_KEY, 10),
    ltmMax: loadNumber(LTM_MAX_KEY, 30),
  },
  visibility: loadVisibility(),
  chartTimeframe: loadTimeframe(),
  bottomOverlay: loadBottomOverlay(),
  wheelMode: loadWheelMode(),
  isFreeZoom: false,
  chartType: loadChartType(),
  barPeriodSec: loadBarPeriod(),

  setThreshold: (threshold) => {
    localStorage.setItem(THRESHOLD_KEY, String(threshold));
    set({ threshold });
  },

  setTimeWindow: (timeWindow) => set({ timeWindow }),

  setMarkerSizes: (sizes) =>
    set((state) => {
      const next = { ...state.markerSizes, ...sizes };
      localStorage.setItem(LTM_MIN_KEY, String(next.ltmMin));
      localStorage.setItem(LTM_MAX_KEY, String(next.ltmMax));
      return { markerSizes: next };
    }),

  setVisibility: (update) =>
    set((state) => {
      const next = { ...state.visibility, ...update };
      if (update.ltm !== undefined) {
        localStorage.setItem(LTM_VISIBLE_KEY, String(update.ltm));
      }
      return { visibility: next };
    }),

  setChartTimeframe: (tf) => {
    localStorage.setItem(TIMEFRAME_KEY, tf);
    set({ chartTimeframe: tf });
  },

  setBottomOverlay: (v) => {
    localStorage.setItem(BOTTOM_OVERLAY_KEY, v);
    set({ bottomOverlay: v });
  },

  setWheelMode: (m) => {
    localStorage.setItem(WHEEL_MODE_KEY, m);
    set({ wheelMode: m });
  },

  setIsFreeZoom: (v) => set({ isFreeZoom: v }),

  setChartType: (t) => {
    localStorage.setItem(CHART_TYPE_KEY, t);
    set({ chartType: t });
  },

  setBarPeriodSec: (p) => {
    localStorage.setItem(BAR_PERIOD_KEY, String(p));
    set({ barPeriodSec: p });
  },

  // --- UOA ---
  uoaEvents: [],
  uoaFilter: loadUOAFilter(),
  uoaDteFilter: loadUOADteFilter(),

  addUOAEvent: (event) =>
    set((state) => {
      if (state.uoaEvents.some((e) => e.event_id === event.event_id))
        return state;
      return {
        uoaEvents: [event, ...state.uoaEvents].slice(0, MAX_UOA_EVENTS),
      };
    }),

  setUOAFilter: (filter) => {
    localStorage.setItem(UOA_FILTER_KEY, filter);
    set({ uoaFilter: filter });
  },

  setUOADteFilter: (filter) => {
    localStorage.setItem(UOA_DTE_FILTER_KEY, filter);
    set({ uoaDteFilter: filter });
  },

  clearUOAEvents: () => set({ uoaEvents: [] }),

  // --- Connection ---
  connectionStatus: "connecting",
  setConnectionStatus: (status) => set({ connectionStatus: status }),
}));
