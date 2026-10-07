# Desktop notifications, frontend half: code review (2026-10-07)

STATUS: complete
LAST UPDATED: 2026-10-07T12:30:22Z
TOOLS: Bash alive throughout (`git rev-parse HEAD` printed a 40-character sha on every call: `6f5b1b04...` at the start, `7fd1e559...` at the end, because another session committed). Nothing was executed against the code: no tsc, no vitest, no lint, no build, no cargo, by the host limit. **Every finding below is from reading, and every mutant is argued, not applied.** Each one says so again at the claim.
RANGE: `44c145c5`, `a3754434`, `d50124b6`, read at `d50124b6`. `git diff --stat d50124b6 -- frontend/src` was empty at the start and the in-scope paths were still empty at the end, so the working copy I read is that revision. Every `file:line` resolves with `git show d50124b6:<path>`. Server citations (`src/booksmart/...`) are against the working copy at `7fd1e559`.
DONE: all four priorities, the ten test files, the plan's CONTRACT, Premises, D-1 to D-23 and D-33 to D-45.
NEXT: nothing. The caller adjudicates.

Plan: `tasks/desktop-app-2026-10-07.md`. This is the review its D-3 asks for.

## Verdict in one paragraph

The topic wiring is sound: I found no way for it to over-subscribe, fail to unsubscribe, reconnect or thrash, and a page with notifications off asks for exactly what it asked for before. The engine's three rules (order flow, news, bias) are correct against the server's real wire shapes, including the bias-change rule. No blocker. Two major findings, and both come from the same plan decision rather than from a coding slip: the settings travel in the shared `ui.v1` blob, so (1) every open client raises its own copy of each alert, and (2) a client that loaded before the switch went on can switch it off for everyone without a sign. The rest is minor: a heads-up that can repeat, and five test gaps on the bias and news rules where a mutant I can name would survive.

## Findings by rank

| # | Rank | Finding | Where | Evidence |
|---|---|---|---|---|
| M1 | major | Each open client raises its own copy of every alert | `frontend/src/features/notify/channel.ts:58`, `frontend/src/features/notify/useNotifier.ts:37-51` | analytic |
| M2 | major | A stale client's settings push switches notifications off for every client, silently | `frontend/src/services/settingsSync.ts:97`, `:267`; `frontend/src/app/providers.tsx:128-133` | analytic |
| m1 | minor | A news heads-up repeats when the engine restarts inside the lead window | `frontend/src/features/notify/NotifierEngine.ts:92`, `frontend/src/features/notify/useNotifier.ts:51` | analytic |
| m2 | minor | The engine and its topics run on a client that can't show anything | `frontend/src/features/notify/useNotifier.ts:38`, `frontend/src/features/notify/rules.ts:49` | analytic |
| m3 | minor | The test named for the news baseline passes on the 30-minute rule instead | `frontend/src/features/notify/NotifierEngine.test.ts:157-161` | argued mutant |
| m4 | minor | No bias test has two products, so a mutant that mixes products survives | `frontend/src/features/notify/NotifierEngine.ts:250` | argued mutant |
| m5 | minor | D-35 (restart on a bias-plan change) has no test | `frontend/src/features/notify/useNotifier.ts:33-35`, `:51` | argued mutant |
| m6 | minor | The coalesced bias read (`rerun`) has no test | `frontend/src/features/notify/NotifierEngine.ts:201-204`, `:222-225` | argued mutant |
| m7 | minor | The route guard's start anchor is unpinned | `frontend/src/features/notify/useNotifier.ts:13`, `useNotifier.test.tsx:95` | argued mutant |
| m8 | minor, taste | Whole alert titles are asserted in three test files | `NotifierEngine.test.ts:72` and nine more, `useNotifier.test.tsx:63-66` | read |

## M1. Each open client raises its own copy of every alert (major, analytic)

The engine is one per page (`useNotifier.ts:39`), its dedupe state is in that page's memory (`NotifierEngine.ts:86-95`), and `enabled` reaches every client through the `ui.v1` blob (`settingsSync.ts:97`, `:165-167`). So the desktop app and a browser tab on the same account each run a full engine over the same streams. The shell shows a toast (`channel.ts:54`) and the tab shows a browser notification (`channel.ts:58`). Two tabs of one browser do the same twice, because the `Notification` is built with no `tag` (`channel.ts:58`), which is the browser's own way to collapse duplicates.

The plan's acceptance check is this exact arrangement: "a browser tab on the same address stays connected beside it" (CONTRACT, done checks).

What limits it: a browser that was never asked stays at `default` and `deliver` returns `false` (`channel.ts:57`), and D-39 means a synced-on tab doesn't ask. So the duplicate appears only in a browser where the switch was once turned on by hand, which is the browser the card was tried in.

Fix, one line each: pass a `tag` built from the alert's identity to `new Notification`, which settles tabs of one browser. App beside tab needs a decision the plan didn't take: keep `enabled` per device instead of in the blob.

Not run. I did not open two clients.

## M2. A stale client's push switches notifications off for every client (major, analytic)

`collectBlob()` always writes the local `notifications` slice (`settingsSync.ts:97`). A push fires on a change to ANY synced store (`settingsSync.ts:259-268`) and replaces the whole `ui.v1` value (`:286`, `:299`). Hydration is once per page load, on the first connect (`providers.tsx:128-133`), and the server wins (`settingsSync.ts:222`).

So: a browser tab loads Monday with `enabled: false`. The desktop app switches notifications on; the server blob now says on. The tab, never reloaded, collapses a card or changes a chart setting; its push carries its own `enabled: false`. The app keeps running correctly until its next start, which hydrates `enabled: false`. Notifications are off, no toast says so, and the trader finds out by missing a bias change.

This is the sync's existing last-writer-wins behaviour and every slice has it. It is a finding here because the other slices fail visibly (a theme reverts) and this one fails as an absence. The code does what CONTRACT deliverable 1 says; I think the plan is what is wrong, not the code.

Fix options, a plan decision: keep `enabled` out of the blob (device-local), or have `applyBlob` never turn `enabled` off.

Not run. Mechanism read from the four cited sites.

## m1. A heads-up repeats when the engine restarts inside the lead window (minor, analytic)

`warned` lives in the engine (`NotifierEngine.ts:92`) and a new engine is built when `enabled` or the bias plan changes (`useNotifier.ts:51`). The new engine subscribes to `NEWS_STATE`, the connection replays its cached frame to a new subscriber at once (`frontend/src/services/ws/ConnectionManager.ts:194-197`), `onNews` ends in `checkLeads()` (`NotifierEngine.ts:178`), and an event already warned is inside the lead again. Toggling a product switch on the card four minutes before CPI raises "in 4 min" after "in 5 min" already fired. Releases and headlines don't repeat: both need `ts >= startedS` on a first snapshot (`:165`, `:172`). Fix: restart only the bias baseline for the changed product, or carry `warned` across engines.

## m2. The engine runs on a client that can't deliver (minor, analytic)

`useNotifier` gates on `enabled` alone (`useNotifier.ts:38`) and so does `notifyTopics` (`rules.ts:49`). A browser at `default`, `denied` or `unsupported` that receives `enabled: true` from the blob adds the extra topics to all three connections and reads five days of `outlook_runs` on every `OUTLOOK` event per product (`NotifierEngine.ts:208-215`; two `get_history` calls a read, because `pageRange` asks once more to find the end, `frontend/src/features/intel/specialists/pageRange.ts:59-61`), then drops every alert at `channel.ts:57`. Two smaller cases of the same kind: `OUTLOOK` is subscribed and read with both frame switches off (`rules.ts:36-38` ignores `biasFrames`), and with stacking and pulling on, the whole `LIQUIDITY_MARKER` stream goes to every connection and is filtered in the page (`rules.ts:136`). Fix: gate both on `channelStatus()` being `desktop` or `granted`.

Related, same cause: a browser that received `enabled: true` already set has no control that asks for permission. The card asks only on the off-to-on click (`NotificationsCard.tsx:80-83`).

## Test strength (axes 2 and 3). All mutants argued, none applied

D-4 exempts these tests from the mutation routine, so an argued mutant is the bar the plan set.

**m3. The baseline test can't fail on the baseline.** `NotifierEngine.test.ts:157-161` is named "reads the first snapshot as a baseline" and its fixture is a print 3,600 s old. Mutant: `const live = true` at `NotifierEngine.ts:165`. The test still passes, because `now - e.ts > RECENT_S` on the next line drops the row. No other test gives a first snapshot a print under 30 minutes old and timed before the engine started, so D-34's rule for releases is unpinned. The headline half IS pinned (`:243-244`, a 60 s old headline in the first snapshot). Also, deleting `this.baselined = true` (`NotifierEngine.ts:176`) survives every test: each later fixture is either `before === false` or timed at or after the start. Fix: one case with a print 10 minutes old in the first snapshot, expecting nothing, and one with a new key timed before the start arriving in a second snapshot, expecting an alert.

**m4. Bias state is never tested across two products.** Mutant: `const key = frame` at `NotifierEngine.ts:250`. In production ES's verdict is then compared with GC's and false bias changes fire. Every bias test runs `['gc']` alone except `:336-341`, which only counts reads. This is the rule the operator asked for by name. Fix: two products with different stored verdicts, one new same-verdict run each, expecting nothing.

**m5. D-35 has no test.** Mutant: drop `biasPlan` from the deps at `useNotifier.ts:51`. `useNotifier.test.tsx` has no bias case at all. What the mutant costs in production: a product switched on mid-session takes its baseline from the read its first `OUTLOOK` event triggers, so the first change after switching on is spent silently.

**m6. `rerun` has no test.** Mutant: delete `read.rerun = true` at `NotifierEngine.ts:202`. `nextRun` (`NotifierEngine.test.ts:273-277`) awaits a flush after each event, so no test has an event arrive during a read. In production a 4H run finishing while the 30m run's read is in flight would then wait for the next event, up to 30 minutes.

**m7. The route guard's `^` is unpinned.** Mutant: drop `^` from `PAGE_ROUTE` (`useNotifier.ts:13`). None of the seven junk values at `useNotifier.test.tsx:95` ends in a valid route, so all still fail to match. Dropping `$` is killed by `'/es/intel/../x'`. Fix: add `'https://evil.example/gc/intel'` to the list. The guard itself is correct as written.

**m8. Wording is asserted in three files (taste).** `rules.test.ts` owns the sentences, which is right: D-21 to D-23 make them the contract. `NotifierEngine.test.ts` then asserts whole titles at `:72`, `:167`, `:187`, `:197`, `:222`, `:230`, `:287`, `:301`, `:324`, `:333`, and `useNotifier.test.tsx:63-66` does again. A wording change edits three files. The engine tests could assert a count and the route. Expect the caller to discount this.

**What is strong.** `ProductProvider.test.tsx` asserts through `replaceTopics`, the seam the server sees, and `:100-108` carries its own control. `topics.test.ts` pins that an empty extra changes nothing. The engine's order-flow tests pin stale (both sides of 120 s), seen, gap per product and kind, and gap expiry. `channel.test.ts` covers both channels, the throw, and the click. No test in the ten asserts on private state.

## Priority 1: topics. Suspicions checked and refuted

- **A flip reconnects or thrashes.** It doesn't. `ManagedConnection.replaceTopics` sends one `subscribe` call on the open socket (`ConnectionManager.ts:210-221`). A flip costs one call per connection. `notifyKey` is a string (`ProductProvider.tsx:71-73`), so a setting that changes no topic sends nothing, and `ProductProvider.test.tsx:100-108` pins that.
- **Notifications off changes a set.** It doesn't. `notifyTopics` returns `[]` when `enabled` is false (`rules.ts:49`) and `withExtraTopics` returns `base` itself for an empty extra (`topics.ts:106`). With `enabled` true and every kind and the lead off it is also `[]`.
- **It fails to unsubscribe.** Switching off changes `notifyKey`, the effect re-sends the route sets, and the server's `subscribe` replaces the set (`src/booksmart/websocket/server.py:1406`). Pinned at `ProductProvider.test.tsx:96-97`.
- **An extra topic gets the whole subscribe rejected.** All seven are in `VALID_TOPICS` (`server.py:155-192`).
- **The engine opens connections the app wouldn't.** `ds.subscribe` does create a connection (`ConnectionManager.ts:303-304`), but the engine's products are the enabled ones (`useNotifier.ts:41`), a subset of `connectionSet` (`ProductProvider.tsx:55-59`).
- **The extra frames trip the restored-state badge.** The staleness store does now see `LARGE_TRADE` and the rest on watchlist connections, but its only readers take `PRICE_TICK` (`frontend/src/shell/ProductSwitcher.tsx:68`, `frontend/src/shell/PeekDock.tsx:182`).
- **Another always-mounted listener starts receiving the extras.** The only other subscribers to these topics are page hooks (`useStructureLive.ts:259`, `useFlowLive.ts:241`, `useOutlook.ts:133`, `useTapeLive.ts`), mounted with their page.

## Priority 2: the engine. Suspicions checked and refuted

- **No order-flow alert can ever fire, because the server sends ISO times and the normalizer wants numbers.** `_serialize_datetime` does return ISO text (`src/booksmart/websocket/serializers.py:83-87`) and `normalizeTapeEvent` does use `finiteNumber`. The worker converts `ts` and `timestamp` to epoch seconds on every frame before dispatch (`frontend/src/services/ws/protocol.ts:128-151`, called at `:251`), so the numeric fixtures match what the engine receives.
- **A level reaction is always stale, because its time is when the test began.** The event is stamped at the transition (`src/booksmart/indicators/liquidity/level_reaction.py:1049`), and its id includes the state (`tapeEvent.ts:224`), so a pending state doesn't spend the terminal one's identity.
- **The first bias change after switching on is lost, because nothing reads a baseline until an event.** `onEachConnect` calls back at once when already connected (`connectionGate.ts:49-51`), so the baseline is read at engine start.
- **The `OUTLOOK` event races the stored row.** It is published after the run returns its id (`src/booksmart/outlook/service.py:134-142`), once per run.
- **News fires once per product.** `printed`, `headlines` and `warned` are engine-wide, and an older snapshot from a second connection can't un-print an event (`NotifierEngine.ts:163`).
- **An empty snapshot (the store returns `[]` while the database is not ready, `src/booksmart/news/store.py:285-287`) followed by a full one replays history.** Keys already held stay held, and anything new is bounded by the 30-minute rule (`NotifierEngine.ts:166`, `:173`).
- **Reconnect replay re-raises.** The ring replays, events over 120 s are dropped, and younger ones already raised are in `seen`.
- **Wrong product.** Every subscription is per product (`NotifierEngine.ts:105-112`), and the slot and the bias key both carry it. Unpinned for bias: m4.

One residual, not ranked: a client clock running behind the server makes replayed history look fresh, so with the gap at NONE a reconnect could raise up to a ring's worth. D-7 records the other direction only.

## Priority 3: the channel

Matches the contract. `bridge()` needs `notify` to be a function (`channel.ts:27-30`), the message is `{ title, body, silent, route }` (`:54`), the fallback needs `granted` (`:57`), and a throw from either side returns `false` (`:66-68`). The page navigates only for `^\/[a-z]{2}\/[a-z]+$` (`useNotifier.ts:13`, `:57`); JavaScript's `$` without the `m` flag doesn't match before a trailing newline. A news alert's `null` route opens nothing (`channel.ts:61`).

One note for the shell session, outside this range: `desktop/src-tauri/src/bridge.js:8` catches the refused call itself, so `deliver` returns `true` and SEND TEST can't report a refusal the shell makes asynchronously.

## Axis 1, 6, 7

- The prefactor `44c145c5` is a pure move: `HEADS` deleted from `intelView.ts`, the same three strings exported as `PERMISSION_HEADS` from `wording.ts`, two files, no test file.
- One departure from the plan's words: D-23 gives the heads-up body as "the forecast and previous"; the code leads it with the New York time (`rules.ts:225`), pinned at `rules.test.ts:196`. Harmless, unrecorded.
- D-16's three days is five in the code (`NotifierEngine.ts:42`), recorded as D-41.
- Nothing unrequested found. `DesktopBridge.version` is declared and never read by the page (`channel.ts:12`), which D-30 asks for.
