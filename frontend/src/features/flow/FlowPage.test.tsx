import { describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { FlowPage } from './FlowPage';

function deltaRow(o: Record<string, unknown>) {
  return {
    delta: 0,
    buy_volume: 0,
    sell_volume: 0,
    imbalance: 0,
    delta_rate: 0,
    trade_count: 0,
    returns_points: null,
    returns_pct: null,
    window_fill_pct: 1,
    window_seconds: 300,
    ...o,
  };
}

describe('FlowPage — live strip + modules via useFlowLive', () => {
  it('drives the Δ / REGIME / BOOK chips and modules from live events', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<FlowPage />, { ds, product: { active: 'gc', section: 'flow' } });

    act(() =>
      ds.emit('gc', 'DELTA', {
        eventType: 'DELTA',
        instrument: 'GCQ6',
        timestamp: 1,
        timeframes: { '30m': deltaRow({ delta: 1500, delta_rate: 41, returns_points: 4 }) },
        session_cvd: 0,
        killzone_cvd: 840,
        full_session_cvd: 3200,
      }),
    );
    expect(container.textContent).toContain('+1.5k'); // strip Δ chip (compact)
    expect(container.textContent).toContain('✓R'); // strip axis-R short verdict
    expect(container.textContent).toContain('BUYERS PAYING'); // delta module header
    expect(container.textContent).toContain('+3.2k'); // session-CVD badge (full_session_cvd)

    act(() =>
      ds.emit('gc', 'REGIME_UPDATE', {
        eventType: 'REGIME_UPDATE',
        ts: 1,
        instrument: 'GCQ6',
        timeframes: {
          '5m': { price_regime: 'DRIFT_UP', vol_regime: 'ELEVATED', returns_points: 1, range_points: 2 },
        },
      }),
    );
    expect(container.textContent).toContain('DRIFT_UP');

    act(() =>
      ds.emit('gc', 'COB_SNAPSHOT', {
        eventType: 'COB_SNAPSHOT',
        ts: 1,
        instrument: 'GCQ6',
        mid: 2650,
        bins: [],
        blocks: [],
        balance: { bid_pct: 0.58, near_bid_pct: 0.55 },
        regime: { state: 'BALANCED', confidence: 0.71 },
      }),
    );
    expect(container.textContent).toContain('58/42 BALANCED'); // BOOK chip

    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: 1, name: 'NEW_YORK' }));
    expect(container.textContent).toContain('NEW_YORK');
  });
});
