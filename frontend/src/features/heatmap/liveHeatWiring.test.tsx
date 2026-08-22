/**
 * The production path a live column takes, from the route to a decoded column.
 *
 * This is the arm codex BLOCKER 1 asked for. Every piece of the transport was
 * already built and unit-tested and nothing in the shipped app asked the server
 * for `HEAT_COLUMN` or held what came back, so a deploy would have armed a 20 Hz
 * book walk that no browser could reach. The unit tests could not see that,
 * because each one wires the piece under test by hand.
 *
 * Two arms, and they fail in different places on purpose:
 *
 * - the app ASKS. Route to `replaceTopics`, on the mock source, the same
 *   harness `app/providers.test.tsx` uses for boot topic arming.
 * - what ARRIVES is held. Route to `heatMailboxes`, on the real
 *   `WebSocketDataSource` and the real `ConnectionManager`, with a fake worker
 *   in place of the socket.
 *
 * The second arm pins the WIRING and not the product key: all three connections
 * resolve to one URL under vite's DEV branch, so the fake workers cannot be
 * told apart by address and every one of them is driven. The key is pinned in
 * `heatMailbox.test.ts`, by the arm council minor N9 asked for.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';

import { AppRoutes } from '../../app/router';
import { MockDataSource } from '../../services/datasource/MockDataSource';
import type { WorkerHandle } from '../../services/ws/ConnectionManager';
import type { WorkerMessage } from '../../services/ws/protocol';
import { saveSession } from '../../services/auth/session';
import { useAuthStore } from '../../store/auth';
import { usePeekStore } from '../../store/peek';
import { heatMailboxes } from './heatMailboxes';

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

/**
 * Every worker the app builds, in construction order.
 *
 * `vi.hoisted` because a `vi.mock` factory is lifted above the imports and
 * cannot close over a plain `const` declared here.
 */
const fake = vi.hoisted(() => {
  const listeners: ((m: WorkerMessage) => void)[] = [];
  return {
    listeners,
    factory: (): WorkerHandle => ({
      post: () => undefined,
      onMessage: (cb) => {
        listeners.push(cb);
      },
      terminate: () => undefined,
    }),
  };
});

/**
 * The real `WebSocketDataSource`, with a fake worker injected at the one seam
 * that would otherwise open a socket. Everything between the route and the
 * mailbox is the shipped code.
 */
vi.mock('../../services/datasource/WebSocketDataSource', async (importOriginal) => {
  const actual =
    await importOriginal<typeof import('../../services/datasource/WebSocketDataSource')>();
  class Injected extends actual.WebSocketDataSource {
    constructor(options: Record<string, unknown> = {}) {
      super({ ...options, workerFactory: fake.factory });
    }
  }
  return { ...actual, WebSocketDataSource: Injected };
});

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  usePeekStore.setState({ show: false, position: 'bottom' });
  heatMailboxes.clear();
  fake.listeners.length = 0;
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.restoreAllMocks();
});

describe('the app asking for the live column', () => {
  it('carries HEAT_COLUMN on the active product when the route asks for it', async () => {
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart?heat=1');
    await screen.findByText(/BOOKSMART/);

    const gc = spy.mock.calls.filter((call) => call[0] === 'gc');
    expect(gc.length).toBeGreaterThan(0);
    for (const call of gc) expect(call[1]).toContain('HEAT_COLUMN');
  });

  it('does not carry it on the same route without the flag', async () => {
    // The control, and the expensive direction: asking is what makes the
    // server walk the book twenty times a second, so a set that carried the
    // topic unconditionally would arm every dashboard on every route.
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart');
    await screen.findByText(/BOOKSMART/);

    const gc = spy.mock.calls.filter((call) => call[0] === 'gc');
    expect(gc.length).toBeGreaterThan(0);
    for (const call of gc) expect(call[1]).not.toContain('HEAT_COLUMN');
  });

  it('does not ask for it on a watchlist connection', async () => {
    // The tail is per product and only the active one has a surface for it.
    // A watchlist product carrying the topic would arm a second sampler for a
    // connection that renders one price.
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/gc/chart?heat=1');
    await screen.findByText(/BOOKSMART/);

    const others = spy.mock.calls.filter((call) => call[0] !== 'gc');
    expect(others.length).toBeGreaterThan(0);
    for (const call of others) expect(call[1]).not.toContain('HEAT_COLUMN');
  });

  it('asks the routed product and no other when the route is not the default', async () => {
    // Every arm above routes to `/gc`, which is also the product the boot
    // connection opens. That makes them all blind to the same thing: the
    // bootstrap reads the route's SECTION and its `?heat=1`, and never its
    // PRODUCT, so it arms the default with whatever the query string asked
    // for. On `/nq/chart?heat=1` the browser therefore asks GOLD to walk its
    // book twenty times a second, for a page that renders NQ.
    //
    // ProductProvider corrects it one effect later, which makes the window
    // short rather than absent, and short is not a property this can rest on:
    // the correction is a REPLACE, so anything that delays it (a slow first
    // paint, a suspended route, an error boundary retry) holds the wrong
    // subscription open for exactly that long on a product the POC is not
    // rolling.
    const spy = vi.spyOn(MockDataSource.prototype, 'replaceTopics');
    renderAt('/nq/chart?heat=1');
    await screen.findByText(/BOOKSMART/);

    const nq = spy.mock.calls.filter((call) => call[0] === 'nq');
    expect(nq.length).toBeGreaterThan(0);
    for (const call of nq) expect(call[1]).toContain('HEAT_COLUMN');

    // The half that fails today. Not "the last call is clean" but "no call
    // ever carried it", because the defect is a subscription that exists for
    // a window and is then replaced.
    const others = spy.mock.calls.filter((call) => call[0] !== 'nq');
    expect(others.length).toBeGreaterThan(0);
    for (const call of others) expect(call[1]).not.toContain('HEAT_COLUMN');
  });
});

describe('a live column arriving in the browser', () => {
  beforeEach(() => {
    // The live source, which is the only one that carries the heat callback.
    vi.stubEnv('VITE_USE_MOCK', 'false');
    saveSession('test-token', 3_600_000);
    useAuthStore.setState({ token: 'test-token' });
  });

  it('reaches the mailbox decoded, through the shipped wiring', async () => {
    renderAt('/gc/chart?heat=1');
    await screen.findByText(/BOOKSMART/);
    expect(fake.listeners.length).toBeGreaterThan(0);

    for (const listen of fake.listeners) {
      listen({ type: 'heat', frame: frame(1_234) } satisfies WorkerMessage);
    }

    expect(heatMailboxes.drain('gc').map((column) => column.ts)).toEqual([1_234]);
  });

  it('holds nothing when no column has arrived', async () => {
    // The control. Without it the arm above passes on a registry that
    // manufactures a column, and on a mailbox seeded by anything else in the
    // shell that happens to decode a frame.
    renderAt('/gc/chart?heat=1');
    await screen.findByText(/BOOKSMART/);

    expect(heatMailboxes.drain('gc')).toEqual([]);
  });
});
