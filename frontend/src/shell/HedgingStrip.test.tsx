import { describe, expect, it } from 'vitest';
import { act, screen } from '@testing-library/react';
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
