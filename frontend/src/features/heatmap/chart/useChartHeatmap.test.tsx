/**
 * The mount: a heatmap canvas under the chart's, driven off the plot frame.
 *
 * jsdom has no WebGL2, so `draw` is a no-op here (D349/D436) and every arm reads
 * the seam rather than a pixel: where the canvas lands, what it is sized to,
 * what `draw` and `setPriceWindow` are handed, and what unmount leaves behind.
 * The pixels are the headless gate's job.
 *
 * The fetch arms run a real `fetchHeatmapHistory` against a fake client, so the
 * wire names and the reply parser are in the loop rather than mocked past.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { useRef } from 'react';

import type { ProductId } from '../../../products/registry';
import { HEATMAP_DEFAULTS } from '../../../store/heatmapSettings';
import type { ProductHeatmapSettings } from '../../../store/heatmapSettings';
import type { ChartController } from '../../chart/ChartController';
import type { PlotFrame } from '../../chart/engine/types';
import { columnBudget } from '../columnBudget';
import { HeatmapEngine } from '../engine/HeatmapEngine';
import { RING_CAPACITY } from '../engine/ring';
import type { HeatmapClient } from '../fetchHeatmapHistory';
import { heatMailboxes } from '../heatMailboxes';
import { heatRegions } from './heatRegions';
import { FETCH_DEBOUNCE_MS, FETCH_ERROR_BACKOFF_MS, useChartHeatmap } from './useChartHeatmap';

const TF_SEC = 300;
const TICK_SIZE = 0.1;
const PRODUCT: ProductId = 'gc';
const INSTRUMENT = 'GCZ6';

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
    ingest: vi.spyOn(HeatmapEngine.prototype, 'ingest'),
    clear: vi.spyOn(HeatmapEngine.prototype, 'clear'),
    period: vi.spyOn(HeatmapEngine.prototype, 'setColumnPeriod'),
    style: vi.spyOn(HeatmapEngine.prototype, 'setStyle'),
    sample: vi.spyOn(HeatmapEngine.prototype, 'sampleAt'),
  };
}

let spies: ReturnType<typeof installSpies>;

beforeEach(() => {
  scheduled.clear();
  nextFrameId = 1;
  heatMailboxes.clear();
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

/** Mounts and never answers, so a layout arm can ignore the fetch loop entirely. */
const IDLE_CLIENT: HeatmapClient = { request: () => new Promise(() => undefined) };

interface HostProps {
  controller: ChartController | null;
  enabled?: boolean;
  tickSize?: number | null;
  instrument?: string | null;
  client?: HeatmapClient | null;
  tfSec?: number;
  settings?: ProductHeatmapSettings;
}

function Host({
  controller,
  enabled = true,
  tickSize = TICK_SIZE,
  instrument = INSTRUMENT,
  client = IDLE_CLIENT,
  tfSec = TF_SEC,
  settings = HEATMAP_DEFAULTS,
}: HostProps) {
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const live = useChartHeatmap({
    controller,
    wrapRef,
    chartCanvasRef: canvasRef,
    product: PRODUCT,
    instrument,
    tfSec,
    tickSize,
    client,
    enabled,
    settings,
  });
  // On the wrap rather than in a node of its own: the mount arms count the wrap's
  // children, so an extra element would move an assertion that is about layering.
  return (
    <div id="chartwrap" ref={wrapRef} data-testid="wrap" data-live={String(live)}>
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

    expect(wrap.childElementCount).toBe(3);
    expect(wrap.firstElementChild).toBeInstanceOf(HTMLCanvasElement);
    expect(wrap.firstElementChild?.id).toBe('');
    expect(wrap.firstElementChild?.nextElementSibling?.id).toBe('cv');
    // Last, so the hover readout paints over the candles rather than under them.
    expect(wrap.lastElementChild?.id).toBe('heatinfo');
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

  it('mounts nothing before the contract arrives', () => {
    const { wrap } = mount({ controller: fakeController(() => plotFrame()), instrument: null });
    runFrame();

    expect(wrap.childElementCount).toBe(1);
    expect(spies.draw).not.toHaveBeenCalled();
  });

  it('mounts nothing without a client', () => {
    // A live-only heatmap would sit on the 50 ms grid under a 24 hour view,
    // which is 2,400 slots of the newest two minutes and nothing else.
    const { wrap } = mount({ controller: fakeController(() => plotFrame()), client: null });
    runFrame();

    expect(wrap.childElementCount).toBe(1);
    expect(spies.draw).not.toHaveBeenCalled();
  });
});

const FETCH_TF = 60;
const TIER_SECONDS = 64;
const PERIOD_MS = TIER_SECONDS * 1000;

/** 64,000 to 896,000 ms, one column per tier bucket. */
const HISTORY_TS = Array.from({ length: 14 }, (_, i) => (i + 1) * PERIOD_MS);
const NEWEST_TS = HISTORY_TS[HISTORY_TS.length - 1];

/** A header-only BKH2 frame, which is all any arm here reads off a column. */
function bkh2(epochMs: number): ArrayBuffer {
  const bytes = new Uint8Array(40);
  const view = new DataView(bytes.buffer);
  bytes.set([0x42, 0x4b, 0x48, 0x32]);
  view.setUint8(4, 2);
  view.setBigUint64(12, BigInt(epochMs), true);
  view.setUint16(24, 1024, true);
  view.setUint16(32, 0, true);
  view.setUint16(38, 1, true);
  return bytes.buffer;
}

function b64(epochMs: number): string {
  return btoa(String.fromCharCode(...new Uint8Array(bkh2(epochMs))));
}

function reply(over: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    instrument: INSTRUMENT,
    tier: 3,
    tier_seconds: TIER_SECONDS,
    tick_size: TICK_SIZE,
    row_count: 1024,
    band_ticks: 1024,
    truncated: false,
    next_before: null,
    columns: HISTORY_TS.map((ts) => ({ ts, b64: b64(ts) })),
    ...over,
  };
}

/** Records what went out, and answers either at once or when an arm says so. */
class FakeClient {
  readonly sent: Record<string, unknown>[] = [];

  private readonly waiting: { resolve: (v: unknown) => void; reject: (e: unknown) => void }[] = [];

  manual = false;

  next: unknown = reply();

  request(action: string, params?: Record<string, unknown>): Promise<unknown> {
    this.sent.push({ action, ...params });
    if (!this.manual) return Promise.resolve(this.next);
    return new Promise((resolve, reject) => {
      this.waiting.push({ resolve, reject });
    });
  }

  settle(value: unknown = this.next): void {
    this.waiting.shift()?.resolve(value);
  }

  fail(error: unknown): void {
    this.waiting.shift()?.reject(error);
  }
}

/** A run of one-minute bars, so the whole plot is one region. */
function barsFrame(firstSec: number, count: number): PlotFrame {
  return plotFrame({
    slots: count,
    opens: Array.from({ length: count }, (_, i) => firstSec + i * FETCH_TF),
  });
}

async function advance(ms: number): Promise<void> {
  await vi.advanceTimersByTimeAsync(ms);
  await vi.advanceTimersByTimeAsync(0);
}

describe('useChartHeatmap, the fetch loop', () => {
  let client: FakeClient;
  let view: { current: PlotFrame | null };

  function mountFetch() {
    return mount({
      controller: fakeController(() => view.current),
      client: client as unknown as HeatmapClient,
      tfSec: FETCH_TF,
    });
  }

  beforeEach(() => {
    // rAF is stubbed by hand above, so it stays out of `toFake` or the frames
    // would be vitest's to drive rather than the arm's.
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'Date'] });
    client = new FakeClient();
    view = { current: barsFrame(0, 15) };
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('sets the period from the reply before ingesting', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(spies.period).toHaveBeenCalledWith(PERIOD_MS);
    // Left on the live 50 ms, a 64 second page reaches past the ring entirely,
    // and a clear after the ingest throws the page away again.
    expect(spies.clear.mock.invocationCallOrder[0])
      .toBeLessThan(spies.period.mock.invocationCallOrder[0]);
    expect(spies.period.mock.invocationCallOrder[0])
      .toBeLessThan(spies.ingest.mock.invocationCallOrder[0]);
  });

  it('clears before a same-period reply', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    spies.clear.mockClear();

    view.current = barsFrame(0, 10);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    // `setColumnPeriod` is a no-op on the same period, so it clears nothing on
    // the second reply and the explicit clear is the only one that can fire.
    expect(client.sent).toHaveLength(2);
    expect(spies.clear).toHaveBeenCalledTimes(1);
  });

  it('debounces', async () => {
    mountFetch();
    runFrame();
    await advance(200);
    view.current = barsFrame(0, 14);
    runFrame();
    await advance(200);
    view.current = barsFrame(0, 13);
    runFrame();

    // 400 ms and three windows: a timer that is not restarted has already fired.
    expect(client.sent).toHaveLength(0);
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);
    expect(client.sent[0].to_ms).toBe(13 * FETCH_TF * 1000);
  });

  it('keeps fetching while the frames keep coming', async () => {
    mountFetch();

    // The arm above changes the view between frames, which is the gesture the
    // debounce exists for. This one changes nothing, which is every other frame
    // the chart draws: rAF runs about every 16 ms, well inside the 250 ms
    // window, so a timer restarted per frame never reaches its own deadline and
    // the request that would fill the heatmap at mount is never made.
    for (let i = 0; i < 25; i += 1) {
      runFrame();
      await advance(16);
    }

    expect(client.sent).toHaveLength(1);
  });

  it('keeps one request in flight and refetches the newest pending window', async () => {
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    view.current = barsFrame(0, 10);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    client.settle();
    await advance(0);
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1].to_ms).toBe(600_000);
  });

  it('does not refetch a covered pan', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    view.current = barsFrame(FETCH_TF, 15);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS * 2);

    expect(client.sent).toHaveLength(1);
  });

  it('refetches when the left edge leaves coverage', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    view.current = barsFrame(-2 * FETCH_TF, 16);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1].from_ms).toBe(-120_000);
  });

  it('refetches on a quarter zoom', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    // Same left edge and a right edge still inside coverage, so the span is the
    // only clause that can fire.
    view.current = barsFrame(0, 10);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1].to_ms).toBe(600_000);
  });

  it('refetches the same window on a materially wider plot', async () => {
    // Set E item E1, the wiring half. `does not refetch a covered pan` above is
    // its control: same plot, same coverage, no request. Only the budget moves
    // here, so nothing but the budget clause can send the second one.
    view.current = plotFrame({
      slots: 15,
      opens: Array.from({ length: 15 }, (_, i) => i * FETCH_TF),
      plotW: 400,
    });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);
    expect(client.sent[0].max_columns).toBe(400);

    view.current = barsFrame(0, 15);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1]).toMatchObject({ from_ms: 0, to_ms: 900_000, max_columns: 1226 });
  });

  it('sends the pixel budget', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(columnBudget(1226, window.devicePixelRatio)).toBe(1226);
    expect(client.sent[0]).toMatchObject({
      action: 'get_heatmap_columns',
      instrument: INSTRUMENT,
      from_ms: 0,
      to_ms: 900_000,
      max_columns: 1226,
    });
  });

  it('drains the mailbox onto the grid each frame', () => {
    mountFetch();
    heatMailboxes.accept(PRODUCT, bkh2(123));
    runFrame();

    expect(spies.ingest).toHaveBeenCalledTimes(1);
    expect(spies.ingest.mock.calls[0][0].map((c) => c.ts)).toEqual([123]);

    // Drained rather than read, so a second frame ingests nothing twice.
    runFrame();
    expect(spies.ingest).toHaveBeenCalledTimes(1);
  });

  it('joins the live tail behind the reply', async () => {
    client.manual = true;
    // Wide enough that both live stamps sit inside the window being drawn: a
    // column past the right edge is dropped now, which is a different arm.
    view.current = barsFrame(0, 20);
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    // The older stamp is deliberately off the tier grid: at a multiple of the
    // period it is one of the history columns too, and its presence would say
    // nothing about which side the join kept.
    const stale = NEWEST_TS - PERIOD_MS / 2;
    heatMailboxes.accept(PRODUCT, bkh2(stale));
    heatMailboxes.accept(PRODUCT, bkh2(NEWEST_TS + PERIOD_MS));
    client.settle();
    await advance(0);

    const ingested = spies.ingest.mock.calls.at(-1)?.[0].map((c) => c.ts) ?? [];
    expect(ingested).toHaveLength(HISTORY_TS.length + 1);
    expect(ingested.slice(0, HISTORY_TS.length)).toEqual(HISTORY_TS);
    expect(ingested.at(-1)).toBe(NEWEST_TS + PERIOD_MS);
    expect(ingested).not.toContain(stale);
  });

  it('keeps the live columns that arrive during a refetch', async () => {
    // The frame clock drains the mailbox while a request is in flight, and the
    // reply then clears the engine and joins against a mailbox those frames
    // already emptied. On the FIRST fetch that loss is by design, because the
    // reply is what moves the engine off the default 50 ms grid; on every fetch
    // after it a zoom or a pan leaves a permanent hole at the live edge.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    client.settle();
    await advance(0);

    // Widened rather than narrowed, so the live stamp below stays inside the
    // window the second request draws.
    view.current = barsFrame(0, 20);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(2);

    heatMailboxes.accept(PRODUCT, bkh2(NEWEST_TS + PERIOD_MS));
    runFrame();
    client.settle();
    await advance(0);

    const ingested = spies.ingest.mock.calls.at(-1)?.[0].map((c) => c.ts) ?? [];
    expect(ingested).toContain(NEWEST_TS + PERIOD_MS);
  });

  it('joins the tail behind the reply, not in front of it', async () => {
    // M65, and the arm that reads the engine rather than the call it was made
    // with. `ingest` takes ascending ts, so a tail placed in front of the
    // history sends every history column into the backwards guard.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    client.settle();
    await advance(0);

    view.current = barsFrame(0, 20);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    heatMailboxes.accept(PRODUCT, bkh2(NEWEST_TS + PERIOD_MS));
    runFrame();
    client.settle();
    await advance(0);

    const engine = spies.ingest.mock.contexts.at(-1) as HeatmapEngine | undefined;
    expect(engine?.columnCount).toBe(HISTORY_TS.length + 1);
    expect(engine?.droppedBackwards).toBe(0);
  });

  it('does not carry the tail into the fetch after it', async () => {
    // M63. A tail that is joined and never emptied grows for as long as the
    // mount lives, at twenty columns a second while any request is in flight,
    // and every later reply re-ingests columns the ring has already moved past.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    client.settle();
    await advance(0);

    view.current = barsFrame(0, 20);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    heatMailboxes.accept(PRODUCT, bkh2(NEWEST_TS + PERIOD_MS));
    runFrame();
    client.settle();
    await advance(0);

    // Wider again rather than narrower, so the window filter cannot be what
    // keeps the stale tail out and only the emptying can.
    view.current = barsFrame(0, 30);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(3);
    client.settle();
    await advance(0);

    const ingested = spies.ingest.mock.calls.at(-1)?.[0].map((c) => c.ts) ?? [];
    expect(ingested).not.toContain(NEWEST_TS + PERIOD_MS);
  });

  it('collects the tail only while a request is in flight', async () => {
    // M64, and the bound on the tail. Between fetches nothing empties it, so
    // pushing there unconditionally grows it at twenty columns a second for as
    // long as the view stays still, and the next reply then reopens a backlog
    // from a window that is no longer the one being drawn. A column arriving
    // while a request is in flight is different in kind: it POSTDATES the
    // request, so no reply to it can carry the column.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    client.settle();
    await advance(0);

    // The view widens FIRST, so the column below is inside the window when the
    // frame drains it. Dropped by the window filter it would prove nothing
    // about where the tail is collected.
    view.current = barsFrame(0, 20);
    heatMailboxes.accept(PRODUCT, bkh2(NEWEST_TS + PERIOD_MS));
    runFrame();

    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(2);
    client.settle();
    await advance(0);

    const ingested = spies.ingest.mock.calls.at(-1)?.[0].map((c) => c.ts) ?? [];
    expect(ingested).toEqual(HISTORY_TS);
  });

  it('ignores a reply after unmount', async () => {
    client.manual = true;
    const { unmount } = mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    unmount();
    spies.ingest.mockClear();
    client.settle();
    await advance(0);

    expect(spies.ingest).not.toHaveBeenCalled();
  });

  it('backs off after an error', async () => {
    vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    client.fail(new Error('history is down'));
    await advance(0);

    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    await advance(FETCH_ERROR_BACKOFF_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(2);
  });

  it('does not ingest a reply whose tick size disagrees', async () => {
    // D2. The comparison ran AFTER the clear and the ingest, so a reply whose
    // rows are in other units was already drawn: facts at 0.25 against a reply
    // at 0.10 puts the band off the texture and the pane goes blank.
    vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    client.next = reply({ tick_size: 0.25 });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    await advance(0);

    expect(client.sent).toHaveLength(1);
    expect(spies.clear).not.toHaveBeenCalled();
    expect(spies.ingest).not.toHaveBeenCalled();
  });

  it('backs off after a tick size mismatch', async () => {
    // Refusing the reply leaves coverage null, which the frame clock reads as
    // uncovered and retries four times a second. A mismatch is a server defect,
    // so it takes the same cooldown an outright failure does.
    vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    client.next = reply({ tick_size: 0.25 });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    await advance(0);

    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    await advance(FETCH_ERROR_BACKOFF_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(2);
  });

  it('refetches after a frame gap', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    // A hidden tab stops rAF, the mailbox drops what it cannot hold, and the
    // ring comes back with a hole no coverage arithmetic would notice.
    await advance(3 * PERIOD_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
  });

  it('invalidates coverage on a gap shorter than two periods', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    // 100 s at a 64 s tier is under two periods and still crosses two bucket
    // boundaries, so a whole bucket is lost while coverage reads intact. Any
    // gap longer than a single period can straddle two boundaries.
    await advance(100_000);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
  });

  it('holds coverage across a gap of exactly one period', async () => {
    // The control on the arm above, and the one a `>=` threshold fails: a frame
    // exactly one period late has crossed one boundary, which is the ordinary
    // case at a coarse tier and not a reason to refetch.
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    runFrame();
    await advance(PERIOD_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(1);
  });

  it('advances coverage with live columns', async () => {
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    heatMailboxes.accept(PRODUCT, bkh2(18 * PERIOD_MS));
    view.current = barsFrame(5 * FETCH_TF, 15);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    // The right edge is past the reply's newest column and inside what the live
    // drain has since added, so only a coverage that grew keeps this quiet.
    expect(client.sent).toHaveLength(1);
  });

  it('does not retry a window the store has nothing for', async () => {
    // The store is empty before it was switched on, and for any window whose
    // session was never recorded. Coverage taken from the newest COLUMN cannot
    // describe a reply that carried none, so the right-edge clause stays true
    // and the frame clock asks four times a second for what does not exist.
    client.next = reply({ columns: [] });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(1);
  });

  it('still reads its edges after an empty reply', async () => {
    // The control on the arm above: asking again is wrong, and going deaf is a
    // different wrong. A pan clean out of the window still has to fetch.
    client.next = reply({ columns: [] });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    view.current = barsFrame(-15 * FETCH_TF, 15);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1].from_ms).toBe(-900_000);
  });

  it('does not re-ask for a window the reply fell short of', async () => {
    // F1. `to_ms` is the developing bar's CLOSE, so the newest stored column is
    // behind it by up to a whole bar, which at any tier finer than the
    // timeframe is more than the one period of slack the policy grants.
    // Coverage read off the reply therefore never satisfies the request that
    // produced it, and the frame clock repeats that request four times a
    // second, clearing and refilling the ring on each one.
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    client.next = reply({
      columns: HISTORY_TS.slice(0, -3).map((ts) => ({ ts, b64: b64(ts) })),
    });
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(1);
    // Silence is the assertion. The backstop below would hold the count at one
    // on its own, so an arm reading only the count passes on a coverage that
    // never satisfies its request and merely gets refused.
    expect(warn).not.toHaveBeenCalled();
  });

  it('does not join a live column past the window it fetched', async () => {
    // The same one-sided filter as the frame drain, at the other drain site.
    // `fetchOnce` empties the mailbox itself, so a column that arrived between
    // the request and its reply has passed no window check at all, and joining
    // it puts the ring ahead of the coverage the reply is about to set.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    heatMailboxes.accept(PRODUCT, bkh2(900_001));
    client.settle();
    await advance(0);

    const joined = (spies.ingest.mock.calls.at(-1)?.[0] ?? []).map((c) => c.ts);
    expect(joined).toEqual(HISTORY_TS);
  });

  it('joins a live column at the edge of the window it fetched', async () => {
    // The boundary control on the arm above, on the edge rather than inside it.
    client.manual = true;
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    heatMailboxes.accept(PRODUCT, bkh2(900_000));
    client.settle();
    await advance(0);

    const joined = (spies.ingest.mock.calls.at(-1)?.[0] ?? []).map((c) => c.ts);
    expect(joined).toEqual([...HISTORY_TS, 900_000]);
  });

  it('refetches a right edge past coverage by more than a period', async () => {
    // The control on the arm above, and the one that separates the fix from a
    // coverage padded by a period: 1,020,000 is past 900,000 by more than one
    // 64 s period and short of 964,000 by less than one, so a padded coverage
    // reads it as covered and the window is redrawn against nothing.
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    view.current = barsFrame(0, 17);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(2);
    expect(client.sent[1].to_ms).toBe(1_020_000);
  });

  it('does not ingest a live column past the window being drawn', () => {
    // F4. The ring holds the window being drawn, so a column newer than its
    // right edge belongs to a view nobody is looking at.
    mountFetch();
    heatMailboxes.accept(PRODUCT, bkh2(900_001));
    runFrame();

    expect(spies.ingest).not.toHaveBeenCalled();
  });

  it('ingests nothing into a frame with no bars to draw', () => {
    // Found by a surviving mutant. A plot with no visible bars gives no runs
    // and so no window, which the chart hands back while a product switch
    // reloads. There is nothing for a column to be inside, so the guard cannot
    // be folded into the filter as a null that passes everything: that ingests
    // into a ring nobody is drawing, which is what the filter exists to stop.
    view.current = plotFrame({ opens: [], slots: 0 });
    mountFetch();
    heatMailboxes.accept(PRODUCT, bkh2(900_000));
    runFrame();

    expect(spies.ingest).not.toHaveBeenCalled();
  });

  it('ingests a live column at the window edge', () => {
    // The boundary control, deliberately ON the edge rather than inside it, so
    // the comparison cannot be tightened without an arm noticing.
    mountFetch();
    heatMailboxes.accept(PRODUCT, bkh2(900_000));
    runFrame();

    expect(spies.ingest.mock.calls[0][0].map((c) => c.ts)).toEqual([900_000]);
  });

  it('does not let a live column off the window evict what it drew', async () => {
    // The visible half of F4, and the reason the filter is not just a coverage
    // repair. A column a ring's width past the view reaches `ring.write`'s
    // wipe branch, so panning back through yesterday blanks the pane outright.
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    const engine = spies.ingest.mock.contexts.at(-1) as HeatmapEngine;
    expect(engine.columnCount).toBe(HISTORY_TS.length);

    heatMailboxes.accept(PRODUCT, bkh2((RING_CAPACITY + 20) * PERIOD_MS));
    runFrame();

    expect(engine.columnCount).toBe(HISTORY_TS.length);
  });

  it('asks once for a window the ring cannot hold, then stops', async () => {
    // The third path to the same loop, and the one neither blocker explains.
    // 2,600 one-minute bars is 43.3 hours and the ring is 2,400 columns of the
    // 64 s tier, which is 42.7, so coverage read off the ring is CORRECT and
    // permanently short of its own request. No further request can fix that,
    // and the same shape arrives on any span past 171 hours through
    // `select_tier`'s largest-tier fallback and the pager behind it.
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    view.current = barsFrame(0, 2600);
    mountFetch();
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);

    heatMailboxes.accept(PRODUCT, bkh2(2410 * PERIOD_MS));
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(client.sent).toHaveLength(1);
    expect(warn).toHaveBeenCalledTimes(1);
  });
});

describe('useChartHeatmap, the style', () => {
  it('hands the engine the style before it draws', () => {
    // Per frame and ahead of the draw, because the uniforms the style resolves
    // to are uploaded by `draw` itself: set after it, a palette change would
    // paint one frame late for as long as the view keeps moving.
    mount({
      controller: fakeController(() => plotFrame()),
      settings: { ...HEATMAP_DEFAULTS, palette: 'viridis', filterPercent: 80 },
    });
    runFrame();

    expect(spies.style).toHaveBeenCalledWith({
      palette: 'viridis',
      lightMode: false,
      filter: null,
      exposure: 1,
      gamma: 1,
    });
    expect(spies.style.mock.invocationCallOrder[0])
      .toBeLessThan(spies.draw.mock.invocationCallOrder[0]);
  });

  it('carries the threshold for the unit in force', () => {
    // Both thresholds are kept in the store so switching units does not lose
    // the other one, which is exactly why the wrong one can be sent.
    mount({
      controller: fakeController(() => plotFrame()),
      settings: {
        ...HEATMAP_DEFAULTS,
        volumeFilter: true,
        filterUnit: 'contracts',
        filterPercent: 20,
        filterContracts: 250,
      },
    });
    runFrame();

    expect(spies.style).toHaveBeenCalledWith({
      palette: 'thermal',
      lightMode: false,
      filter: { unit: 'contracts', level: 250 },
      exposure: 1,
      gamma: 1,
    });
  });

  it('sends light mode through', () => {
    mount({
      controller: fakeController(() => plotFrame()),
      settings: { ...HEATMAP_DEFAULTS, lightMode: true },
    });
    runFrame();

    expect(spies.style.mock.calls[0][0].lightMode).toBe(true);
  });
});

describe('useChartHeatmap, a settings change', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'Date'] });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('repaints without tearing the mount down', async () => {
    // The whole reason `settings` is held in a ref. In the dependency list it
    // would unmount the canvas, dispose the GL context and refetch the entire
    // history every time somebody dragged the threshold slider.
    const client = new FakeClient();
    const props: HostProps = {
      controller: fakeController(() => barsFrame(0, 15)),
      client: client as unknown as HeatmapClient,
      tfSec: FETCH_TF,
      settings: HEATMAP_DEFAULTS,
    };
    const { wrap, rerender } = mount(props);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);
    expect(client.sent).toHaveLength(1);
    const canvas = wrap.firstElementChild;

    rerender(<Host {...props} settings={{ ...HEATMAP_DEFAULTS, palette: 'grey' }} />);
    runFrame();
    await advance(FETCH_DEBOUNCE_MS);

    expect(wrap.firstElementChild).toBe(canvas);
    expect(spies.dispose).not.toHaveBeenCalled();
    expect(client.sent).toHaveLength(1);
    expect(spies.style.mock.calls.at(-1)?.[0]).toEqual({
      palette: 'grey',
      lightMode: false,
      filter: null,
      exposure: 1,
      gamma: 1,
    });
  });
});

describe('useChartHeatmap, the hover readout', () => {
  const HOVER: ProductHeatmapSettings = { ...HEATMAP_DEFAULTS, hoverInfo: true };
  const REGIONS = heatRegions(plotFrame(), TF_SEC);
  /** One tick wide, so the band clause stays out of the arms that are not about it. */
  const SAMPLE = { price: 2445.3, bid: 12, ask: 143, binLo: 2445.3, binHi: 2445.3 };

  /** jsdom carries no `PointerEvent`, and only `clientX`/`clientY` are read. */
  function hover(wrap: HTMLDivElement, clientX: number, clientY: number): void {
    wrap.dispatchEvent(new MouseEvent('pointermove', { clientX, clientY, bubbles: true }));
  }

  function mountHover(settings: ProductHeatmapSettings = HOVER) {
    const view = mount({ controller: fakeController(() => plotFrame()), settings });
    runFrame();
    return { ...view, info: view.wrap.querySelector('#heatinfo') as HTMLElement };
  }

  it('starts down, before any pointer has moved', () => {
    // Nothing has been sampled yet, so a card up at mount is an empty bordered
    // box sitting over the candles until the first hover.
    const { info } = mountHover();

    expect(info.hidden).toBe(true);
    expect(info.textContent).toBe('');
  });

  it('names the level under the pointer', () => {
    // Midway across the first run is the middle of its time window. The y is a
    // QUARTER down deliberately: on a 556 px pane spanning 2440 to 2450.5 the
    // midpoint reads the same whether the price axis is inverted or not.
    spies.sample.mockReturnValue(SAMPLE);
    const { wrap, info } = mountHover();

    hover(wrap, (REGIONS[0].x0 + REGIONS[0].x1) / 2, 139);

    expect(spies.sample.mock.calls[0][0]).toBeCloseTo(450_000, 6);
    expect(spies.sample.mock.calls[0][1]).toBeCloseTo(2447.875, 9);
    expect(info.hidden).toBe(false);
    expect(info.textContent).toBe('2445.3  ask 143');
  });

  it('reads the run the pointer is in, not the first', () => {
    // The chart's x is bar-index based, so time is linear only inside a run.
    // Reading the pointer against run 0 would name a time in the CME break.
    spies.sample.mockReturnValue(SAMPLE);
    const { wrap } = mountHover();

    hover(wrap, REGIONS[1].x0 + (REGIONS[1].x1 - REGIONS[1].x0) / 4, 278);

    expect(spies.sample.mock.calls[0][0]).toBeCloseTo(1_950_000, 6);
  });

  it('hands the padded last run its holdFromMs, and the first run none (D629)', () => {
    // With a right-edge gap the last run carries the open of its newest bar, so the
    // readout can read the held column over the gap. Another run must pass nothing.
    spies.sample.mockReturnValue(SAMPLE);
    const view = mount({ controller: fakeController(() => plotFrame({ slots: 9 })), settings: HOVER });
    runFrame();
    const padded = heatRegions(plotFrame({ slots: 9 }), TF_SEC);

    hover(view.wrap, (padded[1].x0 + padded[1].x1) / 2, 139);
    hover(view.wrap, (padded[0].x0 + padded[0].x1) / 2, 139);

    expect(spies.sample.mock.calls[0][2], 'holdFromMs over the padded last run').toBe(2_100_000);
    expect(spies.sample.mock.calls[1][2], 'holdFromMs over the first run').toBeUndefined();
  });

  it('prints the bin extent when the bin is wider than a tick', () => {
    // The whole point of the readout under a bin: the price named is one tick
    // inside a band, and without the band the trader reads it as the band.
    spies.sample.mockReturnValue({ price: 2445.3, bid: 300, ask: 143, binLo: 2445.0, binHi: 2445.9 });
    const { wrap, info } = mountHover();

    hover(wrap, 100, 278);

    expect(info.textContent).toBe('2445.3  bid 300 (2445.0-2445.9)');
  });

  it('places the card clear of the pointer', () => {
    // `top` carries the pad, because the readout hangs off the wrap and the
    // engine canvas starts at `padT` inside it.
    spies.sample.mockReturnValue(SAMPLE);
    const { wrap, info } = mountHover();

    hover(wrap, 100, 278);

    expect(info.style.left).toBe('112px');
    expect(info.style.top).toBe('308px');
  });

  it('hides on leave', () => {
    spies.sample.mockReturnValue(SAMPLE);
    const { wrap, info } = mountHover();
    hover(wrap, 100, 278);
    expect(info.hidden).toBe(false);

    wrap.dispatchEvent(new MouseEvent('pointerleave'));

    expect(info.hidden).toBe(true);
  });

  it('asks the engine nothing while hover info is off', () => {
    const { wrap, info } = mountHover(HEATMAP_DEFAULTS);

    hover(wrap, 100, 278);

    expect(spies.sample).not.toHaveBeenCalled();
    expect(info.hidden).toBe(true);
  });

  it('hides where the engine has no sample', () => {
    // An empty bin, a column that never arrived, or a pointer off the ring.
    // Shown first, so this is the card being taken DOWN rather than one that was
    // never up: a card left standing keeps naming a price nothing is at.
    spies.sample.mockReturnValueOnce(SAMPLE);
    spies.sample.mockReturnValue(null);
    const { wrap, info } = mountHover();
    hover(wrap, 100, 278);
    expect(info.hidden).toBe(false);

    hover(wrap, 120, 278);

    expect(spies.sample).toHaveBeenCalledTimes(2);
    expect(info.hidden).toBe(true);
  });

  it('asks nothing past the last run', () => {
    // Shown first, for the same reason as the arm above: the pointer leaving the
    // last run to the right is the ordinary way off the plot.
    spies.sample.mockReturnValue(SAMPLE);
    const { wrap, info } = mountHover();
    hover(wrap, 100, 278);
    spies.sample.mockClear();

    hover(wrap, 1300, 278);

    expect(spies.sample).not.toHaveBeenCalled();
    expect(info.hidden).toBe(true);
  });

  it('takes the readout down with the mount', () => {
    // React removes the wrap either way, so the assertion is on the wrap's own
    // subtree rather than on whether the div is still in a document.
    const { wrap, unmount } = mountHover();
    expect(wrap.querySelector('#heatinfo')).not.toBeNull();

    unmount();

    expect(wrap.querySelector('#heatinfo')).toBeNull();
  });
});

describe('useChartHeatmap, the liveness report', () => {
  /*
   * `ChartPage` gates "hide candles" on this, so it has to read false on every
   * path that paints nothing, not only on a refused context. jsdom has no WebGL2
   * and gives the refusal for free; the other arms stub the getter true so the
   * mount condition under test is the only thing moving.
   */
  it('reports not live while the canvas has no WebGL2 context', () => {
    const { wrap } = mount({ controller: fakeController(() => plotFrame()) });

    expect(wrap.dataset.live).toBe('false');
  });

  it('reports live once the engine holds a context', () => {
    vi.spyOn(HeatmapEngine.prototype, 'hasContext', 'get').mockReturnValue(true);

    const { wrap } = mount({ controller: fakeController(() => plotFrame()) });

    expect(wrap.dataset.live).toBe('true');
  });

  it('reports not live while the heatmap is switched off', () => {
    vi.spyOn(HeatmapEngine.prototype, 'hasContext', 'get').mockReturnValue(true);

    const { wrap } = mount({
      controller: fakeController(() => plotFrame()),
      enabled: false,
    });

    expect(wrap.dataset.live).toBe('false');
  });

  it('reports not live until the product facts carry a tick size', () => {
    vi.spyOn(HeatmapEngine.prototype, 'hasContext', 'get').mockReturnValue(true);

    const { wrap } = mount({
      controller: fakeController(() => plotFrame()),
      tickSize: null,
    });

    expect(wrap.dataset.live).toBe('false');
  });

  it('goes back to not live when the product facts go away', () => {
    // The arm above starts at false, so it passes whether or not the second
    // guard puts the flag down: only a mount that WAS live can see that. A
    // product switch clears the facts for a frame, and the map is dark for it.
    vi.spyOn(HeatmapEngine.prototype, 'hasContext', 'get').mockReturnValue(true);
    const { wrap, rerender } = mount({ controller: fakeController(() => plotFrame()) });
    expect(wrap.dataset.live).toBe('true');

    rerender(<Host controller={fakeController(() => plotFrame())} tickSize={null} />);

    expect(wrap.dataset.live).toBe('false');
  });

  it('goes back to not live when the heatmap is switched off again', () => {
    // The unmount path. Nothing sets the flag down in cleanup, so a stale true
    // here would hide the candles for as long as the page stays open.
    vi.spyOn(HeatmapEngine.prototype, 'hasContext', 'get').mockReturnValue(true);
    const { wrap, rerender } = mount({ controller: fakeController(() => plotFrame()) });
    expect(wrap.dataset.live).toBe('true');

    rerender(<Host controller={fakeController(() => plotFrame())} enabled={false} />);

    expect(wrap.dataset.live).toBe('false');
  });
});
