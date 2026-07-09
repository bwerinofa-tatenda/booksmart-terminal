import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'node:path'

// https://vite.dev/config/
// Note: vitest config lives in `vitest.config.ts` so we avoid the nested
// vite-in-vitest type-conflict that occurs when vitest bundles an older
// Vite than the host project uses.
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
})
