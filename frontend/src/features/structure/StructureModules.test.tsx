import { describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { KeyLevelsModule } from './modules/KeyLevelsModule';
import { VolumeProfileModule } from './modules/VolumeProfileModule';
import { LevelReactionsModule } from './modules/LevelReactionsModule';
import { SessionRangesModule } from './modules/SessionRangesModule';
import { buildKeyLevels } from './keyLevels';
import type { ReactionView, VpView } from './useStructureLive';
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

describe('LevelReactionsModule', () => {
  it('renders terminal outcome badges + a NAKED tag', () => {
    const reactions: ReactionView[] = [
      { levelPrice: 2650, kind: 'support', tier: 'A', state: 'S1_CONFIRMED', outcome: 'S1_CONFIRMED', naked: true, ts: 2 },
      { levelPrice: 2640, kind: 'resistance', tier: 'B', state: 'S2_CONFIRMED', outcome: 'S2_CONFIRMED', naked: false, ts: 1 },
      { levelPrice: 2630, kind: 'support', tier: 'C', state: 'APPROACH', outcome: null, naked: false, ts: 0 },
    ];
    const { container } = inRouter(<LevelReactionsModule product="gc" reactions={reactions} decimals={1} />);
    const text = container.textContent ?? '';
    expect(text).toContain('HELD'); // S1
    expect(text).toContain('BROKEN'); // S2
    expect(text).toContain('APPROACH'); // non-terminal
    expect(text).toContain('NAKED');
    expect(text).toContain('support A');
    expect(container.querySelector('a[href="/gc/structure/reactions"]')).not.toBeNull();
  });

  it('shows an empty state with no reactions', () => {
    const { container } = inRouter(<LevelReactionsModule product="gc" reactions={[]} decimals={1} />);
    expect(container.textContent).toContain('no reactions yet');
  });
});

describe('SessionRangesModule', () => {
  it('renders SESSION/HIGH/LOW/RANGE/STATUS with LIVE/CLOSED/UPCOMING and "—" for partial', () => {
    const sessions: SessionRangeRow[] = [
      { name: 'SYDNEY', high: 110, low: 90, range: 20, status: 'CLOSED' },
      { name: 'ASIA', high: 120, low: 100, range: 20, status: 'LIVE' },
      { name: 'LONDON', high: null, low: null, range: null, status: 'UPCOMING' },
    ];
    const { container } = inRouter(<SessionRangesModule sessions={sessions} decimals={1} />);
    const text = container.textContent ?? '';
    for (const col of ['SESSION', 'HIGH', 'LOW', 'RANGE', 'STATUS']) expect(text).toContain(col);
    expect(text).toContain('LIVE');
    expect(text).toContain('CLOSED');
    expect(text).toContain('UPCOMING');
    expect(text).toContain('110.0');
    expect(text).toContain('—'); // UPCOMING extremes
    expect(container.querySelector('.ss-dot')).not.toBeNull(); // LIVE accent dot
    // SessionRanges has NO detail route → no expand link
    expect(container.querySelector('a[title="Expand to detail view"]')).toBeNull();
  });
});
