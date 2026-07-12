import { useEffect, type ReactNode } from 'react';
import { ToastProvider } from '../components/Toast';
import { initTheme } from '../theme/theme';

/** Boots the theme runtime (attributes + media/observer sync). StrictMode-safe:
 *  initTheme returns a full cleanup, so double-mount is a no-op. */
function ThemeBoot({ children }: { children: ReactNode }) {
  useEffect(() => initTheme(), []);
  return children;
}

/** App-wide providers (P0: theme + toast; data source / product land in P2/P3). */
export function Providers({ children }: { children: ReactNode }) {
  return (
    <ThemeBoot>
      <ToastProvider>{children}</ToastProvider>
    </ThemeBoot>
  );
}
