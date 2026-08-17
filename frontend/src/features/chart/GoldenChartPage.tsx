/**
 * DEV-only golden-frame harness (§5 P4a golden gate, step 2). Mounts the chart
 * toolbar + the single-canvas engine with the `mockup-golden.json` fixture
 * injected directly into the controller (NO WS), at the fixture's fixed chartwrap
 * size, and exposes `window.__goldenProbe()` for the headless assertions. Excluded
 * from the production bundle (registered only under `import.meta.env.DEV`).
 */

import { useEffect, useRef } from 'react';
import { ChartControlBar } from './ChartControlBar';
import { ChartToolbar } from './ChartToolbar';
import { useChartController } from './useChartController';
import type { Bands } from './engine/bands';
import type { LevelsData, MinuteBar, OverlayFlags } from './engine/types';
import type { SessionSpec } from '../../types/hello';
import golden from '../../test/fixtures/mockup-golden.json';
import './chart.css';

interface GoldenProbe {
  candleCount: number;
  yLabels: string[];
  sessionBandCount: number;
  hi: number;
  lo: number;
  rowStep: number;
  tickSize: number;
  bands: Bands;
}

declare global {
  interface Window {
    __goldenProbe?: () => GoldenProbe;
    __goldenReady?: boolean;
  }
}

export function GoldenChartPage() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const wrapRef = useRef<HTMLDivElement>(null);
  const gutterRef = useRef<HTMLDivElement>(null);
  const jumpLiveRef = useRef<HTMLButtonElement>(null);
  const histPillRef = useRef<HTMLDivElement>(null);

  const controller = useChartController({ canvasRef, wrapRef, gutterRef });

  useEffect(() => {
    if (!controller) return;
    controller.setDecimals(golden.decimals);
    controller.setTickSize(golden.tickSize);
    controller.setSessions(golden.sessions as readonly SessionSpec[]);
    controller.setOverlayFlags(golden.overlayFlags as OverlayFlags);
    controller.setLevels(golden.levels as unknown as LevelsData);
    controller.replaceMinuteHistory(golden.bars as MinuteBar[]);
    controller.attachAffordances({
      jumpLiveEl: jumpLiveRef.current,
      histPillEl: histPillRef.current,
      onJumpLive: () => controller.jumpToLive(),
    });
    window.__goldenProbe = () => controller.getEngine().debugState();
    window.__goldenReady = true;
    return () => {
      delete window.__goldenProbe;
      delete window.__goldenReady;
    };
  }, [controller]);

  return (
    <div className="golden-root" style={{ background: 'var(--bg0)' }}>
      <ChartToolbar controller={controller} product="gc" decimals={golden.decimals} />
      <div
        id="chartwrap"
        ref={wrapRef}
        style={{ position: 'relative', width: `${golden.W}px`, height: `${golden.H}px`, flex: 'none' }}
      >
        <canvas id="cv" ref={canvasRef} />
        <div id="lvl-gutter" ref={gutterRef} />
        <div id="histpill" ref={histPillRef} aria-live="polite">
          loading older data…
        </div>
        <ChartControlBar controller={controller} liveRef={jumpLiveRef} />
      </div>
    </div>
  );
}
