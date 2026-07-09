/**
 * Fixed-size Float32Array ring buffer for depth snapshots.
 *
 * Replaces the previous `DepthSnapshot[]` (array-of-objects) representation
 * so the heatmap's 4 FPS ingest path no longer allocates ~42 GC-tracked
 * objects per snapshot. The draw loop becomes pointer-arithmetic over a
 * contiguous typed array, and the underlying buffer is `Transferable` —
 * Phase 5's worker can hand the ring to the main thread with zero copy.
 *
 * Layout per slot:
 *   offset 0           : t    (float seconds, unix)
 *   offset 1           : mid  (float; NaN encodes null)
 *   offset 2 + 3k + 0  : price
 *   offset 2 + 3k + 1  : bidSize
 *   offset 2 + 3k + 2  : askSize
 *
 * The number of levels actually present in a slot is tracked in a parallel
 * `Uint8Array` (`lengths`) so we avoid sentinel-based termination ambiguity
 * for zero-priced levels.
 */

import type { DepthLevel } from "@/types/events";

// Exported so the component can size its derived state off the same cap.
// At the current 250 ms emit cadence, 7200 slots ≈ 30 minutes of depth
// history — enough to keep resting-order bands visible across the
// entire default 30 m chart view so the heatmap feels persistent.
export const MAX_SNAPSHOTS = 7200;
export const MAX_LEVELS = 64;
export const STRIDE = 2 + MAX_LEVELS * 3; // t, mid, then N level triples

export class DepthRingBuffer {
  /** Flat tick data for all slots. */
  readonly data: Float32Array;
  /** Number of valid levels in each slot (≤ MAX_LEVELS). */
  readonly lengths: Uint8Array;
  /** Fixed capacity — number of slots in the ring. */
  readonly capacity: number;
  /** Levels-per-slot cap. */
  readonly maxLevels: number;
  /** Stride between slots (number of Float32 elements). */
  readonly stride: number;

  /** Index of the next slot to write (mod capacity). */
  private _head = 0;
  /** Number of slots written so far (saturates at capacity). */
  private _size = 0;
  /** Guard so the truncation WARN fires at most once per buffer lifetime. */
  private _warnedTruncation = false;

  constructor(capacity: number = MAX_SNAPSHOTS, maxLevels: number = MAX_LEVELS) {
    this.capacity = capacity;
    this.maxLevels = maxLevels;
    this.stride = 2 + maxLevels * 3;
    this.data = new Float32Array(capacity * this.stride);
    this.lengths = new Uint8Array(capacity);
  }

  /** Number of slots currently populated (0 ≤ size ≤ capacity). */
  size(): number {
    return this._size;
  }

  /**
   * Append a snapshot. Overwrites the oldest slot once capacity is reached.
   * Levels beyond `maxLevels` are dropped (with a single WARN log).
   */
  push(t: number, mid: number | null, levels: readonly DepthLevel[]): void {
    const slot = this._head;
    const base = slot * this.stride;

    this.data[base] = t;
    this.data[base + 1] = mid === null ? NaN : mid;

    const n = levels.length > this.maxLevels ? this.maxLevels : levels.length;
    if (levels.length > this.maxLevels && !this._warnedTruncation) {
      this._warnedTruncation = true;
      console.warn(
        `DepthRingBuffer: snapshot had ${levels.length} levels; truncating to ${this.maxLevels}.`,
      );
    }

    let off = base + 2;
    for (let i = 0; i < n; i++) {
      const lvl = levels[i];
      this.data[off] = lvl.p;
      this.data[off + 1] = lvl.bs;
      this.data[off + 2] = lvl.as;
      off += 3;
    }
    this.lengths[slot] = n;

    this._head = (this._head + 1) % this.capacity;
    if (this._size < this.capacity) this._size += 1;
  }

  /**
   * Iterate every populated slot in chronological insertion order.
   *
   * The callback receives the slot's timestamp, midpoint (NaN when null),
   * and `base` — the slot's starting offset inside `this.data`. Callers
   * read individual levels via {@link readLevel}. Returning `false` from
   * the callback stops iteration early.
   */
  forEachVisible(
    cb: (
      t: number,
      mid: number,
      base: number,
      levelCount: number,
    ) => boolean | void,
  ): void {
    if (this._size === 0) return;
    const start =
      this._size < this.capacity ? 0 : this._head;
    for (let i = 0; i < this._size; i++) {
      const slot = (start + i) % this.capacity;
      const base = slot * this.stride;
      const t = this.data[base];
      const mid = this.data[base + 1];
      const count = this.lengths[slot];
      const cont = cb(t, mid, base, count);
      if (cont === false) return;
    }
  }

  /**
   * Read a single level from a slot. `base` must be the value passed by
   * {@link forEachVisible}. No bounds checking — callers are expected to
   * respect the `levelCount` they received.
   *
   * Returns a plain object so call sites stay readable; for hot-path
   * inlining, callers can instead index `data[base + 2 + idx*3 + N]`
   * directly.
   */
  readLevel(base: number, idx: number): { p: number; bs: number; as: number } {
    const off = base + 2 + idx * 3;
    return {
      p: this.data[off],
      bs: this.data[off + 1],
      as: this.data[off + 2],
    };
  }
}
