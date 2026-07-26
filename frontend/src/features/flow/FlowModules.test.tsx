import { describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type { DeltaTimeframeRow, DeltaTimeframes, RegimeTimeframes } from '../../types/events';
import { DeltaModule } from './modules/DeltaModule';
import { RegimeModule } from './modules/RegimeModule';
import { CobModule } from './modules/CobModule';
import { SessionCvdModule } from './modules/SessionCvdModule';
import { SviModule } from './modules/SviModule';
import type { CobView, MarkerView, SviView } from './useFlowLive';

function inRouter(ui: ReactElement) {
  return render(<MemoryRouter>{ui}</MemoryRouter>);
}

function drow(o: Partial<DeltaTimeframeRow>): DeltaTimeframeRow {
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

describe('DeltaModule', () => {
  it('renders the header badge from the 30m row + a `·` for null returns', () => {
    const delta: DeltaTimeframes = {
      '5m': drow({ delta: 312, returns_points: null }), // null → "·", never 0
      '30m': drow({ delta: 1500, delta_rate: 41, returns_points: 4 }),
    };
    const { container } = inRouter(<DeltaModule product="gc" delta={delta} />);
    expect(container.textContent).toContain('BUYERS PAYING');
    expect(container.textContent).toContain('+1,500'); // fmtDelta FULL
    expect(container.textContent).toContain('✓ REWARDED'); // 30m rewarded
    expect(container.textContent).toContain('·'); // 5m null returns placeholder
    // all 7 rungs present
    for (const tf of ['5m', '10m', '15m', '30m', '1h', '4h', '8h']) {
      expect(container.textContent).toContain(tf);
    }
  });

  it('shows WARMING UP when the 30m window is under-filled', () => {
    const { container } = inRouter(
      <DeltaModule product="gc" delta={{ '30m': drow({ delta: 5000, window_fill_pct: 0.3 }) }} />,
    );
    expect(container.textContent).toContain('WARMING UP');
  });
});

describe('RegimeModule', () => {
  it('renders 9 rungs, `·` for nulls, and the shortest-non-null header', () => {
    const regime: RegimeTimeframes = {
      '5m': { price_regime: null, vol_regime: null, returns_points: null, range_points: null },
      '10m': { price_regime: 'DRIFT_UP', vol_regime: 'ELEVATED', returns_points: 1, range_points: 2 },
      '4h': { price_regime: 'TRENDING_DOWN', vol_regime: 'EXPANDED', returns_points: -3, range_points: 5 },
    };
    const { container } = inRouter(<RegimeModule regime={regime} />);
    // header summary = shortest non-null rung (10m, since 5m is null)
    expect(container.textContent).toContain('10m · DRIFT_UP · ELEVATED');
    expect(container.textContent).toContain('▲ DRIFT_UP');
    expect(container.textContent).toContain('◆ EXPANDED');
    expect(container.textContent).toContain('·'); // 5m placeholder
  });

  it('renders "no regime data · market closed" when no frame ever arrived', () => {
    // The operator read the closed-market Flow page as blank (2026-07-26). A ladder
    // of nine `·` is indistinguishable from a computed all-null answer.
    const { container } = inRouter(<RegimeModule regime={null} />);
    expect(container.textContent).toContain('no regime data · market closed');
    expect(container.querySelector('.rgtable')).toBeNull();
  });

  it('says "warming up" — NOT "market closed" — when a frame classifies no rung', () => {
    // Measured on the live GC ring: every rung `price_regime: null` with
    // `returns_points` populated, i.e. the engine has data but not yet enough
    // history to label a regime. Claiming the market is closed there would be false
    // during live trading.
    const regime: RegimeTimeframes = {
      '5m': { price_regime: null, vol_regime: null, returns_points: -0.4, range_points: null },
      '1h': { price_regime: null, vol_regime: null, returns_points: -2.1, range_points: null },
    };
    const { container } = inRouter(<RegimeModule regime={regime} />);
    expect(container.textContent).toContain('regime warming up');
    expect(container.textContent).not.toContain('market closed');
  });

  it('treats an UNRECOGNISED backend label as unfilled rather than a dotted ladder', () => {
    // `priceCell` folds an unknown label into `·`, so counting raw non-nulls would
    // render nine dots and no explanation — the exact state being fixed.
    const regime: RegimeTimeframes = {
      '5m': { price_regime: 'SOMETHING_NEW', vol_regime: null, returns_points: 1, range_points: null },
    };
    const { container } = inRouter(<RegimeModule regime={regime} />);
    expect(container.textContent).toContain('regime warming up');
  });

  it('still renders the table when only the VOL axis is classified', () => {
    // Vol is orthogonal to price — a rung with vol only is real data and must not
    // be swallowed by the empty state (`shortestNonNullRung` looks at price alone).
    const regime: RegimeTimeframes = {
      '15m': { price_regime: null, vol_regime: 'QUIET', returns_points: null, range_points: null },
    };
    const { container } = inRouter(<RegimeModule regime={regime} />);
    expect(container.querySelector('.rgtable')).not.toBeNull();
    expect(container.textContent).toContain('○ QUIET');
    expect(container.textContent).not.toContain('market closed');
  });
});

describe('CobModule', () => {
  it('renders the "book empty" state when a frame is present but balance is null', () => {
    const cob: CobView = { balance: null, regime: null, bidTotal: 0, askTotal: 0 };
    const { container } = inRouter(<CobModule cob={cob} markers={[]} decimals={1} />);
    expect(container.textContent).toContain('book empty');
  });

  it('renders "no book data · market closed" when there is no COB frame at all (FIX 7)', () => {
    const { container } = inRouter(<CobModule cob={null} markers={[]} decimals={1} />);
    expect(container.textContent).toContain('no book data · market closed');
  });

  it('renders depth labels, header confidence, near-BBO, and an AT KEY LEVEL marker', () => {
    const cob: CobView = {
      balance: { bid_pct: 0.58, near_bid_pct: 0.55 },
      regime: { state: 'BALANCED', confidence: 0.71 },
      bidTotal: 12400,
      askTotal: 9000,
    };
    const marker: MarkerView = {
      id: 'm1',
      eventType: 'STACKING',
      side: 'BUY',
      price: 4184,
      sizeBucket: 'LARGE',
      volumeDelta: 640,
      atKeyLevel: true,
      ts: Math.floor(Date.now() / 1000) - 5,
    };
    const { container } = inRouter(<CobModule cob={cob} markers={[marker]} decimals={1} />);
    expect(container.textContent).toContain('BALANCED 0.71');
    expect(container.textContent).toContain('BID 58% · 12.4k');
    expect(container.textContent).toContain('9.0k · 42% ASK');
    expect(container.textContent).toContain('55 / 45'); // near-BBO
    expect(container.textContent).toContain('AT KEY LEVEL');
    expect(container.textContent).toContain('+640');
  });
});

describe('SessionCvdModule', () => {
  it('uses full_session_cvd for the badge and killzone_cvd for the killzone stat', () => {
    const { container } = inRouter(
      <SessionCvdModule
        fullCvd={3200}
        killzoneCvd={840}
        killzone="NEW_YORK"
        cvdSeries={[1, 2, 3]}
        priorSessionCvd={null}
      />,
    );
    expect(container.textContent).toContain('+3.2k'); // header badge
    expect(container.textContent).toContain('KILLZONE · NEW_YORK');
    expect(container.textContent).toContain('+840');
    expect(container.textContent).toContain('PRIOR SESSION');
    expect(container.textContent).toContain('—'); // prior session until a rollover
  });
});

describe('SviModule', () => {
  it('renders the render-map badge, gauges, and a bucket-vol label without a 500 target', () => {
    const svi: SviView = {
      regime: 'TRENDING_LONG',
      pressShort: 0.31,
      pressLong: 0.24,
      pressEma: 0.27,
      runLength: 14,
      flipRate: 0.08,
      persistLag1: 0.62,
      divergence: false,
      bucketVolume: 412,
      windowFillPct: 0.82,
    };
    const { container } = inRouter(<SviModule product="gc" svi={svi} />);
    expect(container.textContent).toContain('TRENDING↑');
    expect(container.textContent).toContain('PRESSURE · SHORT');
    expect(container.textContent).toContain('+0.31');
    expect(container.textContent).toContain('BUCKET VOL');
    expect(container.textContent).toContain('412 · 82%');
    expect(container.textContent).not.toContain('/ 500');
    expect(container.textContent).toContain('NONE'); // divergence
  });
});
