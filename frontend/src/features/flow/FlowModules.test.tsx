import { describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import type {
  DeltaTimeframeRow,
  DeltaTimeframes,
  RegimeDetectorAnchor,
  RegimeTimeframeKey,
  RegimeTimeframes,
} from '../../types/events';
import { DeltaModule } from './modules/DeltaModule';
import { RegimeModule } from './modules/RegimeModule';
import { CobModule } from './modules/CobModule';
import { SessionCvdModule } from './modules/SessionCvdModule';
import { SviModule } from './modules/SviModule';
import type { SessionCvdHistory, SessionCvdRow } from './sessionCvdHistory';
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
    axis_r: null,
    delta_state: null,
    ...o,
  };
}

describe('DeltaModule', () => {
  it('renders the header badge from the 30m row + a `·` for null returns', () => {
    const delta: DeltaTimeframes = {
      '5m': drow({ delta: 312, returns_points: null }), // null → "·", never 0
      '30m': drow({
        delta: 1500,
        delta_rate: 41,
        returns_points: 4,
        // Both the verdict and the badge state come off the wire now; the
        // module renders them verbatim.
        axis_r: { verdict: 'REWARDED', side: 'BUY', below_floor: false },
        delta_state: 'BUYERS_PAYING',
      }),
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

  it('renders the badge from the wire state, not from the delta it can see', () => {
    // The threshold is per product and calibrated (D386), so a browser that
    // compared `delta` itself would need a number it cannot have. A delta of
    // 5,000 against a BALANCED state on the wire has to render BALANCED: any
    // surviving client-side comparison fails right here.
    const { container } = inRouter(
      <DeltaModule
        product="gc"
        delta={{ '30m': drow({ delta: 5000, delta_state: 'BALANCED' }) }}
      />,
    );
    expect(container.textContent).toContain('BALANCED');
    expect(container.textContent).not.toContain('BUYERS PAYING');
  });

  it('names the paying side from the wire state, and colours it', () => {
    // delta is 0 in every arm, so the label can only have come off the wire.
    // The variant is asserted alongside the text because the colour is what a
    // trader reads at a glance: an inversion that kept the wording correct
    // would otherwise survive. DeltaTable renders no Badge of its own, so the
    // single `.badge` here is the header one.
    for (const [state, text, variant] of [
      ['BUYERS_PAYING', 'BUYERS PAYING', 'bull'],
      ['SELLERS_PAYING', 'SELLERS PAYING', 'bear'],
      ['BALANCED', 'BALANCED', 'neut'],
    ] as const) {
      const { container } = inRouter(
        <DeltaModule product="gc" delta={{ '30m': drow({ delta: 0, delta_state: state }) }} />,
      );
      const badge = container.querySelector('.badge');
      expect(badge?.textContent, state).toBe(text);
      expect(badge?.className, state).toContain(variant);
    }
  });

  it('shows WARMING UP when the backend could not judge the window', () => {
    // window_fill_pct is deliberately 1. The fill gate moved to the backend
    // (D-B5), so a frontend still reading fill would pass this for the wrong
    // reason; the under-filled case is pinned in test_serializers.py instead.
    const { container } = inRouter(
      <DeltaModule
        product="gc"
        delta={{ '30m': drow({ delta: 5000, window_fill_pct: 1, delta_state: null }) }}
      />,
    );
    expect(container.textContent).toContain('WARMING UP');
  });

  it('shows a dash when there is no 30m row at all', () => {
    // Distinct from WARMING UP: no row is no data, a null state is a full
    // window the backend judged unreadable.
    const { container } = inRouter(<DeltaModule product="gc" delta={{ '5m': drow({}) }} />);
    expect(container.textContent).toContain('—');
    expect(container.textContent).not.toContain('WARMING UP');
  });
});

describe('RegimeModule', () => {
  it('renders 9 rungs, `·` for nulls, and the shortest-non-null header', () => {
    const regime: RegimeTimeframes = {
      '5m': { price_regime: null, vol_regime: null, returns_points: null, range_points: null },
      '10m': { price_regime: 'DRIFT_UP', vol_regime: 'ELEVATED', returns_points: 1, range_points: 2 },
      '4h': { price_regime: 'TRENDING_DOWN', vol_regime: 'EXPANDED', returns_points: -3, range_points: 5 },
    };
    const { container } = inRouter(<RegimeModule regime={regime} liveAnchors={[]} />);
    // header summary = shortest non-null rung (10m, since 5m is null)
    expect(container.textContent).toContain('10m · DRIFT_UP · ELEVATED');
    expect(container.textContent).toContain('▲ DRIFT_UP');
    expect(container.textContent).toContain('◆ EXPANDED');
    expect(container.textContent).toContain('·'); // 5m placeholder
  });

  it('renders "no regime data · market closed" when no frame ever arrived', () => {
    // The operator read the closed-market Flow page as blank (2026-07-26). A ladder
    // of nine `·` is indistinguishable from a computed all-null answer.
    const { container } = inRouter(<RegimeModule regime={null} liveAnchors={[]} />);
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
    const { container } = inRouter(<RegimeModule regime={regime} liveAnchors={[]} />);
    expect(container.textContent).toContain('regime warming up');
    expect(container.textContent).not.toContain('market closed');
  });

  it('treats an UNRECOGNISED backend label as unfilled rather than a dotted ladder', () => {
    // `priceCell` folds an unknown label into `·`, so counting raw non-nulls would
    // render nine dots and no explanation — the exact state being fixed.
    const regime: RegimeTimeframes = {
      '5m': { price_regime: 'SOMETHING_NEW', vol_regime: null, returns_points: 1, range_points: null },
    };
    const { container } = inRouter(<RegimeModule regime={regime} liveAnchors={[]} />);
    expect(container.textContent).toContain('regime warming up');
  });

  it('still renders the table when only the VOL axis is classified', () => {
    // Vol is orthogonal to price — a rung with vol only is real data and must not
    // be swallowed by the empty state (`shortestNonNullRung` looks at price alone).
    const regime: RegimeTimeframes = {
      '15m': { price_regime: null, vol_regime: 'QUIET', returns_points: null, range_points: null },
    };
    const { container } = inRouter(<RegimeModule regime={regime} liveAnchors={[]} />);
    expect(container.querySelector('.rgtable')).not.toBeNull();
    expect(container.textContent).toContain('○ QUIET');
    expect(container.textContent).not.toContain('market closed');
  });

  /* ── the in-cell hold (#128, D122) ──────────────────────────────────────────── */

  // A ladder filled on every rung the detector could possibly watch, so a missing hold
  // is always the ANCHOR's absence and never an unfilled rung. `1h` is watched on both
  // axes, `15m` on PRICE only, `5m` on neither — which is the whole coverage question.
  const heldLadder: RegimeTimeframes = {
    '5m': { price_regime: 'BALANCED', vol_regime: 'QUIET', returns_points: 0, range_points: 1 },
    '15m': { price_regime: 'DRIFT_UP', vol_regime: 'QUIET', returns_points: 1, range_points: 2 },
    '30m': { price_regime: 'DRIFT_UP', vol_regime: 'QUIET', returns_points: 1, range_points: 2 },
    '1h': { price_regime: 'TRENDING_UP', vol_regime: 'ELEVATED', returns_points: 3, range_points: 4 },
  };

  function anchor(
    axis: 'PRICE' | 'VOL',
    window: RegimeTimeframeKey,
    label: string,
    minutesAgo: number | null,
    seededMinutesAgo: number | null = null,
  ): RegimeDetectorAnchor {
    const back = (m: number | null) => (m === null ? null : Math.floor(Date.now() / 1000) - m * 60);
    return {
      axis,
      window,
      confirmed_label: label,
      label_started: back(minutesAgo),
      label_seeded_at: back(seededMinutesAgo),
    };
  }

  it('prints the hold beside the label it qualifies, in the same cell', () => {
    const { container } = inRouter(
      <RegimeModule
        regime={heldLadder}
        liveAnchors={[anchor('PRICE', '1h', 'TRENDING_UP', 125)]}
      />,
    );
    // The whole point of D122: label and hold in ONE cell, not two columns.
    const cell = [...container.querySelectorAll('td')].find((td) =>
      td.textContent?.includes('TRENDING_UP'),
    );
    expect(cell?.textContent).toBe('▲ TRENDING_UP · held 2h');
    // …and the hold is the dimmed half, so the label still leads.
    expect(cell?.querySelector('.rg-hold')?.textContent).toBe(' · held 2h');
  });

  it('renders a SEEDED start as a bound, never as a measurement', () => {
    // `label_seeded_at` means the label was already in force when the detector started
    // looking, so the number is a floor. Dropping the ≥ would state a hold it cannot know.
    const { container } = inRouter(
      <RegimeModule
        regime={heldLadder}
        liveAnchors={[anchor('PRICE', '1h', 'TRENDING_UP', null, 200)]}
      />,
    );
    expect(container.textContent).toContain('held ≥3h');
    expect(container.textContent).not.toContain('held 3h ');
  });

  it('holds appear on the five WATCHED cells and on no others', () => {
    // This is the measurement that ruled out a HELD column (D122): the detector watches
    // PRICE 15m/30m/1h and VOL 30m/1h — 5 of 18 cells — so a column would be ~72% empty.
    // The five all speak, whether or not this frame confirmed them; the thirteen say
    // nothing at all. Those two silences are different and must stay different.
    const { container } = inRouter(
      <RegimeModule regime={heldLadder} liveAnchors={[anchor('PRICE', '15m', 'DRIFT_UP', 47)]} />,
    );
    const holds = [...container.querySelectorAll('.rg-hold')];
    expect(holds).toHaveLength(5);
    // DOM order is row-then-column over REGIME_TIMEFRAME_KEYS: 15m PRICE is first, and it
    // is the only pair this frame confirmed. The rest are watched-but-unconfirmed.
    expect(holds[0].textContent).toBe(' · held 47m');
    expect(holds.slice(1).map((h) => h.textContent)).toEqual([' · held —', ' · held —', ' · held —', ' · held —']);
    // 5m is on NEITHER monitored axis, so its filled BALANCED/QUIET cells stay bare —
    // this is the assertion a HELD column could not satisfy.
    const fiveM = [...container.querySelectorAll('tr')].find(
      (tr) => tr.querySelector('td')?.textContent === '5m',
    );
    expect(fiveM?.textContent).toBe('5m— BALANCED○ QUIET');
    expect(fiveM?.querySelector('.rg-hold')).toBeNull();
  });

  it('says "held —" on a WATCHED pair the detector has not confirmed yet', () => {
    // The ladder reads a change immediately; the detector confirms after K minutes. During
    // that streak the anchor still names the OUTGOING label, and dating the incoming one
    // with it would be a fabrication — so the pair reports that it cannot say, and the
    // silence stays distinguishable from an unwatched cell.
    const { container } = inRouter(
      <RegimeModule
        regime={heldLadder}
        liveAnchors={[anchor('PRICE', '1h', 'BALANCED', 90)]} // ladder says TRENDING_UP
      />,
    );
    const cell = [...container.querySelectorAll('td')].find((td) =>
      td.textContent?.includes('TRENDING_UP'),
    );
    expect(cell?.textContent).toBe('▲ TRENDING_UP · held —');
  });

  it('drops the hold entirely against a backend that sends no anchors', () => {
    // Pre-#109 the module has NO source for a hold. Five cells reading `held —` forever
    // would be worse than saying nothing — this is why an empty list is a gate, not an
    // input. Guard: the ladder itself must still render in full.
    const { container } = inRouter(<RegimeModule regime={heldLadder} liveAnchors={[]} />);
    expect(container.querySelectorAll('.rg-hold')).toHaveLength(0);
    expect(container.textContent).not.toContain('held');
    expect(container.textContent).toContain('▲ TRENDING_UP');
  });

  it('stays bare on a WATCHED rung the ladder has not filled', () => {
    // `buildRegimeAnchors` returns an entry for all five watched pairs even when the
    // rung is blank, so without the `label === null` guard this cell would read
    // `· · held —` — a hold attached to no label at all.
    const partial: RegimeTimeframes = {
      '1h': { price_regime: null, vol_regime: 'ELEVATED', returns_points: 1, range_points: 2 },
    };
    const { container } = inRouter(
      <RegimeModule regime={partial} liveAnchors={[anchor('VOL', '1h', 'ELEVATED', 30)]} />,
    );
    const row = [...container.querySelectorAll('tr')].find(
      (tr) => tr.querySelector('td')?.textContent === '1h',
    );
    // vol is filled AND confirmed → hold; price is blank → the `·` stands alone.
    expect(row?.textContent).toBe('1h·● ELEVATED · held 30m');
  });

  it('a hold change alone does NOT flash, but a label change still does', () => {
    // Two halves of one guarantee. `diffFlashes` compares LABELS, so the minute clock
    // cannot make the ladder twitch — and the flash still has to work with a hold in the
    // cell, since the `<td>` key is the flash nonce and the hold is a child of it.
    // A fresh object with identical labels is what exercises the diff at all: passing the
    // same object back makes `regime !== prev` false and tests nothing.
    const { container, rerender } = inRouter(
      <RegimeModule regime={heldLadder} liveAnchors={[anchor('PRICE', '1h', 'TRENDING_UP', 59)]} />,
    );
    expect(container.textContent).toContain('held 59m');

    rerender(
      <MemoryRouter>
        <RegimeModule
          regime={{ ...heldLadder }}
          liveAnchors={[anchor('PRICE', '1h', 'TRENDING_UP', 61)]}
        />
      </MemoryRouter>,
    );
    expect(container.textContent).toContain('held 1h');
    expect(container.querySelector('[class*="rg-flash"]')).toBeNull();

    rerender(
      <MemoryRouter>
        <RegimeModule
          regime={{
            ...heldLadder,
            '1h': { price_regime: 'BALANCED', vol_regime: 'ELEVATED', returns_points: 0, range_points: 4 },
          }}
          liveAnchors={[anchor('PRICE', '1h', 'BALANCED', 1)]}
        />
      </MemoryRouter>,
    );
    const flashed = container.querySelector('[class*="rg-flash"]');
    expect(flashed).not.toBeNull();
    // …and the hold rode through the flash rather than being replaced by it.
    expect(flashed?.textContent).toBe('— BALANCED · held 1m');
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

  it('renders depth labels, the bare header label, near-BBO, and an AT KEY LEVEL marker', () => {
    const cob: CobView = {
      balance: { bid_pct: 0.58, near_bid_pct: 0.55 },
      regime: { state: 'RANGE', confidence: 0.71, shiftTicks: null, shiftBasis: null, dwellSeconds: null },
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
    // D490 §3.1 took the clamped confidence off the chip, and this fixture carries
    // none of the three replacements, so the label stands alone.
    expect(container.textContent).toContain('RANGE');
    expect(container.textContent).not.toContain('0.71');
    expect(container.textContent).toContain('BID 58% · 12.4k');
    expect(container.textContent).toContain('9.0k · 42% ASK');
    expect(container.textContent).toContain('55 / 45'); // near-BBO
    expect(container.textContent).toContain('AT KEY LEVEL');
    expect(container.textContent).toContain('+640');
  });
});

describe('SessionCvdModule', () => {
  const DAY_START = Math.floor(Date.UTC(2026, 6, 27, 21, 0, 0) / 1000);
  const row = (over: Partial<SessionCvdRow>): SessionCvdRow => ({
    key: `${over.name}:${over.startS}`,
    name: 'NEW_YORK',
    startS: DAY_START + 16 * 3600,
    endS: DAY_START + 24 * 3600,
    cvd: null,
    deltaPts: null,
    volume: null,
    partial: false,
    live: false,
    pending: false,
    ...over,
  });
  const HISTORY: SessionCvdHistory = {
    status: 'ready',
    today: [
      row({ name: 'SYDNEY', startS: DAY_START, endS: DAY_START + 3 * 3600, cvd: 4, deltaPts: 1.4, volume: 4200 }),
      row({ name: 'ASIA', startS: DAY_START + 3 * 3600, endS: DAY_START + 10 * 3600, cvd: -691, deltaPts: 17.1, partial: true, volume: 18_600 }),
      row({ name: 'LONDON', startS: DAY_START + 10 * 3600, endS: DAY_START + 16 * 3600, cvd: null }),
      row({ live: true, volume: 9100 }), // NEW_YORK, in force — no `cvd` of its own
    ],
    prior: [row({ startS: DAY_START - 86_400 + 16 * 3600, cvd: -1800, deltaPts: -22.6, volume: 41_200 })],
  };

  it('uses full_session_cvd for the badge and killzone_cvd for the killzone stat', () => {
    const { container } = inRouter(
      <SessionCvdModule
        fullCvd={3200}
        killzoneCvd={840}
        killzone="NEW_YORK"
        cvdSeries={[1, 2, 3]}
        history={{ today: [], prior: [], status: 'idle' }}
      />,
    );
    expect(container.textContent).toContain('+3.2k'); // header badge
    expect(container.textContent).toContain('KILLZONE · NEW_YORK');
    expect(container.textContent).toContain('+840');
    expect(container.querySelector('.scv-hist')).toBeNull(); // nothing loaded → no list
  });

  it('renders both blocks, and the live row takes the killzone frame, not a fetched close', () => {
    const { container } = inRouter(
      <SessionCvdModule
        fullCvd={3200}
        killzoneCvd={840}
        killzone="NEW_YORK"
        cvdSeries={[1, 2, 3]}
        history={HISTORY}
      />,
    );
    const rows = [...container.querySelectorAll('.scv-row')].map((el) => el.textContent);
    // Column order is VOL then CVD: the scale is read before the net taken out of it.
    expect(rows).toEqual([
      'SYDNEY4.2k+4+1.4',
      'ASIA18.6k~−691+17.1', // `~` = the feed died before the boundary
      'LONDON———', // no row retained inside the window, and no bars either — so no volume
      'NEW_YORK live9.1k+840—', // the live stat, not `row.cvd`
      '27 Jul41.2k−1.8k−22.6', // a prior instance is identified by its DAY, not its name
    ]);
    expect(container.textContent).toContain('NEW_YORK · LAST 1');
  });

  it('one scale spans both blocks — the widest bar is the largest magnitude anywhere on the card', () => {
    const { container } = inRouter(
      <SessionCvdModule
        fullCvd={3200}
        killzoneCvd={840}
        killzone="NEW_YORK"
        cvdSeries={[]}
        history={HISTORY}
      />,
    );
    // Per-block scales would draw the prior −1800 and today's +840 at the SAME length, which
    // is the one comparison the card exists to make. Against the shared 1800 the live row is
    // 840/1800 of the half-axis; against a today-only scale it would be the full 50.
    const widths = [...container.querySelectorAll('.scv-fill')].map((el) =>
      parseFloat((el as HTMLElement).style.width),
    );
    // LONDON draws no bar, so the four fills are SYDNEY, ASIA, the live NEW_YORK, the prior.
    expect(widths).toHaveLength(4);
    expect(widths[2]).toBeCloseTo((840 / 1800) * 50, 4); // live NEW_YORK
    expect(widths[3]).toBeCloseTo(50, 4); // the prior −1800 IS the scale
    expect(widths[0]).toBeCloseTo(1, 4); // SYDNEY +4 would be 0.1% — held at the 2% floor
    // sign → side of the axis, so the direction reads before the number does
    const sold = [...container.querySelectorAll('.scv-fill.dn')] as HTMLElement[];
    expect(sold).toHaveLength(2); // ASIA −691 and the prior −1800
    expect(sold.map((el) => el.style.right)).toEqual(['50%', '50%']);
    expect((container.querySelector('.scv-fill.up') as HTMLElement).style.left).toBe('50%');
  });
});

describe('SviModule', () => {
  const baseSvi: SviView = {
    regime: 'TRENDING_LONG',
    pressShort: 0.31,
    pressEma: 0.27,
    compositionBuyPct: 0.5833,
    runLength: 14,
    flipRate: 0.08,
    persistLag1: 0.62,
    divergence: false,
    bucketVolume: 412,
    windowFillPct: 0.82,
  };

  it('renders the render-map badge, gauges, and a bucket-vol label without a 500 target', () => {
    const { container } = inRouter(<SviModule product="gc" svi={baseSvi} />);
    expect(container.textContent).toContain('TRENDING↑');
    expect(container.textContent).toContain('PRESSURE · FAST');
    expect(container.textContent).toContain('+0.31');
    // COMPOSITION replaced PRESSURE · SLOW, and both halves print.
    expect(container.textContent).toContain('COMPOSITION · 3 BKT');
    expect(container.textContent).toContain('B 58% · S 42%');
    expect(container.textContent).not.toContain('PRESSURE · SLOW');
    expect(container.textContent).toContain('BUCKET VOL');
    expect(container.textContent).toContain('412 · 82%');
    expect(container.textContent).not.toContain('/ 500');
    expect(container.textContent).toContain('NONE'); // divergence
  });

  it('derives the sell half from the rounded buy half, so the two sum to 100', () => {
    // 60 lots buying in an ES 3-bucket window (3 x 4000) is 0.005, which lands
    // exactly on a half-percent. Math.round takes a .5 upward, so rounding the
    // two halves independently takes BOTH up and prints `B 1% · S 100%`.
    // Measured over every reachable reading, 78 of ES's 12001 do that; GC and NQ
    // cannot reach it at all, which is why the bug hides on the products most
    // watched and shows on the one with the largest bucket.
    const { container } = inRouter(
      <SviModule product="es" svi={{ ...baseSvi, compositionBuyPct: 60 / 12000 }} />,
    );
    expect(container.textContent).toContain('B 1% · S 99%');
    expect(container.textContent).not.toContain('S 100%');
  });

  it('renders a null composition as a dash, never as a coerced 0%', () => {
    // Every svi_metrics row written before migration 0034 carries NULL here, and
    // the closed-market seed fetches limit:1, so a deploy into a closed market
    // renders THIS branch first. 0 is a real all-sell reading, so `B 0%` would
    // be a lie rather than a blank.
    const { container } = inRouter(
      <SviModule product="gc" svi={{ ...baseSvi, compositionBuyPct: null }} />,
    );
    expect(container.textContent).toContain('COMPOSITION · 3 BKT');
    expect(container.textContent).toContain('—');
    expect(container.textContent).not.toContain('B 0%');
  });
});
