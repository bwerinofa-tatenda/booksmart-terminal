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

import { useEffect, useRef, useState } from 'react';
import type { RefObject } from 'react';

import type { ProductId } from '../../../products/registry';
import type { ProductHeatmapSettings } from '../../../store/heatmapSettings';
import type { ChartController } from '../../chart/ChartController';
import type { PlotFrame } from '../../chart/engine/types';
import { columnBudget, MIN_COLUMNS } from '../columnBudget';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine } from '../engine/HeatmapEngine';
import type { HeatSample } from '../engine/HeatmapEngine';
import { styleOf } from '../engine/palettes';
import { RING_CAPACITY } from '../engine/ring';
import { fetchHeatmapHistory } from '../fetchHeatmapHistory';
import type { HeatmapClient } from '../fetchHeatmapHistory';
import { heatMailboxes } from '../heatMailboxes';
import { joinColumns } from '../joinColumns';
import { needsRefetch } from './fetchPolicy';
import type { Coverage } from './fetchPolicy';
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
  /** Read per frame through a ref, so changing one never remounts the engine. */
  settings: ProductHeatmapSettings;
}

/** One request per gesture: long enough to swallow a drag, short enough to feel keyed to it. */
export const FETCH_DEBOUNCE_MS = 250;

/** A failing endpoint fails for seconds, and the frame clock would retry sixty times each one. */
export const FETCH_ERROR_BACKOFF_MS = 5_000;

interface FetchJob {
  req: { fromMs: number; toMs: number };
  plotW: number;
  /** Resolved once, where the policy reads it, so the recorded budget is the one sent. */
  maxColumns: number;
}

/** `2445.3  bid 300 (2445.0-2445.9)`, the band shown only when a bin spans one. */
function readout(sample: HeatSample, tickSize: number): string {
  const dp = String(tickSize).split('.')[1]?.length ?? 0;
  const at = (price: number): string => price.toFixed(dp);
  const side = sample.ask > sample.bid ? `ask ${sample.ask}` : `bid ${sample.bid}`;
  const band =
    sample.binHi > sample.binLo ? ` (${at(sample.binLo)}-${at(sample.binHi)})` : '';
  return `${at(sample.price)}  ${side}${band}`;
}

/**
 * Returns whether the map is actually painting: mounted, and on a device whose
 * WebGL2 context could hold the book. A caller hiding something behind the map
 * has to gate on this rather than on the setting, which says only that it was
 * asked for.
 */
export function useChartHeatmap(options: ChartHeatmapOptions): boolean {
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
    settings,
  } = options;

  const settingsRef = useRef(settings);
  useEffect(() => {
    settingsRef.current = settings;
  }, [settings]);

  const [live, setLive] = useState(false);

  useEffect(() => {
    const wrap = wrapRef.current;
    const chartCanvas = chartCanvasRef.current;
    // Set down on both early returns and up after the engine answers, rather than
    // in the cleanup: the cleanup runs BEFORE the next effect body, so a reset
    // there is either redundant or a second render nobody reads.
    if (!enabled || controller === null || wrap === null || chartCanvas === null) {
      setLive(false);
      return;
    }
    if (tickSize === null || instrument === null || client === null) {
      setLive(false);
      return;
    }
    // Bound here rather than used through the closure: the fetch helpers are
    // hoisted declarations, so they do not see the guard's narrowing.
    const source = client;
    const symbol = instrument;

    const engine = new HeatmapEngine();
    setLive(engine.hasContext);
    const style = engine.canvas.style;
    style.position = 'absolute';
    style.left = '0px';
    style.pointerEvents = 'none';
    style.display = 'block';
    wrap.insertBefore(engine.canvas, chartCanvas);

    const info = document.createElement('div');
    info.id = 'heatinfo';
    info.hidden = true;
    wrap.appendChild(info);

    let cancelled = false;
    let frame = 0;
    let sizeKey = '';
    let regionKey = '';
    let regions: HeatRegion[] = [];
    /** The frame the pointer reads against, since a hover is not on the clock. */
    let lastPlot: PlotFrame | null = null;

    let cov: Coverage | null = null;
    let inFlight = false;
    let pending: FetchJob | null = null;
    let debounce: ReturnType<typeof setTimeout> | null = null;
    let cooldownUntil = 0;
    let lastFrameAt: number | null = null;
    let warnedTickSize = false;
    let warnedRepeat = false;
    /** The last request that completed, recorded on success only. */
    let lastRequest: FetchJob['req'] & { maxColumns: number } | null = null;
    /**
     * Live columns drained by a frame while a request was in flight.
     *
     * The reply clears the engine, so anything the frame clock took out of the
     * mailbox meanwhile is gone unless it is held here and joined back.
     */
    let fetchTail: HeatmapHistoryColumn[] = [];

    /**
     * Re-read coverage off the ring, which is the only thing that knows what it
     * still holds. A request's own left edge stops being true the moment live
     * columns push the oldest one out, and nothing else notices.
     */
    function syncCoverage(): void {
      if (cov === null) {
        return;
      }
      const newestTs = engine.tsAt(engine.columnCount - 1);
      if (!Number.isFinite(newestTs)) {
        return;
      }
      cov.toMs = Math.max(cov.toMs, newestTs);
      cov.fromMs = Math.max(cov.fromMs, newestTs - (RING_CAPACITY - 1) * engine.columnPeriodMs);
    }

    async function fetchOnce(job: FetchJob): Promise<void> {
      inFlight = true;
      try {
        const reply = await fetchHeatmapHistory(source, {
          instrument: symbol,
          fromMs: job.req.fromMs,
          toMs: job.req.toMs,
          maxColumns: job.maxColumns,
        });
        if (cancelled) {
          return;
        }
        // Before the clear, not after it: rows are in product ticks, so a reply
        // in other units draws the band off the texture and the pane goes
        // blank. The cooldown is what stops the refusal becoming a retry storm.
        if (reply.tick_size !== tickSize) {
          cooldownUntil = Date.now() + FETCH_ERROR_BACKOFF_MS;
          if (!warnedTickSize) {
            warnedTickSize = true;
            console.warn('[heat] history tick size differs from the product facts', {
              instrument,
              reply: reply.tick_size,
              facts: tickSize,
            });
          }
          return;
        }
        // A page landing behind what the ring already holds reaches
        // `ring.write`'s backwards branch, which wipes every slot.
        engine.clear();
        engine.setColumnPeriod(reply.tier_seconds * 1000);
        const newestTs = reply.columns.at(-1)?.ts ?? job.req.fromMs;
        const live = [...fetchTail, ...heatMailboxes.drain(product)].filter(
          (c) => c.ts <= job.req.toMs,
        );
        fetchTail = [];
        engine.ingest(joinColumns(reply.columns, live, newestTs));
        cov = {
          fromMs: job.req.fromMs,
          // The window ASKED FOR, not the newest column that came back. `to_ms`
          // is the developing bar's close, so the store is always behind it,
          // and a coverage that stops at the reply never satisfies the request
          // that produced it however many times it is repeated.
          toMs: job.req.toMs,
          periodMs: reply.tier_seconds * 1000,
          spanMs: job.req.toMs - job.req.fromMs,
          maxColumns: job.maxColumns,
        };
        lastRequest = { ...job.req, maxColumns: job.maxColumns };
        syncCoverage();
      } catch (error) {
        if (cancelled) {
          return;
        }
        // The cooldown is what bounds the log too: one failure per window.
        cooldownUntil = Date.now() + FETCH_ERROR_BACKOFF_MS;
        console.warn('[heat] history fetch failed', { instrument, error });
      } finally {
        inFlight = false;
        if (!cancelled && pending !== null && pending.req !== job.req) {
          scheduleFetch(pending.req, pending.plotW);
        }
      }
    }

    function onDebounce(): void {
      debounce = null;
      // A reply in flight owns the next request: its `finally` picks `pending`
      // up, so firing here would put two windows on the wire at once.
      if (pending === null || inFlight || cancelled) {
        return;
      }
      void fetchOnce(pending);
    }

    function scheduleFetch(req: { fromMs: number; toMs: number } | null, plotW: number): void {
      if (req === null || Date.now() < cooldownUntil) {
        return;
      }
      const maxColumns = columnBudget(plotW, window.devicePixelRatio) ?? MIN_COLUMNS;
      if (!needsRefetch(cov, { ...req, maxColumns })) {
        return;
      }
      // The backstop. `needsRefetch` is the only thing between the frame clock
      // and the wire, so any predicate that survives its own satisfying reply
      // is a request four times a second. It survives legitimately whenever the
      // ring cannot hold what was asked for, which the pager reaches on any
      // span past 171 hours, and re-asking cannot help. The warning is the only
      // reporter that the coverage model and the server disagree.
      if (
        cov !== null &&
        lastRequest !== null &&
        lastRequest.fromMs === req.fromMs &&
        lastRequest.toMs === req.toMs &&
        lastRequest.maxColumns === maxColumns
      ) {
        if (!warnedRepeat) {
          warnedRepeat = true;
          console.warn('[heat] coverage still short of the window it just fetched', {
            instrument,
            ...req,
            maxColumns,
          });
        }
        return;
      }
      // A frame that asks for the window already queued must not restart the
      // timer. rAF runs inside the debounce, so an unchanged view would push the
      // deadline forward on every frame and the request would never go out.
      if (
        debounce !== null &&
        pending !== null &&
        pending.req.fromMs === req.fromMs &&
        pending.req.toMs === req.toMs &&
        pending.plotW === plotW
      ) {
        return;
      }
      pending = { req, plotW, maxColumns };
      if (debounce !== null) {
        clearTimeout(debounce);
      }
      debounce = setTimeout(onDebounce, FETCH_DEBOUNCE_MS);
    }

    const tick = (): void => {
      try {
        const now = Date.now();
        // rAF stops in a hidden tab, the mailbox drops what it cannot hold, and
        // the ring comes back with a hole no coverage arithmetic would notice.
        // One period, not two: any gap longer than a single period can straddle
        // two bucket boundaries, which loses a whole bucket while the coverage
        // arithmetic still reads intact.
        if (lastFrameAt !== null && now - lastFrameAt > engine.columnPeriodMs) {
          cov = null;
        }
        lastFrameAt = now;

        const plot = controller.getPlotFrame();
        if (plot === null) {
          return;
        }
        lastPlot = plot;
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
        const win = unionWindow(regions);
        // Drained against the window this frame is about to draw, which is why
        // it runs here and not above `getPlotFrame`. The ring holds that
        // window, so a column newer than its right edge belongs to a view
        // nobody is looking at: ingesting it drags the ring forward, coverage
        // follows, and past a ring's width `ring.write` wipes the pane.
        // One-sided, because an older column is already dropped by the
        // engine's backwards guard and can evict nothing.
        const live =
          win === null ? [] : heatMailboxes.drain(product).filter((c) => c.ts <= win.toMs);
        if (live.length > 0) {
          if (inFlight) {
            fetchTail.push(...live);
          }
          engine.ingest(live);
          syncCoverage();
        }
        scheduleFetch(win, plot.plotW);
        engine.setPriceWindow({ loPrice: plot.lo, hiPrice: plot.hi, tickSize });
        // Ahead of the draw that uploads it: the uniforms are set inside `draw`,
        // so a style handed over after it paints one frame late.
        engine.setStyle(styleOf(settingsRef.current));
        engine.draw(regions);
      } finally {
        if (!cancelled) {
          frame = requestAnimationFrame(tick);
        }
      }
    };
    frame = requestAnimationFrame(tick);

    const hideInfo = (): void => {
      info.hidden = true;
    };

    const onPointerMove = (ev: PointerEvent): void => {
      if (!settingsRef.current.hoverInfo || lastPlot === null) {
        hideInfo();
        return;
      }
      const rect = engine.canvas.getBoundingClientRect();
      const x = ev.clientX - rect.left;
      const y = ev.clientY - rect.top;
      // The chart's x is bar-index based, so time is linear only inside a run.
      const region = regions.find((r) => x >= r.x0 && x < r.x1);
      if (region === undefined) {
        hideInfo();
        return;
      }
      const span = (x - region.x0) / (region.x1 - region.x0);
      const price = lastPlot.hi - (y / lastPlot.plotH) * (lastPlot.hi - lastPlot.lo);
      const sample = engine.sampleAt(
        region.fromMs + span * (region.toMs - region.fromMs),
        price,
        region.holdFromMs,
      );
      if (sample === null) {
        hideInfo();
        return;
      }
      info.textContent = readout(sample, tickSize);
      info.style.left = `${x + 12}px`;
      info.style.top = `${y + lastPlot.padT + 12}px`;
      info.hidden = false;
    };

    wrap.addEventListener('pointermove', onPointerMove);
    wrap.addEventListener('pointerleave', hideInfo);

    return () => {
      cancelled = true;
      cancelAnimationFrame(frame);
      if (debounce !== null) {
        clearTimeout(debounce);
      }
      wrap.removeEventListener('pointermove', onPointerMove);
      wrap.removeEventListener('pointerleave', hideInfo);
      info.remove();
      engine.canvas.remove();
      engine.dispose();
    };
    // `settings` is deliberately absent: it is read through a ref, so a palette
    // change repaints the next frame instead of remounting and refetching.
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

  return live;
}
