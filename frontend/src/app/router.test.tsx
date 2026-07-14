import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { AppRoutes } from './router';

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

describe('router (D3)', () => {
  it('renders a placeholder section page at /{product}/{section}', () => {
    // options is still an unbuilt placeholder (chart/flow/orderflow/structure are built)
    renderAt('/gc/options');
    expect(screen.getByText('OPTIONS', { selector: '.empty h3' })).toBeInTheDocument();
  });

  it('redirects unknown paths to /gc/chart', () => {
    renderAt('/nope/xyz');
    // landed on the chart page (its toolbar renders; chart has no placeholder)
    expect(document.querySelector('#chartbar')).not.toBeNull();
  });

  it('redirects unknown sections to /gc/chart', () => {
    renderAt('/gc/unknown');
    expect(document.querySelector('#chartbar')).not.toBeNull();
  });

  it('redirects disabled products (D4: not routable)', () => {
    renderAt('/es/flow');
    expect(document.querySelector('#chartbar')).not.toBeNull();
  });

  it('renders the shell rail with all six sections', () => {
    renderAt('/gc/chart');
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']) {
      expect(nav).toHaveTextContent(label);
    }
  });

  it('marks the active rail item', () => {
    renderAt('/gc/options');
    const link = screen.getByRole('link', { name: /OPTIONS/ });
    expect(link.className).toContain('active');
  });
});
