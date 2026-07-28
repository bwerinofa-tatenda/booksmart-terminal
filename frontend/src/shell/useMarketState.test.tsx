import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import { DataSourceContext } from '../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../products/productContext';
import type { ProductId } from '../products/registry';
import { createFakeDataSource, type FakeDataSource } from '../test/shellHarness';
import { useMarketState } from './useMarketState';

const nowS = () => Math.floor(Date.now() / 1000);

function Probe({ p = '' }: { p?: string }) {
  const { open, phase, resumesAt, name, ts, stale } = useMarketState();
  return (
    <div>
      <span data-testid={`${p}open`}>{String(open)}</span>
      <span data-testid={`${p}phase`}>{phase ?? 'null'}</span>
      <span data-testid={`${p}resumesAt`}>{resumesAt ?? 'null'}</span>
      <span data-testid={`${p}name`}>{name ?? 'null'}</span>
      <span data-testid={`${p}ts`}>{ts === null ? 'null' : String(ts)}</span>
      <span data-testid={`${p}stale`}>{String(stale)}</span>
    </div>
  );
}

function Harness({ ds, active }: { ds: FakeDataSource; active: ProductId }) {
  const value: ProductContextValue = { active, section: 'chart', facts: {}, closes: {} };
  return (
    <DataSourceContext.Provider value={ds}>
      <ProductContext.Provider value={value}>
        <Probe />
      </ProductContext.Provider>
    </DataSourceContext.Provider>
  );
}

// Two hook instances in ONE commit sharing the module-scoped epoch map: `persistent-` is UNKEYED
// (the TopBar StatusDot — re-renders on switch, never remounts) and `page-` is keyed by product
// (a routed section page — remounts on every switch). Reproduces the real cross-instance topology.
function DualHarness({ ds, active }: { ds: FakeDataSource; active: ProductId }) {
  const value: ProductContextValue = { active, section: 'chart', facts: {}, closes: {} };
  return (
    <DataSourceContext.Provider value={ds}>
      <ProductContext.Provider value={value}>
        <Probe p="persistent-" />
        <Probe key={active} p="page-" />
      </ProductContext.Provider>
    </DataSourceContext.Provider>
  );
}

describe('useMarketState', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('a fresh killzone frame opens the market', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    expect(screen.getByTestId('open').textContent).toBe('null'); // absent → neutral (not closed)
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('LONDON');
  });

  it('a frame older than 90s closes the market (stale)', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('stale').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('NEW_YORK'); // retained for the "last" label
  });

  it('no frame at all is neutral (absent → null, not stale, not closed)', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    expect(screen.getByTestId('open').textContent).toBe('null'); // neutral, NOT false
    expect(screen.getByTestId('stale').textContent).toBe('false');
    expect(screen.getByTestId('ts').textContent).toBe('null');
  });

  it('with no frame at all, caps from neutral to closed after NO_FRAME_CAP_S of waiting', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    expect(screen.getByTestId('open').textContent).toBe('null'); // neutral inside the wait window

    // No frame ever arrives (empty latest-frame cache). Once the cap elapses the wait
    // caps out → closed, so MARKET CLOSED stays reachable on a cold weekend boot.
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('ts').textContent).toBe('null'); // still no frame ever seen
  });

  // Operator item 8: `es|nq/options` took 120s to say MARKET CLOSED where `gc/options`
  // took 5s. GC's 5s is the accident (its ring restores a 2026-07-19 killzone frame,
  // already stale); this path is the real one, and it was 90s of cap plus up to a full
  // 30s tick before the verdict could land.
  it('the no-frame verdict lands at the cap, not at the next coarse tick', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="nq" />);

    act(() => {
      vi.advanceTimersByTime(30_000); // one broadcast cadence — still inside the cap
    });
    expect(screen.getByTestId('open').textContent).toBe('null');

    act(() => {
      vi.advanceTimersByTime(11_500); // 41.5s total: past the cap, before the 60s tick
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
  });

  it('a frame arriving inside the cap window keeps the market open (no early flash)', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => {
      vi.advanceTimersByTime(35_000);
    });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');

    // The one-shot cap timer must not fire a verdict over a frame we now hold.
    act(() => {
      vi.advanceTimersByTime(20_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('true');
  });

  it('a fresh frame after staleness reopens', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'SYDNEY' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('SYDNEY');
  });

  it('a remounted instance adopts the product wait epoch (closed stays closed, no fresh null window)', () => {
    // 'es' is used by no other test → the module-scoped wait epoch stays isolated here.
    const ds = createFakeDataSource();
    const first = render(<Harness ds={ds} active="es" />);
    expect(screen.getByTestId('open').textContent).toBe('null'); // neutral inside the wait window
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false'); // wait capped out → closed
    first.unmount();

    // A FRESH hook instance for the SAME product (section-nav remount) must adopt the already
    // expired module wait epoch → closed AT ONCE, NOT restart a 90s neutral window. Pre-fix the
    // per-instance waitStart re-seeded to mount time → this read 'null' again (the bug).
    render(<Harness ds={ds} active="es" />);
    expect(screen.getByTestId('open').textContent).toBe('false');
  });

  it('a product switch resets name/ts to neutral (unkeyed consumer)', () => {
    const ds = createFakeDataSource();
    const { rerender } = render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');

    rerender(<Harness ds={ds} active="nq" />);
    expect(screen.getByTestId('open').textContent).toBe('null'); // neutral until nq's first frame
    expect(screen.getByTestId('name').textContent).toBe('null');
    expect(screen.getByTestId('ts').textContent).toBe('null');

    // The new product's own frame opens it (no re-serve of gc's frame).
    act(() => ds.emit('nq', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'ASIA' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('ASIA');
  });

  // ── #112: the scheduled-break phase ────────────────────────────────────────

  it('a break frame is NEUTRAL, not closed, and carries the resume time', () => {
    // The whole point of #112: the 16:15–16:30 ET halt must not read as a broken page.
    // `open: null` is what every existing consumer already renders neutrally.
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', {
        eventType: 'KILLZONE_UPDATE',
        ts: nowS(),
        name: 'NEW_YORK',
        phase: 'break',
        resumesAt: '2026-07-19T20:30:00Z',
      }),
    );
    expect(screen.getByTestId('open').textContent).toBe('null');
    expect(screen.getByTestId('phase').textContent).toBe('break');
    expect(screen.getByTestId('resumesAt').textContent).toBe('2026-07-19T20:30:00Z');
    // The frame is FRESH — neutral here is the label, not staleness.
    expect(screen.getByTestId('stale').textContent).toBe('false');
    expect(screen.getByTestId('name').textContent).toBe('NEW_YORK');
  });

  it('a frame with NO phase field opens the market (pre-#112 backend)', () => {
    // A partial rollout must not turn every page neutral: the old loop published only
    // while the gate was open, so an absent `phase` is `open`, never `break`.
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('phase').textContent).toBe('open');
    expect(screen.getByTestId('resumesAt').textContent).toBe('null');
  });

  it('a break frame that goes stale becomes CLOSED — staleness outranks the label', () => {
    // A halt whose frames stopped arriving is a dead feed, not a break that never
    // ended. Without this the strip would sit on SCHEDULED BREAK indefinitely while
    // the backend was down — the exact false-reassurance the alarm exists to prevent.
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', {
        eventType: 'KILLZONE_UPDATE',
        ts: nowS(),
        name: 'NEW_YORK',
        phase: 'break',
        resumesAt: '2026-07-19T20:30:00Z',
      }),
    );
    expect(screen.getByTestId('phase').textContent).toBe('break');
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('phase').textContent).toBe('closed');
    // No resume time survives: a stale halt has no promise left to make.
    expect(screen.getByTestId('resumesAt').textContent).toBe('null');
  });

  it('an open frame after a break clears the break state', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', {
        eventType: 'KILLZONE_UPDATE',
        ts: nowS(),
        name: 'NEW_YORK',
        phase: 'break',
        resumesAt: '2026-07-19T20:30:00Z',
      }),
    );
    act(() =>
      ds.emit('gc', 'KILLZONE_UPDATE', {
        eventType: 'KILLZONE_UPDATE',
        ts: nowS(),
        name: 'NEW_YORK',
        phase: 'open',
        resumesAt: null,
      }),
    );
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('phase').textContent).toBe('open');
    expect(screen.getByTestId('resumesAt').textContent).toBe('null');
  });

  it('a switch under a stale tick clock (sleep/resume) grants a fresh window both instances agree on', () => {
    // Laptop sleep/resume: real time jumps past STALE_AFTER_S while the 30s interval that refreshes
    // `nowSec` has NOT fired (vi.setSystemTime moves the clock WITHOUT running pending timers), so
    // the persistent instance's tick clock is stale. Switching products in that window must NOT make
    // the remounting page flash MARKET CLOSED (open=false) while the persistent instance shows the
    // neutral idle dot (open=null): both must read null. Pre-fix the switch wrote the stale `nowSec`
    // into the shared epoch; the page seeded its own nowSec from real Date.now() → open=false.
    const ds = createFakeDataSource();
    const { rerender } = render(<DualHarness ds={ds} active="gc" />);

    // Advance REAL time 200s with NO interval tick → the persistent instance's nowSec stays stale.
    vi.setSystemTime(new Date('2026-07-19T13:03:20Z'));

    // Product switch under the stale clock: persistent re-renders (unkeyed), page remounts (keyed).
    rerender(<DualHarness ds={ds} active="nq" />);

    // The remounted page must NOT immediately report closed…
    expect(screen.getByTestId('page-open').textContent).not.toBe('false');
    // …and both instances agree on the fresh neutral grace window.
    expect(screen.getByTestId('page-open').textContent).toBe('null');
    expect(screen.getByTestId('persistent-open').textContent).toBe('null');

    // The persistent instance's next interval tick jumps its nowSec to real time. Without the
    // switch-effect re-sync of its waitStart, that tick alone would flip it to false (stale epoch
    // vs real clock) while the page stays neutral — the same divergence via a delayed path.
    act(() => vi.advanceTimersByTime(30_000));
    expect(screen.getByTestId('persistent-open').textContent).toBe('null');
    expect(screen.getByTestId('page-open').textContent).toBe('null');
  });
});
