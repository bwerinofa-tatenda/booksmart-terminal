/**
 * Mount a heatmap engine behind the chart canvas and drive it off the plot frame.
 *
 * The engine owns a canvas of its own, inserted as `#chartwrap`'s first child so
 * sibling order paints it under `#cv`, which never fills a background. Every
 * animation frame the hook asks the chart for the numbers its own draw pass
 * used, turns the visible bars into time-contiguous runs, and draws one window
 * per run: the chart's x is bar-index based, so a single linear window would
 * drift by the width of every closed session.
 *
 * The live drain and the history fetch are step 1.6.
 */

import { useEffect } from 'react';
import type { RefObject } from 'react';

import type { ChartController } from '../../chart/ChartController';
import { HeatmapEngine } from '../engine/HeatmapEngine';
import { heatRegions } from './heatRegions';
import type { HeatRegion } from './heatRegions';

export interface ChartHeatmapOptions {
  controller: ChartController | null;
  wrapRef: RefObject<HTMLDivElement | null>;
  chartCanvasRef: RefObject<HTMLCanvasElement | null>;
  /** Seconds per bar, which is what tells a run from a gap. */
  tfSec: number;
  tickSize: number | null;
  enabled: boolean;
}

export function useChartHeatmap(options: ChartHeatmapOptions): void {
  const { controller, wrapRef, chartCanvasRef, tfSec, tickSize, enabled } = options;

  useEffect(() => {
    const wrap = wrapRef.current;
    const chartCanvas = chartCanvasRef.current;
    if (!enabled || controller === null || wrap === null || chartCanvas === null) {
      return;
    }
    if (tickSize === null) {
      return;
    }

    const engine = new HeatmapEngine();
    const style = engine.canvas.style;
    style.position = 'absolute';
    style.left = '0px';
    style.pointerEvents = 'none';
    style.display = 'block';
    wrap.insertBefore(engine.canvas, chartCanvas);

    let cancelled = false;
    let frame = 0;
    let sizeKey = '';
    let regionKey = '';
    let regions: HeatRegion[] = [];

    const tick = (): void => {
      try {
        const plot = controller.getPlotFrame();
        if (plot === null) {
          return;
        }
        const size = `${plot.padT}|${plot.plotW}|${plot.plotH}`;
        if (size !== sizeKey) {
          sizeKey = size;
          style.top = `${plot.padT}px`;
          style.width = `${plot.plotW}px`;
          style.height = `${plot.plotH}px`;
        }
        const key = `${plot.opens[0]}|${plot.opens.length}|${plot.slots}|${plot.plotW}`;
        if (key !== regionKey) {
          regionKey = key;
          regions = heatRegions(plot, tfSec);
        }
        engine.setPriceWindow({ loPrice: plot.lo, hiPrice: plot.hi, tickSize });
        engine.draw(regions);
      } finally {
        if (!cancelled) {
          frame = requestAnimationFrame(tick);
        }
      }
    };
    frame = requestAnimationFrame(tick);

    return () => {
      cancelled = true;
      cancelAnimationFrame(frame);
      engine.canvas.remove();
      engine.dispose();
    };
  }, [controller, wrapRef, chartCanvasRef, tfSec, tickSize, enabled]);
}
