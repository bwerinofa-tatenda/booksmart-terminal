import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Seg } from './Seg';

const OPTIONS = [
  { value: 'zoom', label: 'ZOOM' },
  { value: 'pan', label: 'PAN TIME' },
  { value: 'off', label: 'OFF', disabled: true },
] as const;

describe('Seg', () => {
  it('marks the active option with aria-pressed', () => {
    render(<Seg ariaLabel="Wheel" options={OPTIONS} value="zoom" onChange={() => undefined} />);
    expect(screen.getByRole('button', { name: 'ZOOM' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: 'PAN TIME' })).toHaveAttribute('aria-pressed', 'false');
  });

  it('fires onChange with the picked value', () => {
    const onChange = vi.fn();
    render(<Seg ariaLabel="Wheel" options={OPTIONS} value="zoom" onChange={onChange} />);
    fireEvent.click(screen.getByRole('button', { name: 'PAN TIME' }));
    expect(onChange).toHaveBeenCalledWith('pan');
  });

  it('does not fire for disabled options', () => {
    const onChange = vi.fn();
    render(<Seg ariaLabel="Wheel" options={OPTIONS} value="zoom" onChange={onChange} />);
    fireEvent.click(screen.getByRole('button', { name: 'OFF' }));
    expect(onChange).not.toHaveBeenCalled();
  });

  it('exposes the group label', () => {
    render(<Seg ariaLabel="Wheel" options={OPTIONS} value={null} onChange={() => undefined} />);
    expect(screen.getByRole('group', { name: 'Wheel' })).toBeInTheDocument();
  });
});
