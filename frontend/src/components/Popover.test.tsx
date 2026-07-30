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

// Mirrors the overlay gear panel: a back button first, an edited field after it,
// and a parent that re-renders on every keystroke (the settings-store write).
function TypingHarness() {
  const anchorRef = useRef<HTMLButtonElement>(null);
  const [open, setOpen] = useState(false);
  const [size, setSize] = useState(0);
  return (
    <div>
      <button
        ref={anchorRef}
        type="button"
        onClick={() => {
          setOpen(true);
        }}
      >
        trigger
      </button>
      {/* a fresh arrow every render, exactly as ChartToolbar.tsx passes it */}
      <Popover
        open={open}
        onClose={() => {
          setOpen(false);
        }}
        anchorRef={anchorRef}
        title="DEMO"
      >
        <button type="button">back</button>
        <input
          aria-label="Min print size"
          type="number"
          value={size}
          onChange={(e) => {
            setSize(Number(e.target.value) || 0);
          }}
        />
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

  // The overlay gear panel writes to the settings store on every keystroke, which
  // re-renders ChartPage -> ChartToolbar -> a fresh `onClose` arrow
  // (ChartToolbar.tsx:130). If the focus effect is keyed on `onClose`, it re-runs
  // mid-edit and drags the caret to the panel's FIRST focusable -- the BACK button
  // -- so only one digit per click ever reaches the field.
  it('keeps focus in an edited field when onClose changes identity', () => {
    render(<TypingHarness />);
    openPopover();
    const field = screen.getByLabelText('Min print size');
    field.focus();
    expect(field).toHaveFocus();

    fireEvent.change(field, { target: { value: '1' } });
    expect(screen.getByRole('button', { name: 'back' })).not.toHaveFocus();
    expect(field).toHaveFocus();

    // ...so a second digit lands in the same field instead of needing a re-click.
    fireEvent.change(field, { target: { value: '12' } });
    expect(field).toHaveFocus();
    expect((field as HTMLInputElement).value).toBe('12');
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
