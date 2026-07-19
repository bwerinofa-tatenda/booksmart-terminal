import { describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type { LadderBucket, LadderBuckets, LadderHedging } from '../../types/events';
import { ComponentGauges } from './ComponentGauges';
import { GexLadderModule } from './modules/GexLadderModule';
import { ZeroDteModule } from './modules/ZeroDteModule';
import { HealthModule } from './modules/HealthModule';
import { UoaFeed } from './UoaFeed';
import type { LadderSnapshot } from './useOptionsLive';
import type { OptionsSource } from './useOptionsHistory';
import type { UoaRow } from './optionsLogic';

function inRouter(ui: ReactElement) {
  return render(<MemoryRouter>{ui}</MemoryRouter>);
}

function source(o: Partial<OptionsSource> = {}): OptionsSource {
  return {
    spotSource: null,
    provider: null,
    spot: null,
    netGex: null,
    zeroGamma: null,
    pcRatio: null,
    ts: null,
    status: 'done',
    ...o,
  };
}

function hedging(components: Record<string, unknown>, o: Partial<LadderHedging> = {}): LadderHedging {
  return { score: 0.3, direction: 'BULLISH', regime: 'PINNED', regime_intensity: 0.5, components, ...o };
}
function bucket(o: Partial<LadderBucket> = {}): LadderBucket {
  return {
    net_gex: 120_000,
    gross_gex: 500_000,
    call_wall: { strike: 2670, gex: 40_000 },
    put_wall: { strike: 2630, gex: -40_000 },
    zero_gamma: 2650,
    pc_ratio: 1.2,
    ladder: [{ strike: 2660, gex: 30_000 }, { strike: 2640, gex: -20_000 }],
    hedging: hedging({ wall_gravity: 0.4, oi_shift_score: -0.3 }),
    ...o,
  };
}
function snap(buckets: LadderBuckets | null, o: Partial<LadderSnapshot> = {}): LadderSnapshot {
  return { buckets, ts: 1_780_000_000, spot: 2650, oiCoverage: 0.82, gexBasis: 'oi', basis: null, ...o };
}

describe('ComponentGauges (dynamic — NEVER hardcoded)', () => {
  it('one gauge per numeric key incl. the revived oi_shift_score; non-numeric → kv row', () => {
    const { container } = inRouter(
      <ComponentGauges
        hedging={hedging({ wall_gravity: 0.4, zero_gamma: -0.2, pc_trend: 0.1, oi_shift_score: 0.6, note: 'x' })}
      />,
    );
    // 4 numeric components → 4 gauges (the count is data-driven, not a fixed trio)
    expect(container.querySelectorAll('.gauge')).toHaveLength(4);
    expect(container.textContent).toContain('OI SHIFT'); // revived component present
    expect(container.textContent).toContain('WALL GRAVITY');
    // non-numeric component → kv text row, never a crashing gauge
    expect(container.textContent).toContain('NOTE');
    expect(container.textContent).toContain('x');
    // header carries direction + regime + Γ
    expect(container.textContent).toContain('BULLISH');
    expect(container.textContent).toContain('PINNED');
    expect(container.textContent).toContain('Γ 0.50');
  });

  it('null hedging → the "—" null-state (never fabricated)', () => {
    const { container } = inRouter(<ComponentGauges hedging={null} />);
    expect(container.querySelector('.op-nodata')?.textContent).toBe('—');
    expect(container.querySelectorAll('.gauge')).toHaveLength(0);
  });
});

describe('GexLadderModule (LIVE-only per DTE tab)', () => {
  it('renders the kv from the selected bucket + top-level OI COV/BASIS', () => {
    const { container } = inRouter(<GexLadderModule ladder={snap({ all: bucket() })} decimals={1} />);
    const kv = container.querySelector('.op-kv')?.textContent ?? '';
    expect(kv).toContain('NET GEX');
    expect(kv).toContain('+120.0k'); // fmtDeltaCompact(net_gex)
    expect(kv).toContain('82%'); // OI COV from top-level oi_coverage
    expect(kv).toContain('oi'); // GEX BASIS
    expect(kv).toContain('—'); // BASIS null (serializer emits null) → degradation "—"
  });

  it('MISSING selected bucket → every dependent element "—" (absent-key rule)', () => {
    // default tab is ALL; a snapshot without `all` (only 0dte) exercises the absent path
    const { container } = inRouter(<GexLadderModule ladder={snap({ '0dte': bucket() })} decimals={1} />);
    expect(container.querySelector('.op-nodata')).not.toBeNull(); // ladder area "—"
    const kv = container.querySelector('.op-kv')?.textContent ?? '';
    // NET GEX / GROSS / P/C are "—" (bucket absent), OI COV/GEX BASIS still from top-level
    expect(kv).toContain('NET GEX—');
  });
});

describe('ZeroDteModule', () => {
  it('renders the volume-preferred warn chip when gex_basis is volume_fallback', () => {
    const { container } = inRouter(
      <ZeroDteModule ladder={snap({ '0dte': bucket() }, { gexBasis: 'volume_fallback' })} decimals={1} />,
    );
    expect(container.textContent).toContain('GEX weighted by VOLUME (low OI coverage)');
  });

  it('absent 0dte bucket → EmptyState "no 0DTE chain today"', () => {
    const { container } = inRouter(<ZeroDteModule ladder={snap({ all: bucket() })} decimals={1} />);
    expect(container.textContent).toContain('no 0DTE chain today');
  });
});

describe('HealthModule', () => {
  it('renders SNAP AGE / FEED / SPOT / SOURCE / PROVIDER; degrades to "—"', () => {
    const { container } = inRouter(
      <HealthModule
        ladder={snap({ all: bucket() }, { ts: 1_780_000_000, spot: 2650 })}
        optionsStatus={{ connected: true, message: 'nominal' }}
        source={source({ spotSource: 'future', provider: 'rithmic' })}
        nowMs={(1_780_000_000 + 30) * 1000}
        decimals={1}
      />,
    );
    const text = container.querySelector('.op-health-kv')?.textContent ?? '';
    expect(text).toContain('30s'); // SNAP AGE
    expect(text).toContain('CONNECTED');
    expect(text).toContain('2650.0'); // SPOT at decimals=1
    expect(text).toContain('future');
    expect(text).toContain('rithmic');
  });

  it('null feed/source → "—" and a warn class on a disconnected feed', () => {
    const { container } = inRouter(
      <HealthModule
        ladder={snap(null, { ts: null, spot: null })}
        optionsStatus={{ connected: false, message: null }}
        source={source()}
        nowMs={Date.now()}
        decimals={1}
      />,
    );
    expect(container.textContent).toContain('DISCONNECTED');
    expect(container.querySelector('.op-health-kv .warn')).not.toBeNull();
  });

  it('SNAP AGE and SPOT fall back to the persisted snapshot when no live ladder', () => {
    const { container } = inRouter(
      <HealthModule
        ladder={snap(null, { ts: null, spot: null })}
        optionsStatus={{ connected: false, message: null }}
        source={source({ spot: 2648, ts: 1_780_000_000, spotSource: 'future', provider: 'rithmic' })}
        nowMs={(1_780_000_000 + 45) * 1000}
        decimals={1}
      />,
    );
    const text = container.querySelector('.op-health-kv')?.textContent ?? '';
    expect(text).toContain('45s'); // SNAP AGE from the seed ts
    expect(text).toContain('2648.0'); // SPOT from the seed
    expect(text).toContain('future'); // SOURCE/PROVIDER unchanged
    expect(text).toContain('rithmic');
  });

  it('a live ladder overrides the snapshot seed for SNAP AGE and SPOT', () => {
    const { container } = inRouter(
      <HealthModule
        ladder={snap({ all: bucket() }, { ts: 1_780_000_000, spot: 2650 })}
        optionsStatus={{ connected: true, message: null }}
        source={source({ spot: 2648, ts: 1_780_000_000 - 3600 })}
        nowMs={(1_780_000_000 + 30) * 1000}
        decimals={1}
      />,
    );
    const text = container.querySelector('.op-health-kv')?.textContent ?? '';
    expect(text).toContain('30s'); // live ladder ts, not the 1h-old seed
    expect(text).toContain('2650.0'); // live SPOT, not the 2648 seed
    expect(text).not.toContain('2648.0');
  });
});

describe('UoaFeed', () => {
  const rows: UoaRow[] = [
    { id: 'a', ts: 1_780_000_000, severity: 'CRITICAL', strikeDisplay: '2650', optionType: 'CALL', dte: 0, signalType: 'SPIKE', volume: 4000, openInterest: 12_000, volumeOiRatio: 2.4, premium: 1_200_000, bias: 'BULLISH', moneyness: 'ATM' },
    { id: 'b', ts: 1_780_000_100, severity: 'LOW', strikeDisplay: '2600', optionType: 'PUT', dte: 9, signalType: 'BLOCK', volume: 800, openInterest: 5000, volumeOiRatio: 0.6, premium: 90_000, bias: 'BEARISH', moneyness: 'OTM' },
  ];

  it('renders rows with the pinned fields + a filter chip per observed value', () => {
    const { container } = inRouter(<UoaFeed rows={rows} emptyTitle="none" />);
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(2);
    const text = container.textContent ?? '';
    expect(text).toContain('CRITICAL');
    expect(text).toContain('2650 CALL 0d');
    expect(text).toContain('SPIKE');
    expect(text).toContain('$1.2M'); // premium compact
    expect(text).toContain('BULLISH');
  });

  it('a severity chip filters the feed', () => {
    const { container } = inRouter(<UoaFeed rows={rows} emptyTitle="none" />);
    // click the SEV filter chip (a button), NOT the row's severity Badge (a span)
    const chip = [...container.querySelectorAll('.uoa-filters .chip')].find(
      (c) => c.textContent === 'CRITICAL',
    );
    expect(chip).toBeDefined();
    fireEvent.click(chip as Element);
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(1);
    expect(container.textContent).toContain('2650 CALL 0d');
  });
});
