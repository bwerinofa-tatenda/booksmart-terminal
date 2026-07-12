// Separate from vite.config.ts on purpose (v1 lesson: Vite/Vitest type conflict —
// vitest pins its own nested vite; sharing one config file cross-contaminates types).
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    restoreMocks: true,
  },
});
