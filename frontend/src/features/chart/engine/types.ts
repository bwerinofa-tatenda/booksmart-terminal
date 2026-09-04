/**
 * Engine types (D22). The custom canvas chart engine is a TYPED PORT of the
 * mockup `<script>` renderer (`docs/frontend-v2-mockup.html`) — `view={off,cnt}`
 * index-based viewport, ONE immediate-mode draw pass. These types describe the
 * data the engine draws; NONE of it lives in React state (§0 lesson — all render
 * internals live in the engine/controller, React sees declarative props only).
 */

import type { ChartTf, ChartType, CursorMode, WheelMode } from '../../../store/chartSettings';
import type { ChText } from '../../../store/theme';
// Type-only, so it is erased at build and adds no runtime edge from engine/ to overlays/.
import type {
  BiasGroup,
  EventPinLive,
  LargeTradeLive,
  NewsGroup,
  ReactionPinLive,
  SignalPinLive,
  VpBin,
} from '../overlays/data';
import type { BandGeom } from '../overlays/bandIndex';
import type { MarkGeom } from '../overlays/hitIndex';
import type { Bands } from './bands';

export type { ChartTf, ChartType, CursorMode, WheelMode };

/** One aggregated OHLCV bar (r2 `MinuteBar` shape). `time` = bucket-start epoch SECONDS. */
export interface MinuteBar {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  bidVolume: number;
  askVolume: number;
}

/** Index-based viewport: `off` = first visible bar index, `cnt` = visible count. */
export interface ViewState {
  off: number;
  cnt: number;
}

/** Inclusive visible range (drives relative marker sizing + scroll-back paging). */
export interface VisibleRange {
  /** first visible bar index. */
  off: number;
  /** visible bar count. */
  cnt: number;
  /** total bar count. */
  total: number;
  /** epoch SECONDS of the first visible bar (`null` when empty). */
  fromTs: number | null;
  /** epoch SECONDS of the last visible bar (`null` when empty). */
  toTs: number | null;
  /** true when the newest bar is visible (return-to-live is hidden). */
  atLive: boolean;
}

/** #histpill state (drives the boundary affordance). */
export type HistoryState = 'idle' | 'loading' | 'start' | 'error';

/** Resolved theme tokens read via `getComputedStyle` per draw (D25 — never cached). */
export interface ChartTokens {
  bg: string;
  line: string;
  ink: string;
  mid: string;
  low: string;
  bull: string;
  bear: string;
  acc: string;
  bg3: string;
  warn: string;
}

/* -- level / overlay data (mockup `levelsFor` shape; P4b feeds live data) --- */

/** `cob` was a member until G7 removed the resting-size chip. Nothing composes it now:
 *  key levels resolve to sup/res/con, GEX to gex/zg, and resting size is drawn rather
 *  than chipped. A member with no producer and no `.lvl.<cls>` rule in `chart.css` would
 *  be a chip that renders with no border colour. */
export type LevelClass = 'res' | 'sup' | 'gex' | 'zg' | 'con';

/** A horizontal level line + its right-gutter label (mockup `.lvl`). */
export interface LevelLine {
  px: number;
  cls: LevelClass;
  d: string;
  /** Measurement start (epoch s) — the line draws from this time to the right edge
   *  (operator 2026-07-19 "extend for as far as they are measured"). Absent → full
   *  pane width. Anchors left of the loaded window clamp to the left edge; anchors
   *  right of the visible window skip the line (the gutter chip still renders). */
  fromTime?: number;
  /** Per-line stroke alpha (liquidity brightness ∝ resting size). Absent → the
   *  class default (kl 0.55 / gex-zg 0.8). */
  alpha?: number;
  /** Measurement end (epoch s) — history-layer segments are bounded [fromTime,
   *  toTime]; absent → the line runs to the price axis. */
  toTime?: number;
  /** Liquidity heatline: (ts, alpha) samples — the line draws as step segments
   *  whose brightness follows the zone's resting size OVER TIME. ≥2 entries
   *  required; absent/short → the uniform `alpha` stroke. */
  heat?: readonly { t: number; a: number }[];
  /** Stroke width (px) — high-liquidity zones draw thicker (≥half the max resting
   *  size → 2). Absent → 1. */
  w?: number;
  /** Which of the CURRENT session's value-area levels this is, if it is one (G13, plan
   *  section 7.4). The identity used to survive only inside `d`, so the draw pass could
   *  not tell the three apart from any other level without matching on the label, and
   *  `d` is appended to by the COB merge and the naked pass. The prior-day trio is not
   *  marked: it is a different measurement and section 7.3 dashes this session's three.
   *
   *  Deliberately NOT read from `VpBandSpec`'s copy of the same prices, and see the
   *  warning there: that spec is null whenever the band is off or collapsed, while the
   *  dashing is unconditional, so sourcing this from it would make the dash conditional
   *  on a band that need not be drawn. */
  va?: 'poc' | 'vah' | 'val';
  /** Which of the GEX overlay's lines this is, if it is one (MH9 C2). Same reason as
   *  `va` above: two of the seven are walls and five are ladder strikes, and that
   *  identity survived only inside `d`, which no consumer can parse. */
  gex?: 'call' | 'put' | 'ladder';
  /** DE-42: `false` suppresses this level's LABEL-GUTTER CHIP. The line still draws, so
   *  this is not a second master toggle. ABSENT means push, which is why only suppression
   *  is ever written and no existing construction site had to change.
   *
   *  Decided at compose time, where the gear already is. `DrawContext` carries no gear,
   *  so a draw-time decision would mean plumbing one through `ChartEngine`. */
  chip?: boolean;
}

/** A resting-order block (mockup `lvls.cob`). No description field: the band prints the
 *  size itself (`engine/restingBand.ts`), and G7 removed the gutter chip that was the
 *  only reader of the composed "RESTING {size}" string. */
export interface CobLevel {
  px: number;
  size: number;
}

/** A liquidity stack/pull EVENT (one wire marker). The draw pass clusters events
 *  that land within ~a bar width × a label height in SCREEN space and renders the
 *  cluster's NET exactly like a single event (`STACK +40`) — zooming in dissolves
 *  groups back into singles (operator design 2026-07-20). */
export interface LqmMark {
  px: number;
  side: 'stack' | 'pull';
  /** signed liquidity delta (raw wire volume_delta) — summed per cluster. */
  dv: number;
  /** event ts (epoch s) — anchors the bar; off-window events are culled. */
  t: number;
}

/**
 * One DRAWN stack/pull cluster. Clustering is SCREEN-space and happens inside the draw
 * pass, so nothing upstream holds these numbers — the hover card can only get them by
 * being handed the cluster the pass built (`engine/levelsOverlay.ts`).
 */
export interface LqmCluster {
  x: number;
  ySum: number;
  wSum: number;
  net: number;
  lastSide: 'stack' | 'pull';
  lastT: number;
  /** MH4: the composition `net` throws away. Partitioned on the SIGN of each event's
   *  `dv`, so `stackSum + pullSum === net` holds whatever the producer sent. */
  stackSum: number;
  pullSum: number;
  count: number;
  firstT: number;
}

/** A large-trade bubble keyed by bar index (mockup `cur.lts`). */
interface LargeTradeMark {
  i: number;
  px: number;
  side: 'B' | 'S';
  size: number;
}

/**
 * The mockup `levelsFor` output — the reference level set the P4a levels overlay
 * renders. P4b replaces this static shape with live-derived data + the key-level
 * composition table, per-overlay gears, and D10 marker sizing.
 */
export interface LevelsData {
  kl: LevelLine[];
  /** per-session history segments (bounded [fromTime, toTime], dimmed, chip-less;
   *  optional — absent on the P4a static fixtures + when the gear is OFF). */
  hist?: LevelLine[];
  /** walls first (call, put when present), then the top-5 |GEX| field strikes. */
  gex: LevelLine[];
  zg: LevelLine | null;
  cob: CobLevel[];
  lqm: LqmMark[];
  /** MIN SIZE threshold applied to each stack/pull cluster's NET in the draw pass
   *  (operator 2026-07-21); 0/absent = off. Not a per-event filter — see stackPull.ts. */
  lqmMinSize?: number;
  /** cap on the number of drawn stack/pull CLUSTERS (newest-first) — applied draw-side
   *  after netting so tiny events can't evict large marks; absent = uncapped. */
  lqmMaxMarks?: number;
  lts: LargeTradeMark[];
  /** The volume + delta profile band, or null when it must not be drawn (gear off, no
   *  bins, or no known bin width). **Null rather than an empty spec, deliberately**:
   *  the gutter redesign's GD2 decides its 379 px layout on `vpBand !== null`, so an
   *  empty-but-present spec would give it a wide gutter with nothing in it. Absent on
   *  the P4a static fixtures, which predate the band. */
  vpBand?: VpBandSpec | null;
}

/** What `drawProfileBand` needs, resolved in compose where every other gear is (V6).
 *  The three levels are this band's own copy for the value-area classification and the
 *  tags; the gutter plan's G13 puts POC/VAH/VAL on the levels payload separately,
 *  because its dashing is unconditional and this field is not. Do not merge them. */
export interface VpBandSpec {
  bins: readonly VpBin[];
  /** House bin width (cluster_ticks × tick_size) — one bin's price extent. */
  binSize: number;
  /** Null below the occupied-bin floor. The bars still draw; the level line and the tag are
   *  skipped for whichever of the three is absent. */
  poc: number | null;
  vah: number | null;
  val: number | null;
  /** Draw the three value-area names inside the band (R8, ruling 4 of 2026-08-18). Off
   *  leaves the band unnamed rather than returning the names to the label gutter, which
   *  ruling 6 closed to them on an axis of its own. */
  tags: boolean;
}

/** Master overlay enable flags (mockup `state.ov`). */
export interface OverlayFlags {
  kl: boolean;
  cob: boolean;
  lt: boolean;
  gex: boolean;
  sess: boolean;
  pins: boolean;
  lqm: boolean;
}

export function defaultOverlayFlags(): OverlayFlags {
  // lqm off per operator order 2026-07-18, cob on per D459; mirrors OVERLAY_DEFAULTS.
  return { kl: true, cob: true, lt: true, gex: true, sess: true, pins: false, lqm: false };
}

/** A gutter chip the overlay pass pushes for collision-stacked DOM rendering. */
export interface GutterItem {
  px: number;
  cls: LevelClass;
  d: string;
}

/**
 * One entry in the per-frame hit index (MH1, D453): where a mark was DRAWN, and the row
 * it was drawn from. The pass pushes, `ChartEngine.hitMark` picks.
 *
 * The payload is the wire row BY REFERENCE rather than resolved card text. Resolving it
 * here would format every drawn mark on every frame, which is the per-frame cost the
 * perf gate exists to keep off this path; it resolves once, on hover.
 */
export type MarkHit = MarkGeom &
  (
    | { kind: 'largeTrade'; mark: LargeTradeLive }
    | { kind: 'absorption' | 'sweep'; mark: EventPinLive }
    | { kind: 'reaction'; mark: ReactionPinLive }
    | { kind: 'signal'; mark: SignalPinLive }
    // Its own member rather than a flag on `signal`: the card must be unable to print an
    // entry, a stop or a target for it, and a shared member would make that a runtime rule.
    // A GROUP rather than one mark, because emissions burst and the axis is bar-quantised.
    // `under` is a release the capsule covers whole (D482). That tablet draws a lip and
    // pushes nothing, so this entry is the only route to it, and the field sits here
    // rather than on the geometry because only this member can ever carry one.
    | { kind: 'bias'; mark: BiasGroup; under?: NewsGroup }
    // A group for the same reason bias is one: releases cluster on the half hour and the
    // axis is bar-quantised, so one bar can hold a print and the headline about it.
    | { kind: 'news'; mark: NewsGroup }
    | { kind: 'lqm'; mark: LqmCluster }
  );

/** The contract roll as the marker overlay knows it (MH7). A moment and nothing else:
 *  `HELLO.product.roll_epoch` is a number, and which contract it rolled FROM is not on
 *  the wire, so the card cannot name the two months without new server data. */
export interface RollMark {
  /** roll epoch seconds, the SERVER's. */
  t: number;
}

/**
 * One entry in the per-frame BAND index (MH7, D453): where a LINE or a BLOCK was drawn.
 *
 * A second tier beside `MarkHit` rather than more members of it, because a band and a
 * disc cannot share one nearest-centre rule. `ChartEngine.hitMark` tries the discs
 * first and reaches this only on a miss.
 */
export type BandEntry = BandGeom &
  (
    | { kind: 'level'; mark: LevelLine }
    | { kind: 'cob'; mark: CobLevel }
    | { kind: 'roll'; mark: RollMark }
  );

/** A picked band, carrying the point the card is anchored against. Computed at pick
 *  time from the pointer, because a level spans the plot and has no single point. */
export type BandHit = BandEntry & { x: number; y: number };

/** Anything the marker hover can publish. */
export type HoverHit = MarkHit | BandHit;

/**
 * The per-draw context handed to overlay draw functions (D22 seam). Overlays draw
 * onto the SAME canvas inside the ONE pass — a second synced canvas is FORBIDDEN.
 */
export interface DrawContext {
  ctx: CanvasRenderingContext2D;
  W: number;
  H: number;
  /** the whole right chrome in px, i.e. `bands.chrome`. Kept as its own field because
   *  most overlays only need the plot's right edge (`W - gut`) and not the bands. */
  gut: number;
  /** every x boundary of the right chrome (GD1). Overlays that draw INTO a band read
   *  it from here rather than deriving a position from `gut`. */
  bands: Bands;
  padT: number;
  padB: number;
  FS: number;
  hi: number;
  lo: number;
  /** price → y pixel. */
  px2y: (v: number) => number;
  /** visible-bar index → x pixel (bar center). */
  i2x: (i: number) => number;
  /** y pixel → price. Inverse of `px2y`; the crosshair chip reads the same one. */
  y2px: (y: number) => number;
  /** x pixel → FRACTIONAL visible-bar index. Exact inverse of `i2x` — NOT the
   *  crosshair's slot-containment floor, which asks a different question and sits
   *  half a slot away. Fractional on purpose: rounding it would re-snap a placed
   *  drawing anchor to a bar centre (drawing-tools spec §3). */
  x2i: (px: number) => number;
  /** visible bars slice. */
  vb: readonly MinuteBar[];
  /** The newest close in the WHOLE buffer, which is not `vb`'s last bar once the view is
   *  scrolled back. The resting band splits its colours on it, and the last-price line
   *  draws at it. */
  lastPx: number;
  /** The newest bar's time in the WHOLE buffer, the `lastPx` sibling. `vb[n-1].time ===
   *  lastTs` is what "the view is at the live edge" means, and it is the only form of that
   *  question immune to the tape pausing: a clock test also answers false on the CME
   *  break, on a weekend, and after any missed print. */
  lastTs: number;
  /** first visible bar index in the full buffer (mockup `vo`). */
  vo: number;
  colors: ChartTokens;
  decimals: number;
  /** The product's tick, from the HELLO facts. `0` until it lands, so an overlay that
   *  bins in ticks must fall back rather than divide by it. */
  tickSize: number;
  levels: LevelsData | null;
  ov: OverlayFlags;
  /** rgba() mixer (mockup `mix`). */
  mix: (hex: string, alpha: number) => string;
  /** format a price to the product decimals. */
  fmt: (v: number) => string;
  /** push a right-gutter chip (collision-stacked + rendered after the pass). */
  pushGutter: (item: GutterItem) => void;
  /** push ONE entry per DRAWN mark into this frame's hit index (MH1). A mark that was
   *  culled, gated off, or filtered out pushes nothing, so the index and the pixels
   *  cannot disagree.
   *
   *  Absent when the marker info toggle is off (MH6). Optional rather than a no-op so
   *  that `pushHit?.({...})` evaluates no argument, which is what makes the index cost
   *  nothing when the feature is unused rather than merely go unread. */
  pushHit?: (hit: MarkHit) => void;
  /** push ONE entry per DRAWN band into this frame's band index (MH7). Same contract as
   *  `pushHit`, including the optionality: absent when the toggle is off. */
  pushBand?: (band: BandEntry) => void;
}

/**
 * An overlay registered into the single draw pass (D22). `draw` runs inside the
 * pass and may push gutter chips. (Overlays no longer extend the y-range — it is
 * candles-fit per operator order 2026-07-18; off-range levels are culled.)
 */
export interface Overlay {
  draw: (dc: DrawContext) => void;
}

/**
 * The pane geometry at POINTER time — the same maps `DrawContext` carries, but
 * recomputed outside the draw pass (a press does not happen inside one).
 * `x`/`y` are CSS pixels relative to the canvas.
 */
export interface HitContext {
  x: number;
  y: number;
  /** price → y pixel. */
  px2y: (v: number) => number;
  /** visible-bar index → x pixel (bar center); accepts a FRACTIONAL index. */
  i2x: (i: number) => number;
  /** y pixel → price. */
  y2px: (y: number) => number;
  /** x pixel → fractional visible-bar index. */
  x2i: (px: number) => number;
  /** visible bars slice — for the ts ⇄ index conversion. */
  vb: readonly MinuteBar[];
}

/**
 * The plot geometry a per-frame layer OUTSIDE this canvas needs (the heatmap mount).
 * `HitContext` answers "where is this pointer"; this answers "where is the plot, and what
 * time and price does it span", which no other seam publishes: `computeYRange` runs inside
 * the draw pass and `VisibleRange` carries no pixels.
 *
 * `opens` holds the VISIBLE bars only, so a gap in it is a gap in the tape. x is bar-index
 * based, so a closed session occupies no width and ONE linear time window over `plotW`
 * cannot align; a reader splits `opens` into contiguous runs and maps each run separately.
 */
export interface PlotFrame {
  /** css px, the plot's top edge inside the canvas. */
  padT: number;
  padB: number;
  /** css px, the canvas width less the right chrome. */
  plotW: number;
  plotH: number;
  /** visible bars plus the right-edge pad, so always `>= opens.length`. */
  slots: number;
  /** open time (epoch SECONDS) of each visible bar, ascending. */
  opens: readonly number[];
  /** the drawn price range: `computeYRange` over the visible bars. */
  hi: number;
  lo: number;
}

/**
 * ONE optional pointer client the engine consults BEFORE it starts a drag-to-pan
 * (drawing-tools spec §5). The engine already owns `pointerdown/move/up` on the
 * canvas and calls `setPointerCapture`; a layer that added its own listeners would
 * RACE it for the same primary-button press, and whichever captured the pointer
 * first would starve the other. First refusal instead: the client returns true to
 * claim the press, and the engine then routes move/up to it and does not pan. Pan
 * runs exactly when the client declines, so the default experience is unchanged
 * whenever no tool is armed and nothing is selected.
 */
export interface PointerClient {
  /** true = "I own this press" → the engine does NOT pan and routes move/up here. */
  onPointerDown: (e: PointerEvent, hc: HitContext) => boolean;
  onPointerMove: (e: PointerEvent, hc: HitContext) => void;
  onPointerUp: (e: PointerEvent) => void;
  /** Hover affordance only (cursor / highlight). Never claims the pointer. */
  onHoverMove?: (e: PointerEvent, hc: HitContext) => void;
}

/** Chart-text factor (mockup FS map). */
export const FS_MAP: Record<ChText, number> = { xs: 7.5, s: 8.5, m: 9.5, l: 11, xl: 12.5 };
