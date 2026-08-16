import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { MAX_PAGES, fetchHeatmapHistory } from './fetchHeatmapHistory';

/**
 * A7 step 1 of `tasks/book-persistence-plan.md`: the producing half of the
 * handoff, written before the module exists.
 *
 * The helper's signature mirrors A-D24 so the two halves cannot drift, and the
 * caller never names a tier. The server selects it, because the tier is a
 * function of the pixel budget and the span and only the server knows
 * TIER_SECONDS; the helper carries the server's choice back on every page
 * after the first.
 *
 * Every column here carries the same golden frame, because A7's subject is
 * paging and assembly rather than frame content, and a column's `ts` lives in
 * the reply envelope beside the base64 rather than inside the frame. The frame
 * decoding is A6's, tested against the same file in `bkh2.test.ts`.
 */

const GOLDEN_B64 = readFileSync(
  resolve(
    dirname(fileURLToPath(import.meta.url)),
    '../../../../tests/fixtures/heatmap/bkh2_golden.bin',
  ),
).toString('base64');

interface Recorded {
  action: string;
  params: Record<string, unknown>;
}

/** A client that hands back queued replies and records what was asked of it. */
function mockClient(replies: readonly unknown[]) {
  const queue = [...replies];
  const calls: Recorded[] = [];
  const client = {
    request: <T>(action: string, params?: Record<string, unknown>): Promise<T> => {
      calls.push({ action, params: params ?? {} });
      const reply = queue.length > 1 ? queue.shift() : queue[0];
      if (reply instanceof Error) return Promise.reject(reply);
      return Promise.resolve(reply as T);
    },
  };
  return { client, calls };
}

function column(ts: number) {
  return { ts, b64: GOLDEN_B64 };
}

function reply(over: Record<string, unknown>): Record<string, unknown> {
  return {
    instrument: 'GCZ6',
    tier: 4,
    tier_seconds: 256,
    tick_size: 0.1,
    row_count: 1024,
    band_ticks: 1024,
    truncated: false,
    next_before: null,
    columns: [],
    ...over,
  };
}

const WINDOW = { instrument: 'GCZ6', fromMs: 1_700_000_000_000, toMs: 1_700_000_300_000 };

describe('fetchHeatmapHistory', () => {
  it('names no tier on the first request and carries the server\'s back on the next', async () => {
    // Gate 3 blocker 4, from the client side. Page 2 asks over a strictly
    // narrower span, so re-running the selection rule on it can return a FINER
    // tier; the two pages would then concatenate cleanly at two resolutions
    // with nothing saying so. The assertion is therefore on the OUTGOING
    // request, because concatenation succeeds either way and that is the whole
    // of the defect.
    const { client, calls } = mockClient([
      reply({ columns: [column(3000), column(4000), column(5000)], truncated: true, next_before: 2999 }),
      reply({ columns: [column(1000), column(2000)] }),
    ]);

    await fetchHeatmapHistory(client, WINDOW);

    expect(calls).toHaveLength(2);
    expect(calls[0].action).toBe('get_heatmap_columns');
    expect(calls[0].params).toEqual({
      instrument: 'GCZ6',
      from_ms: WINDOW.fromMs,
      to_ms: WINDOW.toMs,
    });
    expect(calls[0].params.tier).toBeUndefined();
    expect(calls[0].params.next_before).toBeUndefined();
    expect(calls[1].params.next_before).toBe(2999);
    expect(calls[1].params.tier).toBe(4);
  });

  it('passes max_columns through only when the caller gives one', async () => {
    const { client, calls } = mockClient([reply({ columns: [column(1000)] })]);

    await fetchHeatmapHistory(client, { ...WINDOW, maxColumns: 900 });

    expect(calls[0].params.max_columns).toBe(900);
  });

  it('returns columns ascending across page boundaries with no repeat', async () => {
    // The walk runs BACKWARDS: the server answers from the newest end so a
    // truncated first page is the part of the window nearest the live edge,
    // and each cursor reaches further back. The assembled result is ascending
    // all the same, and `next_before = oldest - 1` is what makes a column
    // belong to exactly one page.
    const { client, calls } = mockClient([
      reply({ columns: [column(5000), column(6000)], truncated: true, next_before: 4999 }),
      reply({ columns: [column(3000), column(4000)], truncated: true, next_before: 2999 }),
      reply({ columns: [column(1000), column(2000)] }),
    ]);

    const history = await fetchHeatmapHistory(client, WINDOW);

    expect(calls).toHaveLength(3);
    expect(history.columns.map((c) => c.ts)).toEqual([1000, 2000, 3000, 4000, 5000, 6000]);
    expect(new Set(history.columns.map((c) => c.ts)).size).toBe(6);
    expect(history.truncated).toBe(false);
    expect(history.next_before).toBeNull();

    // Each column is decoded, not handed back as base64.
    const first = history.columns[0];
    expect(first.header.mid_tick).toBe(24_000);
    expect(first.dense.length).toBe(first.header.row_count * 2);
    expect(first.dense[512 * 2]).toBe(700);
  });

  it('stops at the page cap and reports the shortfall rather than looping', async () => {
    // A server that keeps answering `truncated` with a fresh cursor is
    // indistinguishable from a window that genuinely needs another page, so
    // the walk is bounded and says where it stopped.
    const { client, calls } = mockClient([
      reply({ columns: [column(1000)], truncated: true, next_before: 999 }),
    ]);

    const history = await fetchHeatmapHistory(client, WINDOW);

    expect(calls).toHaveLength(MAX_PAGES);
    expect(history.columns).toHaveLength(MAX_PAGES);
    expect(history.truncated).toBe(true);
    expect(history.next_before).toBe(999);
  });

  it('carries tick_size, row_count and tier_seconds out of the envelope', async () => {
    // Gate 2 M3: the price axis is resolved once, on the serving side, and
    // travels in the reply. The POC's mount must not look the product up a
    // second time on the client, which is how GC's axis would come out 2.5x
    // wrong against an ES tick.
    const { client } = mockClient([
      reply({ instrument: 'GCZ6', tier: 2, tier_seconds: 16, tick_size: 0.1, columns: [column(1000)] }),
    ]);

    const history = await fetchHeatmapHistory(client, WINDOW);

    expect(history.instrument).toBe('GCZ6');
    expect(history.tier).toBe(2);
    expect(history.tier_seconds).toBe(16);
    expect(history.tick_size).toBe(0.1);
    expect(history.row_count).toBe(1024);
    expect(history.band_ticks).toBe(1024);
  });

  it('surfaces a rejected request as an error rather than as an empty result', async () => {
    const { client } = mockClient([new Error('tier_without_cursor')]);

    await expect(fetchHeatmapHistory(client, WINDOW)).rejects.toThrow(/tier_without_cursor/);
  });

  it('refuses an envelope it cannot read rather than returning silent NaNs', async () => {
    // The two halves of this contract version independently, so a reply that
    // is missing a field is a real shape. A missing `tick_size` coerced to NaN
    // would put the price axis out with nothing raising anywhere.
    const { client } = mockClient([reply({ tick_size: undefined, columns: [column(1000)] })]);

    await expect(fetchHeatmapHistory(client, WINDOW)).rejects.toThrow(/tick_size/);
  });
});
