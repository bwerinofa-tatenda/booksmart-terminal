/**
 * Chart toolbar (§5 P4a-3) — the mockup `#chartbar`: timeframe set 1M/5M/15M/1H/4H/1D
 * (1M prepended + 1D appended — the mockup lacks both, the plan governs), CANDLES/LINE, cursor mode
 * crosshair/pointer, drawing tools, the scroll wheel mode (moved here from the
 * OVERLAYS popover 2026-08-22; its CHART TEXT seg went to the settings popover),
 * the OHLC readout, and the OVERLAYS popover (P4b's overlay toggles). Segment
 * writes go to the SAME per-product `chartSettings` slice the Settings page writes.
 *
 * The OHLC readout is updated IMPERATIVELY by the engine (per-draw DOM writes via
 * `setOhlcSink`) — zero React re-renders on the hot path (the perf gate).
 */

import { useEffect, useRef, useState } from 'react';
import { ArrowLeftToLine, ChevronDown, Crosshair, Flame, Info, MousePointer2, MoveHorizontal, SlidersHorizontal, ZoomIn } from 'lucide-react';
import { Seg, type SegOption } from '../../components/Seg';
import { Popover } from '../../components/Popover';
import { CHART_DEFAULTS, useChartSettingsStore, type ChartTf, type ChartType, type CursorMode, type WheelMode } from '../../store/chartSettings';
import type { ProductId } from '../../products/registry';
import type { MinuteBar } from './engine/types';
import type { ChartController } from './ChartController';
import { ChartDrawTools } from './ChartDrawTools';
import { HeatmapPopover } from '../heatmap/HeatmapPopover';
import { OverlayPopover } from './OverlayPopover';
import './chart.css';

const TF_OPTIONS: readonly SegOption<ChartTf>[] = [
  { value: '1M', label: '1M' },
  { value: '5M', label: '5M' },
  { value: '15M', label: '15M' },
  { value: '30M', label: '30M' },
  { value: '1H', label: '1H' },
  { value: '4H', label: '4H' },
  { value: '1D', label: '1D' },
];
const TYPE_OPTIONS: readonly SegOption<ChartType>[] = [
  { value: 'candles', label: 'CANDLES' },
  { value: 'line', label: 'LINE' },
];
const CURSOR_OPTIONS: readonly SegOption<CursorMode>[] = [
  { value: 'cross', label: <Crosshair size={12} strokeWidth={1.6} />, title: 'Crosshair' },
  { value: 'pointer', label: <MousePointer2 size={12} strokeWidth={1.6} />, title: 'Pointer' },
];
const WHEEL_OPTIONS: readonly SegOption<WheelMode>[] = [
  { value: 'zoom', label: <ZoomIn size={12} strokeWidth={1.6} />, title: 'Scroll wheel zooms' },
  { value: 'pan', label: <MoveHorizontal size={12} strokeWidth={1.6} />, title: 'Scroll wheel pans time' },
];
export interface ChartToolbarProps {
  controller: ChartController | null;
  product: ProductId;
  decimals: number;
}

export function ChartToolbar({ controller, product, decimals }: ChartToolbarProps) {
  const chart = useChartSettingsStore((s) => s.byProduct[product] ?? CHART_DEFAULTS);
  const setChart = useChartSettingsStore((s) => s.set);

  const ovBtnRef = useRef<HTMLButtonElement>(null);
  const [ovOpen, setOvOpen] = useState(false);
  const heatBtnRef = useRef<HTMLButtonElement>(null);
  const [heatOpen, setHeatOpen] = useState(false);

  // OHLC `<b>` cells — updated imperatively by the engine (no React state).
  const oRef = useRef<HTMLElement>(null);
  const hRef = useRef<HTMLElement>(null);
  const lRef = useRef<HTMLElement>(null);
  const cRef = useRef<HTMLElement>(null);
  const vRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (!controller) return;
    controller.setOhlcSink((bar: MinuteBar | null) => {
      writeOhlc({ oRef, hRef, lRef, cRef, vRef }, bar, decimals);
    });
    return () => {
      controller.setOhlcSink(null);
    };
  }, [controller, decimals]);

  return (
    <div id="chartbar">
      <Seg
        className="tf"
        ariaLabel="Bar period"
        options={TF_OPTIONS}
        value={chart.timeframe}
        onChange={(v) => setChart(product, { timeframe: v })}
      />
      <Seg
        className="tf"
        ariaLabel="Chart type"
        options={TYPE_OPTIONS}
        value={chart.type}
        onChange={(v) => setChart(product, { type: v })}
      />
      {/* A layer, so it groups with the chart type and not with the pointer
          controls; a pressed button rather than a Seg, like marker info. */}
      <div className="seg tf" role="group" aria-label="Heatmap">
        <button
          type="button"
          aria-pressed={chart.heatmap}
          title="Liquidity heatmap behind the candles"
          onClick={() => {
            setChart(product, { heatmap: !chart.heatmap });
          }}
        >
          <Flame size={12} strokeWidth={1.6} />
        </button>
        <button
          ref={heatBtnRef}
          type="button"
          aria-haspopup="dialog"
          aria-expanded={heatOpen}
          title="Heatmap settings"
          onClick={() => setHeatOpen((o) => !o)}
        >
          <ChevronDown size={10} strokeWidth={1.6} />
        </button>
      </div>
      <Popover
        open={heatOpen}
        onClose={() => setHeatOpen(false)}
        anchorRef={heatBtnRef}
        align="start"
      >
        <HeatmapPopover product={product} />
      </Popover>
      <Seg
        className="tf"
        ariaLabel="Cursor"
        options={CURSOR_OPTIONS}
        value={chart.cursor}
        onChange={(v) => setChart(product, { cursor: v })}
      />
      {/* A boolean, so a pressed icon button rather than a two-option Seg (MH5). It
          sits with the cursor control because it is pointer behaviour, not a tool. */}
      <div className="seg tf" role="group" aria-label="Marker info">
        <button
          type="button"
          aria-pressed={chart.markerInfo}
          title="Marker info on hover"
          onClick={() => {
            setChart(product, { markerInfo: !chart.markerInfo });
          }}
        >
          <Info size={12} strokeWidth={1.6} />
        </button>
      </div>
      <ChartDrawTools product={product} />
      <Seg
        className="tf"
        ariaLabel="Scroll wheel mode"
        options={WHEEL_OPTIONS}
        value={chart.wheel}
        onChange={(v) => setChart(product, { wheel: v })}
      />
      <div className="seg tf" role="group" aria-label="Chart shift">
        <button
          type="button"
          aria-pressed={chart.shift}
          title="Shift end of chart from right border"
          onClick={() => {
            setChart(product, { shift: !chart.shift });
          }}
        >
          <ArrowLeftToLine size={12} strokeWidth={1.6} />
        </button>
      </div>
      {/* The zoom pair moved to the bottom control bar (U1, `ChartControlBar.tsx`). */}
      <div id="ohlc" className="mono">
        <span>
          O <b ref={oRef}>—</b>
        </span>
        <span>
          H <b ref={hRef}>—</b>
        </span>
        <span>
          L <b ref={lRef}>—</b>
        </span>
        <span>
          C <b ref={cRef}>—</b>
        </span>
        <span>
          VOL <b ref={vRef}>—</b>
        </span>
      </div>
      <div style={{ flex: 1 }} />
      <button
        ref={ovBtnRef}
        type="button"
        className="chip"
        aria-haspopup="dialog"
        aria-expanded={ovOpen}
        onClick={() => setOvOpen((o) => !o)}
      >
        <SlidersHorizontal size={12} strokeWidth={1.6} /> OVERLAYS
      </button>
      <Popover open={ovOpen} onClose={() => setOvOpen(false)} anchorRef={ovBtnRef} align="end">
        <OverlayPopover product={product} />
      </Popover>
    </div>
  );
}

/* -- imperative OHLC write (zero React re-render) -------------------------- */

interface OhlcRefs {
  oRef: React.RefObject<HTMLElement | null>;
  hRef: React.RefObject<HTMLElement | null>;
  lRef: React.RefObject<HTMLElement | null>;
  cRef: React.RefObject<HTMLElement | null>;
  vRef: React.RefObject<HTMLElement | null>;
}

function writeOhlc(refs: OhlcRefs, bar: MinuteBar | null, decimals: number): void {
  const { oRef, hRef, lRef, cRef, vRef } = refs;
  if (!bar) {
    for (const r of [oRef, hRef, lRef, cRef, vRef]) if (r.current) r.current.textContent = '—';
    return;
  }
  const up = bar.close >= bar.open;
  const color = getComputedStyle(document.documentElement)
    .getPropertyValue(up ? '--bull' : '--bear')
    .trim();
  const set = (r: React.RefObject<HTMLElement | null>, text: string, colored: boolean) => {
    if (!r.current) return;
    r.current.textContent = text;
    if (colored) r.current.style.color = color;
  };
  set(oRef, bar.open.toFixed(decimals), true);
  set(hRef, bar.high.toFixed(decimals), true);
  set(lRef, bar.low.toFixed(decimals), true);
  set(cRef, bar.close.toFixed(decimals), true);
  set(vRef, String(Math.round(bar.volume)), false);
}
