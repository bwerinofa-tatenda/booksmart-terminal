/**
 * The dev-only route that renders the engine, and what its loop drains.
 *
 * D19 puts Phase 3's mount on a route rather than a section so that F12 stays
 * open, which is why the first arm asserts an absence as well as a presence: a
 * heatmap registered in `sections.ts` would put a rail entry in front of every
 * operator and answer F12 by accident rather than by a decision.
 *
 * The other four arms are about the frame loop, and nothing else in this suite
 * can see them. `heatMailboxes` exists to break the coupling between a column
 * arriving twenty times a second and React re-rendering, so the renderer drains
 * on its own clock; `liveHeatWiring` proves the socket fills the mailbox and
 * stops there, and no other test owns a clock or an engine. Every defect
 * between the mailbox and the canvas therefore lives in the gap these arms
 * close: draining the wrong product, never draining, and the two halves of an
 * unmount that leaks. The leak matters more than it looks, because a browser
 * caps how many WebGL contexts exist at once, so a route that does not dispose
 * takes a handful of remounts to go permanently black.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';

import { AppRoutes } from '../../app/router';
import { SECTIONS } from '../../app/sections';
import { ProductContext } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import { usePeekStore } from '../../store/peek';
import { HeatmapEngine } from './engine/HeatmapEngine';
import { HeatmapDevPage } from './HeatmapDevPage';
import { heatMailboxes } from './heatMailboxes';

/** A header-only BKH2 frame, as `liveHeatWiring` builds one. `ts` is all these
 * arms read back, and a header-only frame is a legal column. */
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

/* -- manual rAF queue, as `chartPerf.test.tsx` drives one ------------------- */
let rafCbs = new Map<number, FrameRequestCallback>();
let rafId = 0;
const origRaf = globalThis.requestAnimationFrame;
const origCancel = globalThis.cancelAnimationFrame;

function flushRaf(): number {
  const pending = [...rafCbs.values()];
  rafCbs.clear();
  for (const cb of pending) cb(0);
  return pending.length;
}

function renderPage(active: ProductId, path = '/dev/heatmap?heat=1') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <ProductContext.Provider value={{ active, section: undefined, facts: {}, closes: {} }}>
        <HeatmapDevPage />
      </ProductContext.Provider>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  rafCbs = new Map();
  rafId = 0;
  globalThis.requestAnimationFrame = (cb: FrameRequestCallback): number => {
    const id = ++rafId;
    rafCbs.set(id, cb);
    return id;
  };
  globalThis.cancelAnimationFrame = (id: number): void => {
    rafCbs.delete(id);
  };
  usePeekStore.setState({ show: false, position: 'bottom' });
  heatMailboxes.clear();
});

afterEach(() => {
  globalThis.requestAnimationFrame = origRaf;
  globalThis.cancelAnimationFrame = origCancel;
});

describe('the dev-only heatmap route', () => {
  it('arm 1: mounts on /dev/heatmap and stays off the section matrix', async () => {
    render(
      <MemoryRouter initialEntries={['/dev/heatmap?heat=1']}>
        <AppRoutes />
      </MemoryRouter>,
    );

    const host = await screen.findByTestId('heatmap-dev');
    // The engine creates its own canvas (`heatmapLayout.contract`), so the page
    // has to put that element somewhere. Querying inside the host rather than
    // the document keeps the arm blind to every other canvas in the shell.
    expect(host.querySelector('canvas')).not.toBeNull();

    // D19. The absence half, which is the half a rail entry would break.
    expect(SECTIONS.map((section) => section.id)).not.toContain('heatmap');
    expect(SECTIONS).toHaveLength(6);
  });

  it('arm 2: draws what the mailbox is holding, on the frame clock', () => {
    const ingest = vi.spyOn(HeatmapEngine.prototype, 'ingest');
    renderPage('gc');

    // Seeded AFTER the mount, so a page that drained once and stopped fails
    // here. The mount's own first drain is cleared for the same reason.
    ingest.mockClear();
    heatMailboxes.accept('gc', frame(1_234));
    expect(flushRaf()).toBeGreaterThan(0);

    const columns = ingest.mock.calls.flatMap((call) => call[0]);
    expect(columns.map((column) => column.ts)).toEqual([1_234]);
  });

  it('arm 3: drains the active product and no other', () => {
    // The mutant this exists for is a hardcoded 'gc', which every other arm
    // here would pass, because `/dev/heatmap` names no product and so resolves
    // to the default. Only an injected context can see it.
    const drain = vi.spyOn(heatMailboxes, 'drain');
    renderPage('nq');
    flushRaf();

    const asked = drain.mock.calls.map((call) => call[0]);
    expect(asked.length).toBeGreaterThan(0);
    expect(new Set(asked)).toEqual(new Set(['nq']));
  });

  it('arm 4: disposes the engine when the route unmounts', () => {
    const dispose = vi.spyOn(HeatmapEngine.prototype, 'dispose');
    const view = renderPage('gc');
    expect(dispose).not.toHaveBeenCalled();

    view.unmount();
    expect(dispose).toHaveBeenCalledTimes(1);
  });

  it('arm 5: stops the frame loop when the route unmounts', () => {
    const ingest = vi.spyOn(HeatmapEngine.prototype, 'ingest');
    const view = renderPage('gc');
    expect(flushRaf()).toBeGreaterThan(0);

    view.unmount();
    ingest.mockClear();
    heatMailboxes.accept('gc', frame(5_678));

    // Nothing is queued, so nothing runs. A loop that re-arms itself before the
    // cleanup cancels would keep draining a mailbox for an unmounted canvas.
    expect(flushRaf()).toBe(0);
    expect(ingest).not.toHaveBeenCalled();
  });
});
