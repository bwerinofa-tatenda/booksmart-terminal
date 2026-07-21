import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router';
import { ModuleCard } from './ModuleCard';
import { useCollapseStore } from '../store/collapse';

function renderCard() {
  return render(
    <MemoryRouter>
      <ModuleCard title="CUMULATIVE DELTA" moduleId="delta" detailTo="/gc/flow/delta">
        <div>module body</div>
      </ModuleCard>
    </MemoryRouter>,
  );
}

describe('ModuleCard', () => {
  beforeEach(() => {
    localStorage.clear();
    useCollapseStore.setState({ collapsed: {} });
  });

  it('renders title, body and the detail link', () => {
    renderCard();
    expect(screen.getByText('CUMULATIVE DELTA')).toBeInTheDocument();
    expect(screen.getByText('module body')).toBeInTheDocument();
    expect(screen.getByTitle('Expand to detail view')).toHaveAttribute('href', '/gc/flow/delta');
  });

  it('collapses to a headline row and back', () => {
    renderCard();
    fireEvent.click(screen.getByTitle('Collapse'));
    expect(screen.queryByText('module body')).toBeNull();
    fireEvent.click(screen.getByTitle('Expand'));
    expect(screen.getByText('module body')).toBeInTheDocument();
  });

  it('renders the summary ONLY when collapsed (not while expanded)', () => {
    render(
      <MemoryRouter>
        <ModuleCard title="KEY LEVELS" moduleId="levels" summary="4080.0R · 4068.0S">
          <div>module body</div>
        </ModuleCard>
      </MemoryRouter>,
    );
    // expanded: body shows, summary hidden
    expect(screen.getByText('module body')).toBeInTheDocument();
    expect(screen.queryByText('4080.0R · 4068.0S')).toBeNull();
    // collapsed: body unmounts, summary strip conveys the gist (no blank void)
    fireEvent.click(screen.getByTitle('Collapse'));
    expect(screen.queryByText('module body')).toBeNull();
    expect(screen.getByText('4080.0R · 4068.0S')).toBeInTheDocument();
  });

  it('persists collapse across unmount/remount via the collapse slice', () => {
    const first = renderCard();
    fireEvent.click(screen.getByTitle('Collapse'));
    first.unmount();
    renderCard();
    expect(screen.queryByText('module body')).toBeNull();
    // persisted through zustand persist middleware (D2), keyed {product}.{section}.{module}
    const raw = localStorage.getItem('booksmart.collapse');
    expect(raw).not.toBeNull();
    expect(raw).toContain('dev.dev.delta');
  });

  it('drops pre-rev persisted collapse state on rehydrate (one-time expanded reset)', async () => {
    localStorage.setItem(
      'booksmart.collapse',
      JSON.stringify({ state: { collapsed: { 'gc.options.gex': true } }, version: 0 }),
    );
    await useCollapseStore.persist.rehydrate();
    expect(useCollapseStore.getState().collapsed).toEqual({});
  });

  it('keys collapse on real route params: {product}.{section}.{module}', () => {
    render(
      <MemoryRouter initialEntries={['/gc/flow']}>
        <Routes>
          <Route
            path="/:product/:section"
            element={
              <ModuleCard title="CUMULATIVE DELTA" moduleId="delta">
                <div>module body</div>
              </ModuleCard>
            }
          />
        </Routes>
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByTitle('Collapse'));
    expect(useCollapseStore.getState().collapsed['gc.flow.delta']).toBe(true);
    expect(localStorage.getItem('booksmart.collapse')).toContain('gc.flow.delta');
  });
});
