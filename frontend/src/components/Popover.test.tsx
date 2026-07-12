import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { useRef, useState } from 'react';
import { Popover } from './Popover';

function Harness({ onClose }: { onClose?: () => void }) {
  const anchorRef = useRef<HTMLButtonElement>(null);
  const [open, setOpen] = useState(false);
  const close = () => {
    setOpen(false);
    onClose?.();
  };
  return (
    <div>
      <button
        ref={anchorRef}
        type="button"
        onClick={() => {
          setOpen((v) => !v);
        }}
      >
        trigger
      </button>
      <button type="button">outside</button>
      <Popover open={open} onClose={close} anchorRef={anchorRef} title="DEMO">
        <button type="button">first</button>
        <button type="button">last</button>
      </Popover>
    </div>
  );
}

function openPopover() {
  const trigger = screen.getByRole('button', { name: 'trigger' });
  trigger.focus(); // a real click focuses the trigger; jsdom's fireEvent does not
  fireEvent.click(trigger);
}

describe('Popover', () => {
  it('opens anchored with its title and focuses the first focusable', () => {
    render(<Harness />);
    openPopover();
    expect(screen.getByRole('dialog', { name: 'DEMO' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'first' })).toHaveFocus();
  });

  it('closes on Escape and restores focus to the anchor', () => {
    render(<Harness />);
    openPopover();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(screen.getByRole('button', { name: 'trigger' })).toHaveFocus();
  });

  it('closes on outside pointerdown but not on inside clicks', () => {
    const onClose = vi.fn();
    render(<Harness onClose={onClose} />);
    openPopover();
    fireEvent.pointerDown(screen.getByRole('button', { name: 'first' }));
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.pointerDown(screen.getByRole('button', { name: 'outside' }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('traps Tab focus inside the panel (wraps both directions)', () => {
    render(<Harness />);
    openPopover();
    const first = screen.getByRole('button', { name: 'first' });
    const last = screen.getByRole('button', { name: 'last' });
    last.focus();
    fireEvent.keyDown(document, { key: 'Tab' });
    expect(first).toHaveFocus();
    fireEvent.keyDown(document, { key: 'Tab', shiftKey: true });
    expect(last).toHaveFocus();
  });
});
