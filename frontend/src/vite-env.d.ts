/// <reference types="vite/client" />

// Typed build-time env (D24 mock seam + §2.4 dev WS override). Only VITE_-prefixed
// vars are exposed to client code.
interface ImportMetaEnv {
  /** `"true"` swaps the WebSocket data source for the offline MockDataSource (D24). */
  readonly VITE_USE_MOCK?: string;
  /** Dev override for the active product's WS URL (default `ws://localhost:8765`). */
  readonly VITE_WS_URL?: string;
  /** `"true"` (mock only) enables scripted demo drama; ignored in production. */
  readonly VITE_MOCK_DEMO_MODE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

/** App version (vite `define` from package.json) — shown in Settings › Diagnostics. */
declare const __APP_VERSION__: string;
