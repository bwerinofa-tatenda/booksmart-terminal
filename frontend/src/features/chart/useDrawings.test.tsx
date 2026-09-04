import { renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ToastContext } from '../../components/toastContext';
import { useChartToolsStore } from '../../store/chartTools';
import { DRAWINGS_MAX_PER_PRODUCT, useDrawingsStore, type Drawing } from '../../store/drawings';
import type { ChartController } from './ChartController';
import { paneMaps } from './engine/axes';
import { bands } from './engine/bands';
import {
  defaultOverlayFlags,
  type DrawContext,
  type HitContext,
  type MinuteBar,
  type Overlay,
  type PointerClient,
} from './engine/types';
import type { DrawingsLayer } from './overlays/drawings';
import { useDrawings } from './useDrawings';

/* -- pane fixture: round numbers so an expected pixel is readable ------------ */
const PLOT_W = 400;
const H = 300;
const GUT = bands(0, false).chrome; // narrow-arm chrome; width-independent
const HI = 100;
const LO = 0;
/** price → y is `(100 − v) · 3`, so price 50 sits at y 150. */
const yOf = (px: number) => (HI - px) * 3;

const T0 = 1_700_000_000;
const STEP = 60;

function bars(t0: number, n: number): MinuteBar[] {
  return Array.from({ length: n }, (_, i) => ({
    time: t0 + i * STEP,
    open: 50,
    high: 60,
    low: 40,
    close: 50,
    volume: 0,
    bidVolume: 0,
    askVolume: 0,
  }));
}

function mapsFor(vb: MinuteBar[]) {
  return paneMaps({ hi: HI, lo: LO, padT: 0, padB: 0, H, plotW: PLOT_W, slots: vb.length });
}

const noopCtx = {
  beginPath() {},
  save() {},
  restore() {},
  rect() {},
  clip() {},
  moveTo() {},
  lineTo() {},
  arc() {},
  closePath() {},
  fill() {},
  stroke() {},
  setLineDash() {},
  fillStyle: '',
  strokeStyle: '',
  lineWidth: 0,
} as unknown as CanvasRenderingContext2D;

function makeDc(vb: MinuteBar[]): DrawContext {
  return {
    ctx: noopCtx,
    W: PLOT_W + GUT,
    H,
    gut: GUT,
    bands: bands(PLOT_W + GUT, false),
    padT: 0,
    padB: 0,
    FS: 9.5,
    hi: HI,
    lo: LO,
    ...mapsFor(vb),
    vb,
    vo: 0,
    lastPx: vb.length > 0 ? vb[vb.length - 1].close : 0,
    lastTs: vb.length > 0 ? vb[vb.length - 1].time : 0,
    colors: {
      bg: '#000',
      line: '#111',
      ink: '#eee',
      mid: '#888',
      low: '#444',
      bull: '#0f0',
      bear: '#f00',
      acc: '#0ff',
      bg3: '#222',
      warn: '#ff0',
    },
    decimals: 2,
    tickSize: 0.01,
    levels: null,
    ov: defaultOverlayFlags(),
    mix: (hex) => hex,
    fmt: (v) => String(v),
    pushGutter: () => {},
    pushHit: () => {},
  };
}

function hc(vb: MinuteBar[], x: number, y: number): HitContext {
  return { x, y, ...mapsFor(vb), vb };
}

/** x of a whole bar index under the fixture geometry. */
const xOf = (vb: MinuteBar[], i: number) => ((i + 0.5) / vb.length) * PLOT_W;

/* -- controller stub: captures the overlay + the pointer client -------------- */
function stubController() {
  let client: PointerClient | null = null;
  let overlay: Overlay | null = null;
  let redraws = 0;
  const ctrl = {
    registerOverlay(o: Overlay) {
      overlay = o;
      return () => {
        overlay = null;
      };
    },
    setPointerClient(c: PointerClient | null) {
      client = c;
    },
    invalidate() {
      redraws += 1;
    },
  };
  return {
    ctrl: ctrl as unknown as ChartController,
    get client() {
      if (!client) throw new Error('no pointer client installed');
      return client;
    },
    get layer() {
      return overlay as DrawingsLayer;
    },
    get redraws() {
      return redraws;
    },
  };
}

const PRODUCT = 'gc';
const toast = vi.fn();

function wrapper({ children }: { children: ReactNode }) {
  return <ToastContext.Provider value={toast}>{children}</ToastContext.Provider>;
}

function mount() {
  const s = stubController();
  const view = renderHook(() => useDrawings(s.ctrl, PRODUCT), { wrapper });
  return { ...s, unmount: view.unmount };
}

const list = (): Drawing[] => useDrawingsStore.getState().byProduct[PRODUCT] ?? [];

/** A synthetic PointerEvent — the client never reads it, only the HitContext. */
const EV = {} as PointerEvent;

beforeEach(() => {
  toast.mockClear();
  useDrawingsStore.setState({ byProduct: { gc: [], es: [], nq: [] } });
  useChartToolsStore.setState({ tool: null });
});

describe('useDrawings — placing (spec §5)', () => {
  it('an armed hline places on press, claims the press, and disarms itself', () => {
    const s = mount();
    useChartToolsStore.getState().setTool('hline');
    const vb = bars(T0, 20);

    const claimed = s.client.onPointerDown(EV, hc(vb, 200, yOf(75)));

    expect(claimed).toBe(true); // claimed → the engine does NOT pan
    expect(list()).toHaveLength(1);
    expect(list()[0].kind).toBe('hline');
    expect(list()[0].a.px).toBeCloseTo(75, 6);
    expect(useChartToolsStore.getState().tool).toBeNull(); // armed for ONE placement
  });

  it('a trend line rubber-bands from press to release', () => {
    const s = mount();
    useChartToolsStore.getState().setTool('trend');
    const vb = bars(T0, 20);

    s.client.onPointerDown(EV, hc(vb, xOf(vb, 4), yOf(40)));
    s.client.onPointerMove(EV, hc(vb, xOf(vb, 12), yOf(60)));
    s.client.onPointerUp(EV);

    expect(list()).toHaveLength(1);
    const d = list()[0];
    expect(d.kind).toBe('trend');
    expect(d.a.ts).toBe(T0 + 4 * STEP);
    expect(d.b?.ts).toBe(T0 + 12 * STEP);
    expect(d.a.px).toBeCloseTo(40, 6);
    expect(d.b?.px).toBeCloseTo(60, 6);
    expect(useChartToolsStore.getState().tool).toBeNull();
  });

  it('a CLICK with no drag places nothing and leaves the tool armed', () => {
    const s = mount();
    useChartToolsStore.getState().setTool('trend');
    const vb = bars(T0, 20);

    s.client.onPointerDown(EV, hc(vb, 200, 150));
    s.client.onPointerMove(EV, hc(vb, 201, 151)); // ~1.4 px — under the 3 px floor
    s.client.onPointerUp(EV);

    expect(list()).toHaveLength(0);
    expect(useChartToolsStore.getState().tool).toBe('trend');
  });

  it('at the cap it refuses and toasts — it never evicts (§4)', () => {
    const s = mount();
    const full = Array.from({ length: DRAWINGS_MAX_PER_PRODUCT }, (_, i) => ({
      id: `d${i}`,
      kind: 'hline' as const,
      a: { ts: T0, px: i },
    }));
    useDrawingsStore.setState({ byProduct: { gc: full, es: [], nq: [] } });
    useChartToolsStore.getState().setTool('hline');

    s.client.onPointerDown(EV, hc(bars(T0, 20), 200, yOf(75)));

    expect(list()).toHaveLength(DRAWINGS_MAX_PER_PRODUCT);
    expect(list()[0].id).toBe('d0'); // the oldest is STILL there
    expect(toast).toHaveBeenCalledWith(expect.stringContaining('Drawing limit reached'));
  });
});

describe('useDrawings — first refusal keeps pan intact (spec §5)', () => {
  it('a press on empty pane with no tool armed DECLINES', () => {
    const s = mount();
    const vb = bars(T0, 20);
    s.layer.draw(makeDc(vb));

    expect(s.client.onPointerDown(EV, hc(vb, 200, 150))).toBe(false);
  });

  it('a press on a drawing CLAIMS it', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 50 } });
    s.layer.draw(makeDc(vb));

    expect(s.client.onPointerDown(EV, hc(vb, 200, yOf(50)))).toBe(true);
  });

  it('a press on empty pane clears an existing selection, then still declines', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 50 } });
    s.layer.draw(makeDc(vb));
    s.client.onPointerDown(EV, hc(vb, 200, yOf(50)));
    s.client.onPointerUp(EV);
    s.layer.draw(makeDc(vb));

    expect(s.client.onPointerDown(EV, hc(vb, 200, yOf(10)))).toBe(false);
    // selection gone → the Delete key no longer removes anything
    s.layer.draw(makeDc(vb));
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Delete' }));
    expect(list()).toHaveLength(1);
  });

  it('hit-testing before the first draw declines rather than throwing', () => {
    const s = mount();
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 50 } });
    expect(s.client.onPointerDown(EV, hc(bars(T0, 20), 200, yOf(50)))).toBe(false);
  });
});

describe('useDrawings — reselect after a pan (spec §6 step 6)', () => {
  it('the drawing is grabbable at its NEW x, not its old one', () => {
    const s = mount();
    const before = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, {
      kind: 'vline',
      a: { ts: T0 + 10 * STEP, px: 0 },
    });
    s.layer.draw(makeDc(before));
    const xBefore = xOf(before, 10);
    expect(s.client.onPointerDown(EV, hc(before, xBefore, 150))).toBe(true);
    s.client.onPointerUp(EV);

    // pan: the window slides 5 bars later, so the anchor is now bar 5
    const after = bars(T0 + 5 * STEP, 20);
    s.layer.draw(makeDc(after));

    expect(s.client.onPointerDown(EV, hc(after, xBefore, 150))).toBe(false);
    s.client.onPointerUp(EV);
    expect(s.client.onPointerDown(EV, hc(after, xOf(after, 5), 150))).toBe(true);
  });

  it('a timeframe re-bucket keeps it grabbable on its own timestamp', () => {
    const s = mount();
    useDrawingsStore.getState().add(PRODUCT, {
      kind: 'vline',
      a: { ts: T0 + 10 * STEP, px: 0 },
    });
    // the same wall-clock window as 5× coarser bars: index 10 becomes index 2
    const coarse = Array.from({ length: 20 }, (_, i) => ({ ...bars(T0, 1)[0], time: T0 + i * 300 }));
    s.layer.draw(makeDc(coarse));

    expect(s.client.onPointerDown(EV, hc(coarse, xOf(coarse, 2), 150))).toBe(true);
  });
});

describe('useDrawings — dragging (spec §2)', () => {
  const trend = (): Drawing => list()[0];

  function placedTrend(s: ReturnType<typeof mount>, vb: MinuteBar[]) {
    useDrawingsStore.getState().add(PRODUCT, {
      kind: 'trend',
      a: { ts: T0 + 4 * STEP, px: 40 },
      b: { ts: T0 + 12 * STEP, px: 60 },
    });
    s.layer.draw(makeDc(vb));
  }

  it('an endpoint grab moves ONLY that end', () => {
    const s = mount();
    const vb = bars(T0, 20);
    placedTrend(s, vb);
    const bBefore = trend().b;
    expect(bBefore).toBeDefined();

    s.client.onPointerDown(EV, hc(vb, xOf(vb, 4), yOf(40))); // dead on 'a'
    s.client.onPointerMove(EV, hc(vb, xOf(vb, 6), yOf(30)));
    s.client.onPointerUp(EV);

    expect(trend().a.ts).toBe(T0 + 6 * STEP);
    expect(trend().a.px).toBeCloseTo(30, 6);
    expect(trend().b).toBe(bBefore); // the SAME anchor object — not rebuilt, not moved
  });

  it('a body grab translates BOTH ends by the same delta', () => {
    const s = mount();
    const vb = bars(T0, 20);
    placedTrend(s, vb);

    // the midpoint: on the body, and >8 px from either endpoint
    const midX = (xOf(vb, 4) + xOf(vb, 12)) / 2;
    const midY = (yOf(40) + yOf(60)) / 2;
    s.client.onPointerDown(EV, hc(vb, midX, midY));
    s.client.onPointerMove(EV, hc(vb, midX + (PLOT_W / vb.length) * 2, midY - 30));
    s.client.onPointerUp(EV);

    expect(trend().a.ts).toBe(T0 + 6 * STEP);
    expect(trend().b?.ts).toBe(T0 + 14 * STEP);
    expect(trend().a.px).toBeCloseTo(50, 6);
    expect(trend().b?.px).toBeCloseTo(70, 6);
  });

  it('an hline drags in y only — it cannot become a shallow trend line', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0 + 3 * STEP, px: 50 } });
    s.layer.draw(makeDc(vb));

    s.client.onPointerDown(EV, hc(vb, 100, yOf(50)));
    s.client.onPointerMove(EV, hc(vb, 380, yOf(70)));
    s.client.onPointerUp(EV);

    expect(list()[0].a.px).toBeCloseTo(70, 6);
    expect(list()[0].a.ts).toBe(T0 + 3 * STEP); // unchanged
  });

  it('a vline drags in x only', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'vline', a: { ts: T0 + 3 * STEP, px: 55 } });
    s.layer.draw(makeDc(vb));

    s.client.onPointerDown(EV, hc(vb, xOf(vb, 3), 100));
    s.client.onPointerMove(EV, hc(vb, xOf(vb, 9), 250));
    s.client.onPointerUp(EV);

    expect(list()[0].a.ts).toBe(T0 + 9 * STEP);
    expect(list()[0].a.px).toBe(55); // unchanged
  });
});

describe('useDrawings — keyboard', () => {
  it('Delete removes the selected drawing; Backspace does too', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 50 } });
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 20 } });
    s.layer.draw(makeDc(vb));

    s.client.onPointerDown(EV, hc(vb, 200, yOf(50)));
    s.client.onPointerUp(EV);
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Delete' }));
    expect(list().map((d) => d.a.px)).toEqual([20]);

    s.layer.draw(makeDc(vb));
    s.client.onPointerDown(EV, hc(vb, 200, yOf(20)));
    s.client.onPointerUp(EV);
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Backspace' }));
    expect(list()).toHaveLength(0);
  });

  it('Backspace inside a text field stays an editing key', () => {
    const s = mount();
    const vb = bars(T0, 20);
    useDrawingsStore.getState().add(PRODUCT, { kind: 'hline', a: { ts: T0, px: 50 } });
    s.layer.draw(makeDc(vb));
    s.client.onPointerDown(EV, hc(vb, 200, yOf(50)));
    s.client.onPointerUp(EV);

    const input = document.createElement('input');
    document.body.appendChild(input);
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Backspace', bubbles: true }));

    expect(list()).toHaveLength(1);
    input.remove();
  });

  it('Escape disarms a tool that has not been used', () => {
    mount();
    useChartToolsStore.getState().setTool('trend');
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    expect(useChartToolsStore.getState().tool).toBeNull();
  });
});

describe('useDrawings — lifecycle', () => {
  it('unmount releases the pointer client so plain pan returns', () => {
    let released: PointerClient | null | undefined;
    const ctrl = {
      registerOverlay: () => () => {},
      setPointerClient: (c: PointerClient | null) => {
        released = c;
      },
      invalidate: () => {},
    } as unknown as ChartController;

    const view = renderHook(() => useDrawings(ctrl, PRODUCT), { wrapper });
    expect(released).not.toBeNull();
    view.unmount();
    expect(released).toBeNull();
  });

  it('a null controller is a no-op', () => {
    expect(() => renderHook(() => useDrawings(null, PRODUCT), { wrapper })).not.toThrow();
  });
});
