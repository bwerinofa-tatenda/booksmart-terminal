/**
 * Phase 5b — `ChartToolbar`
 *
 * The trimmed chart toolbar, extracted from the legacy `PriceChart.tsx`
 * top-right controls + the `TimeframeSelector`. It is wired to the ChartShell
 * state/refs that Phase 5a created (crosshair / scroll-lock loaded from
 * localStorage but with no toggles yet — the toggles live here now).
 *
 * KEPT controls: symbol search, timeframe selector, line/bar toggle +
 * bar-period, wheel-mode, crosshair/pointer toggle, Home (snap-to-live),
 * scroll-lock toggle, settings button.
 *
 * DELETED from the legacy toolbar: the heatmap quick-toggle (Flame), the
 * ChartLegendStrip, and — via the settings popover — the spoof/pull/stack /
 * key-level / economic-calendar / holiday controls (removed from the rebuild).
 */
import { useEffect, useState } from "react";
import type { RefObject, MutableRefObject } from "react";
import type { IChartApi } from "lightweight-charts";
import {
  Settings,
  Crosshair,
  MousePointer2,
  ChevronsRight,
  Lock,
  Unlock,
  Home,
  ZoomIn,
  MoveHorizontal,
  LineChart as LineChartIcon,
  BarChart3,
  CandlestickChart,
} from "lucide-react";
import {
  useStore,
  TIMEFRAME_SECONDS,
  BAR_PERIOD_OPTIONS,
  type ChartTimeframe,
} from "@/store/index.ts";
import { applyTimeframeRange } from "./hooks/useChartInstance.ts";
import ChartSettingsPopover from "./ChartSettingsPopover.tsx";
import SymbolSearch from "./SymbolSearch.tsx";

const TIMEFRAMES: Array<{ key: ChartTimeframe; label: string }> = [
  { key: "30m", label: "30m" },
  { key: "1h", label: "1H" },
  { key: "4h", label: "4H" },
  { key: "12h", label: "12H" },
  { key: "1D", label: "1D" },
  { key: "1W", label: "1W" },
  { key: "1M", label: "1M" },
];

const iconButtonStyle = (active: boolean): React.CSSProperties => ({
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  width: 28,
  height: 28,
  border: "1px solid var(--border-subtle)",
  borderRadius: 6,
  background: "var(--bg-secondary)",
  color: active ? "var(--accent-primary)" : "var(--text-secondary)",
  cursor: "pointer",
});

// ---------------------------------------------------------------------------
// Timeframe selector (extracted VERBATIM from PriceChart)
// ---------------------------------------------------------------------------

function TimeframeSelector() {
  const chartTimeframe = useStore((s) => s.chartTimeframe);
  const setChartTimeframe = useStore((s) => s.setChartTimeframe);
  const isFreeZoom = useStore((s) => s.isFreeZoom);
  const setIsFreeZoom = useStore((s) => s.setIsFreeZoom);

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        background: "var(--bg-secondary)",
        border: "1px solid var(--border-subtle)",
        borderRadius: 6,
        padding: "2px 4px",
        gap: 2,
        fontSize: 11,
        lineHeight: 1,
        userSelect: "none",
      }}
    >
      {isFreeZoom && (
        <span
          onClick={() => setIsFreeZoom(false)}
          style={{
            padding: "2px 6px",
            borderRadius: 4,
            fontSize: 10,
            fontWeight: 600,
            color: "var(--accent-primary)",
            background: "rgba(59,130,246,0.12)",
            cursor: "pointer",
            marginRight: 2,
          }}
          title="Free zoom active — click to release"
        >
          FREE
        </span>
      )}
      {TIMEFRAMES.map(({ key, label }) => (
        <button
          key={key}
          onClick={() => {
            setIsFreeZoom(false);
            setChartTimeframe(key);
          }}
          style={{
            padding: "2px 6px",
            borderRadius: 4,
            border: "none",
            cursor: "pointer",
            fontSize: 11,
            fontFamily: "inherit",
            background:
              !isFreeZoom && chartTimeframe === key
                ? "var(--accent-primary)"
                : "transparent",
            color: "var(--text-primary)",
            opacity: isFreeZoom ? 0.55 : 1,
            transition: "background 120ms ease-out, opacity 120ms ease-out",
          }}
          aria-pressed={!isFreeZoom && chartTimeframe === key}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// ChartToolbar
// ---------------------------------------------------------------------------

export interface ChartToolbarProps {
  chartRef: RefObject<IChartApi | null>;
  lastTimeRef: MutableRefObject<number>;
  programmaticRangeRef: MutableRefObject<boolean>;
  isAtLiveEdgeRef: MutableRefObject<boolean>;
  crosshairEnabled: boolean;
  setCrosshairEnabled: (v: boolean) => void;
  scrollLocked: boolean;
  setScrollLocked: (v: boolean) => void;
  isAtLiveEdge: boolean;
  setIsAtLiveEdge: (v: boolean) => void;
}

export default function ChartToolbar({
  chartRef,
  lastTimeRef,
  programmaticRangeRef,
  isAtLiveEdgeRef,
  crosshairEnabled,
  setCrosshairEnabled,
  scrollLocked,
  setScrollLocked,
  isAtLiveEdge,
  setIsAtLiveEdge,
}: ChartToolbarProps) {
  const chartType = useStore((s) => s.chartType);
  const setChartType = useStore((s) => s.setChartType);
  const barPeriodSec = useStore((s) => s.barPeriodSec);
  const setBarPeriodSec = useStore((s) => s.setBarPeriodSec);
  const wheelMode = useStore((s) => s.wheelMode);
  const setWheelMode = useStore((s) => s.setWheelMode);
  const setIsFreeZoom = useStore((s) => s.setIsFreeZoom);

  const [settingsOpen, setSettingsOpen] = useState(false);

  // Close settings on outside click (VERBATIM from PriceChart).
  useEffect(() => {
    if (!settingsOpen) return;
    const handler = () => setSettingsOpen(false);
    window.addEventListener("click", handler);
    return () => window.removeEventListener("click", handler);
  }, [settingsOpen]);

  // Home — reset to 30m live-edge view (VERBATIM from PriceChart).
  const handleHome = () => {
    setIsFreeZoom(false);
    const chart = chartRef.current;
    const lastTime = lastTimeRef.current;
    if (
      useStore.getState().chartTimeframe === "30m" &&
      chart &&
      lastTime > 0
    ) {
      programmaticRangeRef.current = true;
      applyTimeframeRange(chart, TIMEFRAME_SECONDS["30m"], lastTime);
      programmaticRangeRef.current = false;
    } else {
      useStore.getState().setChartTimeframe("30m");
    }
    isAtLiveEdgeRef.current = true;
    setIsAtLiveEdge(true);
    chart?.timeScale().scrollToRealTime();
  };

  return (
    <>
      {/* Top-left: symbol switcher */}
      <div
        style={{
          position: "absolute",
          top: 8,
          left: 8,
          zIndex: 9,
        }}
      >
        <SymbolSearch />
      </div>

      {/* Top-right: timeframe + chart controls + settings */}
      <div
        style={{
          position: "absolute",
          top: 8,
          right: 88,
          display: "flex",
          alignItems: "center",
          gap: 8,
          zIndex: 9,
        }}
      >
        <TimeframeSelector />

        {/* Chart type cycle: line → bars → candles → line */}
        <button
          onClick={() =>
            setChartType(
              chartType === "line"
                ? "bar"
                : chartType === "bar"
                  ? "candle"
                  : "line",
            )
          }
          className="transition-interactive"
          style={iconButtonStyle(chartType !== "line")}
          aria-label={`Chart type: ${chartType} (click to cycle line / bars / candles)`}
          title={
            chartType === "line"
              ? "Line — click for bars"
              : chartType === "bar"
                ? "Bars — click for candles"
                : "Candles — click for line"
          }
        >
          {chartType === "line" ? (
            <LineChartIcon size={16} />
          ) : chartType === "bar" ? (
            <BarChart3 size={16} />
          ) : (
            <CandlestickChart size={16} />
          )}
        </button>

        {/* Bar-period selector (visible in bar + candle modes) */}
        {chartType !== "line" && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              background: "var(--bg-secondary)",
              border: "1px solid var(--border-subtle)",
              borderRadius: 6,
              padding: "2px 4px",
              gap: 2,
              fontSize: 11,
              lineHeight: 1,
              userSelect: "none",
            }}
          >
            {BAR_PERIOD_OPTIONS.map(({ value, label }) => (
              <button
                key={value}
                onClick={() => setBarPeriodSec(value)}
                style={{
                  padding: "2px 6px",
                  borderRadius: 4,
                  border: "none",
                  cursor: "pointer",
                  fontSize: 11,
                  fontFamily: "inherit",
                  background:
                    barPeriodSec === value
                      ? "var(--accent-primary)"
                      : "transparent",
                  color: "var(--text-primary)",
                  transition: "background 120ms ease-out",
                }}
                aria-pressed={barPeriodSec === value}
                title={`Aggregate ticks into ${label} bars`}
              >
                {label}
              </button>
            ))}
          </div>
        )}

        {/* Wheel mode toggle (zoom vs scroll) */}
        <button
          onClick={() => setWheelMode(wheelMode === "zoom" ? "scroll" : "zoom")}
          className="transition-interactive"
          style={iconButtonStyle(false)}
          aria-label={
            wheelMode === "zoom"
              ? "Wheel zooms — click to switch to scroll"
              : "Wheel scrolls — click to switch to zoom"
          }
          title={
            wheelMode === "zoom"
              ? "Mouse wheel zooms the time axis"
              : "Mouse wheel scrolls the time axis"
          }
        >
          {wheelMode === "zoom" ? (
            <ZoomIn size={16} />
          ) : (
            <MoveHorizontal size={16} />
          )}
        </button>

        {/* Crosshair / Pointer toggle */}
        <button
          onClick={() => setCrosshairEnabled(!crosshairEnabled)}
          className="transition-interactive"
          style={iconButtonStyle(crosshairEnabled)}
          aria-label={crosshairEnabled ? "Disable crosshair" : "Enable crosshair"}
          aria-pressed={crosshairEnabled}
          title={
            crosshairEnabled
              ? "Crosshair on — click for pointer"
              : "Pointer mode — click for crosshair"
          }
        >
          {crosshairEnabled ? (
            <Crosshair size={16} />
          ) : (
            <MousePointer2 size={16} />
          )}
        </button>

        {/* Home — reset to 30m live-edge view */}
        <button
          onClick={handleHome}
          className="transition-interactive"
          style={iconButtonStyle(false)}
          aria-label="Return to 30m live view"
          title="Home — reset to 30m live view"
        >
          <Home size={16} />
        </button>

        {/* Scroll lock toggle */}
        <button
          onClick={() => {
            const next = !scrollLocked;
            if (next) {
              isAtLiveEdgeRef.current = true;
              setIsAtLiveEdge(true);
            }
            setScrollLocked(next);
          }}
          className="transition-interactive"
          style={iconButtonStyle(scrollLocked)}
          aria-label={
            scrollLocked ? "Unlock chart scroll" : "Lock chart to live price"
          }
          aria-pressed={scrollLocked}
          title={
            scrollLocked
              ? "View locked — click to unlock"
              : "Lock view to live price"
          }
        >
          {scrollLocked ? <Lock size={16} /> : <Unlock size={16} />}
        </button>

        {/* Settings */}
        <div style={{ position: "relative" }}>
          <button
            onClick={(e) => {
              e.stopPropagation();
              setSettingsOpen((prev) => !prev);
            }}
            className="transition-interactive"
            style={iconButtonStyle(false)}
            aria-label="Chart settings"
          >
            <Settings size={16} />
          </button>

          {settingsOpen && (
            <ChartSettingsPopover onClose={() => setSettingsOpen(false)} />
          )}
        </div>
      </div>

      {/* Snap-to-price button — visible when scrolled away from live edge and not locked */}
      {!isAtLiveEdge && !scrollLocked && (
        <button
          onClick={() => {
            chartRef.current?.timeScale().scrollToRealTime();
            isAtLiveEdgeRef.current = true;
            setIsAtLiveEdge(true);
          }}
          className="transition-interactive"
          style={{
            position: "absolute",
            bottom: 40,
            right: 16,
            ...iconButtonStyle(false),
            zIndex: 10,
          }}
          aria-label="Snap to current price"
          title="Snap to current price"
        >
          <ChevronsRight size={16} />
        </button>
      )}
    </>
  );
}
