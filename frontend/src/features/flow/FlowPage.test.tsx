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
    axis_r: null,
    delta_state: null,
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
        timeframes: {
          '30m': deltaRow({
            delta: 1500,
            delta_rate: 41,
            returns_points: 4,
            // Off the wire and through the guard, which is the whole path the
            // chip and the header badge now depend on. The badge no longer
            // compares the delta itself, so `delta_state` has to be on the
            // frame for it to read anything but WARMING UP.
            axis_r: { verdict: 'REWARDED', side: 'BUY', below_floor: false },
            delta_state: 'BUYERS_PAYING',
          }),
        },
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

describe('FlowPage — market-closed last info (pre-close frames + AS OF)', () => {
  it('renders every panel from the pre-close frames and stamps AS OF (never blanks)', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<FlowPage />, { ds, product: { active: 'gc', section: 'flow' } });
    const tsClose = Math.floor(Date.UTC(2026, 6, 17, 20, 59, 59) / 1000); // Fri 20:59:59Z (last frame)
    const tsSvi = Math.floor(Date.UTC(2026, 6, 17, 20, 46, 0) / 1000); // an OLDER frame — must not win AS OF

    act(() => {
      // COB with a populated book (bids+asks) — never "book empty" once the frame lands.
      ds.emit('gc', 'COB_SNAPSHOT', {
        eventType: 'COB_SNAPSHOT',
        ts: tsClose,
        instrument: 'GCQ6',
        mid: 4022.85,
        bins: [
          { price: 4022.75, bid: 120, ask: 80 },
          { price: 4022.95, bid: 60, ask: 140 },
        ],
        blocks: [],
        balance: { bid_pct: 0.51, near_bid_pct: 0.49 },
        regime: { state: 'RANGE', confidence: 0.71 },
      });
      ds.emit('gc', 'DELTA', {
        eventType: 'DELTA',
        instrument: 'GCQ6',
        timestamp: tsClose - 1,
        timeframes: {
          '30m': deltaRow({
            delta: 450,
            delta_rate: 12,
            returns_points: 3.2,
            window_fill_pct: 0.99,
            delta_state: 'BUYERS_PAYING',
          }),
        },
        session_cvd: 0,
        killzone_cvd: 200,
        full_session_cvd: 1234,
      });
      ds.emit('gc', 'SVI', {
        eventType: 'SVI',
        instrument: 'GCQ6',
        timestamp: tsSvi,
        flow_regime: 'NEUTRAL',
        signed_pressure_short: 0.12,
        window_fill_pct: 0.99,
        bucket_volume: 300,
      });
      ds.emit('gc', 'REGIME_UPDATE', {
        eventType: 'REGIME_UPDATE',
        ts: tsClose - 4,
        instrument: 'GCQ6',
        // Producer warmup: price/vol NULL, returns_points populated — the monitor shows
        // `·` for the null axes (never 0/BALANCED) but the frame is still delivered.
        timeframes: { '5m': { price_regime: null, vol_regime: null, returns_points: 2.5, range_points: 4 } },
      });
      ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: tsClose, name: 'NEW_YORK' });
    });

    // ORDER BOOK — populated (never "book empty"); near-BBO balance row present.
    expect(container.textContent).not.toContain('book empty');
    expect(container.textContent).toContain('BID 51%');
    expect(container.textContent).toContain('NEAR-BBO BALANCE');
    // CUMULATIVE DELTA — values + the RET PTS column render (not WARMING UP).
    expect(container.textContent).toContain('BUYERS PAYING');
    expect(container.textContent).toContain('3.2'); // returns_points → RET PTS cell
    // SVI · FLOW REGIME + killzone chip.
    expect(container.textContent).toContain('NEUTRAL');
    expect(container.textContent).toContain('NEW_YORK');
    // AS OF stamped from the NEWEST frame ts (the 20:59Z close), not the older SVI 20:46Z.
    expect(container.textContent).toContain('AS OF FRI 20:59 UTC');
  });
});
