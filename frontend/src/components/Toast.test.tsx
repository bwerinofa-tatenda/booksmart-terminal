import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { ToastProvider } from './Toast';
import { useToast } from './toastContext';

function Trigger({ msg }: { msg: string }) {
  const toast = useToast();
  return (
    <button
      type="button"
      onClick={() => {
        toast(msg);
      }}
    >
      fire
    </button>
  );
}

describe('Toast', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('shows the message with role=status and auto-dismisses', () => {
    render(
      <ToastProvider>
        <Trigger msg="Peek hidden" />
      </ToastProvider>,
    );
    const status = screen.getByRole('status');
    expect(status).not.toHaveClass('on');
    fireEvent.click(screen.getByRole('button', { name: 'fire' }));
    expect(status).toHaveTextContent('Peek hidden');
    expect(status).toHaveClass('on');
    act(() => {
      vi.advanceTimersByTime(2700);
    });
    expect(status).not.toHaveClass('on');
  });

  it('restarts the dismiss timer on consecutive toasts', () => {
    render(
      <ToastProvider>
        <Trigger msg="again" />
      </ToastProvider>,
    );
    fireEvent.click(screen.getByRole('button', { name: 'fire' }));
    act(() => {
      vi.advanceTimersByTime(2000);
    });
    fireEvent.click(screen.getByRole('button', { name: 'fire' }));
    act(() => {
      vi.advanceTimersByTime(2000);
    });
    expect(screen.getByRole('status')).toHaveClass('on');
    act(() => {
      vi.advanceTimersByTime(700);
    });
    expect(screen.getByRole('status')).not.toHaveClass('on');
  });
});
