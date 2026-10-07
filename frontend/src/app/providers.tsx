import { useEffect, useRef, useState, type ReactNode } from 'react';
import { useLocation, useParams } from 'react-router';
import { ToastProvider } from '../components/Toast';
import { useToast } from '../components/toastContext';
import { isSectionId, type SectionId } from './sections';
import { DEFAULT_PRODUCT, routeProduct } from '../products/registry';
import type { DataSource } from '../services/datasource/DataSource';
import { MockDataSource } from '../services/datasource/MockDataSource';
import { WebSocketDataSource } from '../services/datasource/WebSocketDataSource';
import { clearSession, currentValidToken } from '../services/auth/session';
import { MockOrchestrator } from '../services/mock/orchestrator';
import { SettingsSync } from '../services/settingsSync';
import { activeProductTopics, liveHeatRequested } from '../services/ws/topics';
import { heatMailboxes } from '../features/heatmap/heatMailboxes';
import { notifyTopics } from '../features/notify/rules';
import { tolerateTopicError } from '../services/ws/subscribeSafety';
import { useConnectionStore } from '../store/connection';
import { useNotificationsStore } from '../store/notifications';
import { initTheme } from '../theme/theme';
import { initUiScale } from '../theme/uiScale';
import { DataSourceContext } from './dataSourceContext';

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

  // Boot topic set = the CURRENT route's section (a direct `/gc/flow` load must arm the
  // flow topics, not a hardcoded 'chart', or the connect-only server replay culls
  // REGIME_UPDATE/SVI_ALERT/COB_SNAPSHOT forever). Captured at mount — the source is
  // created once; ProductProvider drives every later route change.
  const params = useParams();
  const bootSectionRef = useRef<SectionId | undefined>(
    isSectionId(params.section) ? params.section : undefined,
  );
  // Same capture-at-mount rule for the live column opt-in, with one extra
  // condition the section does not need. The boot connection is always the
  // DEFAULT product, so on `/nq/chart?heat=1` an unconditional opt-in asks GOLD
  // to walk its book twenty times a second for a page that renders NQ.
  // ProductProvider re-asserts the correct set an effect later, so the window is
  // short; short is not a property to rest on, because the correction is a
  // REPLACE and anything that delays it holds the wrong subscription open.
  const bootHeatRef = useRef(
    liveHeatRequested(useLocation().search) && routeProduct(params.product) === DEFAULT_PRODUCT,
  );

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
      // Server parity: the connect replay ALWAYS delivers the latest pre-close frame of
      // each latest-only type (seeds the late-subscriber cache). `?live=0` suppresses only
      // the ONGOING live stream (request/reply still answers) — a deterministic "market
      // closed" cold open for the flow last-info + overlay-hydrate headless gates.
      orch.replay();
      if (new URLSearchParams(window.location.search).get('live') !== '0') {
        orch.start();
        cleanups.push(() => orch.stop());
      }
      source = mockDs;
    } else {
      const token = currentValidToken() ?? undefined;
      source = new WebSocketDataSource({
        token,
        onUnauthorized: () => clearSession(),
        // The live heatmap column. The transport hands the bytes over
        // undecoded; the registry decodes and holds them for a render loop.
        onHeatFrame: (product, frame) => heatMailboxes.accept(product, frame),
      });
      cleanups.push(() => heatMailboxes.clear());
    }

    const sync = new SettingsSync(source, DEFAULT_PRODUCT, { mock, toast });
    cleanups.push(() => sync.stop());

    // Open the default active-product connection with the CURRENT route's topics
    // (§2.2.1). Expected rejections (unknown-topic fallback, transient disconnect) are
    // tolerated; anything unexpected is surfaced (never silently swallowed). P3's
    // ProductProvider then drives topics by route.
    // The notifier's topics go on the boot set too: the server replays only on
    // connect, filtered by the topics armed then.
    const bootTopics = activeProductTopics(bootSectionRef.current, {
      heat: bootHeatRef.current,
      extra: notifyTopics(useNotificationsStore.getState().settings, DEFAULT_PRODUCT),
    });
    void source.replaceTopics(DEFAULT_PRODUCT, bootTopics).catch(tolerateTopicError);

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
