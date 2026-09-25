# Tower implementation plan, P0 to P7

## CONTRACT

**FROZEN:** YYYY-MM-DD

Eight phases, P0 to P7, built from `tasks/tower-design-2026-09-11.md` (cited at `0eba24bb`). Unit
ids are dispatch order; the unit map below the Decisions gives each unit's phase, gate, batch and
brief.

### Departures from the design, flagged first

1. **The leg's command cap is 30,000 ms, not 120,000 ms.** The design at `0eba24bb` said 120,000 ms
   in section 6 item 8 (`:716`), the section 8 risk row (`:769`) and F19 (`:168`). The operator's
   ruling of 2026-09-25 moved implementation to Cline, which kills a command at 30,000 ms with no
   flag to raise it. `934c4a12` has since brought the design into line (W56). Every implementer
   command in this plan was timed under 25,000 ms, and everything else is an orchestrator step (W43
   to W45).
2. **TD9 item 3: the alert row is written in `MonitoringService._send_monitoring_alert`, not in
   `TelegramBot.broadcast_monitoring`.** `broadcast_monitoring` receives rendered text with no
   severity or rule id, and seven callers that aren't alerts reach it (start, stop, heartbeat, the
   attempts digest, two `main.py` sites); the threshold path holds rule, value, severity and message
   in `_evaluate_thresholds` (W24).
3. **Section 5.1: `Popover` stays in the terminal.** No kit or Intel file imports it, so it isn't in
   the kit's closure and P5's kit unit leaves it out (W55).
4. **TD3: no separate Tower node tsconfig, and no `paths` in `tsconfig.kit.json`.** Tower's
   `vite.config.ts` joins the existing `tsconfig.node.json` include (four options repeated for one
   file bought nothing), and the kit never imports itself through the alias (W49, W74).
5. **P0's and P1's lint and knip gates are "the baseline set, unchanged", not exit 0.** Both exit 1
   on `0eba24bb` (8 lint errors; knip 1 file, 23 exports, 7 types, 1 hint; W20). The P1 copy
   duplicates four of the lint errors, so lint is 12 errors from P1 until P3 removes the terminal's
   copy (W72).
6. **P1's order is copy, configuration, shell, then adapt**, where the design lists the scaffold
   first. `tsconfig.tower.json` can't exist before a file it includes (TS18003, W33), the shell's
   routes import the copied pages, and a copy commit can be verified blob for blob only when
   nothing else is in it (W71).
7. **TD10's "each walk asserts at least one file" lands in P1**, in the commit that adds Tower's
   root, because P0 edits no assert (TD13, W61).
8. **TO6's redirect is its own commit in P3, landed before the removal**, where section 5.6 puts it
   "in P3's commit". TO12's recommendation makes each Caddyfile edit a single-concern unit, and the
   order is safe: once P2 is confirmed, a redirect to Tower while the terminal still carries Intel
   loses nothing.
9. **Tower v1's rail has no SETTINGS and no tab for an unbuilt page.** TO7 puts SETTINGS at the
   bottom beside TERMINAL; v1 needs no settings page, because the theme and UI scale persist in
   same-origin `localStorage` that the terminal's settings already write (W54), and a tab that
   opens nothing is a defect.
10. **P0's headless gate is "the same pass set", not "headless checks green"** (design `:384`). Seven
    of the twenty headless scripts already fail on an unchanged copy of `0eba24bb`, and each prints
    the same failed assertions before and after P0 (W75). So P0 passes when the 13 that pass keep
    passing and the seven print the same failed-assertion lines. p12's Intel surface moves to
    `headless-tower.mjs` in P1; the other six are a work-inventory row, not a Tower unit.
11. **Headless runs happen in the unit's worktree, by the orchestrating session, not in the main
    tree** (TD12, design `:355`). Each script starts its own Vite server from the `frontend/` it
    sits in, on its own fixed port (`headless-p12.mjs:16-33`), and all twenty ran in a separate copy
    with its own `node_modules` (W75). A run in the main tree would test whatever another session
    has there, not the unit. The rule's point, that the implementer never runs one, stands.
12. **Tower's Vite config defines no `__APP_VERSION__` and reads no `package.json`** (TD3 says "the
    same define as the terminal"). Only the terminal's `SettingsPage.tsx:337` reads it (W32), so in
    Tower the define would be dead configuration (W81).

### Tower v1's pages

- **Built by this plan:** CASE (`/tower/:product/case`, P1), SPECS (`/tower/:product/specialists`,
  P1), MONITOR (`/tower/:product/monitor`, P6), and the TERMINAL link at the rail's foot (TO10, P1).
  CASE and SPECS are redesigned in P5, if its gate opens.
- **JOURNAL:** not in this plan. No phase P0 to P7 builds it (W29), and what it scores, its
  checklist and its sizing are 2.11 rows 10, 12 and 13 of `tasks/tower-autodesk-2026-09-23.md`,
  none ruled.
- **CHAT:** not in this plan. 2.10 row 9 puts it after its provider, data and cost are ruled (2.11
  row 11).
- **LIBRARY, PERF and SIGNALS:** the automated desk, not in this plan if 2.11 row 16 is ruled as
  recommended ("the automated desk once n exists"). PERF is P7, gated below.
- **SETTINGS and top-bar prices:** not in v1 (departure 9; prices need PRICE_TICK for inactive
  products, which only the terminal's peek subscribes, W12).

### Gates, each written as the step it becomes

- **G1, before P5 (U18 to U21): STOP unless 2.11 row 16 is ruled.** If it is ruled as recommended
  ("The discretionary desk and the kit"), the orchestrator dispatches `opus-planner` (one phase) to
  revise this plan with P5's four briefs, as the unit map names them, then runs U18 to U21. Any
  other ruling sends the plan back for a revision of P5 itself.
- **G2, before P7: STOP unless 2.11 rows 7 and 16 are both ruled.** If row 16 is ruled as
  recommended, P7 builds nothing in this plan: PERF belongs to the automated desk, which follows
  once n exists (design `:393-394`), and gets its own plan then. Any other ruling of row 16 sends the
  plan back for a P7 revision written on row 7's definition.
- **G3, before the first dispatch of U06, U07, U11 or U13: STOP unless TO12 is ruled.** Those four
  carry the edits TO12 names (the Caddyfile, compose and `deploy.ps1`; the Intel redirect; the
  publish hook in `_flush_ledger`; the alert write). If TO12 is ruled as recommended, each is
  dispatched to DeepSeek through Cline like every other unit, as the single-concern unit its brief
  already is, with its red test, and the batch review runs before the deploy that carries it.
- **G4, before the first landing on `main`: STOP unless TO13 is ruled.** If TO13 is ruled as
  recommended, units chain on the integration branch `tower/integration` and land on `main` in three
  batches, each after one `opus-code-reviewer` review at `high` over its range: batch 1 is U01 to
  U06 before the first deploy, batch 2 is U07 to U17 before the second, and the sprint close covers
  the rest. Building units in worktrees doesn't wait for G4.

### Deliverables

1. **P0, the kit (U01 to U03):** the three inversions, P0a's configuration, and the 110 moves of
   `tasks/tower-plan/kit-manifest.json` into `frontend/packages/kit/src/`, one layer per commit,
   with `frontend/DESIGN.md`'s paths moved.
2. **P1, Tower (U04, U05):** the 48 Intel files copied to `frontend/apps/tower/src/case/`; Tower's
   Vite, TypeScript, Vitest, ESLint and knip configuration and its `dev:tower` and `build:tower`
   scripts; its shell with `basename="/tower"`, routes `/:product/case` and `/:product/specialists`,
   `/` to `/gc/case`, the rail and the TERMINAL link; the adapt commits (CASE and SPECS labels and
   links, 20 declarations at `var(--fs6)`, the stylesheet walk's third root and its per-root guard);
   and `frontend/scripts/headless-tower.mjs`.
3. **P2, hosting (U06), one commit:** the Caddy Tower block, the compose mount, `deploy.ps1`
   building, swapping and rolling back both apps and smoking three paths, the two `.gitignore`
   lines, and the `AGENTS.md` live-path bullet.
4. **P3, the removal (U07, U08):** the TO6 redirects; the red shell tests; Intel removed from the
   terminal with the TOWER link in its rail slot, the kit comments reworded, and the six headless
   scripts updated.
5. **P4, the backend reads (U09 to U11):** `_WIRE_COLUMNS["mech_directives"]`; the
   `ledger_gate_decisions` history domain; the LEDGER topic published from `_flush_ledger`.
6. **P6, MONITOR (U12 to U17):** the alerts table in the next free migration; its write in
   `_send_monitoring_alert`; the alerts history domain and the MONITORING_ALERT topic; the
   `system_metrics` domain; the MONITOR page.
7. **P5 (U18 to U21)** behind G1, and **P7** behind G2. Their briefs are written by a revision of
   this plan once the gate opens (the unit map says why).

### Checks that decide done

1. P0: `titles.mjs` against the pre-P0 report prints `IDENTICAL` with `before=2697`; `tsc -b` exits
   0; `npm run lint` prints exactly the 8 baseline errors; `npm run knip` prints exactly the baseline
   sets; each planted boundary failure prints one `no-restricted-imports` error; the 13 headless
   scripts that pass before P0 pass after it, and the seven that fail before it (W75) print the
   same failed-assertion lines after it.
2. P1: the `terminal` and `kit` projects' titles are `IDENTICAL` to the P0 report; the `tower`
   project passes every test; `tsc -b` exits 0; lint prints exactly the 12-error set; knip prints
   exactly the baseline sets; `headless-tower.mjs` prints a nonzero assertion count and `failed=0`;
   `git grep -n -E "font-size: *0\.(5|4375|46875)rem" -- frontend/apps` prints nothing.
3. P2: `caddy adapt` in the pinned image exits 0; after the deploy `/tower/` answers 200 with
   `BookSmart Tower` in its body, `/tower` answers 308 to `/tower/`, and `/tower/gc/case` answers 200
   with the same marker; the operator confirms Tower, a separate tab included.
4. P3: the freeze check prints 0; the suites pass; `git grep -i intel -- frontend/src
   frontend/packages` prints exactly the two GPU lines; `/gc/intel` answers 308 to `/tower/gc/case`
   and `/nq/intel/specialists` 308 to `/tower/nq/specialists`; lint is back to the 8-error set; the
   operator confirms.
5. P4 and P6's backend: each unit's named pytest files pass, `ruff check --no-cache src scripts
   tests` is clean, both contract suites pass, and the full pytest run passes.
6. P6: the migration carries the number allocated at the freeze and `alembic current` in the
   container prints it after the deploy; the MONITOR page's tests pass and `headless-tower.mjs`
   covers it.
7. G1 and G2 are each ruled before their phase starts, or the phase hasn't started.

### Anti-goals

- No new npm dependency in P0 to P3 (TD3); no Tailwind, shadcn or Motion (TD10); no chart library
  (TD8).
- The two GPU lines (`uploadRange.ts:17`, `uploadRange.test.ts:304`) and
  `bench-heatmap-rederive.mjs` stay untouched (TD11).
- P0 edits no assert (TD13). The terminal's behaviour doesn't change in P0 to P2.
- No `git stash`, no `git cherry-pick` for landing, no junction to `node_modules` (TD14).
- No bare `npm run build`, no `deploy.ps1 -Force`, no edit under `config/` or `skills/`, no `.env*`
  read or write.
- Tower never calls `emission_check` and never recomputes the ledger (F39); `inputs_json` stays off
  the wire (TD9 item 1).
- The alert write can't lose the alert it records: a failure is logged and delivery goes ahead.
- No page, tab or route for JOURNAL, CHAT, LIBRARY, SIGNALS or SETTINGS, and no top-bar prices.
- No edit to `tasks/tower-design-2026-09-11.md` (the coordinator's file).

```
STATUS: in progress
LAST UPDATED: 2026-09-25T19:30:14Z, CONTRACT (unfrozen, Departures 1-12, gates G1-G4, deliverables 1-7) and Working notes W1-W90 (no Premises, Decisions, unit map or Risks section exists yet); in tasks/tower-plan/: check.mjs (with the `clean` kind, W88), titles.mjs, kit-move.mjs, kit-manifest.json, apply-edits.mjs, commit-step.mjs, U00-rules.md, U01-inversions.md, U02-p0a-config.md, U03-kit-move.md (all four briefs dry-run on scratch)
TOOLS: PowerShell answered `git rev-parse HEAD` = 0eba24bb8aead90fc2bdd22b4c2daa4a5dfead89 at 2026-09-25T16:43Z, 27acda26 at 17:20Z, 6671fc1f at 17:43Z through 19:19Z (docs and task files only between; `git log 0eba24bb..HEAD -- frontend src tests scripts deploy` counts 0); Bash returned empty on the same command (not trusted this run)
DECIDED: alert row written in MonitoringService._send_monitoring_alert (W24); system_metrics domain requires component and metric_name (W25); LEDGER event GateDecisionLogged in episodes/ledger.py (W27); check runner (W46); layers L0-L5 (W47, counts W57); setup.ts include (W48); tsconfig.kit.json at L0 (W49); ESLint regex boundaries (W50, W64); knip (W51); P1 CSS adapt (W52); Popover stays terminal (W55); apply-edits (W60); guard in P1 (W61); commit-step and docs mode (W62); U03 one dispatch (W66); no kit env.d.ts (W67)
OPEN: next: write the unit map, then Premises, Decisions and Risks; then write and dry-run U04 onward on scratch (none written yet). Unit numbering in the CONTRACT is provisional until the unit map exists. P0's headless check is settled (W75)
```

## Working notes

Established this run, each against `0eba24bb` unless it says otherwise. Wrong notes are marked
wrong, never deleted.

- W1. Bash returned empty on `git rev-parse HEAD`; PowerShell returned
  `0eba24bb8aead90fc2bdd22b4c2daa4a5dfead89`. PowerShell is the shell for this run.
- W2. Read in full: `tasks/tower-design-2026-09-11.md` (785 lines), `tasks/tower-autodesk-2026-09-23.md`
  (686), `tasks/tower-inflight-2026-09-25.md` (887), `tasks/operator-rulings.md:8281-8690`.
- W3. Import graph of `frontend/src` built by a read-only script (scratchpad `imports.py`): 489
  `.ts`/`.tsx`/`.css` files. Intel's imports from outside `features/intel` are exactly TD2's seed
  list (26 targets); only `app/App.tsx:10`, `app/SectionRoute.tsx:11` and `app/DetailRoute.tsx:9`
  import Intel from outside.
- W4. TD2's seed set closes over 27 more files. Two edges carry terminal concerns and need an
  inversion: `services/ws/topics.ts:9` and `products/productContext.ts:2` import `SectionId` from
  `app/sections.ts` (F31's per-app table), and `theme/uiScale.ts:15` and `store/ui.ts:3` import
  `UiScalePct` from `types/settings.ts`, which imports `store/chartSettings`, `store/drawings` and
  `store/eventFilters` (the last imports `features/orderflow`). Every other closure file has no
  terminal import: `store/theme`, `store/collapse`, `store/staleness`, `store/ui`, `lib/viewCache`,
  `products/tradingDay`, `types/hello`, `services/auth/login`, `shell/authMessages`,
  `components/Seg` (+css), `components/toastContext`, `features/intel/signalCard`.
- W5. `useProduct().section` is read by `shell/PeekDock.tsx:73` and `shell/ProductSwitcher.tsx:23`,
  both as a plain string (`PeekCardProps.section: string | undefined` at `:96`; a template
  literal at `ProductSwitcher.tsx:37`). So widening the kit's `section` to `string | undefined`
  is type-safe for every reader.
- W6. `ConnectionManager.ts:24` uses only `dedupeTopics` from `topics.ts`; `HeatmapDevPage.tsx:23`
  only `liveHeatRequested`; `providers.tsx:13` and `ProductProvider.tsx:9-14` use
  `activeProductTopics`, `liveHeatRequested`, `PEEK_TOPICS`, `WATCHLIST_TOPICS`.
- W7. Tower needs `parseProductFacts` (`types/guards.ts`) to seed HELLO facts for
  `useSignalFeed(active, facts[active]?.root_symbol)` (`App.tsx:43`); `types/guards.ts` imports only
  kit files (`lib/guard`, `types/events`, `types/hello`), so it joins the kit.
- W8. Final kit closure (scratchpad `kitset.py`, with the four edges of W4 cut): 76 non-test files.
  34 test files import only kit files and move with it, plus `theme/tokens.cssContract.test.ts`
  (no imports, so absent from the graph). 77 test files stay in the terminal and import kit
  files. Outside-to-kit import edges: 691 across 214 files (top targets `products/registry` 72,
  `app/dataSourceContext` 51, `lib/guard` 44, `types/events` 37, `test/shellHarness` 33). A
  hand edit of 691 specifiers is not a weak-model task, so the move is a Node codemod.
- W9. Vitest baseline, full run from `frontend/` on 2026-09-25: 2,697 tests in 200 files, all
  passed, exit 0, 168,738 ms wall. Intel is 238 tests in 24 files. `theme/`: `theme.test` 11,
  `tokens.cssContract` 2, `uiScale.cssContract` 6, `uiScale.test` 5. `app/`: `providers` 2,
  `router` 6, `shellIntegration` 4. Every test file is under `frontend/src`.
- W10. Hooks don't score a TS move: `scripts/comment_budget.py` scores `*.py` only and
  `scripts/test_hygiene.py` only `tests/`. `scripts/check_encoding.py` runs on every staged path:
  mojibake on added lines, and a BOM gained against HEAD. `frontend/src` holds 0 BOM files; 361
  of 489 files are CRLF in the working tree and `core.autocrlf=true`. So the codemod must be
  Node, and must write bytes back unchanged apart from the specifier edits.
- W11. `theme/uiScale.cssContract.test.ts` walks `join(process.cwd(),'src')` and imports `FS_MAP`
  from `features/chart/engine/types` (a terminal file), so it stays in the terminal and gains a
  second root. `theme/tokens.cssContract.test.ts` reads `join(process.cwd(),'src','theme',
  'tokens.css')`; it moves to the kit and reads its neighbour through `import.meta.url`.
  `services/mock/cobParity.test.ts` resolves its serializer path relative to its own file, so
  the move adds two `../`. `services/mock/fixtures/contract.test.ts` and `gatedAttempt.test.ts`
  read `cwd/contract/ws_contract.json`, which the move doesn't change.
- W12. Tower's live topic set, from the `subscribe` calls in `features/intel` and `shell/`:
  MARKET_BRIEF (`useBriefs.ts:112`, `useSpecialistCycles.ts:232`), SIGNAL_UPDATED
  (`useSignalEvents.ts:82`, `useSignalFeed`), SIGNAL_CREATED (`useGatedAttempts.ts:94`,
  `useSignalFeed`), KILLZONE_UPDATE (`useMarketState.ts:153`), and HELLO plus `get_hello` for
  facts. PRICE_TICK is read only by the terminal's `ProductSwitcher` and `PeekDock`.
- W13. `app/providers.tsx` (155 lines) holds `Providers` (theme boot plus toast) and
  `DataSourceProvider`, which reads `isSectionId` from `app/sections` (`:5`, `:58-60`), calls
  `activeProductTopics` (`:113`), wires `heatMailboxes` from `features/heatmap` (`:14`, `:101`)
  and starts `SettingsSync` (`:106`). All four are terminal concerns, so Tower writes its own
  provider rather than importing this one. `app/App.tsx:43` mounts `useSignalFeed` at the
  shell. `main.tsx:1-7` imports the fonts and the two theme stylesheets, then
  `applyStoredTheme()` and `applyStoredUiScale()` before first paint.
- W14. Correction to W8: `services/ws/topics.test.ts` does NOT move with the kit. Its two
  `describe` blocks test `topicsForSection`, `activeProductTopics` and `liveHeatRequested`, which
  are terminal concerns (inversion A below). So 33 test files move, plus
  `theme/tokens.cssContract.test.ts` = 34 files; `topics.test.ts` is renamed to
  `app/sectionTopics.test.ts` and stays in the terminal.
- W15. Inversion A (topics). `services/ws/topics.ts` (116 lines): `:9` imports `SectionId`;
  `BASE_TOPICS` `:20-29`, `SECTION_TOPICS` `:31-58` (intel is `:57`), `topicsForSection`
  `:61-63`, `HEAT_TOPIC` `:72`, `liveHeatRequested` `:87-89`, `activeProductTopics` `:97-103`,
  `WATCHLIST_TOPICS` `:106`, `PEEK_TOPICS` `:109`, `dedupeTopics` `:111-115`. Only
  `ConnectionManager.ts:24` (a kit file) needs `dedupeTopics`. Decision: a new terminal file
  `src/app/sectionTopics.ts` takes everything but `dedupeTopics`; the kit's `topics.ts` keeps
  `dedupeTopics` alone. Importers to repoint: `app/providers.tsx:13`, `products/ProductProvider.tsx:14`,
  `features/heatmap/HeatmapDevPage.tsx:23`.
- W16. Inversion B (section). `products/productContext.ts:2` imports `SectionId` and `:16` types
  `section: SectionId | undefined`. Decision: delete `:2`, type `:16` as `string | undefined`.
  `ProductProvider.tsx:38` computes its own `SectionId` local for `activeProductTopics`, so the
  terminal keeps its narrow type where it matters (W5 lists every reader).
- W17. Inversion C (ui scale). `store/ui.ts:3` imports `UiScalePct` from `types/settings.ts`,
  which defines it at `:35` and uses it at `:38`. Decision: define
  `export type UiScalePct = 90 | 100 | 110;` in `store/ui.ts`; `theme/uiScale.ts:14-15` imports it
  from `../store/ui`; `types/settings.ts:35` becomes a re-export so `settingsSync.ts:55` and
  `SettingsPage.tsx:15` don't change.
- W18. Vitest `projects` probe (scratchpad `vp-probe-7f3a/`, vitest 3.2.7): a project with
  `extends: true` inherits the root `define`, `plugins`, `environment`, `setupFiles`,
  `restoreMocks` and `env`; `process.cwd()` inside a project test is the launch directory; a whole
  run with one project that has no test files exits 0; `--project <empty>` prints "No test files
  found, exiting with code 1".
- W19. Tool versions in `frontend/node_modules` on 2026-09-25: vitest 3.2.7, vite 8.1.4,
  typescript 6.0.3, eslint 9.39.5, typescript-eslint 8.63.0, knip 6.26.0, react-router 7.18.1,
  @vitejs/plugin-react 6.0.3, jsdom 29.1.1, zustand 5.0.14, react 19.2.7.
- W20. Frontend gate baselines on HEAD, run from `frontend/` on 2026-09-25 (scratchpad
  `tsc-0925.log`, `lint-0925.log`, `knip-0925.log`): `npx tsc -b` exit 0 in 25,067 ms;
  `npm run lint` **exit 1 in 51,774 ms with 8 errors in 6 files** (`components/RangePicker.tsx:20`
  react-refresh, `features/chart/MarkerInfoCard.test.tsx:103` unused var,
  `features/chart/MarkerInfoCard.tsx:60` react-refresh, `features/heatmap/chart/useChartHeatmap.ts:121`
  set-state-in-effect, `features/intel/SignalBoard.bias.test.tsx:125,136,137` non-null assertion,
  `features/intel/useSignalRange.ts:117` set-state-in-effect); `npm run knip` **exit 1 in 16,289 ms**
  (1 unused file `scripts/headless-uiscale.mjs`, 23 unused exports, 7 unused exported types, 1
  configuration hint "react-markdown ... Remove from ignoreDependencies"). So lint and knip are
  red before any Tower work; every gate in this plan is stated against these sets, never as
  "exit 0".
- W21. `scripts/hooks/pre-commit` runs no frontend gate: encoding, contract freeze, then ruff,
  comment budget and test hygiene on staged `*.py` only. Lint, tsc, vitest and knip are run by
  hand.
- W22. TD9 item 1, mech_directives wire. `normalize_mech_directive_history`
  (`history_api.py:775-794`) returns seven fields; `DOMAINS["mech_directives"]` is `:961-968`;
  `_WIRE_COLUMNS` (`:1007-1047`) has no `mech_directives` key, so `:1442-1448` falls back to
  `select(model)` and loads every column including `inputs_json` and `narrative_envelope`. The
  drift guard pattern is `tests/websocket/test_history_specialists.py:519-545` (specialist
  findings) and `tests/websocket/test_history_pattern_episodes.py:314-334`.
  `StagingMechDirectiveModel` is `core/booksmart_data_models.py:286-341`.
- W23. MONITOR in the mockup (`docs/tower-mockup.html:1232-1294` at `b3dceb55`): an "Alerts by
  day" panel with a LIVE/1D/3D/1W/1M seg, a stacked severity chart `#monSeverity`, and a table
  Severity, Rule, Value, Product, Fired, Sent to; tiles Cycles today, Defer share, Brief provider,
  Tape vs peers, GC contract, ES and NQ contract; a Components table (Rithmic bridge, Pinned
  contracts, Database, Options, Feed lag, Recorder, Event loop, Memory, Stack-down page). Rule
  names shown are the `_THRESHOLDS` keys (`bridge.feed_age_seconds`, `db.tape_dark_against_peers`,
  `recorder.ingest_loss_rows`).
- W24. Alert seams (`src/booksmart/monitoring/service.py`). The threshold path
  `_evaluate_thresholds` (`:1198-1265`) holds rule id (`:1204`), value (`:1213`), severity and
  message (`:1249-1250`) and calls `_send_monitoring_alert(severity, message)` (`:1253`).
  `_safe_alert` (`:1269-1289`) schedules `_deliver_alert` (`:1297-1301`) for the reconnect rate
  (`:1332`, WARNING), `notify_indicator_reset` (`:1356`, INFO) and the pipeline duration (`:1388`,
  WARNING). `_send_monitoring_alert` (`:1291-1295`) renders and calls `broadcast_monitoring`.
  `TelegramBot.broadcast_monitoring` (`telegram/bot.py:679-688`) is also reached by start/stop
  (`service.py:496`, `:502`), the heartbeat (`:1418`), `signal_attempts_digest.py:39`, and
  `main.py:1175`, `:4204`, none with a severity, and it sees only rendered text. DECISION: the
  alert row is written in `_send_monitoring_alert`, not in `broadcast_monitoring` (a TD9 item 3
  departure; see Departures).
- W25. `system_metrics` shape: time, component, metric_name, instrument (all four the primary key),
  value Numeric(20,4), labels JSONB. A dotted key is two columns. Volume measured in the first
  segment of this run: 94 distinct metrics, about 200k rows per product per day. DECISION: the
  history domain requires `component` and `metric_name` params and projects four columns.
- W26. `history_api.py` keying: `_DomainSpec` `:803-816`; `_resolve_key` `:1315-1358` returns
  `f"{explicit or self._active_root()}%"` for an optional, product-stamped domain; `_load_rows`
  `:1389-1467` applies per-domain params at `:1415-1437` and the wire projection at `:1442-1448`;
  an unknown domain raises `BadRequestError("unknown_domain")`; an empty page ends history.
- W27. LEDGER topic design. `EmissionDecision` (`episodes/ledger.py:243-283`) and `EpisodeArmed`
  (`:286-298`, placed there to avoid an import cycle with `events.py`). `gate_decision_to_row_dict`
  (`core/models.py:846-879`) is the 15-field row. `_flush_ledger` stores then arms
  (`runner.py:776-777`) inside the try at `:744-784`. `_record` returns early while seeding
  (`runner.py:646-647`), so a seeding check on a publish from `_flush_ledger` is dead code. The
  episodes publish allowlist `_SANCTIONED_PUBLISH` (`tests/episodes/test_episode_runner.py:387-392`)
  is compared by equality at `:475-510`, so adding a publish is red until the allowlist names it.
  The EPISODE serializer and normalizer ship the stamp as `ts` (`history_api.py:644-673`).
- W28. P7 evidence. The instrument of record is a host script that runs `docker compose` through
  a subprocess (`scripts/replay_ledger.py:41`, `:66-72`); nothing under `src/` can call it. The
  edge-confirmation round is HELD (`tasks/edge-confirmation-2026-09-23.md:151`).
- W29. v1 pages. The design's P1-P7 carry CASE, SPECS (P1 copy, P5 redesign), MONITOR (P6), PERF
  (P7). JOURNAL, CHAT, LIBRARY, SIGNALS and SETTINGS are in no design phase. Top-bar prices need
  PRICE_TICK for the inactive products, which only the terminal's peek subscribes (W12).
- W30. Correction to W11: `theme/tokens.cssContract.test.ts` moves to the kit and keeps its
  `process.cwd()` style: `:21` becomes `join(process.cwd(), 'packages', 'kit', 'src', 'theme',
  'tokens.css')`. `import.meta.url` also works under vitest (`services/mock/cobParity.test.ts:24`
  uses `dirname(fileURLToPath(import.meta.url))`), but the cwd form is a one-token arrange edit
  and matches the file. Scratchpad `kitset.json` still lists `src/services/ws/topics.test.ts` among
  the tests; W14 overrides it (the file stays, renamed).
- W31. Frontend config files, read in full: `frontend/vite.config.ts` (36 lines: `:1-10` read
  `package.json` for the version; `:13-35` `define __APP_VERSION__`, `plugins [react()]`, the `/ws`
  proxy to `https://localhost` with `ws`, `changeOrigin`, `secure:false`, an `Origin` header; no
  `base`, no `outDir`, no alias). `frontend/vitest.config.ts` (22 lines: `define __APP_VERSION__
  'test'`, `plugins [react()]`, `environment jsdom`, `setupFiles ['./src/test/setup.ts']`,
  `restoreMocks true`, `env {VITE_USE_MOCK:'true'}`). `frontend/tsconfig.json` is
  `{"files":[],"references":[app,node]}`; `tsconfig.app.json` has `include ["src"]` at `:27`,
  `types ["vite/client"]`, `noEmit`, `allowImportingTsExtensions`, `verbatimModuleSyntax`,
  `erasableSyntaxOnly`, strict and `noUnused*`, no `paths`; `tsconfig.node.json` includes only
  `vite.config.ts`. `frontend/eslint.config.js` (31 lines) ignores `['dist', '.artifacts',
  'node_modules']`. `frontend/knip.json` is `{"project": ["src/**/*.{ts,tsx}",
  "scripts/**/*.mjs"], "ignoreDependencies": ["react-markdown"]}` with no `entry` (knip reads
  vite's `index.html` and vitest's config through its plugins).
- W32. `frontend/src/vite-env.d.ts` (20 lines) holds `/// <reference types="vite/client" />`,
  `ImportMetaEnv` with `VITE_USE_MOCK?`, `VITE_WS_URL?`, `VITE_MOCK_DEMO_MODE?`, and
  `declare const __APP_VERSION__: string;`. Kit files read `import.meta.env`
  (`products/registry.ts:31`, `shell/AuthGate.tsx:13`, `services/ws/ConnectionManager.ts:245,247`);
  `__APP_VERSION__` is read only by `SettingsPage.tsx:337` (terminal). DECISION: the kit gets its
  own `packages/kit/src/env.d.ts` with the vite reference and `ImportMetaEnv` (no
  `__APP_VERSION__`); the terminal keeps `src/vite-env.d.ts` unchanged. Two identical
  `interface ImportMetaEnv` declarations merge, so both in one program is legal.
- W33. tsconfig layout. An empty `include` errors (TS18003 "No inputs were found"), so
  `tsconfig.kit.json` can't land before a kit file exists. DECISION: P0a adds only
  `"paths": {"@booksmart/kit/*": ["./packages/kit/src/*"]}` to `tsconfig.app.json` plus the vite
  and vitest aliases; the FIRST move commit (layer 1) adds `frontend/tsconfig.kit.json` and its
  reference in `frontend/tsconfig.json`. The terminal program already pulls kit files in through
  imports, so `tsc -b` checks them either way; `tsconfig.kit.json` makes a kit file nobody
  imports still get checked.
- W34. Kit path mapping. `frontend/src/<p>` goes to `frontend/packages/kit/src/<p>` unchanged,
  except `src/features/intel/{signalCard.ts, useSignalFeed.ts, signalReducer.test.ts,
  useSignalFeed.test.tsx}`, which go to `packages/kit/src/signals/`, so no kit path contains
  "intel" (the P3 exit grep covers `frontend/packages`). Worker construction
  `new URL('./worker.ts', import.meta.url)` in `ConnectionManager.ts` stays valid because
  `worker.ts` moves with it into the same directory.
- W35. Ignore state (`git check-ignore -v`, 2026-09-25): `frontend/apps/tower/dist/x` is ignored by
  `frontend/.gitignore:11` (`dist`); `frontend/apps/tower/dist.next/x` and
  `frontend/apps/tower/dist.rollback/x` are NOT ignored. Root `.gitignore:59-61` name only
  `frontend/dist/`, `frontend/dist.next/`, `frontend/dist.rollback/`. DECISION: P2 adds the two
  Tower lines after `:61`.
- W36. `scripts/deploy.ps1` (719 lines). `$FrontendDir`, `$Dist`, `$DistNext`, `$DistRollback` are
  script-level variables. `Build-Spa` `:310-351` sets `VITE_USE_MOCK=false` and
  `VITE_MOCK_DEMO_MODE=false`, clears `VITE_WS_URL`, runs `npm ci` then
  `npm run build -- --outDir dist.next --emptyOutDir` inside `frontend`, exits 1 on either
  failure, and checks `dist.next/index.html`. `Swap-SpaDist` `:353-382`, `Restore-SpaDist`
  `:384-397`, `Recreate-Caddy` `:399-407`, the `-Rollback` block `:409-448`. Calls: `Build-Spa`
  `:509`, `Swap-SpaDist` `:583`, `Recreate-Caddy` `:591`, `Restore-SpaDist` on health-gate
  failure `:641`. The caddy edge check `:667-703` only warns; the only HTTP probe today is the
  admin-API wget at `:696`.
- W37. `deploy/Caddyfile` (92 lines, tab-indented): site `{$CADDY_DOMAIN}` `:42`, `encode` `:43`,
  `root * /srv/booksmart-ui` `:46`, headers and CSP `:59-65`, `@public` HSTS `:70-71`,
  `handle /ws/gc*|es*|nq*` `:75-83`, catch-all `handle { try_files {path} /index.html;
  file_server }` `:87-90`. The container runs `caddy run --config /etc/caddy/Caddyfile --adapter
  caddyfile` with no `--watch`, so a Caddyfile edit takes effect at a caddy recreate.
  `deploy/docker-compose.caddy.yml` pins `caddy:2.11.4@sha256:af5fdcd7...` and mounts
  `./deploy/Caddyfile:/etc/caddy/Caddyfile:ro` (`:48`) and `./frontend/dist:/srv/booksmart-ui:ro`
  (`:54`).
- W38. Live edge probe, 2026-09-25: `/tower/` answers 200 TODAY through the terminal's SPA
  fallback (`try_files {path} /index.html`). So a status-code smoke can't tell Tower is served.
  DECISION: Tower's `index.html` title is `BookSmart Tower` and the smoke asserts that string in
  the `/tower/` body; the terminal's title is `BookSmart Terminal` (`frontend/index.html`).
  `CADDY_DOMAIN` on this host is `localhost` (name read, value checked, not printed elsewhere).
- W39. Contract-test mechanics. Python requires only a subset: `test_every_contract_event_has_a_fixture`
  (`tests/websocket/test_frontend_contract.py:219-221`) is `set(CONTRACT["events"]) ==
  set(_serializer_event_payloads())`, and `test_every_contract_history_domain_is_registered`
  (`:390-391`) is `set(CONTRACT["history"]) == set(DOMAINS)`. The frontend
  `services/mock/fixtures/contract.test.ts` (182 lines) requires EXACT key equality between each
  mock event or history row and the contract, plus set equality (with a derived length) between
  `CONTRACT_EVENT_TYPES`/`CONTRACT_HISTORY_DOMAINS` and the contract keys. So a contract entry
  alone turns both suites red, which is the red commit.
- W40. EPISODE precedent: red `56fe8899` (contract entry, `make_episode()` in
  `tests/websocket/_events.py`, the `_serializer_event_payloads` line at `:122`, tests in
  `tests/websocket/test_new_events.py`); green `00bc7344` (serializer, `EVENT_TYPES`), `021fbe95`
  (`_HISTORY_TYPES`), `a403a93c` (frontend: `types/events.ts` `CONTRACT_EVENT_TYPES` plus interface
  plus `WireEventMap`, `types/history.ts` `CONTRACT_HISTORY_DOMAINS`, `services/mock/history.ts`
  `CURSOR_FIELD`/`ISO_CURSOR_DOMAINS`/`STEP`/`ROW_BUILDERS`, `services/mock/fixtures/events.ts`
  `EVENT_BUILDERS`). `server.py`: `EVENT_TYPES` `:110-142`, `VALID_TOPICS` `:149-184`,
  `_HISTORY_TYPES` `:274-297`. The mock orchestrator emits by cadence lists
  (`orchestrator.ts:26-58`); EPISODE is in none. DECISION: LEDGER and MONITORING_ALERT join
  `SLOW_EVENTS` so the mock pages show live rows.
- W41. Intel references outside `features/intel` (grep `-i intel` over `frontend/src`, 2026-09-25):
  `app/DetailRoute.tsx:9,13,24`; `app/App.tsx:10,40`; `app/router.test.tsx:15-18,40`;
  `app/shellIntegration.test.tsx:33`; `app/sections.ts:13,102-104`; `app/SectionRoute.tsx:11,32`;
  `store/signals.ts:3,114,115` (comments, kit after P0); `services/ws/topics.ts:57` (moves to
  `app/sectionTopics.ts` in inversion A); `services/mock/history.ts:96,103` (comments, kit);
  `services/datasource/connectionGate.ts:12` (comment, kit); `features/flow/regimeTransition.ts:146`
  (comment); `features/chart/chart.css:449` (comment); and the two GPU lines TD11 keeps,
  `features/heatmap/engine/uploadRange.ts:17` and `uploadRange.test.ts:304`.
- W42. `theme/uiScale.cssContract.test.ts` (214 lines): `:22` imports `FS_MAP` from
  `../features/chart/engine/types`, `:25` `SRC = join(process.cwd(), 'src')`, `EXEMPT` `:28-54`
  keyed `<src-relative path> :: <selector>`, `cssFiles` `:78-84`, `rootTokens` `:109-117` reads
  `join(SRC,'theme','tokens.css')`, the walk `:136-144` uses `relative(SRC, file)`. After P0 the
  kit's CSS (`theme/base.css`, `theme/tokens.css`, the eight component sheets, `LoginScreen.css`)
  sits outside `SRC`, so the test would silently stop scanning it. DECISION: in the move commit
  that carries the CSS, the test gains a root list (`src`, `packages/kit/src`; P1 adds
  `apps/tower/src`), keys EXEMPT by the path relative to `frontend/` (`src/...`,
  `packages/kit/src/theme/base.css :: html`), asserts each root yields at least one `.css` file,
  and reads tokens from the kit. Exact text goes in the brief of the move unit that carries the
  CSS (not written yet at this note).
- W43. Coordinator correction received 2026-09-25 about 17:35Z (operator ruling of 2026-09-25,
  verified by the coordinator at origin/main `7e19b7c2`, pushed after this run started): the
  implementer is still DeepSeek V4.1 Flash, but through the Cline CLI, because opencode Go now
  refuses for funds: `cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh
  --auto-approve true "<one-line prompt pointing at the brief file>"`. Consequences for this plan:
  (1) Cline kills any command its leg starts at 30,000 ms with no flag to raise it, so every
  command a brief hands the implementer must be measured well inside 30 s, and anything that
  can't fit is an ORCHESTRATOR step the brief tells the implementer to stop and report at; (2)
  every dispatch names `-m` (Cline saves the last `-m` as the default); the Go-quota log check is
  gone, and a refused Cline leg goes back to the operator with no fallback; (3) the Claude Code
  classifier may refuse a Cline dispatch as an unsafe agent launch, and the orchestrator then hands
  that command to the operator and never routes around it; (4) design section 6 item 8 and the
  section 8 risk row say 120,000 ms, which this plan departs from (flagged at the top).
- W44. Consequence of W43 on already-measured costs: `npx tsc -b` took 25,067 ms on HEAD (W20),
  too close to 30 s and growing with the kit and Tower, and `npm run lint` took 51,774 ms. Both are
  ORCHESTRATOR steps. The implementer's own checks are file-scoped vitest runs, `npx eslint
  <files>`, file-scoped pytest and ruff, `git`, and the codemod, each measured below.
- W45. Command timings, measured 2026-09-25 on this host from `frontend/` (vitest, eslint) or the
  repo root (pytest, ruff), wall time by `Measure-Command`: `npx vitest run
  src/lib/historyRow.test.ts` cold 30,324 ms, warm 5,634 ms; the same through
  `node node_modules/vitest/vitest.mjs run` 4,376 and 3,659 ms (npx costs about 2 s: `npx vitest
  --version` 2,210 ms); `src/app/router.test.tsx` 14,745 and 13,002 ms (6 tests); three `app/`
  tests together 10,235 ms (12 tests); `services/mock/fixtures/contract.test.ts` 3,155 ms (72);
  `features/intel/specialists` 7,352 ms (6 files, 78); the 34 kit test files together 29,665 ms
  (352 tests, too close to the cap); all of `features/intel` 26,580 ms (24 files, 238, too close);
  `npx eslint` on three files 6,030 and 4,985 ms, empty output on a pass; pytest
  `tests/websocket/test_frontend_contract.py` 7,174 ms (66 passed), `test_new_events.py` 3,440 ms
  (33), `test_history_specialists.py` 8,752 ms (21), `test_history_pattern_episodes.py` 12,183 ms
  (10), `tests/episodes/test_episode_runner.py` 6,728 ms (119), `tests/test_monitoring.py`
  12,076 ms (106); `python -m ruff check --no-cache` on six files 631 ms ("All checks passed!").
  Consequences: the first vitest run in a fresh worktree is cold and can pass 30 s, so the
  orchestrator runs one warm-up vitest and one eslint in each worktree after `npm ci` and before
  dispatch; the implementer runs vitest through `node node_modules/vitest/vitest.mjs`, never
  `npx`; a brief never hands it more than about 12 test files in one vitest command.
- W46. Check runner DECISION: `tasks/tower-plan/check.mjs`, a Node wrapper the implementer runs
  for every check. Why: Cline's shell is not known in advance, eslint and `git grep` print nothing
  on a pass, and a command Cline kills returns nothing. The runner kills its own child at
  25,000 ms, always prints a last line `CHECK <kind> exit=<n> ms=<t>` (or `CHECK <kind> TIMEOUT
  after 25000 ms: STOP and report`), and resolves the repo root from its own path. Kinds: `vitest`
  (files relative to `frontend/`), `eslint` (files relative to `frontend/`), `pytest` (sets
  `PYTHONPATH=src`), `ruff` (adds `--no-cache`), `grep` (`git grep -n -I` plus a `MATCHES <n>`
  line). Rejected: raw commands in each brief, because an empty pass is indistinguishable from a
  killed command (AGENTS.md, the Bash premise trap), and PowerShell and POSIX spellings differ.
- W47. P0 layers, computed by scratchpad `layers.py` over the kit graph with the four W4 edges cut:
  no strongly connected component; depth 0 to 5. `services/ws/worker.ts` is depth 0 by its own
  imports but is constructed by `ConnectionManager.ts` through `new URL('./worker.ts',
  import.meta.url)`, which no import graph sees, so it moves in L3 with `ConnectionManager.ts`.
  `test/setup.ts` has no graph edge (it's named in `vitest.config.ts`) and moves in L0. The layer
  table with every file is the manifest `tasks/tower-plan/kit-manifest.json` (not written yet at
  this note): L0 22 non-test plus 8 tests, L1 18 plus 13, L2 10 plus 4, L3 7 plus 2, L4 6 plus 4,
  L5 5 plus 3; 76 non-test and 34 tests in all. A test moves in the layer where its last kit
  import moves.
- W48. `test/setup.ts` imports `@testing-library/jest-dom/vitest`, which is how the terminal
  program gets the jest-dom matcher types: 30 terminal test files use them. `tsconfig.app.json`
  includes only `src`, so once `setup.ts` moves the terminal program loses those types. DECISION:
  the L0 commit adds `"packages/kit/src/test/setup.ts"` to `tsconfig.app.json`'s `include`. The
  kit program includes the whole kit, setup included.
- W49. DECISION, the L0 commit also adds `frontend/tsconfig.kit.json` (a copy of
  `tsconfig.app.json` with `tsBuildInfoFile ./node_modules/.tmp/tsconfig.kit.tsbuildinfo`,
  `include ["packages/kit/src"]`, and no `paths` because the kit never imports itself through the
  alias) and its reference in `frontend/tsconfig.json`, plus `packages/kit/src/env.d.ts` (W32).
  This supersedes W33's "the FIRST move commit (layer 1)": the first move commit is L0.
- W50. ESLint boundary DECISION (P0a): core `no-restricted-imports` with `patterns: [{ regex,
  message }]` (ESLint 9.39.5 supports `regex`), scoped by `files`: kit files forbid
  `(^|/)(src|apps)/` and the app alias `@booksmart/tower`; terminal files (`src/**`) forbid
  `(^|/)(apps|packages)/`, so the terminal reaches the kit only through `@booksmart/kit/`; Tower
  files (`apps/tower/**`, from P1) forbid `(^|/)(src|packages)/`. The planted failures are the
  orchestrator's, uncommitted, one per forbidden direction.
- W51. knip DECISION (P0a): add `packages/kit/src/**/*.{ts,tsx}` to `project` and
  `"paths": {"@booksmart/kit/*": ["packages/kit/src/*"]}`; P1 adds `apps/tower/src/**/*.{ts,tsx}`
  and Tower's `index.html` entry. knip 6.26's vitest plugin reads inline `test.projects` and each
  project's `include` as entries (`node_modules/knip/dist/plugins/vitest/index.js`), so no explicit
  test entry is needed.
- W52. P1 CSS adapt: the copied `intel.css` has `font-size: 0.5rem` at `:72,73,102,105,109,119,125,
  152,158,163,177` (`:102` and `:152` with `!important`) and `0.4375rem` at `:141,178`;
  `specialists.css` has `0.5rem` at `:28,47,53,60,97` (`:28` and `:47` with `!important`) and
  `0.46875rem` at `:100,103`. That's 20 declarations, all below `--fs6` (`0.53125rem`,
  `tokens.css:79`), so under 5.1's floor each becomes `var(--fs6)`. Their radii are already
  `var(--radius*)` or `50%`.
- W53. `services/mock/cobParity.test.ts:23-26` resolves `serializers.py` four levels up from its own
  directory; in `packages/kit/src/services/mock/` it is six levels below the repo root, so the L2
  commit changes `'../../../../src/booksmart/websocket/serializers.py'` to
  `'../../../../../../src/booksmart/websocket/serializers.py'` (an ARRANGE edit, not an assert).
- W54. SETTINGS isn't needed in v1: the theme persists in `localStorage` under `booksmart.theme`
  (`store/theme.ts:55`) and the UI scale under `booksmart.ui` (`store/ui.ts:22`), both kit stores,
  and Tower is served from the same origin, so a choice made in the terminal's settings reaches
  Tower on its next load.
- W55. Departure found: design 5.1 puts `Popover` in P5's kit unit, but `components/Popover.tsx` is
  not in the kit closure (no kit or Intel file imports it; scratchpad `kitset.py`). DECISION: it
  stays in the terminal, and P5's kit unit leaves it out; its radius and shadow stay a terminal
  Known departure. Listed under Departures.
- W56. The design file changed after this run started: `934c4a12` rewrote sections 1.3, 1.4, 6
  item 8, 7 and 8 to say Cline and 30,000 ms, and F19 now names both caps. So against HEAD the
  120,000 ms text the coordinator asked to flag is gone; the flag stays at the top because the plan
  was dispatched against `0eba24bb`, where it stood. The design's F20 says `tsc -b` takes 17,127 ms;
  this run measured 25,067 ms (W20).
- W57. Corrections. **W47's per-layer counts are WRONG**: they left out the CSS that moves with its
  component and counted L0 as 22. The manifest `tasks/tower-plan/kit-manifest.json` (written, 110
  moves) holds L0 21 non-test plus 8 tests, L1 23 plus 13, L2 12 plus 4, L3 7 plus 2, L4 7 plus 4,
  L5 6 plus 3; a component's `.css` moves in its `.tsx` file's layer. **W42's "key EXEMPT by the
  path relative to `frontend/`" is WRONG and superseded**: the sweep keeps each key relative to
  the root it was found under, so `theme/base.css :: html` still matches once `base.css` sits under
  `packages/kit/src`, EXEMPT (`:28-54`) is unchanged, and no assert changes. The added guard (each
  root yields at least one `.css` file) sits inside the existing sweep `it`, so the test title set
  is unchanged.
- W58. Written this run: `tasks/tower-plan/kit-manifest.json` (from scratchpad `mkmanifest.py`),
  `tasks/tower-plan/kit-move.mjs` (the codemod: TypeScript's parser finds import and export
  declarations, dynamic `import()`, `vi.mock`/`doMock`/`unmock`/`doUnmock`/`importActual`/
  `importMock`, `import('x')` types and `new URL('x', import.meta.url)`; it rewrites only a
  specifier whose importer or target moves, kit to kit relative, terminal to kit
  `@booksmart/kit/<path>`, and dies on kit to app; it edits inside the quotes only so line endings
  and bytes are kept; `verify` resolves every specifier and reports UNRESOLVED and BOUNDARY
  lines), and `tasks/tower-plan/check.mjs` (W46). No kit file imports JSON: the only JSON imports
  under `frontend/src` are `features/chart/GoldenChartPage.tsx:16` and
  `features/chart/engine/ChartEngine.test.ts:21`, both terminal (grep 2026-09-25).
- W59. Scratch dry-run copy: scratchpad `towerdry/` is a git repo (`4d88e9b` base: `frontend/`,
  `src/`, `tests/` copied from HEAD with `node_modules`; `e779816` adds `tests/fixtures/heatmap`).
  The first baseline there exited 1 because `bkh2.test.ts` and `fetchHeatmapHistory.test.ts` read
  `<repo>/tests/fixtures/heatmap/bkh2_golden.bin`, so the frontend suite reads two paths outside
  `frontend/`: `tests/fixtures/heatmap/` and `src/booksmart/websocket/serializers.py` (W53). With
  the fixtures present the baseline passed: `titles.mjs` on the report prints `before=2697
  after=2697 ... not-passed-before=0 ... IDENTICAL`, 123,259 ms wall. A cold single vitest file in
  that fresh copy took 24,512 ms, which confirms W45's warm-up rule.
- W60. DECISION, `tasks/tower-plan/apply-edits.mjs`: every find/replace, create, copy, move and
  delete in a brief is written as a block inside the brief itself, and the implementer applies a
  step with `node tasks/tower-plan/apply-edits.mjs <brief> <step>`. The script checks every find
  occurs exactly once (after matching the file's line endings) before it writes anything, applies
  the step, stages the paths, and ends with one `APPLY` line. Why: 361 of 489 files are CRLF
  (W10) and Cline's replace tool is unmeasured on them; a weak model transcribing 30 edits is the
  likeliest failure; and the dry run then validates the brief itself, not a copy of it. Rejected:
  prose find/replace applied by the model's own edit tool (both risks above), and a JSON edit file
  beside each brief (a second copy of the text a reviewer reads, which can drift from it).
- W61. Supersedes W57's guard: the P0 edit to `theme/uiScale.cssContract.test.ts` changes only the
  roots the sweep walks and where `rootTokens` reads `tokens.css`, and adds no assertion, so P0
  edits no assert (TD13). TD10's "each walk asserts it found at least one file" lands in P1, in
  the commit that adds Tower's root. Without the P0 edit the sweep fails loudly (the four
  `theme/base.css` EXEMPT keys go missing), so nothing passes silently in between.
- W62. DECISION, `tasks/tower-plan/commit-step.mjs <brief> <step>`: the commit message sits in the
  brief under `#### <step> COMMIT` in a message block; the script prints the staged paths, runs
  `git commit -F <temp file>` with the hooks, and ends with `COMMIT <step> ok sha= files=`. Why:
  Cline's shell is not known, a multi-line `-m` loses its wrapping, and `commit_msg_check.py`
  refuses a body line past 72 (`scripts/hooks/commit_msg_check.py:28-31`, `:129-131`).
  `kit-move.mjs` now stages the files it edits, and gained `docs <file>`, which repoints every
  `frontend/<from>` path a document cites (for `frontend/DESIGN.md`), with a lookahead so
  `theme/uiScale.ts` never matches inside `theme/uiScale.cssContract.test.ts`.
- W63. U01 dry run on scratch (2026-09-25, after W59's baseline). Step A: `apply-edits` `--check`
  103 ms, apply 249 ms, `APPLY A ok ops=9 files-written=6 moved=2 deleted=0`; staged R, A and four
  M (git reads the new `topics.ts` as a modify, `sectionTopics.ts` as an add); the five-file vitest
  check `Tests  42 passed (42)` in 10,450 ms; the six-file eslint check TIMED OUT at 25,000 ms cold
  and took 2,889 ms on the rerun (so the orchestrator's warm-up runs eslint as well as vitest); the
  grep printed one match; the commit with hooks took 1,253 ms. Step B: 17 tests in 7,704 ms, eslint
  2,201 ms, committed. Step C: 44 tests in 4,151 ms, eslint 2,309 ms, grep `matches=0`, committed.
  `node node_modules/typescript/bin/tsc -b` after C: exit 0 in 10,153 ms (incremental, with the
  build info copied from the main tree).
- W64. U02 dry run: `APPLY P ok ops=7 files-written=5`; the two-file vitest check printed
  `|terminal|` on each file line and `Tests  11 passed (11)` in 7,794 ms, so `projects` with
  `extends: true` loads; eslint on the four config and source files exit 0 in 2,286 ms. Planted
  failure, uncommitted: `frontend/src/app/zzplant.ts` importing `'../../packages/kit/src/lib/guard'`
  made eslint print `no-restricted-imports` with the TD2 message, exit 1. W50's pattern for an
  `@booksmart/tower` alias is dropped: no such alias exists, so the rule would guard nothing.
- W65. P0a gate on scratch at `75beb1e` (2026-09-25): the full vitest run with `projects` exit 0 in
  136,050 ms, and `titles.mjs titles-before.json titles-p0a.json` printed `before=2697 after=2697
  missing=0 added=0 ... IDENTICAL`, so the project split changes no title (the reporter keys a
  title by file path and name, not by project label). `tsc -b` after P0a: exit 0 in 10,153 ms.
  Briefs written and dry-run so far: `U00-rules.md`, `U01-inversions.md`, `U02-p0a-config.md`;
  helpers `apply-edits.mjs`, `commit-step.mjs`.
- W66. DECISION: U03 is one dispatch for layers L0 to L5 plus step D (DESIGN.md), seven commits.
  The orchestrator then gates each commit (tsc, full suite with titles, lint, knip) by checking out
  its sha in the worktree. Why: the dry run executed every layer end to end, each layer's checks
  run in 3.5 to 10.5 s, and six dispatches would multiply the classifier-refusal and leg-startup
  risk for no extra safety, since a layer's STOP already halts the leg before the next move.
  Rejected: one dispatch per layer (six times the dispatch risk); one commit for the whole move (a
  failing gate could not be bisected to a layer).
- W67. Supersedes W32's and W49's `packages/kit/src/env.d.ts`: the kit gets NO env declaration.
  vite/client declares `ImportMetaEnv extends Record<ImportMetaEnvFallbackKey, any>`
  (`frontend/node_modules/vite/types/importMeta.d.ts:11-14`), so an undeclared key is `any` in the
  kit program and compiles, while every app program (the terminal's `src/vite-env.d.ts`, Tower's
  own in P1) checks the same kit files under its typed keys. The kit reads only `VITE_USE_MOCK`
  and `VITE_WS_URL` (grep `import\.meta\.env\.\w+`, 2026-09-25). Rejected: a kit copy of the
  declaration, a second statement of the env that can drift from the apps'.
- W68. U03 dry run on scratch (2026-09-25, from `aea0ee5` = U01 and U02 plus the tools): every
  layer applied, verified and committed with hooks. Last lines: L0 `moved=29 files-edited=175
  specifiers=295`, L1 `36/179/262`, L2 `16/120/175`, L3 `9/75/113`, L4 `11/79/119`, L5 `9/18/40`,
  each followed by `VERIFY files=465 specifiers=1831 unresolved=0 boundary=0`; `kit-move` apply
  took 4.6 to 6.2 s, a dry run 1.7 to 1.8 s. Commits: L0 209 files (29 R, 1 A, 179 M, hooks
  11,347 ms), L1 192, L2 124, L3 75, L4 81, L5 19, D 1 (`replaced=32`). Per-layer vitest checks
  3,544 to 10,496 ms. `src/app/router.test.tsx` in the L5 check pushed it to 22,939 ms, so it was
  dropped (the orchestrator's full suite covers it). `eslint packages/kit/src` 3.1 to 4.8 s through
  L4 and 10.1 to 12.2 s at L5; from L2 on it prints exactly the baseline RangePicker error. `tsc
  -b` after L0: exit 0 in 11,175 ms; a planted type error in an unimported kit file
  (`packages/kit/src/zzplant.ts`) failed `tsc -b` with TS2322 and passed again once removed, so
  `tsconfig.kit.json` is load-bearing. Vitest prints Node's `--localstorage-file` warning pair on
  each worker; `U00-rules.md` now names it as expected noise.
- W69. Correction to W34's "no kit path contains intel": true of file PATHS after L5, but three kit
  files still mention Intel in comments (`store/signals.ts:3,114,115`,
  `services/mock/history.ts:96,103`, `services/datasource/connectionGate.ts:12`, W41), and the
  design's P3 exit (`tasks/tower-design-2026-09-11.md:387`) greps `frontend/packages` for content.
  So the P3 removal unit rewords those comments; U03 carries no content grep.
- W70. P0 exit gates on scratch at `dcae094` (U03's last commit), 2026-09-25: `tsc -b` exit 0 in
  19,448 ms; the full vitest run exit 0 in 206,167 ms and `titles.mjs` printed `before=2697
  after=2697 missing=0 added=0 duplicates-before=0 duplicates-after=0 not-passed-before=0
  not-passed-after=0 IDENTICAL`; `npm run lint` exit 1 in 29,214 ms with exactly W20's 8 errors,
  RangePicker's now at `packages/kit/src/components/RangePicker.tsx:20:17`; `npm run knip` exit 1
  in 17,811 ms with W20's sets (1 file, 23 exports, 7 types, 1 hint), `LargeTradeFtEvent` now at
  `packages/kit/src/types/events.ts:352:18`. Planted boundary failures, uncommitted and removed:
  `packages/kit/src/plantA.ts` importing `'../../../src/features/intel/format'` and
  `src/plantB.ts` importing `'../packages/kit/src/theme/tokens'` each gave one
  `no-restricted-imports` error with its TD2 message, `CHECK eslint exit=1 ms=2914`. 48 files
  remain under `frontend/src/features/intel` after P0 (24 tests).
- W71. P1 design, from sources read on scratch after P0 (not yet dry-run at this note). Tower's
  CASE and SPECS pages are a byte copy of the 48 files left under `frontend/src/features/intel` to
  `frontend/apps/tower/src/case/` (`features/intel/specialists` to `case/specialists`), so every
  relative import inside the copy still resolves and the copy commit is hash-verifiable. No Intel
  file imports `../` out of `features/intel` after P0 (grep on scratch), and the only route coupling
  is `specialists/IntelTabs.tsx` (links `/${product}/intel` and `/${product}/intel/specialists`)
  and `specialists/SpecialistsPage.tsx:90` (`<Navigate to="/gc/chart" replace />`). The adapt
  commits after the copy: IntelTabs links become `/${product}/case` and `/${product}/specialists`
  labelled CASE and SPECS; SpecialistsPage's redirect becomes `/gc/case`; strip titles `INTEL`
  and `INTEL · SPECIALISTS` become `CASE` and `SPECS`; the 20 declarations of W52 become
  `var(--fs6)`. Rejected: a `features/intel` mirror under Tower (keeps the retired name), and
  sibling `case/` and `specs/` directories (forces import edits inside the copy commit, which
  then can't be verified by hash).
- W72. The copy duplicates four of the eight lint errors (`SignalBoard.bias.test.tsx` x3,
  `useSignalRange.ts` x1), so the lint baseline is 12 from P1 until P3 removes the terminal copy,
  when it returns to 8. The lint set is stated per phase, never as exit 0.
- W73. Tower's shell (DECISION): its own `app/` with `main.tsx`, `TowerApp.tsx` (routes),
  `providers.tsx` (the terminal's DataSourceProvider minus SettingsSync, heat and sections),
  `TowerProductProvider.tsx` (HELLO facts seeded as the terminal does, `closes` set to `{}`,
  `section` from the route), `TowerShell.tsx` (top bar, rail, outlet, `useSignalFeed` mounted),
  and `tower.css` (its own `.shell`, `.main`, `.page`, `.dash`, `.grid`, rail and top-bar rules,
  labels at `var(--fs6)`). The rail follows the mockup's structure (`docs/tower-mockup.html:314-351`
  at `b3dceb55`): a `role="group"` with an `aria-label` per desk, CASE and SPECS NavLinks, and a
  bottom group holding TERMINAL as a plain `<a href="/{product}/chart">` (a full page load into the
  other app). No SETTINGS (W54), no theme toggle, no top-bar prices (W29). Tower's topics are
  `['KILLZONE_UPDATE','SIGNAL_CREATED','SIGNAL_UPDATED','MARKET_BRIEF']` for the active product
  only. Rejected: importing the terminal's providers (W13: four terminal concerns), and a kit
  shell shared by both apps (the two shells share nothing but the context types).
- W74. Tower's configs (DECISION, to be measured on scratch): `apps/tower/vite.config.ts` with
  `root` its own directory, `base: '/tower/'`, `publicDir` pointing at `frontend/public` (only
  `favicon.svg`, 132 bytes), the version read from `frontend/package.json`, the same `define`, the
  same `/ws` proxy, the kit alias, `server.port 5174` with `strictPort`; `apps/tower/index.html`
  titled `BookSmart Tower` (W38); `frontend/tsconfig.tower.json` as a copy of the app options with
  its own build-info file and `include ["apps/tower/src", "packages/kit/src/test/setup.ts"]`,
  referenced from `tsconfig.json`; `tsconfig.node.json`'s `include` gains
  `apps/tower/vite.config.ts` (a small TD3 departure; rejected a separate Tower node tsconfig, a
  second copy of four options for one file); `apps/tower/src/vite-env.d.ts` a byte copy of the
  terminal's. Vitest gains a `tower` project; ESLint gains the Tower boundary block and ignores
  `apps/tower/dist*`; knip gains the Tower glob.
- W75. Headless scripts before and after P0, on scratch, 2026-09-25 (each `node scripts/<name>` from
  `frontend/`, log per script in scratchpad `headless-p0/` and `headless-pre/`). At `dcae094`
  (after U03) 13 of 20 exit 0: check 10,028 ms, g8 6,322, golden 5,527, heatmap 93,189, p13
  23,831, p15 12,158, p3 13,050, p5 26,309, p6 29,278, p8 27,679, p9 20,396, p-overlay 8,748, u3
  16,857. Seven exit 1: p12, p14, p4b, p7, p-flow, u2, uiscale. The same seven run at `4d88e9b`
  (the unchanged copy of HEAD, before P0) also exit 1, and each log is identical line for line to
  its post-P0 log, except p-flow's clock stamp (`AS OF FRI 18:55 UTC` against `19:01 UTC`). So the
  seven are **pre-existing failures, not P0 regressions**: stale selectors (`#m-reactions`, the
  `Chart text size` seg, `.rt-mark`, `.spc-conf`), a count that changed (p12 wants 6 fusion pips;
  `FusionStrip.test.tsx:50` pins 4), and a stamp format (p-flow wants `AS OF HH:MM UTC`, the strip
  now prints `AS OF FRI 18:55 UTC`). DECISION: P0's headless gate is "the same 13 pass, and each of
  the seven prints the same failed-assertion lines as the pre-P0 run". The seven are outside Tower's
  scope except p12, whose Intel surface moves to `headless-tower.mjs` in P1 (W80); the rest are an
  orchestrator work-inventory row, not a Tower unit.
- W76. DECISION, P1 keeps the copied file and symbol names (`IntelPage.tsx`, `IntelTabs.tsx`,
  `intel.css`, the `.spc-*` and `#m-*` ids). Only what a trader sees or navigates changes in P1:
  the tab labels and links, the strip titles, the redirect, and the 20 sizes. P5's redesign
  replaces these pages whole. Rejected: renaming about 20 files and their symbols in P1, which
  changes no behaviour and makes the copy commit's successor a rename diff nobody can review
  against the terminal original.
- W77. No existing test asserts the Intel tab labels, their links, the strip titles or the
  specialists redirect (grep over `features/intel` for `INTEL`, `SPECIALISTS`, `/intel`,
  `Navigate`, 2026-09-25: `SpecialistsPage.test.tsx` mounts at `/gc/intel/specialists` and asserts
  the dashboard's modules only; `IntelPage.summary.test.tsx` asserts summary chips). So P1's
  adapt has nothing to break and its red commit is new tests in `apps/tower/src/app/`. The CSS
  adapt changes only sizes, which AGENTS.md exempts from red-first as pure presentation; a grep
  that must print `matches=0` checks it.
- W78. DECISION, Tower's providers. `apps/tower/src/app/providers.tsx` holds `Providers` (the
  terminal's `ThemeBoot` plus `ToastProvider`, rewritten from `app/providers.tsx:21-41`) and
  `TowerDataSourceProvider` (the terminal's `:49-155` minus the boot section, the heat opt-in,
  `SettingsSync`, and `heatMailboxes`). `TowerProductProvider` resolves `active` from
  `params.product` through `routeProduct`, sets `section` to `params.page`, replaces the active
  product's topics with Tower's four, seeds HELLO facts as `ProductProvider.tsx:86-125` does
  (facts only, no daily closes), and provides `closes: {}`: no Intel file reads `closes` (grep
  `closes` over `features/intel`: only the test fixture `SpecialistsPage.test.tsx:65`). Only the
  active product is connected, so Tower opens one socket. Routes: `/:product/:page` through one
  `PageRoute` that looks the slug up in `apps/tower/src/app/pages.ts` and sends an unknown product
  or page to `/gc/case`; `/` goes to `/gc/case`.
- W79. Correction to W65's parenthesis: `titles.mjs` keys a test by the report's `fullName`
  (ancestor titles plus title, `tasks/tower-plan/titles.mjs:17`), with no file path, which is why
  P0's moves left every key unchanged. So P1's copy repeats 238 full names and a whole-suite
  comparison would print `duplicates-after=238 ... DIFFERENT`. DECISION: from P1 the orchestrator
  makes the title report with `--project terminal --project kit` and compares it with the P0
  report (it must print `IDENTICAL`), and runs `--project tower` as its own pass that must pass
  every test. Whether vitest 3.2.7 accepts `--project` twice is measured at U04's dry run.
- W80. `headless-tower.mjs` carries p12's Intel assertions that pass on the base (26 of 28, W75),
  with routes and labels adapted, restates the fusion pip count as 4 (the count
  `FusionStrip.test.tsx:50` pins), and leaves out "a confidence bar renders", because no file under
  `frontend/src` names `.spc-conf` (grep 2026-09-25). The Intel parts of p3, p9, p13, p15 and u3,
  which pass on the base, join it in P3 when those scripts lose them (TD11).
- W81. Supersedes W74's "the version read from `frontend/package.json`, the same `define`" and its
  "`vite-env.d.ts` a byte copy": Tower's `vite.config.ts` has no `define` and reads no
  `package.json`, because only the terminal's `SettingsPage.tsx:337` reads `__APP_VERSION__` (W32)
  and nothing Tower or the kit compiles would use it. Tower's `apps/tower/src/vite-env.d.ts` is a
  CREATE holding the `vite/client` reference and `ImportMetaEnv` with `VITE_USE_MOCK`,
  `VITE_WS_URL` and `VITE_MOCK_DEMO_MODE`, and no `__APP_VERSION__`. The Vitest root `define` still
  reaches the `tower` project through `extends: true` (W18); it's harmless there. Listed as
  Departure 12.
- W82. Headless scripts start Vite from the `frontend/` they sit in, on a fixed port with
  `--strictPort` (`headless-p12.mjs:16-33`: `HEADLESS_PORT` default 5199, `cwd: root`,
  `VITE_USE_MOCK=true`), and launch Playwright's Chromium from `D:/pw-browsers` (`:13`). So a
  worktree run needs only that worktree's `node_modules`, and two runs collide only on the same
  port. That is the evidence for Departure 11.
- W83. DESIGN.md says "There are no spacing tokens. Spacing is `px` geometry and does not scale"
  (`frontend/DESIGN.md:136-138`), and `tokens.css:79-81` defines only the six font sizes, five
  radii and four motion durations beside the colours. DECISION for Tower's own CSS: every colour,
  font size, radius, shadow and duration is a token (`var(--...)`), and spacing and track sizes are
  `px` as in the terminal's `shell.css`. That is what TD10's "no literal values" can mean here.
- W84. DECISION, Tower's rail per phase, following `docs/tower-mockup.html:329-351` (`b3dceb55`):
  `nav.tw-rail` with `aria-label="Tower pages"`; one `div role="group"` per desk that has a built
  page, with its `aria-label`; a `tw-rhr` hairline between groups; a flex spacer; then an unlabelled
  bottom group with TERMINAL, a plain `<a>` to `/${active}/chart` (a full page load into the other
  app, which is what a same-tab link between two SPAs is). P1's rail is the "Discretionary desk"
  group (CASE, SPECS) and TERMINAL; P6 adds a "Both desks" group holding MONITOR. The rail is
  built from `apps/tower/src/app/pages.ts`, so P6 adds MONITOR by adding one entry.
- W85. DECISION, Tower's top bar: the brand `BOOKSMART · TOWER`, the crumb `<desk> / <LABEL>` of the
  current page, one link per routable product to the same page for that product, and the active
  product's connection state as a word (5.2 item 3: a connected socket takes the ink, a
  disconnected one `--warn`, each with its word). No prices (W29), no theme control (W54), no
  clock. Rejected: the terminal's `StatusDot`, which is a terminal file and a coloured dot.
- W86. DECISION, the integration branch. The orchestrator creates `tower/integration` from `main`
  once, after the plan commit. Each unit's worktree is a new branch `tower/uNN` from
  `tower/integration`. After a unit passes its orchestrator gates, `git merge-base --is-ancestor
  tower/integration tower/uNN` must exit 0, and then `git branch -f tower/integration tower/uNN`
  moves the integration branch forward without a merge commit. After a batch lands on `main`
  through TD14, `git branch -f tower/integration main` restarts it from what landed. Rejected:
  merge commits on the integration branch (TD14 lands a range with `format-patch`, which skips
  merges), and one long worktree for every unit (an interrupted leg would leave half a unit in the
  next unit's tree).
- W87. DECISION, P5's briefs are not written in this revision. G1 is unruled, and the design
  (`:338-339`) sends the `improve-ui` and `fixing-accessibility` passes' fixes to the implementer after
  P1 and after P6, so Tower's CASE and SPECS files will change between now and P5 in ways nothing
  can predict. A brief's find text written today would not match them. The unit map still names
  P5's four units and what each covers, from design `:389` and 5.1 to 5.3.
- W88. DECISION, `check.mjs` gains a `clean` kind: `git status --porcelain --untracked-files=no`,
  each line printed, then `CHECK clean exit=0 lines=<n> ms=<t>`. The mutation steps of U11 and U13
  end with it, so "the mutant was reverted" is a count, not an empty output.
- W89. DECISION, `frontend/package.json` gains `"headless:tower": "node scripts/headless-tower.mjs"`
  beside the other `headless:*` scripts. knip treats a file named by a `package.json` script as an
  entry, which is why the twenty `headless-*.mjs` files aren't reported and
  `scripts/headless-uiscale.mjs`, which has no script, is the one unused file (W20).
- W90. Correction: six design citations in this file were HEAD line numbers (`934c4a12` added three
  lines above section 3), not `0eba24bb`'s. Re-read at `0eba24bb` with `git show` and corrected in
  place: the phase table is `:382-391` (P0 `:384`, P3 `:387`, P5 `:389`), TD12's "main tree"
  sentence `:355`, the row 16 note `:393-394`, the UI passes `:338-339`. Departure 1's `:716`, `:769`
  and `:168` were already `0eba24bb` lines. Design text is quoted from `0eba24bb` throughout.

