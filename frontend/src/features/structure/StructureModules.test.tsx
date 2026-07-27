import { describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { KeyLevelsModule } from './modules/KeyLevelsModule';
import { VolumeProfileModule } from './modules/VolumeProfileModule';
import { SessionRangesModule } from './modules/SessionRangesModule';
import { buildKeyLevels } from './keyLevels';
import type { VpView } from './useStructureLive';
import type { VolumeProfileSnapshot } from './useStructureHistory';
import type { SessionRangeRow } from './sessionRanges';

function inRouter(ui: ReactElement) {
  return render(<MemoryRouter>{ui}</MemoryRouter>);
}

function vpSnapshot(o: Partial<VolumeProfileSnapshot> = {}): VolumeProfileSnapshot {
  return {
    bins: [],
    date: null,
    poc: null,
    vah: null,
    val: null,
    sessionHigh: null,
    sessionLow: null,
    status: 'done',
    ...o,
  };
}

describe('KeyLevelsModule', () => {
  const rows = buildKeyLevels(
    [
      { price_zone: 2650, role: 'support', event_type: 'NEW_LEVEL', avg_volume: 5000, persistence_pct: 0.8, distance_ticks: 5, zone_width_ticks: 3, timestamp: Math.floor(Date.now() / 1000) - 120 },
    ],
    [{ price: 2650 }], // BLK within ε
    [{ price: 2650, naked: true }], // NAKED within 1 tick
    0.1,
  );

  it('renders the pinned columns, the ROLE badge, BLK/NAKED ✓, AGE, and the external sort control', () => {
    const { container } = inRouter(
      <KeyLevelsModule rows={rows} status="done" nowMs={Date.now()} decimals={1} />,
    );
    const text = container.textContent ?? '';
    for (const col of ['PRICE', 'ROLE', 'EVENT', 'REST VOL', 'PERSIST', 'DIST', 'WIDTH', 'AGE', 'BLK', 'NAKED']) {
      expect(text).toContain(col);
    }
    expect(text).toContain('2650.0'); // price
    expect(text).toContain('80%'); // persistence 0.8 → 80%
    expect(text).toContain('2m'); // AGE from now − 120s
    expect(text).toContain('✓'); // BLK + NAKED marks
    // external sort control (Seg) lives OUTSIDE the noninteractive DataTable header
    expect(container.querySelector('.kl-sort .seg')).not.toBeNull();
    expect(container.querySelectorAll('.dtable thead button')).toHaveLength(0);
  });

  it('shows an empty state with no rows', () => {
    const { container } = inRouter(<KeyLevelsModule rows={[]} status="done" nowMs={Date.now()} decimals={1} />);
    expect(container.textContent).toContain('no key levels yet');
  });
});

describe('VolumeProfileModule', () => {
  const SNAP_DATE = Math.floor(Date.UTC(2026, 6, 20) / 1000); // an end-of-session date
  // a real profile needs ≥ MIN_PROFILE_BINS (5) positive-volume bins.
  const bins5 = [
    { price: 2648, volume: 50 }, { price: 2649, volume: 100 }, { price: 2650, volume: 200 },
    { price: 2651, volume: 150 }, { price: 2652, volume: 80 },
  ];
  const vp: VpView = {
    poc: 2650, pocVolume: 12000, pocDelta: 200, vah: 2655, val: 2645,
    valueAreaPct: 0.7, sessionHigh: 2660, sessionLow: 2640,
    hvns: [{ price: 2652, volume: 8000, delta: 500 }],
    priorDay: { date: '2026-07-13', poc: 2648, vah: 2653, val: 2643 },
  };

  it('renders the VA badge, live kv, and the histogram when a snapshot has a real profile', () => {
    const snapshot = vpSnapshot({ bins: bins5, date: SNAP_DATE });
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    const text = container.textContent ?? '';
    expect(text).toContain('VA 70%');
    expect(text).toContain('2650.0'); // POC
    expect(text).toContain('SNAPSHOT · 2026-07-20');
    expect(container.querySelector('canvas.micro')).not.toBeNull();
    // detail expand link present (only the profile module has one here)
    expect(container.querySelector('a[href="/gc/structure/profile"]')).not.toBeNull();
  });

  it('shows "no persisted profile yet" with no bins while the live kv still renders', () => {
    const snapshot = vpSnapshot();
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    expect(container.textContent).toContain('no persisted profile yet');
    expect(container.textContent).toContain('VA 70%'); // live kv/badge still there
  });

  it('kv and histogram markers fall back to the snapshot when no live profile', () => {
    const snapshot = vpSnapshot({
      bins: bins5,
      date: SNAP_DATE,
      poc: 2650, vah: 2655, val: 2645, sessionHigh: 2660, sessionLow: 2640,
    });
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={null} snapshot={snapshot} decimals={1} />);
    const kv = container.querySelector('.st-kv')?.textContent ?? '';
    expect(kv).toContain('POC2650.0');
    expect(kv).toContain('VAH2655.0');
    expect(kv).toContain('VAL2645.0');
    expect(kv).toContain('SESSION HI2660.0');
    expect(kv).toContain('SESSION LO2640.0');
    // PD-* stay live-only → "—" under a null live vp.
    expect(kv).toContain('PD POC—');
    // the histogram still renders (bins from the snapshot).
    expect(container.querySelector('canvas.micro')).not.toBeNull();
  });

  it('a live profile overrides the snapshot kv', () => {
    // Snapshot values deliberately distinct from the live vp so "live wins" is visible.
    const snapshot = vpSnapshot({
      bins: bins5,
      date: SNAP_DATE,
      poc: 9999, vah: 9998, val: 9997, sessionHigh: 9996, sessionLow: 9995,
    });
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    const kv = container.querySelector('.st-kv')?.textContent ?? '';
    expect(kv).toContain('POC2650.0'); // live vp.poc, not the 9999 snapshot
    expect(kv).toContain('VAH2655.0');
    expect(kv).toContain('SESSION HI2660.0');
    expect(kv).not.toContain('9999.0');
    expect(kv).not.toContain('9996.0');
  });

  it('a degenerate snapshot (too few usable bins) → "profile unavailable", NOT a misleading histogram', () => {
    const snapshot = vpSnapshot({
      bins: [{ price: 2650, volume: 100 }, { price: 2651, volume: 200 }], // 2 bins < MIN_PROFILE_BINS
      date: SNAP_DATE,
    });
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    const text = container.textContent ?? '';
    expect(text).toContain('profile unavailable');
    expect(text).toContain('malformed');
    expect(container.querySelector('canvas.micro')).toBeNull(); // no 2-block histogram
    expect(text).toContain('VA 70%'); // live kv/badge still render below
  });

  it('zero-volume bins do NOT count toward the profile threshold (usable bins only)', () => {
    // 4 positive + 50 zero-volume buckets → 4 usable < 5 → still unavailable, and the
    // ghost rows never reach the histogram (fix: Histogram gets usableBins).
    const zeros = Array.from({ length: 50 }, (_, i) => ({ price: 2700 + i, volume: 0 }));
    const snapshot = vpSnapshot({
      bins: [
        { price: 2648, volume: 10 }, { price: 2649, volume: 20 },
        { price: 2650, volume: 30 }, { price: 2651, volume: 40 }, ...zeros,
      ],
      date: SNAP_DATE,
    });
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    expect(container.textContent).toContain('profile unavailable'); // 4 usable < 5
    expect(container.querySelector('canvas.micro')).toBeNull();
  });
});

describe('SessionRangesModule', () => {
  const THREE: SessionRangeRow[] = [
    { name: 'SYDNEY', high: 110, low: 90, range: 20, delta: 1200, status: 'CLOSED' },
    { name: 'ASIA', high: 120, low: 100, range: 20, delta: -840, status: 'LIVE' },
    { name: 'LONDON', high: null, low: null, range: null, delta: null, status: 'UPCOMING' },
  ];

  it('renders SESSION/HIGH/LOW/RANGE/STATUS with LIVE/CLOSED/UPCOMING and "—" for partial', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={THREE} fallbackDate={null} decimals={1} />,
    );
    const text = container.textContent ?? '';
    for (const col of ['SESSION', 'HIGH', 'LOW', 'RANGE', 'STATUS']) expect(text).toContain(col);
    expect(text).toContain('LIVE');
    expect(text).toContain('CLOSED');
    expect(text).toContain('UPCOMING');
    expect(text).toContain('110.0');
    expect(text).toContain('—'); // UPCOMING extremes
    expect(container.querySelector('.ss-dot')).not.toBeNull(); // LIVE accent dot
    // A card again (operator 2026-07-27) — header + its OWN collapse toggle, which is
    // what nesting cost it. Still no expand link: it has no detail route.
    expect(container.querySelector('#m-ranges header')).not.toBeNull();
    expect(container.querySelector('#m-ranges header button[aria-expanded]')).not.toBeNull();
    expect(container.querySelector('a[title="Expand to detail view"]')).toBeNull();
  });

  // Part 3 of the 2026-07-24 spec, ruled to mean the signed VOLUME delta — so it is
  // formatted and coloured like every other delta surface, not like the price columns
  // it sits beside.
  it('renders DELTA as a signed, sign-coloured volume figure', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={THREE} fallbackDate={null} decimals={1} />,
    );
    const text = container.textContent ?? '';
    expect(text).toContain('DELTA');
    expect(text).toContain('+1.2k'); // SYDNEY 1200 — compact, signed
    expect(text).toContain('−840'); // ASIA — U+2212 minus, per fmtDeltaCompact
    expect(container.querySelector('.up')).not.toBeNull();
    expect(container.querySelector('.dn')).not.toBeNull();
    // LONDON's volume is unknown, and an unknown delta must not read as balanced.
    expect(text).not.toContain('+0');
  });

  // Part 4 of the 2026-07-24 spec: RANGE is a span, and sat unlabelled among
  // price-formatted columns.
  it('states the RANGE unit so it does not read as another price', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={THREE} fallbackDate={null} decimals={1} />,
    );
    expect(container.textContent).toContain('20.0 pts');
  });

  it('names the trade date when the rows are NOT the current trading day', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={[THREE[0]]} fallbackDate="2026-07-24" decimals={1} />,
    );
    // A weekend reader must not be able to mistake Friday's ranges for today's. As a
    // card the date is a header badge, not text spliced into the body's heading.
    expect(container.querySelector('#m-ranges header .badge')?.textContent).toContain('2026-07-24');
  });

  // Operator ruling 2026-07-27, reversing 9cc2f32: it holds a grid slot again, which is
  // what gives it the `#m-ranges` anchor the strip's RANGE chip scrolls to.
  it('renders as its own #m-ranges card', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={THREE} fallbackDate={null} decimals={1} />,
    );
    const card = container.querySelector('#m-ranges');
    expect(card).not.toBeNull();
    expect(card?.classList.contains('mod')).toBe(true);
    expect(card?.textContent).toContain('SESSION RANGES');
  });

  it('is NOT nested in the Volume Profile card', () => {
    // The regression this reverses. VolumeProfileModule no longer takes sessions at
    // all, so re-nesting cannot be done by passing a prop — it would take an import,
    // and this catches that.
    const snapshot = vpSnapshot({
      bins: [
        { price: 2648, volume: 50 }, { price: 2649, volume: 100 }, { price: 2650, volume: 200 },
        { price: 2651, volume: 150 }, { price: 2652, volume: 80 },
      ],
      date: Math.floor(Date.UTC(2026, 6, 20) / 1000),
    });
    const { container } = inRouter(
      <VolumeProfileModule product="gc" vp={null} snapshot={snapshot} decimals={1} />,
    );
    const card = container.querySelector('#m-profile');
    expect(card).not.toBeNull();
    expect(card?.textContent).not.toContain('SESSION RANGES');
    expect(card?.querySelector('#m-ranges')).toBeNull();
  });

  it('shows an empty state, not a headerless blank, with no sessions', () => {
    const { container } = inRouter(
      <SessionRangesModule sessions={[]} fallbackDate={null} decimals={1} />,
    );
    expect(container.textContent).toContain('waiting for session data');
    expect(container.querySelector('#m-ranges header')).not.toBeNull();
  });
});
