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
  const vp: VpView = {
    poc: 2650, pocVolume: 12000, pocDelta: 200, vah: 2655, val: 2645,
    valueAreaPct: 0.7, sessionHigh: 2660, sessionLow: 2640,
    hvns: [{ price: 2652, volume: 8000, delta: 500 }],
    priorDay: { date: '2026-07-13', poc: 2648, vah: 2653, val: 2643 },
  };

  it('renders the VA badge, live kv, and the histogram when a snapshot has bins', () => {
    const snapshot: VolumeProfileSnapshot = {
      bins: [{ price: 2650, volume: 100 }, { price: 2651, volume: 200 }],
      date: Math.floor(Date.UTC(2026, 6, 14) / 1000),
      status: 'done',
    };
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    const text = container.textContent ?? '';
    expect(text).toContain('VA 70%');
    expect(text).toContain('2650.0'); // POC
    expect(text).toContain('SNAPSHOT · 2026-07-14');
    expect(container.querySelector('canvas.micro')).not.toBeNull();
    // detail expand link present (only the profile module has one here)
    expect(container.querySelector('a[href="/gc/structure/profile"]')).not.toBeNull();
  });

  it('shows "no persisted profile yet" with no bins while the live kv still renders', () => {
    const snapshot: VolumeProfileSnapshot = { bins: [], date: null, status: 'done' };
    const { container } = inRouter(<VolumeProfileModule product="gc" vp={vp} snapshot={snapshot} decimals={1} />);
    expect(container.textContent).toContain('no persisted profile yet');
    expect(container.textContent).toContain('VA 70%'); // live kv/badge still there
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
