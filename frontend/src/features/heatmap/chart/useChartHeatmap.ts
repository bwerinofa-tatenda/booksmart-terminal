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
 * History is asked for over the union of those runs, and the live mailbox is
 * drained onto the same grid every frame, so the newest bucket is a running
 * snapshot of the book.
 */

import { useEffect } from 'react';
import type { RefObject } from 'react';

import type { ProductId } from '../../../products/registry';
import type { ChartController } from '../../chart/ChartController';
import { MIN_COLUMNS } from '../columnBudget';
import { HeatmapEngine } from '../engine/HeatmapEngine';
import { fetchHeatmapHistory } from '../fetchHeatmapHistory';
import type { HeatmapClient } from '../fetchHeatmapHistory';
import { heatRegions, unionWindow } from './heatRegions';
import type { HeatRegion } from './heatRegions';

export interface ChartHeatmapOptions {
  controller: ChartController | null;
  wrapRef: RefObject<HTMLDivElement | null>;
  chartCanvasRef: RefObject<HTMLCanvasElement | null>;
  product: ProductId;
  /**
   * The contract the history store is keyed by, `GCZ6` and not `GC`.
   *
   * The server resolves the product from this by PREFIX and then filters the
   * store by exact equality, so a root symbol comes back as an empty reply
   * rather than as an error.
   */
  instrument: string | null;
  /** Seconds per bar, which is what tells a run from a gap. */
  tfSec: number;
  tickSize: number | null;
  client: HeatmapClient | null;
  enabled: boolean;
}

/** One request per gesture: long enough to swallow a drag, short enough to feel keyed to it. */
export const FETCH_DEBOUNCE_MS = 250;

/** A failing endpoint fails for seconds, and the frame clock would retry sixty times each one. */
export const FETCH_ERROR_BACKOFF_MS = 5_000;

interface FetchJob {
  req: { fromMs: number; toMs: number };
  plotW: number;
}

export function useChartHeatmap(options: ChartHeatmapOptions): void {
  const {
    controller,
    wrapRef,
    chartCanvasRef,
    product,
    instrument,
    tfSec,
    tickSize,
    client,
    enabled,
  } = options;

  useEffect(() => {
    const wrap = wrapRef.current;
    const chartCanvas = chartCanvasRef.current;
    if (!enabled || controller === null || wrap === null || chartCanvas === null) {
      return;
    }
    if (tickSize === null || instrument === null || client === null) {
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

    // Staged naive: no debounce, no coverage, no live drain, no backoff. Step
    // 1.6 turns each of those on, and every arm fails on a value until it does.
    async function fetchOnce(job: FetchJob): Promise<void> {
      try {
        const reply = await fetchHeatmapHistory(client, {
          instrument,
          fromMs: job.req.fromMs,
          toMs: job.req.toMs,
          maxColumns: MIN_COLUMNS,
        });
        engine.ingest(reply.columns);
      } catch {
        return;
      }
    }

    function scheduleFetch(req: { fromMs: number; toMs: number } | null, plotW: number): void {
      if (req === null) {
        return;
      }
      void fetchOnce({ req, plotW });
    }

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
        scheduleFetch(unionWindow(regions), plot.plotW);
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
  }, [
    controller,
    wrapRef,
    chartCanvasRef,
    product,
    instrument,
    tfSec,
    tickSize,
    client,
    enabled,
  ]);
}
