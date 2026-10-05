/**
 * ChartEngine — the custom canvas chart engine (D22). A TYPED PORT of the mockup
 * `<script>` renderer: `view={off,cnt}` index-based viewport, ONE immediate-mode
 * `draw()` pass, DPR-aware, tokens re-read via `getComputedStyle` per draw,
 * session shading, recessive grid + the banded right chrome (`bands()`), NY-time
 * x-axis via `Intl`, candles/line + gradient fill, crosshair with dashed lines +
 * axis time/price chips, level-label gutter with collision push (off-range culled;
 * price-chip exclusion band), last-price chip.
 *
 * The mockup redraws synchronously per event; production coalesces to ≤1 draw per
 * frame via `RafScheduler` (the hard perf gate). ALL render internals live here —
 * React sees declarative props only (§0 lesson). StrictMode-idempotent: every
 * listener/observer is attached in the constructor and removed in `destroy()`.
 *
 * Overlays draw onto THIS canvas inside the single pass (a second synced canvas
 * is FORBIDDEN — v1 hybrid bug class). P4a ships the reference levels overlay +
 * the `registerOverlay` seam that P4b populates.
 */

import type { SessionSpec } from '../../../types/hello';
import { computeYRange, axisStampFormatter, axisStampSample, axisTimeFormatter, isMajorRow, paneMaps, priceRows, rowStep, sessionBandLabel, sessionBands, visibleTsBounds, AXIS_LABEL_GAP } from './axes';
import { bands as layoutBands, type Bands } from './bands';
import { drawLargeTrades, drawLevelLines } from './levelsOverlay';
import { drawProfileBand, drawProfileTags } from './profileBand';
import { drawRestingBand } from './restingBand';
import { pickBand } from '../overlays/bandIndex';
import { pickHit } from '../overlays/hitIndex';
import type { Rect } from '../cardPlacement';
import { RafScheduler, type RafLike } from './scheduler';
import { mix, readTokens } from './tokens';
import { clampView, isAtLive, viewLive } from './view';
import {
  defaultOverlayFlags,
  FS_MAP,
  type ChartType,
  type CursorMode,
  type DrawContext,
  type GutterItem,
  type HistoryState,
  type BandEntry,
  type HitContext,
  type HoverHit,
  type LevelsData,
  type MarkHit,
  type MinuteBar,
  type Overlay,
  type PlotFrame,
  type PointerClient,
  type OverlayFlags,
  type ViewState,
  type VisibleRange,
  type WheelMode,
} from './types';

/** Geometry constants (mockup — do NOT reconcile with the 128px DOM gutter div). */
export const PAD_T = 18;
/** 29, not the mockup's 26: 26 is one row short of stacking the news tablet and the chip (O3). */
export const PAD_B = 29;

/**
 * The crosshair time chip's row within the bottom axis band, as an offset from the band's
 * top edge and a height.
 *
 * Named and exported because the band is shared: the news tablet (`BAND_ROW` in
 * `overlays/pins.ts`) draws into the same strip from a different module, and nothing in
 * either file can see the other's arithmetic. `ChartEngine.test.ts` holds the two against
 * `PAD_B` so an overlap is a failing test rather than a rendering someone has to notice.
 */
export const TIME_CHIP_ROW = { offset: 14, height: 15 } as const;

/**
 * The legibility floor one price row must keep (GD12,
 * `docs/chart-gutter-redesign-plan.md` section 6.4). The ruled floor is 16 px, and at the
 * default text step that is exactly what this returns, so the ruled behaviour and the
 * golden fixture are untouched by the scaling clause. At `l` it is 17 and at `xl` 18.5,
 * which keeps a 12.5 px glyph from filling its own row; at `xs` and `s` the 16 still
 * binds, correctly, because 16 px is a floor and not a proportion.
 *
 * Read off the document the same way `draw()` reads it, rather than held as state, because
 * the text step is a global attribute and the engine re-reads it per draw.
 */
function rowMinPx(): number {
  const chtext = (document.documentElement.dataset.chtext ?? 'm') as keyof typeof FS_MAP;
  return Math.max(16, (FS_MAP[chtext] ?? 9.5) + 6);
}

/** Empty right-edge margin (in bar-slots) between the newest bar and the price
 *  gutter when the newest bar is the rightmost visible one (live-following). The
 *  x-layout, crosshair mapping, and drag-pan all divide the plot by these slots. */
const RIGHT_EDGE_SLOTS = 4;
/** Pixel floor for the right-edge gap — keeps it visible on dense views (1M). */
const RIGHT_EDGE_MIN_PX = 28;
// One gap slot per nine bars is 10% of the plot (D629).
const SHIFT_BARS_PER_GAP_SLOT = 9;

/** flash ring lifetime (§2.5 `flashAt`, P6 Locate). */
const FLASH_MS = 1200;

export interface ChartEngineOptions {
  canvas: HTMLCanvasElement;
  /** the size-defining wrapper (`#chartwrap`). */
  wrap: HTMLElement;
  /** the DOM level-label gutter (`#lvl-gutter`). */
  gutter: HTMLElement;
  /** injectable rAF (tests). */
  raf?: RafLike;
}

type OhlcSink = (bar: MinuteBar | null) => void;
/** MH6b: the mark under the pointer, or null for "nothing there". */
export type MarkerInfoSink = (hit: HoverHit | null) => void;
type VisibleRangeListener = (r: VisibleRange) => void;

/**
 * Whether two published payloads carry the same rows.
 *
 * By reference, which is what a producer holding its rows across draws gives. The band
 * mark is the exception: its payload is a GROUP the draw function rebuilds
 * every frame around members that are themselves stable, so one level of element
 * identity is the whole of the difference, and it is the level the groups are built at.
 */
function sameMark(a: HoverHit['mark'] | undefined, b: HoverHit['mark'] | undefined): boolean {
  if (a === b) return true;
  if (!Array.isArray(a) || !Array.isArray(b)) return false;
  return a.length === b.length && a.every((m, i) => m === b[i]);
}

export interface Affordances {
  jumpLiveEl?: HTMLElement | null;
  histPillEl?: HTMLElement | null;
  onJumpLive?: () => void;
}

export class ChartEngine {
  private readonly canvas: HTMLCanvasElement;
  private readonly wrap: HTMLElement;
  private readonly gutter: HTMLElement;
  private readonly scheduler: RafScheduler;
  private readonly raf: RafLike;

  // -- render state (NEVER in React) --------------------------------------
  private bars: MinuteBar[] = [];
  private view: ViewState = { off: 0, cnt: 0 };
  private chartType: ChartType = 'candles';
  private cursorMode: CursorMode = 'cross';
  private wheelMode: WheelMode = 'zoom';
  /** Defaults ON to match `CHART_DEFAULTS.markerInfo`; the engine is constructed before
   *  the store's value reaches it, and a default of OFF would drop the first frame's index. */
  private markerInfo = true;
  private sessions: readonly SessionSpec[] = [];
  /** per-session shading gate (P4b sessions gear); null = all sessions shaded. */
  private sessionEnabled: Record<string, boolean> | null = null;
  private levels: LevelsData | null = null;
  private ov: OverlayFlags = defaultOverlayFlags();
  /** MARKET CLOSED watermark gate (round-4 FIX 6) — same closed signal as the
   *  status dot / killzone chip, fed via `setMarketClosed`. */
  private marketClosed = false;
  /** Draw gate (P3 giant-candle suppression): the pane renders the empty-pane path
   *  until a HISTORY seed lands, even if live ticks have already accrued bars. Starts
   *  unseeded (kills the flash on hard reload / product switch); the controller flips
   *  it true on `replaceMinuteHistory` / `rehydrateMinuteHistory` / `replaceDailyHistory`
   *  and false on `resetForProduct`. */
  private seeded = false;
  /** D500: the candles / line + fill come off so the heatmap behind them is readable.
   *  Only that layer; the last-price line, the crosshair and every overlay still draw. */
  private priceHidden = false;
  /** D628: the heatmap is painting behind this canvas, so the session veil comes off. */
  private heatmapShown = false;
  /** D629: the toolbar's chart shift. Widens the right-edge gap; never moves `view.cnt`. */
  private chartShift = false;
  private decimals = 2;
  /** The product's tick, from the HELLO facts. `0` means it has not arrived yet, which
   *  `rowStep` reads as "use the unfiltered ruled ladder" and which therefore behaves like
   *  NQ until the payload lands. */
  private tickSize = 0;
  /** Last chrome written to `--chart-chrome`; -1 forces the first write. */
  private publishedChrome = -1;
  private historyState: HistoryState = 'idle';
  private hoverI = -1;
  private hoverY = -1;
  // -- drag-to-pan state (time pan; y stays autoscaled) -------------------
  private dragging = false;
  private dragPointerId: number | null = null;
  private dragStartX = 0;
  private dragStartOff = 0;
  /** on-screen bar-slot width (px) captured at press → drift-free absolute pan. */
  private dragSlotPx = 1;
  /** debounce for the "past the left edge" older-history intent (once per crossing). */
  private dragEmittedOlder = false;
  // -- pointer client (drawing layer, spec §5) — consulted BEFORE a pan starts --
  private pointerClient: PointerClient | null = null;
  private clientOwnsPointer = false;
  private clientPointerId: number | null = null;
  private flash: { index: number; start: number } | null = null;
  /** Handle of the in-flight flash-animation rAF (tracked so it can be cancelled
   *  on `destroy()` and superseded by a repeat `flashAt` — no stacked chains). */
  private flashRaf: number | null = null;
  private readonly overlays: Overlay[] = [];
  /** The LAST frame's mark hit index (MH1b). Retained past the pass because a pointer
   *  move does not happen inside one; emptied at the top of every draw, including the
   *  ones that bail early, so a dead frame leaves nothing hittable behind. */
  private readonly hits: MarkHit[] = [];
  /** The band tier's half of the same index (MH7). Named for the hits and not for the
   *  layout: `this.bands` would read as `layoutBands`, which is a different thing. */
  private readonly bandHits: BandEntry[] = [];

  // -- sinks --------------------------------------------------------------
  private ohlcSink: OhlcSink | null = null;
  private markerInfoSink: MarkerInfoSink | null = null;
  /** Newest pointer position in canvas CSS pixels, resolved at most once per frame. */
  private markerPtX = 0;
  private markerPtY = 0;
  /** Handle of the booked resolve, or null when none is in flight. A handle rather
   *  than a flag because two of the five clear sites can only stop a queued resolve by
   *  cancelling it (F2); `flashRaf` is the same pattern. */
  private markerHoverRaf: number | null = null;
  /** Whether the sink is currently holding a mark. Gates the clears, so a press or a
   *  leave with no card up stays silent — which is what the suppression arms read. */
  private markerShown = false;
  /** The answer the sink is holding, or `undefined` before the first publish. */
  private markerLast: HoverHit | null | undefined = undefined;
  private readonly rangeListeners = new Set<VisibleRangeListener>();
  /** Fired ONLY on an explicit user gesture past the loaded left edge — a wheel
   *  pan-left/zoom-out (`handleWheel`) or a drag-pan into the edge (`handlePointerMove`);
   *  never from draws/hydration/setView/applyLiveView (no auto-paging). */
  private readonly olderIntentListeners = new Set<() => void>();
  private affordances: Affordances = {};

  // -- lifecycle ----------------------------------------------------------
  private readonly ro: ResizeObserver;
  private readonly mo: MutationObserver;
  private readonly onMouseMove: (e: MouseEvent) => void;
  private readonly onWheel: (e: WheelEvent) => void;
  private readonly onMouseLeave: () => void;
  private readonly onPointerDown: (e: PointerEvent) => void;
  private readonly onPointerMove: (e: PointerEvent) => void;
  private readonly onPointerUp: (e: PointerEvent) => void;
  private readonly onJumpLiveClick: () => void;
  private disposed = false;

  constructor(opts: ChartEngineOptions) {
    this.canvas = opts.canvas;
    this.wrap = opts.wrap;
    this.gutter = opts.gutter;
    this.raf = opts.raf ?? {
      request: (cb) => requestAnimationFrame(cb),
      cancel: (h) => {
        cancelAnimationFrame(h);
      },
    };
    // Pass a fresh closure (not a bound method) so tests can spy on `draw`.
    this.scheduler = new RafScheduler(() => this.draw(), this.raf);

    this.onMouseMove = (e) => this.handleMouseMove(e);
    this.onWheel = (e) => this.handleWheel(e);
    this.onMouseLeave = () => {
      this.hoverI = -1;
      this.hoverY = -1;
      // Synchronous, not queued: the pointer is already gone, and a card that outlives
      // it by a frame is the one left stuck to the edge of the plot.
      this.clearMarkerInfo();
      this.invalidate();
    };
    this.onPointerDown = (e) => this.handlePointerDown(e);
    this.onPointerMove = (e) => this.handlePointerMove(e);
    this.onPointerUp = (e) => this.handlePointerUp(e);
    this.onJumpLiveClick = () => this.affordances.onJumpLive?.();

    this.canvas.addEventListener('mousemove', this.onMouseMove);
    this.canvas.addEventListener('wheel', this.onWheel, { passive: false });
    this.canvas.addEventListener('mouseleave', this.onMouseLeave);
    // Drag-to-pan (mouse + single-finger touch) via pointer events. `touch-action:
    // none` lets a single-finger drag pan instead of scrolling the page.
    this.canvas.addEventListener('pointerdown', this.onPointerDown);
    this.canvas.addEventListener('pointermove', this.onPointerMove);
    this.canvas.addEventListener('pointerup', this.onPointerUp);
    this.canvas.addEventListener('pointercancel', this.onPointerUp);
    this.canvas.style.touchAction = 'none';

    this.ro = new ResizeObserver(() => this.scheduler.flush());
    this.ro.observe(this.wrap);

    // Redraw on theme/accent/chart-text attribute flips (tokens + FS re-read).
    this.mo = new MutationObserver(() => this.invalidate());
    this.mo.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme', 'data-accent', 'data-updown', 'data-chtext'],
    });

    this.invalidate();
  }

  /* -- declarative setters (each schedules ONE coalesced draw) ------------- */

  /** Replace the aggregated buffer reference (TF/product switch). */
  setBars(bars: MinuteBar[]): void {
    this.bars = bars;
    this.invalidate();
  }

  /** The live buffer the engine reads (controller mutates it in place on ticks). */
  getBars(): MinuteBar[] {
    return this.bars;
  }

  setView(view: ViewState): void {
    const clamped = clampView(view, this.bars.length);
    // If the buffer is re-based under an in-flight drag (scroll-back prepend /
    // reconnect re-hydrate shift `off` by the bars added), re-anchor the drag's
    // start offset by the same delta. Otherwise the next pointermove recomputes
    // `off` from the stale pre-prepend anchor and teleports the view back to the
    // old index space (older-history teleport; FIX 2 scroll-back-detector contract).
    if (this.dragging) this.dragStartOff += clamped.off - this.view.off;
    this.view = clamped;
    this.invalidate();
    this.emitVisibleRange();
  }

  getView(): ViewState {
    return this.view;
  }

  /** Re-apply the live view (mockup `viewLive`, §4.9 return-to-live). */
  applyLiveView(): void {
    this.view = viewLive(this.bars.length);
    this.invalidate();
    this.emitVisibleRange();
  }

  setChartType(t: ChartType): void {
    this.chartType = t;
    this.invalidate();
  }

  setCursorMode(m: CursorMode): void {
    this.cursorMode = m;
    if (m !== 'cross') this.hoverI = -1;
    this.invalidate();
  }

  setWheelMode(m: WheelMode): void {
    this.wheelMode = m;
  }

  /** Marker info on hover (MH6, D453). Off means the draw pass offers overlays no way
   *  to push, so the index is not built rather than built and ignored. */
  setMarkerInfo(on: boolean): void {
    this.markerInfo = on;
    if (!on) this.clearMarkerInfo();
    this.invalidate();
  }

  setSessions(sessions: readonly SessionSpec[]): void {
    this.sessions = sessions;
    this.invalidate();
  }

  /** Per-session shading gate (P4b sessions gear); `null` shades every session. */
  setSessionEnabled(map: Record<string, boolean> | null): void {
    this.sessionEnabled = map;
    this.invalidate();
  }

  setLevels(levels: LevelsData | null): void {
    this.levels = levels;
    this.invalidate();
  }

  setOverlayFlags(ov: OverlayFlags): void {
    this.ov = ov;
    this.invalidate();
  }

  /** Market-closed watermark gate (round-4 FIX 6) — mirrors the flag setters. */
  setMarketClosed(closed: boolean): void {
    this.marketClosed = closed;
    this.invalidate();
  }

  /** Draw gate (P3): unseeded → the empty-pane path even with bars in the buffer;
   *  the first history seed lets the merged buffer paint at once. */
  setSeeded(seeded: boolean): void {
    this.seeded = seeded;
    this.invalidate();
  }

  setDecimals(decimals: number): void {
    this.decimals = decimals;
    this.invalidate();
  }

  setTickSize(v: number): void {
    this.tickSize = v;
    this.invalidate();
  }

  /** D500: hide the price layer alone, so the heatmap behind it is readable. */
  setPriceHidden(hidden: boolean): void {
    this.priceHidden = hidden;
    this.invalidate();
  }

  /** D628: session shading keeps its labels and drops its fill while the heatmap paints. */
  setHeatmapShown(shown: boolean): void {
    this.heatmapShown = shown;
    this.invalidate();
  }

  /** D629: with the shift on, the gap right of the newest bar is a tenth of the plot at least. */
  setChartShift(on: boolean): void {
    this.chartShift = on;
    this.invalidate();
  }

  setHistoryState(s: HistoryState): void {
    this.historyState = s;
    this.syncAffordances();
  }

  setOhlcSink(fn: OhlcSink | null): void {
    this.ohlcSink = fn;
  }

  /** MH6b: where the marker info card is fed from, mirroring `setOhlcSink`. The
   *  engine resolves the hit and hands it over; WHAT the card says, and the
   *  suppressions that need store knowledge (an armed drawing tool, Escape), belong
   *  to the hook that installs this. */
  setMarkerInfoSink(fn: MarkerInfoSink | null): void {
    this.markerInfoSink = fn;
  }

  attachAffordances(a: Affordances): void {
    if (this.affordances.jumpLiveEl && this.affordances.jumpLiveEl !== a.jumpLiveEl) {
      this.affordances.jumpLiveEl.removeEventListener('click', this.onJumpLiveClick);
    }
    this.affordances = a;
    a.jumpLiveEl?.addEventListener('click', this.onJumpLiveClick);
    this.syncAffordances();
  }

  /** Register an overlay draw fn into the single pass (D22 seam — P4b). */
  registerOverlay(overlay: Overlay): () => void {
    this.overlays.push(overlay);
    this.invalidate();
    return () => {
      const i = this.overlays.indexOf(overlay);
      if (i >= 0) this.overlays.splice(i, 1);
      this.invalidate();
    };
  }

  /**
   * Install (or clear) the ONE pointer client consulted before a pan starts —
   * the drawing layer's seam (spec §5). `null` restores plain drag-to-pan and
   * drops any press the client currently owns.
   */
  setPointerClient(client: PointerClient | null): void {
    this.pointerClient = client;
    if (!client) {
      this.clientOwnsPointer = false;
      this.clientPointerId = null;
    }
  }

  /**
   * The x-band layout for the CURRENT frame (GD1/GD2). The chrome is no longer a
   * constant: it is 379 px when a profile is composed and the pane is wide enough for
   * it, and 274 px otherwise, so every consumer asks for it rather than holding a copy.
   *
   * `hasProfile` is the condition `drawProfileBand` itself draws on, and it takes two: a
   * composed `vpBand`, which V6 resolves in `compose`, AND the KEY LEVELS master, since
   * the band is a sub-toggle of that gear. They are independent booleans, so opening the
   * arm on the first alone reserved 105 px that the second could keep empty; a trader who
   * hid key levels lost that much chart to a column nothing paints. F1 of
   * `docs/chart-gutter-redesign-g1-g4-review.md`. The width half of GD2 lives inside
   * `bands()`. Computed per call rather than cached, because every input can change
   * between frames with no event the engine listens for.
   */
  /**
   * The price-row step for the current pane (GD11, GD12). One method because `draw()`
   * and `debugState()` both need it and the golden gate compares the two: computed twice
   * they can disagree, and the disagreement would be invisible, since the gate reads the
   * debug channel and the trader reads the pixels.
   *
   * The height is the PLOT's, not the pane's. The two pads carry the time axis and the
   * top margin, and counting them would let a row sit where no row is drawn.
   */
  private yStep(hi: number, lo: number): number {
    return rowStep(hi - lo, this.wrap.clientHeight - PAD_T - PAD_B, this.tickSize, rowMinPx());
  }

  private layout(W = this.wrap.clientWidth): Bands {
    return layoutBands(W, this.ov.kl && (this.levels?.vpBand ?? null) !== null);
  }

  /**
   * Publish the chrome to CSS. `#chartctl` is a DOM element positioned inside
   * `#chartwrap` but centred on the CANVAS PLOT, and half of a value that now moves
   * between arms cannot be written into a stylesheet. Written only when it changes,
   * because a `setProperty` on every frame is a style invalidation on every frame.
   * `chartLayout.contract.test.ts` pins this name against the one `chart.css` reads.
   */
  private publishChrome(chrome: number): void {
    if (chrome === this.publishedChrome) return;
    this.publishedChrome = chrome;
    this.wrap.style.setProperty('--chart-chrome', `${chrome}px`);
  }

  /**
   * The pane geometry at POINTER time. A press does not happen inside a draw, so
   * this recomputes hi/lo/slots the way `debugState` does and composes the SAME
   * `paneMaps` the draw pass uses. `null` when there is nothing to hit-test
   * against (no bars / zero-size pane).
   */
  private hitContext(e: { clientX: number; clientY: number }, rect?: DOMRect): HitContext | null {
    const n = this.bars.length;
    if (n === 0) return null;
    const W = this.wrap.clientWidth;
    const H = this.wrap.clientHeight;
    const b = this.layout(W);
    // §4.4 puts the degenerate-width bail here rather than in `bands()`, which returns a
    // negative `plotW` unclamped so this guard can see it.
    if (!W || !H || b.plotW <= 0) return null;
    const { off, cnt } = clampView(this.view, n);
    const vb = this.bars.slice(off, off + cnt);
    if (vb.length === 0) return null;
    const { hi, lo } = computeYRange(vb);
    const { slots } = this.viewSlots();
    const r = rect ?? this.canvas.getBoundingClientRect();
    const maps = paneMaps({ hi, lo, padT: PAD_T, padB: PAD_B, H, plotW: b.plotW, slots });
    return { x: e.clientX - r.left, y: e.clientY - r.top, ...maps, vb };
  }

  /** Re-read tokens + redraw (theme change) — never rebuilds (§2.5 `applyTheme`). */
  applyTheme(): void {
    this.invalidate();
  }

  /* -- read paths --------------------------------------------------------- */

  getVisibleRange(): VisibleRange {
    const n = this.bars.length;
    const { off, cnt } = clampView(this.view, n);
    const { fromTs, toTs } = visibleTsBounds(this.bars, this.view);
    return { off, cnt, total: n, fromTs, toTs, atLive: isAtLive(this.view, n) };
  }

  /**
   * The plot geometry a layer outside this canvas needs per frame (the heatmap mount).
   * Composed the way `hitContext` is, from the same calls the draw pass makes, so the
   * frame IS the drawn geometry rather than a second derivation of it.
   */
  getPlotFrame(): PlotFrame | null {
    const n = this.bars.length;
    if (n === 0) return null;
    const W = this.wrap.clientWidth;
    const H = this.wrap.clientHeight;
    const b = this.layout(W);
    if (!W || !H || b.plotW <= 0) return null;
    const { off, cnt } = clampView(this.view, n);
    const vb = this.bars.slice(off, off + cnt);
    if (vb.length === 0) return null;
    const { hi, lo } = computeYRange(vb);
    const { slots } = this.viewSlots();
    return {
      padT: PAD_T,
      padB: PAD_B,
      plotW: b.plotW,
      plotH: H - PAD_T - PAD_B,
      slots,
      opens: vb.map((x) => x.time),
      hi,
      lo,
    };
  }

  /**
   * The mark under a pointer, or null (MH1b, D453). `x`/`y` are CSS pixels relative to
   * the canvas, the same space the draw pass writes the index in.
   *
   * Reads the LAST frame's index rather than re-projecting: D10 relative sizing and the
   * stack/pull screen-space clustering are both computed in-pass from the visible slice
   * and cannot be reconstructed outside it, so a card built on re-derived geometry would
   * describe a mark that is not the one on screen.
   */
  hitMark(x: number, y: number): HoverHit | null {
    const disc = pickHit(this.hits, x, y);
    if (disc !== null) return disc;
    const band = pickBand(this.bandHits, x, y);
    if (band === null) return null;
    // The anchor is the pointer ALONG the band and the band's own centre across it: a
    // level runs the width of the plot, so anchoring at its midpoint would put the card
    // in the middle of the chart however far right the trader is reading.
    const h = band.axis === 'h';
    return {
      ...band,
      x: h ? x : (band.x0 + band.x1) / 2,
      y: h ? (band.y0 + band.y1) / 2 : y,
    };
  }

  /**
   * The plot in canvas CSS px: the pane less the right-hand chrome and the two pads
   * (MH6b, D453). A hover card is clamped into this, so it is the only thing between
   * the card and the price gutter or the time axis, and it is the engine's to publish
   * because the pads and the chrome are its own layout.
   *
   * Clamped at zero: a pane shorter than the pads would otherwise invert the clamp and
   * place a card above the plot rather than inside it.
   */
  plotRect(): Rect {
    return {
      x: 0,
      y: PAD_T,
      w: Math.max(0, this.layout().plotW),
      h: Math.max(0, this.wrap.clientHeight - PAD_T - PAD_B),
    };
  }

  onVisibleRangeChange(cb: VisibleRangeListener): () => void {
    this.rangeListeners.add(cb);
    return () => {
      this.rangeListeners.delete(cb);
    };
  }

  /**
   * Subscribe to the explicit "load older history" gesture (§4.9): the user wheels
   * or drag-pans PAST the loaded left edge (pan-left / drag-right while `off===0`, or
   * zoom-out while the whole buffer is already visible). This is the ONLY signal that
   * lets a fully-visible short seed (1H/4H over 24h fits on screen → always `atLive`)
   * request older bars; it is user-generated only, so it never re-introduces
   * mount/live-edge auto-paging.
   */
  onOlderHistoryIntent(cb: () => void): () => void {
    this.olderIntentListeners.add(cb);
    return () => {
      this.olderIntentListeners.delete(cb);
    };
  }

  /**
   * DEV probe (golden-frame gate): recomputes the current pane geometry the way
   * `draw()` does — visible candle count, y-axis price labels, session-band count.
   * Read-only; used ONLY by the `/dev/golden` route's headless assertions.
   */
  debugState(): {
    candleCount: number;
    yLabels: string[];
    sessionBandCount: number;
    hi: number;
    lo: number;
    rowStep: number;
    tickSize: number;
    bands: Bands;
    markerInfo: boolean;
    markerInfoSink: boolean;
  } {
    const n = this.bars.length;
    const { off, cnt } = clampView(this.view, n);
    const vb = this.bars.slice(off, off + cnt);
    const range = computeYRange(vb);
    const sess = this.ov.sess ? sessionBands(vb, this.sessions) : [];
    const step = this.yStep(range.hi, range.lo);
    return {
      candleCount: cnt,
      yLabels: priceRows(range.lo, range.hi, step).map((v) => v.toFixed(this.decimals)),
      sessionBandCount: sess.length,
      hi: range.hi,
      lo: range.lo,
      rowStep: step,
      tickSize: this.tickSize,
      bands: this.layout(),
      markerInfo: this.markerInfo,
      markerInfoSink: this.markerInfoSink !== null,
    };
  }

  /**
   * Center the view on the bar containing `tsEpoch` (§2.5 `scrollToTs`, P6
   * Locate). Returns false if `tsEpoch` is outside the loaded buffer.
   */
  scrollToTs(tsEpoch: number, bucketWidth = 1): boolean {
    const n = this.bars.length;
    if (n === 0) return false;
    // Containment (NOT nearest): find the greatest bar start `<= tsEpoch` and accept
    // only when `tsEpoch` lands inside that bar's bucket ([start, start+bucketWidth)).
    // A ts in an internal session gap / missing bucket has a nearest candle but no
    // CONTAINING one, so it must fail rather than jump to an unrelated candle.
    const index = this.bucketIndexForTs(tsEpoch);
    if (index < 0 || tsEpoch >= this.bars[index].time + bucketWidth) {
      // outside the loaded buffer (older than the first bar / past a bucket) — the
      // caller pages history or toasts.
      return false;
    }
    const cnt = this.view.cnt > 0 ? Math.min(this.view.cnt, n) : n;
    const off = Math.round(index - cnt / 2);
    this.view = clampView({ off, cnt }, n);
    this.invalidate();
    this.emitVisibleRange();
    return true;
  }

  /** One-shot accent vline + fading 12px ring at the bar's close (§2.5 `flashAt`). */
  flashAt(tsEpoch: number): void {
    const index = this.indexForTs(tsEpoch);
    if (index < 0) return;
    // Supersede any in-flight flash chain so repeated calls don't stack.
    if (this.flashRaf !== null) {
      this.raf.cancel(this.flashRaf);
      this.flashRaf = null;
    }
    this.flash = { index, start: this.now() };
    this.animateFlash();
  }

  /* -- scheduling --------------------------------------------------------- */

  invalidate(): void {
    this.scheduler.invalidate();
  }

  /** Test hook: is a draw scheduled but not yet run? */
  get drawPending(): boolean {
    return this.scheduler.pending;
  }

  destroy(): void {
    this.disposed = true;
    if (this.flashRaf !== null) {
      this.raf.cancel(this.flashRaf);
      this.flashRaf = null;
    }
    this.cancelMarkerHoverRaf(); // MH9 C8: teardown left the hover resolve booked
    this.scheduler.dispose();
    this.canvas.removeEventListener('mousemove', this.onMouseMove);
    this.canvas.removeEventListener('wheel', this.onWheel);
    this.canvas.removeEventListener('mouseleave', this.onMouseLeave);
    this.canvas.removeEventListener('pointerdown', this.onPointerDown);
    this.canvas.removeEventListener('pointermove', this.onPointerMove);
    this.canvas.removeEventListener('pointerup', this.onPointerUp);
    this.canvas.removeEventListener('pointercancel', this.onPointerUp);
    this.affordances.jumpLiveEl?.removeEventListener('click', this.onJumpLiveClick);
    this.ro.disconnect();
    this.mo.disconnect();
    this.rangeListeners.clear();
    this.olderIntentListeners.clear();
    this.ohlcSink = null;
    this.markerInfoSink = null;
    this.pointerClient = null;
    this.clientOwnsPointer = false;
  }

  /* -- interaction -------------------------------------------------------- */

  private handleMouseMove(e: MouseEvent): void {
    // ONE forced layout for the whole move, where the three consumers below each used
    // to take their own (F6). Lazy rather than hoisted, so a move that reaches none of
    // them still costs nothing, and so their gates are not restated a second time here.
    let rect: DOMRect | null = null;
    const canvasRect = (): DOMRect => (rect ??= this.canvas.getBoundingClientRect());

    // Hover affordance for the pointer client (cursor over a drawing) — BEFORE the
    // cross-mode gate, since a drawing must stay grabbable in pointer mode too.
    // Never claims the pointer.
    if (this.pointerClient?.onHoverMove && !this.dragging && !this.clientOwnsPointer) {
      const hc = this.hitContext(e, canvasRect());
      if (hc) this.pointerClient.onHoverMove(e as unknown as PointerEvent, hc);
    }
    this.queueMarkerHover(e, canvasRect);
    if (this.cursorMode !== 'cross') return;
    if (this.dragging) return; // an active pan drag owns the pointer — no crosshair
    const r = canvasRect();
    // Map through the full slot space (incl. the right-edge gap) so the crosshair
    // stays aligned with the candles; a hover in the empty gap (i ≥ vn) shows none.
    const { vn, slots } = this.viewSlots();
    const i = Math.floor(((e.clientX - r.left) / (r.width - this.layout().chrome)) * slots);
    this.hoverI = i >= 0 && i < vn ? i : -1;
    this.hoverY = e.clientY - r.top;
    this.invalidate();
  }

  /**
   * Record the pointer for the marker card and ask for at most ONE hit-test per frame
   * (MH6b, D453). Coalescing through the scheduler's own `raf` rather than resolving
   * inline is the whole budget this path gets: a mouse sweep delivers moves far faster
   * than frames, and `hitMark` reads an index that only a draw can change, so every
   * resolve but the last would be answering a question the frame never showed.
   */
  private queueMarkerHover(e: MouseEvent, canvasRect: () => DOMRect): void {
    if (!this.markerHoverLive) return;
    // Taken AFTER the gate, which is why the caller hands over a thunk and not a rect:
    // a chart with the card switched off must not pay a layout per move (F6).
    const r = canvasRect();
    this.markerPtX = e.clientX - r.left;
    this.markerPtY = e.clientY - r.top;
    if (this.markerHoverRaf !== null) return; // last position wins; the frame is booked
    this.markerHoverRaf = this.raf.request(() => {
      this.markerHoverRaf = null;
      this.resolveMarkerHover();
    });
  }

  /** Every condition under which a hover may reach the sink. Read TWICE per hover, and
   *  the second read is not redundant: the booking and the frame are different moments,
   *  so a press or a toggle landing between them has to be able to cancel the resolve
   *  that is already queued. Reading one definition from both is what keeps each clause
   *  killable — the same test duplicated at two sites is unfalsifiable at either. */
  private get markerHoverLive(): boolean {
    return this.markerInfoSink !== null && this.markerInfo && !this.dragging && !this.clientOwnsPointer;
  }

  /** Hit-test the newest pointer position against the last frame's index and publish. */
  private resolveMarkerHover(): void {
    if (this.disposed || !this.markerHoverLive) return;
    const h = this.hitMark(this.markerPtX, this.markerPtY);
    this.markerShown = h !== null;
    // Two resolves can land in one frame once the draw re-resolves a shown card, and a
    // sweep inside one bubble resolves the same mark every frame either way. The sink
    // rebuilds DOM, so publish only a change of answer.
    if (this.samePublished(h)) return;
    this.markerLast = h;
    this.markerInfoSink?.(h);
  }

  /** Whether the sink already carries this answer. `undefined` is "nothing published
   *  yet", which no hit equals, so the first resolve always reaches the card. */
  private samePublished(h: HoverHit | null): boolean {
    const p = this.markerLast;
    if (p === undefined) return false;
    if (p === null || h === null) return p === h;
    return p.x === h.x && p.y === h.y && p.kind === h.kind && sameMark(p.mark, h.mark);
  }

  /** Take the card down from outside the engine. A product switch is the sixth moment
   *  the card stops describing the screen, and it is the only one the engine cannot
   *  see for itself: it knows nothing about products (F7, D453). */
  clearMarkerCard(): void {
    this.clearMarkerInfo();
  }

  /** Drop a hover resolve that is booked but has not run. */
  private cancelMarkerHoverRaf(): void {
    if (this.markerHoverRaf === null) return;
    this.raf.cancel(this.markerHoverRaf);
    this.markerHoverRaf = null;
  }

  /** Take the card down. Silent when none is up, so a press or a leave over empty
   *  space never reaches the sink at all. */
  private clearMarkerInfo(): void {
    // Above the `markerShown` gate, and that order is the fix: a clear landing between
    // a move and its frame is exactly the case where no card is up YET, so anything
    // below the early return never runs for the booking it needs to stop (F2).
    this.cancelMarkerHoverRaf();
    if (!this.markerShown) return;
    this.markerShown = false;
    this.markerLast = null;
    this.markerInfoSink?.(null);
  }

  /** Empty right-edge margin (in slots) reserved between the newest bar and the
   *  gutter when it is the rightmost visible bar (live-following). Single source of
   *  truth for the pad — the x-layout, crosshair, drag-pan, and zoom all read it.
   *  Slot-denominated with a PIXEL floor (operator 2026-07-19): at dense views
   *  (1M ≈ 860 visible slots) 4 slot-widths collapse below visibility, so the pad
   *  grows to whatever slot count keeps ≥ RIGHT_EDGE_MIN_PX on screen — solved in
   *  closed form from pad·plotW/(vc+pad) ≥ MIN. */
  private rightEdgePad(vo: number, vc: number, n: number): number {
    if (n <= 0 || vo + vc < n) return 0;
    // pad / (vc + pad) >= 0.1 holds from vc / 9, kept in whole numbers.
    const shiftSlots = this.chartShift ? Math.ceil(vc / SHIFT_BARS_PER_GAP_SLOT) : 0;
    const paneW = Math.max(1, this.layout().plotW);
    if (paneW <= RIGHT_EDGE_MIN_PX) return Math.max(RIGHT_EDGE_SLOTS, shiftSlots);
    const minSlots = Math.ceil((RIGHT_EDGE_MIN_PX * vc) / (paneW - RIGHT_EDGE_MIN_PX));
    return Math.max(RIGHT_EDGE_SLOTS, minSlots, shiftSlots);
  }

  /** Visible bar count + total x-slots. `slots` includes the right-edge gap
   *  (`RIGHT_EDGE_SLOTS`) when the newest bar is the rightmost visible one
   *  (live-following); the x-layout, crosshair, and drag-pan all divide by it. */
  private viewSlots(): { vn: number; slots: number } {
    const n = this.bars.length;
    const vc = this.view.cnt > 0 ? Math.min(this.view.cnt, n) : n;
    const vo = Math.max(0, Math.min(this.view.off, n - vc));
    return { vn: vc, slots: vc + this.rightEdgePad(vo, vc, n) };
  }

  /**
   * Drag-to-pan (mouse left-button / single-finger touch): a press records the
   * anchor x + the current on-screen bar-slot width, so the pan is a drift-free
   * ABSOLUTE mapping (off = startOff − Δslots). Vertical movement is ignored
   * (y stays autoscaled). Works in both cursor modes; the crosshair (cross mode)
   * is a hover-only affordance suppressed for the duration of the drag.
   */
  private handlePointerDown(e: PointerEvent): void {
    // Above EVERY early return, the button guard included: a right-click starts no pan
    // and so reached neither clear site below, leaving the card up under a context menu
    // (MH9 C6). The other three returns cannot have a card up, so this is a no-op there.
    this.clearMarkerInfo();
    if (e.button !== 0) return; // primary button / single finger only
    if (this.dragging) return; // a drag already owns the pointer — a 2nd finger must not steal its anchors
    const n = this.bars.length;
    if (n === 0) return;
    const r = this.canvas.getBoundingClientRect();
    const plotW = r.width - this.layout().chrome;
    if (plotW <= 0) return;
    // First refusal (spec §5): the drawing layer gets to claim the press before it
    // becomes a pan. It cannot listen for itself — both handlers would claim the
    // same primary button and whichever captured the pointer would starve the other.
    if (this.pointerClient && !this.clientOwnsPointer) {
      const hc = this.hitContext(e, r);
      if (hc && this.pointerClient.onPointerDown(e, hc)) {
        this.clientOwnsPointer = true;
        this.clientPointerId = e.pointerId;
        this.hoverI = -1; // drop the crosshair while the client drags
        if (typeof this.canvas.setPointerCapture === 'function') this.canvas.setPointerCapture(e.pointerId);
        this.invalidate();
        return; // claimed → NO pan
      }
    }
    const { slots } = this.viewSlots();
    this.dragging = true;
    this.dragPointerId = e.pointerId;
    this.dragStartX = e.clientX;
    this.dragStartOff = clampView(this.view, n).off;
    this.dragSlotPx = plotW / slots;
    this.dragEmittedOlder = false;
    this.hoverI = -1; // drop the crosshair while dragging
    if (typeof this.canvas.setPointerCapture === 'function') this.canvas.setPointerCapture(e.pointerId);
    this.canvas.style.cursor = 'grabbing';
  }

  private handlePointerMove(e: PointerEvent): void {
    if (this.clientOwnsPointer) {
      if (this.clientPointerId !== null && e.pointerId !== this.clientPointerId) return;
      const hc = this.hitContext(e);
      if (hc) this.pointerClient?.onPointerMove(e, hc);
      return;
    }
    if (!this.dragging || (this.dragPointerId !== null && e.pointerId !== this.dragPointerId)) return;
    const n = this.bars.length;
    if (n === 0) return;
    const cur = clampView(this.view, n);
    // Dragging content RIGHT (Δx > 0) reveals OLDER bars → `off` decreases.
    const dxSlots = Math.round((e.clientX - this.dragStartX) / this.dragSlotPx);
    const desiredOff = this.dragStartOff - dxSlots;
    const clamped = clampView({ off: desiredOff, cnt: cur.cnt }, n);
    if (clamped.off !== cur.off) {
      this.view = clamped;
      this.invalidate();
      this.emitVisibleRange();
    }
    // Dragging PAST the loaded left edge is an explicit "load older" gesture (same
    // path as the wheel). Emitted once per crossing — downstream is single-in-flight
    // but we don't spam it every move.
    if (desiredOff < 0 && clamped.off === 0) {
      if (!this.dragEmittedOlder) {
        this.dragEmittedOlder = true;
        this.emitOlderIntent();
      }
    } else {
      this.dragEmittedOlder = false;
    }
  }

  private handlePointerUp(e: PointerEvent): void {
    if (this.clientOwnsPointer) {
      if (this.clientPointerId !== null && e.pointerId !== this.clientPointerId) return;
      this.clientOwnsPointer = false;
      this.clientPointerId = null;
      this.pointerClient?.onPointerUp(e);
      this.releaseCapture(e.pointerId);
      this.invalidate();
      return;
    }
    if (!this.dragging || (this.dragPointerId !== null && e.pointerId !== this.dragPointerId)) return;
    this.dragging = false;
    this.dragPointerId = null;
    this.dragEmittedOlder = false;
    this.releaseCapture(e.pointerId);
    this.invalidate(); // draw() restores the crosshair/grab cursor
  }

  private releaseCapture(pointerId: number): void {
    if (typeof this.canvas.releasePointerCapture !== 'function') return;
    try {
      this.canvas.releasePointerCapture(pointerId);
    } catch {
      /* pointer was never captured (e.g. jsdom) */
    }
  }

  private handleWheel(e: WheelEvent): void {
    e.preventDefault();
    this.clearMarkerInfo(); // the marks move under the pointer; the card would lie
    const n = this.bars.length;
    if (n === 0) return;
    const cur = clampView(this.view, n);
    let vo = cur.off;
    let vc = cur.cnt;
    // Explicit "want older history" intent: the user pushes PAST the loaded left
    // edge and the view can't move any further back. In pan mode that is a
    // left-scroll (deltaY<0) already pinned at off===0; in zoom mode it is a
    // zoom-out (deltaY>0) while the whole buffer already fills the pane (off===0,
    // cnt>=n). Detected from the pre-move view so a saturated seed still qualifies.
    const wantOlder =
      this.wheelMode === 'pan'
        ? e.deltaY < 0 && cur.off === 0
        : e.deltaY > 0 && cur.off === 0 && cur.cnt >= n;
    if (this.wheelMode === 'zoom') {
      const r = this.canvas.getBoundingClientRect();
      const fx = Math.min(1, Math.max(0, (e.clientX - r.left) / (r.width - this.layout().chrome)));
      // Anchor on the buffer index actually under the cursor. The visual mapping
      // (i2x / crosshair) divides the plot by `slots` = vc + the right-edge gap
      // when live-following, so the anchor must use that same slot count — using
      // vc alone drifts the anchored bar by up to fx·RIGHT_EDGE_SLOTS at the edge.
      const curSlots = vc + this.rightEdgePad(vo, vc, n);
      const anchor = vo + fx * curSlots;
      const nc = Math.round(Math.min(n, Math.max(30, vc * (e.deltaY > 0 ? 1.18 : 1 / 1.18))));
      vo = Math.round(anchor - fx * nc);
      vc = nc;
    } else {
      vo += Math.sign(e.deltaY) * Math.max(1, Math.round(vc * 0.08));
    }
    this.view = clampView({ off: vo, cnt: vc }, n);
    this.hoverI = -1;
    this.invalidate();
    this.emitVisibleRange();
    if (wantOlder) this.emitOlderIntent();
  }

  /* -- flash animation ---------------------------------------------------- */

  private animateFlash(): void {
    this.flashRaf = null;
    if (this.disposed || !this.flash) return;
    this.invalidate();
    const elapsed = this.now() - this.flash.start;
    if (elapsed >= FLASH_MS) {
      this.flash = null;
      this.invalidate();
      return;
    }
    this.flashRaf = this.raf.request(() => this.animateFlash());
  }

  /* -- helpers ------------------------------------------------------------ */

  private now(): number {
    return typeof performance !== 'undefined' ? performance.now() : Date.now();
  }

  /** Greatest bar index whose start `<= tsEpoch` (containment lookup), or -1 if
   *  `tsEpoch` is older than the first bar. Bars are ascending by time. */
  private bucketIndexForTs(tsEpoch: number): number {
    const n = this.bars.length;
    let lo = 0;
    let hi = n - 1;
    let idx = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (this.bars[mid].time <= tsEpoch) {
        idx = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
    }
    return idx;
  }

  /** Nearest bar index for an epoch-seconds ts (bars ascending by time). */
  private indexForTs(tsEpoch: number): number {
    const n = this.bars.length;
    if (n === 0) return -1;
    let lo = 0;
    let hi = n - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (this.bars[mid].time < tsEpoch) lo = mid + 1;
      else hi = mid;
    }
    // pick the closer of lo and lo-1
    if (lo > 0 && Math.abs(this.bars[lo - 1].time - tsEpoch) <= Math.abs(this.bars[lo].time - tsEpoch)) {
      return lo - 1;
    }
    return lo;
  }

  private emitVisibleRange(): void {
    if (this.rangeListeners.size === 0) return;
    const r = this.getVisibleRange();
    for (const cb of this.rangeListeners) cb(r);
  }

  private emitOlderIntent(): void {
    for (const cb of this.olderIntentListeners) cb();
  }

  private syncAffordances(): void {
    const { jumpLiveEl, histPillEl } = this.affordances;
    if (jumpLiveEl) {
      const off = !isAtLive(this.view, this.bars.length);
      jumpLiveEl.classList.toggle('on', off);
      // The same state for a reader who does not get colour. `.on` paints
      // `color: var(--accent)` and nothing else, so on its own it says nothing to a
      // screen reader and nothing to a colour-blind eye. Written in this one call so
      // the two can never disagree.
      //
      // `aria-disabled` and not the `disabled` property: this leaves the click path
      // and the tab order exactly as they were, and `jumpToLive()` at the live edge
      // is idempotent, so the attribute reports availability without changing any
      // behaviour. It is an action button, so `aria-pressed` would be wrong.
      jumpLiveEl.setAttribute('aria-disabled', off ? 'false' : 'true');
    }
    if (histPillEl) {
      if (this.historyState === 'loading') {
        histPillEl.classList.add('on');
        histPillEl.textContent = 'loading older data…';
      } else if (this.historyState === 'start') {
        histPillEl.classList.add('on');
        histPillEl.textContent = 'start of history';
      } else {
        histPillEl.classList.remove('on');
      }
    }
  }

  /* -- the single immediate-mode draw pass -------------------------------- */

  draw(): void {
    if (this.disposed) return;
    // Before the early bails below, not after: a frame that draws nothing must leave
    // nothing hittable, or a product switch keeps the old product's marks live.
    this.hits.length = 0;
    this.bandHits.length = 0;
    const dpr = window.devicePixelRatio || 1;
    const W = this.wrap.clientWidth;
    const H = this.wrap.clientHeight;
    // F6 of `docs/chart-gutter-redesign-g1-g4-review.md`. The chrome is a fixed
    // number of px, so below about 274 there is no plot left at all and `plotW`
    // goes negative. Every downstream consumer then reads a negative width as a
    // valid one: candles are laid out right-to-left across the axis band, the
    // profile draws off the left edge, and `px2y` divides by a negative span.
    // A pane that small has nothing to say, so draw nothing rather than drawing
    // it inside out.
    if (!W || !H || this.layout(W).plotW <= 0) return;
    // Only reassign the backing store when the pixel size actually changes —
    // assigning canvas.width/height reallocates the buffer even to the same value,
    // and this runs on the hot per-frame path. `clearRect` below still clears every
    // frame, so guarding this does not change the rendered output.
    //
    // `canvas.width/height` are WebIDL `unsigned long`s: assigning a fractional
    // `W*dpr` (e.g. 126.25) truncates to an integer on store, so comparing the
    // stored int against the fractional target is NEVER equal → the guard would
    // reallocate every frame. Floor BOTH the comparison and the assignment (which
    // preserves the browser's own truncation) so the guard actually holds.
    const pw = Math.floor(W * dpr);
    const ph = Math.floor(H * dpr);
    if (this.canvas.width !== pw || this.canvas.height !== ph) {
      this.canvas.width = pw;
      this.canvas.height = ph;
    }
    const x = this.canvas.getContext('2d');
    if (!x) return;
    x.setTransform(dpr, 0, 0, dpr, 0, 0);
    x.clearRect(0, 0, W, H);

    const C = readTokens();
    const chtext = (document.documentElement.dataset.chtext ?? 'm') as keyof typeof FS_MAP;
    const FS = FS_MAP[chtext] ?? 9.5;
    this.canvas.style.cursor = this.dragging ? 'grabbing' : this.cursorMode === 'cross' ? 'crosshair' : 'var(--cur-arrow)';

    const b = this.layout(W);
    this.publishChrome(b.chrome);

    // ---- MARKET CLOSED watermark (round-4 FIX 6) ----
    // Faint centered tertiary-ink text, drawn in the BACKGROUND pass BEFORE the grid
    // and candles so data stays legible. One boolean check per draw; clears
    // automatically when `marketClosed` is unset (frames resume). Both themes (the
    // colour is read from --ink-low each draw). Non-interactive (pure paint).
    if (this.marketClosed) {
      x.save();
      x.fillStyle = mix(C.low, 0.1); // house tertiary ink at low alpha
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      const fontPx = Math.max(22, Math.min(b.plotW, H) * 0.11);
      x.font = `600 ${fontPx}px Consolas,monospace`;
      // tracking-wide (letterSpacing is not in every TS lib.dom — guarded, harmless
      // where unsupported; restored by save/restore).
      (x as CanvasRenderingContext2D & { letterSpacing?: string }).letterSpacing =
        `${Math.round(fontPx * 0.18)}px`;
      x.fillText('MARKET CLOSED', b.plotW / 2, H / 2);
      x.restore();
    }

    const gut = b.chrome;
    const padT = PAD_T;
    const padB = PAD_B;
    const bars = this.bars;
    const n = bars.length;

    // clamp the view (mockup draw() head)
    const vc = this.view.cnt > 0 ? Math.min(this.view.cnt, n) : n;
    const vo = Math.max(0, Math.min(this.view.off, n - vc));
    this.view = { off: vo, cnt: vc };
    if (n === 0 || !this.seeded) {
      // Empty-pane path: no bars yet, OR unseeded (live ticks accrued ahead of the
      // history seed — P3 giant-candle gate). Clear the gutter + OHLC and bail; the
      // buffer still fills, so the first seed paints it all at once.
      this.gutter.innerHTML = '';
      this.ohlcSink?.(null);
      this.syncAffordances();
      this.emitVisibleRange();
      return;
    }
    const vb = bars.slice(vo, vo + vc);
    const vn = vb.length;
    // Right-edge gap (FIX 3): `rightEdgePad` reserves RIGHT_EDGE_SLOTS empty
    // bar-slots between the newest bar and the price gutter when it is the rightmost
    // visible bar (live-following / whole buffer visible). The clamp on `off` means
    // panning toward the newest bar reveals at most this same gap.
    const slots = vn + this.rightEdgePad(vo, vc, n);

    const fmt = (v: number) => v.toFixed(this.decimals);

    // y-range: candles-fit (visible lows/highs + 4% pad) — overlays never extend it
    // (operator order 2026-07-18); off-range levels are culled in the overlay pass.
    const { hi, lo } = computeYRange(vb);
    // The four coordinate maps (incl. the inverses the drawing layer needs — spec
    // §5). Shared with `hitContext()`, which needs them outside a draw pass.
    const { px2y, i2x, y2px, x2i } = paneMaps({ hi, lo, padT, padB, H, plotW: W - gut, slots });

    // ---- session shading (HELLO sessions; plan supersedes mockup bands) ----
    if (this.ov.sess && this.sessions.length > 0) {
      const bands = sessionBands(vb, this.sessions);
      x.textAlign = 'left';
      for (const band of bands) {
        // per-session gear gate (P4b): a disabled session shades/labels nothing.
        if (this.sessionEnabled && this.sessionEnabled[band.name] === false) continue;
        const ax = (band.from / slots) * (W - gut);
        // The band that holds the newest bar runs on over the gap: a session is
        // still open there, and it is a live graphic (D629).
        const bx = slots > vn && band.to === vn - 1 ? W - gut : ((band.to + 1) / slots) * (W - gut);
        if (band.index % 2 === 0 && !this.heatmapShown) {
          x.fillStyle = mix(C.mid.startsWith('#') ? C.mid : '#888888', 0.045);
          x.fillRect(ax, 0, bx - ax, H - padB);
        }
        x.fillStyle = C.low;
        x.font = '8.5px Consolas,monospace';
        x.fillText(sessionBandLabel(band.name), ax + 6, 12);
      }
    }

    // ---- price rows: grid on majors, a number on every row, inside the axis band ----
    // Was seven labels at fixed sixths of the visible range, which are neither round
    // numbers nor prices the instrument can trade. GD11 puts every row on a tick-legal
    // ladder step, GD13 emphasises every fourth, and GD14 keeps the grid on those only,
    // because a line per row across 43 rows is a hatch over the candles rather than a
    // reference. The recessive colour is the `C.low` the axis has always used; the
    // emphasised one is `C.mid` rather than `C.ink`, since full ink at this size reads
    // as the foreground and the axis is a reference the eye should pass over.
    const yStep = this.yStep(hi, lo);
    x.strokeStyle = C.line;
    x.lineWidth = 1;
    x.font = `${FS}px Consolas,monospace`;
    x.textAlign = 'left';
    for (const v of priceRows(lo, hi, yStep)) {
      const y = px2y(v);
      const major = isMajorRow(v, yStep);
      if (major) {
        x.beginPath();
        x.moveTo(0, y);
        x.lineTo(b.plotW, y);
        x.stroke();
      }
      x.fillStyle = major ? C.mid : C.low;
      x.fillText(fmt(v), b.axisX0 + 6, y + 3);
    }

    // ---- time axis (operator-local CAT via Intl; production uses real bar times) ----
    x.strokeStyle = C.line;
    x.beginPath();
    x.moveTo(0, H - padB);
    x.lineTo(W - gut, H - padB);
    x.stroke();
    const stamp = axisStampFormatter();
    x.fillStyle = C.low;
    x.font = `${FS - 0.5}px Consolas,monospace`;
    x.textAlign = 'center';
    // Tick density. The nominal 8 labels is what the mockup drew with `HH:MM`; the
    // MetaTrader stamp is 12 characters against 5, so 8 of them collide on a narrow
    // pane or at a small CHART TEXT size. Measure the widest stamp in the font that
    // is actually about to draw with (hence the font set above, before measureText)
    // and widen the step until adjacent stamps clear each other — thinning the
    // labels is the lesser harm; overlapping ones are unreadable at any count.
    const slotW = (W - gut) / slots;
    const minStep = Math.ceil((x.measureText(axisStampSample()).width + AXIS_LABEL_GAP) / slotW);
    const kstep = Math.max(1, Math.round(vn / 8), minStep);
    for (let i = kstep; i < vn - 2; i += kstep) {
      x.beginPath();
      x.moveTo(i2x(i), H - padB);
      x.lineTo(i2x(i), H - padB + 3);
      x.stroke();
      x.fillText(stamp(new Date(vb[i].time * 1000)), i2x(i), H - 8);
    }
    x.fillStyle = C.low;
    x.font = `${FS - 1.5}px Consolas,monospace`;
    x.textAlign = 'left';
    x.fillText('CAT', 4, H - 8);

    // ---- overlay pre-price layer (level lines / COB / stack-pull + gutter) ----
    const gutterItems: GutterItem[] = [];
    const dc: DrawContext = {
      ctx: x,
      W,
      H,
      gut,
      bands: b,
      padT,
      padB,
      FS,
      hi,
      lo,
      px2y,
      i2x,
      y2px,
      x2i,
      vb,
      vo,
      lastPx: bars[n - 1].close,
      lastTs: bars[n - 1].time,
      colors: C,
      decimals: this.decimals,
      tickSize: this.tickSize,
      levels: this.levels,
      ov: this.ov,
      mix,
      fmt,
      pushGutter: (item) => gutterItems.push(item),
      pushHit: this.markerInfo
        ? (hit) => {
            this.hits.push(hit);
          }
        : undefined,
      pushBand: this.markerInfo
        ? (band) => {
            this.bandHits.push(band);
          }
        : undefined,
    };
    // VD12: the band goes BEFORE the level lines, so the dashed VAH/POC/VAL stay
    // visible across it (F12b rev 4) and the bars sit behind the candles.
    //
    // Its three NAMES go after them, which is why the tags are a second call rather than
    // part of the band pass: the trio's line is dashed at the tag's own centre y and runs
    // past it to `profileX1`, so a name painted with the bars is struck through by the line
    // it names. The study has the opposite z-order and the backing depends on it, since a
    // hole can only be punched in something already painted.
    const profileTags = drawProfileBand(dc);
    drawLevelLines(dc);
    drawProfileTags(dc, profileTags);
    // The resting band is chrome, not plot, so nothing it draws can be covered by the
    // candles and its order relative to them says nothing. It sits here to keep the
    // level-derived drawing together.
    drawRestingBand(dc);

    // ---- price (candles / line + gradient fill) ----
    // D500: the gate is around BOTH branches, because the line chart's gradient fill
    // covers the map as thoroughly as a candle body does.
    if (!this.priceHidden) {
      if (this.chartType === 'candles') {
        const bw = Math.max(2, slotW * 0.62);
        // D555 option A. The heatmap behind this is opaque, and candle ink against
        // the thermal ramp measures under 3:1 at six of its seven stops, worst pair
        // 1.02:1. Casing the layer in the ground colour puts a stroke of KNOWN
        // contrast on the candle's own inner edge, 5.20:1 or better, so the shape
        // reads whatever the ramp is doing behind it.
        // The casing needs a slot wider than the ink it paints, and under a 3 px
        // pitch it has neither: `bw` floors at 2, so the outline's painted band is
        // bw + 2 against the slot and lands in the NEIGHBOUR's fill, while pass 1's
        // 3 px halos merge into the ground slab option B was rejected for. Off is
        // the correct behaviour there, and degrades to the pre-D555 layer.
        const cased = slotW >= 3;
        const geom = vb.map((b, i) => {
          const y1 = px2y(Math.max(b.open, b.close));
          return {
            X: i2x(i),
            yHigh: px2y(b.high),
            yLow: px2y(b.low),
            y1,
            h: Math.max(1.2, px2y(Math.min(b.open, b.close)) - y1),
            col: b.close >= b.open ? C.bull : C.bear,
          };
        });
        // Every casing is the same colour, so the wicks' cases are one batched path
        // for the pane rather than one stroke per bar.
        if (cased) {
          x.strokeStyle = C.bg;
          x.lineWidth = 3;
          x.beginPath();
          geom.forEach((g) => {
            x.moveTo(g.X, g.yHigh);
            x.lineTo(g.X, g.yLow);
          });
          x.stroke();
        }
        geom.forEach((g) => {
          x.strokeStyle = g.col;
          x.lineWidth = 1;
          x.beginPath();
          x.moveTo(g.X, g.yHigh);
          x.lineTo(g.X, g.yLow);
          x.stroke();
          x.fillStyle = g.col;
          x.fillRect(g.X - bw / 2, g.y1, bw, g.h);
        });
        // Outlines last, so they sit over the fill and over the wick where it leaves
        // the body, and offset half a line width OUTWARD: stroked on the body's own
        // rect the line straddles the edge, which eats half of a doji, whose body
        // clamps to 1.2 px.
        if (cased) {
          x.strokeStyle = C.bg;
          x.lineWidth = 1;
          geom.forEach((g) => {
            x.strokeRect(g.X - bw / 2 - 0.5, g.y1 - 0.5, bw + 1, g.h + 1);
          });
        }
      } else {
        x.beginPath();
        vb.forEach((b, i) => {
          const X = i2x(i);
          const Y = px2y(b.close);
          if (i) x.lineTo(X, Y);
          else x.moveTo(X, Y);
        });
        x.strokeStyle = C.acc;
        x.lineWidth = 1.6;
        x.stroke();
        x.lineTo(i2x(vn - 1), H - padB);
        x.lineTo(i2x(0), H - padB);
        x.closePath();
        const g = x.createLinearGradient(0, padT, 0, H - padB);
        g.addColorStop(0, mix(C.acc, 0.16));
        g.addColorStop(1, mix(C.acc, 0));
        x.fillStyle = g;
        x.fill();
        const last = vb[vn - 1];
        x.fillStyle = C.acc;
        x.beginPath();
        x.arc(i2x(vn - 1), px2y(last.close), 3, 0, 7);
        x.fill();
      }
    }

    // ---- current-price line (operator 2026-07-19) ----
    // Thin solid accent line at the newest close, spanning the plot to meet the
    // filled chip below, which G5b moved out of the label gutter and onto the
    // canvas in the price-axis band. Skipped when the last close sits outside
    // the candles-fit y-range (the chip clamps; a clamped line would lie).
    {
      const lastClose = bars[n - 1].close;
      if (lastClose >= lo && lastClose <= hi) {
        const y = px2y(lastClose);
        x.save();
        x.strokeStyle = C.acc;
        x.globalAlpha = 0.55;
        x.lineWidth = 1;
        x.setLineDash([]);
        x.beginPath();
        x.moveTo(0, y);
        x.lineTo(W - gut, y);
        x.stroke();
        x.restore();
        // The chip the line leads to. It was a DOM node in the label band, which put the
        // last price 164px right of the axis it belongs to and made the gutter hold a
        // 22px exclusion band around it; both are gone with the move. Clamped to stay on
        // the pane exactly as the DOM node was, so a last price at the very edge of the
        // candles-fit range still reads.
        const cy = Math.min(H - padB - 8, Math.max(12, y));
        x.fillStyle = C.acc;
        x.fillRect(b.axisX0, cy - 8, b.axisX1 - b.axisX0, 16);
        x.fillStyle = C.bg;
        x.font = `700 ${FS + 1}px Consolas,monospace`;
        x.textAlign = 'left';
        x.fillText(fmt(lastClose), b.axisX0 + 6, cy + 4);
      }
    }

    // ---- overlay post-price layer (large trades) ----
    drawLargeTrades(dc);

    // ---- registered overlays (P4b pins / markers) ----
    for (const o of this.overlays) o.draw(dc);

    // ---- flash ring (Locate) ----
    if (this.flash) {
      const vi = this.flash.index - vo;
      if (vi >= 0 && vi < vn) {
        const elapsed = this.now() - this.flash.start;
        const t = Math.max(0, Math.min(1, elapsed / FLASH_MS));
        const alpha = 1 - t;
        const X = i2x(vi);
        const Y = px2y(vb[vi].close);
        x.save();
        x.strokeStyle = mix(C.acc, alpha);
        x.lineWidth = 1;
        x.setLineDash([]);
        x.beginPath();
        x.moveTo(X, padT);
        x.lineTo(X, H - padB);
        x.stroke();
        x.beginPath();
        x.arc(X, Y, 12 * (0.4 + t), 0, 7);
        x.strokeStyle = mix(C.acc, alpha);
        x.lineWidth = 2;
        x.stroke();
        x.restore();
      }
    }

    // ---- crosshair (dashed lines + axis time/price chips) ----
    if (this.cursorMode === 'cross' && this.hoverI >= 0 && this.hoverI < vn) {
      const X = i2x(this.hoverI);
      x.strokeStyle = mix(C.mid, 0.5);
      // Set, not inherited: the registered overlays draw earlier in this same pass and
      // leave their own width behind, so the hairline thickened whenever a pin was drawn.
      x.lineWidth = 1;
      x.setLineDash([3, 3]);
      x.beginPath();
      x.moveTo(X, 0);
      x.lineTo(X, H - padB);
      x.stroke();
      if (this.hoverY >= padT && this.hoverY <= H - padB) {
        x.beginPath();
        x.moveTo(0, this.hoverY);
        x.lineTo(W - gut, this.hoverY);
        x.stroke();
        x.setLineDash([]);
        const hp = y2px(this.hoverY);
        // The chip covers the axis row it sits on, so it belongs to the axis band and is
        // sized from it (GD1). It used to be a 58px box hung off the plot's right edge,
        // which was the same place only because the chrome was one undivided 136.
        const chipW = b.axisX1 - b.axisX0 - 4;
        x.fillStyle = C.bg3;
        x.fillRect(b.axisX0 + 2, this.hoverY - 8, chipW, 16);
        x.strokeStyle = C.line;
        x.strokeRect(b.axisX0 + 2, this.hoverY - 8, chipW, 16);
        x.fillStyle = C.ink;
        x.font = `${FS - 0.5}px Consolas,monospace`;
        x.textAlign = 'left';
        x.fillText(fmt(hp), b.axisX0 + 7, this.hoverY + 4);
      } else {
        x.setLineDash([]);
      }
      // The crosshair chip stays HH:MM while the axis behind it carries the full
      // MetaTrader stamp (2026-07-28): the chip covers the axis at the hover
      // column, so the date is one label away either side, and widening a 50px
      // box to 12 characters would hide two of them instead of one.
      const tt = axisTimeFormatter().format(new Date(vb[this.hoverI].time * 1000));
      const chipTop = H - padB + TIME_CHIP_ROW.offset;
      x.fillStyle = C.bg3;
      x.fillRect(X - 25, chipTop, 50, TIME_CHIP_ROW.height);
      x.strokeStyle = C.line;
      x.strokeRect(X - 25, chipTop, 50, TIME_CHIP_ROW.height);
      x.fillStyle = C.ink;
      x.font = `${FS - 0.5}px Consolas,monospace`;
      x.textAlign = 'center';
      x.fillText(tt, X, chipTop + 11);
    }

    // ---- DOM gutter labels (collision push) ----
    this.renderGutter(gutterItems, px2y, H, padB);

    // ---- OHLC readout (imperative — zero React re-render) ----
    const shown = this.hoverI >= 0 && this.hoverI < vn ? vb[this.hoverI] : bars[n - 1];
    this.ohlcSink?.(shown);

    // ---- marker card, against the index this frame just rebuilt (MH9 C3) ----
    // A card that is up describes the PREVIOUS frame, and the pointer is the only thing
    // that used to re-resolve one. Here rather than in the setters because this is the
    // only point at which the index is current; the booked hover resolve is superseded
    // and cancelled, so a frame still costs at most one hit-test.
    if (this.markerShown) {
      this.cancelMarkerHoverRaf();
      this.resolveMarkerHover();
    }

    // ---- affordances + visible-range listeners ----
    this.syncAffordances();
    this.emitVisibleRange();
  }

  /**
   * DOM gutter layout (single deterministic forward pass, operator order D2
   * 2026-07-18): sorts chips ascending by price, keeps 24px separation, and CULLS any
   * chip that overflows the pane top/bottom (no edge pile-ups).
   *
   * It used to hold a 22px exclusion band around the last-price chip as well. That chip
   * is on the canvas now, in the axis band, and the two are 164px apart at the ruled
   * geometry, so the only thing the band could still do is move a level away from the
   * price it marks. Chip-to-chip separation is a different fact and stays.
   */
  private renderGutter(
    items: GutterItem[],
    px2y: (v: number) => number,
    H: number,
    padB: number,
  ): void {
    this.gutter.innerHTML = '';
    const SEP = 24;
    const botClamp = H - padB - 10;
    const sorted = [...items].sort((a, b) => a.px - b.px);
    let lastY = 1e9;
    for (const l of sorted) {
      // keep 24px separation from the previous placed chip.
      const y = Math.min(Math.max(16, Math.min(botClamp, px2y(l.px))), lastY - SEP);
      // top/bottom overflow → cull (do NOT stack at the edge, do NOT advance lastY).
      if (y < 16 || y > botClamp) continue;
      lastY = y;
      const el = document.createElement('div');
      el.className = `lvl ${l.cls}`;
      el.style.top = `${y}px`;
      // GD8: dash, then the two-line text column. The price stays on the chip, which
      // departs from the layout study on purpose (plan 5.3): the study's labels sit on
      // row centres by construction and a production level almost never does, so with
      // the band 274px from the plot and a 9px dash that reaches nothing, dropping the
      // price would leave the reader nothing to tie the chip to a row.
      el.innerHTML = `<i class="ldash"></i><span class="t"><span class="p num">${l.px.toFixed(this.decimals)}</span><span class="d">${escapeHtml(l.d)}</span></span>`;
      this.gutter.appendChild(el);
    }
  }
}

/** Minimal HTML-escape for gutter label descriptions (they are data-derived). */
function escapeHtml(s: string): string {
  return s.replace(/[&<>"']/g, (c) =>
    c === '&' ? '&amp;' : c === '<' ? '&lt;' : c === '>' ? '&gt;' : c === '"' ? '&quot;' : '&#39;',
  );
}
