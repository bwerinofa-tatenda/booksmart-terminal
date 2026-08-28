import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { HedgingStrip } from './HedgingStrip';

function bucket(score: number, direction: string) {
  return {
    net_gex: 1,
    gross_gex: 1,
    call_wall: { strike: 2670, gex: 1 },
    put_wall: { strike: 2630, gex: -1 },
    zero_gamma: 2655,
    pc_ratio: 1,
    ladder: [],
    hedging: { score, direction, regime: 'MEAN_REV', regime_intensity: 0.34, components: {} },
  };
}

function ladder(buckets: Record<string, unknown>) {
  return { eventType: 'OPTIONS_LADDER', ts: Math.floor(Date.now() / 1000), buckets };
}

describe('HedgingStrip (§5 P3)', () => {
  const product = { active: 'gc' as const, facts: { gc: MOCK_PRODUCT_FACTS.gc } };

  it('renders the score, verbatim direction badge, walls, and zero-γ from the selected bucket', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: bucket(0.42, 'BULLISH') })));

    expect(screen.getByText('+0.42')).toBeInTheDocument();
    const badge = screen.getByText('BULLISH');
    expect(badge.className).toContain('bull');
    // walls / zero-γ formatted to GC's 1 decimal
    expect(screen.getByText('2670.0 / 2630.0')).toBeInTheDocument();
    expect(screen.getByText('2655.0')).toBeInTheDocument();
  });

  /** The ZERO-Γ value, read off its own cell rather than by counting em dashes. */
  const zgCell = () => screen.getByText('ZERO-Γ').parentElement?.querySelector('b')?.textContent;

  it('renders NO FLIP when the profile ran and the book never changed sign', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    const one = { ...bucket(0.42, 'BULLISH'), zero_gamma: null, zero_gamma_status: 'one_sided' };
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: one })));

    // GC has read like this since 2026-08-24 and it is a fact about the book,
    // so it must not render as the em dash an unknown earns.
    expect(zgCell()).toBe('NO FLIP');
  });

  it('keeps the em dash when the view never ran the profile', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    const ungated = { ...bucket(0.42, 'BULLISH'), zero_gamma: null, zero_gamma_status: 'not_computed' };
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: ungated })));

    expect(zgCell()).toBe('—');
    expect(screen.queryByText('NO FLIP')).toBeNull();
  });

  it('keeps the em dash when the status is absent altogether', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: { ...bucket(0.42, 'BULLISH'), zero_gamma: null } })));

    expect(zgCell()).toBe('—');
  });

  it('signs a bearish score with U+2212 and tags the badge bear', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: bucket(-0.42, 'STRONG_BEARISH') })));

    expect(screen.getByText('−0.42')).toBeInTheDocument();
    expect(screen.getByText('STRONG_BEARISH').className).toContain('bear');
  });

  it('renders — for a missing selected bucket (asof age still shows)', () => {
    const ds = createFakeDataSource();
    renderShell(<HedgingStrip />, { ds, product });
    // default DTE is ALL; emit a ladder WITHOUT the `all` bucket
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ weekly: bucket(0.2, 'BULLISH') })));

    expect(screen.queryByText('BULLISH')).toBeNull();
    // several fields collapse to — (score, direction, regime, walls, zero-γ)
    expect(screen.getAllByText('—').length).toBeGreaterThanOrEqual(3);
    // asof still renders an age (ts present) — not —
    expect(screen.getByText('ASOF')).toBeInTheDocument();
  });
});

describe('HedgingStrip — closed-market ALL-DTE header seed (round-3 FIX 3)', () => {
  const product = { active: 'gc' as const, facts: { gc: MOCK_PRODUCT_FACTS.gc } };
  const MINUS = '−';
  const nowS = () => Math.floor(Date.now() / 1000);

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  /** Drain the seed's promise chain (request → firstRow → Promise.all → setSeed). */
  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
    });

  function hedgingReply(ts: number, over: Record<string, unknown> = {}) {
    return {
      rows: [{ timestamp: ts, score: -0.3, direction: 'BEARISH', regime: 'TREND', regime_intensity: 0.5, ...over }],
    };
  }
  function snapReply(ts: number, over: Record<string, unknown> = {}) {
    return { rows: [{ ts, call_wall_strike: 2680, put_wall_strike: 2620, zero_gamma: 2650, ...over }] };
  }

  it('seeds ALL-DTE cells from persisted hedging and snapshot rows when no ladder frame', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('hedging', hedgingReply(nowS() - 300));
    ds.setHistoryReply('options_snapshots', snapReply(nowS() - 300));
    renderShell(<HedgingStrip />, { ds, product });
    await flush();

    expect(screen.getByText(`${MINUS}0.30`)).toBeInTheDocument(); // score from hedging seed
    expect(screen.getByText('BEARISH').className).toContain('bear'); // direction badge
    expect(screen.getByText('TREND')).toBeInTheDocument(); // regime
    expect(screen.getByText('0.50')).toBeInTheDocument(); // Γ (regime_intensity)
    expect(screen.getByText('2680.0 / 2620.0')).toBeInTheDocument(); // walls from snapshot seed
    expect(screen.getByText('2650.0')).toBeInTheDocument(); // zero-γ from snapshot seed
  });

  it('live or cached ladder frame suppresses the history fetch', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('hedging', hedgingReply(nowS() - 300));
    ds.setHistoryReply('options_snapshots', snapReply(nowS() - 300));
    // A cached frame present at subscribe (worker replay is synchronous).
    ds.prime('gc', 'OPTIONS_LADDER', ladder({ all: bucket(0.42, 'BULLISH') }));
    renderShell(<HedgingStrip />, { ds, product });
    await flush();

    // Live/cached frame wins → no seed get_history request was ever dispatched.
    expect(ds.requests.filter((r) => r.action === 'get_history')).toHaveLength(0);
    expect(screen.getByText('+0.42')).toBeInTheDocument(); // the live bucket, not the seed
    expect(screen.queryByText(`${MINUS}0.30`)).toBeNull();
  });

  it('late history reply after a live frame is discarded', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('hedging', hedgingReply(nowS() - 300));
    ds.setHistoryReply('options_snapshots', snapReply(nowS() - 300));
    renderShell(<HedgingStrip />, { ds, product });
    // A live frame arrives BEFORE the (already-dispatched) history reply lands.
    act(() => ds.emit('gc', 'OPTIONS_LADDER', ladder({ all: bucket(0.42, 'BULLISH') })));
    await flush();

    // The live frame stands; the seed reply is discarded (never overwrites).
    expect(screen.getByText('+0.42')).toBeInTheDocument();
    expect(screen.queryByText(`${MINUS}0.30`)).toBeNull();
  });

  it('ASOF uses the older contributing timestamp', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('hedging', hedgingReply(nowS() - 300)); // 5 min ago
    ds.setHistoryReply('options_snapshots', snapReply(nowS() - 600)); // 10 min ago (older)
    renderShell(<HedgingStrip />, { ds, product });
    await flush();

    // ASOF age from the OLDER (10 min) contributing row, not the 5-min hedging row.
    expect(screen.getByText('10m')).toBeInTheDocument();
    expect(screen.queryByText('5m')).toBeNull();
  });

  it('non-ALL DTE selections stay dashed under seed', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('hedging', hedgingReply(nowS() - 300));
    ds.setHistoryReply('options_snapshots', snapReply(nowS() - 300));
    renderShell(<HedgingStrip />, { ds, product });
    await flush();
    expect(screen.getByText(`${MINUS}0.30`)).toBeInTheDocument(); // seeded under ALL

    // Switch to 0DTE: the seed backs ONLY ALL-DTE → cells collapse to dashes.
    fireEvent.change(screen.getByLabelText('DTE scope'), { target: { value: '0dte' } });
    expect(screen.queryByText(`${MINUS}0.30`)).toBeNull();
    expect(screen.queryByText('BEARISH')).toBeNull();
    expect(screen.queryByText('2680.0 / 2620.0')).toBeNull();
    expect(screen.getAllByText('—').length).toBeGreaterThanOrEqual(3);
  });
});
