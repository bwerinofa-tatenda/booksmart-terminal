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
 * The WebGL2 body, the ring and the palette arrive at Step 3.3c. What exists
 * here is the seam and the ingest path it defines.
 */

import type { HeatmapHistoryColumn } from '../column';

export class HeatmapEngine {
  private readonly ingested: HeatmapHistoryColumn[] = [];

  /**
   * Take columns in ascending `ts` order.
   *
   * One array, whatever produced it: the live ring, a history page, or
   * `joinColumns` over both. Nothing here asks which.
   */
  ingest(columns: readonly HeatmapHistoryColumn[]): void {
    this.ingested.push(...columns);
  }

  get columnCount(): number {
    return this.ingested.length;
  }

  tsAt(index: number): number {
    return this.ingested[index].ts;
  }
}
