# Tower design brief, 2026-09-11

## STATUS

- **STATUS:** DESIGN WRITTEN AND DECIDED. PLAN PAUSED by the operator on 2026-09-27 at 05:28Z,
  with U01 to U16 done and U17 researched (`tasks/operator-rulings.md`, "the Tower plan pauses
  before U17"). The operator's go
  of 2026-09-25 16:40Z reaches the plan only, so no worktree, brief dispatch, implementer, or plan
  review follows it without another go in words.
- **LAST UPDATED:** 2026-09-27 05:31Z, session 338c365c: the operator paused the plan again at
  05:28Z, U17 included, and I stopped the U17-only run, which had rewritten only the plan's OPEN
  line. 05:21Z: the operator resumed the plan for U17 only, and a planner run for it was dispatched.
  05:17Z: the operator paused the planner work to
  save usage for more important items; I stopped the fifth planner at 05:16Z before it wrote
  anything. 05:15Z: the fourth planner died on the account's
  session limit after its last plan write at 00:44Z, with U15 and U16 done and U17 researched; its
  work is committed and a fifth `opus-planner-xhigh` continues it (NEXT). 2026-09-26 23:02Z: the
  third planner died on the account's
  session limit after its last plan write at 20:11Z, with U14 done and U15's brief written but not
  dry-run; its work is committed and a fourth `opus-planner-xhigh` continues it (NEXT). 19:40Z: the
  operator went with my recommendations on TO12, TO13, and 2.11 rows 7 and 16, and the running
  planner's scope grew to P5. 18:05Z: the second planner died on the account's
  weekly limit after its last plan write at 04:20Z, with U04 to U13 done; its work is committed and
  a third `opus-planner-xhigh` continues it (NEXT). 2026-09-25 20:35Z: the second planner
  dispatched, after the first died on the session limit after its last write at 19:38Z. 16:45Z: the
  first planner dispatched. Before that, 15:55Z: the TO1 mockup is finished: all nine
  pages, plan-aware under the ruling `1e2a84dc`, with SETUPS rebuilt as LIBRARY on
  `docs/strategy-library.md` (`1e27e6dd`). Its script recomputes every PERF figure, the library's
  156 rows and the journal totals from its own data and prints the result on the page; a jsdom run
  reported all three checks passing, all nine pages drawing, and no console errors.
- **DONE:**
  - `cb36e0be`: the redo ruling of 2026-09-11.
  - The council, split, and implementer rulings of 2026-09-11 and 2026-09-12 are in
    `tasks/operator-rulings.md` (entries "a Fable leg joins the plan council" and "Codex is gone,
    the split is approved"). The 2026-09-23 routing supersedes parts of them (section 7).
  - In the commit that carries this block: sections 1 to 9; the SUPERSEDED line back in
    `tasks/intel-app-design-2026-09-01.md`; a superseded notice on
    `tasks/tower-plan-codex-brief-2026-09-11.md`; the 2026-09-24 ruling. Commit `a04ce2c4`.
  - `e6e2e378`: TO11 marked settled in sections 1.4, 5, 6, and 7.
  - `a9801b4a`: the 2026-09-25 ruling on the open decisions, in `tasks/operator-rulings.md`.
  - In the commit that carries this block: section 5 rewritten with the decisions and subsections
    5.1 to 5.6; sections 1.2, 1.4, 1.5 and 4 brought into line; 2.5 and 2.11 row 9 of
    `tasks/tower-autodesk-2026-09-23.md` updated for TO7.
  - `970e5ab3`: the sweep agent logged. `1e2a84dc`: the plan-aware mockup ruling, in
    `tasks/operator-rulings.md`. `d13a4399`: the sweep report, `tasks/tower-inflight-2026-09-25.md`.
  - `b3dceb55`, `54b6b06f`: the mockup, published at
    https://claude.ai/artifact/FsMvGBL4kYf3CJP4qqpJ8z. `fe3695a5`: the plan go in the register, and
    the stale lines in this file, the autodesk file, and the sweep fixed before the planner reads
    them.
  - In the commit that carries this block: the first planner's partial plan, `tasks/tower-plan.md`
    (CONTRACT with departures 1 to 12 and working notes W1 to W90) and `tasks/tower-plan/` (the
    helper scripts, `kit-manifest.json`, and briefs U00 to U04, U04 of unknown completeness). The
    planner was dispatched at 16:45Z and died on the account's session limit after its last write at
    19:38Z. `e27ca434`.
  - In the commit that carries this block: the second planner's work, `tasks/tower-plan.md` (the
    unit map, Premises PR1 to PR260, Decisions PD1 to PD93, Risks RK1 to RK11, departures 1 to 17,
    working notes to W144) and briefs U04 to U13 with `U12-migration-proof.ps1` and
    `missing-by-file.mjs`, each brief dry-run on the scratch copy `towerdry/`. It died on the
    account's weekly limit with U14 researched (W144) and its Premises PR247 to PR260 written, but
    no U14 Decisions and no U14 brief. `c6ae922b`.
  - The 2026-09-26 ruling on TO12, TO13, and 2.11 rows 7 and 16, in `tasks/operator-rulings.md`,
    section 5 here, and 2.11 of `tasks/tower-autodesk-2026-09-23.md`. `cf75f408`.
  - In the commit that carries this block: the third planner's work (the plan's run 4),
    `tasks/tower-plan.md` (U13's gate 13 corrected, U14's and U15's Premises to PR305 and
    Decisions to PD114, the four rulings in gates G1 to G4, working notes to W150) with U11's and
    U13's gate 1 amended and the new briefs U14 (dry-run and replayed) and U15 (its `MEASURE`
    placeholders unfilled). It died on the account's session limit after its last plan write at
    20:11Z; on scratch it had already cut `run3-u15` at `5d920c4` and committed P `d118979`, R
    `e69f727` and G `d53e099`, which its STATUS doesn't record. `2a46baf9`.
  - In the commit that carries this block: the fourth planner's work (the plan's run 5),
    `tasks/tower-plan.md` (U15 and U16 done, each dry-run and replayed; U17's research as W156)
    with small edits to briefs U07 and U09 to U15 and the new brief U16. It died on the account's
    session limit after its last plan write at 00:44Z.
- **NEXT:** PAUSED; nothing is running. On the operator's word to resume, dispatch a fresh
  `opus-planner-xhigh` in the background, reading the tree at the HEAD of that moment, and log the
  dispatch here in the same turn. Report path: `tasks/tower-plan.md` and `tasks/tower-plan/`.
  Scope: from the plan's OPEN, U17 (research done as W156): Premises, Decisions, the unit-map row,
  the brief `tasks/tower-plan/U17-monitor-page.md`, its dry run on scratch branch `run3-u17` cut at
  `3af8896` (towerdry is on `run3-u16` there, clean), and its replay; then P5's U18 to U21 unless
  the operator scopes the resume narrower; then the plan's STATUS. It writes only those plan files
  and the scratch copy, and commits nothing. Check how far it got:
  `git diff --stat HEAD -- tasks/tower-plan.md tasks/tower-plan/` plus
  `git status --short -- tasks/tower-plan/` for new briefs. When it returns: read the plan, commit
  it path-scoped, and stop. No plan review, worktree, or implementer without a go in words. For
  the record, two runs were stopped by the pauses: a fifth `opus-planner-xhigh`, dispatched at
  about 05:14Z and stopped at 05:16Z before it wrote anything, and the U17-only run 6, dispatched
  at about 05:22Z and stopped at 05:28Z after it had rewritten only the plan's OPEN line.
- **DECIDED:** TD1 to TD14 (section 3), the phases P0 to P7 (section 4), and the plan contract
  (section 6). TO11: the 2026-09-24 ruling routes a plan of four or more phases to
  `opus-planner-xhigh`, P0 to P7 is eight, and `fable-planner` is no longer routed to. TO1 to TO10
  and TO14, 2026-09-25 (section 5): TO1 by the operator, the rest by me under their delegation.
  TO12, TO13, and 2.11 rows 7 and 16, 2026-09-26: the operator went with my recommendations. P7
  builds nothing in this plan; PERF goes to the automated desk's plan.
- **OPEN:** nothing the plan waits on. The go in words for plan review and implementation.
- **ARTIFACT:** published. The 2026-09-11 ruling asks for one ("you will show me an artefact of
  it"), and TO1's redesign is it: the mockup at https://claude.ai/artifact/FsMvGBL4kYf3CJP4qqpJ8z
  (`b3dceb55`, `54b6b06f`, in DONE).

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
`5f29deb4`. Two things carry over, and the mockup doesn't.

- **The nine rulings of 2026-09-02**, in section 3 of that file and in the register's 2026-09-02
  entries, decision row D496. TD1 revises the mechanics of item 2. Every recommendation in that
  table was mine and stays mine under D298.
- **The performance definitions P1 to P10**, locked the same day, in section 3.1 of that file. HIT
  is T2 crossed before the stop, which is the operator's own change. A signal with fewer than two
  targets is reported as its own count, NO T2, and left out of the rates; that one is an assumption
  of mine and stays overrulable (TO4). Section 2.4 of `tasks/tower-autodesk-2026-09-23.md`
  proposes one after-cost definition that would replace P1, P4, P5, and P6. That's its 2.11 row 7,
  and until it's ruled, P1 to P10 stand.
- **The mockup is replaced.** `docs/tower-mockup.html` as of `563760be` (2026-09-06) predates the
  candles specialist, both desks and the chat (1.5), and on 2026-09-25 the operator ruled a total
  redesign (TO1). The redesign, in the same file, is the visual contract.

Section 3.2 of the 2026-09-01 file, the model routing, doesn't carry over. Section 7 replaces it.

### 1.3 What changed since 2026-09-01

| Area | On 2026-09-01 | Now | Record |
| --- | --- | --- | --- |
| Implementer | Opus or Fable, by section 3.2 of that file | DeepSeek V4.1 Flash through the Cline CLI at `--thinking xhigh`, project-wide, since opencode Go refused for funds. Muse Spark 1.3 (2026-09-10), GLM 5.3 Flash (2026-09-12) and DeepSeek through opencode Go (2026-09-23 to 2026-09-25) came between and are retired | `tasks/operator-rulings.md`, "implementation runs on Cline with `deepseek-v4.1-flash`", 2026-09-25 |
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
| Building, and the fixes a review returns | DeepSeek V4.1 Flash through Cline at `--thinking xhigh`, one unit per worktree, brief as a file. Whether some edits stay off it is TO12 | Section 7 |
| Reviewing the code | `opus-code-reviewer`, Opus 5.5 at `high`, at the points in TO13 | Section 7 |
| Installs, builds, full suites, headless runs, landing on `main`, deploys, pushes, migration numbers and `Dnnn` numbers | The orchestrating session, never the implementer | Section 6, item 10 |
| Product, visual, and wording calls | The operator. On 2026-09-25 they delegated TO2 to TO10 and TO14 to me | Section 5 |

### 1.5 What changed in Tower's scope since 2026-09-11

| Change | Effect on this design | Record |
| --- | --- | --- |
| Two desks: an automated desk (SETUPS, PERF, and LIVE; TO7 renames LIVE to SIGNALS, and the ruling `1e2a84dc` rebuilds SETUPS as LIBRARY) and a discretionary desk (CASE, SPECS, JOURNAL, and CHAT). MONITOR is shared and comes last | TD1 to TD8, TD10 to TD14 and the removal are unaffected. P5 to P7 change scope: PERF moves to the automated desk, CASE's Adjudication and Thesis under attack move to SIGNALS, and JOURNAL and CHAT are new. TO7 decides 2.11 row 9; row 16 waits on the operator | `tasks/tower-autodesk-2026-09-23.md` 2.5 and 2.11 |
| One after-cost performance definition, proposed | Replaces P1, P4, P5, and P6 if ruled. TD9 item 4 takes trigger type, setup, era, and the after-cost definition as dimensions from the start either way | 2.4, and 2.11 row 7 |
| No signal has carried `placement_path` since 2026-08-04 (F49) | P1 to P5, P7, and P8 read the path sampler's output, which rides `placement_path` (`signals/path_metrics.py`), so they have no mech population and PERF as locked opens empty | `tasks/tower-autodesk-2026-09-23.md`, DONE `4954f99e` |
| Mech findings carry no trajectory (F50) | SPECS' trajectory field has had no data since the mech switch, and the digest renders a missing trajectory as "steady" | 2.5, the SPECS row |
| `candles`, a seventh specialist, gets no terminal card by ruling (F48) | SPECS needs a seventh card | TO14; `tasks/tower-inputs.md` |
| D596: the briefs run on DeepSeek V4.1 Flash since 2026-09-23 08:24Z | `parseBrief` finds sections by header (F51), so the new model's headers decide what parses. P1 copies the reader unchanged, and P5 checks it against live briefs | D596 in `docs/work-inventory.md` |
| D548, D573, D581 and O4 are live | They change which signals PERF counts, so PERF needs an era split | 2.9 |
| The mockup's SETUP tab is the settings page (F52) | It collided with the automated desk's SETUPS tab, now LIBRARY (`1e2a84dc`); TO7 renames it SETTINGS | 2.5; TO7 |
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
| F19 | A full `npx vitest run` takes 220.90 s by its own count and 245,828 ms of wall time (129.67 s and 133,414 ms on 2026-09-11). Either way it's past the leg's cap, 120,000 ms on opencode then and 30,000 ms on Cline since 2026-09-25 | measured | The same run, timed | 2026-09-24 |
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
| P3 | The freeze check, the red tests, the removal and the headless updates (TD11), the Intel redirects (TO6), and the terminal's TOWER link (TO10) | Suites green; `git grep -i intel -- frontend/src frontend/packages` shows only the two GPU lines; deployed; the operator confirms | Batch 2 |
| P4 | TD9 items 1 and 2, any time after P0 | pytest, ruff `--no-cache` and the contract tests | Batch 2 |
| P5 | The kit unit (5.1, 5.2), the tokens and `DESIGN.md` wording (TO2, TO5), then the CASE and SPECS redesign on the TO1 mockup | Gated on 2.11 row 16; the section 5 decisions it needed are taken | Sprint close, plus the UI passes |
| P6 | MONITOR: TD9 item 3 and its page | The migration numbered at the freeze and applied by the deploy | Batch 2's review runs before its deploy |
| P7 | PERF: TD9 item 4 and its page | Gated on 2.11 rows 7 and 16; TO4 is decided for either answer to row 7 | Sprint close, plus the UI passes |

If 2.11 row 16 is taken as recommended, Tower v1 is the discretionary desk and the kit, and P7's
PERF moves to the automated desk, which follows once there's a population to show.

## 5. Decisions taken on 2026-09-25 and 2026-09-26

On 2026-09-25 the operator ruled TO1 a total redesign, left TO2 to me, relied on me for TO3 to
TO10 and TO14, and deferred TO12 and TO13 until the plan is written (`tasks/operator-rulings.md`,
the entry "the Tower open decisions: TO1 redesigned, the rest delegated"). Every decision below is
mine under D298, the operator can overrule any of them, and each one's reason is written beside it
so an overrule knows what it's reversing. TO5 and TO7 are wording, which `AGENTS.md` otherwise
sends back to the operator; the ruling handed over every decision but TO12 and TO13. TO11 was
settled on 2026-09-24. On 2026-09-26 the operator went with my recommendations on TO12 and TO13
(the entry "the Tower plan's four open decisions go with my recommendations").

| ID | Decision | Status | Gates |
| --- | --- | --- | --- |
| TO1 | **A total redesign of `docs/tower-mockup.html`**, drawn on the decisions in this section: both desks, the shared MONITOR and SETTINGS, the chat, the candles card, and the rail. It replaces the 2026-09-06 mockup (`563760be`) as the visual contract for P5 to P7 and for 2.10 row 8 of `tasks/tower-autodesk-2026-09-23.md`. PERF is drawn on 2.4's definition and marked pending, because 2.11 row 7 is still the operator's. Published as an artifact (STATUS, ARTIFACT) | Decided 2026-09-25 by the operator; drawn by me | P5 |
| TO2 | **A display tier of three steps above the text scale**, for figures and page-level titles only, and one rounding rule for every size off the scale (5.1) | Decided 2026-09-25, mine | P5 |
| TO3 | **In Tower and the kit, `--bull` and `--bear` mean direction, side, or a signed quantity, and nothing else. No state is carried by colour alone.** Every other state takes the accent, the warning colour, or the ink ramp, with a word or a glyph (5.2) | Decided 2026-09-25, mine | P5 |
| TO4 | **Decided for both outcomes of 2.11 row 7.** If row 7 is taken, NO T2 can't arise, because the scorer gives every scored signal the setup's frozen geometry. If P1 to P10 stand, P3's treatment stands: NO T2 is its own count beside `ENTRY_NOT_TOUCHED`. It's shown with the buckets and left out of the rates. Scoring a one-target signal's T1 as a HIT puts two definitions into one rate, and scoring it as a LOSS penalises the signal for geometry it wasn't given; leaving it out changes no rate's meaning, and its count keeps the exclusion visible | Decided 2026-09-25, mine | P7 |
| TO5 | **The final wording of the Do's and Don'ts**, written out in 5.3. It lands in `frontend/DESIGN.md` in P5, in the same commit as the tokens it names, so the file never describes a token that `tokens.css` lacks. Until then `DESIGN.md` keeps its current text | Decided 2026-09-25, mine | P5 |
| TO6 | **A Caddy 308 for each Intel path, landing in P3's deploy with the removal.** Intel has two routes, `/:product/intel` (`IntelPage`) and `/:product/intel/specialists` (`SpecialistsPage`; `frontend/src/app/SectionRoute.tsx:32`, `DetailRoute.tsx:24`), so the specialists path goes to Tower's SPECS and every other path under Intel goes to CASE (5.6). Permanent, because Intel is retired for good and TD5's routes are its successors. P3's smoke adds the two redirects | Decided 2026-09-25, mine | P3 |
| TO7 | **The two-desk rail**: the discretionary desk (CASE, SPECS, JOURNAL, CHAT), then the automated desk (SETUPS, PERF, SIGNALS), and then MONITOR. TERMINAL and SETTINGS sit apart at the bottom. LIVE becomes SIGNALS and SETUP becomes SETTINGS (5.4). This decides 2.11 row 9. SETUPS became LIBRARY under the ruling `1e2a84dc`, built on `docs/strategy-library.md` and product-agnostic at `/library` | Decided 2026-09-25, mine | P1 uses CASE and SPECS; P5 |
| TO8 | **Tower self-hosts the same font files the terminal already does.** `frontend/src/main.tsx:1-5` imports `@fontsource-variable/jetbrains-mono` and `@fontsource/inter` at 400, 500 and 600 (plan D21), from `frontend/package.json:38-39`. Tower's entry imports the same four files, so the fonts come from `'self'` (F22) with no CSP change and no new dependency. The mockup loads the two families from Google Fonts only because a standalone page can't import a package; that line is never copied into Tower | Decided 2026-09-25, from evidence | P1 |
| TO9 | **Accept the re-ask.** The session lives in `sessionStorage` on purpose (F25), so it ends with its tab. Moving it to `localStorage` would keep a session to the public edge alive across browser restarts, and sharing it between tabs needs a cross-tab protocol the kit doesn't have. TO10's link is same-tab, so the common path keeps the session. TD7's verification at P2 still runs | Decided 2026-09-25, mine | P2 exit |
| TO10 | **A same-tab link in each rail, carrying the active product.** Tower's TERMINAL link sits above SETTINGS and lands in P1. The terminal's TOWER link takes the INTEL rail slot in P3, so the trader finds Tower where Intel was; a link before P2 would open nothing, and P1's exit gate keeps the terminal unchanged. Same tab, so TD7's session carries across. The terminal half changes TD11's red test: it expects the five sections and the TOWER link | Decided 2026-09-25, mine | P1 and P3 |
| TO11 | Who writes the plan. **Settled 2026-09-24**: the ruling "cut the instruction and review overhead" sends a plan of four or more phases to `opus-planner-xhigh`, and P0 to P7 is eight. `fable-planner` stays defined and isn't routed to, so the 2026-09-11 council has one leg | Settled 2026-09-24 | The plan |
| TO12 | Whether the 2026-09-12 split survives. It had Opus 5 at `xhigh` build the edits a gate can't catch: the publish hook in `_flush_ledger`, the alert write, the Caddyfile, compose and `deploy.ps1`. The 2026-09-23 routing sends all implementation to DeepSeek and doesn't say "split". My recommendation: the 2026-09-23 routing supersedes it, and each of those edits becomes its own single-concern unit with a red test and a review before the deploy that carries it. A third option since 2026-09-25: `opus-implementer`, Opus 5.5 at `medium`, which the operator named for the BOOK-1 census that day, could build those edits where the operator names it. Migration numbering and deploys were never implementer work and stay with the orchestrating session | **Decided 2026-09-26**: the operator went with my recommendation (`tasks/operator-rulings.md`, "the Tower plan's four open decisions go with my recommendations"); `opus-implementer` isn't used for these edits | The plan |
| TO13 | How the three audit councils ruled on 2026-09-11 (at most two in the sprint, then one final) map onto the 2026-09-23 critical points, and when work lands on `main`. My recommendation: units build up on an integration branch and land on `main` at three points, each after one `opus-code-reviewer` review at `high` over the affected range: batch 1 (P0 to P2) before the first deploy, batch 2 (P3, P4, P6) before the second, and the whole sprint at its close. A second blind leg only if the operator asks, since a Fable leg needs a yes. Landing a batch rather than each unit also keeps a half-built phase out of another session's deploy (F8) | **Decided 2026-09-26**: the operator went with my recommendation (same entry as TO12). The plan's gate G4 names the batches by unit: U01 to U06, then U07 to U17, then the rest | The plan |
| TO14 | **The candles card has the dimension cards' shape, votes on the 30m lean, and shows the five timeframes, the deny gate's reading, and an absent state** (5.5) | Decided 2026-09-25, mine | P5 |

### 5.1 TO2: the display tier and the rounding rule

The six-step scale stays the text scale. It's a dense-data scale, 8.5 px to 12 px, and Tower's
figures need to stand above it. Three display steps join it, defined once in bare `:root` beside
the six and named by step, as row 2's tokens are (`tasks/resource-review-2026-09-10.md:103-107`),
with a `d` so no one reads a display step as a seventh text step.

| Token | Size | Use |
| --- | --- | --- |
| `--fsd1` | `1.5rem`, 24 px | The one headline figure a panel leads with: each case's score on CASE, a setup's expectancy on PERF |
| `--fsd2` | `1.125rem`, 18 px | A KPI or verdict figure: PERF's and JOURNAL's summary tiles, the adjudication on SIGNALS |
| `--fsd3` | `.875rem`, 14 px | A tile figure, such as MONITOR's health tiles, an empty state's title, and a control an operator enlarged |

- **Why these sizes.** Each is a whole pixel at the 16 px anchor, so mono numerals sit on the pixel
  grid, and the step widens as the size grows (14 over 12, 18 over 14, 24 over 18), which is the
  usual shape of a display ramp. They're `rem`, so `data-ui-scale` reaches them and the ui-scale
  contract test accepts them.
- **Why nothing bigger.** The old mockup's 2.6rem (41.6 px) and 1.9rem (30.4 px) are dropped, not
  mapped upward. A figure that size outweighs its own n and interval, and section 2.4 of the
  autodesk file prints no figure as a verdict before its pre-registered look. The largest figure on
  a page is twice the body text.
- **Display steps never set prose.** A sentence at 18 px is a headline, and Tower's prose is
  evidence, not headlines.

**The rounding rule, for every size off the scale:** the nearest step, a tie rounds up, nothing
renders below `--fs6`, and no radius goes over `--radius5`. A tie rounds up because at a half-pixel
difference legibility costs less than density.

| Off the scale | Where | Goes to |
| --- | --- | --- |
| 2.6rem | The old mockup's `.big` | `--fsd1` |
| 1.9rem | The old mockup's inline verdict | `--fsd2`; it's a word, and a word at 24 px shouts |
| 1.25rem | The old mockup's KPI | `--fsd2` |
| 1.25rem | `.op-nodata` in `features/options/options.css`, the dash an options module shows with no data | `--fsd3`, the empty-state title's step |
| 1.05rem, 16.8 px | `.tp-tile-value` in `features/orderflow/orderflow.css`, a tile figure | `--fsd2`, the nearest |
| 1rem | The old mockup's health tiles | `--fsd3` |
| 14 px | `#chartctl button`, an operator resize | `--fsd3`, exactly, so the operator's size is kept |
| 13 px | `EmptyState`'s title, `shell/peek.css` | `--fsd3`, a tie rounded up |
| 11.5 px | Seven declarations (row 2's list) | `--fs1`, a tie rounded up |
| 9.5 px | `Badge`, `SummaryStrip`, `#histpill` | `--fs4`, a tie rounded up |
| 8 px, 7.5 px, 7 px | 23 declarations: 20 in `intel.css` and `specialists.css`, two in `flow.css`, and the rail label in `shell.css` | `--fs6`, the floor |
| 6 px radius | `EmptyState`, `Popover`, the accent swatch's ring in `base.css` | `--radius5` |

**Where it applies.** Tower is written on the scale from its first commit (TD10). The kit's files
move onto it in P5, as one unit of their own, since that change shows in both apps: `Badge`,
`SummaryStrip`, `EmptyState`, `Popover`, `LoginScreen` and the swatch ring in `base.css`. The same
unit moves `Popover`'s literal shadow onto `--shadow-float`, whose own comment names popovers, so
the kit carries no literal value under TD10. Intel's declarations leave with Intel in P3. The
terminal's own style sheets (`options`, `orderflow`, `chart`, `flow`, `peek`, `settings`, `shell`)
are outside Tower's scope and stay in `DESIGN.md`'s Known departures, with this table as their fix.

`DESIGN.md` gains, under Typography and in the TO5 commit, a second table for the display tier with
its uses, and a line that a display step never sets prose.

### 5.2 TO3: what colour means

1. **In Tower and the kit, `--bull` and `--bear` mean direction, side, or a signed quantity.**
   Signed quantities count as direction, as the row 4 census already treats them (delta, the
   hedging score, stacking against pulling). Support and resistance count as side: a buyers' level
   and a sellers' level.
2. **No state is carried by colour alone.** Each coloured mark carries a word, a glyph, or a shape
   as well (WCAG 2.2, success criterion 1.4.1). Here that's load-bearing, not a nicety: under the
   CB-safe palette `--bear-d` is `#CC7A1C` and `--warn` is `#C9822E` in the dark theme, and
   `#C56A1A` against `#A66517` in the light one (`frontend/src/theme/tokens.css:164`, `:22`,
   `:35`), so a SHORT chip and a stale warning are the same orange to everyone who turns CB-safe
   on. Only the word tells them apart.
3. **Every other state takes one of three carriers.**
   - `--accent`: active or selected. The current rail item, the selected cycle, an open market.
   - `--warn`: needs attention. A warning, a stale or degraded input, an error to fix, and a
     CRITICAL alert, which is filled where a WARNING is outlined. Both carry the word.
   - The ink ramp carries everything else. Each such state shows its word and its glyph. Pass and
     fail (✓, ✕), outcomes (HIT, LOSS, SCRATCH, NO T2, `ENTRY_NOT_TOUCHED`), episode verdicts
     (PROMOTED, INVALIDATED, EXPIRED), quality tiers, favourable and adverse excursions, and a
     connected socket, since a quiet state shouldn't draw the eye. A disconnected one takes `--warn`.
4. **Outcome buckets are never coloured.** P3 shows the three buckets together, and 2.4 prints no
   pass mark before a pre-registered look; a green HIT and a red LOSS are a pass mark by colour. On a
   SHORT signal a green HIT would also sit beside a red side chip, so the row would say two things.
5. **A weight isn't a direction.** An episode's weight strengthens or weakens its own case. The old
   mockup coloured a `+0.07` that strengthened the short case in `--bull`; a weight takes the ink
   with its sign.
6. **Scope.** Two terminal uses are recorded decisions of the terminal's plan and stay: the
   connection dot (`docs/frontend-v2-sprint-plan.md:503`) and the volatility heat
   (`frontend/src/theme/tokens.css:179-180`). Tower needs no change to either. The kit's unrecorded
   uses move in P5, in the TO2 kit unit: `SummaryStrip`'s market dot becomes `--accent` while open
   and a hollow `--ink-low` with its word while closed, and `.login-error` becomes `--warn` with
   its word. The terminal's own unrecorded uses (`.rt-ck` in `flow.css`, `.kl-table .yes` and
   `reactionBadge` in `structure`, `.sev-critical` in `options.css`, `.set-logout` in
   `settings.css`) join the Known departures. Intel's leave with Intel in P3.

<!-- vale off -->
### 5.3 TO5: the Do's and Don'ts
<!-- vale on -->

This replaces the section of that name in `frontend/DESIGN.md`, from its heading to the line before
`## Known departures`, in P5's TO5 commit. The Known departures section changes in the same commit:
the radius and kit font-size entries go (5.1), `Popover`'s shadow goes, the peek dock's stays, and
the terminal's colour uses from 5.2 item 6 are added.

```markdown
<!-- vale off -->
## Do's and Don'ts
<!-- vale on -->

Each item restates a rule on record and names the record. TO2, TO3, and TO8 are decisions in
section 5 of `tasks/tower-design-2026-09-11.md`.

### Colour and state

- Do reserve colour for meaning: bull, bear, warn, and accent. Everything else is the ink ramp
  (plan §3.2).
- Do colour direction, side, and signed quantities with `--bull` and `--bear`, and nothing else
  (TO3). Delta, the hedging score, and stacking against pulling are signed quantities (plan §3.4).
  Support and resistance count as side. The terminal keeps the two uses on record, listed under
  Trading surfaces; Tower and the kit have none.
- Do carry every coloured state with a word, a glyph, or a shape as well. Under the CB-safe
  palette, `--bear` and `--warn` are both orange, so colour alone can't tell a SHORT from a warning
  (TO3).
- Do mark an active or selected thing with `--accent`: the current rail item, a focus ring, a
  checked box, an open market, and a chart annotation such as a GEX wall (plan §3.2, TO3).
- Do mark anything that needs attention with `--warn` and its word: a warning, a stale or degraded
  input, an error to fix, and a CRITICAL alert, filled where a WARNING is outlined (TO3).
- Don't colour an outcome, a verdict, a pass or fail, a quality tier, an excursion, or a weight.
  Each takes the ink ramp with a word or a glyph, and outcome buckets are always shown together,
  none of them a pass mark (TO3, performance definition P3).

### Trading surfaces

- In the terminal, show the volatility regime as heat, ELEVATED in `--warn` beside EXPANDED in
  `--bear` (the custom CB-safe comment in `frontend/src/theme/tokens.css`), and the connection dot
  in `--bull` and `--bear` (plan P3, StatusDot states). These predate TO3 and stay on record. Don't
  copy either into Tower or the kit (TO3).
- Do colour the OHLC readout by the bar's close against its open (plan P4a, OHLC readout). An
  absorption or sweep pin takes its side, and a signal pin takes its direction (plan P4b, Pins).
- Do highlight a changed price cell in its side colour, and a changed volatility cell in `--warn`,
  or in `--bear` for EXPANDED (the changed-cell highlight comment in
  `frontend/src/features/flow/flow.css`).
- Do draw a level reaction pin in `--warn` (plan P4b, Pins).
- Don't put hover tooltips on canvas marks. The crosshair is the only hover (plan P4b, Pins).
- Don't draw micro-chart text in a series colour (plan §3.4).
- Don't animate the status dot (plan P3, StatusDot states).

### Palettes

- Don't set `--bull` or `--bear` inside a scheme. Set the `-d` and `-l` pairs, so the CB-safe
  override still wins (the custom scheme comment in `frontend/src/theme/tokens.css`).
- Don't let a palette outrank CB-safe up/down, which is an accessibility mode (the CB-safe comment
  in the same file).
- Don't label blue/red an accessibility mode (the blue/red comment in the same file).
- Don't assign blue to down or red to up. Blue up and red down is the only assignment that keeps one
  meaning per colour (the blue/red comment).
- Don't declare a red in the blue/red rules. The red arrives through the cascade, so classic and
  blue/red can't drift to two different reds (the blue/red comment).
- Don't give `--green-*` an up or down meaning. It's an accent preset
  (`frontend/src/theme/tokens.css`).
- Don't alter a palette value in `frontend/src/theme/tokens.css`. The palette is validator-passed
  (plan §3.1).
- Do define a new themed token in all four theme places
  (`frontend/src/theme/tokens.cssContract.test.ts`).

### Type and shape

- Do set numerals in `--font-mono` with `tabular-nums` (plan §3.2).
- Do take every font size from the scale: `--fs1` to `--fs6` for text, and `--fsd1` to `--fsd3`
  only for a figure or a page-level title. A display step never sets prose (TO2).
- Do round a size that's off the scale to the nearest step, a tie upward, and never below `--fs6`
  (TO2).
- Don't set a radius over `--radius5` (plan §3.2).
- Don't scale the UI with `zoom`, transforms, or container scaling (plan D11).
- Don't load a font from another origin. The fonts ship as files, because the CSP allows fonts
  from `'self'` only (plan D21, TO8).

### Components and motion

- Do style a component through CSS classes that consume tokens, never through an inline style that
  reads a variable (plan D25).
- Do separate with hairlines in `--line-soft` (plan §3.2).
- Don't add a resting shadow in the dark theme. Use `--shadow`, which has none there, and
  `--shadow-float` for a floating layer (plan §3.2, and the comment on `--shadow-float`).
- Do give every control a focus-visible outline in `--accent` (plan §3.2).
- Do render the active rail button exactly as plan D7 specifies (plan §3.2).
- Don't give a `Badge` any variant but `bull`, `bear`, or `neut`. A warn or muted phase is a CSS
  class on a neutral `Badge` (plan §3.3, built-component API constraints).
- Do read tokens on each canvas draw rather than caching a colour (plan §3.4, plan D25).
- Do stop the LIVE pulse under `prefers-reduced-motion` (plan §3.3).
```

The Colors section's semantic table changes with it: the `--bull` and `--bear` row adds "and
nothing else in Tower or the kit (TO3)", the `--accent` row adds an open market, and the `--warn`
row adds an error to fix and a CRITICAL alert.

### 5.4 TO7: the rail and its tabs

| Position | Label | Desk | Slug |
| --- | --- | --- | --- |
| 1 | CASE | Discretionary | `/:product/case` (TD5) |
| 2 | SPECS | Discretionary | `/:product/specialists` (TD5) |
| 3 | JOURNAL | Discretionary | `/:product/journal` |
| 4 | CHAT | Discretionary | `/:product/chat` |
| 5 | LIBRARY (was SETUPS, ruling `1e2a84dc`) | Automated | `/library`, no product segment: the library spans all three |
| 6 | PERF | Automated | `/:product/performance` |
| 7 | SIGNALS | Automated | `/:product/signals` |
| 8 | MONITOR | Shared, the last tab | `/:product/monitor` |
| Bottom | TERMINAL | A link, TO10 | The terminal's route for the product |
| Bottom | SETTINGS | Shared | `/settings`, no product |

- **Grouping.** A hairline separates the two desks and MONITOR. Each desk is a `role="group"` with
  its name as `aria-label`, and the top bar names the desk and the page in full ("Discretionary
  desk / CASE"). A 56 px rail can't carry a desk name: DISCRETIONARY is 13 characters, about 66 px
  in mono at `--fs6`.
- **Discretionary first.** The operator's message of 2026-09-23 named it first (the register's
  entry "Tower gets two desks"), it's Tower v1 if 2.11 row 16 is taken as recommended, and `/`
  lands on CASE (TD5).
- **The width forces the short labels.** SPECIALISTS and PERFORMANCE are 11 characters, about 56 px
  at `--fs6` before letter-spacing, which is the rail's whole width. So SPECS and PERF stay.
- **SIGNALS, not LIVE.** LIVE is already the market-open label in the kit's `SummaryStrip` and the
  connection chip's word, so a LIVE tab would put one word on two things in the same view. SIGNALS
  says what the tab lists, and a signal here means a post-sprint signal.
- **SETTINGS, not SETUP**, which collided with SETUPS (F52), since rebuilt as LIBRARY (`1e2a84dc`).
- **PERF moves desks.** The operator's message of 2026-09-23 put Perf on the discretionary desk.
  Section 2.5 of the autodesk file moves it to the automated desk, since it scores the system's
  signals, and gives the discretionary desk JOURNAL, which scores the trader's own trades on the
  same definition. That move is mine.
- **Slugs are code** and stay when a label changes. `performance` and `specialists` are spelled out
  because a URL has no width limit.

### 5.5 TO14: the candles card

The candles sprint is revision 2, frozen, and halted after step A1
(`tasks/candlestick-specialist-plan.md`, STATUS and CONTRACT). As frozen, `candles` is the seventh
roster specialist, votes as the fourth `_DIM_OF_KEY` entry on the lean of the latest closed 30m
candle, and denies through hard gate H12 on the latest closed 15m candle (deliverables 3, 6 and 7).
The Tower session decides the card (`tasks/tower-inputs.md`).

- **Shape.** The dimension cards' shape, keyed by specialist key `candles` and labelled CANDLES: the
  STATE in words, the bias chip with its confidence, the one-line sentence and the "sees" chips.
- **STATE and sentence.** The V4 relation of the latest closed 4h candle to the latest closed 30m
  candle, with its V4 sentence as the one-line, character for character, as the plan uses it.
- **Bias.** The 30m lean (V3): UP is LONG, DOWN is SHORT, NONE is NEUTRAL, in the direction colours.
- **The five timeframes.** A strip of five cells: 15m, 30m, 1h, 4h, and daily. Each shows the V1
  candle state in words, the V2 flow state as a glyph (with, against, flat), and the lean as an
  arrow in its direction colour. The 30m and 4h cells are marked as the pair STATE reads, and the
  15m cell as what H12 reads.
- **The deny gate's reading.** One line: which side H12 would refuse now, or "none". A
  `SELLERS_IN_CONTROL` 15m candle refuses a LONG, and a `BUYERS_IN_CONTROL` one a SHORT.
- **DEFER.** The V5 sentence for `candles_stale` or `candles_incomplete`, hatched like every other
  DEFER.
- **Absent.** Until the sprint ships, no finding carries `candles`. The card stays and says "No
  candles finding in this cycle", since a card that vanished would read as nothing to see. The
  cycle timeline gets a CANDLES row after OPTIONS, and Dimensions and fusion gets a fifth tile that
  reads ABSENT until the panel carries a CANDLES vote.

The other SPECS changes from 2.5 of the autodesk file are part of TO1's redesign: the trajectory
field is hidden, because every mech finding carries a null trajectory (F50) and the digest renders
a missing one as "steady", so no card shows a trajectory until a producer writes one; the
volume_profile card shows its degraded state rather than hiding; and the regime-transition ribbon
is the nearest live reading of a strengthening or fading market, so SPECS carries it.

### 5.6 TO6: the Intel redirects

```caddyfile
route {
    @intelSpecs path_regexp intelSpecs ^/(gc|es|nq)/intel/specialists/?$
    redir @intelSpecs /tower/{re.intelSpecs.1}/specialists 308
    @intel path_regexp intel ^/(gc|es|nq)/intel(/.*)?$
    redir @intel /tower/{re.intel.1}/case 308
}
```

- **Why `route`.** The second pattern also matches the specialists path, so the order has to hold,
  and `route` runs its directives in the order written. Caddy's default directive order puts `route`
  ahead of every `handle`, so the catch-all never sees an Intel path.
- **Where.** Beside TD5's Tower block, between the `/ws` handles and the catch-all, in P3's commit.
  It lands with the removal, because before P3 the terminal still serves Intel.
- **Proof.** `caddy adapt` in the running image, as TD5 proves its block, and P3's smoke:
  `/gc/intel` and `/nq/intel/specialists` each answer 308 with `Location` at `/tower/gc/case` and
  `/tower/nq/specialists`.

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
8. **Scoped commands.** Cline kills any command its leg starts at 30,000 ms, and no flag raises it
   (2026-09-25; it was opencode's 120,000 ms before). The full frontend suite runs far longer (F19),
   so the implementer runs only file-scoped commands the plan has timed under that cap, and the
   orchestrating session runs the full suites and anything that doesn't fit. The plan re-measures
   the cap before the first dispatch.
9. **Mutants named with the tests that must fail**, aimed at the seam the user sees.
10. **Forbidden to the implementer**: `npm install` and `npm ci`, any build, dev servers, headless
    runs, docker, `deploy.ps1`, `git stash`, pushes, `.env*`, `config/` and `skills/`.
11. **Traps named**: ruff's `--no-cache`, `PYTHONPATH=src`, the live mounts (Tower's `dist` from
    P2), no `&&` in PowerShell 5.1, a Bash call that runs nothing and returns empty, junction
    deletion (F46), Cline's 30,000 ms kill, and `-m` named on every run because Cline saves the
    last one as the default.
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
Opus 5.5, and "reviews are reserved for impactful work at critical points"), the 2026-09-24
planner routing, the 2026-09-25 move of implementation to Cline, and the `AGENTS.md` implementation
bullet, except where a row names TO12 or TO13.

| Role | Who |
| --- | --- |
| Design | This session |
| Plan | `opus-planner-xhigh`, Opus 5.5 at `xhigh`, into `tasks/tower-plan.md` (TO11) |
| Plan review | `opus-plan-reviewer`, Opus 5.5 at `high`, once before the first dispatch |
| Build, and review fixes | DeepSeek V4.1 Flash: `cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "<one-line prompt>"`, one unit per worktree, `-m` named on every run. If the Claude Code classifier refuses a dispatch as an unsafe agent launch, the command goes to the operator and is never routed around. No fallback route is ruled |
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
| Cline kills a leg's command at 30,000 ms, and it returns empty | Only commands the plan timed under the cap, and a passing output that can't be empty (section 6, items 7 and 8) |
| The classifier refuses a Cline dispatch, or Cline refuses the leg | No fallback route is ruled, so the command goes to the operator (section 7) |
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
