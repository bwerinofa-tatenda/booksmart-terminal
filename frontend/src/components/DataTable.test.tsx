import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { DataTable } from './DataTable';

const COLUMNS = [
  { key: 'tf', label: 'TF' },
  { key: 'delta', label: 'Δ' },
  { key: 'note', label: 'NOTE', align: 'left' },
] as const;

const ROWS = [
  { tf: '5m', delta: '+312', note: 'a' },
  { tf: '30m', delta: '+1,240', note: 'b' },
];

describe('DataTable', () => {
  it('renders headers and cells', () => {
    render(<DataTable columns={COLUMNS} rows={ROWS} />);
    expect(screen.getByRole('columnheader', { name: 'TF' })).toBeInTheDocument();
    expect(screen.getByText('+1,240')).toBeInTheDocument();
    expect(screen.getAllByRole('row')).toHaveLength(3);
  });

  it('applies explicit align overrides as classes', () => {
    render(<DataTable columns={COLUMNS} rows={ROWS} />);
    expect(screen.getByText('a')).toHaveClass('ta-l');
    // default columns carry no alignment class — CSS handles first-left/rest-right
    expect(screen.getByText('+312')).not.toHaveClass('ta-l', 'ta-r');
  });

  it('uses the rowKey callback', () => {
    render(<DataTable columns={COLUMNS} rows={ROWS} rowKey={(r) => String(r.tf)} />);
    expect(screen.getAllByRole('row')).toHaveLength(3);
  });

  it('renders an explicitly right-aligned FIRST column with the ta-r class', () => {
    // CSS pairs this with element-qualified `.dtable td.ta-r` (placed after the
    // `:first-child` left-align default) so the override wins in the cascade.
    const cols = [
      { key: 'delta', label: 'Δ', align: 'right' },
      { key: 'tf', label: 'TF' },
    ] as const;
    render(<DataTable columns={cols} rows={[{ delta: '+312', tf: '5m' }]} />);
    expect(screen.getByText('+312')).toHaveClass('ta-r');
    expect(screen.getByRole('columnheader', { name: 'Δ' })).toHaveClass('ta-r');
  });
});
