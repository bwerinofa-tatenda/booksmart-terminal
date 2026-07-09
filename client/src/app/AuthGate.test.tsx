import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";

// The DataSource construction is the thing under test (it must be token-gated),
// so we mock the module and count constructions.
const ctorSpy = vi.fn();
vi.mock("@/services/data-source/WebSocketDataSource", () => ({
  WebSocketDataSource: class {
    constructor(...args: unknown[]) {
      ctorSpy(...args);
    }
    destroy() {}
  },
}));

// MockGate (mock mode) spins a MockOrchestrator; stub it so the test doesn't
// start real timers/generators.
vi.mock("@/services/mocks/MockOrchestrator", () => ({
  MockOrchestrator: class {
    constructor(_ds: unknown) {}
    start() {}
    stop() {}
  },
}));

// LoginScreen pulls in the login() WS helper; render a trivial stand-in so the
// test stays focused on the gate (and never opens a real socket).
vi.mock("@/sections/settings/LoginScreen", () => ({
  default: () => <div data-testid="login-screen">login</div>,
}));

import AuthGate from "./AuthGate";
import { useStore } from "@/store";

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  // Default these tests to the REAL backend (auth) path; the mock-mode test
  // overrides this. isMockEnabled() reads VITE_USE_MOCK at render, so stubEnv
  // takes effect.
  vi.stubEnv("VITE_USE_MOCK", "false");
  sessionStorage.clear();
  ctorSpy.mockClear();
  useStore.setState({ authStatus: "anon", sessionToken: null });
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.unstubAllEnvs();
});

function render() {
  act(() => {
    root.render(
      <AuthGate>
        <div data-testid="app-shell">app</div>
      </AuthGate>,
    );
  });
}

describe("AuthGate (real-backend mode)", () => {
  it("renders the login screen when anon and constructs no DataSource", () => {
    render();
    expect(container.querySelector('[data-testid="login-screen"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="app-shell"]')).toBeNull();
    expect(ctorSpy).not.toHaveBeenCalled();
  });

  it("renders the app and constructs the DataSource with the token once authed", () => {
    render();
    expect(ctorSpy).not.toHaveBeenCalled();

    act(() => {
      useStore.setState({ authStatus: "authed", sessionToken: "tok-xyz" });
    });

    expect(container.querySelector('[data-testid="app-shell"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="login-screen"]')).toBeNull();
    expect(ctorSpy).toHaveBeenCalledTimes(1);
    // Token threaded into the DataSource options.
    const opts = ctorSpy.mock.calls[0][1] as { token?: string };
    expect(opts.token).toBe("tok-xyz");
  });

  it("returns to login after logout (token expiry path)", () => {
    useStore.setState({ authStatus: "authed", sessionToken: "tok-1" });
    render();
    expect(container.querySelector('[data-testid="app-shell"]')).not.toBeNull();

    act(() => {
      useStore.getState().logout();
    });

    expect(container.querySelector('[data-testid="login-screen"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="app-shell"]')).toBeNull();
  });
});

describe("AuthGate (mock mode)", () => {
  it("bypasses login and serves children without a real WebSocket when VITE_USE_MOCK is on", () => {
    vi.stubEnv("VITE_USE_MOCK", "true");
    // Even while anon, mock mode must render the app (offline demo).
    useStore.setState({ authStatus: "anon", sessionToken: null });
    render();

    expect(container.querySelector('[data-testid="app-shell"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="login-screen"]')).toBeNull();
    // No real backend connection is ever constructed in mock mode.
    expect(ctorSpy).not.toHaveBeenCalled();
  });
});
