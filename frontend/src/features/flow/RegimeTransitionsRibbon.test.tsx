/**
 * RegimeTransitionsRibbon (#m-regime-transitions, §5W2 P14). Asserts the span-12 module +
 * RangePicker; a marker per transition with the right glyph (kind + derived direction), grade
 * color class, and ✉ advisory tick; the hover tooltip (full story + the C1/C3/C4 ✓/✗ triplet
 * for ONSET/REVERSAL, none for VOL_SHIFT); and the DISTINCT empty (enable-dependency) / error
 * states.
 */

import type { ReactNode } from 'react';
import { render, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource } from '../../test/shellHarness';
import { RegimeTransitionsRibbon } from './RegimeTransitionsRibbon';

const NOW = Math.floor(Date.now() / 1000);
const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

function wrap(ds: DataSource, ui: ReactNode) {
  return render(
    <MemoryRouter>
      <DataSourceContext.Provider value={ds}>{ui}</DataSourceContext.Provider>
    </MemoryRouter>,
  );
}

const ONSET = {
  created_at: ISO(NOW - 3600),
  axis: 'PRICE', window: '15m', previous_label: 'BALANCED', new_label: 'TRENDING_UP', kind: 'ONSET',
  magnitude: 3.5, vol_regime: 'ELEVATED', window_fill_pct: 0.9, confirmed_minutes: 3, grade: 'ALIGNED',
  conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: true, C4_BRIEF: true, grade: 'ALIGNED' }),
  advisory_sent: true,
};
const REVERSAL = {
  created_at: ISO(NOW - 7200),
  axis: 'PRICE', window: '30m', previous_label: 'TRENDING_UP', new_label: 'TRENDING_DOWN', kind: 'REVERSAL',
  magnitude: -4.2, vol_regime: 'EXPANDED', window_fill_pct: 0.8, confirmed_minutes: 3, grade: 'WATCH',
  conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: false, C4_BRIEF: true, grade: 'WATCH' }),
  advisory_sent: false,
};
const VOL_SHIFT = {
  created_at: ISO(NOW - 10800),
  axis: 'VOL', window: '30m', previous_label: 'QUIET', new_label: 'ELEVATED', kind: 'VOL_SHIFT',
  magnitude: 12.0, vol_regime: null, window_fill_pct: 0.7, confirmed_minutes: 3, grade: null,
  conjunction_json: null, advisory_sent: false,
};

describe('RegimeTransitionsRibbon #m-regime-transitions', () => {
  it('renders the span-12 module + RangePicker + a marker per transition (glyph/grade/✉)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [ONSET, REVERSAL, VOL_SHIFT] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    const mod = container.querySelector('#m-regime-transitions');
    expect(mod).not.toBeNull();
    expect((mod as HTMLElement).style.gridColumn).toBe('span 12');
    expect(mod?.querySelector('.rangepicker')).not.toBeNull();
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(3));

    const onset = container.querySelector('[data-kind="ONSET"]') as HTMLElement;
    const reversal = container.querySelector('[data-kind="REVERSAL"]') as HTMLElement;
    const vol = container.querySelector('[data-kind="VOL_SHIFT"]') as HTMLElement;
    // ONSET UP → ▲, ALIGNED → accent class, advisory → ✉ tick.
    expect(onset.querySelector('.rt-glyph')?.textContent).toBe('▲');
    expect(onset.classList.contains('rt-aligned')).toBe(true);
    expect(onset.querySelector('.rt-adv')).not.toBeNull();
    // REVERSAL → ⇄, WATCH → amber, no advisory tick.
    expect(reversal.querySelector('.rt-glyph')?.textContent).toBe('⇄');
    expect(reversal.classList.contains('rt-watch')).toBe(true);
    expect(reversal.querySelector('.rt-adv')).toBeNull();
    // VOL_SHIFT → ◆, non-conjunction → neutral.
    expect(vol.querySelector('.rt-glyph')?.textContent).toBe('◆');
    expect(vol.classList.contains('rt-neut')).toBe(true);
    // badge count reflects the in-window markers.
    expect(mod?.querySelector('.badge')?.textContent).toBe('3');
  });

  it('hover shows the full story + the C1/C3/C4 triplet for ONSET; none for VOL_SHIFT', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [ONSET, VOL_SHIFT] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(2));

    fireEvent.mouseEnter(container.querySelector('[data-kind="ONSET"]') as HTMLElement);
    const tip = container.querySelector('.rt-tip');
    expect(tip).not.toBeNull();
    expect(tip?.querySelector('.rt-tip-story')?.textContent).toBe(
      'BALANCED → TRENDING_UP (15m) · +3.5 pts · vol ELEVATED · held 3m',
    );
    const triplet = tip?.querySelector('.rt-tip-conj');
    expect(triplet).not.toBeNull();
    expect(triplet?.textContent).toContain('✓ C1 vol');
    expect(triplet?.textContent).toContain('✓ C3 flow');
    expect(triplet?.textContent).toContain('✓ C4 brief');
    fireEvent.mouseLeave(container.querySelector('[data-kind="ONSET"]') as HTMLElement);

    // VOL_SHIFT: story present, NO conjunction triplet.
    fireEvent.mouseEnter(container.querySelector('[data-kind="VOL_SHIFT"]') as HTMLElement);
    const volTip = container.querySelector('.rt-tip');
    expect(volTip?.querySelector('.rt-tip-story')?.textContent).toContain('QUIET → ELEVATED (30m)');
    // null magnitude/vol render "—" gracefully; VOL has no vol_regime.
    expect(volTip?.querySelector('.rt-tip-story')?.textContent).toContain('vol —');
    expect(volTip?.querySelector('.rt-tip-conj')).toBeNull();
  });

  it('a WATCH reversal shows a ✗ for the failed check (C3 flow false)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [REVERSAL] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(1));
    fireEvent.mouseEnter(container.querySelector('[data-kind="REVERSAL"]') as HTMLElement);
    const triplet = container.querySelector('.rt-tip-conj');
    expect(triplet?.textContent).toContain('✓ C1 vol');
    expect(triplet?.textContent).toContain('✗ C3 flow');
    expect(triplet?.textContent).toContain('✓ C4 brief');
  });

  it('empty → the EXACT enable-dependency empty state (detector dark)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelector('.empty')).not.toBeNull());
    const text = container.querySelector('#m-regime-transitions .empty')?.textContent ?? '';
    expect(text).toContain('no confirmed transitions');
    expect(text).toContain('the detector is dark until AI_REGIME_TRANSITION_ENABLED (Plan 2 rollout)');
  });

  it('RANGE empty → a range-scoped empty state, DISTINCT from the LIVE dark-detector text', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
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
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelector('.rt-controls .badge.warn')).not.toBeNull());
    const badge = container.querySelector('.rt-controls .badge.warn') as HTMLElement;
    expect(badge.textContent).toContain('SHOWING NEWEST 500');
    expect(badge.textContent).not.toContain('PAGES');
  });

  it('same created_at rows (different axis/window) fan into distinct, independently hoverable markers', async () => {
    // One evaluate_minute stamps the SAME created_at across axes/windows → identical left%.
    const at = ISO(NOW - 3600);
    const priceRow = { ...ONSET, created_at: at };
    const volRow = { ...VOL_SHIFT, created_at: at };
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [priceRow, volRow] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(2));

    // Both wraps carry the collision-fan treatment with distinct stack indices.
    const wraps = Array.from(container.querySelectorAll('.rt-mark-wrap')) as HTMLElement[];
    expect(wraps.length).toBe(2);
    expect(wraps.every((w) => w.classList.contains('stacked'))).toBe(true);
    const idxs = wraps.map((w) => w.style.getPropertyValue('--rt-stack')).sort();
    expect(idxs).toEqual(['0', '1']);
    expect(wraps.every((w) => w.style.getPropertyValue('--rt-stack-size') === '2')).toBe(true);

    // Each marker is independently hoverable → its own distinct story.
    fireEvent.mouseEnter(container.querySelector('[data-kind="ONSET"]') as HTMLElement);
    expect(container.querySelector('.rt-tip .rt-tip-story')?.textContent).toContain('BALANCED → TRENDING_UP');
    fireEvent.mouseLeave(container.querySelector('[data-kind="ONSET"]') as HTMLElement);
    fireEvent.mouseEnter(container.querySelector('[data-kind="VOL_SHIFT"]') as HTMLElement);
    expect(container.querySelector('.rt-tip .rt-tip-story')?.textContent).toContain('QUIET → ELEVATED');
  });

  it('edge markers clamp the tooltip inward (flip); a mid marker stays centered', async () => {
    // right ≈95.8% → grow left; mid ≈50% → centered; left ≈4% → grow right.
    const rightRow = { ...ONSET, created_at: ISO(NOW - 3600) };
    const midRow = { ...REVERSAL, created_at: ISO(NOW - 43200) };
    const leftRow = { ...VOL_SHIFT, created_at: ISO(NOW - 82800) };
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [rightRow, midRow, leftRow] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(3));

    fireEvent.mouseEnter(container.querySelector('[data-kind="ONSET"]') as HTMLElement);
    expect(container.querySelector('.rt-tip')?.classList.contains('edge-right')).toBe(true);
    fireEvent.mouseLeave(container.querySelector('[data-kind="ONSET"]') as HTMLElement);

    fireEvent.mouseEnter(container.querySelector('[data-kind="REVERSAL"]') as HTMLElement);
    const midTip = container.querySelector('.rt-tip') as HTMLElement;
    expect(midTip.classList.contains('edge-right')).toBe(false);
    expect(midTip.classList.contains('edge-left')).toBe(false);
    fireEvent.mouseLeave(container.querySelector('[data-kind="REVERSAL"]') as HTMLElement);

    fireEvent.mouseEnter(container.querySelector('[data-kind="VOL_SHIFT"]') as HTMLElement);
    expect(container.querySelector('.rt-tip')?.classList.contains('edge-left')).toBe(true);
  });

  it('a just-fired frame at nowS+1 is visible immediately (live-edge slack)', async () => {
    // A frame whose created_at rounded up to nowS+1 must not fall past the live axis end.
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GC', rows: [{ ...ONSET, created_at: ISO(NOW + 1) }] });
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelectorAll('.rt-mark').length).toBe(1));
    expect(container.querySelector('#m-regime-transitions .badge')?.textContent).toBe('1');
  });

  it('query error → a DISTINCT error state (not the empty state)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('rejected')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { container } = wrap(ds, <RegimeTransitionsRibbon product="gc" />);
    await waitFor(() => expect(container.querySelector('.empty')).not.toBeNull());
    const text = container.querySelector('#m-regime-transitions')?.textContent ?? '';
    expect(text).toContain('regime transitions query failed');
    expect(text).not.toContain('no confirmed transitions');
  });
});
