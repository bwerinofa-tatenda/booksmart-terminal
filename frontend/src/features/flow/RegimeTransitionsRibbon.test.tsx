/**
 * RegimeTransitionsRibbon (#m-regime-transitions). Asserts the module span + RangePicker; the
 * DISTINCT empty (enable-dependency) / range-empty / error / truncated states; and the SIGNATURE
 * TABLE that is the card's body — one row per signature rather than per event, the
 * exits-from-current default and the two states in which it cannot apply, and the columns that
 * must read "—" rather than borrow a number they do not have.
 *
 * The anchor strip and the demoted timeline strip were removed on 2026-07-28 (operator ruling),
 * so their marker / tooltip / anchor-cell cases are gone with them. `buildRegimeAnchors` keeps
 * its own direct coverage in `regimeTransition.test.ts`; what this file still owns of it is the
 * one thing the card renders through it — whether the exits filter can apply at all.
 */

import type { ReactNode } from 'react';
import { render, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { ProductContext } from '../../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import type { RegimeDetectorAnchor, RegimeTimeframes } from '../../types/events';
import { createFakeDataSource } from '../../test/shellHarness';
import { RegimeTransitionsRibbon } from './RegimeTransitionsRibbon';

const NOW = Math.floor(Date.now() / 1000);
const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

// The RangePicker presets need the product's HELLO calendar, so the context carries one.
function wrap(ds: DataSource, ui: ReactNode) {
  return render(
    <MemoryRouter>
      <DataSourceContext.Provider value={ds}>
        <ProductContext.Provider
          value={{ active: 'gc', section: undefined, facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: {} }}
        >
          {ui}
        </ProductContext.Provider>
      </DataSourceContext.Provider>
    </MemoryRouter>,
  );
}

// `confirmed_minutes` is the detector's CONSTANT K (3 on every live row) and `held_minutes` is
// the real hold — they are deliberately different here so a hold sourced from the wrong one
// cannot pass. VOL_SHIFT holds null: the label was seeded, so the backend does not know.
const ONSET = {
  created_at: ISO(NOW - 3600),
  axis: 'PRICE', window: '15m', previous_label: 'BALANCED', new_label: 'TRENDING_UP', kind: 'ONSET',
  magnitude: 3.5, vol_regime: 'ELEVATED', window_fill_pct: 0.9, confirmed_minutes: 3,
  held_minutes: 47, grade: 'ALIGNED',
  conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: true, C4_BRIEF: true, grade: 'ALIGNED' }),
  advisory_sent: true,
};
const REVERSAL = {
  created_at: ISO(NOW - 7200),
  axis: 'PRICE', window: '30m', previous_label: 'TRENDING_UP', new_label: 'TRENDING_DOWN', kind: 'REVERSAL',
  magnitude: -4.2, vol_regime: 'EXPANDED', window_fill_pct: 0.8, confirmed_minutes: 3,
  held_minutes: 240, grade: 'WATCH',
  conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: false, C4_BRIEF: true, grade: 'WATCH' }),
  advisory_sent: false,
};
const VOL_SHIFT = {
  created_at: ISO(NOW - 10800),
  axis: 'VOL', window: '30m', previous_label: 'QUIET', new_label: 'ELEVATED', kind: 'VOL_SHIFT',
  magnitude: 12.0, vol_regime: null, window_fill_pct: 0.7, confirmed_minutes: 3,
  held_minutes: null, grade: null,
  conjunction_json: null, advisory_sent: false,
};

const rung = (price: string | null, vol: string | null) => ({
  price_regime: price, vol_regime: vol, returns_points: null, range_points: null,
});
/** A live ladder sitting on labels NONE of the fixtures exits — so exits-from-current is empty. */
const LADDER: RegimeTimeframes = {
  '15m': rung('TRENDING_UP', 'QUIET'),
  '30m': rung('BALANCED', 'ELEVATED'),
  '1h': rung('DRIFT_UP', 'QUIET'),
};
/** Default `liveAnchors` to none, which is the HISTORY-derived path (#109). */
const ribbon = (regime: RegimeTimeframes | null, liveAnchors: readonly RegimeDetectorAnchor[] = []) => (
  <RegimeTransitionsRibbon product="gc" regime={regime} liveAnchors={liveAnchors} />
);

const sigRows = (c: HTMLElement) => Array.from(c.querySelectorAll('.rs-row')) as HTMLElement[];
const numCells = (row: HTMLElement) => Array.from(row.querySelectorAll('.rs-num')) as HTMLElement[];

describe('RegimeTransitionsRibbon #m-regime-transitions', () => {
  it('renders the span-11 module + RangePicker + the signature table, with a badge over ROWS', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [ONSET, REVERSAL, VOL_SHIFT] });
    const { container } = wrap(ds, ribbon(null));
    const mod = container.querySelector('#m-regime-transitions');
    expect(mod).not.toBeNull();
    // 11 of FLOW's 24 columns — the table sits beside SESSION CVD (13), not on its own row.
    expect((mod as HTMLElement).style.gridColumn).toBe('span 11');
    expect(mod?.querySelector('.rangepicker')).not.toBeNull();
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(3);
    });
    // The badge counts loaded TRANSITIONS, not the signatures they collapse into — it is the
    // depth the table's base rates are computed over.
    expect(mod?.querySelector('.badge')?.textContent).toBe('3');
    // Neither removed band leaves a stub behind.
    expect(container.querySelector('.rt-anchor')).toBeNull();
    expect(container.querySelector('.rt-track')).toBeNull();
  });

  it('empty → the EXACT enable-dependency empty state (detector dark)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => expect(container.querySelector('.empty')).not.toBeNull());
    const text = container.querySelector('#m-regime-transitions .empty')?.textContent ?? '';
    expect(text).toContain('no confirmed transitions');
    expect(text).toContain('the detector is dark until AI_REGIME_TRANSITION_ENABLED (Plan 2 rollout)');
  });

  it('RANGE empty → a range-scoped empty state, DISTINCT from the LIVE dark-detector text', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [] });
    const { container } = wrap(ds, ribbon(null));
    // LIVE (default) shows the plan-verbatim dark-detector empty state.
    await waitFor(() =>
      expect(container.querySelector('#m-regime-transitions .empty')?.textContent ?? '').toContain(
        'the detector is dark until AI_REGIME_TRANSITION_ENABLED (Plan 2 rollout)',
      ),
    );
    // Switch to a RANGE window (1D preset) — a live detector with an empty picked window.
    const seg = container.querySelector('.rangepicker .seg') as HTMLElement;
    const oneDay = Array.from(seg.querySelectorAll('button')).find((b) => b.textContent === '1D') as HTMLElement;
    fireEvent.click(oneDay);
    await waitFor(() =>
      expect(container.querySelector('#m-regime-transitions .empty')?.textContent ?? '').toContain(
        'no confirmed transitions in range',
      ),
    );
    // The RANGE empty must NOT reuse the dark-detector / enable-dependency wording.
    const text = container.querySelector('#m-regime-transitions .empty')?.textContent ?? '';
    expect(text).not.toContain('the detector is dark');
    expect(text).not.toContain('AI_REGIME_TRANSITION_ENABLED');
  });

  it('LIVE truncated → honest "SHOWING NEWEST 500", NOT the RANGE "5 PAGES" badge', async () => {
    const ds = createFakeDataSource();
    // A full LIVE hydrate page (>= HYDRATE_LIMIT 500) → truncated, but LIVE is a single
    // un-paged limit:500 fetch, so the "5 PAGES" wording would be a lie.
    const rows = Array.from({ length: 500 }, (_, i) => ({
      ...ONSET,
      created_at: ISO(NOW - i * 10),
      advisory_sent: false,
    }));
    ds.setReply('get_history', { instrument: 'GC', rows });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => expect(container.querySelector('.rt-controls .badge.warn')).not.toBeNull());
    const badge = container.querySelector('.rt-controls .badge.warn') as HTMLElement;
    expect(badge.textContent).toContain('SHOWING NEWEST 500');
    expect(badge.textContent).not.toContain('PAGES');
  });

  it('query error → a DISTINCT error state (not the empty state)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('rejected')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => expect(container.querySelector('.empty')).not.toBeNull());
    const text = container.querySelector('#m-regime-transitions')?.textContent ?? '';
    expect(text).toContain('regime transitions query failed');
    expect(text).not.toContain('no confirmed transitions');
  });
});

/**
 * A ladder sitting on the labels the fixtures EXIT — the complement of LADDER, which sits on
 * labels none of them exits. The pair pins the exits-from-current filter from both sides: one
 * must show every signature, the other none, off the SAME three rows.
 */
const EXIT_LADDER: RegimeTimeframes = {
  '15m': rung('BALANCED', 'QUIET'), //  ONSET:     BALANCED     → TRENDING_UP
  '30m': rung('TRENDING_UP', 'QUIET'), // REVERSAL:  TRENDING_UP  → TRENDING_DOWN
  //                                       VOL_SHIFT: QUIET        → ELEVATED
  '1h': rung('DRIFT_UP', 'QUIET'),
};

describe('RegimeSignatureTable — the card body is signatures, not events', () => {
  const THREE = { instrument: 'GC', rows: [ONSET, REVERSAL, VOL_SHIFT] };

  it('collapses repeat occurrences into ONE row carrying a fire count', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GC',
      rows: [ONSET, { ...ONSET, created_at: ISO(NOW - 5400) }, REVERSAL],
    });
    const { container } = wrap(ds, ribbon(null));
    // Three transitions, TWO signatures — this is the whole point of the restructure.
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(2);
    });
    // Matched on BALANCED, not TRENDING_UP — REVERSAL's row text contains "TRENDING_UP" too.
    const onset = sigRows(container).find((r) => r.textContent?.includes('BALANCED')) as HTMLElement;
    expect(numCells(onset)[0].textContent).toBe('2');
  });

  it('defaults to EXITS FROM CURRENT — a ladder with no recorded exits shows none until cleared', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', THREE);
    const { container } = wrap(ds, ribbon(LADDER));
    await waitFor(() => {
      expect(container.querySelector('.rs-table')).not.toBeNull();
    });
    expect(sigRows(container)).toHaveLength(0);
    expect(container.textContent).toContain('no recorded exits');

    fireEvent.click(container.querySelector('.rs-tog') as HTMLElement);
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(3);
    });
  });

  it('the SAME three rows fill the table when the ladder sits on labels they exit', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', THREE);
    const { container } = wrap(ds, ribbon(EXIT_LADDER));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(3);
    });
  });

  it('no ladder frame → the filter cannot apply, so the FULL record shows and the toggle is gone', async () => {
    // A closed market has no labels in force. Silently filtering against a state we do not
    // have would hide rows for a reason the card never states; falling back to the full record
    // and dropping the toggle says outright that the filter is unavailable.
    const ds = createFakeDataSource();
    ds.setReply('get_history', THREE);
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(3);
    });
    expect(container.querySelector('.rs-tog')).toBeNull();
  });

  it('RANGE mode falls back the same way — a live filter over a historical window is a lie', async () => {
    // LADDER hides all three under the LIVE default; switching to a historical window must
    // bring them back rather than filter the past against the present.
    const ds = createFakeDataSource();
    ds.setReply('get_history', THREE);
    const { container } = wrap(ds, ribbon(LADDER));
    await waitFor(() => {
      expect(container.querySelector('.rs-tog')).not.toBeNull();
    });
    expect(sigRows(container)).toHaveLength(0);

    const seg = container.querySelector('.rangepicker .seg') as HTMLElement;
    const oneDay = Array.from(seg.querySelectorAll('button')).find((b) => b.textContent === '1D') as HTMLElement;
    fireEvent.click(oneDay);
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(3);
    });
    expect(container.querySelector('.rs-tog')).toBeNull();
  });

  it('MED HELD carries its sample size, so a median over one fire cannot read as a base rate', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [ONSET] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(1);
    });
    const cells = numCells(sigRows(container)[0]);
    expect(cells[1].textContent).toContain('47m');
    expect(cells[1].textContent).toContain('n=1');
    expect(cells[2].textContent).toBe('1/1'); // 47m ≥ the 15m window floor
  });

  it('a signature with NO measured hold reads "—" in both hold columns, never 0', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [VOL_SHIFT] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(1);
    });
    const cells = numCells(sigRows(container)[0]);
    expect(cells[1].textContent).toBe('—');
    expect(cells[2].textContent).toBe('—');
  });

  it('CHECKS shows dots for a graded signature and "—" for an ungraded one (operator ruling)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [ONSET, VOL_SHIFT] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(2);
    });
    const graded = sigRows(container).find((r) => r.textContent?.includes('BALANCED')) as HTMLElement;
    const ungraded = sigRows(container).find((r) => r.textContent?.includes('QUIET')) as HTMLElement;
    // ONSET is C1✓ C3✓ C4✓ → three filled dots.
    expect(graded.querySelectorAll('.rs-dot.on')).toHaveLength(3);
    // VOL_SHIFT carries no conjunction record — no dots at all, rather than three empty ones
    // that would read as "every check failed".
    expect(ungraded.querySelector('.rs-dots')).toBeNull();
  });

  it('the CHECKS dots are drawn, not typed, so a passed check is not a bigger mark than a failed one', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [REVERSAL] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(1);
    });
    const dots = [...sigRows(container)[0].querySelectorAll('.rs-dot')];
    // REVERSAL is C1✓ C3✗ C4✓, so BOTH states are on show — that is what makes the last
    // assertion discriminating rather than a statement about one of them.
    expect(dots).toHaveLength(3);
    expect(dots.filter((d) => d.classList.contains('on'))).toHaveLength(2);
    // No glyph in any of them. `●` (U+25CF) and `○` (U+25CB) have different metrics, so as text
    // the two passed dots rendered visibly larger than the failed one and the column read as a
    // size ranking. Size now comes from CSS alone; the states differ only by the `on` class.
    expect(dots.every((d) => d.textContent === '')).toBe(true);
  });

  it('a row expands to its instances — the old hover tooltip, once per occurrence', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GC',
      rows: [ONSET, { ...ONSET, created_at: ISO(NOW - 5400), held_minutes: 12 }],
    });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(1);
    });
    expect(container.querySelector('.rs-inst')).toBeNull();

    fireEvent.click(sigRows(container)[0]);
    const insts = container.querySelectorAll('.rs-inst-row');
    expect(insts).toHaveLength(2);
    expect(insts[0].textContent).toContain('C1');
    // Per-instance, not the signature's median: the two occurrences held 47m and 12m.
    const held = Array.from(container.querySelectorAll('.rs-inst-held')).map((e) => e.textContent);
    expect(held).toEqual(['held 47m', 'held 12m']);
  });

  /**
   * The regression the hold column was built on, re-pinned where it now lives. `confirmed_minutes`
   * is the detector's constant K — every live row carries 3 — so an instance sourced from it read
   * "held 3m" on every row ever rendered. Both fixtures below carry K=3 beside a different real
   * hold, so an implementation reading the wrong field cannot pass.
   */
  it('an instance reads held_minutes, NOT the constant confirmed_minutes sitting beside it', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [REVERSAL, VOL_SHIFT] });
    const { container } = wrap(ds, ribbon(null));
    await waitFor(() => {
      expect(sigRows(container)).toHaveLength(2);
    });
    for (const row of sigRows(container)) fireEvent.click(row);

    const held = Array.from(container.querySelectorAll('.rs-inst-held')).map((e) => e.textContent);
    // REVERSAL held 240m → "4h". VOL_SHIFT's hold is genuinely unknown (seeded label) → "—",
    // never the 3 sitting in confirmed_minutes on the very same row.
    expect(held).toContain('held 4h');
    expect(held).toContain('held —');
    expect(held).not.toContain('held 3m');
  });
});
