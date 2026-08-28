/**
 * The mount: a heatmap canvas under the chart's, driven off the plot frame.
 *
 * jsdom has no WebGL2, so `draw` is a no-op here (D349/D436) and every arm reads
 * the seam rather than a pixel: where the canvas lands, what it is sized to,
 * what `draw` and `setPriceWindow` are handed, and what unmount leaves behind.
 * The pixels are the headless gate's job.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { useRef } from 'react';

import type { ChartController } from '../../chart/ChartController';
import type { PlotFrame } from '../../chart/engine/types';
import { HeatmapEngine } from '../engine/HeatmapEngine';
import { heatRegions } from './heatRegions';
import { useChartHeatmap } from './useChartHeatmap';

const TF_SEC = 300;
const TICK_SIZE = 0.1;

/**
 * A 1500x600 pane with 274 px of chrome: plot 1226 x 556, top pad 18.
 *
 * The opens carry a gap at index 3, so `heatRegions` returns two runs and an arm
 * on the draw argument can tell a run from the whole span.
 */
function plotFrame(over: Partial<PlotFrame> = {}): PlotFrame {
  return {
    padT: 18,
    padB: 26,
    plotW: 1226,
    plotH: 556,
    slots: 5,
    opens: [0, 300, 600, 1800, 2100],
    hi: 2450.5,
    lo: 2440,
    ...over,
  };
}

const scheduled = new Map<number, FrameRequestCallback>();
let nextFrameId = 1;

/** Run every callback armed so far, letting each re-arm for the next call. */
function runFrame(): void {
  const due = [...scheduled.values()];
  scheduled.clear();
  for (const cb of due) cb(0);
}

/** Grouped so the types infer, rather than naming vitest's spy type by hand. */
function installSpies() {
  return {
    draw: vi.spyOn(HeatmapEngine.prototype, 'draw'),
    price: vi.spyOn(HeatmapEngine.prototype, 'setPriceWindow'),
    dispose: vi.spyOn(HeatmapEngine.prototype, 'dispose'),
  };
}

let spies: ReturnType<typeof installSpies>;

beforeEach(() => {
  scheduled.clear();
  nextFrameId = 1;
  vi.stubGlobal('requestAnimationFrame', (cb: FrameRequestCallback) => {
    const id = nextFrameId;
    nextFrameId += 1;
    scheduled.set(id, cb);
    return id;
  });
  vi.stubGlobal('cancelAnimationFrame', (id: number) => {
    scheduled.delete(id);
  });
  spies = installSpies();
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function fakeController(getPlotFrame: () => PlotFrame | null): ChartController {
  return { getPlotFrame } as unknown as ChartController;
}

interface HostProps {
  controller: ChartController | null;
  enabled?: boolean;
  tickSize?: number | null;
}

function Host({ controller, enabled = true, tickSize = TICK_SIZE }: HostProps) {
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  useChartHeatmap({
    controller,
    wrapRef,
    chartCanvasRef: canvasRef,
    tfSec: TF_SEC,
    tickSize,
    enabled,
  });
  return (
    <div id="chartwrap" ref={wrapRef} data-testid="wrap">
      <canvas id="cv" ref={canvasRef} />
    </div>
  );
}

function mount(props: HostProps) {
  const view = render(<Host {...props} />);
  const wrap = view.container.querySelector('#chartwrap') as HTMLDivElement;
  return { ...view, wrap };
}

describe('useChartHeatmap, the mount', () => {
  it('inserts its canvas before the chart canvas', () => {
    // Sibling order is the whole of the layering: `#cv` never fills a
    // background and neither canvas carries a z-index, so a canvas appended
    // after it paints the heatmap OVER the candles.
    const { wrap } = mount({ controller: fakeController(() => plotFrame()) });

    expect(wrap.childElementCount).toBe(2);
    expect(wrap.firstElementChild).toBeInstanceOf(HTMLCanvasElement);
    expect(wrap.firstElementChild?.id).toBe('');
    expect(wrap.firstElementChild?.nextElementSibling?.id).toBe('cv');
  });

  it('never adopts the chart canvas', () => {
    // Read order-independently, so this stays a statement about ownership even
    // if the arm above ever changes its mind about where the canvas goes.
    const { wrap } = mount({ controller: fakeController(() => plotFrame()) });
    runFrame();

    const chartCanvas = wrap.querySelector<HTMLCanvasElement>('#cv');
    const owned = [...wrap.querySelectorAll('canvas')].filter((c) => c !== chartCanvas);
    expect(owned).toHaveLength(1);
    expect(chartCanvas?.isConnected).toBe(true);
    expect(chartCanvas?.style.position).toBe('');
  });

  it('sizes the canvas from the plot frame', () => {
    const { wrap } = mount({ controller: fakeController(() => plotFrame()) });
    runFrame();

    const style = (wrap.firstElementChild as HTMLCanvasElement).style;
    expect(style.top).toBe('18px');
    expect(style.width).toBe('1226px');
    expect(style.height).toBe('556px');
    expect(style.left).toBe('0px');
    expect(style.position).toBe('absolute');
  });

  it('passes the runs to draw', () => {
    mount({ controller: fakeController(() => plotFrame()) });
    runFrame();

    const expected = heatRegions(plotFrame(), TF_SEC);
    expect(expected).toHaveLength(2);
    expect(spies.draw).toHaveBeenCalledWith(expected);
  });

  it('feeds the price window each frame', () => {
    // Per frame, not once at mount: a live bar moves the chart's hi and lo
    // without emitting a visible range, so a window set at mount goes stale
    // against the candles it sits behind.
    let frame = plotFrame();
    mount({ controller: fakeController(() => frame) });
    runFrame();
    frame = plotFrame({ hi: 2460, lo: 2430 });
    runFrame();

    expect(spies.price.mock.calls).toEqual([
      [{ loPrice: 2440, hiPrice: 2450.5, tickSize: TICK_SIZE }],
      [{ loPrice: 2430, hiPrice: 2460, tickSize: TICK_SIZE }],
    ]);
  });

  it('re-derives the runs when the pad changes', () => {
    // Same bars, more slots: at the live edge the right-edge pad widens, which
    // moves every region without changing a single open time.
    let frame = plotFrame();
    mount({ controller: fakeController(() => frame) });
    runFrame();
    frame = plotFrame({ slots: 9 });
    runFrame();

    expect(spies.draw.mock.calls[0][0]).toEqual(heatRegions(plotFrame(), TF_SEC));
    expect(spies.draw.mock.calls[1][0]).toEqual(heatRegions(plotFrame({ slots: 9 }), TF_SEC));
    expect(spies.draw.mock.calls[1][0]).not.toEqual(spies.draw.mock.calls[0][0]);
  });

  it('draws nothing before the first layout', () => {
    mount({ controller: fakeController(() => null) });
    runFrame();

    expect(spies.draw).not.toHaveBeenCalled();
    expect(spies.price).not.toHaveBeenCalled();
  });

  it('tears down on unmount', () => {
    const { wrap, unmount } = mount({ controller: fakeController(() => plotFrame()) });
    runFrame();
    const engineCanvas = wrap.firstElementChild as HTMLCanvasElement;
    expect(spies.draw).toHaveBeenCalledTimes(1);

    unmount();
    runFrame();

    expect(engineCanvas.isConnected).toBe(false);
    expect(spies.dispose).toHaveBeenCalledTimes(1);
    expect(spies.draw).toHaveBeenCalledTimes(1);
  });

  it('mounts nothing when disabled', () => {
    const { wrap } = mount({ controller: fakeController(() => plotFrame()), enabled: false });
    runFrame();

    expect(wrap.childElementCount).toBe(1);
    expect(spies.draw).not.toHaveBeenCalled();
  });

  it('mounts nothing without a controller', () => {
    const { wrap } = mount({ controller: null });
    runFrame();

    expect(wrap.childElementCount).toBe(1);
    expect(spies.draw).not.toHaveBeenCalled();
  });

  it('mounts nothing without a tick size', () => {
    // The price window is in ticks, so a null tick size cannot be resolved and
    // the heatmap would draw the whole texture over the candles instead.
    const { wrap } = mount({ controller: fakeController(() => plotFrame()), tickSize: null });
    runFrame();

    expect(wrap.childElementCount).toBe(1);
    expect(spies.draw).not.toHaveBeenCalled();
  });
});
