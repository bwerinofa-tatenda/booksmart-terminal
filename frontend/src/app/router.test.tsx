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
  it('renders the built intel section at /{product}/{section}', () => {
    // all six sections are now built (P9 wires intel — no placeholder sections remain).
    renderAt('/gc/intel');
    expect(screen.getByText('INTEL', { selector: '.strip .title' })).toBeInTheDocument();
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

  it('redirects the removed intel specialists detail to /gc/chart', () => {
    renderAt('/gc/intel/specialists');
    expect(document.querySelector('#chartbar')).not.toBeNull();
  });

  it('routes ES (registry-enabled 2026-07-20 — no D4 redirect)', () => {
    renderAt('/es/flow');
    expect(document.querySelector('#chartbar')).toBeNull(); // stays on the ES flow page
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
