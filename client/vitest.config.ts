import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import path from 'node:path'

// Separate from vite.config.ts: vitest bundles an older Vite whose Plugin
// type disagrees with Vite 8's rolldown-based type surface. By defining
// the test config here with vitest's own `defineConfig`, we avoid the
// cross-vite type conflict on plugin arrays.
export default defineConfig({
  plugins: [react() as unknown as never],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['src/test-setup.ts'],
    include: ['src/**/*.test.{ts,tsx}'],
    // Hard cap so a runaway render loop can't hang CI.
    testTimeout: 10_000,
  },
})
