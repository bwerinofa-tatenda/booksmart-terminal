/**
 * GatedAttempts (#m-gated, §5W2 P13). Asserts: DEFAULT COLLAPSED with a count badge;
 * expanding renders newest-first GATED rows (time · side · failed_gate · net); expanding a
 * row renders the DecisionPanel; the DISTINCT empty state names its enable dependency; a
 * query error is distinct from empty.
 */

import type { ReactNode } from 'react';
import { render, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it } from 'vitest';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource } from '../../services/datasource/DataSource';
import { createFakeDataSource } from '../../test/shellHarness';
import { GatedAttempts } from './GatedAttempts';

const ISO = (epoch: number) => new Date(epoch * 1000).toISOString();

function wrap(ds: DataSource, ui: ReactNode) {
  return render(<MemoryRouter><DataSourceContext.Provider value={ds}>{ui}</DataSourceContext.Provider></MemoryRouter>);
}

function gatedRow(epoch: number, net: number, gate: string): Record<string, unknown> {
  return {
    created_at: ISO(epoch), outcome: 'GATED', signal_id: null, signal_type: 'SHORT',
    confidence: 'LOW', failed_gate: gate, veto_reason: null, bias_status: 'HOLDS',
    suppressed_duplicate: false,
    decision_json: JSON.stringify({
      emit: false, final_tier: 'LOW', net,
      gates: { H1: 'PASS', H2: 'PASS', H3: 'FAIL', H4: 'PASS', B1: 'PASS' },
      components: { E1: 1, E3: 0, E4: 0, P1: 0, P2: 0 },
      primary_reason: gate, mode: 'enforce',
    }),
  };
}

describe('GatedAttempts #m-gated', () => {
  it('renders default-COLLAPSED with a count badge (body hidden)', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [gatedRow(1_780_000_000, 1, 'H3_ENTRY_FAR')] });
    const { container } = wrap(ds, <GatedAttempts product="gc" />);
    const mod = container.querySelector('#m-gated');
    expect(mod).not.toBeNull();
    expect(mod?.classList.contains('collapsed')).toBe(true);
    expect(mod?.querySelector('.body')).toBeNull(); // collapsed → no body
    // badge shows the count even while collapsed
    await waitFor(() => expect(mod?.querySelector('.badge')?.textContent).toBe('1'));
  });

  it('expands → newest-first rows, and a row expands to the DecisionPanel', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [gatedRow(1_780_000_000, 0.5, 'H3_ENTRY_FAR'), gatedRow(1_780_000_600, 1.9, 'SCORE_BELOW_FLOOR')],
    });
    const { container } = wrap(ds, <GatedAttempts product="gc" />);
    fireEvent.click(container.querySelector('#m-gated .mbtn') as HTMLButtonElement); // expand module
    await waitFor(() => expect(container.querySelectorAll('.gat-row').length).toBe(2));
    const rows = container.querySelectorAll('.gat-row');
    // newest-first: SCORE_BELOW_FLOOR (t+600) leads
    expect(rows[0].textContent).toContain('SCORE_BELOW_FLOOR');
    expect(rows[0].textContent).toContain('net 1.9');
    // expand the row → the DecisionPanel renders
    fireEvent.click(rows[0].querySelector('.gat-row-head') as HTMLButtonElement);
    expect(rows[0].querySelector('.dec-panel')).not.toBeNull();
    expect(rows[0].querySelectorAll('.dec-gate').length).toBe(5);
  });

  it('empty → the exact enable-dependency empty state', async () => {
    const ds = createFakeDataSource();
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [] });
    const { container } = wrap(ds, <GatedAttempts product="gc" />);
    fireEvent.click(container.querySelector('#m-gated .mbtn') as HTMLButtonElement);
    await waitFor(() => expect(container.querySelector('.empty')).not.toBeNull());
    const text = container.querySelector('#m-gated .body')?.textContent ?? '';
    expect(text).toContain('no gated attempts');
    expect(text).toContain('emission enforcement is not active yet (Plan 1 ships in shadow)');
  });

  it('an expanded row keeps its identity when a refetch prepends a newer row (FIX 4)', async () => {
    const ds = createFakeDataSource();
    // Start with ONE gated row A (older).
    ds.setReply('get_history', { instrument: 'GCQ6', rows: [gatedRow(1_780_000_000, 0.5, 'H4_GEOMETRY')] });
    const { container } = wrap(ds, <GatedAttempts product="gc" />);
    fireEvent.click(container.querySelector('#m-gated .mbtn') as HTMLButtonElement); // expand module
    await waitFor(() => expect(container.querySelectorAll('.gat-row').length).toBe(1));
    // Open row A's DecisionPanel.
    fireEvent.click(container.querySelector('.gat-row-head') as HTMLButtonElement);
    expect(container.querySelector('.dec-panel')).not.toBeNull();
    // A refetch PREPENDS a newer row B (shifting A from index 0 → 1). Index-based keying would
    // swap the open panel to B; stable identity (signal_id ?? created_at+failed_gate) keeps it on A.
    ds.setReply('get_history', {
      instrument: 'GCQ6',
      rows: [gatedRow(1_780_000_000, 0.5, 'H4_GEOMETRY'), gatedRow(1_780_000_600, 1.9, 'H3_ENTRY_FAR')],
    });
    ds.emit('gc', 'SIGNAL_CREATED', { signal_id: 'x' });
    await waitFor(() => expect(container.querySelectorAll('.gat-row').length).toBe(2));
    // Exactly one panel open, and it belongs to row A (gate H4_GEOMETRY), NOT the prepended B.
    const openRows = [...container.querySelectorAll('.gat-row')].filter((r) => r.querySelector('.dec-panel'));
    expect(openRows).toHaveLength(1);
    expect(openRows[0].querySelector('.gat-gate')?.textContent).toBe('H4_GEOMETRY');
  });

  it('query error → a DISTINCT error state (not the empty state)', async () => {
    const ds: DataSource = {
      subscribe: () => () => {},
      request: () => Promise.reject(new Error('rejected')),
      replaceTopics: (_p, t) => Promise.resolve(t),
      connectionState: (): ConnectionSnapshot => ({ state: 'connected', since: 0, topics: [], lastError: null }),
      destroy: () => {},
    };
    const { container } = wrap(ds, <GatedAttempts product="gc" />);
    fireEvent.click(container.querySelector('#m-gated .mbtn') as HTMLButtonElement);
    await waitFor(() => expect(container.querySelector('#m-gated .body .empty')).not.toBeNull());
    const text = container.querySelector('#m-gated .body')?.textContent ?? '';
    expect(text).toContain('blocked-attempts query failed');
    expect(text).not.toContain('no gated attempts');
  });
});
