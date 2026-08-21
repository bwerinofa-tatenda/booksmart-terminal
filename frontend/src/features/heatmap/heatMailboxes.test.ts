/**
 * The product-keyed registry of live column mailboxes.
 *
 * `HeatMailbox` holds one product's columns and is deliberately unguarded: a
 * frame the codec refuses throws out of `accept`, because rendering a plausible
 * half-empty column is the outcome that decoder exists to prevent. That is the
 * right behaviour for the mailbox and the wrong behaviour at the transport
 * callback, which is where this registry sits: a throw there escapes the
 * worker's message handler, and at 20 Hz a codec disagreement would do it
 * twenty times a second for the life of the tab.
 *
 * So the containment is here and it is the same shape the Python sampler's
 * slot containment settled on (opus F6): a cumulative counter that never
 * clears, one report when the trouble starts, and another every 1,200
 * rejections, which is once a minute at 20 Hz.
 */

import { afterEach, describe, expect, it, vi } from 'vitest';

import { HEAT_RELOG_EVERY, HeatMailboxes } from './heatMailboxes';

/** A header-only BKH2 frame. `epoch_ms` is the only field these arms read. */
function frame(epochMs: number): ArrayBuffer {
  const bytes = new Uint8Array(40);
  const view = new DataView(bytes.buffer);
  bytes.set([0x42, 0x4b, 0x48, 0x32]); // "BKH2"
  view.setUint8(4, 2); // version
  view.setBigUint64(12, BigInt(epochMs), true);
  view.setUint16(24, 1024, true); // row_count
  view.setUint16(32, 0, true); // level_count: header-only
  view.setUint16(38, 1, true); // source_count
  return bytes.buffer;
}

/** Right length, wrong magic: rejected by the codec rather than by the reader. */
function malformed(): ArrayBuffer {
  return new Uint8Array(40).buffer;
}

afterEach(() => vi.restoreAllMocks());

describe('HeatMailboxes', () => {
  it('keeps one mailbox per product', () => {
    const boxes = new HeatMailboxes();

    boxes.accept('gc', frame(1));
    boxes.accept('es', frame(2));

    // Distinct epochs as well as distinct products: with the same epoch on
    // both, a registry holding ONE shared mailbox would answer correctly for
    // whichever product was drained first and the arm would pass.
    expect(boxes.drain('gc').map((c) => c.ts)).toEqual([1]);
    expect(boxes.drain('es').map((c) => c.ts)).toEqual([2]);
  });

  it('drains a product that has never been written to', () => {
    // The renderer polls on a frame clock and starts before the first column
    // arrives, so this is the common case at mount and not an edge.
    expect(new HeatMailboxes().drain('nq')).toEqual([]);
  });

  it('empties a mailbox on drain, so a second poll sees nothing twice', () => {
    const boxes = new HeatMailboxes();
    boxes.accept('gc', frame(1));

    expect(boxes.drain('gc')).toHaveLength(1);
    expect(boxes.drain('gc')).toEqual([]);
  });

  it('clears every product', () => {
    const boxes = new HeatMailboxes();
    boxes.accept('gc', frame(1));
    boxes.accept('es', frame(2));

    boxes.clear();

    expect(boxes.drain('gc')).toEqual([]);
    expect(boxes.drain('es')).toEqual([]);
  });
});

describe('a frame the codec refuses', () => {
  it('does not throw out of the transport callback', () => {
    vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const boxes = new HeatMailboxes();

    expect(() => boxes.accept('gc', malformed())).not.toThrow();
  });

  it('is counted, and the count is cumulative', () => {
    vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const boxes = new HeatMailboxes();

    boxes.accept('gc', malformed());
    boxes.accept('gc', frame(1));
    boxes.accept('es', malformed());

    // Across products and across recoveries. A per-product or per-episode
    // count answers "is it broken right now", which the log line already
    // answers; this one answers how much the session has lost.
    expect(boxes.rejected).toBe(2);
  });

  it('leaves the good columns of the same product alone', () => {
    vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const boxes = new HeatMailboxes();

    boxes.accept('gc', frame(1));
    boxes.accept('gc', malformed());
    boxes.accept('gc', frame(2));

    expect(boxes.drain('gc').map((c) => c.ts)).toEqual([1, 2]);
  });

  it('reports on a bound rather than on every frame', () => {
    // An identity and not a ceiling: 2,500 rejections is the first, the
    // 1,200th and the 2,400th, so exactly three. Asserting "at most a few"
    // would pass on a report per frame once the number is small enough.
    const spy = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const boxes = new HeatMailboxes();
    const bad = malformed();

    for (let i = 0; i < 2 * HEAT_RELOG_EVERY + 100; i += 1) boxes.accept('gc', bad);

    expect(spy).toHaveBeenCalledTimes(3);
    expect(boxes.rejected).toBe(2 * HEAT_RELOG_EVERY + 100);
  });
});
