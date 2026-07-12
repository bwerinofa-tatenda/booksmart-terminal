import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Chip } from './Chip';

describe('Chip', () => {
  it('renders key label and value', () => {
    render(<Chip k="Δ">+1.24k</Chip>);
    expect(screen.getByText('Δ')).toBeInTheDocument();
    expect(screen.getByText('+1.24k')).toBeInTheDocument();
  });

  it('is a span when non-interactive and a button when interactive', () => {
    const { rerender } = render(<Chip>static</Chip>);
    expect(screen.getByText('static').closest('button')).toBeNull();
    rerender(<Chip onClick={() => undefined}>clicky</Chip>);
    expect(screen.getByRole('button', { name: 'clicky' })).toBeInTheDocument();
  });

  it('calls onClick', () => {
    const onClick = vi.fn();
    render(<Chip onClick={onClick}>go</Chip>);
    fireEvent.click(screen.getByRole('button', { name: 'go' }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it('scrolls the goto target into view', () => {
    const target = document.createElement('div');
    target.id = 'm-delta';
    document.body.appendChild(target);
    const spy = vi.spyOn(target, 'scrollIntoView');
    render(<Chip goto="m-delta">Δ chip</Chip>);
    fireEvent.click(screen.getByRole('button', { name: 'Δ chip' }));
    expect(spy).toHaveBeenCalledWith({ behavior: 'smooth', block: 'center' });
    target.remove();
  });
});
