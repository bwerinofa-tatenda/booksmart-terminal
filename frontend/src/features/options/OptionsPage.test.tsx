import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, within } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { OptionsPage } from './OptionsPage';

/** OPTIONS_LADDER wire frame (same shape parseLadderBuckets accepts in the strip). */
function ladderEvent(all: Record<string, unknown>) {
  return {
    eventType: 'OPTIONS_LADDER',
    ts: Math.floor(Date.now() / 1000),
    spot: 2651,
    buckets: { all },
    oi_coverage: 0.8,
    gex_basis: 'oi',
    basis: null,
  };
}
function liveAllBucket() {
  return {
    net_gex: 120_000,
    gross_gex: 500_000,
    call_wall: { strike: 2670, gex: 1 },
    put_wall: { strike: 2630, gex: -1 },
    zero_gamma: 2650,
    pc_ratio: 1.2,
    ladder: [],
    hedging: { score: 0.3, direction: 'BULLISH', regime: 'PINNED', regime_intensity: 0.5, components: {} },
  };
}

describe('OptionsPage summary strip — closed-market snapshot seed (round-3 FIX 4a)', () => {
  const product = { active: 'gc' as const, facts: { gc: MOCK_PRODUCT_FACTS.gc } };
  const nowS = () => Math.floor(Date.now() / 1000);

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
    });

  function snapshotReply(ts: number) {
    return {
      rows: [
        {
          ts,
          spot_price: 2648.5,
          total_gex_weighted: 250_000,
          zero_gamma: 2646,
          pc_ratio: 0.87,
          spot_source: 'future',
          provider: 'rithmic',
        },
      ],
    };
  }

  it('strip and health fall back to the persisted snapshot when no live ladder', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('+250.0k')).toBeInTheDocument(); // NET GEX = total_gex_weighted seed
    expect(strip.getByText('2646.0')).toBeInTheDocument(); // ZERO-Γ seed
    expect(strip.getByText('0.87')).toBeInTheDocument(); // P/C seed
    expect(strip.getByText('45s')).toBeInTheDocument(); // SNAP AGE from the seed ts, not "—"
  });

  // Two persisted snapshots, newest last, honouring `limit` the way the backend does: a
  // request for 1 returns the newest row alone, so the delta cannot be computed from it.
  function snapshotPairReply(prevTs: number, newestTs: number) {
    const rows = [
      { ts: prevTs, spot_price: 2647, total_gex_weighted: 120_000, zero_gamma: 2645, pc_ratio: 0.9, spot_source: 'future', provider: 'rithmic' },
      { ts: newestTs, spot_price: 2648.5, total_gex_weighted: 250_000, zero_gamma: 2646, pc_ratio: 0.87, spot_source: 'future', provider: 'rithmic' },
    ];
    return (p: Record<string, unknown> | undefined) => ({ rows: rows.slice(-Number(p?.limit ?? 1)) });
  }

  it('NET GEX carries the delta from the previous snapshot (B6)', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotPairReply(nowS() - 345, nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('Δ +130.0k')).toBeInTheDocument(); // 250_000 − 120_000
  });

  it('no delta renders until a second snapshot exists (B6)', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.queryByText(/^Δ/)).toBeNull();
  });

  it('a live ladder overrides the snapshot seed', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladderEvent(liveAllBucket())));

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('+120.0k')).toBeInTheDocument(); // live NET GEX in the strip
    expect(strip.getByText('1.20')).toBeInTheDocument(); // live P/C in the strip
    expect(strip.queryByText('+250.0k')).toBeNull(); // seed no longer shown
    expect(strip.queryByText('0.87')).toBeNull();
  });

  it('a one-sided live book reads NO FLIP, not the stale seed level', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();
    const oneSided = { ...liveAllBucket(), zero_gamma: null, zero_gamma_status: 'one_sided' };
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladderEvent(oneSided)));

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('NO FLIP')).toBeInTheDocument();
    expect(strip.queryByText('2646.0')).toBeNull(); // the seed level must not come back
  });

  it('a live bucket that never ran the profile keeps the em dash', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();
    const ungated = { ...liveAllBucket(), zero_gamma: null, zero_gamma_status: 'not_computed' };
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladderEvent(ungated)));

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.queryByText('NO FLIP')).toBeNull();
  });
});
