import { useEffect, useMemo } from "react";
import type { ReactNode } from "react";
import { useStore } from "@/store";
import { DataSourceProvider } from "@/contexts/DataSourceContext";
import { WebSocketDataSource } from "@/services/data-source/WebSocketDataSource";
import { MockDataSource } from "@/services/data-source/MockDataSource";
import { MockOrchestrator } from "@/services/mocks/MockOrchestrator";
import { setDemoMode } from "@/services/mocks/demoMode";
import LoginScreen from "@/sections/settings/LoginScreen";

const WS_URL =
  (import.meta.env.VITE_WS_URL as string | undefined) ?? "ws://localhost:8765";

/**
 * VITE_USE_MOCK defaults to TRUE: the client ships an offline mock experience so
 * the UI is fully populated without a running backend (dev / demo). The real
 * auth-gated WebSocket path is used only when VITE_USE_MOCK is explicitly
 * "false" or "0". Read at render (not a module constant) so it is build-time
 * replaced in prod yet stub-able in tests.
 *
 * Note: mock mode uses fake LOCAL data and never connects to the real backend —
 * it has no security implication. The WebSocket server enforces auth regardless.
 */
function isMockEnabled(): boolean {
  const raw = import.meta.env.VITE_USE_MOCK as string | undefined;
  return raw === undefined || (raw !== "false" && raw !== "0");
}

/**
 * Auth gate. In mock mode (default) it bypasses login and serves a
 * `MockDataSource`. Otherwise it gates on a session token and constructs the
 * real `WebSocketDataSource` only once authed.
 */
export default function AuthGate({ children }: { children: ReactNode }) {
  if (isMockEnabled()) {
    return <MockGate>{children}</MockGate>;
  }
  return <AuthedGate>{children}</AuthedGate>;
}

/** Offline mock mode: no login, fake local data via the MockOrchestrator. */
function MockGate({ children }: { children: ReactNode }) {
  const setConnectionStatus = useStore((s) => s.setConnectionStatus);
  const dataSource = useMemo(() => new MockDataSource(), []);

  useEffect(() => {
    // VITE_MOCK_DEMO_MODE collapses the session-aware flow into a dense demo
    // cadence; must be set before the orchestrator starts so generators pick it
    // up on first tick.
    const demoRaw = import.meta.env.VITE_MOCK_DEMO_MODE as string | undefined;
    setDemoMode(demoRaw === "true" || demoRaw === "1");
    setConnectionStatus("connected");
    const orch = new MockOrchestrator(dataSource);
    orch.start();
    return () => {
      orch.stop();
      setDemoMode(false);
    };
  }, [dataSource, setConnectionStatus]);

  return (
    <DataSourceProvider dataSource={dataSource}>{children}</DataSourceProvider>
  );
}

/**
 * Real backend mode. Renders `LoginScreen` until a session token exists; only
 * THEN constructs the `WebSocketDataSource` (token-gated construction — never at
 * module load) with the token threaded into the worker's fresh per-connection
 * subprotocol array. A close-before-open (rejected upgrade) fires
 * `onUnauthorized` → logout → login screen, and the worker stops reconnecting.
 */
function AuthedGate({ children }: { children: ReactNode }) {
  const authStatus = useStore((s) => s.authStatus);
  const sessionToken = useStore((s) => s.sessionToken);
  const logout = useStore((s) => s.logout);
  const setConnectionStatus = useStore((s) => s.setConnectionStatus);

  const dataSource = useMemo<WebSocketDataSource | null>(() => {
    if (authStatus !== "authed" || !sessionToken) return null;
    return new WebSocketDataSource(WS_URL, {
      token: sessionToken,
      onStatusChange: setConnectionStatus,
      onUnauthorized: () => {
        logout();
      },
    });
    // logout/setConnectionStatus are stable zustand actions; keying on the
    // token is what determines a rebuild.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authStatus, sessionToken]);

  useEffect(() => {
    return () => {
      dataSource?.destroy();
    };
  }, [dataSource]);

  if (authStatus !== "authed" || !dataSource) {
    return <LoginScreen />;
  }

  return (
    <DataSourceProvider dataSource={dataSource}>{children}</DataSourceProvider>
  );
}
