/**
 * Volume Profile — pure binning math (Phase 6).
 *
 * Split out from the canvas overlay so the POC / VAH / VAL + session-reset
 * logic can be unit-tested without React / LWC / canvas. The overlay component
 * owns the canvas, the DataSource subscription, and the session-reset triggers;
 * this module owns the maths.
 *
 * Binning: a price is mapped to a bin index via `Math.round(price / binSize)`.
 * Each bin tracks buy volume and sell volume separately so the overlay can draw
 * two-tone (buy/sell) or net-delta bars. POC is the highest-total bin; the value
 * area (default 70%) grows outward from the POC.
 */

/**
 * Current UTC "session day" index. Rolls at the CME 23:00 UTC reset boundary,
 * mirroring the backend DeltaTracker's `reset_session`: shifting by +1h moves
 * the day increment to 23:00 UTC. Used by the VP overlay to detect a session
 * boundary and clear the profile.
 */
export function utcSessionDay(nowMs: number): number {
  return Math.floor((nowMs + 3600_000) / 86_400_000);
}

export interface VPBin {
  /** Bin index = Math.round(price / binSize). */
  index: number;
  /** Representative price of the bin (index × binSize). */
  price: number;
  buyVolume: number;
  sellVolume: number;
}

export interface VolumeProfileResult {
  bins: VPBin[];
  /** Bin index of the point of control (max total volume), or null if empty. */
  pocIndex: number | null;
  /** Price of the value-area high (top of the 70% area), or null if empty. */
  vah: number | null;
  /** Price of the value-area low (bottom of the 70% area), or null if empty. */
  val: number | null;
  /** Largest single-bin total volume — used to normalize bar widths. */
  maxBinVolume: number;
}

/**
 * An accumulator that bins trades by price. Reset on the session boundary.
 * Uses a Map keyed by bin index so the sparse intraday range stays compact.
 */
export class VolumeProfileAccumulator {
  private readonly bins = new Map<number, VPBin>();
  readonly binSize: number;

  constructor(binSize: number) {
    if (!(binSize > 0)) {
      throw new Error(`VolumeProfileAccumulator: binSize must be > 0 (got ${binSize})`);
    }
    this.binSize = binSize;
  }

  /** Number of populated bins (used by tests + the empty-guard). */
  get binCount(): number {
    return this.bins.size;
  }

  /** Bin a single trade. `side` selects the buy/sell accumulator. */
  add(price: number, volume: number, side: "BUY" | "SELL"): void {
    if (!Number.isFinite(price) || !Number.isFinite(volume) || volume <= 0) return;
    const index = Math.round(price / this.binSize);
    let bin = this.bins.get(index);
    if (!bin) {
      bin = {
        index,
        price: index * this.binSize,
        buyVolume: 0,
        sellVolume: 0,
      };
      this.bins.set(index, bin);
    }
    if (side === "BUY") bin.buyVolume += volume;
    else bin.sellVolume += volume;
  }

  /** Drop all bins — called on the session reset (killzone / UTC boundary). */
  reset(): void {
    this.bins.clear();
  }

  /**
   * Snapshot the current profile + derived POC / VAH / VAL.
   * The value area is grown outward from the POC until `valueAreaPct` of the
   * total volume is enclosed (the classic Market-Profile algorithm: at each
   * step add the larger of the two neighbouring bins).
   */
  compute(valueAreaPct = 0.7): VolumeProfileResult {
    const bins = Array.from(this.bins.values()).sort((a, b) => a.index - b.index);
    if (bins.length === 0) {
      return { bins, pocIndex: null, vah: null, val: null, maxBinVolume: 0 };
    }

    let totalVolume = 0;
    let pocPos = 0;
    let maxBinVolume = 0;
    for (let i = 0; i < bins.length; i++) {
      const total = bins[i].buyVolume + bins[i].sellVolume;
      totalVolume += total;
      if (total > maxBinVolume) {
        maxBinVolume = total;
        pocPos = i;
      }
    }

    const target = totalVolume * valueAreaPct;
    let enclosed = bins[pocPos].buyVolume + bins[pocPos].sellVolume;
    let lo = pocPos;
    let hi = pocPos;
    const binTotal = (i: number) => bins[i].buyVolume + bins[i].sellVolume;

    while (enclosed < target && (lo > 0 || hi < bins.length - 1)) {
      const below = lo > 0 ? binTotal(lo - 1) : -1;
      const above = hi < bins.length - 1 ? binTotal(hi + 1) : -1;
      if (above >= below) {
        hi += 1;
        enclosed += above;
      } else {
        lo -= 1;
        enclosed += below;
      }
    }

    return {
      bins,
      pocIndex: bins[pocPos].index,
      vah: bins[hi].price,
      val: bins[lo].price,
      maxBinVolume,
    };
  }
}
