# Desktop app and notification settings (2026-10-07)

STATUS: done. The desktop app is built, installed and running against the live terminal (S1 to
S6, one check left to the operator in OPEN). The frontend half is committed with its gates green
(F1 to F3); its review found no blocker, its test gaps are pinned, and its fixes (D-55 to D-64,
with D-67 to D-69 taken while writing them) are committed with the gates green. The in-app look
at the new settings card is done too (2026-10-07, a later session the operator sent to finish
this plan): the four frame switches lay out on one row inside the card, the master switch goes
on at once and persists with every decided default, and a mock large trade raises a Windows
toast under the app's name. C1's records (D643, the D-3 review) stand, and the deploy is handed
over as a time-bound step in OPEN. Nothing is deployed: the live web app is unchanged until that
deploy, and until then the app shows the terminal and raises only the tray's test notification.
LAST UPDATED: 2026-10-07T20:04:14Z
DONE:
- The Rust toolchain, the MSVC build tools and the Windows SDK are installed on D: (host only,
  nothing in the repo).
- `887f1500` the plan and the ruling.
- `44c145c5` prefactor: `PERMISSION_HEADS` and `frameLabel` exported from
  `frontend/src/features/intel/wording.ts`. No test file moved.
- `a3754434` F1, the red tests. Ten files: nine failed on the import of a module that didn't exist
  yet, and `topics.test.ts` failed five cases on `withExtraTopics` and `extra`.
- `d50124b6` F2 and F3. The ten F1 files pass, 136 tests. Gates, run
  by this session on that tree: `npx tsc -b` exit 0, `npm run lint` exit 0, `npm run knip` exit 0,
  `npx vitest run --maxWorkers=2` 199 files and 2892 tests passed (the baseline before this task
  was 192 and 2799). Two F1 test files changed with it, neither in an assertion: the `tape` helper
  in `rules.test.ts` took `undefined` for "no decimals", which a default parameter turns back into
  the default, so the case it existed for never ran; and the `Notification` stub in
  `NotificationsCard.test.tsx` was a class of statics, which the lint gate refuses.
- `f0b4c645` S1, the shell scaffold: `desktop/` with its manifest, build script, icons, the
  connect-page capability and an empty window-less `main.rs`.
- The dependency build: `cargo build --release` of the scaffold, one job at below-normal priority,
  `Finished` in 19m 56s with about 1.1 GB of RAM free beside the live stack (log
  `D:\rust\build-deps.log`). Its artifacts are in `D:\rust\target\booksmart-desktop`, so a later
  build compiles the app crate only.
- `7fd1e559` S3 red: `src/config.rs`, `src/nav.rs` and `src/toast.rs` held tests only, and
  `cargo test --release` failed to compile on 68 errors, each a name the tests call
  (`normalise_server`, `load`, `save`, `AddressError`, `is_local`, `same_origin`, `decide`,
  `Decision`, `valid_route`, `clip`, `Alert`, `NotifyMessage`, `TITLE_MAX`, `BODY_MAX`), log
  `D:\rust\test-red.log`.
- `b637e5e1` the D-3 review report, `docs/desktop-notify-code-review-2026-10-07.md`. One
  `opus-code-reviewer` leg (Opus 5.5 at high) read `44c145c5`, `a3754434` and `d50124b6` at
  `d50124b6`, so its line citations resolve with `git show d50124b6:<path>`. No blocker. Two major
  findings (M1: each open client raises its own copy of an alert; M2: a client loaded before the
  switch went on can sync it off for every client) and eight minor ones, five of them test gaps.
  It ran nothing: every finding is from reading and every mutant is argued.
- S3 green, in the commit that carries this line: the module code above its tests, the full
  `main.rs`, `tray.rs`, `bridge.js` and the connect page (`desktop/ui/`). `cargo test --release`:
  29 passed, 0 failed (log `D:\rust\test-green.log`). `cargo build --release`: `Finished` in
  3m 21s with 0 warnings (log `D:\rust\build-app.log`), binary
  `D:\rust\target\booksmart-desktop\release\booksmart-desktop.exe`. The binary hasn't been run.
- S4, the installer: `npx tauri build` in `desktop/`, `Finished 1 bundle`,
  `D:\rust\target\booksmart-desktop\release\bundle\nsis\BookSmart_0.1.0_x64-setup.exe`, 2.03 MiB
  (log `D:\rust\tauri-build.log`). About 1.1 GB of RAM stayed free during it.
- S5: the address was read from the caddy container's `CADDY_DOMAIN` and is `localhost`, so the
  app's `config.json` holds `https://localhost/`. The installer ran silently (`/S`, exit 0) into
  `%LOCALAPPDATA%\BookSmart`, with a Start menu shortcut that carries the app's identity
  (`System.AppUserModel.ID` is `com.booksmart.terminal`).
- S6, measured on the installed app against `https://localhost`, through a WebView2 debug port
  that was closed again afterwards:
  - The window opens on the terminal, logs in and shows moving prices. With no WebView2 left over
    from an earlier run the window is on screen 0.9 to 1.4 s after launch.
  - The page finds `window.__BOOKSMART_DESKTOP__` and can't change it. From the terminal's page
    `get_server` and `set_server` are refused and `notify` is allowed.
  - A `notify` from the page shows a Windows toast under the app's name and lands in the Action
    Center. The page's call reaches the shell under the production CSP through the fallback of
    premise 17, at the cost of one console warning and two CSP error lines per page load.
  - A second launch starts no second process and brings the running window forward.
  - A browser stays connected beside the app (premise 18).
  - Memory on the live chart: the shell 27 to 29 MB, its WebView2 processes about 587 MB.
  - Not measured by a script: a click on a toast. Three UI Automation attempts found no banner to
    click. It is the operator's check, in OPEN.
- The window state was never written, found on those runs: no `window-state.json` after several
  starts, so every start counted as the first and opened maximized. The plugin writes its file
  only when the app exits (`tauri-plugin-window-state-2.5.0/src/lib.rs:528`), and a tray app is
  ended by Windows or a kill instead. Fixed in the commit that carries this line (D-65), rebuilt
  (`Finished 1 bundle`, log `D:\rust\tauri-build-2.log`), reinstalled and measured: a `WM_CLOSE`
  hides the window and the process lives on; with the window restored to normal size, closed, the
  process killed and the app started again, the window came back not maximized 0.9 s after launch,
  where the build before it opened maximized every time. The file then exists, written at
  2026-10-07T13:10:36Z. The wiring is in `main.rs` and has no unit-test seam.
- A test-instrument incident, nothing in the repo: headless Edge, started with an empty profile
  directory for the two-client check, signed itself in to the Windows Microsoft account and began
  syncing into that directory. It was killed and the directory deleted. The check ran on headless
  Chrome with sync off, and that profile is deleted too.
- The review's test gaps m3 to m7, pinned in the commit that carries this line: six tests in
  `NotifierEngine.test.ts` and `useNotifier.test.tsx` that pass on the code as it stands. Each was
  shown to fail under the mutant the review names, one mutant at a time, and each mutant failed
  that one test and no other: every news event counted as live on the first snapshot; the baseline
  never marked as taken; the held answer keyed by frame without the product; a run that arrives
  during a read asking for no second read; a product switched on later not restarting the engine;
  the route check not anchored at its start. The source files are unchanged.
  A test of a bias read must page as the server pages: `pageRange` asks for a second page, so a
  fake that answers every request with one fixed list hands a row added mid-read to that same read.
- The red tests for D-55 to D-59 and D-64, in the commit that carries this line: seven test files
  and no source file. On the code as it stands 22 tests fail and 116 pass. The 22, by decision:
  D-55 four (the blob carries the master switch; an arriving blob overwrites this device's switch,
  both ways; a change to the switch alone pushes), D-56 five (the card switches on before the
  browser has answered, stays on after a no, and doesn't lock where nothing can be shown; the
  notifier stays on under a denied or an unasked browser), D-57 three (no tag reaches the browser
  notification, the engine or the hook), D-58 one (three heads-ups for one release across two
  restarts), D-59 two (the bias stream is asked for and the stored answers read with every frame
  off), D-64 seven (two frames in the defaults, the stored value, and the card; no alert for a
  session or a day change; no session name in the wording). Seven tests written or changed here
  pass before the code by design, as controls or as pins of behaviour the fix must keep: the shell
  message carries no tag, a frame switched back on takes a baseline, a granted browser stays on,
  the day wording, each new frame silent while its switch is off, and a device held on can still
  be switched off.
- `6c76f778` the decision row, D643 in `docs/work-inventory.md`. Another session had an edit of
  its own in that file, so the row was staged as one hunk and its edit stayed in the tree.
- The code for D-55 to D-59 and D-64, in the commit that carries this line, with the
  `**AMENDED:**` line for D-55 inside the CONTRACT block. Eight source files. The run named in the
  entry above goes from 22 failed and 116 passed to 138 passed. D-62 needed no code. Gates, run by
  this session on this tree: `npx tsc -b` exit 0, `npm run lint` exit 0, `npm run knip` exit 0,
  and `npx vitest run --maxWorkers=2` 199 files and 2967 tests passed, 0 failed (started
  2026-10-07T13:44:09Z; no commit touched `frontend/` during it).
  Two test files changed with it, neither in an assertion: three `setHistoryReply` lambdas gained
  a parameter type. `21432505` left `npx tsc -b` failing on two of them (TS7006), because that
  commit was gated with vitest alone and vitest doesn't check types. Run `npx tsc -b` after a test
  edit as well as after a source edit.
- The in-app look at the new settings card, in the commit that carries this line (2026-10-07, a
  later session the operator sent to finish this plan). `npx vite` with `VITE_USE_MOCK=true` and
  `VITE_MOCK_DEMO_MODE=true` on `127.0.0.1:5173`, the app pointed at it with the debug port 9223
  open, the page driven over CDP:
  - The card on `/gc/settings`: the status line reads `Delivered by the BookSmart desktop
    app.`, and the four frame switches are present (`30m`, `4H`, `Session`, `Day`), on by
    default and locked while the master switch is off.
  - Layout measured by DOM geometry, not by eye (the finishing session's model reads no
    images): the four frame inputs sit on one row, every switch, label, the status line and
    SEND TEST fully inside the card, nothing overlapping. The captures `card-off.png` and
    `card-on.png`, in that session's temp dir, are the operator's own look.
  - The master switch clicked: on at once (D-56), the frame switches unlocked, SEND TEST
    enabled, and `bs.notifications.v1` persisted with every default of D-6 and D-64.
  - A mock large trade raises a Windows toast: the app's toast history (WinRT,
    `com.booksmart.terminal`) was cleared and grew from 0 to 3 in 25 s; banners are allowed for
    the app (no `Enabled=0` in its notification settings); and the primary display's
    bottom-right corner, where banners show, changed between two captures 9 s apart (6.4% of
    the sampled corner). The bridge refuses a page-side patch (not writable), so no script read
    a toast title; the wording is pinned by the tests (D-38, D-63) and the captures
    `toast-1.png`, `toast-2.png` are on disk. In this mock setup large trades are the only
    kind that can alert, so the three toasts are its.
  - Restored: the app back on `https://localhost/`, Vite stopped, `Test-NetConnection
    127.0.0.1 -Port 9223` false, the app running with no debug port. Three mock large-trade
    toasts sit in the Action Center for the operator to see.
  - An environment incident on the way in, nothing in the repo: `frontend/node_modules` was
    found emptied at 19:28 UTC. Every Claude session had died by 14:41 UTC (the subscription
    access cut), the day's npm calls were read-only `list --global`, and the Recycle Bin holds
    no `node_modules`, so the emptying was a host-side deletion outside npm and outside every
    session, bounded to between 14:41 and 19:28 UTC and not named further than that. Restored
    with `npm install` (224 packages, `package-lock.json` unchanged), and the notify tests
    re-run green (6 files, 102 tests) before the app check.
  - Gates re-run by the finishing session on the tree as it stood (no product code changed in
    it): `python -m ruff check --no-cache src scripts tests` clean, and `PYTHONPATH=src python
    -m pytest tests -q` 9675 passed, 1 skipped, 26 deselected in 7m15s.
NEXT: none of this plan's own. The deploy and the toast-click check are the operator's, in OPEN.
The deploy is the only step that makes the notification frontend live, and it runs outside
market hours on the operator's word.
The other session also commits under `frontend/src/features/notify/` (`81fd0863`, `b321c1a6`), so
check `git status` and `git log` on a file there before editing it.
Judge a cargo run by its log's last lines, not by the exit code
of the `cmd /c "start /belownormal /b /wait ..."` wrapper, which reads 0 on a failed compile.
Every cargo command in a shell opened before the toolchain install needs
`$env:RUSTUP_HOME='D:\rust\rustup'` and `$env:CARGO_HOME='D:\rust\cargo'`, and calls
`D:\rust\cargo\bin\cargo.exe`; build with `$env:CARGO_TARGET_DIR='D:\rust\target\booksmart-desktop'`
and `$env:CARGO_BUILD_JOBS='1'`. `npx tauri build` also needs `D:\rust\cargo\bin` on `PATH`.
A killed app can leave its WebView2 processes alive for a while (0.6 s to more than 114 s
measured), and a start during that time waits with no window. Before reinstalling, stop the app
and then every `msedgewebview2.exe` whose command line names `com.booksmart.terminal`.
RUNNING: nothing outside the tree. No agent is dispatched and no build is in flight. The installed
app is running as an ordinary process with no debug port (`Test-NetConnection 127.0.0.1 -Port
9223` is false).
DECIDED: see `## DECIDED`. Every entry there is a recommendation of mine that the operator
delegated ("where you need my input go with your recommendations and make a record of it
somewhere", `tasks/operator-rulings.md` 2026-10-07). None of them is the operator's decision.
OPEN: see `## OPEN`.

## CONTRACT

**FROZEN:** 2026-10-07

**AMENDED:** D643 deliverable 1 keeps the master switch out of the `ui.v1` slice (D-55). The code
review found that a page loaded before the switch went on could write it off for every client.

Deliverables:

1. **Notification settings**: a persisted store (`bs.notifications.v1`) that travels in the `ui.v1`
   server blob as an optional `notifications` slice, all but the master switch, which stays on the
   device it was set on. Off by default.
2. **A notifier** that turns live events into alerts for every enabled product, on every route:
   large trades, absorption, sweeps, level reactions, stacking and pulling, news (release, heads-up,
   headline), and a bias change per frame.
3. **A delivery channel**: the desktop shell's native toast when the page runs inside the shell, the
   browser's `Notification` API otherwise, and a test send.
4. **A NOTIFICATIONS card** on the settings page that edits every setting in deliverable 1.
5. **Topic extras**: the topics the notifier needs are added to a product's subscription only while
   a setting asks for them. With notifications off, every topic set is what it is today.
6. **The desktop shell** under `desktop/`: Tauri 2, Windows only. One window on the configured
   server address, a tray icon, close to tray, single instance, remembered window size and position,
   a start-with-Windows toggle, a native toast with click to open, and a connect screen.
7. **An installer** built from it (NSIS, per user) and installed on this machine, with the server
   address seeded without printing it.
8. **The records**: the ruling, this plan, and one `Dnnn` row.

Done is decided by:

- `npx tsc -b`, `npx vitest run`, `npm run lint` and `npm run knip` in `frontend/`, with the test
  count above the baseline and no new failure.
- `cargo build --release` of the shell succeeds, and the installer exists.
- A run of the installed app shows the live terminal, and a browser tab on the same address stays
  connected beside it.
- A test notification raised from inside the page shows a Windows toast, and a click on it brings
  the window forward.
- `git status --short -- deploy config skills frontend/dist` is empty when the work ends.

Anti-goals:

- No edit to `deploy/Caddyfile`, and no write under `config/`, `skills/` or `frontend/dist`.
- No read, copy or print of `.env.prod` or `.env.staging`.
- No change to a default topic set, and no new server endpoint, topic or event.
- No order execution of any kind.
- No macOS or Linux build, no MSI, no code signing, no auto-updater.
- No bare `npm run build`.
- No deploy inside this plan. The frontend half reaches production through `scripts/deploy.ps1`,
  which is a separate, time-bound step.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | The WebView2 runtime is installed, version 154.0.4258.53 | measured | `(Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}').pv` | 2026-10-07 |
| 2 | MSVC 14.44.35207 with `link.exe`, and Windows SDK libraries 10.0.22621.0, are installed | measured | `Get-ChildItem D:\BuildTools\VC\Tools\MSVC`; `Get-ChildItem 'C:\Program Files (x86)\Windows Kits\10\Lib'`; `vs_BuildTools exit: 0` | 2026-10-07 |
| 3 | Rust 1.99.0 is installed under `D:\rust`, and a shell opened before the install needs `RUSTUP_HOME` and `CARGO_HOME` set by hand | measured | `rustc 1.99.0 (b940084d7 2026-09-28)` from the install run; a bare `rustc --version` in this session returned "no default is configured" | 2026-10-07 |
| 4 | C: has 23.5 GB free and D: has 274.8 GB free | measured | `Get-PSDrive C,D` | 2026-10-07 |
| 5 | The production page's CSP allows a `fetch` only to its own origin and its own WebSocket | measured | `deploy/Caddyfile:64`, `connect-src 'self' wss://{$CADDY_DOMAIN}` | 2026-10-07 |
| 6 | The frontend has no page-visibility handling, so a hidden window keeps processing events | measured | `Grep "visibilitychange\|document\.hidden\|visibilityState" frontend/src` returned 0 matches; the healthy case for that query is a file that pauses work when hidden | 2026-10-07 |
| 7 | An `OUTLOOK` event is a trigger and carries no verdict | measured | `src/booksmart/websocket/serializers.py:1046-1056`: `id`, `frame`, `trigger`, `status` | 2026-10-07 |
| 8 | A `subscribe` replaces the topic set and replays nothing | observed | `src/booksmart/websocket/server.py:1374-1414` | 2026-10-07 |
| 9 | `NEWS_STATE` is the whole window in one frame, sent on a change of fingerprint, polled every 60 s, and replayed on connect as a latest-only type | observed | `src/booksmart/websocket/server.py:255`, `:258-279`, `:1177-1215` | 2026-10-07 |
| 10 | The news window isn't filtered by product | observed | `src/booksmart/news/store.py:278-317` has no product in its `where`; `src/booksmart/main.py:3307` passes `news_window_snapshot` | 2026-10-07 |
| 11 | The server keeps a ring of past per-event frames and replays it on connect | observed | `src/booksmart/websocket/server.py:281-294`, `_HISTORY_TYPES` (`LARGE_TRADE` 100, `ABSORPTION` 100, `SWEEP` 100, `LIQUIDITY_MARKER` 200) | 2026-10-07 |
| 12 | The WebSocket server sets no cap on connections per user | observed | `src/booksmart/websocket/server.py:596-635`; a grep of `src/booksmart` for a connection cap found none | 2026-10-07 |
| 13 | Calendar release times are stored as UTC | observed | `src/booksmart/news/calendar.py:836-841` (D575) | 2026-10-07 |
| 14 | `scripts/deploy.ps1` has no frontend-only mode | observed | its parameters are `-Rollback`, `-Force`, `-SkipAIRoutePreflight` | 2026-10-07 |
| 15 | A `desktop/` directory doesn't enter the Docker image | measured | the `COPY` lines of `Dockerfile` name `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/`, `scripts/` | 2026-10-07 |
| 16 | The Tauri 2 API names the shell uses exist with the signatures it calls | observed | read in the fetched sources under `D:\rust\cargo\registry\src\index.crates.io-1949cf8c6b5b557f`: `tauri-2.12.1/src/webview/webview_window.rs` (builder at 266, 315, 1008, 1080, 1248; window at 2506 to 2576), `tauri-2.12.1/src/tray/mod.rs:203`, `tauri-2.12.1/src/ipc/capability_builder.rs:27`, `tauri-plugin-autostart-2.7.0/src/lib.rs:73`, `tauri-plugin-window-state-2.5.0/src/lib.rs:360`, `tauri-plugin-single-instance-2.5.2/src/lib.rs:49`, `tauri-winrt-notification-0.7.3/src/lib.rs:340`. The compile in S4 is what measures it | 2026-10-07 |
| 17 | Tauri's page-to-host call falls back from `fetch` to `postMessage` when the page's CSP refuses the `fetch`, and it does so under the CSP of row 5 | measured | On the installed app at `https://localhost`, a `notify` from the page showed a toast, and the console held one Tauri fallback warning and two CSP lines naming `http://ipc.localhost`. The mechanism is `tauri-2.12.1/scripts/ipc-protocol.js:55` to `:68` | 2026-10-07 |
| 20 | A remote page reaches a shell command only through a capability whose remote URL matches it, with or without an app manifest | observed | `tauri-2.12.1/src/webview/mod.rs:2080` (`plugin_command.is_some() \|\| has_app_acl_manifest \|\| !is_local`), and the test at `:2782` | 2026-10-07 |
| 21 | The navigation hook fires for the main frame only | observed | `wry-0.57.0/src/webview2/mod.rs:742` registers `NavigationStarting` and no frame handler | 2026-10-07 |
| 22 | The frontend's source holds no `window.open(`, `_blank`, `createObjectURL`, `visibilitychange`, `document.hidden` or `visibilityState` | measured | `Grep` for that alternation over `frontend/src` returns no file. It says nothing about what a dependency does | 2026-10-07 |
| 18 | The browser and the desktop app stay connected at the same time | measured | At 2026-10-07T12:56Z the app on `/gc/intel` and a headless Chrome on `/gc/chart`, both logged in at `https://localhost`, were read three times about 7 s apart. The last price moved in both on every read: 4106.6 and 4106.8, 4107.3 and 4107.4, 4109.1 and 4109.6 | 2026-10-07 |
| 19 | A release build of the shell fits in the host's free memory beside the live stack | measured | Four builds finished with one job at below-normal priority: the dependencies in 19m 56s, the app crate in 3m 21s, and two `tauri build` runs. Free RAM was 1.05 GB at the start of the last one and 1.44 GB after it | 2026-10-07 |
| 23 | The window-state plugin writes its file only when the app exits | observed | `tauri-plugin-window-state-2.5.0/src/lib.rs:528` to `:531` (`RunEvent::Exit`); `:473` to `:479` updates memory only on a close request; `:129` to `:163` is `save_window_state`, which writes on demand | 2026-10-07 |

Rows 16 to 19 were the blockers the build steps had to close. The compile closed 16, and 17 to 19
are measured above.

## DECIDED

All mine, delegated by the operator on 2026-10-07.

**Scope and route**

- D-1. Tauri 2, Windows only. The shell is thin: it loads the terminal from the server, so a
  frontend deploy reaches the app with no rebuild of the shell.
- D-2. Implemented in the main thread, on `main`, in small commits. No worktree, because there is
  no implementer leg.
- D-3. Review need check: **one review, after the frontend half and before the deploy that ships
  it**, scoped to `frontend/src/features/notify/`, `frontend/src/store/notifications.ts` and the
  three wiring edits. Reason: that half reaches the running system and changes what each product
  connection subscribes to. The shell gets no review: it isn't in the image, and a fault in it
  can't reach the web app.
- D-4. Mutation routine not run: these tests guard no signal, risk or data-integrity path, so the
  committed red-then-green pair is the bar.

**What raises a notification**

- D-5. The kinds are the chart's event-driven overlays plus the bias: bias change, news release,
  news heads-up, news headline, large trade, absorption, sweep, level reaction, stacking and
  pulling. UOA, SVI alerts, regime transitions and episodes are out of this version.
- D-6. Defaults: the master switch is off. With it on: bias, news release, a 5-minute heads-up and
  large trades are on; headlines, absorption, sweeps, level reactions and stacking and pulling are
  off. All three products are on.
- D-7. A tape event older than 120 s is dropped. That is what separates a live event from the ring
  the server replays on connect (premise 11). The cost is that a client clock more than two minutes
  wrong silences the tape kinds.
- D-8. A tape event raises one alert per identity (`TapeEvent.id`).
- D-9. A minimum gap applies to the tape kinds, per product and per kind: every event, 15 s, 1 min
  or 5 min, default 15 s. An event inside the gap is dropped, not queued. Bias and news are never
  held back.
- D-10. A level reaction alerts only on a terminal state, held or broken.
- D-11. Stacking and pulling alerts only at a key level.
- D-12. Large trades carry a minimum size per product, default 0, which means every print the
  server flagged.
- D-13. News is one stream for the whole app, not one per product (premise 10). Every connected
  product's copy is read and a release, a heads-up and a headline each alert once per key. The
  per-product switch doesn't apply to news.
- D-14. News impact is HIGH ONLY or HIGH + MEDIUM, default HIGH ONLY. The first snapshot is the
  baseline and alerts for nothing. A release is a known event whose `actual` goes from empty to a
  value. The heads-up is off, 1, 5 or 15 minutes before the stored time.
- D-15. The bias is the newest **answered** run of a frame, whatever started it. An alert fires
  when that run's verdict differs from the one before it. The first read after the app starts is
  the baseline and alerts for nothing; a reconnect that finds a change does alert. A run that
  failed or gave no answer changes nothing. Each frame, 30m and 4H, has its own switch.
- D-16. The bias is read with the page's own history reader over the last three days, on each
  connect and on each `OUTLOOK` event, because the event carries no verdict (premise 7).

**Delivery**

- D-17. Inside the shell the alert is a native Windows toast. In a browser it is the browser's own
  notification, so the card works in both places. With neither, the card says so.
- D-18. Sound is one switch, default on. "Only in the background" suppresses an alert while the
  window has focus, default always.
- D-19. A click on a bias alert opens `/{product}/intel`; on a tape alert, `/{product}/chart`; on
  a news alert it only brings the window forward.
- D-20. No in-app copy of an alert. The chart and the tape already draw the event.

**Wording**

- D-21. Bias: title `GC 30m bias · Longs only`, body `Turned from Shorts only · 09:30 NY · HIGH
  confidence`. The three states use the Intel page's own words.
- D-22. Large trade: title `GC · Large buy 120 @ 4012.3`, body `Flagged at 50 or more`.
  Absorption and sweep: `GC · Absorption, sell side @ 4012.3`, body the size and the impact.
  Level reaction: `GC · Level held @ 4010.0` or `Level broken`, body the level kind and tier.
  Stacking and pulling: `GC · Stacking at a key level @ 4010.0`, body the size change.
- D-23. News: release `USD CPI m/m: 0.4%`, body `Forecast 0.3% · Previous 0.2%`; heads-up
  `USD CPI m/m in 5 min`, body the forecast and previous; headline title `News`, body the headline.

**The shell**

- D-24. The name is BookSmart, the identifier `com.booksmart.terminal`. The icon is the gold
  rounded square of `frontend/public/favicon.svg`.
- D-25. The server address lives in the app's own config file under `%APPDATA%`, never in the repo.
  The first run asks for it; this machine's copy is seeded from the running caddy container.
- D-26. The window opens on a local splash page that checks the server and then loads it. An
  unreachable server shows a retry and a change-server control instead of a browser error page.
- D-27. Closing the window hides it to the tray, so the login and the notifier stay alive. Quit is
  in the tray menu. The tray menu: Open BookSmart, Reload, Send test notification, Start with
  Windows, Change server, Quit.
- D-28. Login is unchanged: once per app start, as the browser tab asks today.
- D-29. Only the configured server origin, and the local splash page, may call the shell. The
  shell exposes one call to the page, `notify`, with a capped title and body and a validated route.
- D-30. The page finds the shell through one object, `window.__BOOKSMART_DESKTOP__` (`version`,
  `notify`). A page in a browser, or in an older shell, doesn't find it and falls back.
- D-31. NSIS installer, per user, no administrator prompt. No auto-updater, because the shell
  changes rarely and the frontend updates through the server.
- D-32. Release profile only, built to `D:\rust\target\booksmart-desktop`, one job at a time and at
  below-normal priority, because the live stack shares this host.

Taken while writing the red tests (2026-10-07), on the same footing: mine, delegated.

- D-33. A release or a headline raises only within 30 minutes of its own time. Past that it is
  history, whatever the reason it was seen late.
- D-34. The first news snapshot is a silent baseline, with one exception: a print or a headline
  whose time is at or after the moment the notifier started still raises, because it happened
  while the notifier was running and only the frame was late.
- D-35. The notifier restarts when the bias plan changes (the bias kind, or which products are on),
  so a product switched on mid-session takes a fresh silent baseline instead of an alert.
- D-36. The news stream rides every connected product whatever the per-product switch, because
  news isn't a product's event. A release raises once across products.
- D-37. The first answer a frame ever has raises nothing, including after an empty first read.
  A change needs something to have changed from.
- D-38. The card's wording is fixed by `NotificationsCard.test.tsx`: the labels, the five status
  lines, the test alert's title `BookSmart`, and the failure toast. An empty minimum size means no
  minimum.
- D-39. The master switch asks a browser for permission only while its permission is `default`. A
  browser that already answered isn't asked again.
- D-40. The notifier's topics are armed on the boot connection too, because the server filters its
  connect replay by the topics armed before it. Known limit: in the session where notifications
  are first switched on with no cached news frame, a heads-up can't fire until the next news change
  or reconnect.

Taken while writing the code (2026-10-07), on the same footing: mine, delegated.

- D-41. The bias read looks back five days, not the three of D-16, so the last answer a frame has
  is still held after a holiday weekend. An on-demand run counts as an answer like a scheduled one.
- D-42. An order-flow alert that the gap or the background-only rule holds back is dropped, and it
  isn't raised later. A release that the impact or the kind setting filters out is consumed the
  same way: changing the setting afterwards doesn't raise it.
- D-43. The test alert reads `BookSmart` and `Notifications are working.`
- D-44. On the card, the frame switches lock while bias is off and the size fields lock while large
  trades are off, so a locked control always names the switch that would unlock it.
- D-45. A clicked notification opens only a route of the shape `/gc/intel`: two lowercase letters,
  one lowercase word. Anything else is ignored, because the route arrives from outside the page.

Taken while writing the shell (2026-10-07), on the same footing: mine, delegated.

- D-46. The page's `notify` is allowed by a capability added at run time and scoped to the saved
  origin, because premise 20 makes a capability the only way in and the address isn't known at
  build time. The bundled connect page gets `get_server`, `set_server` and `connect` in
  `capabilities/connect-page.json`. Each command also checks the address the window is on, which
  is D-29 enforced twice. A changed address adds a second capability until the next start; the
  window can't navigate to the old origin by then, and `notify` refuses it.
- D-47. The address rules: `https` only, and plain `http` only for `localhost` and `127.0.0.1` so
  the shell can be pointed at a dev server. No user name or password. The host is letters, digits,
  dots and hyphens, so no IPv6 literal and nothing a URL pattern reads as a wildcard. The path, the
  query and the fragment are dropped.
- D-48. The connect page and the server origin load in the window. Any other web or mail link opens
  in the default browser. Any other scheme is dropped. A request for a new window never opens one.
- D-49. The connect page tries again every 3 seconds by itself while the server doesn't answer,
  because this machine's stack can come up after the login that starts the app. It still offers
  RETRY NOW and CHANGE SERVER.
- D-50. The first run opens maximized. After that the window comes back at the size, position and
  maximized state it was left in.
- D-51. Start with Windows opens the window at login, not hidden in the tray, because the terminal
  asks for its login once per app start (D-28) and a hidden window would hide that prompt.
- D-52. The browser's background throttling is switched off for the window, so the 15-second
  heads-up check keeps its time while the window sits in the tray. Ctrl with plus and minus zooms.
- D-53. The connect page's words: `Connecting to <host>`; `<host> is not answering.` with `Trying
  again every few seconds.`; the field `SERVER ADDRESS` with `The address you open the terminal at
  in a browser.`; the buttons CONNECT, CANCEL, RETRY NOW, CHANGE SERVER. The refusals: `Enter the
  server address.`, `That is not a valid address.`, `The address must start with https://`,
  `Remove the user name and password from the address.`, `The address could not be saved.`
- D-54. A toast's title caps at 80 characters and its body at 240, cut with `...`. Line breaks and
  control characters become spaces. An empty title reads `BookSmart`.

Taken after the review and the first runs of the app (2026-10-07), on the same footing: mine,
delegated. The review is `docs/desktop-notify-code-review-2026-10-07.md`; its finding is named
beside each decision it caused.

- D-55. **The master switch stays on the device it was set on** (M2). `enabled` lives in
  `bs.notifications.v1` only. It is left out of the `ui.v1` blob, a blob that arrives keeps this
  device's switch, and a change to the switch alone pushes nothing. Two reasons: a client loaded
  before the switch went on would otherwise write it off for every client with its next push, and
  a notification belongs to one machine, so switching it on in the desktop app shouldn't make a
  browser elsewhere ask for permission. Every other notification setting still travels, and the
  last writer wins, as with the other slices. This departs from CONTRACT deliverable 1 and is the
  `**AMENDED:**` line there.
- D-56. **The switch goes on only where an alert can be shown** (m2). In the desktop app, and in a
  browser that has granted permission, it goes on at once. A browser that hasn't answered is asked
  first, and the switch goes on only on a yes; this replaces the order in D-39, which switched on
  and then asked. A browser that blocks notifications, or has none, shows the switch locked off
  under the line that says why. A device that holds the switch on and can no longer show an alert
  has it switched off when the page loads. So the notifier and its extra topics never run where
  nothing can be delivered.
- D-57. **An alert carries a tag built from its event's own identity** (M1), and a browser
  notification is raised with it, so two tabs of one browser show one notification for one event.
  A heads-up and its release carry different tags, or the release would replace the heads-up
  without a sound. The desktop app has one window and needs none. Two devices with the switch on,
  or the app and a browser, still show a copy each; D-55 is how the operator chooses where alerts
  appear.
- D-58. A heads-up is raised once per page load, not once per run of the notifier, so a settings
  change that restarts the notifier inside the lead doesn't repeat it (m1).
- D-59. Stored bias answers are read, and `OUTLOOK` is asked for, only while the bias kind, the
  product and at least one frame switch are on (m2). Switching a frame back on after all were off
  restarts the notifier for a fresh silent baseline, as D-35 does for a product.
- D-60. Stacking and pulling stays filtered in the page (m2). The server has no key-level filter
  and adding one is an anti-goal, so with that kind on every liquidity marker of an enabled
  product reaches the page and most are dropped there.
- D-61. SEND TEST reports only a refusal it can see at the call. One that the shell or Windows
  makes afterwards isn't reported, and the usual cause (notifications switched off in Windows, or
  Do Not Disturb) returns success from Windows anyway, so the page has nothing to show. The bridge
  stays as it is.
- D-62. The heads-up body leads with the release time: `08:30 NY · Forecast 0.3% · Previous 0.2%`.
  It was built and tested that way in `d50124b6` without a record, and it departs from D-23, which
  gave the forecast and previous only.
- D-63. The review's m8 stands as written. The tests assert whole titles because the titles are
  the wording D-21 to D-23 fix.
- D-64. **The notifier covers the session and day frames**, which the other plan left to this one
  (`tasks/intel-session-day-bias-2026-10-07.md`, "the notifier's frame list belongs to the desktop
  task"). Each has a switch, on by default like 30m and 4H. The rule is D-15's: the newest answered
  run of the frame against the one before it, so a session alert compares this session's answer
  with the last session answer, whichever session gave it. A session alert names its session the
  way the card does, `GC London session bias · Shorts only`; a day alert reads `GC Day bias · Longs
  only`. The day frame runs only on demand, so it alerts only after someone asks for a day read.
  The operator then asked the session that built those frames for *"a notification for the session
  frame"* (relayed to this session on 2026-10-07; that session records the words in
  `tasks/operator-rulings.md`). The request names the session frame and says nothing for or against
  the day frame. Keeping the day frame, behind its own switch, is a recommendation of mine, for
  three reasons. The go for this task covers every bias change in the Intel bias section. A 30m
  run made on demand already alerts, and so does a 4H one. A day read takes long enough that an
  alert on its result is useful.
- D-65. The window's size and position are written when the window hides to the tray and when it
  loses focus, not only at Quit (premise 23). A size changed and never followed by either is lost
  if the process is killed, which is the plugin's own limit.
- D-66. This plan names the live address, `https://localhost`. Deliverable 7 kept it unprinted
  because it could have been a private host name; it is this machine's name for itself, and the
  measurements read better with it.

Taken while writing the review fixes (2026-10-07), on the same footing: mine, delegated.

- D-67. The tags of D-57 are `gc:largeTrade:<event id>` for an order-flow alert,
  `bias:gc:30m:<run id>` for a bias change, and `lead:<key>`, `release:<key>` and `headline:<key>`
  for news, where the key is the news row's own. News carries no product, as in D-13.
- D-68. A session alert takes its session from the run, by the card's rule (`sessionInstant` in
  `frontend/src/features/intel/intelView.ts`): the open a scheduled run answers (its `close_at`),
  and for a run made on demand the time it read (its `as_of`).
- D-69. The card's switch stays unchecked while a browser's permission prompt is open, and a
  browser that says no leaves it off and locked. A device that holds the switch on and can show
  nothing isn't locked, so the switch can still be turned off there by hand; D-56 turns it off
  when the page loads in any case.

## Steps

**Frontend**

- F1. Red tests, committed alone. Verify: `npx vitest run <the new and edited test files>` fails
  for the stated reason.
- F2. `store/notifications.ts`, `features/notify/{rules,NotifierEngine,channel,useNotifier}.ts`,
  `features/notify/NotificationsCard.tsx`, the `extra` topics in `services/ws/topics.ts`, the wiring
  in `products/ProductProvider.tsx`, `app/providers.tsx` and `app/App.tsx`, and the slice in
  `services/settingsSync.ts` and `types/settings.ts`. Verify: the F1 files pass.
- F3. Gates: `npx tsc -b`, `npx vitest run`, `npm run lint`, `npm run knip`.

**Shell**

- S1. Scaffold `desktop/` and the `.gitignore` lines.
- S2. `cargo fetch`, then read the crate sources and correct every API name in premise 16.
- S3. `src-tauri/src/main.rs`, the splash page, the icons.
- S4. Measure free memory, then `cargo build --release -j 1`. Then the installer.
- S5. Seed the server address, install, run.
- S6. Verify against the live address: the terminal loads and logs in, a browser tab stays
  connected beside it, the tray test notification shows a toast, a click brings the window forward.

**Close**

- C1. The `Dnnn` row, the review of D-3, and the deploy handed over as a time-bound step.

## OPEN

- **A click on a toast, the operator's check.** Minimise the app, choose "Send test notification"
  from the tray icon's menu, and click the toast: the window should come forward. A script
  couldn't click it (three UI Automation attempts found no banner), so the last done check of the
  CONTRACT is measured only up to the toast showing. After the frontend deploy, a click on a bias
  or order-flow alert should also open that product's page.
- **A server that stops answering after the terminal has loaded.** The connect page covers the
  start. A reload during a deploy lands on WebView2's own error page; the tray's Reload or Change
  server recovers. No hook exists in wry 0.57 for a failed navigation, so this stays a known limit.
- **The deploy of the frontend half.** `scripts/deploy.ps1` recreates the product containers, so it
  runs outside market hours and on the operator's word. Until it runs, the desktop app shows the
  live terminal and raises no notification.
- **The Microsoft account's device list.** The headless Edge run in DONE signed in to the Windows
  account for under ten minutes before it was killed. If a sync device entry was created, it is on
  the operator's Microsoft account page and only the operator can remove it.
