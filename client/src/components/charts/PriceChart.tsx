/**
 * Legacy `PriceChart` re-export shim.
 *
 * The 2310-line `PriceChart` monolith was decomposed into `ChartShell` + hooks
 * in Phase 5a and the chart toolbar/settings were re-homed into
 * `features/chart/` in Phase 5b. The monolith component body, its
 * `ChartSettingsPopover`, toolbar, legend strip, and the heatmap/key-level/
 * calendar/holiday overlays it mounted are all removed in the rebuild.
 *
 * This file survives only as a re-export shim: the one KEPT overlay
 * (`LargeTradeMarkers`, migrated to a v5 primitive in Phase 6) still imports
 * `{ useChartContext, CanvasTooltipManager }` from `../PriceChart`. Both now
 * live in `@/features/chart/chartContext`; re-exporting them here keeps that
 * import binding to the exact same context object + tooltip singleton that
 * `ChartShell` provides, without touching `LargeTradeMarkers`.
 */
export {
  useChartContext,
  CanvasTooltipManager,
} from "@/features/chart/chartContext.ts";
