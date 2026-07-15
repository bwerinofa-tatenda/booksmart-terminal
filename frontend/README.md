# BookSmart Terminal — frontend v2

Six-section trading terminal SPA (React 19 + TypeScript strict + Vite 8).
Architecture/behavior authority: `../frontend-v2-sprint-plan.md`.
Appearance authority: `../docs/frontend-v2-mockup.html`.

## Scripts

- `npm run dev` — dev server (kitchen sink at `/dev/kitchen-sink`, dev-only)
- `npm run build` — typecheck (`tsc -b`) + production bundle
- `npm run lint` — eslint 9 flat (typescript-eslint strict + react-hooks + react-refresh)
- `npm run test -- --run` — vitest + Testing Library (jsdom)
- `npm run knip` — dead-code/dep audit
- `npm run headless` — headless Chromium gate: zero console errors, both-theme
  screenshots to `.artifacts/` (env: `HEADLESS_PATH`, `HEADLESS_NAME`, `HEADLESS_PORT`;
  browsers live at `D:/pw-browsers` via `PLAYWRIGHT_BROWSERS_PATH`)
