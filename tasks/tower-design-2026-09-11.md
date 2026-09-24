# Tower design brief, 2026-09-11

## STATUS

- **STATUS:** DESIGN WRITTEN. It isn't reviewed or frozen, and there's no plan, worktree, or
  implementation. It waits on the operator: section 5 here, and section 2.11 of
  `tasks/tower-autodesk-2026-09-23.md`.
- **LAST UPDATED:** 2026-09-24T07:45:43Z, session 338c365c. TO11 is settled by the 2026-09-24
  planner routing. Earlier the same day the operator closed session 2d38f8b0 and moved the Tower
  design here; sections 2 to 9 are written from that session's last full draft, with the items
  that went stale after 2026-09-11 fixed in place.
- **DONE:**
  - `cb36e0be`: the redo ruling of 2026-09-11.
  - The council, split, and implementer rulings of 2026-09-11 and 2026-09-12 are in
    `tasks/operator-rulings.md` (entries "a Fable leg joins the plan council" and "Codex is gone,
    the split is approved"). The 2026-09-23 routing supersedes parts of them (section 7).
  - In the commit that carries this block: sections 1 to 9; the SUPERSEDED line back in
    `tasks/intel-app-design-2026-09-01.md`; a superseded notice on
    `tasks/tower-plan-codex-brief-2026-09-11.md`; the 2026-09-24 ruling. Commit `a04ce2c4`.
  - In the commit that carries this block: TO11 marked settled in sections 1.4, 5, 6, and 7.
- **NEXT:** stop. The operator rules on section 5, and on `tasks/tower-autodesk-2026-09-23.md` 2.11,
  whose rows 7, 9, and 16 gate phases here. Nothing starts without a go in words. On a go,
  `opus-planner-xhigh` writes `tasks/tower-plan.md`. Check first that the session's Agent list shows
  that definition's 2026-09-24 description, and restart if it doesn't. The plan opens with a
  `## CONTRACT` block (D564) and meets section 6, and `opus-plan-reviewer` at `high` reviews it
  before any unit is dispatched.
- **DECIDED:** TD1 to TD14 (section 3), the phases P0 to P7 (section 4), and the plan contract
  (section 6). TO11: the 2026-09-24 ruling "cut the instruction and review overhead" routes a plan
  of four or more phases to `opus-planner-xhigh`, P0 to P7 is eight, and `fable-planner` is no
  longer routed to.
- **OPEN:** TO1 to TO10 and TO12 to TO14, section 5.
- **ARTIFACT:** not published. The 2026-09-11 ruling asks for one ("you will show me an artefact of
  it"). Offered to the operator on 2026-09-24.

> ⚠️ **TD1 revises item 2 of the 2026-09-02 rulings, and that item was my recommendation.** Item 2
> put Tower in the same repo as an npm workspace, `apps/tower` plus `packages/kit`
> (`tasks/operator-rulings.md:3897-3898`). This design keeps the same repo and both directory
> names, drops the npm workspace, and puts both directories under `frontend/`, where path aliases
> resolve them. TD1 gives the reasons and the options ruled out. The operator ratified the earlier
> recommendation, which does not make the revision theirs, and the operator can overrule it.

## 1. The request

### 1.1 What is asked

On 2026-09-10 the operator asked for this brief to be redone with the resources reviewed that day,
and for a council to write the implementation plan from it. The four messages and what they rule
are in `tasks/operator-rulings.md`, the 2026-09-11 entry. Message 4 sets the scope, verbatim:

```text
fyi the full implementation plan includes removing intel from booksmart terminal
```

Both halves were already in the 2026-09-01 request, in the paragraphs before section 1 of
`tasks/intel-app-design-2026-09-01.md`: build Tower as its own app, and take Intel out of the
terminal. This document carries both.

On 2026-09-24 the operator moved the work to this session, verbatim: "fix the stale items, update
whats changed. im closing it there so we can continue it here" (`tasks/operator-rulings.md`, the
entry "the Tower design moves to this session").

### 1.2 What carries over

This document supersedes sections 1 to 3 of `tasks/intel-app-design-2026-09-01.md`. That file stays
the record of what existed on 2026-09-01, and its appendices A and B stay history, cited against
`5f29deb4`. Three things carry over.

- **The nine rulings of 2026-09-02**, in section 3 of that file and in the register's 2026-09-02
  entries, decision row D496. TD1 revises the mechanics of item 2. Every recommendation in that
  table was mine and stays mine under D298.
- **The performance definitions P1 to P10**, locked the same day, in section 3.1 of that file. HIT
  is T2 crossed before the stop, which is the operator's own change. A signal with fewer than two
  targets is reported as its own count, NO T2, and left out of the rates; that one is an assumption
  of mine and stays overrulable (TO4). Section 2.4 of `tasks/tower-autodesk-2026-09-23.md`
  proposes one after-cost definition that would replace P1, P4, P5, and P6. That's its 2.11 row 7,
  and until it's ruled, P1 to P10 stand.
- **The mockup as the visual contract**, `docs/tower-mockup.html` (`563760be`, 2026-09-06), pending
  the operator's read (TO1). It predates the candles specialist, both desks and the chat (1.5).

Section 3.2 of the 2026-09-01 file, the model routing, doesn't carry over. Section 7 replaces it.

### 1.3 What changed since 2026-09-01

| Area | On 2026-09-01 | Now | Record |
| --- | --- | --- | --- |
| Implementer | Opus or Fable, by section 3.2 of that file | DeepSeek V4.1 Flash through opencode's Go subscription at `max`, project-wide. Muse Spark 1.3 (2026-09-10) and GLM 5.3 Flash (2026-09-12) came between and are retired | `tasks/operator-rulings.md`, "DeepSeek implements", 2026-09-23 |
| Reviews | `opus-phase-reviewer` per phase, a council at the cutover | `opus-code-reviewer` and `opus-plan-reviewer`, Opus 5.5 at `high`, only at critical points: a merge of product code into `main`, the step before a deploy, and the sprint's close | The 2026-09-23 entries "reviews run on Opus 5.5" and "reviews are reserved for impactful work" |
| Plan shape | The `opus-planner` shape | The same shape written for a weaker implementer (every decision taken, exact anchors, the red test in full), opening with a `## CONTRACT` block that freezes, and carrying a premises table | `AGENTS.md`, the "Plan first" and contract bullets; D564 |
| Starting work | A plan flowed into implementation | A written plan ends the work. Product code waits for a go in words; read-only investigation code doesn't | Rulings of 2026-09-22 and 2026-09-23, "the plan hold covers product code only" |
| Codex | Available | Gone since 2026-09-12, so F42 to F44 are retired | "Codex is gone", 2026-09-12 |
| Type, radius, and motion | No scale | 15 constants in `frontend/src/theme/tokens.css`, with 224 declarations moved onto them | `568d31d4` |
| Design contract | None | `frontend/DESIGN.md`: token roles and Do's and Don'ts, no values | `ba20166d` |
| Palette copies in code | Fallbacks in `frontend/src/lib/colors.ts` and `frontend/src/theme/theme.ts` | Removed | `5ac2e90e` |
| CSS token gate | None | Taken as row 5, not built | `tasks/resource-review-2026-09-10.md`, its NEXT |
| Next migration | 0042, named in section 1.4 of that file | The chain ends at 0047 (F38). The plan allocates the number at its freeze, 0048 if nothing lands first | F38 |
| Charts | Four SVG charts with a uPlot fallback | Six SVG charts of five kinds, and no chart library | TD8 |

### 1.4 Who does what

| Work | Who | Record |
| --- | --- | --- |
| This design | This session (338c365c) since 2026-09-24; session 2d38f8b0 before it | The 2026-09-24 ruling |
| Writing the plan | `opus-planner-xhigh`, Opus 5.5 at `xhigh`, because P0 to P7 is eight phases | TO11, settled by the 2026-09-24 ruling "cut the instruction and review overhead" |
| Reviewing the plan | `opus-plan-reviewer`, Opus 5.5 at `high` | Section 7 |
| Building, and the fixes a review returns | DeepSeek V4.1 Flash through opencode at `max`, one unit per worktree, brief as a file. Whether some edits stay off it is TO12 | Section 7 |
| Reviewing the code | `opus-code-reviewer`, Opus 5.5 at `high`, at the points in TO13 | Section 7 |
| Installs, builds, full suites, headless runs, landing on `main`, deploys, pushes, migration numbers and `Dnnn` numbers | The orchestrating session, never the implementer | Section 6, item 10 |
| Product, visual, and wording calls | The operator | Section 5 |

### 1.5 What changed in Tower's scope since 2026-09-11

| Change | Effect on this design | Record |
| --- | --- | --- |
| Two desks: an automated desk (SETUPS, PERF, and LIVE) and a discretionary desk (CASE, SPECS, JOURNAL, and CHAT). MONITOR is shared and comes last | TD1 to TD8, TD10 to TD14 and the removal are unaffected. P5 to P7 change scope: PERF moves to the automated desk, CASE's Adjudication and Thesis under attack move to LIVE, and JOURNAL and CHAT are new. Waits on 2.11 rows 9 and 16 | `tasks/tower-autodesk-2026-09-23.md` 2.5 and 2.11 |
| One after-cost performance definition, proposed | Replaces P1, P4, P5, and P6 if ruled. TD9 item 4 takes trigger type, setup, era, and the after-cost definition as dimensions from the start either way | 2.4, and 2.11 row 7 |
| No signal has carried `placement_path` since 2026-08-04 (F49) | P1 to P5, P7, and P8 read the path sampler's output, which rides `placement_path` (`signals/path_metrics.py`), so they have no mech population and PERF as locked opens empty | `tasks/tower-autodesk-2026-09-23.md`, DONE `4954f99e` |
| Mech findings carry no trajectory (F50) | SPECS' trajectory field has had no data since the mech switch, and the digest renders a missing trajectory as "steady" | 2.5, the SPECS row |
| `candles`, a seventh specialist, gets no terminal card by ruling (F48) | SPECS needs a seventh card | TO14; `tasks/tower-inputs.md` |
| D596: the briefs run on DeepSeek V4.1 Flash since 2026-09-23 08:24Z | `parseBrief` finds sections by header (F51), so the new model's headers decide what parses. P1 copies the reader unchanged, and P5 checks it against live briefs | D596 in `docs/work-inventory.md` |
| D548, D573, D581 and O4 are live | They change which signals PERF counts, so PERF needs an era split | 2.9 |
| The mockup's SETUP tab is the settings page (F52) | It collides with the automated desk's SETUPS tab | 2.5; TO7 |
| D587 | Nothing Tower shows changes | `tasks/tower-autodesk-2026-09-23/from-tower-session.md`, section 4 |

## 2. Premises

Labels are this repo's: **measured** (a command ran), **mechanism** (the code or config says so),
**observed**. Rows dated 2026-09-24 were re-run by this session at `32376ae1`. Rows dated
2026-09-11 were measured by session 2d38f8b0 at `40b1091c` and aren't re-run here. The plan re-runs
every row at its freeze (section 6, item 2). A line number is a hint; the identifier is the anchor.

| # | Claim | Label | Evidence | When |
| --- | --- | --- | --- | --- |
| F1 | The only npm project is `frontend/`: `frontend/package.json` and its lockfile exist, and the repo root has no `package.json` | measured | `Test-Path` on the three paths | 2026-09-24 |
| F2 | `react` doesn't resolve from the repo root | measured | A `require.resolve` probe from the root | 2026-09-11 |
| F3 | `react` resolves from `frontend/` | measured | The same probe from `frontend/` | 2026-09-11 |
| F4 | The deploy's SPA step is `npm ci`, then a build into `frontend/dist.next` | mechanism | `scripts/deploy.ps1:24`, `:317`, `:331`, `:334` | 2026-09-24 |
| F5 | A failed SPA build stops the deploy before any container is touched | mechanism | `scripts/deploy.ps1:338` | 2026-09-24 |
| F6 | The swap keeps the previous build as `frontend/dist.rollback` | mechanism | `scripts/deploy.ps1:25`, `:354` | 2026-09-24 |
| F7 | The deploy force-recreates caddy after the swap | mechanism | `scripts/deploy.ps1:403` | 2026-09-24 |
| F8 | A deploy builds from the files in the working tree, not from `HEAD` | mechanism | `scripts/deploy.ps1:334` runs `npm run build` in the tree | 2026-09-11 |
| F9 | Vite's `preserveSymlinks` defaults to false | mechanism | `frontend/node_modules/vite/dist/node/index.d.ts:1994-1996` | 2026-09-11 |
| F10 | No worktree has a `frontend/node_modules`, and the main tree's is a real directory | measured | `Test-Path` in all eight worktrees; `(Get-Item frontend/node_modules).Attributes` prints `Directory` | 2026-09-24 |
| F11 | `git cherry-pick` refuses while anything is staged: exit 128, no commit | measured | A probe on a scratch repo | 2026-09-11 |
| F12 | Vitest runs one project today | mechanism | `frontend/vitest.config.ts:13-20` | 2026-09-24 |
| F13 | Vitest supports `projects` | mechanism | `test.projects` in vitest's reporters type file, `:1780` | 2026-09-11 |
| F14 | `tsc -b` builds two references, and the app config includes only `src` | mechanism | `frontend/tsconfig.json:3-6`; `frontend/tsconfig.app.json:27` | 2026-09-24 |
| F15 | ESLint has no import-boundary rule | mechanism | `frontend/eslint.config.js:7-30` has no `no-restricted-imports` | 2026-09-24 |
| F16 | knip's project globs are `src/**/*.{ts,tsx}` and `scripts/**/*.mjs` | mechanism | `frontend/knip.json:2` | 2026-09-24 |
| F17 | `frontend/vite.config.ts` sets no `base` and no `outDir`, and carries the `/ws` proxy and the `__APP_VERSION__` define | mechanism | `frontend/vite.config.ts:13-35` | 2026-09-24 |
| F18 | The frontend suite is 2,697 tests in 200 files, all passing (2,673 in 199 on 2026-09-11) | measured | `npx vitest run` from `frontend/`, exit 0 | 2026-09-24 |
| F19 | A full `npx vitest run` takes 220.90 s by its own count and 245,828 ms of wall time (129.67 s and 133,414 ms on 2026-09-11). Either way it's past the leg's 120,000 ms cap | measured | The same run, timed | 2026-09-24 |
| F20 | `npx tsc -b` exits 0 in 17,127 ms (11,782 ms on 2026-09-11) | measured | A timed run | 2026-09-24 |
| F21 | Caddy serves the SPA from `/srv/booksmart-ui`, with the three `/ws` handles before the catch-all `handle` | mechanism | `deploy/Caddyfile:46`, `:75`, `:78`, `:81`, `:87` | 2026-09-24 |
| F22 | The CSP allows scripts and fonts from `'self'` only | mechanism | `deploy/Caddyfile:64` | 2026-09-24 |
| F23 | Compose mounts `./frontend/dist` at `/srv/booksmart-ui`, read-only | mechanism | `deploy/docker-compose.caddy.yml:54` | 2026-09-24 |
| F24 | `.gitignore` ignores `dist/` at any depth, and `dist.next` and `dist.rollback` only under `frontend/` | mechanism | `.gitignore:6`, `:60-61` | 2026-09-24 |
| F25 | The auth store persists the session in `sessionStorage` | mechanism | `frontend/src/store/auth.ts:28` | 2026-09-24 |
| F26 | Intel is 52 tracked files, 24 of them tests | measured | `git ls-files frontend/src/features/intel`, and the same filtered on `.test.ts(x)` | 2026-09-24 |
| F27 | `App.tsx` imports `useSignalFeed` from Intel and mounts it at shell level | mechanism | `frontend/src/app/App.tsx:10`, `:43` | 2026-09-24 |
| F28 | 14 files outside `features/intel` mention Intel: 12 feature references and 2 GPU strings | measured | A case-insensitive grep over `frontend/src`; the GPU pair is `heatmap/engine/uploadRange.ts:17` and its test at `:304` | 2026-09-24 |
| F29 | Six headless scripts mention Intel: `u3` 2 times, `p15` 3, `p9` 6, `p13` 3, `p3` 2, `p12` 8. `bench-heatmap-rederive.mjs` has 1, which isn't a feature reference | measured | A case-insensitive count over `frontend/scripts` | 2026-09-24 |
| F30 | Two shell tests expect INTEL in the rail | mechanism | `frontend/src/app/shellIntegration.test.tsx:33`; `frontend/src/app/router.test.tsx:15-18`, `:40` | 2026-09-24 |
| F31 | The topic map gives the Intel section `MARKET_BRIEF` | mechanism | `frontend/src/services/ws/topics.ts:57` | 2026-09-24 |
| F32 | `_WIRE_COLUMNS` covers three domains, and `mech_directives` isn't one | mechanism | `src/booksmart/websocket/history_api.py:1007-1047`; the domain spec at `:961` | 2026-09-24 |
| F33 | The contract gives `mech_directives` seven columns | mechanism | `frontend/contract/ws_contract.json:64` | 2026-09-24 |
| F34 | Migration 0044 adds a nullable `inputs_json` to the directives | mechanism | `alembic/versions/0044_mech_directive_inputs.py` | 2026-09-11 |
| F35 | `ledger_gate_decisions` exists and is written | mechanism | `src/booksmart/core/models.py:322`; `alembic/versions/0043_ledger_gate_decisions.py`; `recorder/batch_writer.py:97`; `episodes/store.py:20` | 2026-09-24 |
| F36 | `ledger_gate_decisions` is absent from the WebSocket layer and the contract | measured | A grep over `src/`, `frontend/contract` and `frontend/src` finds only the four F35 sites | 2026-09-24 |
| F37 | `src/` has no `monitoring_alerts` and no `get_signal_performance` | measured | A grep over `src/` returns no file; the control, `ledger_gate_decisions`, returns four | 2026-09-24 |
| F38 | The migration chain on `main` ends at 0047, `0047_narrative_shadow_envelope.py` | measured | A glob of `alembic/versions/004*.py` | 2026-09-24 |
| F39 | `BiasLedger.emission_check` spends a confirmation when called, so it isn't a query | mechanism | `src/booksmart/episodes/ledger.py:442-455` | 2026-09-24 |
| F40 | `_flush_ledger` is the runner's ledger flush | mechanism | `src/booksmart/episodes/runner.py:726` | 2026-09-24 |
| F41 | `broadcast_monitoring` is where monitoring alerts are sent | mechanism | `src/booksmart/telegram/bot.py:679` | 2026-09-24 |
| F42 to F44 | Retired: Codex's `ultra`, its sandbox's path rule and the detached launch served the Codex leg | none | Codex is gone, 2026-09-12 | 2026-09-12 |
| F45 | `node_modules/` is gitignored at any depth | mechanism | `.gitignore:63` | 2026-09-24 |
| F46 | A plain `git worktree remove` empties the target of a gitignored junction inside the worktree | measured | A probe on scratch repos; the output is in `tasks/lessons.md`, the 2026-09-11 junction entry | 2026-09-11 |
| F47 | The specialist cards are a fixed list without `candles`: the FLOW fold of `svi` and `cumulative_delta` and four dimension cards | mechanism | `frontend/src/features/intel/specialists/specialistCycle.ts:22`, `:30-35` | 2026-09-24 |
| F48 | Nothing under `features/intel` names `candles` | measured | A grep there returns nothing; the control, the same grep over `frontend/src`, returns 34 chart files | 2026-09-24 |
| F49 | No signal has carried `placement_path` since 2026-08-04T12:41:44Z: 0 of 237 since 2026-09-01, 147 of them mech | measured | `payload ? 'placement_path'` over `booksmart_data.signals`, split by product | 2026-09-23 |
| F50 | The mech dimension builder writes every finding with a null trajectory | mechanism | `src/booksmart/ai/mech_dimensions.py:94`, `:121` | 2026-09-24 |
| F51 | The briefs reader renders `parseBrief`'s section cards and falls back to raw markdown when no canonical header matches | mechanism | `frontend/src/features/intel/BriefsReader.tsx:5-6`, `:44` | 2026-09-24 |
| F52 | The mockup's rail labels are CASE, SPECS, MONITOR, PERF and SETUP, and SETUP opens the settings page | mechanism | `docs/tower-mockup.html:296-301` | 2026-09-24 |

## 3. Decisions

### One npm root under `frontend/` (TD1)

- **Decision.** Tower lives at `frontend/apps/tower/`, the kit at `frontend/packages/kit/src/`, and
  the terminal stays at `frontend/src/`. One `package.json`, one lockfile, one install. The kit
  resolves as `@booksmart/kit/<path>` through an alias in the terminal's Vite config, Tower's Vite
  config, the Vitest config and each tsconfig's `paths`.
- **Why.** React resolves from `frontend/` and not from the root (F2, F3). The deploy stays as it
  is apart from a second build and swap (F4 to F7). Aliases need no link inside `node_modules`.
- **Ruled out.** A workspace at the root moves the lockfile and the install the deploy runs (F4). A
  Tower at the root can't resolve React (F2) and needs a second install. Workspaces inside
  `frontend/` put a link to the kit inside `node_modules`, and Vite resolves it to its real path
  (F9); that chain is reasoned, not reproduced.

### What goes in the kit (TD2)

| Layer | Moves to the kit |
| --- | --- |
| Theme | `tokens.css`, `base.css`, `theme.ts`, `uiScale.ts` |
| Types and helpers | `types/history`, `types/events`, `lib/guard`, `lib/historyRow` |
| Products | The registry, `format`, `productContext` |
| Stores | `connection`, `signals`, `overlaySettings`, `auth` |
| Data | `services/ws`, `services/datasource`, `app/dataSourceContext.ts`, `services/mock` |
| Sign-in and shell | `services/auth/session.ts`, `AuthGate`, `LoginScreen` and its CSS, `useMarketState`, `KillzoneChip` |
| Primitives | `Badge`, `Chip`, `EmptyState`, `ModuleCard`, `RangePicker`, `SummaryStrip`, `Toast` |
| Signal feed | `useSignalFeed.ts` and its test |
| Test support | `test/setup.ts`, `test/shellHarness.tsx` |

- **Closure rule.** A file moves with everything it imports. A file that mixes kit and terminal
  concerns moves whole, or its dependency is inverted, and the plan records which. Per-app tables,
  such as the section map at `topics.ts:57` (F31), stay with the app.
- **Stays in the terminal.** The other features, the canvas micro-chart kit, the rail and routes,
  and the heatmap and chart engines.
- **Boundary.** ESLint's core `no-restricted-imports`, scoped by `files`, with no plugin (F15): the
  kit imports neither app, and neither app imports the other. The plan shows a planted failure once
  for each forbidden direction, uncommitted.

### Build, test, and lint configuration (TD3)

- Vitest `projects` (F13): `terminal`, `kit` and `tower`, each with the same jsdom environment, setup
  file, mock flag, define, and alias. Run from `frontend/`, scoped with `--project`.
- tsconfig references for the kit, Tower's app and Tower's node config, each with `paths` (F14).
- `frontend/apps/tower/vite.config.ts`: its own root, `base: '/tower/'`, the same `/ws` proxy and
  define as the terminal (F17), the alias, `server.port` 5174 with `strictPort`. Output goes to
  `frontend/apps/tower/dist`.
- Scripts `dev:tower` and `build:tower`. knip's globs and entries grow to the new roots (F16), and
  ESLint ignores Tower's `dist`, `dist.next` and `dist.rollback`.
- `.gitignore` adds Tower's `dist.next` and `dist.rollback`; `dist/` is already ignored at any
  depth (F24).
- No new dependency in P0 to P3.
- From P2, the `AGENTS.md` live-path bullet names `frontend/apps/tower/dist` too, since caddy serves
  it straight from the tree.

### Copy, deploy, verify, then remove (TD4)

- **Order.** P0 builds the kit, P1 builds Tower from a copy of the Intel pages, P2 hosts it, and P3
  removes Intel from the terminal.
- **Why.** A deploy builds from the working tree (F8), and other sessions deploy from this tree, so
  the terminal keeps a working Intel until Tower is live and confirmed.
- **The stopgap.** For P1 to P3 the Intel code exists twice. Its owner is `tasks/tower-plan.md`, and
  its removal trigger is the operator confirming Tower live at the P2 exit. The plan allocates its
  `Dnnn` row at the copy commit.
- **Freeze check at P3 entry.** `git rev-list --count <copy-sha>..HEAD -- frontend/src/features/intel`
  prints 0. A change another session made there is carried into Tower before the removal.

### Hosting under its own path on the same site (TD5)

The Caddy block goes between the `/ws` handles and the catch-all (F21):

```caddyfile
redir /tower /tower/ 308
handle /tower/* {
    uri strip_prefix /tower
    root * /srv/tower-ui
    try_files {path} /index.html
    file_server
}
```

- It uses `handle` rather than `handle_path`, so both blocks are the same directive and Caddy orders
  them by matcher. The plan proves it with `caddy adapt` in the running image, and the smoke in TD6.
- The compose mount is `./frontend/apps/tower/dist:/srv/tower-ui:ro`, beside the terminal's (F23).
- The CSP doesn't change: Tower loads no external origin and no inline script, and uses the same
  `wss` (F22).
- `BrowserRouter basename="/tower"`, with routes `/:product/case` and `/:product/specialists`, and
  `/` going to `/gc/case`. The slugs are code; the labels are TO7.
- The Caddyfile, compose and deploy changes land in one commit.

### Deploying both apps together (TD6)

- `deploy.ps1` builds the terminal and Tower into their `dist.next` before any container is touched,
  and either failure stops at the existing gate (F5).
- It swaps both and keeps both rollbacks, and `-Rollback` restores both. Caddy is recreated as
  today (F7).
- Smoke: `/tower/` answers 200 with a marker only Tower carries, `/tower` answers 308, and
  `/tower/gc/case` answers 200.
- Run bare, never with `-Force`. The review before the first run is in TO13.

### Sign-in carries over unchanged (TD7)

The kit's auth is unchanged (F25). A navigation in the same tab keeps the session, and a separate tab
asks for the passphrase again, because `sessionStorage` belongs to one tab. That second half is
reasoned and gets verified at P2. Changing it is TO9.

### Charts drawn by hand, with no library (TD8)

Hand-written SVG in `frontend/apps/tower/src/charts/`: a sparkline with a threshold, a two-series
crossover, a stacked histogram, a cumulative-R step and an excursion histogram. One tested module
does the scales and ticks. The charts use token classes and no library, and they aren't the canvas
micro-chart kit.

### What the backend adds (TD9)

1. **An explicit `_WIRE_COLUMNS["mech_directives"]`** (F32): the seven contract columns (F33) plus
   `conviction`, `primary_p`, the `alt1_*` and `alt2_*` columns, `rules_fired` and `digest_text`.
   `inputs_json` stays off the wire (F34). The contract, `types/history.ts` and the column guard
   change together.
2. **A `ledger_gate_decisions` history domain, and a LEDGER topic published from `_flush_ledger`**
   (F35, F36, F40). Tower reads the persisted decisions and never re-implements the ledger's
   arithmetic, because `emission_check` spends as it answers (F39).
3. **An alerts table in the next free migration, written in `broadcast_monitoring` before delivery**
   (F37, F38, F41), with a history domain, a MONITORING_ALERT topic and a `system_metrics` domain.
   The number is allocated at the plan's freeze. The write must not be able to lose the alert it
   records: a failure in it is logged and delivery goes ahead.
4. **`get_signal_performance`**, an RPC implementing the definition that 2.11 row 7 settles: P1 to
   P10 as locked, or 2.4's after-cost definition. Either way it takes trigger type, setup, and era as
   dimensions from the start, and it's checked against the standing definition of "signals" as
   post-sprint signals. A conflict becomes an OPEN item. Its sources are confirmed by the plan, not
   assumed from the 2026-09-01 brief, since `placement_path` is empty (F49).

### The design system across three roots (TD10)

- `frontend/DESIGN.md` covers the kit and both apps; its paths move in P0.
- The stylesheet walks cover three roots, and each asserts it found at least one file, so a walk
  over a moved root can't pass on zero files.
- No literal values. A value off the scale goes to TO2.
- The `improve-ui` and `fixing-accessibility` passes run after P1, P5, P6, and P7, and their fixes go
  to the implementer as one batched brief.
- No Tailwind, shadcn, or Motion.
- The row 5 token gate, once built, covers `apps/tower` and `packages/kit`.

### The removal from the terminal (TD11)

- **Scope.** What's left of `features/intel`, the 12 feature references (F28), and the six headless
  scripts (F29). Some references move to the kit in P0 and are edited where they then live.
- **Rules.** A surface a headless script exercises moves to Tower's headless check. An entry in a
  label list is dropped. A comment is updated or removed.
- **Anti-goal.** The two GPU lines in `uploadRange` and `bench-heatmap-rederive.mjs` stay untouched.
- **Red first.** The shell tests expect five sections and no Intel route (F30), committed alone.
  What `/gc/intel` does afterwards is TO6.

### Browser checks run in one place (TD12)

Headless runs happen in the main tree and only by the orchestrating session. Tower gets its own
headless script. Each script prints how many assertions it ran, and a result is read from the failed
assertions together with that count, never from an empty output.

### Test resilience through the prefactor (TD13)

P0 is a prefactor and edits no assert. The proof is the full set of test titles before and after,
not only the count. An assert edit that P0 forces is logged as a change detector, with the edit as
the evidence.

### Landing work on `main` (TD14)

- The implementer commits in its own worktree. The orchestrating session lands a range through
  `git format-patch`, `git apply --check`, `git apply` and `git commit --only`, with the original
  message and paths. Not `git cherry-pick`, which refuses while another session has anything staged
  (F11), and never `git stash`. Red commits stay alone.
- The procedure is measured once on a throwaway commit carrying a rename and a new file.
- An implementer's worktree gets its own `npm ci`, run by the orchestrating session, and never a
  junction to the main tree's `node_modules`: a write through a junction lands in the main tree, and
  removing the worktree empties the target (F45, F46). Any junction is unlinked with
  `cmd /c rmdir <link>` before any `git worktree remove`, in either form.
- When a range lands is TO13.

## 4. Phases

These are build phases, not the performance definitions P1 to P10.

| Phase | Content | Exit gate | Review point, as TO13 recommends |
| --- | --- | --- | --- |
| P0 | The kit, as a prefactor: P0a changes configuration only, then one layer moves per commit (TD2, TD3) | The test-title set equals the baseline (TD13); `npx tsc -b`; `npm run lint`; `npm run knip`; headless checks green; the planted boundary failures pasted | Batch 1 |
| P1 | Tower's scaffold, the copy commit (CASE and SPECIALISTS with their tests), then the adapt commits | Tower's project and its headless check green; the terminal unchanged | Batch 1, plus the UI passes |
| P2 | TD5 and TD6 in one commit, plus the `AGENTS.md` live-path line | The smoke; the operator confirms Tower, a separate tab included | Batch 1's review runs before this deploy |
| P3 | The freeze check, the red tests, the removal and the headless updates (TD11) | Suites green; `git grep -i intel -- frontend/src frontend/packages` shows only the two GPU lines; deployed; the operator confirms | Batch 2 |
| P4 | TD9 items 1 and 2, any time after P0 | pytest, ruff `--no-cache` and the contract tests | Batch 2 |
| P5 | The CASE and SPECS redesign | Gated on TO1, TO2, TO3, TO5, TO7, TO8 and TO14, and on 2.11 rows 9 and 16 | Sprint close, plus the UI passes |
| P6 | MONITOR: TD9 item 3 and its page | The migration numbered at the freeze and applied by the deploy | Batch 2's review runs before its deploy |
| P7 | PERF: TD9 item 4 and its page | Gated on TO4, and on 2.11 rows 7 and 16 | Sprint close, plus the UI passes |

If 2.11 row 16 is taken as recommended, Tower v1 is the discretionary desk and the kit, and P7's
PERF moves to the automated desk, which follows once there's a population to show.

## 5. Open decisions

TO1 to TO10 and TO14 are product, visual, and wording calls. TO12 and TO13 are routing choices that
the 2026-09-23 rulings leave open. TO11 was one too, until the 2026-09-24 planner routing settled
it. The thirteen still open are the operator's, and every recommendation is mine under D298.

| ID | Decision | My recommendation | Gates |
| --- | --- | --- | --- |
| TO1 | The mockup read. It predates the candles specialist, both desks and the chat (1.5) | None | P5 |
| TO2 | Display sizes off the type scale: `.big` 2.6rem, the KPI 1.25rem, inline 1.9rem and health 1rem, plus the resource review's row 2 list | None | P5 |
| TO3 | Green and red beyond direction, and colour used alone | Direction only, and every coloured state also carries a word or a shape | P5 |
| TO4 | The NO T2 handling under P1 to P10. Moot if 2.11 row 7 replaces them | None; it's doctrine | P7 |
| TO5 | The wording of `DESIGN.md`'s Do's and Don'ts | None | P5 |
| TO6 | What `/{gc,es,nq}/intel` does after P3 | A Caddy 308 to `/tower/<product>/case` | P3 |
| TO7 | Rail labels. The 2026-09-01 brief says CASE, SPECIALISTS, MONITOR, PERFORMANCE; the mockup says CASE, SPECS, MONITOR, PERF, SETUP (F52). 2.11 row 9 proposes the two-desk set. P1 uses CASE and SPECIALISTS in the interim | Decide it with 2.11 row 9 | P5 |
| TO8 | Typefaces. Inter and JetBrains Mono through Google Fonts are blocked by the CSP (F22), so they ship as font files | None; it follows TO1 | P5 |
| TO9 | A separate tab asks for the passphrase again (TD7) | Accept it; the kit's sign-in stays as it is | P2 exit |
| TO10 | A link between the two apps | A same-tab link in each rail | P1 |
| TO11 | Who writes the plan. **Settled 2026-09-24**: the ruling "cut the instruction and review overhead" sends a plan of four or more phases to `opus-planner-xhigh`, and P0 to P7 is eight. `fable-planner` stays defined and isn't routed to, so the 2026-09-11 council has one leg | None needed | The plan |
| TO12 | Whether the 2026-09-12 split survives. It had Opus 5 at `xhigh` build the edits a gate can't catch: the publish hook in `_flush_ledger`, the alert write, the Caddyfile, compose and `deploy.ps1`. The 2026-09-23 routing sends all implementation to DeepSeek and doesn't say "split" | The 2026-09-23 routing supersedes it. Each of those edits becomes its own single-concern unit with a red test, and a review before the deploy that carries it. Migration numbering and deploys were never implementer work and stay with the orchestrating session | The plan |
| TO13 | How the three audit councils ruled on 2026-09-11 (at most two in the sprint, then one final) map onto the 2026-09-23 critical points, and when work lands on `main` | Units build up on an integration branch and land on `main` at three points, each after one `opus-code-reviewer` review at `high` over the affected range: batch 1 (P0 to P2) before the first deploy, batch 2 (P3, P4, P6) before the second, and the whole sprint at its close. A second blind leg only if you ask, since a Fable leg needs a yes. Landing a batch rather than each unit also keeps a half-built phase out of another session's deploy (F8) | The plan |
| TO14 | The seventh SPECS card, for `candles` (F47, F48) | The same card shape as the four dimension cards, keyed by specialist key, with fields from the candles plan's V1 to V5 | P5 |

## 6. The plan contract

The plan `opus-planner-xhigh` writes meets all of these. It's written for DeepSeek V4.1 Flash, which reads a
brief by line range and gets no judgement calls.

1. **`## CONTRACT` first** (D564): numbered deliverables, the checks that decide done, and the
   anti-goals, frozen with a dated `**FROZEN:**` line before any dispatch. STATUS follows it and is
   updated after every step.
2. **Premises**, each row re-run at the freeze, including every reason for not doing something. A
   claim that can't be evidenced is an OPEN blocker.
3. **No judgement calls reach the implementer.** Every decision is taken, with its reason in one
   line.
4. **Anchors**: the file, the identifier, and the exact text to find and its replacement.
5. **Read before write**: each step names what the implementer reads first.
6. **Red tests in full**, committed alone before the change that turns them green.
7. **One concern per step**, with a verification command whose passing output can't be empty.
8. **Scoped commands.** The leg's shell cuts a command at 120,000 ms, and the full frontend suite
   runs longer than that (F19), so the implementer runs `--project` and file-scoped runs, and the
   orchestrating session runs the full suites. The plan re-measures the cap before the first
   dispatch.
9. **Mutants named with the tests that must fail**, aimed at the seam the user sees.
10. **Forbidden to the implementer**: `npm install` and `npm ci`, any build, dev servers, headless
    runs, docker, `deploy.ps1`, `git stash`, pushes, `.env*`, `config/` and `skills/`.
11. **Traps named**: ruff's `--no-cache`, `PYTHONPATH=src`, the live mounts (Tower's `dist` from
    P2), no `&&` in PowerShell 5.1, a Bash call that runs nothing and returns empty, junction
    deletion (F46), and a Go quota refusal that hangs a leg with no output.
12. **Anti-goals**, including TD11's.
13. **Dispatch units**, each with a clean gate, and the steps only the orchestrating session runs
    marked as such.
14. **Batched fixes**: review findings go back as one fix brief, never raw.
15. **OPEN items as gates**: `STOP unless TOn is ruled`, with the recommendation written out as what
    the step does if the ruling matches it.
16. **Disagreement flagged at the top**: where the plan departs from a TD, it says so first, with
    evidence.
17. **Commit rules**: path-scoped commits, the message style the hook enforces, and no AI
    attribution.
18. **Priority if cut short**: P0 to P3, then the backend (P4, P6, P7), then the UI.

A brief goes to the implementer as a file in its worktree, with a one-line prompt pointing at it.
Every dispatched leg logs its own progress from its first step (ruling of 2026-09-23).

## 7. Routing

Everything here comes from the 2026-09-23 rulings ("DeepSeek implements", its correction to
Opus 5.5, and "reviews are reserved for impactful work at critical points") and the `AGENTS.md`
implementation bullet, and from the 2026-09-24 planner routing, except where a row names TO12 or
TO13.

| Role | Who |
| --- | --- |
| Design | This session |
| Plan | `opus-planner-xhigh`, Opus 5.5 at `xhigh`, into `tasks/tower-plan.md` (TO11) |
| Plan review | `opus-plan-reviewer`, Opus 5.5 at `high`, once before the first dispatch |
| Build, and review fixes | DeepSeek V4.1 Flash: `opencode run --dir <worktree> -m opencode-go/deepseek-v4.1-flash --variant max "<one-line prompt>"`, one unit per worktree. Before reading a silent leg as slow, check `~/.local/share/opencode/log/opencode.log` for `Go usage limit exceeded`. No fallback route is ruled |
| Code review | `opus-code-reviewer`, Opus 5.5 at `high`, at the points in TO13 |
| UI passes | `improve-ui` and `fixing-accessibility` after P1, P5, P6, and P7 |
| Installs, full suites, headless runs, landing, deploys, pushes, numbers | The orchestrating session |

## 8. Risks

| Risk | What answers it |
| --- | --- |
| P0 breaks a file that imports across the moved layers | One layer per commit, with `npx tsc -b` and the full suites run by the orchestrating session after each |
| Caddy routes `/tower/` to the terminal, or the reverse | `caddy adapt` in the running image, and the three-path smoke (TD5, TD6) |
| Another session's deploy builds a half-landed phase (F8) | Batches land at the review points (TO13); P2's three changes land in one commit |
| A stylesheet walk passes on zero files after a move | Each walk asserts at least one file per root (TD10) |
| The CSP blocks something Tower loads | No external origin (TD5); fonts ship as files (TO8) |
| A mutant is left in the tree and deployed | Every mutant is reverted and the revert checked before a range lands |
| Another session edits Intel between P1 and P3 | The freeze check at P3 entry (TD4) |
| A leg's command is cut at 120,000 ms and returns empty | Scoped commands only, and a passing output that can't be empty (section 6, items 7 and 8) |
| The Go quota refuses a leg, which then hangs silently | The log check in section 7; no fallback route is ruled, so the leg waits or comes back to the operator |
| The implementer doesn't read all of `AGENTS.md` | Every brief stands alone and names its traps (section 6, item 11) |
| A junction in a worktree deletes the main tree's `node_modules` | No junctions; `npm ci` per worktree; `cmd /c rmdir` first (TD14) |

## 9. Where this departs from the 2026-09-01 brief

1. **Ruling 2's mechanics** (TD1). Both the original and the revision are my recommendations.
2. **The cutover is split** into hosting (P2) and removal (P3), with a confirmation between.
3. **Its section 1.4.** An explicit wire entry for the directives (TD9 item 1); the gate table
   already exists and gets a domain rather than a migration (TD9 item 2); the alerts migration takes
   the next free number, not 0042 (TD9 item 3).
4. **Charts**: five kinds in Tower (TD8), not four in the kit, and no uPlot fallback.
5. **Its section 3.2 routing** is replaced by section 7.
6. **Tests**: `useSignalFeed.test.tsx` goes to the kit with its hook, and the P0 census assigns the
   other 23 Intel tests.
