/**
 * The live column mailbox, and the path a frame takes to reach it.
 *
 * Two things are pinned here and they fail in different places. The mailbox
 * itself is bounded and ordered. The wiring is that a `heat` message posted by
 * the worker reaches it at all: `ConnectionManager.onWorkerMessage` is a switch
 * with no default, so a variant it does not name is discarded silently, with
 * the codec, the transfer and the mailbox all working (G4).
 */

import { describe, expect, it } from 'vitest';

import {
  ConnectionManager,
  ManagedConnection,
  type WorkerFactory,
  type WorkerHandle,
} from '../../services/ws/ConnectionManager';
import type { WorkerCommand, WorkerMessage } from '../../services/ws/protocol';
import type { HeatmapHistoryColumn } from './fetchHeatmapHistory';
import { HEAT_MAILBOX_CAPACITY, HeatMailbox } from './heatMailbox';
import { joinColumns } from './joinColumns';

/** A header-only BKH2 frame. `epoch_ms` is the only field these arms read. */
function frame(epochMs: number): ArrayBuffer {
  const bytes = new Uint8Array(40);
  const view = new DataView(bytes.buffer);
  bytes.set([0x42, 0x4b, 0x48, 0x32]); // "BKH2"
  view.setUint8(4, 2); // version
  view.setBigUint64(12, BigInt(epochMs), true);
  view.setUint16(24, 1024, true); // row_count, 1024 on every frame
  view.setUint16(32, 0, true); // level_count: header-only
  view.setUint16(38, 1, true); // source_count
  return bytes.buffer;
}

function makeFakeWorker() {
  const posted: WorkerCommand[] = [];
  let onMsg: (m: WorkerMessage) => void = () => undefined;
  const handle: WorkerHandle = {
    post: (cmd) => posted.push(cmd),
    onMessage: (cb) => {
      onMsg = cb;
    },
    terminate: () => undefined,
  };
  return { handle, drive: (m: WorkerMessage) => onMsg(m) };
}

/**
 * One fake worker per connection, addressed by url.
 *
 * `makeFakeWorker` above hands the SAME handle to every connection, so the
 * second one to be built overwrites the first's callback and there is only one
 * socket to drive. Keying on the url is what makes a second product a second
 * connection, which is the whole of what N9 asks for.
 */
function makeFakeWorkers() {
  const byUrl = new Map<string, (m: WorkerMessage) => void>();
  const factory: WorkerFactory = (url) => ({
    post: () => undefined,
    onMessage: (cb) => {
      byUrl.set(url, cb);
    },
    terminate: () => undefined,
  });
  return {
    factory,
    drive(url: string, m: WorkerMessage) {
      const onMsg = byUrl.get(url);
      // Thrown rather than ignored: a typo in the url would otherwise deliver
      // nothing, and an arm asserting on what arrived would read an empty list
      // as the code under test being wrong.
      if (!onMsg) throw new Error(`no fake worker at ${url}`);
      onMsg(m);
    },
  };
}

describe('HeatMailbox', () => {
  it('keeps the four newest of ten, in arrival order', () => {
    const mailbox = new HeatMailbox();

    for (let i = 0; i < 10; i += 1) mailbox.accept(frame(1_000 + i));

    // Newest four, and in the order they arrived rather than reversed: the
    // renderer applies them to consecutive ring slots.
    expect(mailbox.drain().map((column) => column.ts)).toEqual([1_006, 1_007, 1_008, 1_009]);
  });

  it('decodes a frame into the type the history fetch returns', () => {
    const mailbox = new HeatMailbox();

    mailbox.accept(frame(1_700_000_000_000));

    const [column] = mailbox.drain();
    expect(column.ts).toBe(1_700_000_000_000);
    expect(column.header.epoch_ms).toBe(1_700_000_000_000);
    expect(column.dense).toHaveLength(2048);
  });

  it('is empty after a drain', () => {
    const mailbox = new HeatMailbox();
    mailbox.accept(frame(1));

    mailbox.drain();

    expect(mailbox.size).toBe(0);
    expect(mailbox.drain()).toEqual([]);
  });

  it('holds at most the capacity it declares', () => {
    const mailbox = new HeatMailbox();

    for (let i = 0; i < HEAT_MAILBOX_CAPACITY + 3; i += 1) mailbox.accept(frame(i));

    expect(mailbox.size).toBe(HEAT_MAILBOX_CAPACITY);
  });

  it('joins with stored history under one type', () => {
    // The client seam, checked by the compiler as much as by the assertion: a
    // mailbox handing back anything other than a `HeatmapHistoryColumn` fails
    // here at compile time, which is what stops a second column type existing.
    //
    // The annotation comes from the FETCH's type and never from the mailbox's
    // own. Typing it `ReturnType<HeatMailbox['drain']>` agrees with whatever
    // the mailbox happens to return, which is no check at all: it is what let
    // a mailbox handing back raw `ArrayBuffer`s compile clean (M-G11).
    // `joinColumns` cannot carry this on its own either, being generic over
    // `{ts: number}` alone, so it would accept any two matching shapes.
    const mailbox = new HeatMailbox();
    mailbox.accept(frame(300));

    const live: HeatmapHistoryColumn[] = mailbox.drain();
    const history: HeatmapHistoryColumn[] = [{ ...live[0], ts: 100 }];
    const joined = joinColumns(history, live, 200);

    expect(joined.map((column) => column.ts)).toEqual([100, 300]);
  });
});

describe('a heat message reaching the mailbox', () => {
  it('arrives through onWorkerMessage', () => {
    const mailbox = new HeatMailbox();
    const fake = makeFakeWorker();
    new ManagedConnection('ws://x', 'tok', {
      workerFactory: () => fake.handle,
      onHeatFrame: (buffer) => mailbox.accept(buffer),
    });

    fake.drive({ type: 'heat', frame: frame(1_234) });

    expect(mailbox.drain().map((column) => column.ts)).toEqual([1_234]);
  });

  it('arrives keyed by product through the multi-product manager', () => {
    // The other half of the wiring, and the half a unit test on
    // `ManagedConnection` cannot see: nothing in the app constructs one
    // directly, so a frame that reaches `onHeatFrame` there and stops has
    // still not reached a browser.
    const fake = makeFakeWorker();
    const seen: [string, number][] = [];
    const mailbox = new HeatMailbox();
    const manager = new ConnectionManager({
      workerFactory: () => fake.handle,
      urlFor: () => 'ws://x',
      onHeatFrame: (product, buffer) => {
        mailbox.accept(buffer);
        seen.push([product, mailbox.drain()[0].ts]);
      },
    });
    manager.subscribe('gc', 'PRICE_TICK', () => undefined);

    fake.drive({ type: 'heat', frame: frame(9_999) });

    expect(seen).toEqual([['gc', 9_999]]);
  });

  it('keys each frame by the connection it arrived on, not by a shared id', () => {
    // Council minor N9. The arm above cannot see a wrong key, because with one
    // product connected a closure reporting the first product, the peer, or
    // the constant 'gc' all answer 'gc' and it passes. Measured before this
    // arm existed: a first-product mutant and a peer mutant on
    // ConnectionManager's per-connection onHeatFrame both survived all 116
    // tests of the ws and heatmap suites.
    const workers = makeFakeWorkers();
    const seen: [string, number][] = [];
    const manager = new ConnectionManager({
      workerFactory: workers.factory,
      urlFor: (product) => `ws://x/${product.id}`,
      onHeatFrame: (product, buffer) => {
        const mailbox = new HeatMailbox();
        mailbox.accept(buffer);
        seen.push([product, mailbox.drain()[0].ts]);
      },
    });
    manager.subscribe('gc', 'PRICE_TICK', () => undefined);
    manager.subscribe('es', 'PRICE_TICK', () => undefined);

    // Distinct epochs as well as distinct products, so the pairing is checked
    // and not merely the two keys appearing. ES is driven first, so a closure
    // reading the LAST connection built fails on gc's frame rather than
    // agreeing with the arrival order by accident.
    workers.drive('ws://x/es', { type: 'heat', frame: frame(2) });
    workers.drive('ws://x/gc', { type: 'heat', frame: frame(1) });

    expect(seen).toEqual([
      ['es', 2],
      ['gc', 1],
    ]);
  });

  it('does not reach the event listeners', () => {
    // The other half of the switch: a column is not an event and must not be
    // dispatched as one, where `normalizeFrame` would find no `eventType` and
    // drop it after the copy.
    const seen: unknown[] = [];
    const fake = makeFakeWorker();
    const conn = new ManagedConnection('ws://x', 'tok', {
      workerFactory: () => fake.handle,
      onHeatFrame: () => undefined,
    });
    conn.subscribe('PRICE_TICK', (payload) => seen.push(payload));

    fake.drive({ type: 'heat', frame: frame(1) });

    expect(seen).toEqual([]);
  });
});
