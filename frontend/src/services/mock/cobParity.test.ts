import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { parseCobBins } from '../../types/guards';
import { buildEvent } from './fixtures/events';
import { seededStream } from './prng';

/**
 * COB_SNAPSHOT bins/blocks field-set parity pin. The normative wire truth is
 * `src/booksmart/websocket/serializers.py :: serialize_cob_snapshot`, so the expected
 * field sets are EXTRACTED FROM THAT SOURCE at test time (a true cross-repo pin — a
 * backend rename of e.g. `age_s` flows into the extracted set and fails here, rather
 * than a self-declared list silently masking the drift).
 *
 * The live frame carries BOTH `bins` {price,bid,ask} (the flow COB + near-BBO consumers
 * read these) AND `blocks` {price,size,side,age_s} (the chart COB overlay
 * `parseCobBlocks(ev.blocks)` reads these). The mock is the frontend's model of that wire;
 * a bins→blocks confusion is exactly how the chart overlay could go dead on live, so this
 * pins the resolution: flow ⇐ bins, chart ⇐ blocks, both on one frame.
 */

const SERIALIZERS_PATH = resolve(
  dirname(fileURLToPath(import.meta.url)),
  '../../../../src/booksmart/websocket/serializers.py',
);

/** Isolate the `serialize_cob_snapshot` function body (up to the next top-level `def`). */
function serializeCobBody(src: string): string {
  const start = src.indexOf('def serialize_cob_snapshot(');
  if (start === -1) throw new Error('serialize_cob_snapshot not found in serializers.py');
  const nextDef = src.indexOf('\ndef ', start + 1);
  return src.slice(start, nextDef === -1 ? src.length : nextDef);
}

/** Keys of the return dict at brace-depth 1 (the top-level payload fields, excluding
 *  nested `balance`/`regime`/element dicts). Depth-tracked so it is indentation-agnostic. */
function topLevelReturnKeys(fnBody: string): Set<string> {
  const s = fnBody.slice(fnBody.indexOf('return {') + 'return '.length);
  const keys = new Set<string>();
  let depth = 0;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (c === '{' || c === '[') depth += 1;
    else if (c === '}' || c === ']') {
      depth -= 1;
      if (depth === 0) break;
    } else if (c === '"' && depth === 1) {
      const end = s.indexOf('"', i + 1);
      let j = end + 1;
      while (s[j] === ' ') j += 1;
      if (s[j] === ':') keys.add(s.slice(i + 1, end));
      i = end;
    }
  }
  return keys;
}

/** Field keys of the flat element dict under a `"<name>": [ { ... } ]` comprehension. */
function elementKeys(fnBody: string, name: string): Set<string> {
  const m = new RegExp(`"${name}":\\s*\\[\\s*\\{([^}]*)\\}`).exec(fnBody);
  if (!m) throw new Error(`${name} element dict not found in serialize_cob_snapshot`);
  return new Set([...m[1].matchAll(/"(\w+)":/g)].map((g) => g[1]));
}

const fnBody = serializeCobBody(readFileSync(SERIALIZERS_PATH, 'utf8'));
const serializerTopKeys = topLevelReturnKeys(fnBody);
const serializerBinKeys = elementKeys(fnBody, 'bins');
const serializerBlockKeys = elementKeys(fnBody, 'blocks');

describe('COB_SNAPSHOT bins/blocks parity (serialize_cob_snapshot)', () => {
  const ev = buildEvent('COB_SNAPSHOT', 'gc', seededStream('gc', 'cob-parity'));

  it('serialize_cob_snapshot exposes the pinned field sets (cross-repo drift guard)', () => {
    // Guards the extraction AND the wire contract: a backend rename fails HERE first.
    expect(serializerTopKeys).toEqual(
      new Set([
        'eventType',
        'ts',
        'instrument',
        'mid',
        'bins',
        'blocks',
        'balance',
        // #144 — per-SNAPSHOT (one config value gates every block), so it belongs here
        // and NOT in the block element set below.
        'block_min_size',
        'signal_block_min_size',
        'regime',
      ]),
    );
    expect(serializerBinKeys).toEqual(new Set(['price', 'bid', 'ask']));
    expect(serializerBlockKeys).toEqual(new Set(['price', 'size', 'side', 'age_s']));
  });

  it('the mock fixture carries the serializer top-level field set', () => {
    expect(new Set(Object.keys(ev))).toEqual(serializerTopKeys);
  });

  it('mock bins/blocks element fields match the serializer element dicts', () => {
    const bins = ev.bins as Record<string, unknown>[];
    const blocks = ev.blocks as Record<string, unknown>[];
    expect(bins.length).toBeGreaterThan(0);
    expect(blocks.length).toBeGreaterThan(0);
    expect(new Set(Object.keys(bins[0]))).toEqual(serializerBinKeys);
    expect(new Set(Object.keys(blocks[0]))).toEqual(serializerBlockKeys);
  });

  it('flow resolves the book from bins (chart resolves its overlay from blocks)', () => {
    const parsed = parseCobBins(ev.bins);
    expect(parsed).not.toBeNull();
    expect(parsed?.length).toBe((ev.bins as unknown[]).length);
  });
});
