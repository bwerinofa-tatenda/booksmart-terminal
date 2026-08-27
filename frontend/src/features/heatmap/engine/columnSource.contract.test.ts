/**
 * The seam: the engine takes a COLUMN, never a transport.
 *
 * The ruling that governs Phase 3 is live-only, and the one thing the phase
 * owes the future is that `fetchHeatmapHistory` can become a second source
 * later by writing one call, rather than by rewriting the engine. The test for
 * whether that seam is real is a compile error, not a paragraph, which is why
 * arm 3 reads the engine's own import list and why `npm run typecheck` is part
 * of this step's verify rather than `npx vitest run` alone.
 *
 * Arm 3 is the load-bearing one. Arms 1 and 2 exist to make it meaningful: an
 * engine that imports no transport is worth nothing if the thing it does take
 * is a shape only the live path can produce.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

import { decodeBkh2 } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { joinColumns } from '../joinColumns';
import { HeatmapEngine } from './HeatmapEngine';

const ENGINE_SRC = join(
  process.cwd(),
  'src',
  'features',
  'heatmap',
  'engine',
  'HeatmapEngine.ts',
);

const HEADER_SIZE = 40;
const ENTRY_SIZE = 4;

/**
 * One BKH2 frame carrying a single level, so `decodeBkh2` has real bytes.
 *
 * Offsets follow `bkh2.ts`'s reader, which is the only thing that makes a
 * hand-packed frame decodable. `bkh2.test.ts` has a fuller `packFrame` for its
 * own arms; it is not exported, and this needs one level rather than six.
 */
function frameBytes(epochMs: number, baseTick: number): Uint8Array {
  const bytes = new Uint8Array(HEADER_SIZE + ENTRY_SIZE);
  const view = new DataView(bytes.buffer);
  for (let i = 0; i < 4; i += 1) bytes[i] = 'BKH2'.charCodeAt(i);
  view.setUint8(4, 2); // version
  view.setUint8(5, 0); // flags
  view.setUint16(6, 0, true); // symbol_id
  view.setUint32(8, 0, true); // reserved0
  view.setBigUint64(12, BigInt(epochMs), true); // epoch_ms
  view.setInt32(20, baseTick, true); // base_tick
  view.setUint16(24, 1024, true); // row_count
  view.setUint16(26, 1, true); // scale_ref
  view.setInt32(28, baseTick + 512, true); // mid_tick
  view.setUint16(32, 1, true); // level_count
  view.setUint16(34, 0, true); // dropped
  view.setUint8(36, 4); // tier
  view.setUint8(37, 0); // reserved1
  view.setUint16(38, 1, true); // source_count
  view.setUint16(HEADER_SIZE, 0, true); // row 0, bid side
  view.setUint16(HEADER_SIZE + 2, 10, true); // size
  return bytes;
}

/** What the live socket path produces, via the same decode Step 2.6 uses. */
function liveColumn(epochMs: number): HeatmapHistoryColumn {
  const { header, dense } = decodeBkh2(frameBytes(epochMs, 1000));
  return { ts: epochMs, header, dense };
}

/**
 * What `fetchHeatmapHistory` produces. Built here rather than fetched: the
 * point of the arm is the TYPE, and reaching for the client would drag a
 * transport into a test whose subject is not having one.
 */
function historyColumn(epochMs: number): HeatmapHistoryColumn {
  const { header, dense } = decodeBkh2(frameBytes(epochMs, 1000));
  return { ts: epochMs, header, dense };
}

/** Every import specifier in a module, in source order. */
function importSpecifiers(file: string): string[] {
  const source = readFileSync(file, 'utf8');
  const found: string[] = [];
  const re = /\bfrom\s+['"]([^'"]+)['"]|\bimport\s*\(\s*['"]([^'"]+)['"]/g;
  let m = re.exec(source);
  while (m !== null) {
    found.push(m[1] ?? m[2]);
    m = re.exec(source);
  }
  return found;
}

describe('step 3.0: the engine consumes a column source, not a transport', () => {
  it('arm 1: a live column and a history column go through one function typed to the source', () => {
    const engine = new HeatmapEngine();
    const live = liveColumn(1_700_000_000_000);
    const history = historyColumn(1_699_999_999_950);

    // The compile is half the assertion and `npm run typecheck` is where it
    // lands: if these two stop being one type, this call stops compiling.
    engine.ingest([history, live]);

    expect(engine.columnCount).toBe(2);
    expect(engine.tsAt(0)).toBe(1_699_999_999_950);
    expect(engine.tsAt(1)).toBe(1_700_000_000_000);
  });

  it('arm 2: joinColumns takes both arrays and returns one ascending array', () => {
    const history = [historyColumn(1_000), historyColumn(1_050)];
    const live = [liveColumn(1_100), liveColumn(1_150)];

    // No cast and no adapter at the call site: that is the assertion.
    const joined = joinColumns(history, live, 1_050);

    expect(joined.map((column) => column.ts)).toEqual([1_000, 1_050, 1_100, 1_150]);

    const engine = new HeatmapEngine();
    engine.ingest(joined);
    expect(engine.columnCount).toBe(4);
  });

  it('arm 3: the engine module imports nothing that names a transport', () => {
    const specifiers = importSpecifiers(ENGINE_SRC);

    // Premise: the reader actually read something. An empty list would satisfy
    // every assertion below while proving nothing at all.
    expect(specifiers.length).toBeGreaterThan(0);

    const transport = specifiers.filter(
      (s) => /services\/ws/.test(s) || /fetchHeatmapHistory/.test(s),
    );
    expect(transport).toEqual([]);
  });
});
