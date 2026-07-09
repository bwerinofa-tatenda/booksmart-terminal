/**
 * Phase 5a — canonical chart context + tooltip singleton.
 *
 * Extracted (VERBATIM) out of `PriceChart.tsx` into a non-component module so
 * that `ChartShell`, `PriceChart` (re-export shim), and the existing overlays
 * all share ONE `ChartContext` object and ONE `CanvasTooltipManager` instance.
 * Keeping these out of the `.tsx` shell also avoids react-refresh's
 * "only-export-components" warning for non-component exports.
 *
 * The `ChartContext` shape (chartRef / seriesRef / containerRef / chartReady /
 * adjustTime) is the overlay-alignment contract and is unchanged.
 */
import { createContext, useContext, type RefObject, type ReactNode } from "react";
import type { IChartApi, ISeriesApi, SeriesType } from "lightweight-charts";

export interface ChartContextValue {
  chartRef: RefObject<IChartApi | null>;
  seriesRef: RefObject<ISeriesApi<SeriesType> | null>;
  containerRef: RefObject<HTMLDivElement | null>;
  chartReady: number;
  /** Returns the adjusted (monotonically increasing) timestamp for a raw unix-seconds value. */
  adjustTime: (rawSeconds: number) => number;
}

export const ChartContext = createContext<ChartContextValue | null>(null);

export function useChartContext(): ChartContextValue {
  const ctx = useContext(ChartContext);
  if (!ctx) {
    throw new Error("useChartContext must be used within ChartShell");
  }
  return ctx;
}

// ---------------------------------------------------------------------------
// Canvas Tooltip Manager — singleton hit-area registry (VERBATIM)
// ---------------------------------------------------------------------------

interface HitArea {
  priority: number; // 1 = highest
  id: string;
  test: (x: number, y: number) => boolean;
  content: () => ReactNode;
}

class CanvasTooltipManagerImpl {
  private static instance: CanvasTooltipManagerImpl | null = null;
  private registrations: HitArea[] = [];

  static getInstance(): CanvasTooltipManagerImpl {
    if (!CanvasTooltipManagerImpl.instance) {
      CanvasTooltipManagerImpl.instance = new CanvasTooltipManagerImpl();
    }
    return CanvasTooltipManagerImpl.instance;
  }

  register(areas: HitArea[]): void {
    this.registrations.push(...areas);
    this.registrations.sort((a, b) => a.priority - b.priority);
  }

  clear(id?: string): void {
    if (id) {
      this.registrations = this.registrations.filter((r) => r.id !== id);
    } else {
      this.registrations = [];
    }
  }

  hitTest(x: number, y: number): HitArea | null {
    for (const area of this.registrations) {
      if (area.test(x, y)) return area;
    }
    return null;
  }
}

export const CanvasTooltipManager = CanvasTooltipManagerImpl.getInstance();
