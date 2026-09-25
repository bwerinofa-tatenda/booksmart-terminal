# U02: P0a, the kit's configuration (one prefactor commit)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U02-p0a-config.md`.

**What and why.** Before any file moves, the configuration learns the kit's path. After this commit
the alias `@booksmart/kit/<path>` resolves to `frontend/packages/kit/src/<path>` in TypeScript, Vite,
Vitest and knip; Vitest runs two projects, `terminal` (`src/`) and `kit` (`packages/kit/src/`); and
ESLint refuses an import that crosses the boundary the wrong way. No file imports the alias yet, so
nothing changes behaviour. This is a **prefactor**.

The kit directory doesn't exist yet. Don't create it.

---

## Step P (prefactor): configuration only

#### P.1 EDIT `frontend/tsconfig.app.json`

```find
    "jsx": "react-jsx",
```

```replace
    "jsx": "react-jsx",
    "paths": { "@booksmart/kit/*": ["./packages/kit/src/*"] },
```

#### P.2 EDIT `frontend/vite.config.ts`

```find
  plugins: [react()],
  server: {
```

```replace
  plugins: [react()],
  resolve: {
    alias: { '@booksmart/kit': fileURLToPath(new URL('./packages/kit/src', import.meta.url)) },
  },
  server: {
```

#### P.3 EDIT `frontend/vitest.config.ts`

```find
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
```

```replace
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
```

#### P.4 EDIT `frontend/vitest.config.ts`

```find
  plugins: [react()],
  test: {
```

```replace
  plugins: [react()],
  resolve: {
    alias: { '@booksmart/kit': fileURLToPath(new URL('./packages/kit/src', import.meta.url)) },
  },
  test: {
```

#### P.5 EDIT `frontend/vitest.config.ts`

```find
    env: { VITE_USE_MOCK: 'true' },
  },
});
```

```replace
    env: { VITE_USE_MOCK: 'true' },
    // One project per root, each inheriting everything above. Scope a run with --project.
    projects: [
      { extends: true, test: { name: 'terminal', include: ['src/**/*.test.{ts,tsx}'] } },
      { extends: true, test: { name: 'kit', include: ['packages/kit/src/**/*.test.{ts,tsx}'] } },
    ],
  },
});
```

#### P.6 EDIT `frontend/eslint.config.js`

```find
  {
    files: ['scripts/**/*.mjs'],
```

```replace
  // The kit imports neither app, and the terminal reaches the kit only through its alias.
  {
    files: ['packages/kit/src/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': ['error', {
        patterns: [{ regex: '(^|/)(src|apps)/', message: 'The kit may not import an app (tasks/tower-plan.md, TD2).' }],
      }],
    },
  },
  {
    files: ['src/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': ['error', {
        patterns: [{
          regex: '(^|/)(apps|packages)/',
          message: 'The terminal imports the kit as @booksmart/kit/<path> and never imports Tower (tasks/tower-plan.md, TD2).',
        }],
      }],
    },
  },
  {
    files: ['scripts/**/*.mjs'],
```

#### P.7 EDIT `frontend/knip.json`

```find
  "project": ["src/**/*.{ts,tsx}", "scripts/**/*.mjs"],
```

```replace
  "project": ["src/**/*.{ts,tsx}", "packages/kit/src/**/*.{ts,tsx}", "scripts/**/*.mjs"],
  "paths": { "@booksmart/kit/*": ["packages/kit/src/*"] },
```

### Run step P

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U02-p0a-config.md P`
   - Expect: `APPLY P ok ops=7 files-written=5 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest src/app/router.test.tsx src/lib/historyRow.test.ts`
   - Expect: each file line carries the project label, `✓ |terminal| src/app/router.test.tsx` and
     `✓ |terminal| src/lib/historyRow.test.ts`; then `Test Files  2 passed (2)`,
     `Tests  11 passed (11)`, `CHECK vitest exit=0`.
3. `node tasks/tower-plan/check.mjs eslint eslint.config.js vite.config.ts vitest.config.ts src/app/router.tsx`
   - Expect: no problem lines, then `CHECK eslint exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U02-p0a-config.md P`
   - Expect: five `STAGED M` lines, then `COMMIT P ok sha=<sha> files=5`.

#### P COMMIT

```message
build(frontend): configure the shared kit before it moves

The alias @booksmart/kit/<path> now resolves to packages/kit/src in
TypeScript, Vite, Vitest and knip. Vitest runs a terminal project and
a kit project, and ESLint refuses an import from the kit into an app
or from the terminal into the kit by a relative path.

Nothing imports the alias yet. P0a of tasks/tower-plan.md.
```

---

Then write the report U00-rules.md asks for. The orchestrating session runs `npx tsc -b`, the full
suite with the title comparison, `npm run lint` and `npm run knip` after your commit.
