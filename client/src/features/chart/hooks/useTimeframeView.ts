/**
 * Phase 5a — `useTimeframeView`
 *
 * VERBATIM extraction of the timeframe / view-control effects from
 * `PriceChart.tsx`:
 *   - timeframe-selector change → re-apply visible range + reset live edge
 *   - wheel-mode (zoom vs scroll) → chart handleScale/handleScroll options
 *   - scroll-lock → lock view to live price + persist to localStorage
 *   - crosshair toggle → crosshair options + persist to localStorage
 *
 * `applyTimeframeRange` + the dynamic-rightOffset / free-zoom / live-edge
 * hysteresis live in `useChartInstance` (the visible-range subscription is part
 * of `buildChart`); this hook owns only the user-control effects. Nothing is
 * re-derived — refs/state arrive as arguments from `ChartShell`.
 */
import { useEffect } from "react";
import { LineStyle, CrosshairMode } from "lightweight-charts";
import {
  TIMEFRAME_SECONDS,
  type ChartTimeframe,
  type WheelMode,
} from "@/store/index.ts";
import type { ChartRefs } from "../chartRefs.ts";
import { applyTimeframeRange } from "./useChartInstance.ts";

function getCssVar(name: string): string {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim();
}

interface UseTimeframeViewArgs {
  refs: ChartRefs;
  chartTimeframe: ChartTimeframe;
  wheelMode: WheelMode;
  scrollLocked: boolean;
  crosshairEnabled: boolean;
  theme: string;
  chartReady: number;
  setIsAtLiveEdge: (v: boolean) => void;
}

export function useTimeframeView({
  refs,
  chartTimeframe,
  wheelMode,
  scrollLocked,
  crosshairEnabled,
  theme,
  chartReady,
  setIsAtLiveEdge,
}: UseTimeframeViewArgs): void {
  const {
    chartRef,
    lastTimeRef,
    priceDataRef,
    isAtLiveEdgeRef,
    programmaticRangeRef,
    scrollLockedRef,
  } = refs;

  // -----------------------------------------------------------------------
  // React to timeframe selector changes — update visible range immediately
  // (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart || priceDataRef.current.length === 0) return;
    const lastTime = lastTimeRef.current;
    if (lastTime === 0) return;
    programmaticRangeRef.current = true;
    applyTimeframeRange(chart, TIMEFRAME_SECONDS[chartTimeframe], lastTime);
    programmaticRangeRef.current = false;
    isAtLiveEdgeRef.current = true;
    const raf = requestAnimationFrame(() => {
      setIsAtLiveEdge(true);
    });
    return () => cancelAnimationFrame(raf);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chartTimeframe]);

  // -----------------------------------------------------------------------
  // Wheel mode — zoom on scroll vs. scroll the time axis on scroll (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;
    // ScrollLock fully disables both; skip here to avoid overriding that.
    if (scrollLockedRef.current) return;

    chart.applyOptions({
      handleScale: {
        mouseWheel: wheelMode === "zoom",
        pinch: true,
        axisPressedMouseMove: true,
      },
      handleScroll: {
        mouseWheel: wheelMode === "scroll",
        pressedMouseMove: true,
        horzTouchDrag: true,
        vertTouchDrag: true,
      },
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [wheelMode, scrollLocked, chartReady]);

  // -----------------------------------------------------------------------
  // Scroll lock — apply chart options when scrollLocked changes (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;

    if (scrollLocked) {
      chart.timeScale().applyOptions({
        rightOffset: 5,
        shiftVisibleRangeOnNewBar: true,
      });
      chart.applyOptions({
        handleScroll: false,
        handleScale: false,
      });
      chart.timeScale().scrollToRealTime();
    } else {
      chart.applyOptions({
        handleScroll: true,
        handleScale: true,
      });
    }

    localStorage.setItem("booksmart:chart:scrollLock", String(scrollLocked));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scrollLocked, chartReady]);

  // -----------------------------------------------------------------------
  // Crosshair toggle — apply options when crosshairEnabled changes (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;

    const accentPrimary = getCssVar("--accent-primary");
    const crosshairColor =
      theme === "dark" ? "rgba(255,255,255,0.5)" : "rgba(0,0,0,0.4)";

    if (crosshairEnabled) {
      chart.applyOptions({
        crosshair: {
          mode: CrosshairMode.Normal,
          vertLine: {
            visible: true,
            labelVisible: true,
            color: crosshairColor,
            width: 1,
            style: LineStyle.Dashed,
            labelBackgroundColor: accentPrimary,
          },
          horzLine: {
            visible: true,
            labelVisible: true,
            color: crosshairColor,
            width: 1,
            style: LineStyle.Dashed,
            labelBackgroundColor: accentPrimary,
          },
        },
      });
    } else {
      chart.applyOptions({
        crosshair: {
          mode: CrosshairMode.Normal,
          vertLine: { visible: false, labelVisible: false },
          horzLine: { visible: false, labelVisible: false },
        },
      });
    }

    localStorage.setItem("booksmart:chart:crosshair", String(crosshairEnabled));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [crosshairEnabled, theme]);
}
