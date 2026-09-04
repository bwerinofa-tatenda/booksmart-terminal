/**
 * The heatmap owns one canvas, and it is never the chart's.
 *
 * The chart and the heatmap are separate surfaces that will be mounted in the
 * same document, and `ChartEngine` reaches its canvas by holding a reference
 * rather than by tagging it. So an engine that reached for "the canvas" instead
 * of creating its own would find the chart's, take a WebGL2 context on an
 * element already carrying a 2D one, and leave both surfaces broken in a way no
 * other test here can see: jsdom does no layout, the golden harness compares
 * geometry inside one canvas, and a render that draws to the wrong element
 * still draws.
 *
 * This is the mechanical half of the single-canvas rule. The judgement half is
 * operator decision 2 and is not testable.
 *
 * The arms are behavioural rather than read from source. What matters is which
 * element the engine ends up holding and which element it asks for a context,
 * and both are observable without a GPU, since jsdom answers `null` to
 * `getContext('webgl2')` and the engine is built to survive that.
 */

import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { createElement, useRef } from 'react';
import { HeatmapEngine } from './engine/HeatmapEngine';
import type { ChartController } from '../chart/ChartController';
import { HEATMAP_DEFAULTS } from '../../store/heatmapSettings';
import { useChartHeatmap } from './chart/useChartHeatmap';

interface ContextCall {
  canvas: HTMLCanvasElement;
  id: string;
}

let calls: ContextCall[];
let originalGetContext: typeof HTMLCanvasElement.prototype.getContext;
let engines: HeatmapEngine[];

beforeEach(() => {
  calls = [];
  engines = [];
  // Recorded on the prototype because the engine creates its canvas itself, so
  // there is no element to attach a spy to until after the call has happened.
  originalGetContext = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function recording(
    this: HTMLCanvasElement,
    ...args: unknown[]
  ): unknown {
    calls.push({ canvas: this, id: String(args[0]) });
    const inner = originalGetContext as unknown as (
      this: HTMLCanvasElement,
      ...rest: unknown[]
    ) => unknown;
    return inner.apply(this, args);
  } as unknown as typeof HTMLCanvasElement.prototype.getContext;
});

afterEach(() => {
  HTMLCanvasElement.prototype.getContext = originalGetContext;
  for (const engine of engines) {
    engine.dispose();
  }
  document.body.innerHTML = '';
});

/** A canvas already in the document, standing in for the chart's. */
function mountChartCanvas(): HTMLCanvasElement {
  const canvas = document.createElement('canvas');
  document.body.append(canvas);
  return canvas;
}

function mountHeatmap(): HeatmapEngine {
  const engine = new HeatmapEngine();
  engines.push(engine);
  return engine;
}

describe('heatmap layout: one canvas, and the heatmap made it', () => {
  it('arm 1: creates its own canvas rather than adopting one already mounted', () => {
    const chartCanvas = mountChartCanvas();
    // Premise: there IS a canvas available to adopt, so the assertions below
    // record a choice the engine made rather than an empty document making it.
    expect(document.querySelectorAll('canvas')).toHaveLength(1);

    const engine = mountHeatmap();

    expect(engine.canvas).not.toBe(chartCanvas);
    expect(engine.canvas.isConnected).toBe(false);
  });

  it('arm 2: never asks a canvas it did not create for a context', () => {
    const chartCanvas = mountChartCanvas();
    const chartContext = chartCanvas.getContext('2d');
    // Premise: the recorder is live and has already seen a real call, so the
    // unchanged count after the mount is the engine staying away rather than
    // the recorder being inert.
    expect(chartContext).not.toBeNull();
    expect(calls.filter((call) => call.canvas === chartCanvas)).toHaveLength(1);

    const engine = mountHeatmap();

    expect(calls.filter((call) => call.canvas === chartCanvas)).toHaveLength(1);
    expect(
      calls.filter((call) => call.canvas === engine.canvas && call.id === 'webgl2'),
    ).toHaveLength(1);
  });

  it('arm 3: two mounts leave two canvases and two contexts', () => {
    mountChartCanvas();

    const first = mountHeatmap();
    const second = mountHeatmap();

    expect(first.canvas).not.toBe(second.canvas);
    expect(
      calls.filter((call) => call.canvas === first.canvas && call.id === 'webgl2'),
    ).toHaveLength(1);
    expect(
      calls.filter((call) => call.canvas === second.canvas && call.id === 'webgl2'),
    ).toHaveLength(1);
  });

  it('arm 4: the mount hook asks the chart canvas for nothing', () => {
    // The engine's own contract holds only if whatever MOUNTS it honours the
    // same rule, and the hook is the one place handed a ref to the chart's
    // canvas: rendering into that ref is the shortest path to a live heatmap.
    function Host() {
      const wrapRef = useRef<HTMLDivElement | null>(null);
      const canvasRef = useRef<HTMLCanvasElement | null>(null);
      useChartHeatmap({
        controller: { getPlotFrame: () => null } as unknown as ChartController,
        wrapRef,
        chartCanvasRef: canvasRef,
        product: 'gc',
        instrument: 'GCZ6',
        tfSec: 300,
        tickSize: 0.1,
        client: { request: () => new Promise(() => undefined) },
        enabled: true,
        settings: HEATMAP_DEFAULTS,
      });
      return createElement(
        'div',
        { ref: wrapRef },
        createElement('canvas', { id: 'cv', ref: canvasRef }),
      );
    }

    const view = render(createElement(Host));
    const chartCanvas = view.container.querySelector('#cv');

    // Premise: an engine was built, so the zero below is a choice the hook made.
    expect(calls.filter((call) => call.id === 'webgl2')).toHaveLength(1);
    expect(calls.filter((call) => call.canvas === chartCanvas)).toHaveLength(0);
    view.unmount();
  });
});
