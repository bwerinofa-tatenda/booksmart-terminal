import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactElement } from 'react';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type { LadderBucket, LadderBuckets, LadderHedging } from '../../types/events';
import { ComponentGauges } from './ComponentGauges';
import { GexLadderModule } from './modules/GexLadderModule';
import { ZeroDteModule } from './modules/ZeroDteModule';
import { HealthModule } from './modules/HealthModule';
import { UoaBiasSplit } from './UoaBiasSplit';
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
    netGexPrev: null,
    prevTs: null,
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
    zero_gamma_status: 'ok',
    pc_ratio: 1.2,
    ladder: [{ strike: 2660, gex: 30_000 }, { strike: 2640, gex: -20_000 }],
    hedging: hedging({ wall_gravity: 0.4, oi_shift_score: -0.3 }),
    unavailable_reason: null,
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
  it('an unweighable 0dte bucket shows the empty state, not a zeroed ladder', () => {
    const { container } = inRouter(
      <ZeroDteModule
        ladder={snap({
          '0dte': bucket({
            unavailable_reason: 'open_interest_structurally_stale_at_or_past_expiry',
          }),
        })}
        decimals={1}
      />,
    );
    expect(container.textContent).toContain('no 0DTE activity yet today');
    expect(container.textContent).not.toContain('P/C');
  });

  // Fri 29 May 2026 14:00Z — inside the trading day that opened 28 May 21:00Z.
  const NOW_MS = Date.UTC(2026, 4, 29, 14, 0, 0);
  const DAY_START_S = Date.UTC(2026, 4, 28, 21, 0, 0) / 1000;

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(NOW_MS);
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders the volume-preferred warn chip when gex_basis is volume_fallback', () => {
    const { container } = inRouter(
      <ZeroDteModule ladder={snap({ '0dte': bucket() }, { gexBasis: 'volume_fallback' })} decimals={1} />,
    );
    expect(container.textContent).toContain('GEX weighted by VOLUME (low OI coverage)');
  });

  it('absent 0dte bucket on a CURRENT ladder → "no 0DTE chain today", no date badge', () => {
    const { container } = inRouter(
      <ZeroDteModule ladder={snap({ all: bucket() }, { ts: DAY_START_S + 3600 })} decimals={1} />,
    );
    expect(container.textContent).toContain('no 0DTE chain today');
    expect(container.textContent).toContain('this cycle');
    expect(container.querySelector('#m-0dte header .badge')).toBeNull();
  });

  it('a PAST session ladder names its trade date and drops the "omitted" claim', () => {
    // 28 May 20:00Z — one hour BELOW the boundary, so its trading day is the one that
    // opened 27 May 21:00Z → trade date 2026-05-28.
    const { container } = inRouter(
      <ZeroDteModule ladder={snap({ all: bucket() }, { ts: DAY_START_S - 3600 })} decimals={1} />,
    );
    expect(container.querySelector('#m-0dte header .badge')?.textContent).toBe('2026-05-28');
    expect(container.textContent).toContain('no 0DTE chain in the 2026-05-28 session');
    // the old copy blamed the engine for omitting a bucket that simply expired
    expect(container.textContent).not.toContain('omitted');
  });

  it('no ladder at all → waiting copy, not a claim about any cycle', () => {
    const { container } = inRouter(<ZeroDteModule ladder={snap(null, { ts: null })} decimals={1} />);
    expect(container.textContent).toContain('no options ladder yet');
    expect(container.textContent).not.toContain('omitted');
    expect(container.querySelector('#m-0dte header .badge')).toBeNull();
  });

  it('a present 0dte bucket still gets the date badge when the ladder is a past session', () => {
    const { container } = inRouter(
      <ZeroDteModule ladder={snap({ '0dte': bucket() }, { ts: DAY_START_S - 3600 })} decimals={1} />,
    );
    expect(container.querySelector('#m-0dte header .badge')?.textContent).toBe('2026-05-28');
    expect(container.querySelector('.op-kv')?.textContent).toContain('1.20'); // body still renders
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
    { id: 'a', ts: 1_780_000_000, severity: 'CRITICAL', strikeDisplay: '2650', optionType: 'CALL', dte: 0, signalType: 'SPIKE', volume: 4000, sessionVolume: 4000, openInterest: 12_000, volumeOiRatio: 2.4, premium: 1_200_000, bias: 'BULLISH', moneyness: 'ATM' },
    { id: 'b', ts: 1_780_000_100, severity: 'LOW', strikeDisplay: '2600', optionType: 'PUT', dte: 9, signalType: 'BLOCK', volume: 800, sessionVolume: 800, openInterest: 5000, volumeOiRatio: 0.6, premium: 90_000, bias: 'BEARISH', moneyness: 'OTM' },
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

  it('a row divides the numbers it shows, and dashes the ratio with no OI (B8)', () => {
    const b8: UoaRow[] = [
      { id: 'c', ts: 1_780_000_200, severity: 'HIGH', strikeDisplay: '2700', optionType: 'CALL', dte: 4, signalType: 'BLOCK', volume: 13, sessionVolume: 281, openInterest: 1, volumeOiRatio: 281, premium: 50_000, bias: 'BULLISH', moneyness: 'OTM' },
      { id: 'd', ts: 1_780_000_300, severity: 'LOW', strikeDisplay: '2750', optionType: 'PUT', dte: 4, signalType: 'BLOCK', volume: 20, sessionVolume: 20, openInterest: 0, volumeOiRatio: null, premium: 40_000, bias: 'BEARISH', moneyness: 'OTM' },
    ];
    const { container } = inRouter(<UoaFeed rows={b8} emptyTitle="none" />);
    const text = container.textContent ?? '';
    expect(text).toContain('13 lot · 281/1 (281.0×)');
    expect(text).toContain('20 lot · 20/0 (—)');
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

describe('UoaFeed — row cap (dashboard module vs detail route)', () => {
  function many(n: number, severityOfLast = 'LOW'): UoaRow[] {
    return Array.from({ length: n }, (_, i) => ({
      id: `r${i}`,
      ts: 1_780_000_000 + i,
      severity: i === n - 1 ? severityOfLast : 'LOW',
      strikeDisplay: String(2600 + i),
      optionType: 'CALL',
      dte: 3,
      signalType: 'BLOCK',
      volume: 100,
      sessionVolume: 100,
      openInterest: 1000,
      volumeOiRatio: 0.1,
      premium: 10_000,
      bias: 'NEUTRAL',
      moneyness: 'OTM',
    }));
  }

  it('renders only `limit` rows and states what it dropped, with a link to the full view', () => {
    const { container } = inRouter(
      <UoaFeed rows={many(30)} emptyTitle="none" limit={25} moreTo="/gc/options/uoa" />,
    );
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(25);
    const more = container.querySelector('.uoa-more');
    expect(more?.textContent).toContain('showing 25 of 30');
    expect(more?.querySelector('a')?.getAttribute('href')).toBe('/gc/options/uoa');
    expect(container.querySelector('.uoa-rows-capped')).not.toBeNull(); // scrolls
  });

  it('NO limit → every row, no footer and no scroll block (the detail route contract)', () => {
    const { container } = inRouter(<UoaFeed rows={many(30)} emptyTitle="none" />);
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(30);
    expect(container.querySelector('.uoa-more')).toBeNull();
    expect(container.querySelector('.uoa-rows-capped')).toBeNull();
  });

  it('rows at or under the limit render whole, with no footer', () => {
    const { container } = inRouter(<UoaFeed rows={many(25)} emptyTitle="none" limit={25} />);
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(25);
    expect(container.querySelector('.uoa-more')).toBeNull();
  });

  it('the chips select from the WHOLE feed, not from the capped slice', () => {
    // the only CRITICAL row is the 30th — beyond a cap of 5. Capping before filtering
    // would make it unreachable and the chip would render an empty feed.
    const { container } = inRouter(
      <UoaFeed rows={many(30, 'CRITICAL')} emptyTitle="none" limit={5} moreTo="/gc/options/uoa" />,
    );
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(5);
    const chip = [...container.querySelectorAll('.uoa-filters .chip')].find(
      (c) => c.textContent === 'CRITICAL',
    );
    fireEvent.click(chip as Element);
    expect(container.querySelectorAll('.uoa-row')).toHaveLength(1);
    expect(container.textContent).toContain('2629 CALL 3d');
    expect(container.querySelector('.uoa-more')).toBeNull(); // 1 of 1 — nothing dropped
  });
});

describe('UoaBiasSplit — the last-100 bias analytic (operator item 9c)', () => {
  const feed = (bull: number, bear: number, neut: number): UoaRow[] =>
    [
      ...Array.from({ length: bull }, () => 'BULLISH'),
      ...Array.from({ length: bear }, () => 'BEARISH'),
      ...Array.from({ length: neut }, () => 'NEUTRAL'),
    ].map((bias, i) => ({ id: `r${i}`, bias }) as UoaRow);

  it('states the counts and the window it measured', () => {
    // GC's real shape at the time this shipped: 60 bearish / 31 bullish / 9 neutral
    const { container } = render(<UoaBiasSplit rows={feed(31, 60, 9)} />);
    expect(container.querySelector('.uoa-split-lab')?.textContent).toBe('LAST 100');
    expect(container.querySelector('.uoa-split-n')?.textContent).toBe('31/60/9');
  });

  it('segment weights ARE the counts, so the bar cannot disagree with the numbers', () => {
    const { container } = render(<UoaBiasSplit rows={feed(31, 60, 9)} />);
    const grow = (sel: string) =>
      (container.querySelector(`.uoa-split-bar .seg.${sel}`) as HTMLElement).style.flexGrow;
    expect([grow('bull'), grow('bear'), grow('neut')]).toEqual(['31', '60', '9']);
  });

  it('names the REAL count while the feed is shallower than the window', () => {
    const { container } = render(<UoaBiasSplit rows={feed(2, 1, 0)} />);
    expect(container.querySelector('.uoa-split-lab')?.textContent).toBe('LAST 3');
    expect(container.querySelector('.uoa-split-n')?.textContent).toBe('2/1/0');
  });

  it('measures only the newest 100 of a deeper feed', () => {
    // 100 bullish, then 50 bearish that the window must not reach
    const { container } = render(<UoaBiasSplit rows={feed(100, 50, 0)} />);
    expect(container.querySelector('.uoa-split-lab')?.textContent).toBe('LAST 100');
    expect(container.querySelector('.uoa-split-n')?.textContent).toBe('100/0/0');
  });

  it('renders NOTHING on an empty feed — 0/0/0 is not a reading of the market', () => {
    const { container } = render(<UoaBiasSplit rows={[]} />);
    expect(container.querySelector('.uoa-split')).toBeNull();
    expect(container.textContent).toBe('');
  });

  it('drops a zero segment out of the bar rather than drawing a hairline for it', () => {
    const { container } = render(<UoaBiasSplit rows={feed(5, 0, 1)} />);
    const bear = container.querySelector('.uoa-split-bar .seg.bear') as HTMLElement;
    expect(bear.style.display).toBe('none');
    expect((container.querySelector('.uoa-split-bar .seg.bull') as HTMLElement).style.display).toBe('');
  });
});
