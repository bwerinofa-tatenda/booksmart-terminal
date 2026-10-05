/**
 * ChartPage (§5 P4a) — the chart section: toolbar + the single-canvas chart. Owns
 * the DOM refs, creates the `ChartController` (StrictMode-safe), and wires the
 * live feed + history paging + declarative settings into it. It renders the
 * `#chartwrap` exactly as the mockup (`#cv` canvas, `#lvl-gutter`, `#histpill`,
 * `#jumplive`) — no React state touches the hot render path.
 */

import { useEffect, useMemo, useRef } from 'react';
import { useSearchParams } from 'react-router';
import { useDataSource } from '../../app/dataSourceContext';
import { useProduct, useProductFacts } from '../../products/productContext';
import { useMarketState } from '../../shell/useMarketState';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import { HEATMAP_DEFAULTS, useHeatmapSettingsStore } from '../../store/heatmapSettings';
import { useChartHeatmap } from '../heatmap/chart/useChartHeatmap';
import { TF_SECONDS } from './aggregate';
import { ChartControlBar } from './ChartControlBar';
import { ChartToolbar } from './ChartToolbar';
import { MarkerInfoCard } from './MarkerInfoCard';
import { useChartController } from './useChartController';
import { useChartData } from './useChartData';
import { useChartHistory } from './useChartHistory';
import { useChartLocate } from './useChartLocate';
import { useDrawings } from './useDrawings';
import { useMarkerInfo } from './useMarkerInfo';
import { useOverlayData } from './useOverlayData';
import './chart.css';

export function ChartPage() {
  const { active } = useProduct();
  const facts = useProductFacts(active);
  const chart = useChartSettingsStore((s) => s.byProduct[active] ?? CHART_DEFAULTS);
  const heat = useHeatmapSettingsStore((s) => s.byProduct[active] ?? HEATMAP_DEFAULTS);
  const decimals = facts?.price_decimals ?? 2;
  // MARKET CLOSED watermark (round-4 FIX 6) — the SAME closed signal as the status
  // dot / killzone chip, fed into the engine via a setter (coarse ~30s cadence).
  const { open: marketOpen } = useMarketState();

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const wrapRef = useRef<HTMLDivElement>(null);
  const gutterRef = useRef<HTMLDivElement>(null);
  const jumpLiveRef = useRef<HTMLButtonElement>(null);
  const histPillRef = useRef<HTMLDivElement>(null);
  const markerCardRef = useRef<HTMLDivElement>(null);

  const controller = useChartController({ canvasRef, wrapRef, gutterRef });

  // Tape Locate: `?t=<epochSeconds>` scrolls + flashes the chart (§5 P6).
  const [searchParams] = useSearchParams();
  const tRaw = searchParams.get('t');
  // `?t=` (empty value) → `Number('') === 0` is finite; guard the empty string so an
  // absent/blank cursor stays null instead of paging back toward epoch 0.
  const tEpoch = tRaw !== null && tRaw !== '' && Number.isFinite(Number(tRaw)) ? Number(tRaw) : null;

  useChartData(controller, active, facts);
  useChartHistory(controller, active, chart.timeframe, facts?.contract ?? null);
  useChartLocate(controller, active, tEpoch);
  useOverlayData(controller, active, facts);
  // Registered LAST so hand-drawn marks paint above the live overlays.
  useDrawings(controller, active);
  useMarkerInfo(controller, markerCardRef, decimals);
  const ds = useDataSource();
  // Binds the product the heatmap's own fetch does not carry, and is memoised
  // because the hook keys its effect on the client's identity.
  const heatClient = useMemo(
    () => ({
      request: <T,>(action: string, params?: Record<string, unknown>) =>
        ds.request<T>(active, action, params),
    }),
    [ds, active],
  );
  // Its own canvas under `#cv`, so nothing here reaches the controller. The
  // chart setting is the gate; `?heat=1` keeps subscribing the live column for
  // the dev route, and no longer mounts anything here.
  const heatLive = useChartHeatmap({
    controller,
    wrapRef,
    chartCanvasRef: canvasRef,
    product: active,
    // The contract, not the root symbol: the store filters on exact equality.
    instrument: facts?.contract ?? null,
    tfSec: TF_SECONDS[chart.timeframe],
    tickSize: facts?.tick_size ?? null,
    client: heatClient,
    enabled: chart.heatmap,
    settings: heat,
  });

  // Declarative settings → controller (never on the hot path).
  useEffect(() => {
    controller?.setChartType(chart.type);
  }, [controller, chart.type]);
  useEffect(() => {
    controller?.setCursorMode(chart.cursor);
  }, [controller, chart.cursor]);
  useEffect(() => {
    controller?.setWheelMode(chart.wheel);
  }, [controller, chart.wheel]);
  useEffect(() => {
    controller?.setMarkerInfo(chart.markerInfo);
  }, [controller, chart.markerInfo]);
  useEffect(() => {
    controller?.setChartShift(chart.shift);
  }, [controller, chart.shift]);
  useEffect(() => {
    // Watermark ONLY when explicitly closed — null (no killzone frame seen for this
    // product yet) is neutral, so a product switch never flashes MARKET CLOSED.
    controller?.setMarketClosed(marketOpen === false);
  }, [controller, marketOpen]);
  useEffect(() => {
    // D500: gated on the heatmap PAINTING, not on the setting. With the map off,
    // or on a device whose WebGL2 context cannot hold the book, hiding the price
    // blanks the pane and leaves nothing behind it.
    controller?.setPriceHidden(heatLive && heat.hideCandles);
  }, [controller, heatLive, heat.hideCandles]);
  useEffect(() => {
    // D628: gated on the heatmap PAINTING, as above. A map that is on and cannot
    // draw keeps the session veil, which is then the only shading there is.
    controller?.setHeatmapShown(heatLive);
  }, [controller, heatLive]);

  // Return-to-live chip + boundary pill (engine mutates them imperatively).
  useEffect(() => {
    if (!controller) return;
    controller.attachAffordances({
      jumpLiveEl: jumpLiveRef.current,
      histPillEl: histPillRef.current,
      onJumpLive: () => controller.jumpToLive(),
    });
  }, [controller]);

  return (
    <section className="page chart-page">
      <ChartToolbar controller={controller} product={active} decimals={decimals} />
      <div id="chartwrap" ref={wrapRef}>
        <canvas id="cv" ref={canvasRef} />
        <div id="lvl-gutter" ref={gutterRef} />
        <div id="histpill" ref={histPillRef} aria-live="polite">
          loading older data…
        </div>
        <ChartControlBar controller={controller} liveRef={jumpLiveRef} />
        <MarkerInfoCard hostRef={markerCardRef} />
      </div>
    </section>
  );
}
