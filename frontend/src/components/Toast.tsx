import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { ToastContext } from './toastContext';
import './Toast.css';

const TOAST_MS = 2600;

/** Toast host (§3.3): one transient message, bottom-center, role="status". */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [message, setMessage] = useState('');
  const [on, setOn] = useState(false);
  const timer = useRef<number | undefined>(undefined);

  const show = useCallback((msg: string) => {
    setMessage(msg);
    setOn(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => {
      setOn(false);
    }, TOAST_MS);
  }, []);

  useEffect(
    () => () => {
      window.clearTimeout(timer.current);
    },
    [],
  );

  return (
    <ToastContext.Provider value={show}>
      {children}
      <div className={`toast${on ? ' on' : ''}`} role="status">
        {message}
      </div>
    </ToastContext.Provider>
  );
}
