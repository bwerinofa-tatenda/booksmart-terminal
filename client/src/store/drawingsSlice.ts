import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// Drawings slice — Phase 6.
//
// Drawing lines (horizontal + trendline) are persisted PER SYMBOL so a chart
// switch swaps the drawing set. Anchors are stored as LOGICAL coordinates
// `(time, price)` — never pixels — so the `DrawingPrimitive` can re-project
// them on every paint (and survive pan/zoom + the off-screen clamp branch).
//
// Persisted to localStorage under `booksmart:chart:drawings`, a map keyed by
// `SymbolDescriptor.id` (the v1 scaffold has a single GC key, but the shape is
// already multi-symbol so a later symbol sprint needs no migration).
// ---------------------------------------------------------------------------

export const DRAWINGS_STORAGE_KEY = "booksmart:chart:drawings";

export type DrawingTool = "cursor" | "horizontal" | "trendline" | "delete";

/** A single logical anchor: a monotonic chart time (unix seconds, post-adjust)
 *  and a price. Horizontal lines use only `price` (time is ignored / 0). */
export interface DrawingAnchor {
  time: number;
  price: number;
}

export interface Drawing {
  id: string;
  kind: "horizontal" | "trendline";
  /** Horizontal: one anchor (price). Trendline: two anchors. */
  anchors: DrawingAnchor[];
  color: string;
}

/** Map of symbol-id → drawings for that symbol. */
type DrawingsBySymbol = Record<string, Drawing[]>;

function loadDrawings(): DrawingsBySymbol {
  try {
    const raw = localStorage.getItem(DRAWINGS_STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === "object") return parsed as DrawingsBySymbol;
    return {};
  } catch {
    return {};
  }
}

function persistDrawings(all: DrawingsBySymbol): void {
  try {
    localStorage.setItem(DRAWINGS_STORAGE_KEY, JSON.stringify(all));
  } catch {
    /* localStorage may be unavailable (private mode) — drawings stay in-memory */
  }
}

export interface DrawingsSlice {
  /** All drawings, keyed by symbol id. */
  drawingsBySymbol: DrawingsBySymbol;
  /** The currently active draw tool (drives the capture layer pointerEvents). */
  activeDrawTool: DrawingTool;
  /** Default color new drawings are created with. */
  drawingColor: string;

  setActiveDrawTool: (tool: DrawingTool) => void;
  setDrawingColor: (color: string) => void;
  addDrawing: (symbolId: string, drawing: Drawing) => void;
  removeDrawing: (symbolId: string, drawingId: string) => void;
  clearDrawings: (symbolId: string) => void;
  /** Replace a drawing's anchors (used when a handle is dragged). */
  updateDrawing: (symbolId: string, drawingId: string, anchors: DrawingAnchor[]) => void;
}

export const createDrawingsSlice: StateCreator<
  DrawingsSlice,
  [],
  [],
  DrawingsSlice
> = (set) => ({
  drawingsBySymbol: loadDrawings(),
  activeDrawTool: "cursor",
  drawingColor: "#3b82f6",

  setActiveDrawTool: (tool) => set({ activeDrawTool: tool }),
  setDrawingColor: (color) => set({ drawingColor: color }),

  addDrawing: (symbolId, drawing) =>
    set((state) => {
      const next: DrawingsBySymbol = {
        ...state.drawingsBySymbol,
        [symbolId]: [...(state.drawingsBySymbol[symbolId] ?? []), drawing],
      };
      persistDrawings(next);
      return { drawingsBySymbol: next };
    }),

  removeDrawing: (symbolId, drawingId) =>
    set((state) => {
      const existing = state.drawingsBySymbol[symbolId] ?? [];
      const next: DrawingsBySymbol = {
        ...state.drawingsBySymbol,
        [symbolId]: existing.filter((d) => d.id !== drawingId),
      };
      persistDrawings(next);
      return { drawingsBySymbol: next };
    }),

  clearDrawings: (symbolId) =>
    set((state) => {
      const next: DrawingsBySymbol = {
        ...state.drawingsBySymbol,
        [symbolId]: [],
      };
      persistDrawings(next);
      return { drawingsBySymbol: next };
    }),

  updateDrawing: (symbolId, drawingId, anchors) =>
    set((state) => {
      const existing = state.drawingsBySymbol[symbolId] ?? [];
      const next: DrawingsBySymbol = {
        ...state.drawingsBySymbol,
        [symbolId]: existing.map((d) =>
          d.id === drawingId ? { ...d, anchors } : d,
        ),
      };
      persistDrawings(next);
      return { drawingsBySymbol: next };
    }),
});
