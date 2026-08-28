/**
 * MH6b, D453 - the hook half of the marker card.
 *
 * The engine already owns every suppression it can see for itself (drag, wheel, pan,
 * leave, the toggle, a client-owned pointer, a product switch) and `ChartEngine.test.ts`
 * pins all of them. This file pins only what is left, which is the part that needs
 * knowledge the engine does not have: the store's armed tool, the `Escape` key, the DOM
 * host, and the plot rect the card is placed against.
 */

import { render } from '@testing-library/react';
import { useRef } from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { useChartToolsStore } from '../../store/chartTools';
import type { ChartController } from './ChartController';
import type { Rect } from './cardPlacement';
import type { MarkerInfoSink } from './engine/ChartEngine';
import type { MarkHit } from './engine/types';
import type { LargeTradeLive } from './overlays/data';
import { MarkerInfoCard } from './MarkerInfoCard';
import { useMarkerInfo } from './useMarkerInfo';

/* -- fixtures ---------------------------------------------------------------- */

const TS = 1_700_000_913;
const CLOCK = new Date(TS * 1000).toTimeString().slice(0, 8);

/** A plot narrower than the canvas, which is the whole point: a hook reading the canvas
 *  box instead of the engine's rect places a card over the price gutter. */
const PLOT: Rect = { x: 0, y: 18, w: 700, h: 356 };
const CARD = { w: 160, h: 64 };

function hit(over: Partial<LargeTradeLive & { x: number; y: number }> = {}): MarkHit {
  const { x = 100, y = 200, ...rest } = over;
  const mark: LargeTradeLive = {
    ts: TS,
    tradeId: 'a1',
    price: 3450.5,
    volume: 120,
    side: 'B',
    threshold: 20,
    ...rest,
  };
  return { x, y, r: 8, kind: 'largeTrade', mark };
}

/* -- controller stub --------------------------------------------------------- */

function stubController(plot: Rect = PLOT) {
  let sink: MarkerInfoSink | null = null;
  let cleared = 0;
  const ctrl = {
    setMarkerInfoSink(fn: MarkerInfoSink | null) {
      sink = fn;
    },
    clearMarkerCard() {
      cleared += 1;
      // The engine publishes the null itself, and the stub has to as well: a stub that
      // only counts turns every "cleared through the controller" arm into an assertion
      // about a number, with the card's own state read from before the clear.
      sink?.(null);
    },
    plotRect() {
      return plot;
    },
  };
  return {
    ctrl: ctrl as unknown as ChartController,
    get installed() {
      return sink !== null;
    },
    get cleared() {
      return cleared;
    },
    hover(h: MarkHit | null) {
      if (sink === null) throw new Error('no marker sink installed');
      sink(h);
    },
  };
}

/* -- harness ----------------------------------------------------------------- */

function Harness({ controller, decimals }: { controller: ChartController | null; decimals: number }) {
  const hostRef = useRef<HTMLDivElement>(null);
  useMarkerInfo(controller, hostRef, decimals);
  return <MarkerInfoCard hostRef={hostRef} />;
}

/** Render the hook against a live host, and give the host a MEASURABLE box: jsdom lays
 *  nothing out, so an unstubbed card measures 0x0 and every placement arm below would
 *  pass against a rule that never reads the size. */
function mount(decimals = 2, plot: Rect = PLOT) {
  const c = stubController(plot);
  const view = render(<Harness controller={c.ctrl} decimals={decimals} />);
  const host = view.container.querySelector('.mkcard') as HTMLDivElement;
  host.getBoundingClientRect = () =>
    ({ x: 0, y: 0, left: 0, top: 0, right: CARD.w, bottom: CARD.h,
       width: CARD.w, height: CARD.h, toJSON() {} }) as DOMRect;
  // Getters forwarded rather than spread: a spread reads each one ONCE, at mount, and
  // freezes it, which makes every arm below assert against the state before its own act.
  return {
    host,
    view,
    hover: c.hover,
    get installed() {
      return c.installed;
    },
    get cleared() {
      return c.cleared;
    },
  };
}

const rowsOf = (host: HTMLElement) => Array.from(host.querySelectorAll('.row')).map((n) => n.textContent);

afterEach(() => {
  useChartToolsStore.setState({ tool: null });
});

describe('useMarkerInfo', () => {
  it('installs the sink on mount and takes it back on unmount', () => {
    const c = mount();
    expect(c.installed).toBe(true);

    c.view.unmount();
    expect(c.installed).toBe(false);
  });

  it('writes the card a hit describes, at the product decimals', () => {
    const c = mount(2);

    c.hover(hit());

    expect(c.host.hidden).toBe(false);
    expect(c.host.querySelector('.lbl')?.textContent).toBe('LARGE BUY');
    // `3450.50`, not `3450.5`: the hook is what carries the product's decimals in, and
    // nothing downstream of it can tell 2 from a default.
    expect(rowsOf(c.host)).toEqual(['120 contracts @ 3450.50']);
    expect(c.host.querySelector('.t')?.textContent).toBe(CLOCK);
  });

  it('places the card inside the ENGINE plot rect, not the canvas box', () => {
    const c = mount();

    // x 600 with a 160px card wants 620..780, crossing the plot's right edge at 700, so
    // it flips left: 600 - 20 - 160. A hook measuring the full CANVAS would never flip.
    // The offset is 20 and not 12: it runs from the disc EDGE and the fixture is r 8 (C5).
    c.hover(hit({ x: 600, y: 200 }));

    expect(c.host.style.left).toBe('420px');
    expect(c.host.style.top).toBe('116px'); // 200 - 20 - 64, above the mark
  });

  // MH9 C4. Placement alone cannot keep an oversized card off the gutter, because the
  // DOM node is whatever its content measures. The host is capped at the plot instead,
  // and `.mkcard` already sets `overflow: hidden`, so the card is clipped to the pane.
  it('caps the host at the plot, so a card larger than the pane is clipped to it', () => {
    const c = mount(2, { x: 0, y: 18, w: 120, h: 90 });

    c.hover(hit({ x: 60, y: 60 }));

    expect(c.host.style.maxWidth).toBe('120px');
    expect(c.host.style.maxHeight).toBe('90px');
  });

  it('clamps down to the plot top rather than off it', () => {
    const c = mount();

    // 30 - 20 - 64 is above the plot's y of 18, so the card flips below the mark, to
    // 30 + 20. The 20 is CARD_OFFSET_PX plus the fixture's r 8, from the EDGE (C5).
    c.hover(hit({ x: 100, y: 30 }));

    expect(c.host.style.top).toBe('50px');
  });

  it('takes the card down on a null hit', () => {
    const c = mount();
    c.hover(hit());

    c.hover(null);

    expect(c.host.hidden).toBe(true);
    expect(c.host.querySelector('.lbl')).toBeNull();
  });

  it('shows nothing while a drawing tool is ARMED', () => {
    const c = mount();
    useChartToolsStore.setState({ tool: 'trend' });

    c.hover(hit());

    // Armed, not merely pressed: `useDrawings` claims the pointer on the press, which is
    // already too late for a card that appears on the hover BEFORE it.
    expect(c.host.hidden).toBe(true);
    // Through the CONTROLLER, for the same reason as Escape below and one the engine
    // has since made load-bearing: it caches the answer the sink is holding, so a card
    // hidden behind its back leaves that cache naming a card the trader cannot see and
    // the identical next resolve is dropped as a no-op.
    expect(c.cleared).toBe(1);
  });

  it('shows again once the tool disarms', () => {
    const c = mount();
    useChartToolsStore.setState({ tool: 'trend' });
    c.hover(hit());

    // `setTool(null)` after one placement (drawing-tools spec section 5). Reading the store
    // per hover rather than at install is what makes the card come back without a remount.
    useChartToolsStore.setState({ tool: null });
    c.hover(hit());

    expect(c.host.hidden).toBe(false);
  });

  it('clears through the controller on Escape', () => {
    const c = mount();
    c.hover(hit());

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));

    // Through the CONTROLLER and not by hiding the host directly: the engine holds a
    // `markerShown` latch, and a card hidden behind its back never re-fires, because the
    // next null it publishes is suppressed as a no-op.
    expect(c.cleared).toBe(1);
  });

  it('ignores every other key', () => {
    const c = mount();
    c.hover(hit());

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'e' }));

    expect(c.cleared).toBe(0);
  });

  it('stops listening for Escape after unmount', () => {
    const c = mount();
    c.view.unmount();

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));

    expect(c.cleared).toBe(0);
  });

  it('empties the host on unmount', () => {
    const c = mount();
    c.hover(hit());

    c.view.unmount();

    // The host is React's, so unmount removes it from the page anyway. This pins the
    // ORDER: the sink is taken back and the card emptied while the node still exists,
    // so a card can never be left written on a detached host a later mount reuses.
    expect(c.host.hidden).toBe(true);
  });

  it('does nothing at all before the controller exists', () => {
    // `useChartController` hands back null for one render, and the card host is in the
    // tree for that render too.
    const view = render(<Harness controller={null} decimals={2} />);

    expect(view.container.querySelector('.mkcard')?.hasAttribute('hidden')).toBe(true);
    expect(() => view.unmount()).not.toThrow();
  });
});
