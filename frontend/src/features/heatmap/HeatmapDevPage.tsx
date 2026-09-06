/**
 * The dev-only heatmap mount (D19, step 3.5).
 *
 * A route rather than a section, deliberately: F12 asks which surface finally
 * hosts the heatmap and Phase 3 does not answer it, so nothing here touches
 * `sections.ts` and no rail entry appears.
 *
 * The engine creates its own canvas, so this page adopts that element rather
 * than handing one over. `heatmapLayout.contract` pins that direction, and the
 * reason is that the chart's canvas is reachable by `querySelector` and would
 * otherwise be taken silently.
 *
 * The drain runs on the frame clock and not on arrival. Columns land twenty
 * times a second and `heatMailboxes` exists to keep that cadence out of React;
 * a state update per column would re-render the shell at the column rate, which
 * is the coupling the mailbox was built to break.
 */

import { useEffect, useRef } from 'react';
import { useLocation } from 'react-router';

import { useProduct } from '../../products/productContext';
import { liveHeatRequested } from '../../services/ws/topics';
import { HeatmapEngine, type DrawRegion, type HeatmapSample } from './engine/HeatmapEngine';
import type { HeatmapStyle } from './engine/palettes';
import type { PriceWindow } from './engine/priceWindow';
import type { TimeWindowView } from './engine/timeWindow';
import { heatMailboxes } from './heatMailboxes';

declare global {
  interface Window {
    /** DEV-only, and the heatmap gate's only way in: the headless gates run the
     *  dev server under `VITE_USE_MOCK`, whose data source wires no heat
     *  callback, so the gate injects columns rather than receiving them. */
    __heatProbe?: {
      /** BKH2 frames, applied one at a time because the mailbox holds four. */
      feed: (frames: ArrayBuffer[]) => void;
      sample: (y: number) => HeatmapSample | null;
      /** One row of a per-region draw. Regions are in CSS pixels of the canvas.
       *  It samples rather than only drawing because this page's own frame
       *  clock redraws without regions before any separate read could run. */
      sampleRegions: (y: number, regions: readonly DrawRegion[]) => HeatmapSample | null;
      /** The window the shader renders. `null` restores the page's own default. */
      setWindow: (window: { fromMs: number; toMs: number } | null) => void;
      /** The price span the pane covers, `null` for the whole texture. */
      setPriceWindow: (window: PriceWindow | null) => void;
      /** The four integers `draw()` uploads, so the gate can derive a window
       *  from what the ring actually holds rather than from the fixture. */
      view: () => TimeWindowView;
      /** Empty the ring, which is what the fetch loop does before every reply.
       *  The gate uses it to ask what a drawn canvas holds afterwards. */
      clear: () => void;
      /** Paint with a style, so the gate can move the curve controls. */
      setStyle: (style: HeatmapStyle) => void;
      /** Flip the ring denominator, so the gate can draw the fallback. */
      setRingRefEnabled: (on: boolean) => void;
      /** Build and dispose `count` engines, which is what a remount cycle does.
       *  The gate uses it to ask whether this page's own context survived. */
      churn: (count: number) => void;
    };
  }
}

export function HeatmapDevPage() {
  const { active } = useProduct();
  // Read here rather than from `window`: under MemoryRouter there is no
  // location on `window` to read, and the app's own opt-in is route state.
  const subscribed = liveHeatRequested(useLocation().search);
  const hostRef = useRef<HTMLDivElement>(null);
  const readoutRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const host = hostRef.current;
    if (host === null) {
      return;
    }
    const engine = new HeatmapEngine();
    engine.canvas.style.width = '100%';
    engine.canvas.style.height = '100%';
    engine.canvas.style.display = 'block';
    host.append(engine.canvas);

    let frame = 0;
    const tick = () => {
      // The readout separates "nothing is arriving" from "the canvas is broken",
      // which is the whole diagnosis this page makes, so a throw goes there too
      // and the loop re-arms rather than freezing on one bad frame (review F4).
      try {
        engine.ingest(heatMailboxes.drain(active));
        engine.draw();
        if (readoutRef.current !== null) {
          readoutRef.current.textContent = `${engine.columnCount} columns`;
        }
      } catch (err) {
        if (readoutRef.current !== null) {
          readoutRef.current.textContent = `ingest failed: ${String(err)}`;
        }
      }
      frame = requestAnimationFrame(tick);
    };
    tick();

    if (import.meta.env.DEV) {
      window.__heatProbe = {
        // One frame at a time. The mailbox holds four and drops the rest, so a
        // bulk push would deliver the last four of the gate's 2,401 columns.
        feed: (frames) => {
          for (const raw of frames) {
            heatMailboxes.accept(active, raw);
            engine.ingest(heatMailboxes.drain(active));
          }
        },
        sample: (y) => engine.debugSample(y),
        sampleRegions: (y, regions) => engine.debugSample(y, regions),
        setWindow: (window) => engine.setWindow(window),
        setPriceWindow: (window) => engine.setPriceWindow(window),
        view: () => engine.view,
        clear: () => engine.clear(),
        setStyle: (style) => engine.setStyle(style),
        setRingRefEnabled: (on) => engine.setRingRefEnabled(on),
        churn: (count) => {
          for (let i = 0; i < count; i += 1) {
            new HeatmapEngine().dispose();
          }
        },
      };
    }

    return () => {
      // Before the dispose below, so nothing can reach a lost context through a
      // hook that outlived the engine it closes over.
      delete window.__heatProbe;
      cancelAnimationFrame(frame);
      engine.canvas.remove();
      // A browser caps how many WebGL contexts exist at once, so a route that
      // skipped this would go black after a handful of remounts.
      engine.dispose();
    };
  }, [active]);

  return (
    <div
      data-testid="heatmap-dev"
      style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column' }}
    >
      <div style={{ padding: '8px 16px', color: 'var(--ink-low)', fontSize: '11px' }}>
        heatmap · {active} · <span ref={readoutRef}>0 columns</span>
        {!subscribed && (
          <span style={{ color: 'var(--warn, #d9a441)' }}>
            {' '}
            · not subscribed, add ?heat=1
          </span>
        )}
      </div>
      <div ref={hostRef} style={{ flex: 1, minHeight: 0, background: 'var(--bg0)' }} />
    </div>
  );
}
