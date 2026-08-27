/**
 * The engine's input type, in a module that names no transport.
 *
 * It lived in `fetchHeatmapHistory.ts`, which still re-exports it so nothing
 * breaks. It moved because it is about to be the input of a renderer that has
 * no business importing a fetcher: leaving it there would make the engine
 * depend on the history client, which is the coupling Step 3.0 prevents.
 */

import type { Bkh2Header } from './bkh2';

export interface HeatmapHistoryColumn {
  /** Epoch millisecond of the bucket close, from the envelope beside the frame. */
  ts: number;
  header: Bkh2Header;
  dense: Uint16Array;
}
