/**
 * ChartController (§2.5, round-2 API) — the single class that owns the
 * `ChartEngine`, the shared 1-min buffer, timeframe aggregation, and the hot-path
 * live-tick apply. Kills the v1 ref-bag: React talks to it through thin hooks and
 * NEVER routes ticks through React state (the hard perf gate rides on this).
 *
 * Live-tick apply (r2 pin, ported from v1 `usePriceFeed`): a valid PRICE_TICK is
 * the PRIMARY price for 5s (each tick resets the watchdog); during that window
 * TRADE contributes volume/side/dedup but NOT price; after 5s of tick silence
 * TRADE.price drives OHLC. Dedup = `trade_id` ring (4096) + a non-decreasing
 * `exchange_timestamp` guard. A product-change generation token clears the
 * buffers/dedup/watchdog and lets async replies discard late old-generation data.
 */

import type { SessionSpec } from '../../types/hello';
import { currentSessionAnchor } from '../../products/tradingDay';
import { aggregateBars, assembleDailyBuffer, normalizeBarRows, TF_SECONDS, toEpochSeconds } from './aggregate';
import { ChartEngine, type ChartEngineOptions } from './engine/ChartEngine';
import {
  clampView,
  followLive,
  isAtLive,
  MIN_VISIBLE,
  PAN_FRACTION,
  panView,
  shiftForPrepend,
  ZOOM_FACTOR,
} from './engine/view';
import type {
  ChartTf,
  ChartType,
  CursorMode,
  HistoryState,
  LevelsData,
  MinuteBar,
  OverlayFlags,
  PlotFrame,
  PointerClient,
  VisibleRange,
  WheelMode,
} from './engine/types';

const MINUTE = 60;
const TRADE_RING_CAP = 4096;
const BBO_WATCHDOG_MS = 5000;
// 168h — the shared 1-min buffer ceiling. Mirrors useChartHistory's
// HISTORY_MAX_LOOKBACK_S: the paging gate enforces it when the user scrolls
// back, but a live-only session (never paged) would otherwise grow rawBars
// unbounded, so the live-append path trims to this span as `newest` advances.
const RAW_BUFFER_SPAN_S = 168 * 3600;

export interface TradeInput {
  trade_id: string | number;
  price: number;
  volume: number;
  side: string;
  /** ISO string (worker parses to ms; mock passes the raw ISO). */
  exchange_timestamp: string | number;
}

export interface PriceTickInput {
  price: number;
  /** epoch seconds (PRICE_TICK) — normalized defensively. */
  timestamp: number | string;
}

export interface ChartControllerOptions extends ChartEngineOptions {
  decimals?: number;
  /** The product's tick. Omitted means "not known yet", which the engine's own 0 default
   *  already stands for, so an absent option must not reach the setter. */
  tickSize?: number;
  sessions?: readonly SessionSpec[];
  /** injectable clock for the BBO watchdog (tests). */
  setTimeoutFn?: (cb: () => void, ms: number) => ReturnType<typeof setTimeout>;
  clearTimeoutFn?: (h: ReturnType<typeof setTimeout>) => void;
}

export class ChartController {
  private readonly engine: ChartEngine;
  private readonly setTimeoutFn: (cb: () => void, ms: number) => ReturnType<typeof setTimeout>;
  private readonly clearTimeoutFn: (h: ReturnType<typeof setTimeout>) => void;

  private rawBars: MinuteBar[] = [];
  private aggBuffer: MinuteBar[] = [];
  private dailyRows: unknown[] = [];
  /** Normalized+sorted `dailyRows` cache — recomputed only when the rows change,
   *  so the per-tick 1D developing-candle rebuild never re-normalizes them. */
  private dailyNormalized: MinuteBar[] = [];
  private tf: ChartTf = '5M';
  private generation = 0;
  /** D13's roll epoch (epoch s), or null while nothing has rolled. */
  private rollEpoch: number | null = null;

  // live-tick apply state
  private bboActive = false;
  private bboWatchdog: ReturnType<typeof setTimeout> | null = null;
  private readonly tradeRing: (string | number)[] = [];
  private readonly tradeSet = new Set<string | number>();
  private lastTradeTs = 0;

  // History-load listeners (overlay hydrate): fire ONLY after a HISTORY-driven raw
  // 1-min buffer mutation (initial load / reconnect re-hydrate / scroll-back prepend),
  // never on the live-tick path — so the overlay fan-out re-covers exactly the loaded
  // bar span without re-firing on every tick.
  private readonly historyListeners = new Set<() => void>();

  // "Load older history" listeners driven by the TOOLBAR zoom-out gesture (the
  // engine owns the wheel/drag-driven copy). `onOlderHistoryIntent` registers each
  // callback into BOTH sets so a subscriber sees either gesture, while each gesture
  // fires exactly one set (no double page request).
  private readonly olderIntentListeners = new Set<() => void>();

  private disposed = false;

  constructor(opts: ChartControllerOptions) {
    this.engine = new ChartEngine(opts);
    this.setTimeoutFn = opts.setTimeoutFn ?? ((cb, ms) => setTimeout(cb, ms));
    this.clearTimeoutFn = opts.clearTimeoutFn ?? ((h) => {
      clearTimeout(h);
    });
    if (opts.decimals !== undefined) this.engine.setDecimals(opts.decimals);
    if (opts.tickSize !== undefined) this.engine.setTickSize(opts.tickSize);
    if (opts.sessions) this.engine.setSessions(opts.sessions);
    this.engine.setBars(this.aggBuffer);
  }

  /* -- history (round-2 API) --------------------------------------------- */

  /** Initial load / re-seed the 1-min buffer; opens AT the live edge (§4.9). */
  replaceMinuteHistory(bars: MinuteBar[]): void {
    // Initial hydration: merge SERVER-then-CLIENT so a locally-accrued developing
    // bar (ticks that arrived between subscribe and the first reply, already in the
    // dedup ring) WINS the same-minute collision — discarding it would drop the
    // developing bar permanently. Opens AT the live edge.
    this.rawBars = dedupSortByTime([...bars, ...this.rawBars]);
    this.reaggregate();
    this.engine.setSeeded(true); // history seed → open the draw gate (P3)
    this.engine.applyLiveView();
    this.emitHistoryChange();
  }

  /**
   * Reconnect re-hydrate (§2.2). Unlike `replaceMinuteHistory` this must NOT snap
   * back to the live view — a scrolled-back user keeps their viewport across a WS
   * outage. Collision policy is server-authoritative (CLIENT-then-SERVER merge, so
   * the complete server bar overwrites any partial the client accrued during the
   * outage), the inverse of initial hydration's client-wins rule.
   */
  rehydrateMinuteHistory(bars: MinuteBar[]): void {
    if (bars.length === 0) return;
    // Snapshot the viewport at reply-application time (against the pre-merge buffer).
    const n0 = this.aggBuffer.length;
    const viewBefore = clampView(this.engine.getView(), n0);
    const wasLive = isAtLive(this.engine.getView(), n0);
    const firstVisibleTs = n0 > 0 ? this.aggBuffer[viewBefore.off]?.time ?? null : null;
    const visCnt = viewBefore.cnt;

    // Server-authoritative merge (server bars last → win same-minute collisions).
    this.rawBars = dedupSortByTime([...this.rawBars, ...bars]);
    this.reaggregate();

    const n1 = this.aggBuffer.length;
    if (n1 === 0) return;
    this.engine.setSeeded(true); // history seed → open the draw gate (P3)
    if (wasLive) {
      // Stay pinned to the (possibly advanced) live edge, preserving the user's
      // current visible count — do NOT recompute the 60% live-view count.
      const cnt = Math.min(visCnt > 0 ? visCnt : n1, n1);
      this.engine.setView({ off: Math.max(0, n1 - cnt), cnt });
    } else if (firstVisibleTs !== null) {
      // Re-locate the exact first-visible aggregated bar after reaggregation so the
      // same time range stays on screen even as bars shifted index.
      const idx = this.aggBuffer.findIndex((b) => b.time === firstVisibleTs);
      this.engine.setView({ off: idx >= 0 ? idx : viewBefore.off, cnt: visCnt });
    } else {
      this.engine.setView(viewBefore);
    }
    this.emitHistoryChange();
  }

  /** Scroll-back: prepend older 1-min bars, preserving the visible time range. */
  prependMinuteHistory(bars: MinuteBar[]): void {
    if (bars.length === 0) return;
    const before = this.aggBuffer.length;
    this.rawBars = dedupSortByTime([...bars, ...this.rawBars]);
    this.reaggregate();
    const added = this.aggBuffer.length - before;
    if (added > 0) this.engine.setView(shiftForPrepend(this.engine.getView(), added));
    this.emitHistoryChange();
  }

  /** 1D: replace the daily-bar series (developing candle from today's 1-min). */
  replaceDailyHistory(rows: unknown[]): void {
    this.dailyRows = rows;
    this.dailyNormalized = normalizeBarRows(rows);
    if (this.tf === '1D') {
      this.reaggregate();
      this.engine.setSeeded(true); // 1D history seed → open the draw gate (P3)
      this.engine.applyLiveView();
    }
  }

  /** 1D scroll-back: prepend older daily rows. */
  prependDailyHistory(rows: unknown[]): void {
    if (rows.length === 0) return;
    const before = this.aggBuffer.length;
    this.dailyRows = [...rows, ...this.dailyRows];
    this.dailyNormalized = normalizeBarRows(this.dailyRows);
    if (this.tf === '1D') {
      this.reaggregate();
      const added = this.aggBuffer.length - before;
      if (added > 0) this.engine.setView(shiftForPrepend(this.engine.getView(), added));
    }
  }

  /**
   * Oldest raw 1-min bar epoch — the minute's opening edge, which is also the stamp the
   * server stores and pages on, so a scroll-back cursor built from it is used unchanged.
   */
  oldestRawEpoch(): number | null {
    return this.rawBars.length ? this.rawBars[0].time : null;
  }

  /** The shared 1-min buffer (read-only) — the non-SESSION VP lookback source (FIX 4). */
  getRawBars(): readonly MinuteBar[] {
    return this.rawBars;
  }

  /**
   * Newest raw 1-min bar epoch, on the CHART's axis (viewport-independent lookback-ceiling
   * anchor). Used for spans and for the session anchor, never as a server cursor.
   */
  newestRawEpoch(): number | null {
    return this.rawBars.length ? this.rawBars[this.rawBars.length - 1].time : null;
  }

  /** Oldest daily row epoch (1D scroll-back cursor). */
  oldestDailyEpoch(): number | null {
    return this.dailyNormalized.length ? this.dailyNormalized[0].time : null;
  }

  /** Last aggregated-bar close = the live price (P4b key-level sup/res anchor). */
  lastPrice(): number | null {
    const n = this.aggBuffer.length;
    return n > 0 ? this.aggBuffer[n - 1].close : null;
  }

  /* -- live ticks (hot path — NEVER through React) ------------------------ */

  applyPriceTick(t: PriceTickInput): void {
    if (this.disposed) return;
    const ts = toEpochSeconds(t.timestamp);
    if (ts === null || !Number.isFinite(t.price)) return;
    // Only an ACCEPTED (append-forward) tick is evidence that ticks are flowing —
    // a delayed/out-of-order tick must NOT reset the watchdog (which would keep
    // BBO "primary" and suppress valid TRADE price for 5s).
    if (!this.applyToBuffer(ts, t.price, 0, null, true)) return;
    // PRICE_TICK is primary price for 5s; each accepted tick resets the watchdog.
    this.bboActive = true;
    if (this.bboWatchdog !== null) this.clearTimeoutFn(this.bboWatchdog);
    this.bboWatchdog = this.setTimeoutFn(() => {
      this.bboActive = false;
      this.bboWatchdog = null;
    }, BBO_WATCHDOG_MS);
  }

  applyTrade(t: TradeInput): void {
    if (this.disposed) return;
    const ts = toEpochSeconds(t.exchange_timestamp);
    if (ts === null) return;
    // Drop a malformed print outright (mirror applyPriceTick) — one NaN/±Inf
    // price or volume would otherwise poison the developing bar's OHLC/volume
    // sums permanently. A non-positive price is equally invalid (no instrument
    // trades at ≤0) and would corrupt the low/close. Guard BEFORE touching dedup
    // state so a valid retransmission of the same trade_id is still accepted.
    if (!Number.isFinite(t.price) || t.price <= 0 || !Number.isFinite(t.volume) || t.volume < 0) return;
    // dedup: trade_id ring + non-decreasing exchange_timestamp guard.
    if (this.tradeSet.has(t.trade_id)) return;
    if (ts < this.lastTradeTs) return;
    this.tradeSet.add(t.trade_id);
    this.tradeRing.push(t.trade_id);
    if (this.tradeRing.length > TRADE_RING_CAP) {
      const evicted = this.tradeRing.shift();
      if (evicted !== undefined) this.tradeSet.delete(evicted);
    }
    this.lastTradeTs = ts;
    // TRADE drives price only when BBO has gone silent (>5s); always adds volume.
    const side = /sell/i.test(t.side) ? 'S' : 'B';
    this.applyToBuffer(ts, t.price, t.volume, side, !this.bboActive);
  }

  /* -- view / display (§2.5) ---------------------------------------------- */

  setTimeframe(tf: ChartTf): void {
    if (tf === this.tf) return;
    // Preserve the visible TIME SPAN across the bar-width change (operator
    // 2026-07-20): the same wall-clock window stays on screen re-expressed in the
    // new TF's bar count (clamped [MIN_VISIBLE, n]); at the live edge stay pinned,
    // scrolled back keep the same right-edge time. Unseeded → the default live view.
    const before = this.engine.getVisibleRange();
    const spanSec = before.cnt * TF_SECONDS[this.tf];
    this.tf = tf;
    this.reaggregate();
    const n = this.aggBuffer.length;
    if (n === 0 || spanSec <= 0 || before.toTs === null) {
      this.engine.applyLiveView();
      return;
    }
    const cnt = Math.min(n, Math.max(MIN_VISIBLE, Math.round(spanSec / TF_SECONDS[tf])));
    if (before.atLive) {
      this.engine.setView({ off: Math.max(0, n - cnt), cnt });
      return;
    }
    // rightmost new bar at/before the old right-edge time keeps the window anchored.
    let a = 0;
    let b = n - 1;
    while (a < b) {
      const m = (a + b + 1) >> 1;
      if (this.aggBuffer[m].time <= before.toTs) a = m;
      else b = m - 1;
    }
    this.engine.setView({ off: Math.max(0, a - cnt + 1), cnt });
  }

  getTimeframe(): ChartTf {
    return this.tf;
  }

  setChartType(t: ChartType): void {
    this.engine.setChartType(t);
  }

  setCursorMode(m: CursorMode): void {
    this.engine.setCursorMode(m);
  }

  setWheelMode(m: WheelMode): void {
    this.engine.setWheelMode(m);
  }

  setMarkerInfo(on: boolean): void {
    this.engine.setMarkerInfo(on);
  }

  /** Chart text is the global `data-chtext` attribute; the engine re-reads it. */
  setTextScale(): void {
    this.engine.applyTheme();
  }

  setDecimals(decimals: number): void {
    this.engine.setDecimals(decimals);
  }

  setTickSize(v: number): void {
    this.engine.setTickSize(v);
  }

  /** D500: hide the price layer so the heatmap behind it is readable. */
  setPriceHidden(hidden: boolean): void {
    this.engine.setPriceHidden(hidden);
  }

  /** D628: tells the engine the heatmap is painting behind it. */
  setHeatmapShown(shown: boolean): void {
    this.engine.setHeatmapShown(shown);
  }

  /** D629: room to the right of the newest bar. */
  setChartShift(on: boolean): void {
    this.engine.setChartShift(on);
  }

  setSessions(sessions: readonly SessionSpec[]): void {
    this.engine.setSessions(sessions);
  }

  /** Per-session shading gate (P4b sessions gear); `null` shades every session. */
  setSessionEnabled(map: Record<string, boolean> | null): void {
    this.engine.setSessionEnabled(map);
  }

  setLevels(levels: LevelsData | null): void {
    this.engine.setLevels(levels);
  }

  setOverlayFlags(flags: OverlayFlags): void {
    this.engine.setOverlayFlags(flags);
  }

  /** Market-closed watermark gate (round-4 FIX 6) — mirrors the flag setters. */
  setMarketClosed(closed: boolean): void {
    this.engine.setMarketClosed(closed);
  }

  /** D13's roll epoch (`HELLO.product.roll_epoch`); `null` draws no marker.
   *
   *  Held here rather than in the overlay hook's rings because it is a fact
   *  about the CONTRACT, not an event on the tape: `resetForProduct` clears the
   *  rings and must not clear this, since the roll is exactly when the reset
   *  happens and the marker is exactly what explains it. */
  setRollEpoch(epoch: number | null): void {
    this.rollEpoch = epoch;
    this.engine.invalidate();
  }

  getRollEpoch(): number | null {
    return this.rollEpoch;
  }

  /** Register a P4b overlay draw fn into the engine's single pass (D22 seam). */
  registerOverlay(overlay: Parameters<ChartEngine['registerOverlay']>[0]): () => void {
    return this.engine.registerOverlay(overlay);
  }

  /** The ONE pointer client the engine consults BEFORE starting a drag-to-pan
   *  (drawing tools, spec §5). `null` restores plain pan on every press. */
  setPointerClient(client: PointerClient | null): void {
    this.engine.setPointerClient(client);
  }

  /** Schedule one coalesced redraw (overlay ring updates that don't touch levels). */
  invalidate(): void {
    this.engine.invalidate();
  }

  setHistoryState(s: HistoryState): void {
    this.engine.setHistoryState(s);
  }

  /**
   * Toolbar zoom (P4): change the visible bar count by the wheel factor (1.18),
   * anchored at the RIGHT EDGE — the newest visible bar stays the newest visible
   * bar (`off + cnt` end pinned; at the live edge this keeps the view pinned to
   * live). `dir 1` = zoom in (fewer bars), `-1` = zoom out; `cnt` clamps to
   * [MIN_VISIBLE, n] exactly as the engine wheel path does.
   */
  zoomBy(dir: 1 | -1): void {
    const { off, cnt, total: n } = this.engine.getVisibleRange();
    if (n === 0) return;
    const nc = Math.round(Math.min(n, Math.max(MIN_VISIBLE, dir === 1 ? cnt / ZOOM_FACTOR : cnt * ZOOM_FACTOR)));
    // Pin the RIGHT EDGE (`end = off + cnt`, the newest visible bar): grow/shrink LEFTWARD.
    // When zooming out would run the left edge past the loaded left boundary, `off` clamps to 0
    // and `cnt` shrinks to the available left span (`end`) rather than the window sliding RIGHT
    // toward live — so the newest visible bar never moves. At the live edge `end === n`, so
    // `off` stays pinned and `cnt` grows toward `n` (still at live).
    const end = off + cnt;
    const off2 = Math.max(0, end - nc);
    this.engine.setView({ off: off2, cnt: end - off2 });
    // Zoom-out whose leftward growth is capped by the loaded left boundary (off clamped to 0)
    // can't show the requested older span — mirror the wheel zoom-out gesture and fire the
    // "load older history" intent (§4.9) so repeated '-' pages older bars in instead of the
    // window sliding right. Covers both the fully-visible short seed and a scrolled-back view
    // whose left edge has reached bar 0.
    if (dir === -1 && off2 === 0) this.emitOlderIntent();
  }

  /**
   * Control-bar pan (U1): walk the visible window along the time scale without
   * changing the zoom. `dir -1` = older/left (`<`), `1` = newer/right (`>`).
   *
   * The step is the wheel's own, `panView` at `PAN_FRACTION` of the visible count,
   * reused rather than restated so the buttons and the wheel cannot drift apart;
   * the same reason `zoomBy` above reuses `ZOOM_FACTOR`. No engine method is added:
   * `setView` already emits the visible-range change that drives ordinary paging,
   * which is the seam `zoomBy` uses too.
   *
   * The older-history emit is NOT redundant with that. `setView` deliberately never
   * fires the intent (`ChartEngine.ts:131-133`, "no auto-paging"), and the ordinary
   * range path in `useChartHistory` is gated on `!range.atLive`, so a buffer that
   * fits entirely on screen is at live forever and would page on neither route.
   * The test mirrors the DRAG crossing test (`ChartEngine.ts:588`) rather than the
   * wheel's pre-move one, because a click is a discrete gesture: the press that
   * WOULD cross the loaded edge asks for older bars, not the press after it.
   */
  panBy(dir: 1 | -1): void {
    const { off, cnt, total: n } = this.engine.getVisibleRange();
    if (n === 0) return; // R2 keeps the bar visible before hydration, so this is reachable
    this.engine.setView(panView({ off, cnt }, n, dir));
    const desiredOff = off + dir * Math.max(1, Math.round(cnt * PAN_FRACTION));
    if (desiredOff < 0) this.emitOlderIntent();
  }

  jumpToLive(): void {
    // Snap to the live edge PRESERVING the current zoom — the return-to-live chip
    // must not recompute the 60%-of-buffer seed view, which over a paged-up buffer
    // zooms out to near-minimum bar size. Unseeded view (cnt 0) → default live view.
    const n = this.aggBuffer.length;
    const { cnt } = this.engine.getView();
    if (n > 0 && cnt > 0) {
      const c = Math.min(cnt, n);
      this.engine.setView({ off: Math.max(0, n - c), cnt: c });
    } else {
      this.engine.applyLiveView();
    }
  }

  scrollToTs(tsEpoch: number): boolean {
    // Pass the active TF's bucket width so a ts inside the developing (last)
    // bucket counts as in-window instead of being rejected as "outside buffer".
    return this.engine.scrollToTs(tsEpoch, TF_SECONDS[this.tf]);
  }

  flashAt(tsEpoch: number): void {
    this.engine.flashAt(tsEpoch);
  }

  getVisibleRange(): VisibleRange {
    return this.engine.getVisibleRange();
  }

  getPlotFrame(): PlotFrame | null {
    return this.engine.getPlotFrame();
  }

  onVisibleRangeChange(cb: (r: VisibleRange) => void): () => void {
    return this.engine.onVisibleRangeChange(cb);
  }

  /**
   * Subscribe to HISTORY-load changes of the raw 1-min buffer (initial load,
   * reconnect re-hydrate, scroll-back prepend) — the overlay hydrate fans out over
   * the newly-loaded bar span. Fires ONLY on history mutations, never on live ticks.
   */
  onHistoryChange(cb: () => void): () => void {
    this.historyListeners.add(cb);
    return () => {
      this.historyListeners.delete(cb);
    };
  }

  private emitHistoryChange(): void {
    for (const cb of this.historyListeners) cb();
  }

  /** Explicit user "load older history" gesture (wheel/drag past the left edge or
   *  toolbar zoom-out on a fully-visible buffer, §4.9). */
  onOlderHistoryIntent(cb: () => void): () => void {
    const offEngine = this.engine.onOlderHistoryIntent(cb);
    this.olderIntentListeners.add(cb);
    return () => {
      offEngine();
      this.olderIntentListeners.delete(cb);
    };
  }

  private emitOlderIntent(): void {
    for (const cb of this.olderIntentListeners) cb();
  }

  setOhlcSink(fn: ((bar: MinuteBar | null) => void) | null): void {
    this.engine.setOhlcSink(fn);
  }

  setMarkerInfoSink(fn: Parameters<ChartEngine['setMarkerInfoSink']>[0]): void {
    this.engine.setMarkerInfoSink(fn);
  }

  /** Take the marker card down from outside the engine. `Escape` goes through here
   *  rather than hiding the host, because the engine holds a `markerShown` latch that
   *  a card hidden behind its back never resets. */
  clearMarkerCard(): void {
    this.engine.clearMarkerCard();
  }

  /** Where a marker card may be placed (MH6b). */
  plotRect(): ReturnType<ChartEngine['plotRect']> {
    return this.engine.plotRect();
  }

  attachAffordances(a: Parameters<ChartEngine['attachAffordances']>[0]): void {
    this.engine.attachAffordances(a);
  }

  applyTheme(): void {
    this.engine.applyTheme();
  }

  /** Access the engine (golden route / P4b overlay registration). */
  getEngine(): ChartEngine {
    return this.engine;
  }

  currentGeneration(): number {
    return this.generation;
  }

  /** Product change: clear buffers/dedup/watchdog + bump the generation token. */
  resetForProduct(): number {
    this.rawBars = [];
    this.dailyRows = [];
    this.dailyNormalized = [];
    this.tradeRing.length = 0;
    this.tradeSet.clear();
    this.lastTradeTs = 0;
    this.bboActive = false;
    if (this.bboWatchdog !== null) {
      this.clearTimeoutFn(this.bboWatchdog);
      this.bboWatchdog = null;
    }
    this.aggBuffer = [];
    this.engine.setBars(this.aggBuffer);
    // The next draw empties the hit index, but nothing takes the CARD down, so it
    // would survive the switch naming a mark from the product just left (F7).
    this.engine.clearMarkerCard();
    this.engine.setSeeded(false); // close the draw gate until the next history seed (P3)
    this.engine.setHistoryState('idle');
    this.generation += 1;
    return this.generation;
  }

  destroy(): void {
    this.disposed = true;
    if (this.bboWatchdog !== null) {
      this.clearTimeoutFn(this.bboWatchdog);
      this.bboWatchdog = null;
    }
    this.engine.destroy();
  }

  /* -- internals ---------------------------------------------------------- */

  /** Full re-aggregation of the shared buffer (TF/product/history changes). */
  private reaggregate(): void {
    if (this.tf === '1D') {
      const { openEpoch, tradeDateEpoch } = currentSessionAnchor();
      this.aggBuffer = assembleDailyBuffer(this.dailyNormalized, this.rawBars, openEpoch, tradeDateEpoch);
    } else {
      this.aggBuffer = aggregateBars(this.rawBars, TF_SECONDS[this.tf]);
    }
    this.engine.setBars(this.aggBuffer);
  }

  /**
   * Fold one price/volume sample into the 1-min buffer + the last aggregated
   * bucket. `updatePrice=false` (BBO active) adds only volume. Out-of-order
   * (older-than-newest) samples are ignored — the buffer is append-forward.
   */
  private applyToBuffer(
    tsSec: number,
    price: number,
    volume: number,
    side: 'B' | 'S' | null,
    updatePrice: boolean,
  ): boolean {
    if (this.disposed) return false;
    const minuteBucket = Math.floor(tsSec / MINUTE) * MINUTE;
    const rawLast = this.rawBars[this.rawBars.length - 1] as MinuteBar | undefined;
    if (rawLast && minuteBucket < rawLast.time) return false; // out of order

    const bidAdd = side === 'B' ? volume : 0;
    const askAdd = side === 'S' ? volume : 0;

    if (!rawLast || minuteBucket > rawLast.time) {
      const openPx = updatePrice ? price : rawLast ? rawLast.close : price;
      this.rawBars.push({
        time: minuteBucket,
        open: openPx,
        high: openPx,
        low: openPx,
        close: openPx,
        volume,
        bidVolume: bidAdd,
        askVolume: askAdd,
      });
      if (updatePrice) {
        const b = this.rawBars[this.rawBars.length - 1];
        b.high = Math.max(b.high, price);
        b.low = Math.min(b.low, price);
        b.close = price;
      }
      // Enforce the 168h ceiling on the live-append path (front-drop the oldest
      // bars outside the window). `minuteBucket` is the just-pushed newest bar,
      // so it is never dropped (RAW_BUFFER_SPAN_S > 0).
      const oldestAllowed = minuteBucket - RAW_BUFFER_SPAN_S;
      let drop = 0;
      while (drop < this.rawBars.length && this.rawBars[drop].time < oldestAllowed) drop += 1;
      if (drop > 0) this.rawBars.splice(0, drop);
    } else {
      // same minute
      rawLast.volume += volume;
      rawLast.bidVolume += bidAdd;
      rawLast.askVolume += askAdd;
      if (updatePrice) {
        if (price > rawLast.high) rawLast.high = price;
        if (price < rawLast.low) rawLast.low = price;
        rawLast.close = price;
      }
    }

    this.syncLastBucket();
    return true;
  }

  /** Recompute the last aggregated bucket from the raw tail; follow the live edge. */
  private syncLastBucket(): void {
    if (this.tf === '1D') {
      // developing daily candle — rebuild ONLY the current-session-slice candle from the
      // cached normalized daily rows (no per-tick re-normalize / full-buffer scan).
      const prevN = this.aggBuffer.length;
      const { openEpoch, tradeDateEpoch } = currentSessionAnchor();
      this.aggBuffer = assembleDailyBuffer(this.dailyNormalized, this.rawBars, openEpoch, tradeDateEpoch);
      this.engine.setBars(this.aggBuffer);
      this.followOrInvalidate(prevN, this.aggBuffer.length);
      return;
    }
    const tfSec = TF_SECONDS[this.tf];
    const rawLast = this.rawBars[this.rawBars.length - 1];
    if (!rawLast) return;
    const bucket = Math.floor(rawLast.time / tfSec) * tfSec;
    // aggregate the raw bars belonging to this bucket
    let i = this.rawBars.length - 1;
    while (i >= 0 && this.rawBars[i].time >= bucket) i--;
    const slice = this.rawBars.slice(i + 1);
    const [aggBar] = aggregateBars(slice, tfSec);
    if (!aggBar) return;
    const prevN = this.aggBuffer.length;
    const last = this.aggBuffer[prevN - 1];
    if (last && last.time === bucket) {
      this.aggBuffer[prevN - 1] = aggBar;
      this.engine.invalidate();
    } else {
      this.aggBuffer.push(aggBar);
      this.followOrInvalidate(prevN, this.aggBuffer.length);
    }
  }

  private followOrInvalidate(prevN: number, n: number): void {
    if (n > prevN) this.engine.setView(followLive(this.engine.getView(), prevN, n));
    else this.engine.invalidate();
  }
}

/** Dedup a bar list by `time` (newest wins) + sort ascending. */
function dedupSortByTime(bars: readonly MinuteBar[]): MinuteBar[] {
  const byTime = new Map<number, MinuteBar>();
  for (const b of bars) byTime.set(b.time, b);
  return [...byTime.values()].sort((a, b) => a.time - b.time);
}
