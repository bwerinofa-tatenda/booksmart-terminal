import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// App version surfaced in Settings › Diagnostics (§5 P3). Read from package.json
// so the build stamps a single source of truth.
const pkg = JSON.parse(
  readFileSync(fileURLToPath(new URL('./package.json', import.meta.url)), 'utf8'),
) as { version: string }

// https://vite.dev/config/
export default defineConfig({
  define: {
    __APP_VERSION__: JSON.stringify(pkg.version),
  },
  plugins: [react()],
  server: {
    // Dev-only. The WS server enforces an Origin allowlist at the handshake
    // (`websocket/server.py`, WS_AUTH_ALLOWED_ORIGINS) and the dev origin is not
    // on it, so a direct wss:// connect from :5173 is 403'd before auth. Proxying
    // rewrites Origin to the deployed one and keeps the socket same-origin, which
    // also sidesteps Caddy's internal CA. `secure: false` because Node does not
    // read the Windows cert store that already trusts it.
    proxy: {
      '/ws': {
        target: 'https://localhost',
        ws: true,
        changeOrigin: true,
        secure: false,
        headers: { Origin: 'https://localhost' },
      },
    },
  },
})
