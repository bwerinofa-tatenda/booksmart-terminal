import { useEffect, useState, type ReactNode } from 'react';
import { ToastProvider } from '../components/Toast';
import { useToast } from '../components/toastContext';
import type { ProductId } from '../products/registry';
import type { DataSource } from '../services/datasource/DataSource';
import { MockDataSource } from '../services/datasource/MockDataSource';
import { WebSocketDataSource } from '../services/datasource/WebSocketDataSource';
import { clearSession, currentValidToken } from '../services/auth/session';
import { MockOrchestrator } from '../services/mock/orchestrator';
import { SettingsSync } from '../services/settingsSync';
import { topicsForSection } from '../services/ws/topics';
import { tolerateTopicError } from '../services/ws/subscribeSafety';
import { useConnectionStore } from '../store/connection';
import { initTheme } from '../theme/theme';
import { initUiScale } from '../theme/uiScale';
import { DataSourceContext } from './dataSourceContext';

/** Default active product for the P2 connection bootstrap (P3 drives it by route). */
const DEFAULT_PRODUCT: ProductId = 'gc';

/** Boots the theme + UI-scale runtimes (attributes + media/observer sync). StrictMode-safe. */
function ThemeBoot({ children }: { children: ReactNode }) {
  useEffect(() => {
    const stopTheme = initTheme();
    const stopScale = initUiScale();
    return () => {
      stopTheme();
      stopScale();
    };
  }, []);
  return children;
}

/** App-wide providers: theme + toast (global; auth gate + data source nest inside). */
export function Providers({ children }: { children: ReactNode }) {
  return (
    <ThemeBoot>
      <ToastProvider>{children}</ToastProvider>
    </ThemeBoot>
  );
}

/**
 * Creates the active DataSource (mock or live), opens the default product
 * connection, and runs settings sync. StrictMode-safe: the source is created and
 * destroyed inside the effect, so the dev double-mount leaves exactly one live
 * source.
 */
export function DataSourceProvider({ children }: { children: ReactNode }) {
  const toast = useToast();
  const [ds, setDs] = useState<DataSource | null>(null);

  useEffect(() => {
    const mock = import.meta.env.VITE_USE_MOCK === 'true';
    const cleanups: (() => void)[] = [];
    let source: DataSource;

    if (mock) {
      const mockDs = new MockDataSource({
        onSnapshot: (p, s) => useConnectionStore.getState().setSnapshot(p, s),
      });
      const orch = new MockOrchestrator(mockDs, {
        demo: import.meta.env.VITE_MOCK_DEMO_MODE === 'true',
      });
      // `?live=0` suppresses the live event stream (request/reply still answers) — a
      // deterministic "market closed" cold open for the overlay-hydrate headless gate.
      if (new URLSearchParams(window.location.search).get('live') !== '0') {
        orch.start();
        cleanups.push(() => orch.stop());
      }
      source = mockDs;
    } else {
      const token = currentValidToken() ?? undefined;
      source = new WebSocketDataSource({ token, onUnauthorized: () => clearSession() });
    }

    const sync = new SettingsSync(source, DEFAULT_PRODUCT, { mock, toast });
    cleanups.push(() => sync.stop());

    // Open the default active-product connection with its route topics (§2.2.1).
    // Expected rejections (unknown-topic fallback, transient disconnect) are
    // tolerated; anything unexpected is surfaced (never silently swallowed).
    // P3's ProductProvider then drives topics by route.
    void source.replaceTopics(DEFAULT_PRODUCT, topicsForSection('chart')).catch(tolerateTopicError);

    if (mock) {
      void sync.hydrate();
      sync.start();
    } else {
      // Server settings hydrate once, after the first authenticated connect.
      let hydrated = false;
      const unsub = useConnectionStore.subscribe((state) => {
        if (!hydrated && state.byProduct[DEFAULT_PRODUCT]?.state === 'connected') {
          hydrated = true;
          void sync.hydrate().then(() => sync.start());
        }
      });
      cleanups.push(unsub);
    }

    // Canonical create-external-resource-in-effect pattern: the source owns
    // workers/timers with cleanup, so it must be created here (not in a
    // StrictMode-double-invoked useState initializer) and exposed via state.
    // This is a single one-time null→source transition, not a cascading loop.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setDs(source);
    return () => {
      for (const c of cleanups) c();
      source.destroy();
      setDs(null);
    };
  }, [toast]);

  useEffect(() => {
    if (ds) document.documentElement.dataset.appReady = 'true';
    return () => {
      delete document.documentElement.dataset.appReady;
    };
  }, [ds]);

  if (!ds) return <div className="ds-boot" aria-hidden="true" />;
  return <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>;
}
