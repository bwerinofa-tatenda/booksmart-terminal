# Desktop app and notification settings (2026-10-07)

STATUS: in progress. The frontend half is committed with its gates green (F1 to F3) and its
review is back with no blocker. The shell is written, compiled and committed with its tests
passing (S1 to S3); the binary hasn't been run yet. Nothing is deployed: the live web app is
unchanged until the frontend deploy in OPEN.
LAST UPDATED: 2026-10-07T12:35:07Z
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
NEXT: the review fixes, one batch, red then green, in `frontend/src/features/notify/` and
`frontend/src/store/notifications.ts`. Read M1, M2, m1 and m2 and the test-strength section of the
report, write each decision into `## DECIDED` from D-55, then pin m3 to m7 and the fixes in a red
commit before the code. M2's likely fix (the master switch kept per device, out of the `ui.v1`
blob) departs from CONTRACT deliverable 1, so it needs an `**AMENDED:** Dnnn <reason>` line
inside the block in the same commit. Then re-run the four frontend gates. After that S4:
`npx tauri build` in `desktop/` for the installer.
Judge a cargo run by its log's last lines, not by the exit code
of the `cmd /c "start /belownormal /b /wait ..."` wrapper, which reads 0 on a failed compile.
Every cargo command in a shell opened before the toolchain install needs
`$env:RUSTUP_HOME='D:\rust\rustup'` and `$env:CARGO_HOME='D:\rust\cargo'`, and calls
`D:\rust\cargo\bin\cargo.exe`; build with `$env:CARGO_TARGET_DIR='D:\rust\target\booksmart-desktop'`
and `$env:CARGO_BUILD_JOBS='1'`.
RUNNING: nothing outside the tree. No agent is dispatched and no build is in flight.
DECIDED: see `## DECIDED`. Every entry there is a recommendation of mine that the operator
delegated ("where you need my input go with your recommendations and make a record of it
somewhere", `tasks/operator-rulings.md` 2026-10-07). None of them is the operator's decision.
OPEN: see `## OPEN`.

## CONTRACT

**FROZEN:** 2026-10-07

Deliverables:

1. **Notification settings**: a persisted store (`bs.notifications.v1`) that travels in the `ui.v1`
   server blob as an optional `notifications` slice. Off by default.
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
| 17 | Tauri's page-to-host call falls back from `fetch` to `postMessage` when the page's CSP refuses the `fetch` | mechanism | `tauri-2.12.1/scripts/ipc-protocol.js:55` to `:68`: the rejection handler sets `customProtocolIpcFailed` and resends through `window.ipc.postMessage`. That it works under the CSP of row 5 is not measured; step S6 runs it | 2026-10-07 |
| 20 | A remote page reaches a shell command only through a capability whose remote URL matches it, with or without an app manifest | observed | `tauri-2.12.1/src/webview/mod.rs:2080` (`plugin_command.is_some() \|\| has_app_acl_manifest \|\| !is_local`), and the test at `:2782` | 2026-10-07 |
| 21 | The navigation hook fires for the main frame only | observed | `wry-0.57.0/src/webview2/mod.rs:742` registers `NavigationStarting` and no frame handler | 2026-10-07 |
| 22 | The frontend's source holds no `window.open(`, `_blank`, `createObjectURL`, `visibilitychange`, `document.hidden` or `visibilityState` | measured | `Grep` for that alternation over `frontend/src` returns no file. It says nothing about what a dependency does | 2026-10-07 |
| 18 | The browser and the desktop app stay connected at the same time | not measured | row 12 supports it; step S6 measures it | |
| 19 | A release build of the shell fits in the host's free memory beside the live stack | not measured | 1.6 GB of RAM was free at 2026-10-07T11:10Z; step S4 measures free memory first and builds with one job | |

Rows 16 to 19 are the blockers the build steps close. They are also in OPEN.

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

- Premises 16 to 19, each until its step measures it.
- **The session and day bias frames.** Another session is adding them to the BIAS card
  (`tasks/intel-session-day-bias-2026-10-07.md`). The notifier covers 30m and 4H only. Nothing
  breaks silently: when `BiasFrame` widens, `npx tsc -b` fails in `NotifierEngine.applyBias`, and
  until then an unknown frame's switch reads as off. Trigger: that `tsc` failure, or the merge of
  that plan's frontend step, whichever comes first. The change is `NOTIFY_FRAMES`, the defaults in
  `store/notifications.ts` and two switches on the card.
- **A server that stops answering after the terminal has loaded.** The connect page covers the
  start. A reload during a deploy lands on WebView2's own error page; the tray's Reload or Change
  server recovers. No hook exists in wry 0.57 for a failed navigation, so this stays a known limit.
- **The deploy of the frontend half.** `scripts/deploy.ps1` recreates the product containers, so it
  runs outside market hours and on the operator's word. Until it runs, the desktop app shows the
  live terminal and raises no notification.
- Whether the Start menu shortcut the installer writes carries the app's identity, which decides
  whether a toast shows the app's name and icon.
