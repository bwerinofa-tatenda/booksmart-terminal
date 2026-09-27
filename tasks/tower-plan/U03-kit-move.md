# U03: the kit move (P0, seven prefactor commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U03-kit-move.md`.

**What and why.** Tower shares 76 source files and 34 test files with the terminal. This unit
moves them from `frontend/src` into the kit at `frontend/packages/kit/src`, in six layers, one
commit per layer, so each commit builds and passes on its own. A layer holds only files whose kit
imports moved in an earlier layer. The seventh commit repoints the paths `frontend/DESIGN.md`
cites.

The script `tasks/tower-plan/kit-move.mjs` does each move. It runs `git mv` for every file of the
layer (the list is `tasks/tower-plan/kit-manifest.json`), then rewrites every import that points at
a moved file: a kit file imports another kit file by a relative path, and a terminal file imports a
kit file as `@booksmart/kit/<path>`. It stages what it changed and ends by resolving every import
in the tree (`VERIFY ... unresolved=0 boundary=0`). Nothing changes behaviour and no assertion
changes: every step is a **prefactor**.

Two layers carry extra edits the script can't make, as steps `L0x` and `L2x`. Apply each right
after its layer's move, before that layer's checks and commit.

Baseline before you start: `git log --oneline -1` shows the commit the orchestrator named (U02's
commit), and `git status --short` prints nothing.

Every count below was measured on a copy of the tree at `6671fc1f` plus U01 and U02. The first
command of each layer is a dry run that writes nothing. If its last line differs from the Expect,
the tree under you changed since the counts were measured: STOP there, before anything moves.

---

## Step L0 (prefactor): the leaf files, the test setup and the theme stylesheets

1. `node tasks/tower-plan/kit-move.mjs L0 --dry-run`
   - Expect, as the last line: `KIT-MOVE L0 DRY-RUN moved=29 files-edited=175 specifiers=295`.
2. `node tasks/tower-plan/kit-move.mjs L0`
   - Expect, as the last two lines: `KIT-MOVE L0 moved=29 files-edited=175 specifiers=295`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U03-kit-move.md L0x`
   - Expect: ten `OP L0x.<n>` lines, then `APPLY L0x ok ops=10 files-written=6 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/lib/historyRow.test.ts packages/kit/src/products/format.test.ts packages/kit/src/services/ws/backoff.test.ts packages/kit/src/services/ws/codec.test.ts packages/kit/src/services/ws/protocol.test.ts packages/kit/src/services/ws/reconnectPolicy.test.ts packages/kit/src/services/ws/rpc.test.ts packages/kit/src/theme/tokens.cssContract.test.ts src/theme/uiScale.cssContract.test.ts src/products/quote.test.ts`
   - Expect: `Test Files  10 passed (10)`, `Tests  93 passed (93)`, `CHECK vitest exit=0`. The eight
     kit files print `|kit|` and the two `src/` files print `|terminal|`. Measured 7,912 ms.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src src/theme/uiScale.cssContract.test.ts`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured 3,524 ms.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L0`
   - Expect: 209 `STAGED` lines (29 renames `R`, one add `A` for `frontend/tsconfig.kit.json`, 179
     modifies `M`), then `COMMIT L0 ok sha=<sha> files=209`. The hooks take about 11 s here.

### Step L0x: what the script can't move

The test setup file moves in L0, so Vitest and the terminal's TypeScript program must be told where
it went. The kit gets its own TypeScript program so a kit file nobody imports is still checked. Two
contract tests read `tokens.css` by path.

#### L0x.1 EDIT `frontend/vitest.config.ts`

```find
    setupFiles: ['./src/test/setup.ts'],
```

```replace
    setupFiles: ['./packages/kit/src/test/setup.ts'],
```

#### L0x.2 EDIT `frontend/tsconfig.app.json`

```find
  "include": ["src"]
```

```replace
  "include": ["src", "packages/kit/src/test/setup.ts"]
```

#### L0x.3 CREATE `frontend/tsconfig.kit.json`

```file
{
  "compilerOptions": {
    "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.kit.tsbuildinfo",
    "target": "es2023",
    "lib": ["ES2023", "DOM"],
    "module": "esnext",
    "types": ["vite/client"],
    "allowArbitraryExtensions": true,
    "skipLibCheck": true,

    /* Bundler mode */
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "verbatimModuleSyntax": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",

    /* Linting */
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "erasableSyntaxOnly": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["packages/kit/src"]
}
```

#### L0x.4 EDIT `frontend/tsconfig.json`

```find
    { "path": "./tsconfig.app.json" },
```

```replace
    { "path": "./tsconfig.app.json" },
    { "path": "./tsconfig.kit.json" },
```

#### L0x.5 EDIT `frontend/packages/kit/src/theme/tokens.cssContract.test.ts`

```find
const TOKENS = join(process.cwd(), 'src', 'theme', 'tokens.css');
```

```replace
const TOKENS = join(process.cwd(), 'packages', 'kit', 'src', 'theme', 'tokens.css');
```

#### L0x.6 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
 * This is the enforcement. Every px font-size under `src/` must be listed below with the
 * reason it sits outside the scale on purpose. A new one fails this test, and the fix is
 * either `rem` or an entry here saying why not.
```

```replace
 * This is the enforcement. Every px font-size under `src/` and `packages/kit/src/` must be
 * listed below with the reason it sits outside the scale on purpose. A new one fails this
 * test, and the fix is either `rem` or an entry here saying why not.
```

#### L0x.7 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
const SRC = join(process.cwd(), 'src');

/** px font-sizes that are deliberately outside the UI scale, as `<file> :: <selector>`. */
```

```replace
const SRC = join(process.cwd(), 'src');
const KIT_SRC = join(process.cwd(), 'packages', 'kit', 'src');
/** The trees the sweep walks: the terminal and the shared kit. */
const CSS_ROOTS = [SRC, KIT_SRC];

/** px font-sizes that are deliberately outside the UI scale, as `<file> :: <selector>`, the
 *  file relative to the root it sits under. */
```

#### L0x.8 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
/** Every `.css` under `src/`. */
```

```replace
/** Every `.css` under `dir`. */
```

#### L0x.9 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
  const css = readFileSync(join(SRC, 'theme', 'tokens.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
```

```replace
  const css = readFileSync(join(KIT_SRC, 'theme', 'tokens.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
```

#### L0x.10 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
    const offenders = cssFiles(SRC).flatMap((file) => {
      const rel = relative(SRC, file).split(sep).join('/');
      return rules(readFileSync(file, 'utf8'))
        .filter((r) => PX_FONT.test(r.body))
        .map((r) => `${rel} :: ${r.selector}`);
    });
```

```replace
    const offenders = CSS_ROOTS.flatMap((root) =>
      cssFiles(root).flatMap((file) => {
        const rel = relative(root, file).split(sep).join('/');
        return rules(readFileSync(file, 'utf8'))
          .filter((r) => PX_FONT.test(r.body))
          .map((r) => `${rel} :: ${r.selector}`);
      }),
    );
```

#### L0 COMMIT

```message
refactor(frontend): move kit layer L0 into packages/kit

The leaf files Tower shares with the terminal move to packages/kit/src:
the guards, the history row helpers, the product registry and format,
the socket codec, protocol, backoff and rpc, the auth, collapse, theme
and ui stores, the hello and history types, the test setup, and the
two theme stylesheets. Terminal imports now name @booksmart/kit/<path>.

The kit gets its own TypeScript program, Vitest loads the setup file
from its new place, and the two stylesheet contract tests read and
sweep the kit's CSS as well as the terminal's. No assertion changes.
L0 of tasks/tower-plan.md, P0.
```

---

## Step L1 (prefactor): components, stores and theme code on top of L0

1. `node tasks/tower-plan/kit-move.mjs L1 --dry-run`
   - Expect, as the last line: `KIT-MOVE L1 DRY-RUN moved=36 files-edited=179 specifiers=262`.
2. `node tasks/tower-plan/kit-move.mjs L1`
   - Expect, as the last two lines: `KIT-MOVE L1 moved=36 files-edited=179 specifiers=262`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/components/Badge.test.tsx packages/kit/src/components/Chip.test.tsx packages/kit/src/components/ModuleCard.test.tsx packages/kit/src/components/Seg.test.tsx packages/kit/src/components/Toast.test.tsx packages/kit/src/signals/signalReducer.test.ts packages/kit/src/products/tradingDay.test.ts`
   - Expect: `Test Files  7 passed (7)`, `Tests  49 passed (49)`, `CHECK vitest exit=0`. Measured
     4,611 ms.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/auth/session.test.ts packages/kit/src/services/mock/placement.coherence.test.ts packages/kit/src/services/ws/subscribeSafety.test.ts packages/kit/src/store/staleness.test.ts packages/kit/src/theme/theme.test.ts packages/kit/src/theme/uiScale.test.ts src/theme/uiScale.cssContract.test.ts`
   - Expect: `Test Files  7 passed (7)`, `Tests  44 passed (44)`, `CHECK vitest exit=0`. Measured
     4,658 ms.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured 3,142 ms.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L1`
   - Expect: 192 `STAGED` lines (36 renames `R`, 156 modifies `M`), then
     `COMMIT L1 ok sha=<sha> files=192`.

#### L1 COMMIT

```message
refactor(frontend): move kit layer L1 into packages/kit

Badge, Chip, ModuleCard, Seg and Toast move with their stylesheets,
with the trading day, the login and session services, the mock
placement and signal ids, the subscribe guard, the overlay, signal
and staleness stores, the theme and ui scale code, and the event
types. The signal reducer test moves to packages/kit/src/signals.

L1 of tasks/tower-plan.md, P0. No assertion changes.
```

---

## Step L2 (prefactor): the data-source contract, the signal card and the guards

1. `node tasks/tower-plan/kit-move.mjs L2 --dry-run`
   - Expect, as the last line: `KIT-MOVE L2 DRY-RUN moved=16 files-edited=120 specifiers=175`.
2. `node tasks/tower-plan/kit-move.mjs L2`
   - Expect, as the last two lines: `KIT-MOVE L2 moved=16 files-edited=120 specifiers=175`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U03-kit-move.md L2x`
   - Expect: `OP L2x.1 EDIT ...`, then `APPLY L2x ok ops=1 files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/components/EmptyState.test.tsx packages/kit/src/components/RangePicker.test.tsx packages/kit/src/services/mock/cobParity.test.ts packages/kit/src/shell/authMessages.test.ts src/theme/uiScale.cssContract.test.ts`
   - Expect: `Test Files  5 passed (5)`, `Tests  19 passed (19)`, `CHECK vitest exit=0`. Measured
     5,167 ms.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src`
   - Expect exactly one problem, the one the terminal already had before this unit (the
     orchestrating session tracks it): a path line ending `packages\kit\src\components\RangePicker.tsx`
     (or with `/`), then `20:17  error  Fast refresh only works when a file only exports
     components. ...  react-refresh/only-export-components`, then `✖ 1 problem (1 error, 0
     warnings)`, then `CHECK eslint exit=1`. Any other problem line is a STOP. Measured 3,557 ms.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L2`
   - Expect: 124 `STAGED` lines (16 renames `R`, 108 modifies `M`), then
     `COMMIT L2 ok sha=<sha> files=124`.

### Step L2x: the parity test finds the Python serializer by a relative path

`cobParity.test.ts` reads `src/booksmart/websocket/serializers.py` relative to its own directory.
It now sits two directories deeper, so the path gains two `../`.

#### L2x.1 EDIT `frontend/packages/kit/src/services/mock/cobParity.test.ts`

```find
  '../../../../src/booksmart/websocket/serializers.py',
```

```replace
  '../../../../../../src/booksmart/websocket/serializers.py',
```

#### L2 COMMIT

```message
refactor(frontend): move kit layer L2 into packages/kit

EmptyState and RangePicker move with their stylesheets, with the
signal card, the product context, the DataSource contract, the mock
event fixtures, the latest-frame cache, the topic helpers, the auth
messages and the wire guards. The COB parity test reads the Python
serializer two directories further up, since it now sits deeper.

L2 of tasks/tower-plan.md, P0. No assertion changes.
```

---

## Step L3 (prefactor): the connection manager and its worker

1. `node tasks/tower-plan/kit-move.mjs L3 --dry-run`
   - Expect, as the last line: `KIT-MOVE L3 DRY-RUN moved=9 files-edited=75 specifiers=113`.
2. `node tasks/tower-plan/kit-move.mjs L3`
   - Expect, as the last two lines: `KIT-MOVE L3 moved=9 files-edited=75 specifiers=113`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts packages/kit/src/types/guards.test.ts`
   - Expect: `Test Files  2 passed (2)`, `Tests  95 passed (95)`, `CHECK vitest exit=0`. Measured
     3,544 ms.
4. `node tasks/tower-plan/check.mjs eslint packages/kit/src`
   - Expect: the same single RangePicker problem as L2 step 5, then `CHECK eslint exit=1`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L3`
   - Expect: 75 `STAGED` lines (9 renames `R`, 66 modifies `M`), then
     `COMMIT L3 ok sha=<sha> files=75`.

#### L3 COMMIT

```message
refactor(frontend): move kit layer L3 into packages/kit

The data source context, the connection manager with the worker it
starts by URL, the connection store, and the mock bars, degraded
fixtures and history move. The contract fixture test and the guard
tests move with them.

L3 of tasks/tower-plan.md, P0. No assertion changes.
```

---

## Step L4 (prefactor): the data sources, the login screen and the shell harness

1. `node tasks/tower-plan/kit-move.mjs L4 --dry-run`
   - Expect, as the last line: `KIT-MOVE L4 DRY-RUN moved=11 files-edited=79 specifiers=119`.
2. `node tasks/tower-plan/kit-move.mjs L4`
   - Expect, as the last two lines: `KIT-MOVE L4 moved=11 files-edited=79 specifiers=119`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/datasource/MockDataSource.test.ts packages/kit/src/services/datasource/connectionGate.test.ts packages/kit/src/services/ws/ConnectionManager.test.ts packages/kit/src/shell/useMarketState.test.tsx src/theme/uiScale.cssContract.test.ts src/app/providers.test.tsx`
   - Expect: `Test Files  6 passed (6)`, `Tests  57 passed (57)`, `CHECK vitest exit=0`. Measured
     10,496 ms.
4. `node tasks/tower-plan/check.mjs eslint packages/kit/src`
   - Expect: the same single RangePicker problem as L2 step 5, then `CHECK eslint exit=1`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L4`
   - Expect: 81 `STAGED` lines (11 renames `R`, 70 modifies `M`), then
     `COMMIT L4 ok sha=<sha> files=81`.

#### L4 COMMIT

```message
refactor(frontend): move kit layer L4 into packages/kit

The mock and WebSocket data sources, the connection gate, the login
screen with its stylesheet, the market state hook and the shell test
harness move, with their tests.

L4 of tasks/tower-plan.md, P0. No assertion changes.
```

---

## Step L5 (prefactor): the auth gate, the signal feed and the summary strip

1. `node tasks/tower-plan/kit-move.mjs L5 --dry-run`
   - Expect, as the last line: `KIT-MOVE L5 DRY-RUN moved=9 files-edited=18 specifiers=40`.
2. `node tasks/tower-plan/kit-move.mjs L5`
   - Expect, as the last two lines: `KIT-MOVE L5 moved=9 files-edited=18 specifiers=40`, then
     `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/components/SummaryStrip.test.tsx packages/kit/src/signals/useSignalFeed.test.tsx packages/kit/src/shell/KillzoneChip.test.tsx src/theme/uiScale.cssContract.test.ts`
   - Expect: `Test Files  4 passed (4)`, `Tests  34 passed (34)`, `CHECK vitest exit=0`. Measured
     10,057 ms.
4. `node tasks/tower-plan/check.mjs eslint packages/kit/src`
   - Expect: the same single RangePicker problem as L2 step 5, then `CHECK eslint exit=1`.
     Measured 10,105 to 12,203 ms.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md L5`
   - Expect: 19 `STAGED` lines (9 renames `R`, 10 modifies `M`), then
     `COMMIT L5 ok sha=<sha> files=19`.

#### L5 COMMIT

```message
refactor(frontend): move kit layer L5 into packages/kit

The auth gate, the killzone chip, the summary strip with its
stylesheet, the mock orchestrator and the signal feed hook move, with
their tests. The signal feed joins the reducer and the card in
packages/kit/src/signals, so no kit file path names Intel.

L5 of tasks/tower-plan.md, P0. The kit is complete.
```

---

## Step D (prefactor): `frontend/DESIGN.md` cites the new paths

1. `node tasks/tower-plan/kit-move.mjs docs frontend/DESIGN.md`
   - Expect: `KIT-MOVE docs frontend/DESIGN.md replaced=32`.
2. `node tasks/tower-plan/check.mjs grep "frontend/src/(theme/(tokens|base)\.css|components/(Badge|Chip|Seg|Toast)\.)" frontend/DESIGN.md`
   - Expect: no match lines, then `CHECK grep exit=1 matches=0 ms=<t>`.
3. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U03-kit-move.md D`
   - Expect: one `STAGED M	frontend/DESIGN.md` line, then `COMMIT D ok sha=<sha> files=1`.

#### D COMMIT

```message
docs(frontend): point DESIGN.md at the kit's paths

Every frontend/src path the design cites for a file that moved into
packages/kit/src now names the new place. No other text changes.

Step D of tasks/tower-plan.md, P0.
```

---

Then write the report U00-rules.md asks for. The orchestrating session runs `npx tsc -b`, the full
suite with the title comparison, `npm run lint` and `npm run knip` on each of your seven commits.
