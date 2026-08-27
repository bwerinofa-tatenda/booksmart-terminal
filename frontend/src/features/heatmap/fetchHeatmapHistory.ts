/**
 * The producing half of the history handoff: A-D24's read contract, walked.
 *
 * The signature mirrors A-D24 so the two halves cannot drift, and the caller
 * never names a tier. The tier is a function of the pixel budget and the span
 * and only the server knows TIER_SECONDS, so the server selects it on the
 * first request and this helper carries that choice back on every page after
 * it. Page two asks over a strictly narrower span, so re-running the selection
 * rule on it can return a FINER tier; the pages would then concatenate cleanly
 * at two resolutions with nothing saying so, which is why the cursor pins the
 * tier and why the test that guards it asserts the outgoing request.
 *
 * This module stops at the decoded columns. Placing a 1024-row column inside
 * the renderer's texture is POC Phase 3's step, and nothing here draws.
 */

import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { decodeBkh2 } from './bkh2';
import type { HeatmapHistoryColumn } from './column';

// Re-exported from where it used to be declared, so every existing importer is
// unaffected by the move. Its home is `column.ts`; see the note there.
export type { HeatmapHistoryColumn } from './column';

export const ACTION = 'get_heatmap_columns';

/**
 * How many pages one call will walk before it stops and says so.
 *
 * The ruled three-day span is about 1,012 columns at tier 4 and fits in a
 * single round trip inside the 4,096-column cap, so this is headroom rather
 * than a working depth. It exists because a server answering `truncated` with
 * a fresh cursor forever is indistinguishable, request by request, from a
 * window that genuinely needs one more page.
 */
export const MAX_PAGES = 8;

/**
 * Already bound to one product's connection: A-D24 carries the instrument in
 * the payload, and routing is the caller's to decide because `PRICE_TICK`
 * carries no instrument key. `ConnectionManager` satisfies this as it stands.
 */
export interface HeatmapClient {
  request<T = unknown>(action: string, params?: Record<string, unknown>): Promise<T>;
}

export interface FetchHeatmapHistoryOptions {
  instrument: string;
  fromMs: number;
  toMs: number;
  maxColumns?: number;
  /**
   * A previous call's `next_before`, to carry on from where it stopped.
   *
   * Given without `tier` this would be an ordinary first request over a
   * strictly narrower span, which is the re-selection the opening comment
   * describes, so the two are required together.
   */
  nextBefore?: number;
  /** The tier that previous walk ran at. Only meaningful with `nextBefore`. */
  tier?: number;
}

export interface HeatmapHistory {
  instrument: string;
  tier: number;
  tier_seconds: number;
  /** Resolved on the serving side, so no product lookup happens on the client. */
  tick_size: number;
  row_count: number;
  band_ticks: number;
  /** Ascending by `ts`, with no repeat across a page boundary. */
  columns: HeatmapHistoryColumn[];
  /** The window is not fully covered: the page cap stopped the walk. */
  truncated: boolean;
  /** Where a later call should resume, or null when there is nothing left. */
  next_before: number | null;
}

function fromBase64(b64: string): Uint8Array {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
  return bytes;
}

function requireNumber(envelope: Record<string, unknown>, key: string): number {
  const value = finiteNumber(envelope[key]);
  if (value === null) throw new Error(`${ACTION} reply is missing ${key}`);
  return value;
}

function parseColumn(raw: unknown): HeatmapHistoryColumn {
  if (!isObject(raw)) throw new Error(`${ACTION} column is not an object`);
  const ts = finiteNumber(raw.ts);
  const b64 = str(raw.b64);
  if (ts === null || b64 === null) throw new Error(`${ACTION} column is missing ts or b64`);
  const { header, dense } = decodeBkh2(fromBase64(b64));
  return { ts, header, dense };
}

/**
 * Read one reply, refusing anything it cannot read.
 *
 * The two halves of this contract version independently, so a reply missing a
 * field is a real shape rather than an impossible one, and a `tick_size` that
 * became NaN on the way through would put the price axis out with nothing
 * raising anywhere.
 *
 * One page and the assembled result are the same type. They differ only in
 * which page's envelope fields survive and in the concatenated columns, and
 * saying so with a separate name suggested the column type differed too.
 */
function parsePage(raw: unknown): HeatmapHistory {
  if (!isObject(raw) || !isArray(raw.columns)) {
    throw new Error(`${ACTION} reply is not a column page`);
  }
  const instrument = str(raw.instrument);
  if (instrument === null) throw new Error(`${ACTION} reply is missing instrument`);
  return {
    instrument,
    tier: requireNumber(raw, 'tier'),
    tier_seconds: requireNumber(raw, 'tier_seconds'),
    tick_size: requireNumber(raw, 'tick_size'),
    row_count: requireNumber(raw, 'row_count'),
    band_ticks: requireNumber(raw, 'band_ticks'),
    truncated: raw.truncated === true,
    next_before: finiteNumber(raw.next_before),
    columns: raw.columns.map(parseColumn),
  };
}

/** Fetch `(fromMs, toMs]` as decoded columns, paging until the window is covered. */
export async function fetchHeatmapHistory(
  client: HeatmapClient,
  options: FetchHeatmapHistoryOptions,
): Promise<HeatmapHistory> {
  if ((options.nextBefore === undefined) !== (options.tier === undefined)) {
    throw new Error(`${ACTION}: nextBefore and tier must be given together`);
  }

  const base: Record<string, unknown> = {
    instrument: options.instrument,
    from_ms: options.fromMs,
    to_ms: options.toMs,
  };
  if (options.maxColumns !== undefined) base.max_columns = options.maxColumns;

  const opening = { ...base };
  if (options.nextBefore !== undefined) {
    opening.next_before = options.nextBefore;
    opening.tier = options.tier;
  }

  const first = parsePage(await client.request(ACTION, opening));
  const pages: HeatmapHistoryColumn[][] = [first.columns];
  let page = first;
  let fetched = 1;

  while (page.truncated && page.next_before !== null && fetched < MAX_PAGES) {
    page = parsePage(
      await client.request(ACTION, {
        ...base,
        next_before: page.next_before,
        tier: page.tier,
      }),
    );
    pages.push(page.columns);
    fetched += 1;
  }

  return {
    instrument: first.instrument,
    tier: first.tier,
    tier_seconds: first.tier_seconds,
    tick_size: first.tick_size,
    row_count: first.row_count,
    band_ticks: first.band_ticks,
    // The walk runs backwards from the newest end, and `next_before` is the
    // oldest returned `ts` minus one, so each page is entirely older than the
    // one before it. Reversing the page order is the whole of the sort.
    columns: pages.reverse().flat(),
    truncated: page.truncated,
    next_before: page.truncated ? page.next_before : null,
  };
}
