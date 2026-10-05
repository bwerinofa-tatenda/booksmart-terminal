/**
 * The heatmap renderer, taking a column source rather than a transport.
 *
 * Phase 3's ruling is live-only, and the one thing it owes the future is this
 * seam: the engine's input is `HeatmapHistoryColumn`, which the live socket
 * path already produces through `decodeBkh2` and which `fetchHeatmapHistory`
 * already returns. Adding history later is then one call at a call site rather
 * than a rewrite here. `columnSource.contract.test.ts` reads this file's own
 * import list, so naming a transport breaks the build rather than the design.
 *
 * What is here is the GPU half of step 3.3c. The decisions are all made
 * elsewhere and tested without a GPU: `ring.ts` says whether a 50 ms grid slot
 * was received, `mapColumn.ts` places it, `renderState.ts` says how it should
 * be drawn, `reDerive.ts` says when the texture has to be rebuilt, and
 * `uploadRange.ts` walks a range of slots through all four. This file owns the
 * canvas, the context, the two textures and the shader, and nothing else.
 *
 * It is written to survive having no context at all. jsdom returns null from
 * `getContext('webgl2')`, so every GPU path is guarded and the CPU side keeps
 * working, which is what lets the seam contract run in a unit suite.
 *
 * The view shows all 4096 texture rows rather than the 2048 a column
 * occupies. The extra height is D17's walking room, and a POC that hid it
 * would hide the one thing the re-derive trigger exists to manage.
 */

import { MIN_ROW_PX, binIndex, binTicksFor } from '../../chart/engine/priceBins';
import type { HeatmapHistoryColumn } from '../column';
import { dirtyRange } from './dirtyRange';
import { MAX_DRAW_REGIONS, drawableRegions } from './drawableRegions';
import { DEFAULT_STYLE, FILTER_BAND, rawShare, styleUniforms, type HeatmapStyle, type StyleUniforms } from './palettes';
import { BAND_ROWS, TEX_ROWS, needsReDerive, viewportBaseFor } from './reDerive';
import { TREATMENT_CODE, carriesAnchor, carriesBook, columnTreatment } from './renderState';
import { COLUMN_PERIOD_MS, ColumnRing, RING_CAPACITY, absIdxOf, absIdxOfClose } from './ring';
import { viewForPrices, type PriceWindow, type PriceWindowView } from './priceWindow';
import { holdsNewest, viewForRing, type TimeWindowView } from './timeWindow';
import { uploadRange, type ColumnStaging } from './uploadRange';
import { widenColumn } from './widenColumn';

const REF_EVERY_COLUMNS = 20;

const VERTEX_SRC = `#version 300 es
void main() {
  // Three vertices covering the clip cube, so the draw needs no buffers.
  vec2 corner = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2));
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}
`;

const FRAGMENT_SRC = `#version 300 es
precision highp float;
precision highp int;

uniform highp usampler2D uBook;
uniform highp usampler2D uMeta;
uniform int uWindowColumns;
uniform int uFirstOffset;
uniform int uFirstSlot;
uniform int uCount;
uniform int uHold;
uniform int uCapacity;
uniform int uTexRows;
uniform float uRowAtBottom;
uniform float uRowSpan;
uniform vec2 uResolution;
uniform float uOriginX;
uniform int uBinRows;
uniform int uBinPhase;
uniform vec3 uRamp[7];
uniform vec3 uGround;
uniform vec3 uUnseeded;
uniform vec3 uScar;
uniform int uFilterUnit;
uniform float uFilterLevel;
uniform float uExposure;
uniform float uGamma;
uniform float uRingRef;

out vec4 fragColor;

// D18: one intensity ramp on bid + ask, no side hue. Bid and ask never share a
// price in a book that is not crossed, so one plane carries the information.
// Seven stops so thermal can carry a warm top without losing its cool half.
vec3 ramp(float t) {
  float s = t * 6.0;
  int i = int(min(floor(s), 5.0));
  return mix(uRamp[i], uRamp[i + 1], s - float(i));
}

void main() {
  // x is a column of the CHART's window, not of what the ring holds. The two
  // are the same only when the chart is showing exactly two minutes; every
  // other span leaves columns the ring cannot answer for, and those draw
  // unseeded rather than stretching the data over them.
  //
  // uOriginX is the region's left edge in device pixels, and it is zero for a
  // whole-canvas draw. gl_FragCoord is framebuffer-relative, so restricting the
  // viewport to a bar run does NOT move it and every run would sample from x=0.
  int w = int((gl_FragCoord.x - uOriginX) / uResolution.x * float(uWindowColumns));
  int k = w - uFirstOffset;
  // A held window repeats its newest column over the empty tail (D629). The
  // tail past uCount + uHold is still unseeded.
  if (k >= uCount && k < uCount + uHold) {
    k = uCount - 1;
  }
  if (k < 0 || k >= uCount) {
    fragColor = vec4(uUnseeded, 1.0);
    return;
  }
  // Slots rather than absolute indices: an absolute index is about 3.4e10,
  // which neither a GLSL int nor a highp float represents exactly.
  int col = (uFirstSlot + k) % uCapacity;

  // y is a price of the CHART's pane, resolved to a texture row on the CPU:
  // both terms of uRowAtBottom are absolute tick indices in the tens of
  // thousands and their difference is in the hundreds, so the subtraction
  // happens there for the same reason x is handed a slot.
  int row = int(floor(uRowAtBottom + gl_FragCoord.y / uResolution.y * uRowSpan));
  if (row < 0 || row >= uTexRows) {
    fragColor = vec4(uUnseeded, 1.0);
    return;
  }

  uvec4 meta = texelFetch(uMeta, ivec2(col, 0), 0);
  if (meta.g == ${TREATMENT_CODE.scar}u) {
    fragColor = vec4(uScar, 1.0);
    return;
  }
  if (meta.g == ${TREATMENT_CODE.empty}u) {
    fragColor = vec4(uUnseeded, 1.0);
    return;
  }

  // Slot down, tick across (D440). The book is turned on its side so that a
  // whole column is one contiguous run of texels, which is what lets the
  // re-derive upload the ring in a single call.
  //
  // The bin is aggregated here rather than on upload because it follows zoom,
  // which moves every frame, while a column is uploaded once. MAX rather than
  // SUM: t normalises by the column's own p99, so a sum flattens the map (D500).
  int binStart = row - ((row + uBinPhase) % uBinRows);
  float size = 0.0;
  for (int i = 0; i < uBinRows; i++) {
    int r = binStart + i;
    if (r < 0 || r >= uTexRows) {
      continue;
    }
    uvec4 book = texelFetch(uBook, ivec2(r, col), 0);
    size = max(size, float(book.r) + float(book.g));
  }
  // One denominator across the ring when there is one, the column's own when
  // there is not. Zero is the fresh-engine case and is also the rollback.
  // heatT in palettes.ts is the definition; this mirrors it. The clamp lands
  // after the gain, so a level above the reference keeps the head room that
  // exposure spends. The filter reads rawShare, capped at 1 as it is.
  float ref = uRingRef > 0.0 ? uRingRef : float(meta.r);
  float raw = size / max(ref, 1.0);
  float t = pow(clamp(raw * uExposure, 0.0, 1.0), uGamma);
  float band = uFilterLevel * ${FILTER_BAND.toFixed(2)};
  float pass = (uFilterUnit == 1)
    ? smoothstep(uFilterLevel - band, uFilterLevel, min(raw, 1.0) * 100.0)
    : ((uFilterUnit == 2) ? smoothstep(uFilterLevel - band, uFilterLevel, size) : 1.0);
  vec3 colour = (size == 0.0) ? uGround : mix(uGround, ramp(t), pass);
  if (meta.g == ${TREATMENT_CODE.unconfirmed}u) {
    colour = mix(uGround, colour, 0.45);
  }
  fragColor = vec4(colour, 1.0);
}
`;

/** One row of the drawing buffer, as `debugSample` hands it to the gate. */
export interface HeatmapSample {
  /** Drawing-buffer size in device pixels, which is what the shader divided by. */
  width: number;
  height: number;
  /** `gl.getError()` taken after the read. Zero is the gate's hard requirement. */
  error: number;
  /** RGBA bytes, left to right. */
  pixels: number[];
}

/** What the hover reads out: the bin's largest level, and the bin's extent. */
export interface HeatSample {
  /** The tick the pixel's colour came from, since the aggregate is a max. */
  price: number;
  bid: number;
  ask: number;
  /** The bin's price extent, equal to `price` when the bin is one tick. */
  binLo: number;
  binHi: number;
}

/**
 * One slice of the canvas, drawn with its own linear time window.
 *
 * The chart's x axis is bar-index based, so a closed session occupies no width
 * and one linear window over the whole plot drifts by the width of every gap.
 * A region is a run of time-contiguous bars, in CSS pixels of the canvas.
 */
export interface DrawRegion {
  x0: number;
  x1: number;
  fromMs: number;
  toMs: number;
  /** From this instant the region holds the newest column across its empty tail. */
  holdFromMs?: number;
}

/**
 * Whether a context can hold the book texture at all.
 *
 * The texture is `TEX_ROWS` wide by `RING_CAPACITY` tall: a column is a texture
 * ROW, turned on its side by D440 so a range goes up in one call. The tick rows
 * are therefore the wide dimension, and they have bound since the fix cycle took
 * them to 4,096, against WebGL2's guaranteed minimum of 2,048: a conforming
 * device can refuse it. Pure and exported so it can be pinned without a context,
 * which jsdom cannot give.
 *
 * @param maxTextureSize what `gl.getParameter(gl.MAX_TEXTURE_SIZE)` answers.
 */
export function textureLimitOk(maxTextureSize: number): boolean {
  return maxTextureSize >= Math.max(RING_CAPACITY, TEX_ROWS);
}

interface Uniforms {
  windowColumns: WebGLUniformLocation | null;
  firstOffset: WebGLUniformLocation | null;
  firstSlot: WebGLUniformLocation | null;
  count: WebGLUniformLocation | null;
  hold: WebGLUniformLocation | null;
  capacity: WebGLUniformLocation | null;
  texRows: WebGLUniformLocation | null;
  rowAtBottom: WebGLUniformLocation | null;
  rowSpan: WebGLUniformLocation | null;
  resolution: WebGLUniformLocation | null;
  originX: WebGLUniformLocation | null;
  binRows: WebGLUniformLocation | null;
  binPhase: WebGLUniformLocation | null;
  ramp: WebGLUniformLocation | null;
  ground: WebGLUniformLocation | null;
  unseeded: WebGLUniformLocation | null;
  scar: WebGLUniformLocation | null;
  filterUnit: WebGLUniformLocation | null;
  filterLevel: WebGLUniformLocation | null;
  exposure: WebGLUniformLocation | null;
  gamma: WebGLUniformLocation | null;
  ringRef: WebGLUniformLocation | null;
}

function compile(gl: WebGL2RenderingContext, type: number, source: string): WebGLShader {
  const shader = gl.createShader(type);
  if (shader === null) {
    throw new Error('WebGL2 refused to create a shader');
  }
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    const log = gl.getShaderInfoLog(shader);
    gl.deleteShader(shader);
    throw new Error(`heatmap shader failed to compile: ${log ?? 'no log'}`);
  }
  return shader;
}

function link(gl: WebGL2RenderingContext): WebGLProgram {
  const program = gl.createProgram();
  if (program === null) {
    throw new Error('WebGL2 refused to create a program');
  }
  const vertex = compile(gl, gl.VERTEX_SHADER, VERTEX_SRC);
  const fragment = compile(gl, gl.FRAGMENT_SHADER, FRAGMENT_SRC);
  gl.attachShader(program, vertex);
  gl.attachShader(program, fragment);
  gl.linkProgram(program);
  gl.deleteShader(vertex);
  gl.deleteShader(fragment);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    const log = gl.getProgramInfoLog(program);
    gl.deleteProgram(program);
    throw new Error(`heatmap program failed to link: ${log ?? 'no log'}`);
  }
  return program;
}

/** An immutable integer texture. NEAREST is required: a mipmap default would
 * leave it incomplete, and `texelFetch` needs no filtering anyway. */
function integerTexture(
  gl: WebGL2RenderingContext, width: number, height: number,
): WebGLTexture {
  const texture = gl.createTexture();
  if (texture === null) {
    throw new Error('WebGL2 refused to create a texture');
  }
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RG16UI, width, height);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return texture;
}

export class HeatmapEngine {
  readonly canvas: HTMLCanvasElement;

  private readonly gl: WebGL2RenderingContext | null;
  private readonly ring: ColumnRing;
  private readonly staging: ColumnStaging | null;

  private program: WebGLProgram | null = null;
  private book: WebGLTexture | null = null;
  private metaTexture: WebGLTexture | null = null;
  private vao: WebGLVertexArrayObject | null = null;
  private uniforms: Uniforms | null = null;

  private ringRef: number | null = null;
  private ringRefEnabled = true;
  private columnsSinceRef = 0;
  private readonly refScratch = new Uint16Array(RING_CAPACITY);

  private window: { fromMs: number; toMs: number; holdFromMs?: number } | null = null;
  private priceWindow: PriceWindow | null = null;
  private viewportBaseTick: number | null = null;
  // Ticks spanned by one row of what the ring holds, off the arriving header.
  // Held rather than passed because the ring stores no header and `binPhase`
  // reads no column at all; DQ4's clear is what keeps it true of every slot.
  private pricePerRow = 1;
  private firstAbsIdx: number | null = null;
  private lastAbsIdx: number | null = null;
  private periodMs = COLUMN_PERIOD_MS;
  private style: StyleUniforms = styleUniforms(DEFAULT_STYLE);
  private droppedBackwardsCount = 0;
  private rebuildCount = 0;
  private warnedRegionCap = false;
  private disposed = false;

  // The default CREATES a canvas and never looks for one. Adopting a mounted
  // element would silently take the chart's, which `heatmapLayout.contract`
  // pins because nothing else here can see it.
  constructor(canvas: HTMLCanvasElement = document.createElement('canvas')) {
    this.canvas = canvas;
    this.ring = new ColumnRing({ capacity: RING_CAPACITY, rowCount: BAND_ROWS });

    const gl = canvas.getContext('webgl2', { antialias: false, depth: false });
    const limit = gl === null ? 0 : Number(gl.getParameter(gl.MAX_TEXTURE_SIZE));
    // Asked before `initGl`, which allocates the texture: on a device that
    // cannot hold it every later call is a no-op, the way jsdom already is.
    this.gl = gl !== null && textureLimitOk(limit) ? gl : null;
    if (gl !== null && this.gl === null) {
      // Released here because `dispose` cannot: it returns at its own null
      // check, and the browser holds a live context per canvas against a small
      // per-tab limit, so an unreleased refusal costs one on every mount.
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      console.warn('[heat] this device cannot hold the book texture', {
        limit,
        needed: Math.max(RING_CAPACITY, TEX_ROWS),
      });
    }
    // 39.3 MB, and `upload` is its only reader, so a refused context makes
    // every byte of it dead. jsdom is the case that bites: a suite holding a
    // dozen engines allocated half a gigabyte it could never upload.
    this.staging = this.gl === null ? null : {
      meta: new Uint16Array(RING_CAPACITY * 2),
      book: new Uint16Array(RING_CAPACITY * TEX_ROWS * 2),
    };
    if (this.gl !== null) {
      this.initGl(this.gl);
    }
  }

  /** Whether the constructor got a context it can hold the book in. False leaves
   *  every draw path a no-op, so anything hidden BEHIND the map has to ask. */
  get hasContext(): boolean {
    return this.gl !== null;
  }

  /**
   * Take columns in ascending `ts` order.
   *
   * One array, whatever produced it: the live ring, a history page, or
   * `joinColumns` over both. Nothing here asks which.
   */
  ingest(columns: readonly HeatmapHistoryColumn[]): void {
    if (this.disposed) {
      return;
    }
    // DQ4. The newest column decides the quantum, and everything arriving at
    // another one is dropped rather than padded: `widenColumn` pads at one
    // quantum and cannot bridge two, and the same `base_tick` addresses a
    // different price span either side of a change. A mixed page is NOT
    // transient: retention is 7 days (migration 0035), so for a week after a
    // change, scrolling back across it draws the older side empty.
    const quantum = columns[columns.length - 1]?.header.price_per_row ?? this.pricePerRow;
    if (quantum !== this.pricePerRow) {
      this.pricePerRow = quantum;
      this.clear();
    }
    // Normalised at the door, so nothing past this line asks how wide a stored
    // frame was. Positioning reads `base_tick`, which widening moves, so it
    // has to see the banded columns rather than the arriving ones.
    const banded = columns
      .filter((column) => column.header.price_per_row === quantum)
      .map((column) => widenColumn(column, BAND_ROWS));
    // An ingest is positioned once, up front, off the union of what it carries
    // and what the ring holds. Asking per column whether the arriving band fits
    // makes a trending page restage on headroom each restage has just spent.
    let restage = this.position(banded);

    for (const column of banded) {
      const absIdx = absIdxOfClose(column.ts, this.periodMs);
      // A late column must never reach `ring.write`, whose backwards branch
      // wipes every slot; through this loop that also inverts the drawn span,
      // because `firstAbsIdx` stays put while `lastAbsIdx` drops below it.
      if (this.lastAbsIdx !== null && absIdx < this.lastAbsIdx) {
        this.droppedBackwardsCount += 1;
        continue;
      }
      this.ring.write(column);
      const previous = this.lastAbsIdx;
      if (this.firstAbsIdx === null || absIdx < this.firstAbsIdx) {
        this.firstAbsIdx = absIdx;
      }
      this.lastAbsIdx = absIdx;

      // A moved base invalidates every column already staged, so the restage
      // rides on the first of the batch that lands rather than on the first
      // that was offered.
      const rebuild = restage;
      restage = false;
      if (rebuild) {
        this.rebuildCount += 1;
      }
      const range = dirtyRange({
        arriving: absIdx,
        previous,
        oldestDrawable: this.oldestDrawable(),
        rebuild,
      });
      this.upload(range.first, range.last);
    }
    this.columnsSinceRef += columns.length;
    if (this.ringRef === null || this.columnsSinceRef >= REF_EVERY_COLUMNS) {
      this.columnsSinceRef = 0;
      this.refreshRingRef();
    }
  }

  /**
   * Turn the ring denominator off, which restores the shipped per-column one.
   *
   * The documented rollback for this item. Flipping the field's initialiser to
   * `false` backs W4 out with no other edit, and gate phase 11 step 3 is what
   * proves that path still draws the shipped picture.
   */
  setRingRefEnabled(on: boolean): void {
    this.ringRefEnabled = on;
  }

  /**
   * The ring denominator when it is in force, null when it is not.
   *
   * One reader for both consumers: the picture and the hover readout have to
   * divide by the same number, and holding the switch in two places is what
   * let the rollback path disagree with itself.
   */
  private activeRingRef(): number | null {
    return this.ringRefEnabled ? this.ringRef : null;
  }

  /**
   * One denominator for every drawable column, so a level's colour is comparable
   * across the ring instead of against whichever 60-second p99 was current when
   * its own column was sampled.
   *
   * The median, not a high percentile: a 26-second spike is a fifth of a
   * two-minute ring and a fortieth of a thirty-minute one, so a p90 makes the
   * picture depend on how far the user is zoomed out. A median cannot be moved
   * by a minority at all.
   */
  private refreshRingRef(): void {
    if (this.lastAbsIdx === null) {
      return; // keep what is held; an empty ring must not restyle the map
    }
    const first = this.oldestDrawable();
    const n = this.ring.collectScaleRefs(first, this.lastAbsIdx, this.refScratch);
    if (n === 0) {
      return;
    }
    const sorted = this.refScratch.slice(0, n).sort();
    const next = sorted[Math.floor((n - 1) / 2)];
    if (this.ringRef === null || Math.abs(next - this.ringRef) > this.ringRef * 0.15) {
      this.ringRef = next;
    }
  }

  /**
   * Re-derive once for a whole ingest, and say whether the base moved.
   *
   * The union spans the arriving anchoring columns together with the bands the
   * ring already holds, and the live edge is the last anchoring column, which
   * is the newest because `ingest` takes them ascending. A column with no mid
   * carries a header base rather than a price, so it is drawn like any other
   * and never allowed to position the texture.
   *
   * Columns the loop will drop as backwards are filtered out here too, so a
   * band that never reaches the ring cannot widen the union.
   */
  private position(columns: readonly HeatmapHistoryColumn[]): boolean {
    let lo = Infinity;
    let maxBase = -Infinity;
    let newestBase: number | null = null;

    for (const column of columns) {
      if (!carriesAnchor(column.header.flags)) {
        continue;
      }
      if (this.lastAbsIdx !== null
        && absIdxOfClose(column.ts, this.periodMs) < this.lastAbsIdx) {
        continue;
      }
      newestBase = column.header.base_tick;
      lo = Math.min(lo, newestBase);
      maxBase = Math.max(maxBase, newestBase);
    }
    if (newestBase === null) {
      return false;
    }
    // The ring walk is the expensive half and the live drain is a batch too,
    // so it is paid only when an arriving band cannot sit where the texture
    // already is. The two extremes cover every band between them.
    const current = this.viewportBaseTick;
    const band = BAND_ROWS * this.pricePerRow;
    if (current !== null
      && !needsReDerive(lo, current, this.pricePerRow)
      && !needsReDerive(maxBase, current, this.pricePerRow)) {
      return false;
    }
    if (this.lastAbsIdx !== null) {
      const held = this.anchorUnion();
      lo = Math.min(lo, held.lo);
      maxBase = Math.max(maxBase, held.hi - band);
    }
    const next = viewportBaseFor(newestBase, this.pricePerRow, lo, maxBase + band);
    // Walking is not the same as moving. A band that cannot sit where the
    // texture is can still re-derive to the base it already had, and nothing
    // staged is invalidated when it does.
    const moved = next !== this.viewportBaseTick;
    this.viewportBaseTick = next;
    return moved;
  }

  /**
   * The span of ticks the drawable columns cover, over anchoring ones only.
   *
   * `position` runs once up front, before the batch reaches the ring, so this
   * spans the PREVIOUS ingests only and it is the `lastAbsIdx` guard at the
   * call site, not the arriving column, that makes it never empty.
   *
   * `hi` is a band above the highest base and a band is 2,048 ROWS, so at a
   * quantum above one it is that many times the ticks. The caller subtracts the
   * same band back off in the same units, and the two have to agree: read as
   * ticks, the union collapses onto the arriving column and drops the bands the
   * ring still holds off the top of the texture.
   */
  private anchorUnion(): { lo: number; hi: number } {
    let lo = Infinity;
    let maxBase = -Infinity;

    for (let absIdx = this.oldestDrawable(); absIdx <= (this.lastAbsIdx ?? 0); absIdx += 1) {
      const slot = this.ring.read(absIdx);
      if (slot === null || !carriesAnchor(slot.flags)) {
        continue;
      }
      lo = Math.min(lo, slot.baseTick);
      maxBase = Math.max(maxBase, slot.baseTick);
    }
    return { lo, hi: maxBase + BAND_ROWS * this.pricePerRow };
  }

  /** The window `draw()` will render, as the four integers the shader takes. */
  get view(): TimeWindowView {
    return viewForRing(this.window, {
      oldestDrawable: this.oldestDrawable(),
      newest: this.lastAbsIdx,
      capacity: RING_CAPACITY,
      periodMs: this.periodMs,
    });
  }

  /** Drive the render off a wall-clock span, or `null` for everything held. */
  setWindow(window: { fromMs: number; toMs: number; holdFromMs?: number } | null): void {
    this.window = window;
  }

  /** The rows `draw()` will render, as the two floats the shader takes. */
  get priceView(): PriceWindowView {
    return viewForPrices(this.priceWindow, this.viewportBaseTick, this.pricePerRow);
  }

  /** Drive the render off a price span, or `null` for the whole texture. */
  setPriceWindow(window: PriceWindow | null): void {
    this.priceWindow = window;
  }

  /**
   * Band rows aggregated into one drawn row, from the zoom the pane is at.
   *
   * A getter rather than a value stored by `draw()`: `sampleAt` has to read the
   * bin the pixel under the pointer was drawn with, and a stored one is stale
   * for every hover that lands between a zoom and the next frame.
   */
  get binRows(): number {
    // A degenerate pane divides to Infinity or NaN, both of which `binTicksFor`
    // already answers with a single row, so there is no guard here.
    return binTicksFor(this.canvas.clientHeight / this.priceView.rowSpan, MIN_ROW_PX);
  }

  /** Shifts the shader's bin grid onto absolute ROWS, so that panning the pane
   *  or re-deriving the texture never re-cuts the bins. The modulo is taken on
   *  the row index because the shader counts texture rows, and at a quantum
   *  above one a tick index is not one. */
  get binPhase(): number {
    const bin = this.binRows;
    const baseRow = (this.viewportBaseTick ?? 0) / this.pricePerRow;
    return ((baseRow % bin) + bin) % bin;
  }

  /** Palette, ground set and volume filter, resolved once per change. */
  setStyle(style: HeatmapStyle): void {
    this.style = styleUniforms(style);
  }

  /**
   * The level under the pointer, as the pixel there drew it.
   *
   * The shader aggregates a bin with MAX, so the colour comes from the bin's
   * largest level and that is the level to name. Reporting the tick the pointer
   * happens to sit on would name a row whose colour is not on the screen.
   *
   * @param tMs wall clock at the pointer, anywhere inside the column's bucket.
   * @param price the pane's price at the pointer.
   * @param holdFromMs the region's hold instant; past the newest column the
   *   pointer then reads the newest column, as the shader draws it (D629).
   * @returns `null` wherever nothing was drawn from a book: no column, a column
   *   painted from its metadata alone, a bin that is empty, or a bin the volume
   *   filter has painted as ground.
   */
  sampleAt(tMs: number, price: number, holdFromMs?: number): HeatSample | null {
    const prices = this.priceWindow;
    if (prices === null) {
      return null;
    }
    let idx = absIdxOf(tMs, this.periodMs);
    if (
      this.lastAbsIdx !== null &&
      idx > this.lastAbsIdx &&
      holdsNewest(this.lastAbsIdx, holdFromMs, this.periodMs)
    ) {
      idx = this.lastAbsIdx;
    }
    const slot = this.ring.read(idx);
    if (slot === null || !carriesBook(columnTreatment(slot))) {
      return null;
    }

    const bin = this.binRows;
    const q = this.pricePerRow;
    // The bin is a count of ROWS, so the pointer resolves to a row before it is
    // binned. Reading the tick straight into `binIndex` merges the right number
    // of the wrong things at a quantum above one, and names a price the pointer
    // is nowhere near.
    //
    // Floored, because the shader's `row` is. The epsilon is not tidiness:
    // `3400.7 / 0.1` is `34006.999999999996`, so a bare floor puts a pointer
    // sitting exactly on a tick one row low.
    const pointerRow = Math.floor(Math.floor(price / prices.tickSize + 1e-9) / q);
    const first = binIndex(pointerRow, bin) * bin;
    const baseRow = slot.baseTick / q;
    let bestRow = -1;
    let best = 0;
    let bid = 0;
    let ask = 0;
    for (let absRow = first; absRow < first + bin; absRow += 1) {
      const row = absRow - baseRow;
      if (row < 0 || row >= BAND_ROWS) {
        continue;
      }
      const size = slot.dense[row * 2] + slot.dense[row * 2 + 1];
      if (size > best) {
        best = size;
        bestRow = absRow;
        bid = slot.dense[row * 2];
        ask = slot.dense[row * 2 + 1];
      }
    }
    if (bestRow < 0) {
      return null;
    }
    // The same two comparisons the shader makes, against the same column's
    // scale_ref: at or below the fade band's lower edge smoothstep returns
    // exactly 0.0 and it paints uGround, so there is nothing to name.
    const share = rawShare(best, this.activeRingRef() ?? slot.scaleRef);
    const { filterUnit, filterLevel } = this.style;
    const band = filterLevel * FILTER_BAND;
    if (
      (filterUnit === 1 && share * 100 <= filterLevel - band) ||
      (filterUnit === 2 && best <= filterLevel - band)
    ) {
      return null;
    }
    return {
      price: bestRow * q * prices.tickSize,
      bid,
      ask,
      binLo: first * q * prices.tickSize,
      // The LAST TICK in the bin, which is the convention a one-tick bin
      // already follows: a row is four ticks wide on NQ even undrawn.
      binHi: ((first + bin) * q - 1) * prices.tickSize,
    };
  }

  /** Columns skipped for arriving behind the newest, since construction. */
  get droppedBackwards(): number {
    return this.droppedBackwardsCount;
  }

  /** Full texture restages since construction, which one ingest call should
   * cost at most once however many columns it carries. */
  get rebuilds(): number {
    return this.rebuildCount;
  }

  /**
   * Discard every column held, keeping the grid period.
   *
   * The fetch loop calls this before ingesting a reply, because a page landing
   * behind what the ring already holds reaches `ring.write`'s backwards branch.
   */
  clear(): void {
    this.ring.rebase(this.periodMs);
    this.firstAbsIdx = null;
    this.lastAbsIdx = null;
    // The base has to go with the columns it was derived from. Left set, a page
    // whose prices happen to fall inside the old drift band never re-derives,
    // and the texture stays centred on the page before it.
    this.viewportBaseTick = null;
    this.ringRef = null;
    this.columnsSinceRef = 0;
  }

  /** The grid period columns are placed on, in milliseconds. */
  get columnPeriodMs(): number {
    return this.periodMs;
  }

  /**
   * Re-base the grid onto a history tier's period, discarding what is held.
   *
   * Set this from the reply's `tier_seconds` before ingesting the page. Left on
   * the live 50 ms, a four-second page occupies ten of 721 slots and a
   * sixty-four-second one reaches past the ring entirely.
   */
  setColumnPeriod(periodMs: number): void {
    if (periodMs === this.periodMs) {
      return;
    }
    this.periodMs = periodMs;
    this.clear();
  }

  /** Grid slots the texture can show, which a full ring caps at its capacity. */
  get columnCount(): number {
    if (this.lastAbsIdx === null) {
      return 0;
    }
    return this.lastAbsIdx - this.oldestDrawable() + 1;
  }

  /** The epoch millisecond of grid slot `index`, counting from the oldest. */
  tsAt(index: number): number {
    const slot = this.ring.read(this.oldestDrawable() + index);
    return slot === null ? Number.NaN : slot.ts;
  }

  /**
   * Draw the held window, or one window per region. A no-op without a context,
   * and after dispose.
   *
   * @param regions slices of the canvas in CSS pixels, each carrying its own
   *   linear window. With none, the whole canvas takes the window `setWindow`
   *   holds, which is what `/dev/heatmap` and the headless gate drive. The
   *   window each region sets is restored before this returns.
   */
  draw(regions?: readonly DrawRegion[]): void {
    const gl = this.gl;
    if (gl === null || this.disposed || this.uniforms === null) {
      return;
    }
    const dpr = window.devicePixelRatio || 1;
    const width = Math.max(1, Math.round(this.canvas.clientWidth * dpr));
    const height = Math.max(1, Math.round(this.canvas.clientHeight * dpr));
    if (this.canvas.width !== width || this.canvas.height !== height) {
      this.canvas.width = width;
      this.canvas.height = height;
    }

    // Ahead of both returns below: the fetch loop empties the ring before every
    // reply and a region's quad clips itself, so each leaves pixels this frame
    // writes nothing to. Transparent, because the chart sits in front.
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    if (this.lastAbsIdx === null) {
      return;
    }

    gl.useProgram(this.program);
    gl.bindVertexArray(this.vao);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.book);
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, this.metaTexture);

    gl.uniform1i(this.uniforms.capacity, RING_CAPACITY);
    gl.uniform1i(this.uniforms.texRows, TEX_ROWS);
    const rows = this.priceView;
    gl.uniform1f(this.uniforms.rowAtBottom, rows.rowAtBottom);
    gl.uniform1f(this.uniforms.rowSpan, rows.rowSpan);
    gl.uniform1i(this.uniforms.binRows, this.binRows);
    gl.uniform1i(this.uniforms.binPhase, this.binPhase);

    const style = this.style;
    gl.uniform3fv(this.uniforms.ramp, style.ramp);
    gl.uniform3f(this.uniforms.ground, ...style.ground);
    gl.uniform3f(this.uniforms.unseeded, ...style.unseeded);
    gl.uniform3f(this.uniforms.scar, ...style.scar);
    gl.uniform1i(this.uniforms.filterUnit, style.filterUnit);
    gl.uniform1f(this.uniforms.filterLevel, style.filterLevel);
    gl.uniform1f(this.uniforms.exposure, style.exposure);
    gl.uniform1f(this.uniforms.gamma, style.gamma);
    gl.uniform1f(this.uniforms.ringRef, this.activeRingRef() ?? 0);

    if (regions === undefined) {
      this.drawQuad(gl, 0, width, height);
      return;
    }

    const drawable = drawableRegions(regions, dpr);
    if (regions.length > 0 && drawable.length === 0 && !this.warnedRegionCap) {
      this.warnedRegionCap = true;
      console.warn('[heat] no run was drawn this frame', {
        regions: regions.length,
        cap: MAX_DRAW_REGIONS,
      });
    }
    const held = this.window;
    for (const region of drawable) {
      const originX = Math.round(region.x0 * dpr);
      this.setWindow({ fromMs: region.fromMs, toMs: region.toMs, holdFromMs: region.holdFromMs });
      this.drawQuad(gl, originX, Math.round(region.x1 * dpr) - originX, height);
    }
    this.window = held;
    gl.viewport(0, 0, width, height);
  }

  /**
   * Draw, then read one row of the drawing buffer back. Gate-only.
   *
   * Serves `scripts/headless-heatmap.mjs` and nothing in the product, the way
   * `ChartEngine.debugState` serves `/dev/golden`. The read has to follow the
   * draw inside one call, because the context is created without
   * `preserveDrawingBuffer`: the buffer is cleared as soon as the compositor
   * takes it, so a read on the next tick comes back empty and the gate reads
   * that as a blank canvas.
   *
   * @param y row counted from the BOTTOM, as `readPixels` and `gl_FragCoord`
   *   both count, clamped into the buffer.
   * @param regions optional draw regions, for the same reason: the dev page's
   *   own frame clock redraws without them before any separate read could run.
   * @returns `null` without a context, which is every jsdom caller.
   */
  debugSample(y: number, regions?: readonly DrawRegion[]): HeatmapSample | null {
    const gl = this.gl;
    if (gl === null || this.disposed) {
      return null;
    }
    this.draw(regions);

    const { width, height } = this.canvas;
    const row = Math.min(Math.max(0, Math.round(y)), height - 1);
    const pixels = new Uint8Array(width * 4);
    gl.readPixels(0, row, width, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
    // A plain array because this crosses the CDP boundary, where a typed array
    // arrives as an object keyed by its indices.
    return { width, height, error: gl.getError(), pixels: Array.from(pixels) };
  }

  dispose(): void {
    if (this.disposed) {
      return;
    }
    this.disposed = true;
    const gl = this.gl;
    if (gl === null) {
      return;
    }
    gl.deleteProgram(this.program);
    gl.deleteTexture(this.book);
    gl.deleteTexture(this.metaTexture);
    gl.deleteVertexArray(this.vao);
    // Without this the context lives until the GC runs, and a browser caps how
    // many exist at once, so a remount cycle exhausts them.
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }

  private oldestDrawable(): number {
    if (this.firstAbsIdx === null || this.lastAbsIdx === null) {
      return 0;
    }
    return Math.max(this.firstAbsIdx, this.lastAbsIdx - RING_CAPACITY + 1);
  }

  /** One quad over `[originX, originX + width)` device pixels, on the window
   * now held. `uOriginX` is what makes the shader's `gl_FragCoord` read as an
   * offset into this slice rather than into the framebuffer. */
  private drawQuad(
    gl: WebGL2RenderingContext, originX: number, width: number, height: number,
  ): void {
    if (this.uniforms === null) {
      return;
    }
    gl.viewport(originX, 0, width, height);
    gl.uniform1f(this.uniforms.originX, originX);
    gl.uniform2f(this.uniforms.resolution, width, height);
    const view = this.view;
    gl.uniform1i(this.uniforms.windowColumns, view.windowColumns);
    gl.uniform1i(this.uniforms.firstOffset, view.firstOffset);
    gl.uniform1i(this.uniforms.firstSlot, view.firstSlot);
    gl.uniform1i(this.uniforms.count, view.count);
    gl.uniform1i(this.uniforms.hold, view.hold);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  private initGl(gl: WebGL2RenderingContext): void {
    this.program = link(gl);
    this.book = integerTexture(gl, TEX_ROWS, RING_CAPACITY);
    this.metaTexture = integerTexture(gl, RING_CAPACITY, 1);
    this.vao = gl.createVertexArray();
    this.uniforms = {
      windowColumns: gl.getUniformLocation(this.program, 'uWindowColumns'),
      firstOffset: gl.getUniformLocation(this.program, 'uFirstOffset'),
      firstSlot: gl.getUniformLocation(this.program, 'uFirstSlot'),
      count: gl.getUniformLocation(this.program, 'uCount'),
      hold: gl.getUniformLocation(this.program, 'uHold'),
      capacity: gl.getUniformLocation(this.program, 'uCapacity'),
      texRows: gl.getUniformLocation(this.program, 'uTexRows'),
      rowAtBottom: gl.getUniformLocation(this.program, 'uRowAtBottom'),
      rowSpan: gl.getUniformLocation(this.program, 'uRowSpan'),
      resolution: gl.getUniformLocation(this.program, 'uResolution'),
      originX: gl.getUniformLocation(this.program, 'uOriginX'),
      binRows: gl.getUniformLocation(this.program, 'uBinRows'),
      binPhase: gl.getUniformLocation(this.program, 'uBinPhase'),
      // The array's first element, which is how GLSL ES names a uniform array.
      ramp: gl.getUniformLocation(this.program, 'uRamp[0]'),
      ground: gl.getUniformLocation(this.program, 'uGround'),
      unseeded: gl.getUniformLocation(this.program, 'uUnseeded'),
      scar: gl.getUniformLocation(this.program, 'uScar'),
      filterUnit: gl.getUniformLocation(this.program, 'uFilterUnit'),
      filterLevel: gl.getUniformLocation(this.program, 'uFilterLevel'),
      exposure: gl.getUniformLocation(this.program, 'uExposure'),
      gamma: gl.getUniformLocation(this.program, 'uGamma'),
      ringRef: gl.getUniformLocation(this.program, 'uRingRef'),
    };
    gl.useProgram(this.program);
    gl.uniform1i(gl.getUniformLocation(this.program, 'uBook'), 0);
    gl.uniform1i(gl.getUniformLocation(this.program, 'uMeta'), 1);
  }

  /** Get `[first, last]` into both textures. The book is bound first because
   * `uploadRange` writes through whatever is bound. */
  private upload(first: number, last: number): void {
    const gl = this.gl;
    const staging = this.staging;
    // The two are allocated together, so the second half is unreachable; it is
    // what lets the rest of the body read `staging` without a narrowing cast.
    if (gl === null || staging === null) {
      return;
    }
    gl.bindTexture(gl.TEXTURE_2D, this.book);
    uploadRange(
      gl, this.ring, { first, last }, this.viewportBaseTick ?? 0, this.pricePerRow, staging,
    );

    gl.bindTexture(gl.TEXTURE_2D, this.metaTexture);
    const firstSlot = first % RING_CAPACITY;
    const span = Math.min(last - first + 1, RING_CAPACITY);
    // A rebuild walks the whole ring, so its slots wrap and the metadata goes
    // up in one full-width upload rather than in two runs around the seam.
    if (firstSlot + span > RING_CAPACITY) {
      gl.texSubImage2D(
        gl.TEXTURE_2D, 0, 0, 0, RING_CAPACITY, 1,
        gl.RG_INTEGER, gl.UNSIGNED_SHORT, staging.meta,
      );
      return;
    }
    gl.texSubImage2D(
      gl.TEXTURE_2D, 0, firstSlot, 0, span, 1, gl.RG_INTEGER, gl.UNSIGNED_SHORT,
      staging.meta.subarray(firstSlot * 2, (firstSlot + span) * 2),
    );
  }
}
