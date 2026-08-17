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

/**
 * The default carries a CURSOR on a page that is not truncated, because that
 * is what the server sends. `repository.py:186-190` sets `next_before` from
 * the oldest kept column whenever any column was kept, and never consults
 * `truncated` to decide it, so a complete final page arrives with a usable
 * cursor and only `truncated: false` says the walk is over. A fixture that
 * nulled the cursor on the last page would let a client paging on the wrong
 * field pass here and then page to the cap against the real server.
 */
function reply(over: Record<string, unknown>): Record<string, unknown> {
  return {
    instrument: 'GCZ6',
    tier: 4,
    tier_seconds: 256,
    tick_size: 0.1,
    row_count: 1024,
    band_ticks: 1024,
    truncated: false,
    next_before: 999,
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
    //
    // The third page carries a cursor too, and the walk stops there anyway:
    // `truncated` is the only field that says whether more of the window is
    // outstanding, so three calls rather than the page cap is the assertion
    // that this client reads the right one.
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

    // Both counts are stated as the literal as well as against the constant.
    // `toHaveLength(MAX_PAGES)` alone compares the module's output to the
    // module's own input, so the cap could be raised to any number without a
    // test noticing; only the loop bound RELATIVE to the cap was pinned.
    expect(MAX_PAGES).toBe(8);
    expect(calls).toHaveLength(8);
    expect(history.columns).toHaveLength(8);
    expect(history.truncated).toBe(true);
    expect(history.next_before).toBe(999);
  });

  it('resumes at the tier the previous walk ran at, on the FIRST request', async () => {
    // The result documents `next_before` as where a later call should resume,
    // and returns a live cursor whenever the walk stopped at the cap. Until now
    // the options could not express that: the only resume available was calling
    // again with `toMs = next_before`, which is a FIRST request, so
    // `repository.py:132-134` re-runs `select_tier` over the strictly narrower
    // remaining span and can return a FINER tier. That is the defect this
    // module's opening comment exists to prevent, reached through the resume it
    // was itself offering.
    //
    // Reachable rather than theoretical: exhausting the cap needs a span where
    // no tier qualifies, and a finer tier on the resume needs the remainder to
    // satisfy S' / 64 <= max_columns. Both hold together near the 200 floor for
    // a span of roughly 4.74 to 4.89 days, inside A-D13's 7-day retention.
    const { client, calls } = mockClient([reply({ columns: [column(1000)] })]);

    await fetchHeatmapHistory(client, { ...WINDOW, nextBefore: 2999, tier: 4 });

    expect(calls).toHaveLength(1);
    expect(calls[0].params.next_before).toBe(2999);
    expect(calls[0].params.tier).toBe(4);
  });

  it('refuses a resume cursor without the tier that produced it', async () => {
    // The pair is the whole point. A cursor on its own is exactly the
    // re-selecting first request above, so accepting it would reintroduce the
    // defect through the option meant to close it; a tier on its own is what
    // `repository.py` rejects as `tier_without_cursor`, and saying so here
    // costs a round trip less.
    const { client, calls } = mockClient([reply({ columns: [column(1000)] })]);

    await expect(
      fetchHeatmapHistory(client, { ...WINDOW, nextBefore: 2999 }),
    ).rejects.toThrow(/together/);
    await expect(
      fetchHeatmapHistory(client, { ...WINDOW, tier: 4 }),
    ).rejects.toThrow(/together/);
    expect(calls).toHaveLength(0);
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

  it('reports the instrument the server answered with, not the one asked for', async () => {
    // Today `repository.py:149` echoes the request string unchanged, so this
    // is the one guard in the module that no realistic reply can exercise.
    // It is pinned anyway: the reply carries an `instrument` field at all,
    // and that field is redundant unless the envelope is authoritative. A
    // server that starts resolving a root to a front month is the case, and
    // there the client overwriting the answer with what it asked for would
    // label GCZ6 columns as GC with nothing raising.
    const { client } = mockClient([
      reply({ instrument: 'GCZ6', columns: [column(1000)] }),
    ]);

    const history = await fetchHeatmapHistory(client, { ...WINDOW, instrument: 'GC' });

    expect(history.instrument).toBe('GCZ6');
  });

  it('surfaces a rejected request as an error rather than as an empty result', async () => {
    const { client } = mockClient([new Error('tier_without_cursor')]);

    await expect(fetchHeatmapHistory(client, WINDOW)).rejects.toThrow(/tier_without_cursor/);
  });

  // The two halves of this contract version independently, so a reply that is
  // missing a field is a real shape rather than an impossible one, and the
  // module's docstring says the whole envelope is refused rather than defaulted.
  // Only `tick_size` was covered, so five of the six guards could each be
  // replaced with a silent default and the suite stayed green.
  //
  // `tier` is the sharp one and is why this runs over all six rather than one
  // more. A reply that omits it would yield `tier = 0`, which the walk then
  // sends on the paged request; `repository.py:144-146` accepts tier 0 as a
  // valid tier when it arrives with a cursor, so page 2 comes back at 1-second
  // buckets while page 1 was at 256-second buckets and the result reports the
  // first page's tier over the concatenation. That is gate 3 blocker 4 exactly,
  // reached through a missing field instead of a re-selection.
  it.each(['instrument', 'tier', 'tier_seconds', 'tick_size', 'row_count', 'band_ticks'])(
    'refuses an envelope missing %s rather than defaulting it silently',
    async (field) => {
      const { client } = mockClient([reply({ [field]: undefined, columns: [column(1000)] })]);

      await expect(fetchHeatmapHistory(client, WINDOW)).rejects.toThrow(new RegExp(field));
    },
  );
});
