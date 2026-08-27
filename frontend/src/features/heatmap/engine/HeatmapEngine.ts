/**
 * STUB, RED STATE OF STEP 3.0. Replaced by the next commit.
 *
 * Per success criterion S7, a test that fails on a missing module has not been
 * seen to fail for its stated reason, so the module exists and is wrong in
 * exactly the way the step forbids: it ingests a transport and decodes
 * internally, and it reaches into the history client for its own input type.
 *
 * That wrong shape is also the mutation the plan names for this step, which is
 * the point: the red state and the mutant are the same code.
 */

import { decodeBkh2 } from '../bkh2';
import type { HeatmapHistoryColumn } from '../fetchHeatmapHistory';

export class HeatmapEngine {
  private readonly ingested: HeatmapHistoryColumn[] = [];

  ingest(frames: ArrayBuffer[]): void {
    for (const frame of frames) {
      const { header, dense } = decodeBkh2(new Uint8Array(frame));
      this.ingested.push({ ts: header.epoch_ms, header, dense });
    }
  }

  get columnCount(): number {
    return this.ingested.length;
  }

  tsAt(index: number): number {
    return this.ingested[index].ts;
  }
}
