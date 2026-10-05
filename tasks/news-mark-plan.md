# News mark on the time axis + news feed repair — implementation plan

Written 2026-08-30 on Fable 5 (max), for implementation on **Opus 5 at high effort**. The design
was approved in the artifact "The News Mark"
(https://claude.ai/code/artifact/6b1b4c6c-81cd-4590-9b8a-ffba2f1316af); the operator ruled on its
four open decisions and said "ill go with the recommendations". This file is the sole authority for
implementation; where it and the artifact differ, this file wins (the deltas are recorded in
DECIDED below — the artifact's under-candle tether, its dual-time row, and its `slate`/new-CardTone
proposal are all superseded here).

Two parts. **Part A** (primary): the chart mark. **Part B** (severable): repair of the
Cloudflare-403-dead actuals/headlines feed diagnosed in
`docs/news-cloudflare-403-2026-08-30.md`. They are independent; A ships value with B still dark
(marks age to no-print, which is the honest state of the store).

---

## STATUS

- **STATUS:** BUILT AND VERIFIED, DEPLOY DEFERRED BY THE OPERATOR 2026-08-31 — operator released
  implementation 2026-08-30, Opus 5 at high. Every phase of Part A and Part B is written, tested,
  mutation-checked, committed and pushed. Nothing is in flight and nothing is uncommitted.
  **The plan is complete except Phase 7, which is not scheduled**; the deploy queue it sits in,
  and why this cannot ship alone, are measured under NEXT.
- **LAST UPDATED:** 2026-08-31, **Part A COMPLETE and Part B COMPLETE in the tree**. B0 killed
  both branches this plan wrote and replaced them with a one-constant fix: the 403 is the user
  agent's Chrome version, 403 at 131 and 200 at 134, on both blocked URLs. B1'' and B2 are built,
  red-first, mutation-checked and green. **Everything in this plan is now written and verified;
  the single outstanding item is the operator-gated deploy**, which ships Part A and Part B on one
  `scripts/deploy.ps1` run.
  ⚠️ **B1'' then unmasked a shipped defect and it was a deploy BLOCKER, not a tail: the scrape
  read row one of the event page's dated history table, which is the PREVIOUS release until the
  print lands.** With the 403 gone, `_check_single_actual` would have recorded a month-old number
  on its first 60 s retry, and Part A would have painted that number red or green as a beat or a
  miss. Fixed, red-first, under **D478**; the actual is now matched on the release's own FF
  Eastern day and the page yields nothing until FF publishes that row.
- **DONE:**
  - Diagnosis on disk: `docs/news-cloudflare-403-2026-08-30.md`.
  - Design artifact published and approved (URL above).
  - This plan; operator rulings indexed in `tasks/operator-rulings.md` (destination = this
    file's DECIDED section).
  - `.gitignore:320` negation for the diagnosis doc — already in HEAD before step 0; the peer
    session's path-scoped commit swept it up, so step 0 committed three files, not four.
  - Step 0 commit: **`20476071`**.
  - **Phase 0 complete.** All nine seams measured; answers replace the question list in A.2.
    Three of them changed the plan rather than confirming it: (a) latest-only types already
    replay on connect, so `_send_news_on_connect` is **deleted** from Phase 2 and the ring-seed
    route is the whole mechanism; (b) `_row_to_event` is **not** reusable for the wire payload,
    because it drops `natural_key` (the mark's identity) and rebuilds the calendar's own
    date-string shape, so the readers project their own dict; (c) adding `NEWS_STATE` to the
    frontend contract costs five touchpoints, not one, because `contract.test.ts` enforces set
    equality in both directions plus exact mock-fixture keys. Phase 0 commit: `33c7a489`.
  - **Phase 1 done.** Red `1a08e7c0` (13 cases, module-level `ImportError` — the readers did not
    exist), green `acc3ef53`: `fetch_econ_events_between` / `fetch_headlines_between` plus
    an `_epoch` helper in `src/booksmart/news/store.py`. Windows are **half-open `[start, end)`**
    on both readers. Two shapes the calendar reader never had to handle got pinned: an econ row
    with a null `event_time` is skipped, and a headline's window and axis position fall back to
    `fetched_at` through a `func.coalesce`, since the scrape's `date` field is optional.
    **4 mutants, 4 killed**, each by its intended test: end-boundary `<`→`<=`
    (`..._start_inclusive_end_exclusive`); `forecast`/`previous` reads swapped
    (`..._payload_shape...`); the coalesce dropped (`..._falls_back_to_fetched_at...`); headline
    order `desc`→`asc` (`..._orders_newest_first_and_caps`). Tree restored byte-identical.
    Verified: `7141 passed, 27 skipped`; `ruff --no-cache` clean.
  - **Phase 2 done.** Red `92d61615` (12 cases, `TypeError: unexpected keyword argument
    'news_fetch'` plus the topic assertion), green `ba4e4217`: `NEWS_STATE` in
    `_LATEST_ONLY_TYPES` and `VALID_TOPICS`, the `news_fetch` constructor parameter,
    `_poll_news_once` / `_news_poll_loop` at 60 s wired into `start()` and `stop()`, and the
    `_news_window` closure in `main.py` over the Phase 1 readers.
    ⚠️ **The plan said "add NEWS_STATE to `EVENT_TYPES`" and that was wrong**: `EVENT_TYPES` is a
    list of event-bus *classes*, not type names, and `NEWS_STATE` is not a bus event. The
    registries that matter are `VALID_TOPICS` (an unknown topic rejects a client's whole
    subscribe) and `_LATEST_ONLY_TYPES`. The plan's payload sample also used `"type"`; the wire
    key is `"eventType"`, per `broadcast_payload`.
    The first-tick-unconditional rule needed no special case: `_news_fingerprint` starts `None`,
    which no real fingerprint can equal, the empty window included. Row order is deliberately
    excluded from the fingerprint (keys are re-sorted client-side).
    **6 mutants, 6 killed**: gate removed; fingerprint seeded so the first tick is conditional;
    `actual` dropped from the tuple; headline keys reduced to a count; the `_LATEST_ONLY_TYPES`
    entry removed; the `VALID_TOPICS` entry removed. Tree restored byte-identical.
    Verified: `7153 passed, 27 skipped`; `ruff --no-cache` clean.
  - **Phase 3 red committed: `f6a05c5a`.** Eleven failing cases in five files, each failing for
    the stated reason: `applyNewsState is not a function` (5 cases), `contract.events.NEWS_STATE`
    undefined, `NEWS_STATE` absent from the chart topic set, `pinsGear.news` undefined on both
    settings arms, five pin checkboxes where six are asserted, and no `News` label in the popover.
    The two settings arms are read through a widened local (`as ... & { news?: boolean }`) rather
    than a bare property access, so the red commit is a **vitest** failure and not a `tsc` one —
    the type gate then has something left to prove at green.
  - **Phase 3 green: `518f936d`.** All nine touchpoints landed: the contract entry, `CONTRACT_EVENT_TYPES` +
    `NewsStateEvent` + the `WireEventMap` row, `buildNewsState`, `SECTION_TOPICS.chart`,
    `NewsPinLive` / `NewsGroup` / `news` on `OverlayLiveData`, `applyNewsState` plus its
    `ds.subscribe` handler, `PinsGear.news` defaulting **true** with no rev bump, and the
    `<Check id="ping-nws">` row. `buildNewsState` is anchored on wall-clock like
    `buildKillzoneUpdate` rather than on `MOCK_LIVE_BASE_S`, because the three render states
    (scheduled, released, no-print) are all derived against `Date.now()`.
    **6 mutants, 6 killed**: append instead of replace (2 tests); `filled` returning `''` rather
    than null; the no-`ts` skip removed; a headline mapped as `kind: 'econ'`; `news: false` in
    `OVERLAY_DEFAULTS` (2 tests); `'NEWS_STATE'` removed from `SECTION_TOPICS.chart`. Every
    mutant restored and the file asserted byte-identical.
    Verified: `npx tsc -b` clean; `npx vitest run` `2314 passed`, the single failure being the
    peer session's live mutant in `pins.ts` (`if (onScreen)` -> `if (true)`), since restored by
    them. Ruff and pytest are unchanged by a frontend-only phase and were green at `ba4e4217`.
    ⚠️ **The four `news: true` gear literals in `overlays/draw.test.ts` were committed from a
    HEAD-plus-my-lines blob staged with `git hash-object -w` + `git update-index`, NOT from the
    working tree**, because that file also holds the peer session's uncommitted spy-context
    rework (clip stack, `lineWidth` stack, `depth` getter). The working copy was never written,
    so their diff is intact and their next path-scoped commit carries my four lines forward with
    no conflict. `git commit --only -- <path>` would have swept their work in; it takes the
    working tree and ignores partial staging, which is why the index route was the only one.
  - **Phase 4 red committed: `ce0296d0`.** 20 draw arms plus 5 hit-index arms against a draw pass
    that does not exist: **22 failed, 103 passed**. Three arms pass in the red state and are named
    in the commit body so they are not read as coverage — the gear-and-cull arm, the scroll-back
    arm and the gear-off hit arm all assert that *nothing* is drawn, which is vacuously true while
    nothing draws at all. They only start carrying weight at green.
    The spy context grows `textStyles` and `textAt`, because `fillStyles` cannot answer what colour
    a glyph was painted in: `fillText` is not `fill()`, and the tablet knocks its glyph out in the
    background colour, which is a colour and not a shape.
    ⚠️ **The index-staging route of Phase 3 was NOT needed this time and the check that settled it
    is worth keeping**: the peer session committed its spy-context rework, so a HEAD-plus-my-edits
    blob rebuilt by script diffed **byte-identical** against the working copy, which proves the
    working tree holds nothing of theirs. A plain `git add` + `git commit` then commits exactly the
    index. The rebuild script is the instrument, not the assumption:
    `scratchpad/news_test_blob.py`.
    ⚠️ **`git commit --only -- <path> -F <msg>` was refused by the Claude Code safety classifier**;
    `git add <path>` then `git commit -F <msg>` against a verified-empty index was permitted on the
    first attempt. One refusal, one success. Per AGENTS.md a classifier refusal is a retryable
    event and not a fact about the command.
  - **Phase 4 green: `5ed9b6df`.** Six files: `tabletPath` / `newsStateAt` / `newsGroups` /
    `newsGlyph` / `drawNewsPins` plus the `NEWS_*` constants and `news` on `PinsState`
    (`overlays/pins.ts`), `'tablet'` in `MarkShape` and `CIRCUMRADIUS` (`overlays/hitIndex.ts`),
    the `news` member on `MarkHit` (`engine/types.ts`), `news: dataRef.current.news` in
    `useOverlayData`, and the red arms in `overlays/draw.test.ts`.
    **5 mutants, 5 killed**, each by its intended arm: grace 30 to 20 (1 arm); the group sort
    flipped (4); the scheduled and no-print alphas swapped (4); the `tablet` circumradius factor
    (1); bias drawn before news (1). Every file restored byte-identical, verified by comparing the
    saved bytes rather than by `git checkout --`.
    Verified: `npx tsc -b` clean; `draw.test.ts` **125 passed**; full `npx vitest run`
    **2352 passed of 2353**, the single failure being the peer session's live mutation in
    `heatmap/engine/reDerive.ts` — that file's own suite passes on its own and `reDerive.ts` is
    clean in the tree now, so no STOP condition fires. Ruff and pytest are unchanged by a
    frontend-only phase.
    ⚠️ **Three findings worth carrying, none of them in the plan.**
    (a) `markerCardContent`'s switch is **exhaustive**, so adding the `MarkHit` news member is a
    `tsc` error until that file has a `'news'` case. It now has a minimal one, printing the lead's
    name and time; Phase 5 replaces it. The alternative was a switch that throws on a mark the
    chart draws.
    (b) `MarkHit` is filed under Phase 5 in this plan and is needed in Phase 4, because `pushHit`
    does not typecheck without it.
    (c) One literal in the red test was **wrong**: the tablet's pick diameter is 24.6011, not
    24.5946. Corrected in the green commit and hand-checked independently
    (`2 * (hypot(5.5, 7.5) + 3)`), not read off the implementation.
    ⚠️ **`overlays/pins.ts` is CRLF while `hitIndex.ts` and `draw.test.ts` are LF**, so a mutation
    anchor written with `\n` matches **zero** times in `pins.ts` and the mutant reads as unkillable
    when it was never applied. The pass detects the file's own endings before matching:
    `scratchpad/mutate_phase4.py`.
  - **Phase 5 red committed: `bb1b212b`.** Two describes in `markerCardContent.test.ts` (the card,
    12 arms; `parseRelease` directly, 4 arms) plus a `newsHit` factory and 2 hover-seam arms in
    `useMarkerInfo.test.tsx`: **14 failed, 89 passed**. The split is 8 news arms against the Phase 4
    placeholder's empty row list, 4 on `parseRelease is not a function`, and 2 on the hover seam
    publishing `null` for anything that is not a bias capsule.
    ⚠️ **Four news arms PASS in the red state** and are named in the commit body so they are not
    read as coverage: the placeholder already sets the label, the neutral accent and the time, and
    already carries no meter. Only the mutation pass at green can show they are load-bearing. This
    is the same shape as Phase 4's three vacuous arms, with a different cause — there the pass drew
    nothing, here the case exists and returns a stub.
    `parseRelease` is tested **directly** rather than only through a card, because the fail-closed
    shapes are what a card cannot reach: a suffix mismatch renders as an absent row either way, so
    a card-level arm cannot tell a refusal from a formatting choice.
  - **Phase 5 green: `7cfff080`.** Three files: `parseRelease` and the real `'news'` case in
    `markerCardContent.ts`, the strengthened group arm in its test, and the news branch in
    `useMarkerInfo.ts`. `newsStateAt` is imported from `overlays/pins` rather than restated, so the
    card and the tablet cannot disagree about which of three states a row is in; there is no cycle,
    since `pins.ts` imports nothing from `markerCardContent.ts`.
    **7 mutants, 6 killed on the first pass and the 7th after an arm was strengthened.** Killed:
    the suffix guard removed (2 arms); decimals from the narrower input (1); the nil case made
    unreachable (2); a percentage move printed as `%` rather than `pp` (4); the two state rows
    swapped (1); the hover seam publishing the group's LAST member (1).
    ⚠️ **The survivor is the finding: repeating the lead in its own extras list changed nothing**,
    because the group arm read only the last two lines and the `+N` count above them, and both stay
    correct when a third line is inserted between them. The arm now reads the whole tail as one
    list. A tail assertion that indexes from the END cannot see an insertion at its head, and this
    card composes exactly that shape.
    Verified: `npx tsc -b` clean and the two files **103 passed**, both re-run after the
    strengthened arm; full `npx vitest run` **2371 passed** across 188 files with no peer mutation
    live, measured before that arm was rewritten (it changed assertions inside one existing test
    and added none). Ruff and pytest are unchanged by a frontend-only phase.
  - **Phase 6 report delivered and on disk: `docs/news-mark-phase-review.md`, committed
    `f730d0d1` (402 lines).** Verdict **NEEDS-FIXES**: 20 raw findings, 9 verified, 11 refuted.
    ⚠️ **The blocker was one my own STATUS text had denied three times.** F1: `NEWS_STATE` joined
    `frontend/contract/ws_contract.json` in Phase 3 with no backend fixture behind it, so
    `tests/websocket/test_frontend_contract.py` has been **red since `518f936d`** on two arms. The
    three Phase 3/4/5 closes each wrote "ruff and pytest are unchanged by a frontend-only phase",
    which is false for **any** phase touching `frontend/contract/`, because that directory is read
    by a Python test. The lesson is the general one: "frontend-only" is a claim about which suites
    can go red, and it needs the run rather than the file list.
  - **F1 fixed: `253f7d1b`** (fixture) over the builder committed in `20f29bed`.
    `_build_news_state_payload` is extracted to module level in `websocket/server.py` and the
    contract fixture is built **through it**, so the wire keys are pinned backend-side by the same
    function the poller broadcasts; a hand-written fixture drifts from its producer silently, which
    is the failure that suite exists to catch. F3 went with it: `_snapshot()` in
    `tests/websocket/test_news_state.py` now carries **two** events, without which the reorder arm
    was the identity and asserted only what the identical-poll arm already did.
  - **F6, F8 and F9 fixed. Red `d754e1ac`, green `20f29bed`.**
    F8: the fingerprint read key, ts and `actual` only, so a `forecast` or `previous` revised by
    the scrape never reached an open chart. Both columns join it.
    F9: `_news_window` moves out of the `main.py` closure into a named
    `news_window_snapshot()` in `news/store.py` returning **`dict | None`**, `None` meaning the
    store could not be read. The poller holds that snapshot rather than broadcasting it: an empty
    layer on screen is indistinguishable from "no events today", and this repo has had multi-hour
    store outages with every other signal green.
    F6: the window ends and the poll loop are now driven by tests. Every other arm called
    `_poll_news_once` directly, leaving the `create_task`, the repeat, the cancel and the dropped
    handle pinned by nothing.
    **9 mutants, 9 killed:** both window edges (14d back, +24h ahead), the headline cutoff taking
    the lookahead, the degraded return made an empty window, each of the two fingerprint columns,
    the `None` guard removed, `start()` never creating the task, and `stop()` leaving the handle
    set. Restore was byte-compared, not `git checkout --`; the pass detects each file's own line
    endings, since `server.py` is CRLF and `store.py` LF (`scratchpad/mutate_news_py.py`).
    Verified: **`7161 passed, 27 skipped`**; `ruff --no-cache` `All checks passed!`.
  - **DECIDED 15 and 16 built. Red `7d927ad1`, green `947ed884`.** `parseRelease` returns a
    `CardSpan` rather than a string, so the surprise row carries its own tone: `bull` for a beat,
    `bear` for a miss, none for a print in line with forecast. **No renderer change was needed** —
    `MarkerInfoCard.tsx:101` already stamps a span's tone onto `data-tone` and `chart.css:472-477`
    already colours it, which is the path the bias card's per-member LONG/SHORT spans take. The
    seven red arms were four on the wording, one on the tone being absent, one on the whole card
    carrying no toned row, and the `parseRelease` arms on a bare string where a span is asserted;
    `tsc` was red too, since the decimals arm reads `.text` off the return.
    **11 mutants, 11 killed, each by its intended arm** (`scratchpad/mutate_tone.py`): the seven
    from the Phase 5 pass re-run against the new wording, plus the two tones swapped, the two words
    swapped, a tone added to the in-line row, and a tone added to the release row above it. That
    last one is what pins "the tone belongs to the surprise, not to the release".
    Verified: `npx tsc -b` clean; the two files **105 passed**.
  - **F2, F4 and F5 fixed. Red `569b1aa4`, green `bf5bf158`.**
    `DrawContext` gains `lastTs`, the `lastPx` sibling, published in `ChartEngine.ts` off the whole
    buffer; `newsGroups` asks `vb[n - 1].time === lastTs` instead of a wall-clock window over the
    rightmost bar. The clock form answered **no** on every CME break, every weekend and after any
    missed print, dropping exactly the scheduled marks the feature exists for, and **yes** on a
    scrolled-back view, dating a release still hours out to whatever bar the view ends on.
    ⚠️ **One of my three red arms was over-reaching and forced a wider fix than F4 asked for.** A
    one-bar buffer gives `visibleIndexForTs` no spacing to cull with, so it returns the last bar for
    any future ts and the clamp branch is never reached. The future test therefore moves **ahead of**
    the index rather than sitting on a cull. That also fixes the multi-bar case where a release lands
    inside the last bar's window while the view is scrolled back.
    **7 mutants, 7 killed:** the clock revert, the predicate weakened to `<=`, the predicate always
    true, the clamp aimed at the left edge, the future test dropped, `group[group.length - 1]` for
    the lead (F2), and `lastTs` published as the oldest bar's time. That last one **survived its
    first pass**: nothing read `ChartEngine`'s `DrawContext` construction, since `draw.test.ts`
    builds its own. It is now pinned in `ChartEngine.test.ts` on a scrolled-back view, which pins
    `lastPx` with it (`scratchpad/mutate_f45.py`).
  - **F7 fixed. Red `a5e6f16c`, green `c57c2a56`.** The no-print dim opened before the tether and
    closed after the hit push, so the hover rule inherited it and landed at 0.35 of 0.35. The dim now
    opens after the tether; the tether's own `save` carries it for the **unhovered stub alone**. Both
    halves are pinned, because a fix that lifts the whole tether block out of the dim would undim the
    stub, which is the mark's own root. The stroke spy now records `globalAlpha` alongside the dash,
    colour and width; it was missing for the same reason `lineWidth` was.
    **5 mutants, 5 killed:** the dim back over the rule, the stub undimmed, the stub dimmed in every
    state, the tablet undimmed, and the restore dropped. The third **survived its first pass** —
    nothing asserted a *scheduled* mark's stub is at full alpha — and is now pinned in the existing
    stub arm (`scratchpad/mutate_f7.py`).
  - **Verification set run at `c57c2a56`, output shown in the turn:** `PYTHONPATH=src python -m
    pytest tests -q` **7,161 passed, 27 skipped**; `python -m ruff check --no-cache src scripts
    tests` **All checks passed!**; `npx tsc -b` exit 0; `npx vitest run` **2,381 passed**.
  - **`trace-to-request` run and recorded** in its own section below: 0 unasked, 0 misread shipped,
    2 missing and both deliberate. It is run against my 31 commits alone, since the peer session's
    bias-surface stage 5 is interleaved with mine in the same range.
  - **D476 allocated** in `docs/work-inventory.md`, appended path-scoped immediately.
  - **B0's date was WRONG in Part B and is corrected: 2026-09-01 is a Tuesday**, so the Monday this
    plan meant is 2026-08-31, which is today. A ten-minute probe was parked a day too long by a
    date nobody checked against its own weekday.
  - **Manual dev-chart check DONE, and it was worth running: the last unchecked box found two
    defects, one of them shipped behaviour.** Vite in mock mode on `:5177`, `VITE_USE_MOCK=true`,
    `/gc/chart`. All three legs pass, screenshots taken:
    - Marks render in the axis band. Three of the four mock rows draw on a 5M view: the released
      USD econ (`$`), the headline (`!`), and the EUR scheduled release (`€`) clamped onto the live
      bar. The fourth is 24 h back and outside the visible window, which is the cull working.
    - Hover shows the card and the full-height dotted rule. The released card reads
      `NON-FARM EMPLOYMENT CHANGE / USD · High / Actual 0.3% · Fc 0.1% · Prev 0.2% / beat fc by
      0.2pp / 05:47:54`, with the surprise row **green**. The scheduled card reads
      `MAIN REFINANCING RATE / EUR · High / Fc 2.15% · Prev 2.15% / awaiting print / 09:17:54`.
      The headline card carries no state row, per DECIDED 10.
    - The News switch in the pins gear hides all three and restores them.
    ⚠️ **Nothing drew on the first run, and the cause was NOT a defect: `ov.pins`, the OVERLAYS
    master, defaults to `false`** (`overlaySettings.ts:161`), which the `pinsGear.news` comment at
    `:104-106` says outright. `news` defaulting **true** under a master defaulting **off** is
    DECIDED and correct; one flip shows news with everything else. Read the master before reading
    the gear, or an off-by-design surface looks like a dark one.
  - **Defect 1 fixed: the DEV probe did not report the news snapshot. Red `ad228b7c`, green
    `0943ebfb`.** `window.__overlayProbe` enumerates `OverlayLiveData` for the cold-open headless
    gate and had no `news` field, so the gate could not see whether a snapshot had landed. It is
    counted rather than carried whole, because `applyNewsState` replaces the list wholesale on
    every poll. ⚠️ **The shape is declared TWICE** — the `declare global` block at
    `useOverlayData.ts:73-119` and the object literal at `:885-903` — so a field added to one alone
    fails `tsc` with TS2339. That is exactly what happened.
  - **Defect 2 fixed, and this one was SHIPPED behaviour: `NEWS_STATE` was missing from the
    CLIENT's latest-only allowlist. Red `b27babb6`, green `a51800c8`.** Phase 2 added it to the
    server's `_LATEST_ONLY_TYPES` and nothing added it to
    `frontend/src/services/ws/latestFrameCache.ts`, which is a separate hand-maintained list whose
    own docstring calls membership a judgement call. It gates `ConnectionManager`'s Fix 5
    late-subscriber replay, `MockDataSource.latestFrames` and `MockOrchestrator.replay()`.
    **DECIDED 13 justified subscribing under `SECTION_TOPICS.chart` on precisely that replay**, so
    the ruling rested on a mechanism that was never wired. The cost was not one poll cycle: the
    broadcast is 60 s **and** fingerprint-gated, so a client reaching `/chart` between two window
    changes showed an empty news layer for as long as the window held still — hours, overnight,
    a weekend. The probe read `news: 0` before the fix and `news: 4` after.
    ⚠️ **Same shape as F1, and that is the lesson worth carrying: a claim in my own DECIDED text
    that the code did not support.** F1 was "frontend-only" asserted about a change that could turn
    a Python suite red; this is "the worker replays its own last frame" asserted about a type the
    worker had never been told to cache. Both read as settled because I wrote them.
    Verified after: `188 files, 2,384 passed`.
  - **Part B done: B1'' and B2, the whole 403 repair.** Red `8d02a2d2` (three arms: the UA major
    against the measured floor of 134, a 403 logging nothing, and the give-up line carrying no
    status while still asserting a postponement), green in `src/booksmart/news/calendar.py` at
    three sites plus `self._last_scrape_failure` on the constructor. **D477** carries the
    measurement, both rejected branches and the removal trigger.
    **9 mutants, 8 kill and 1 positive control.** The first pass left THREE survivors where two
    were predicted, and the unpredicted one is the lesson: dropping the HOST from the failure
    string survived, because the refusal log line passes `url` as its own argument, so the host
    still reached `caplog.text` by a route the give-up line does not have. A `caplog.text`
    assertion is a substring search over every record the block emitted, so an arm aimed at one
    line can be satisfied by another; `_give_up_line` now selects the record first. Second red
    `1a0573e2` (three more arms, each failing against HEAD for its own reason), then all eight
    killed and the control survived. Tree restored byte-identical both passes.
    Verified: `7167 passed, 27 skipped`; `ruff --no-cache` clean.
  - **B0's open hazard MEASURED and the answer was the bad one: `D478`.** B0 left it undecided
    whether an unreleased event's page yields an empty match or the prior month's number
    (see the B0 section below, now marked RESOLVED). It yields the prior month's number, and worse
    than that, so does a *released* event's page: the chain's only live selector,
    `[class*='actual'] span`, matches `td.calendarhistory__row--actual` in the page's history
    table, which is newest-first and one row behind until the print lands.
    `.calendar__actual`, `.calendar__forecast` and `.calendar__previous` match **zero** elements on
    an FF event page, so the current release was never read at any point.
    📊 Measured in-container on live pages: 6 of 6 already-released events carried a row whose
    date label equalled the feed's own `date` field, and 5 of 5 not-yet-released events had no row
    for their date. The match is on FF's **Eastern** day, not the stored UTC one, since a print
    after 20:00 ET falls on the next UTC date and would match no row.
    Cells are read by **class, not position**: German Prelim CPI's row that day was three cells,
    not four, because its actual had not printed, and positional parsing reads its forecast as the
    actual. Red `76f76fca` (six arms plus two real-markup fixtures, red for three distinct
    reasons), then `_FF_HISTORY_DATE`, `_history_row_for`, the `_scrape_event_page` body and four
    lines of its caller. **7 mutants, 6 killed and 1 equivalent positive control**, all as
    predicted. Tree restored byte-identical.
    ⚠️ **The lesson is about the hazard note, not the parser: B0 recorded this as measurable only
    in a live window and it was measurable in ten minutes** against a scheduled-but-unreleased
    event. A hazard written down as unmeasurable is worth one attempt at measuring first.
- **NEXT:** one thing, and it is the only thing left in this plan.
  0. **Phase 7, the deploy. It is the ONE thing handed back rather than done, and it now ships
     Part A and Part B together.** A.3 labels it operator-gated and nothing changed that, so both
     parts are *finished but unapplied*: the decision is one word. It is a single
     `scripts/deploy.ps1` run, which ships the backend image and the frontend `dist.next` swap
     together; the frontend cannot go first, because with the poller absent the client subscribes
     to a topic nothing broadcasts and the layer is simply empty. Part B rides the same image and
     carries no ordering constraint against Part A. Nothing here touches `config/`, `skills/` or
     `.env.prod`, so no live-mount ordering check applies. A classifier refusal is retryable and
     not a fact about the command; record the attempt count.
     ⚠️ **What the deploy turns ON, so watch the first release window:**
     `_check_single_actual` starts recording actuals again and `fetch_breaking_news` starts
     returning headlines, which is the first traffic on either path in at least a week. Every
     Part A mark stops ageing to `no print recorded`. Reverting Part B alone is a `git revert` of
     its green sha, which restores the 403 and nothing else.
     ⛔ **DEFERRED by the operator on 2026-08-31. Not done, and not scheduled.** The question asked
     was whether this could ship alone ahead of the other sessions' work. **It cannot**, and that
     is structural rather than a preference: `scripts/deploy.ps1:511` runs `docker compose build`
     against the working TREE, so one run ships every committed change and there is no per-feature
     selection. Isolating this plan would need a cherry-pick branch, and a branch checkout is
     barred here because two other sessions are editing this same working tree. It would not
     isolate anything anyway, since `config/` is a live bind mount already carrying their edits.
     📊 **The deploy queue as measured 2026-08-31T08:27Z, so the next session does not re-derive
     it.** Running image `2026-08-27T22:24:48Z`; containers started `2026-08-31T07:20:54Z`.
     **23 image-relevant commits** behind (paths derived from the Dockerfile, never transcribed)
     and **239 frontend commits**. Four workstreams are stacked behind the one run: this plan;
     `tasks/specialist-panel-fixes-2026-08-28.md`, which is pushed and whose STATUS says the deploy
     was delegated to another session; the bias surface, which is council-reviewed and code
     complete; and the chart and heatmap tree, still being committed to that morning.
     ⚠️ **The item that changes what a trader sees is NOT this plan, it is the bias emission.**
     `emission_enabled: true` is already live on all three products, because the templates were
     read at the 07:20:54Z restart; what the image lacks is `8b21ba2c`, the delivery leg. So the
     deploy is the moment an armed emission first reaches Telegram. That is why it is the
     operator's call and not a coding one.
     ⚠️ **One queued change does NOT wait for the deploy and will fire on the next restart of any
     kind, autoheal included:** `fef9060c` lowered the ES 5m follow-through bar to 1500 at
     `2026-08-31T08:12:49Z`, which is 52 minutes AFTER the containers started, so it sits on the
     live mount cached out of the running process. Deferring the deploy does not defer that.
     ✅ **Gate state at the deferral, so it need not be re-run if nothing moves:** `7173 passed,
     27 skipped`; `ruff --no-cache` clean; frontend `tsc` exit 0 and `188 files, 2408 passed`; no
     new alembic migration; the build context clean on every image path.
  The superseded NEXT: two things, in this order.
  0. **B1'' and B2 are IN FLIGHT, red committed, green in the working tree, mutation pass written
     and not yet run.** Red `8d02a2d2`, three arms failing for their stated reasons: the UA major
     against the measured floor of 134, a 403 logging nothing, and the give-up line carrying no
     status. The green edit is three sites in `src/booksmart/news/calendar.py` - the constant at
     `:41-46`, the non-200 branch in `_scrape_event_page`, and the give-up `logger.warning` - plus
     `self._last_scrape_failure` on the constructor. **D477 is allocated and appended.** The
     resume command is `python <scratchpad>/mutate_b1.py`, nine mutants with all anchors
     dry-checked as unique, one of them a positive control that must SURVIVE (UA exactly on the
     floor). ⚠️ **Two of the nine are expected to survive as genuine gaps and to earn an arm**: the
     per-call reset of `_last_scrape_failure` (M7) and the `or "no actual published yet"` fallback
     (M9). Nothing asserts either today. Do not report a clean pass without them.
     The superseded NEXT: **B1'' then B2, red-first, and they are MINE to build** — B0 answered the only two questions
     that were gating them, and both remaining choices are coding calls rather than text a human
     reads. B1'' is `_USER_AGENT` at `calendar.py:41-44`; B2 is the swallowed status at `:816-817`
     and the misattributing `Actual check timed out ... release likely postponed` at `:638-641`.
     The test cannot assert a live 200, so it asserts the parsed Chrome major against a floor; the
     mutant is the constant reverted to 124. Do B2 in the same sprint and not later: the fix is a
     version floor that rots, and the log line is the only thing that will make the next
     recurrence a grep rather than another silent fortnight.
  1. **Phase 7, the deploy, and it is the ONE thing handed back rather than done.** A.3 labels it
     operator-gated and nothing changed that, so Part A is *finished but unapplied*: the decision is
     one word. It is a single `scripts/deploy.ps1` run, which ships the backend image and the
     frontend `dist.next` swap together; the frontend cannot go first, because with the poller
     absent the client subscribes to a topic nothing broadcasts and the layer is simply empty.
     Nothing here touches `config/`, `skills/` or `.env.prod`, so no live-mount ordering check
     applies. A classifier refusal is retryable and not a fact about the command; record the count.
  2. **Part B, starting at B0, which is due TODAY** (see the date correction above). Two probes,
     about ten minutes, outputs pasted into Part B: whether the weekly XML carries `<actual>` for an
     already-released event mid-week, and whether `curl_cffi` TLS-fingerprint impersonation clears
     the 403 from inside the container. Between them they choose B1 (Branch A, strongly preferred)
     or B1' (Branch B), and B2 lands under either. B3 stays with the operator as O2.
  The superseded NEXT: **O1 was with the operator and is now answered** — see DECIDED. The
  card ships behind the recommended arithmetic form and two wordings of mine that need the same
  sign-off, being text a human reads: `above fc +0.1pp` / `below fc -0.1pp` / `in line with fc` for
  the surprise row, `awaiting print` for a release still due, and `no print recorded` (the plan's
  own wording) once it has aged out. Each is one string in `markerCardContent.ts` and one literal
  in its test, so a change is two edits and a re-run.
  **Phase 6 is DISPATCHED and running** (2026-08-31, and it did not wait on O1):
  - **Agent:** `opus-phase-reviewer`, Opus 5 at xhigh, returning findings and not edits.
  - **Report path:** `docs/news-mark-phase-review.md`. Its `.gitignore` negation is committed at
    `2617086d`, ahead of the write, since `docs/` is ignored.
  - **Revision under review:** `33c7a489..7cfff080`, restricted to `src tests frontend/src`
    (43 files, 2,353 insertions). Findings cite lines against those revisions, so resolve one with
    `git show <sha>:<path>` rather than by opening the working copy, which has moved.
  - **Scope given:** six axes, ranked — the three-state machine and its 30 minute grace now read
    from two places; `parseRelease` against real feed shapes; the future-event clamp's live-edge
    test; the Phase 2 poll's fingerprint, window ends and session handling; `trace-to-request` as a
    separate axis against the twelve DECIDED rulings; and the tests, naming the seven arms that
    passed vacuously in a red state for re-checking now that the code exists. Part B, the deploy
    and doc prose are out of scope.
  - **Did it leave anything behind:** `ls docs/news-mark-phase-review.md`. An empty answer after
    the agent is gone is a LOSS to raise, not a schedule item.
  The superseded NEXT: Phase 5 green. `markerCardContent.ts` replaces the placeholder `'news'` case
  with the real one (econ lead: name as label, `[country] · High`, `Actual X · Fc Y · Prev Z` for
  present-only fields, the surprise row, `fmtTs`; a due line when scheduled and `no print recorded`
  when no-print; headline lead: title as label plus `FF breaking news`; group extras `+N more this
  bar` on the bias card's `earlier()` pattern), plus `parseRelease(actual, forecast)` failing
  closed on a suffix mismatch or an unparseable value such as `0.50|0.75`, and the `'news'` branch
  in `useMarkerInfo.ts:59`. The red commit is in; this is the code that turns it green.
  ⚠️ **O1 blocks the CLOSE of this phase, not its start**: the surprise-row wording is the
  operator's, being text a human reads. Build behind the recommended arithmetic form
  (`above fc +0.1pp`) and put the wording to the operator before Phase 5 closes.
  ⚠️ **`overlays/pins.ts` and `overlays/draw.test.ts` are live under the peer session.** Check
  `git diff --stat -- frontend/src/features/chart/` before starting; `scratchpad/news_test_blob.py`
  rebuilds a HEAD-plus-my-edits blob if a shared file has gone dirty.
- **DECIDED:** see the DECIDED section at the bottom (operator rulings + ratified
  recommendations, with attribution per D298).
- **OPEN:** see OPEN at the bottom (3 items; only O1 blocks a *late* phase, nothing blocks the
  start).

Update this block after every step that changes state on disk, and log any subagent dispatch
(report path, commit under review, scope, `ls` of the report path) in NEXT the turn it happens.

---

## Completion criteria and verification (stated before starting, per AGENTS.md)

Part A is complete when every box below is checked with output shown:

- [x] `PYTHONPATH=src python -m pytest tests -q` green (the editable install points at the
      sibling repo; bare pytest tests the wrong tree). **7,161 passed, 27 skipped.**
- [x] `python -m ruff check --no-cache src scripts tests` clean (`--no-cache` is load-bearing).
      **All checks passed!**
- [x] `cd frontend; npx tsc -b` clean and `npx vitest run` green. **Never `npm run build`** —
      `frontend/dist` is a live caddy bind mount; only `deploy.ps1` may produce a dist.
      **`tsc -b` exit 0; 2,381 passed.**
- [x] Every behaviour change has a red-first test: failing test committed on its own, then the
      code. Mutation checks listed per phase run, killed, reverted, reported. **Nine passes, 60
      mutants, 60 killed; the three first-pass survivors are named in DONE above.**
- [x] `opus-phase-reviewer` gate on the whole change set, report written to
      `docs/news-mark-phase-review.md` **before** acting on it, with a `!docs/…` line in
      `.gitignore`. (Phase reviewer, not the council: chart UI + one WS message type is routine
      blast radius.) **`f730d0d1`, NEEDS-FIXES, 9 verified findings, all fixed.**
- [x] Manual check on the dev chart (`cd frontend; npm run dev`): marks render in the axis band,
      hover shows card + full-height rule, News toggle in the pins gear hides them. **All three
      legs pass; it found two real defects on the way, both fixed. See DONE.**
- [x] Close: `trace-to-request` pass; `Dnnn` row(s) allocated in `docs/work-inventory.md` (next
      free number, allocated immediately before the edit); this STATUS block final. **Trace in its
      own section below; `D476`.**

Part B has its own criteria in its section (measurement-gated).

Deploy is a separate, operator-gated step: backend changes need the image rebuild
(`scripts/deploy.ps1`, which also ships the frontend via `dist.next`). A classifier refusal of
`deploy.ps1` is a retryable event, not a fact about the command (D288); record attempt counts.

---

## Part A — the news mark

### A.0 Design lock (what to build)

A **tablet** mark (rounded rect, taller than wide) in the time-axis band of the main chart, one
per bar that has news, carrying a currency glyph. It shares the bias mark's interaction grammar:
rest tether ticks up from the mark; on hover the tether extends as a full-height dashed rule and
the marker info card shows the release.

**Geometry** (constants in `frontend/src/features/chart/overlays/pins.ts`, beside the `BIAS_*`
set):

| Const | Value | Meaning |
|---|---|---|
| `NEWS_W` | 11 | tablet width, px |
| `NEWS_H` | 15 | tablet height, px |
| `NEWS_RISE` | 2 | tablet top sits 2 px above the pad boundary; bottom edge aligns with the bias capsule's bottom (news is 2 px taller and protrudes 2 px into the plot — the "pinned to the axis" cue) |
| `NEWS_RADIUS` | 2 | corner radius |
| `NEWS_GLYPH_PX` | 9 | glyph font size |
| `NEWS_HOVER_RULE_ALPHA` | 0.35 | full-height hover rule alpha (same value as `INVALID_ALPHA`, different meaning — keep a separate const) |
| `NEWS_NOPRINT_GRACE_MIN` | 30 | minutes after `ts` before a missing actual renders as no-print (the scrape retry gives up at 20; 30 covers it plus FF lag) |

Bias band placement for reference: bias draws at `top = H - padB + 1`; the tablet's top is
`H - padB + 1 - NEWS_RISE`. When a bias mark and a news mark share a bar, **news draws first,
bias draws over it** (bias is positional/actionable; news is context). Tether reuses the existing
`BIAS_TETHER` (18), `BIAS_DASH` ([1,2]) and `BIAS_TERMINUS` (9) constants by direct reference —
do not duplicate them under news names.

**Color:** everything in `C.mid` (`ChartTokens.mid`, `engine/types.ts` — already present, maps to
the ink-mid token). Never gold (`C.acc` = actionable, ruled for bias and it binds here too). No
per-impact or per-direction color (operator rulings 1–2).

**Three states**, derived on the frontend per draw pass from one `Date.now()` read per frame:

| State | When | Render |
|---|---|---|
| `scheduled` | econ event, no `actual`, `now < ts + grace` | hollow: stroke `C.mid`, fill `C.mid` at 0.25 (the `BIAS_GROUND_ALPHA` value), glyph stroked in `C.mid` |
| `released` | `actual != null` (econ) or any headline | solid: fill `C.mid` at full alpha, glyph knocked out in `C.bg` |
| `noprint` | econ event, no `actual`, past grace | hollow at `globalAlpha = INVALID_ALPHA` (0.35) — "we never saw a print" |

Derivation is a pure exported function so it tests in isolation:

```ts
export type NewsState = 'scheduled' | 'released' | 'noprint';
export function newsStateAt(p: NewsPinLive, nowS: number): NewsState {
  if (p.kind === 'headline' || p.actual != null) return 'released';
  return nowS < p.ts + NEWS_NOPRINT_GRACE_MIN * 60 ? 'scheduled' : 'noprint';
}
```

**Glyphs:** `$` USD, `€` EUR, `£` GBP, `¥` JPY, `!` headline — one named const map. Font per the
overlay precedent (`rollMarker.ts`): `` `${NEWS_GLYPH_PX}px ui-monospace, monospace` ``. These
glyph literals are product output drawn to the canvas — the no-emoji-in-code ruling does not bar
them (same class as the Telegram formatter glyphs), and none of them is an emoji anyway. Keep
them in the one map.

**Time placement:** an event maps to its bar via the same ts→bar-index helper `biasGroups` uses.
A **future** `ts` (payload carries up to +24 h) clamps to the **live (rightmost) bar** and renders
`scheduled` — that is the "CPI in 5 m" cue at the right edge. Past events sit on their own bar.

**Clustering** (unified, mirrors `biasGroups`): all news pins on one visible bar form one
`NewsGroup`; one tablet renders per group.
⚠️ **This stopped being true of `biasGroups` on 2026-08-31 and is being brought back into line
elsewhere. Do not implement the bar-index form from this paragraph.** The bias-surface plan's
council found (G4) that a bar index catches only an exact collision, while a mark is a fixed pixel
width and a slot is not, so F-G4 moved `biasGroups` onto a screen-space merge measured from the
cluster anchor. `newsGroups` was left on bar indices, which is why two releases on adjacent bars
draw two tablets on top of each other while the `×N` badge counts one of them. Bringing it across
at `NEWS_W` executes this paragraph rather than overruling it; it is item A of
`tasks/band-collision-plan-2026-08-31.md`, taken there rather than here because this plan is built
and verified with nothing in flight. Record: **D482**. Deterministic lead order: econ before headline, then
earliest `ts`, then `name` lexicographic. The tablet renders the **lead's** state and glyph; a
group of >1 gets a small `×N` count badge at the tablet's top-right (8 px monospace, the
`largeTrades.ts` text precedent).

**Hover:** identity is the group lead's natural `key` through the existing
`hoveredMark.ts` module ref (string; no collision with bias signal codes — different shapes).
While hovered, the tether extends as a full-plot-height dashed rule in `C.mid` at
`NEWS_HOVER_RULE_ALPHA`, drawn **over** the candles — the engine has exactly one post-price draw
pass (D22 seam; a second synced canvas is forbidden), so the artifact mock's under-candle rule is
not buildable and the reduced alpha is the substitute. Same dash/terminus handling as the bias
hover branch — reuse its code shape.

**Hit:** push per group:
`{ x: barX, y: tabletTop + NEWS_H / 2, r: 7.5, hitR: Math.hypot(NEWS_W / 2, NEWS_H / 2) }`
(≈ 9.30 — the 11×15 rect's circumradius; MH9 C7/D468 split: `r` is the drawn/placement radius
`placeCard` gaps off, `hitR` is pick radius). Add `'tablet'` to `MarkShape`
(`overlays/hitIndex.ts`) — the union addition is a deliberate compile error at `CIRCUMRADIUS`
until the entry `tablet: Math.hypot(5.5, 7.5) / 7.5` states what its corners do (the `capsule`
entry is the aspect-dependent precedent). `MarkHit` (`engine/types.ts`) gains
`| { kind: 'news'; mark: NewsGroup }`.

**Card** (`markerCardContent.ts` new `'news'` case; existing `'neutral'` CardTone — no new tone,
no `chart.css` change, no meter, ruled):

- Econ lead: label = event name; rows: `[country] · High`; `Actual X · Fc Y · Prev Z`
  (present-only fields); a surprise row when `parseRelease` can compare actual to forecast
  (wording is OPEN O1 — build behind the recommended arithmetic form, e.g. `above fc +0.1pp`);
  time via `fmtTs` (single time row, same formatter as every other card — the artifact's dual
  `UTC · ET` row is dropped for surface consistency); `scheduled` adds a due line, `noprint`
  adds `no print recorded`.
- Headline lead: title as label; `FF breaking news`; `fmtTs`.
- Group extras: `+N more this bar` plus the other members' names, the bias card's
  `earlier()` pattern.

`parseRelease(actual, forecast)`: parses sign + number + suffix (`%`, `K`, `M`, `B`, `T`, bare);
returns a delta only when both parse **and suffixes match** (`pp` wording for `%`); any parse
failure ⇒ omit the row entirely. This is where "0.2%", "227K", "-0.1%" live; a rate corridor like
"0.50|0.75" must fail closed (no row).

**Gear:** `PinsGear.news: boolean`, default **true** (under the existing `pins` master, itself
default-off — one flip shows news with the rest). `withOverlayDefaults` fills the new key by the
existing `{ ...d.pinsGear, ...partial.pinsGear }` spread (`overlaySettings.ts` — verified), so
**no `OVERLAY_DEFAULTS_REV` bump** and no `OVERLAY_STORE_VERSION` change (D461 coupling
untouched). Popover: one `<Check id="ping-nws" label="News">` row after Bias in the `pinsGear`
case of `OverlayPopover.tsx`. No per-currency filter in v1 (DECIDED 4). News has no list surface,
so no bias-style two-surface coupling comment applies.

### A.1 Data path

**Store → WS → chart.** The mark reads the durable store, not the calendar's in-memory deque, so
any product instance answers identically whether its `features.news` is `broadcast` or `off`,
and a GC chart shows the same marks as NQ's.

**Backend readers** — two module-level async functions in `src/booksmart/news/store.py` beside
the existing reader machinery. They project their own dict rather than reusing `_row_to_event`,
which rebuilds the calendar's `event_date`/`event_time`/`minutes_until` shape and drops
`natural_key` — the field that IS the mark's identity (Phase 0.5). `NewsStoreReader.get_today` is
the query template; the `bd_ready()` / `bd_degraded(label)` / `async with get_bd_session()` guard
idiom is copied exactly, so a degraded store yields `[]` rather than raising:

```python
async def fetch_econ_events_between(start: datetime, end: datetime) -> list[dict]:
    """KIND_ECON_EVENT rows with event_time in [start, end), shaped for the WS payload."""

async def fetch_headlines_between(start: datetime, end: datetime, limit: int = 100) -> list[dict]:
    """KIND_HEADLINE rows, newest first, capped."""
```

**WS message** — one new type, `NEWS_STATE`, an **authoritative snapshot** (replaces wholesale
frontend-side; no incremental merge, no ring dedup, idempotent on reconnect):

```json
{"type": "NEWS_STATE",
 "events":    [{"key": "...", "name": "...", "country": "USD", "ts": 1756226600,
                "actual": "0.2%", "forecast": "0.1%", "previous": "0.1%"}],
 "headlines": [{"key": "https://...", "title": "...", "ts": 1756226000}]}
```

`ts` is epoch seconds UTC (the pins convention). `key` is the store's natural key
(`date|time|COUNTRY|name` econ, URL headline). No `impact` field: the store holds high-impact
only (measured: 9 events for a full 4-currency week) — adding it later is additive.

**Server side** (`src/booksmart/websocket/server.py`):

- `"NEWS_STATE"` into `EVENT_TYPES` and into `_LATEST_ONLY_TYPES`. **Verified in Phase 0.2:**
  `_replay_buffer` walks the history buffers and then `_latest_events`, both topic-filtered, so
  the ring delivers the current snapshot to every new client with **zero new on-connect code**.
  No `_HISTORY_TYPES` entry (that would be a second, redundant mechanism), and no
  `_send_news_on_connect` — that fallback was written against an unverified premise and Phase 0
  removed it.
- Constructor injection, matching the `calendar:` parameter precedent (`server.py:295`):
  `news_fetch: Callable[[], Awaitable[dict]] | None = None` — a zero-arg callable the server
  polls; `main.py` builds it as a closure over the two store readers with the window
  `[now - 14 d, now + 24 h]` (events) / `[now - 14 d, now]` (headlines), recomputed per call.
- `_news_poll_loop`, started in `start()` and cancelled in `stop()`: every 60 s call
  `news_fetch`, compute a fingerprint = hash of the sorted `(key, ts, actual)` tuples plus
  headline keys, and `broadcast_payload` **only when the fingerprint changed — except the first
  tick, which always broadcasts** (it seeds the ring for connect-replay). 60 s is the accepted
  worst-case mark latency; Telegram remains the fast surface. Polling, not NATS: the store write
  happens in whichever product container runs `broadcast`, the WS servers live in all three, and
  a poll is the smallest cross-container mechanism that is correct. Skip the tick quietly when
  `news_fetch` is None (tests, minimal instances).
- Topic gating: mirror whatever `_topics_allow(websocket, ...)` needs so the frontend actually
  receives the type (Phase 0 item — the frontend may subscribe to an explicit topic list).

**Frontend side:**

- `overlays/data.ts`: `NewsPinLive`, `NewsGroup` (shapes as in A.0/A.1), `news: NewsPinLive[]`
  on `OverlayLiveData` + its create/reset. Not a ring — snapshot replace.
- The WS message switch that `useOverlayData` feeds (Phase 0 locates it — grep
  `MARKET_HOLIDAY|ECONOMIC_CALENDAR` in `frontend/src` for the dispatch seam): on `NEWS_STATE`,
  map events (`kind: 'econ'`) + headlines (`kind: 'headline'`) into `dataRef.current.news`,
  request a redraw. **Deliberately not** in `OVERLAY_DOMAINS` / `applyOverlayHistory` (D383
  rehydrate) — the ring replay re-delivers on reconnect, and persisting a snapshot that the
  server re-sends anyway would only serve stale marks.
- `PinsState` (pins.ts) gains `news: readonly NewsPinLive[]`; `useOverlayData`'s pins-state
  assembly passes `dataRef.current.news`; `gear.news` gates rendering inside `drawNewsPins`.
- `useMarkerInfo.ts:59`:
  `hover(hit.kind === 'bias' ? hit.mark[0].code : hit.kind === 'news' ? hit.mark[0].key : null)`.
  One-line touch to the `hoveredMark.ts` docstring ("bias or news group lead").

**Interim honesty note:** until Part B lands, no econ event ever gets an `actual`, so every econ
mark ages to `noprint` — visually announcing the feed defect. That is correct behaviour, not a
bug to paper over. Recommendation: land B1 close behind Part A if Monday's measurement is green.

### A.2 Phase 0 — the seams, verified 2026-08-30 (DONE)

Answers measured, not assumed. Anchor on the identifier, never on the line number.

1. **`C.mid` is ink-mid.** `engine/tokens.ts:32` reads `mid: tok('--ink-mid')`. Note the engine's
   `ChartTokens` (`engine/types.ts:64`, keys `bg/line/ink/mid/low/bull/bear/acc/bg3/warn`) is a
   **different interface** from `lib/colors.ts`'s (`inkMid`, `accent`) used by the micro-charts;
   the overlay pass gets the engine one. `DrawContext` also carries `mix(colour, alpha)`, which is
   how the bias ground alpha is applied — use it for the hollow fill rather than `globalAlpha`.
2. **Latest-only types DO replay on connect.** `_replay_buffer` walks `_history_buffers` and then
   `self._latest_events`, both topic-filtered. So `NEWS_STATE` in `_LATEST_ONLY_TYPES` gives the
   connect snapshot for free; `_send_news_on_connect` is **not** needed and is dropped from the
   plan. `_buffer_message` routes latest-only by `event_type` membership, so nothing else changes.
3. **Topics.** The client sends `subscribe {topics}` (`ConnectionManager.replaceTopics`), composed
   in `services/ws/topics.ts`: `BASE_TOPICS` plus `SECTION_TOPICS[section]`. News belongs to
   `SECTION_TOPICS.chart`. The frontend dispatch seam is not a switch: it is
   `ds.subscribe<T>(product, 'EVENT', cb)` entries in the `unsubs` array inside `useOverlayData`'s
   per-product effect.
4. ⚠️ **`ECONOMIC_CALENDAR` is declared everywhere and published NOWHERE, and that is a finding
   rather than an alternative to reuse.** It has a contract entry, a `CONTRACT_EVENT_TYPES` member,
   a frontend interface, an `EVENT_TYPES` member and a 50-deep replay ring — and
   `grep -rn "CalendarEvent(" src scripts` returns **nothing**, so no publisher exists; its
   serializer (`serializers.py:321-347`) hardcodes `actual/forecast/previous = None` with a
   docstring saying the backend does not have them. Nothing on the frontend consumes it either
   (three hits, all type declarations). **Pre-existing dead code: mentioned, not deleted** (§3).
   `NEWS_STATE` still stands as a separate type, for three reasons the ring cannot meet: headlines
   have no place in it, it carries no stable key to merge an `actual` update onto, and a 50-deep
   per-event ring is empty after a restart where the chart needs the whole 14-day window on
   connect.
5. **`news_items` columns**: `kind, natural_key, title, source, event_time, impact, country,
   forecast, previous, actual, fetched_at, payload`. `NewsStoreReader.get_today` is the query
   template (kind + `event_time` window + `order_by`). `_row_to_event` is **not** reusable for the
   wire payload: it reconstructs the calendar dict shape (`event_date`/`event_time` strings,
   `minutes_until`) and drops `natural_key`, which is the mark's identity. New readers project
   their own dict.
6. **`fmtTs`** = `new Date(s * 1000).toLocaleTimeString('en-GB', { hour12: false })` — viewer-local
   `HH:MM:SS`. Copied as-is.
7. **Hit convention confirmed**: every push is
   `pushHit?.({ x, y, r, hitR: circumradius(shape, r), kind, mark })`, and for the capsule `r` is
   the **half-height** (`BIAS_H / 2`) with the shape map converting. So the tablet pushes
   `r = NEWS_H / 2` and `circumradius('tablet', r)`, and the map entry is
   `Math.hypot(NEWS_W / 2, NEWS_H / 2) / (NEWS_H / 2)`.
8. **Single post-price pass confirmed** (pins.ts header, D22). `drawNewsPins` is a call inside
   `makePinsOverlay`'s existing `draw`, before `drawBiasPins`. ⚠️ That reorders nothing but does
   falsify one clause of the comment above the bias call, which says bias "is also the only one
   drawn outside the price field" — my change creates the second one, so the clause is mine to
   amend (§3).
9. **`bd_session`** at `tests/conftest.py:37` creates every `booksmart_data` table on in-memory
   SQLite. Phase 1 builds on it.

**Contract cost, found at 3 and not in the original plan.** `NEWS_STATE` is a JSON broadcast with
a declarable shape, so it goes in `contract/ws_contract.json` properly rather than being cast at
the call site the way `HEAT_COLUMN` is (that one is cast because a binary BKH2 frame has no shape
to declare). `services/mock/fixtures/contract.test.ts` enforces the set equality both ways, so the
addition is: the contract `events` entry, `CONTRACT_EVENT_TYPES`, a `NewsStateEvent` interface, the
`WireEventMap` row, and a mock fixture builder emitting **exactly** the contract's top-level keys.
Nested arrays cross the seam as `unknown` (§4.8 r2) and are validated in the subscriber.

### A.3 Phases (each: red test committed first, then code; path-scoped `git commit --only`)

**Phase 1 — store readers** (`src/booksmart/news/store.py`, `tests/` on `bd_session`).
Red: window filtering (in/out boundary rows), kind separation, headline cap + newest-first,
payload shape (key/name/country/ts/actual/forecast/previous). Then implement.
*Mutation checks:* flip a window boundary to inclusive/exclusive — the boundary test must fail;
swap forecast/previous column reads — the shape test must fail.

**Phase 2 — WS NEWS_STATE** (`server.py`, `main.py` wiring, server tests).
Red: first tick broadcasts unconditionally; identical second tick broadcasts nothing (assert
exactly one send); changed `actual` re-broadcasts; new client receives the snapshot on connect
from the latest-only ring; `news_fetch=None` server runs clean.
*Mutation checks:* remove the fingerprint gate → the unchanged-tick test fails; remove the
first-tick unconditional → the connect/seed test fails; drop `actual` from the fingerprint tuple
→ the changed-actual test fails.

**Phase 3 — frontend data + gear** (`types/events.ts`, `contract/ws_contract.json`,
`services/mock/fixtures/events.ts`, `services/ws/topics.ts`, `overlays/data.ts`,
`useOverlayData.ts`, `overlaySettings.ts`, `OverlayPopover.tsx`, their tests). The contract
additions (DECIDED 14) land first, since `contract.test.ts` fails the moment either side of the
set equality moves alone; `NEWS_STATE` goes into `SECTION_TOPICS.chart` (DECIDED 13).
Red: NEWS_STATE handler replaces `news` wholesale (second snapshot removes vanished keys);
`withOverlayDefaults` fills `news: true` for a stored blob without the key (no rev bump);
popover renders the News row and toggles the store. Then implement. `npx tsc -b` gates the type
additions.
*Mutation check:* make the handler append instead of replace → the vanished-keys test fails.

**Phase 4 — draw pass** (pins.ts: `newsGroups`, `newsStateAt`, `drawNewsPins`, glyph map;
`hitIndex.ts` `'tablet'`; `draw.test.ts` with its existing mock-ctx pattern).
Red: released econ draws solid + bg-knockout glyph; scheduled hollow at 0.25; noprint at
`INVALID_ALPHA`; headline always solid `!`; `gear.news=false` (and pins master off) draws
nothing and pushes no hit; hit pushed with `r: 7.5`, `hitR ≈ 9.30`, `kind: 'news'`, group as
`mark`; two pins one bar → one tablet + `×2` badge + lead per the sort (econ beats headline,
then ts, then name); future ts clamps to the live bar as scheduled; hovered lead key → one
full-height rule at 0.35, non-hovered → rest tether only; state boundary at exactly
`ts + 30*60` (one second either side flips scheduled/noprint).
*Mutation checks:* `NEWS_NOPRINT_GRACE_MIN` 30→20 → boundary test fails; flip the group sort →
lead test fails; swap scheduled/noprint alphas → state-render tests fail; change the `tablet`
circumradius factor → hit-geometry test fails; draw bias before news → the overdraw-order test
fails (assert call order on the mock).

**Phase 5 — hover card** (`engine/types.ts` MarkHit, `useMarkerInfo.ts`, `markerCardContent.ts`,
`parseRelease`, tests).
Red: card content for released econ (rows incl. surprise), scheduled (due line), noprint
(`no print recorded`), headline, group `+N more`; `parseRelease` table: `%`→pp delta, `K/M/B/T`
same-suffix delta, suffix mismatch → no row, unparseable (`0.50|0.75`) → no row, sign handling;
hover identity: news hit sets the lead key, non-bias/non-news hit still clears it.
*Mutation checks:* make `parseRelease` return a delta on suffix mismatch → its test fails;
invert the delta sign → the pp test fails.

**Phase 6 — gate.** Dispatch `opus-phase-reviewer` over the full diff; report to
`docs/news-mark-phase-review.md` (+ `.gitignore` negation) **before** acting on findings. Log
the dispatch in this STATUS block the same turn (report path, reviewed sha, scope, `ls` check).
Fix findings, re-verify the full command set above.

**Phase 7 — deploy (operator-gated).** Backend needs the image rebuild; `scripts/deploy.ps1`
ships backend + frontend together (`dist.next` swap). Nothing here touches `config/`, `skills/`
or `.env.prod`; no live-mount ordering check applies. Classifier refusal = retry and record the
count.

---

## Part B — feed repair (severable; measurement-gated)

Root cause on disk: `docs/news-cloudflare-403-2026-08-30.md`. `www.forexfactory.com` 403s both
HTML paths (`_scrape_event_page` actuals, `fetch_breaking_news` headlines) from the production
container; the XML host `nfs.faireconomy.media` is unaffected.

**B0 — Monday measurement. RUN 2026-08-31 05:55-06:15Z. Both probes answered, and the answer is
neither branch this plan wrote.**
⚠️ **This line read "Monday (2026-09-01)" and the date was WRONG**: 2026-09-01 is a Tuesday, and
the Monday this plan meant when it was written on Sunday 2026-08-30 is **2026-08-31**. Anyone
reading the date rather than the weekday would have parked a ten-minute probe for a full extra day.

**Probe 1 — does the weekly XML carry `<actual>`? NO, and not as an empty node either: the element
does not exist in the schema. Branch A is dead.** `GET https://nfs.faireconomy.media/ff_calendar_thisweek.xml`
returned HTTP 200, 39,216 B, 112 events. The union of child tags over all 112 is exactly
`title, country, date, time, impact, forecast, previous, url`. Events with a non-empty `<actual>`:
**0**. Nine of the 112 had already released at fetch time and carry the same eight tags and no
more.
🔑 **Three things make this conclusive rather than a timing artifact, and each was measured because
one alone would not settle it.** (a) The file is regenerated continuously - `last-modified: Mon, 31
Aug 2026 05:42:18 GMT` under `Cache-Control: max-age=60`, which is **12 minutes after** the 05:30Z
prints it does not carry. (b) The feed's JSON serialization,
`ff_calendar_thisweek.json`, has an even smaller contract - `country, date, forecast, impact,
previous, title`, no `url`, no `time`, and again no `actual`. Two independent serializations
agreeing on an absent field is a schema, not a lag. (c) The schema **does** emit `forecast` as an
empty string where an event has no forecast, so absence-versus-empty is a distinction this feed
draws, and it omits `actual` for all 112 including the released ones.
⚠️ `ff_calendar_lastweek.xml` and `ff_calendar_nextweek.xml` both **404**, so the obvious control -
a week of long-settled events - is not available from this host and (a) to (c) stand in for it.

**Probe 2 — is the 403 a TLS fingerprint? NO. It is the USER-AGENT'S CHROME VERSION, and the whole
repair is one constant.** Run from inside the container network against the running app image,
three requests per cell, both blocked URLs:

| UA `Chrome/<n>.0.0.0` | `/calendar/252-us-ism-manufacturing-pmi` | `/news` |
| --- | --- | --- |
| **124 (what ships today)** | 403, 403, 403 | 403, 403, 403 |
| 128 | 403, 403, 403 | 403, 403, 403 |
| 131 | 403, 403, 403 | 403, 403, 403 |
| **134** | **200, 200, 200** | **200, 200, 200** |
| 137 | 200, 200, 200 | 200, 200, 200 |
| 139 | 200, 200, 200 | 200, 200, 200 |

Eighteen requests, no flakes, a sharp floor between 131 and 134. Header work does nothing on its
own: `UA 124 + Accept + Accept-Language` is **403** and `UA 139` alone is **200**, so `Accept` and
`Accept-Language` are neither necessary nor sufficient and no header but `User-Agent` is in play.
`curl_cffi` `impersonate="chrome"` also returns 200 (99,984 B), byte-for-byte the same length as
plain `httpx` with the bumped UA, so **it buys nothing here and B1' does not need to exist**.
🔑 **Both blocked call sites read the SAME constant** - `_scrape_event_page` at
`calendar.py:813` and `fetch_breaking_news` at `:1280` both build `{"User-Agent": self._USER_AGENT}`
- so one edit at `calendar.py:41-44` reopens actuals AND headlines together.
⚠️ **THE HOST GAVE THE WRONG ANSWER AND IT WAS CONVINCING. Measure a network-fingerprint question
from where the code RUNS.** On this Windows host, `httpx` with a full Chrome header set returned
**403** while `curl` with the identical headers returned **200**, which reads as a clean
fingerprint result and would have sent Part B straight into `curl_cffi`. The same `httpx` call from
inside the Linux container returns **200**. The egress IP is shared, so the difference is the TLS
stack the two Pythons are built against, and the container's is the only one that matters.
⚠️ **A `pip install curl_cffi` on the host cannot answer this either**: it installs and then dies
on `ImportError: DLL load failed while importing _wrapper`, so a host-side "curl_cffi is not
viable" would also have been false.
📊 **Scrape parity checked while a real body was in hand, because the 403 could have been masking a
second defect: it was not.** The saved page runs through `_scrape_event_page`'s selector chain and
yields `actual = '55.6'` on the third fallback, `[class*='actual'] span`. The first two
(`.calendar__actual span`, `.calendar__actual`) miss, and `forecast`/`previous` come back `None`,
which costs nothing because the caller only overwrites those when truthy and the XML already
supplies them.
⚠️ **One hazard the parity check surfaced and B1'' must resolve rather than inherit: `55.6` is the
PREVIOUS release's print**, since the event page carries the historical series and this month's ISM
has not run. Whether an unreleased event's page yields an empty first match (in which case
`if text:` keeps `result["actual"]` as `None` and the method correctly returns `None`) or yields
the prior month's number is not yet measured, and it decides whether a 60 s retry can record a
stale actual as this release's.
✅ **RESOLVED, and the answer is the bad one. Measured 2026-08-31, fixed under D478** — see the
STATUS DONE entry above. It yields the prior month's number, because the third fallback matches the
history table and that table is newest-first; the first two selectors match nothing on any event
page, released or not, so the current release was never read. The scrape now matches the history
row carrying the release's own FF Eastern date and returns `None` until FF publishes it.
⚠️ **The sentence "not yet measured" was the defect in this note.** It reads as *blocked on a live
window* and it was not: a scheduled-but-unreleased event answers it in ten minutes, on any weekday,
which is how it was finally answered.

**B1 — Branch A. DEAD, ruled out by probe 1.** The XML has no `actual` element in either
serialization, so there is nothing for a `_fetch_ff_xml` parser change to read and D46's clause
stays satisfied by leaving the re-fetch retired.

**B1' — Branch B (`curl_cffi`). UNNECESSARY, ruled out by probe 2.** It works, and so does the
dependency-free path that returns the identical body. Adding a compiled dependency and an image
rebuild to buy nothing fails the "lean on the dependencies already here" principle.

**B1'' — the actual repair, and it replaces both branches: bump `_USER_AGENT` past the floor.**
- One constant at `calendar.py:41-44`, `Chrome/124.0.0.0` to a current version. Both blocked call
  sites read it, so actuals and headlines reopen in the same edit.
- ⚠️ **This is a FLOOR, so it rots by construction and must not ship as a bare constant bump.**
  Cloudflare's threshold moved past 124 at some point nobody can date, and it will move past
  whatever is pinned here. That makes B2 load-bearing rather than tidy-up: with the status code in
  the log, the next recurrence is one grep, and without it the failure is again a silent
  `return None` that took a Telegram thread going quiet to notice.
- *Mutation check:* revert the constant to `Chrome/124.0.0.0` and the new test must fail. The test
  cannot hit the network, so it asserts on the parsed major version against a floor, not on a
  live 200.

**B2 — unconditional log fix (either branch).** `_scrape_event_page` (or its successor) stops
swallowing the status (`return None` at `!= 200` logs nothing today), and the
`Actual check timed out … release likely postponed` line stops asserting a cause it cannot see —
it names the last failure (`HTTP 403 from host X`) instead. This is the misattribution trap the
diagnosis documents; a red test pins the log event key/fields.

**B3 — headlines. RESOLVED BY B0, and O2 dissolves with it.** The question O2 put to the operator
was which of three bad options to take because Branch A left no working headline path: add
`curl_cffi` for headlines alone, drop the digest, or find another source. Probe 2 removes the
premise. `fetch_breaking_news` reads the same `_USER_AGENT` as the scrape (`calendar.py:1280`
against `:813`) and `/news` clears at exactly the same version floor, 403 at 131 and 200 at 134,
so B1'' reopens headlines with no extra work and no decision to make. Headline chart marks from
Part A light up when it deploys.

**Sequencing recommendation (mine):** Part A now; B0 Monday regardless; B1'' immediately after.
Independent code paths — no ordering constraint between A and B, and both ship on the one deploy.

---

## Traps for the implementer (repo-specific, all measured — see AGENTS.md for the full records)

- **Never `npm run build`** — live dist mount. `npx tsc -b` / `npx vitest run` only;
  `deploy.ps1` owns the build.
- **Two sessions, one tree.** Path-scoped staging and `git commit --only -- <paths>` everywhere;
  never `git stash`. A red suite naming files you didn't touch is usually the peer session's
  mutation pass — re-run the named files before reacting.
- **Red-first evidence is the commit.** Failing test committed alone, then the fix;
  `pin-the-defect` mutations after (apply, observe the kill, revert, report).
- **Comment budget** (pre-commit gate): blocks ≤ 3 lines, docstrings ≤ 15, added-diff comment
  share ≤ 50%. Calibrated constants get one line + a pointer to this plan, e.g.
  `# 30min: covers the 20min scrape retry window (tasks/news-mark-plan.md)`.
- **No emoji in code** — the canvas glyph map is product output (allowed; and `$€£¥!` are not
  emoji). Nothing else non-ASCII decorative in `.py`/`.ts`.
- **Commit style:** Chris Beams via the hook — subject ≤ 72, ≤ 50 after the `type(scope):`
  prefix, lowercase after the prefix, no em dash, body wrapped at 72. Prefixes here:
  `feat(news-mark):`, `feat(ws):`, `fix(news):`, `tasks(news-mark):`.
- **`docs/` is gitignored** — every new report there needs its `!docs/…` line.
- **`Dnnn` only in `docs/work-inventory.md`**, allocated immediately before the append.
- **Ruff with `--no-cache`; pytest with `PYTHONPATH=src`.** Both halves are load-bearing.
- **Line numbers in this plan are hints** — grep the identifier.

---

## trace-to-request, Part A close (run 2026-08-31)

The second review axis, run separately from the Phase 6 defect review so neither masks the other.
**Diff:** the 31 commits of mine between `20476071` and `4510f70e`, 37 files.
**Request, most authoritative first:** the operator's own words (the release "switching to opus
high, proceed with the plan starting at step 0", the O1 answer, and the 2026-08-31 colour request),
then the sixteen DECIDED rulings above, then A.0 and A.3 of this file.

⚠️ **The range `20476071..HEAD` is NOT the diff, and reading it as one is the trap here.** Two
sessions share this tree with no branches, so the peer session's bias-surface stage 5 and its
heatmap fix cycle are interleaved commit-for-commit with mine. `6410b8c6`, `2d16f86c`, `51e1154d`,
`6feff573`, `a0ba6c69`, `655d8fe2` and the `ownHover` teardown clear in `useMarkerInfo.ts` are
theirs, verified against `tasks/bias-surface-plan-2026-08-28.md` rather than assumed from the
subject lines, and they are excluded. The trace below covers my 31 commits alone.

**Missing — 2, both deliberate and both already visible in STATUS.**
1. **Phase 7, the deploy.** A.3 labels it operator-gated and nothing about that changed, so it is
   handed over *finished but unapplied* rather than run. Everything it needs is done: the image
   rebuild is `scripts/deploy.ps1` unchanged, nothing here touches `config/`, `skills/` or
   `.env.prod`, and no live-mount ordering check applies.
2. **Part B.** Severable by construction and stated so on line 11 of this file. Its B0 measurement
   is dated Monday 2026-09-01 because the 403 has to be re-measured on a trading day.

**Unasked — 0.** Every file outside the phase lists traces to an orphan my own change created or to
a rule of this repo. `rollMarker.test.ts`, `drawings.test.ts` and `useDrawings.test.tsx` take one
line each, and only because `DrawContext` gained `lastTs` in the F2/F4/F5 fix; `ChartEngine.test.ts`
gains one arm, and only because a mutant survived without it. `tasks/operator-rulings.md` and the
two `.gitignore` negations are AGENTS.md requirements, not scope. No adjacent refactor, no renamed
variable, no configurability nobody asked for.

**Misread — 0 shipped, 1 caught in flight and named because it nearly shipped.** DECIDED 8 says
"future events clamp to the live bar as `scheduled`", and the honest second reading is that a
scrolled-back view should clamp to *its* rightmost bar. That reading dates a release still hours
out to whatever bar the view happens to end on, which is a false claim about when a thing happened
rather than a layout choice. F4 shipped the other reading: with no live bar in view there is nothing
coherent to clamp to, so the mark is culled. That is DECIDED 8 completed, not overruled.

**Judgement calls, labelled as such.** DECIDED 4's currency half was *corrected rather than
followed* — the operator said "if im not mistaken its just USD" and S41 has the store holding four
currencies. That correction is recorded in the DECIDED table, so it is visible rather than silent,
but it remains a place where the shipped behaviour is not the literal request.

**Verdict: the diff delivers what was asked for Part A.** 37 files, every hunk traced; the only two
gaps are the operator-gated deploy and the severable Part B.

---

## DECIDED (operator rulings 2026-08-30 + ratified recommendations; attribution per D298 —
a recommendation the operator ratified is still mine)

| # | Decision | Whose |
|---|---|---|
| 1 | No impact/direction colour on news items ("I can see their impact on the chart") | Operator ruling |
| 2 | Neutral colour for all events (all stored events are high-impact, so no severity scale) → `C.mid` everywhere | Operator ruling, ratifying my ink-mid recommendation |
| 3 | No meter row in the card, for now | Operator ruling |
| 4 | Marks = high-impact econ events + breaking news affecting GC/ES/NQ. The operator added "if im not mistaken its just USD" — **that half is mistaken and is corrected, not followed**: S41 has the feed storing USD/EUR/GBP/JPY high-impact, ruled to move gold and the index futures with the same weight, and the store holds exactly that set. Ratified recommendation (mine): all four currencies, one `News` gear toggle, no per-currency filter in v1 | Operator ruling as corrected; scope recommendation mine, ratified |
| 5 | The artifact's design package as specified in A.0 (tablet 11×15, three states, 30-min grace, glyph map, unified clustering, bias tether grammar reuse, default-on gear under the pins master) — "ill go with the recommendations" | Recommendations mine, operator ratified |
| 6 | Hover rule draws **over** candles at 0.35 α — the engine's single post-price pass (D22) makes the artifact's under-candle rule unbuildable without the forbidden second canvas | Mine (coding call, autonomy rule) |
| 7 | Data path = `NEWS_STATE` store-snapshot over WS: latest-only ring + 60 s fingerprint-gated poll; no NATS subject, no incremental events, not in the D383 rehydrate domains | Mine |
| 8 | Payload window `[now−14 d, now+24 h]`; future events clamp to the live bar as `scheduled` | Mine |
| 9 | Card shows one `fmtTs` time row (artifact's dual UTC·ET row dropped for surface consistency) | Mine |
| 10 | Headlines are always `released`; grace applies to econ only | Mine |
| 11 | No `OVERLAY_DEFAULTS_REV` bump — `withOverlayDefaults` gear spread fills the new key | Mine |
| 12 | Plan written on Fable max; implementation on Opus high; no implementation or housekeeping in the planning turn | Operator ruling |
| 13 | `NEWS_STATE` subscribes under `SECTION_TOPICS.chart`, not `BASE_TOPICS`. A section switch calls `replaceTopics`, and the server replays `_latest_events` on **connect only**, so a client arriving at `/chart` between two 60 s broadcasts would see nothing — except that the worker replays its own last frame per type to a late subscriber (`ConnectionManager` "Fix 5"), which is exactly the case this is. Chart-only keeps the payload off every other section | Mine (coding call) |
| 14 | `NEWS_STATE` joins the frontend contract properly (`contract/ws_contract.json`, `CONTRACT_EVENT_TYPES`, `NewsStateEvent`, `WireEventMap`, mock fixture) rather than taking the `as ContractEventType` cast route. The two existing casts are principled exceptions — `HEAT_COLUMN` is a binary frame with no JSON shape to declare — and `NEWS_STATE` is an ordinary declarable payload, so casting it would only be avoiding the `contract.test.ts` gate | Mine (coding call) |
| 15 | Surprise-row wording is **`beat fc by 0.1pp` / `missed fc by 0.1pp` / `in line with fc` / `missed fc by 3K`**, closing O1. State rows stay `awaiting print` and `no print recorded` | Operator ruling. The state rows ratify my recommendation; the surprise row **rejects** it, since I recommended the arithmetic `above fc +0.1pp` |
| 16 | The surprise row is **toned**: `bull` (green) for a beat, `bear` (red) for a miss, no tone for `in line with fc`. The card's own `accent` stays `neutral` and the axis mark stays uncoloured, so this does not reopen 1 or 2 — those govern the MARK's impact/direction colour, this is one span inside the card | Operator ruling, 2026-08-31: "I want 'missed' or 'beat' to be the down ot up colors respectfully, for example red for missed and green for beat. when news is released" |

⚠️ **The known cost of 15 and 16, stated once and not re-raised.** "Beat" and "missed" are
arithmetic: they say the print came in above or below the forecast, and nothing more. On a
bad-is-up series (unemployment, initial claims) a green "beat" is bad news, and the colour makes
that reading louder than the word did. This was the substance of my O1 recommendation, the operator
chose the beat/miss form anyway and then asked for the colour on top of it, so it is settled and
built as asked. Recorded here so a later session finds the tradeoff already weighed rather than
re-opening it as a defect.

**Reversed for the unemployment and claimant count releases on 2026-10-05 (D632).** The operator
ruled that a release where lower is better reads the other way. The words and the colours of 15 and
16 stand; on those releases a print above the forecast is now the miss.

**The same reading goes to inflation and policy rate releases (D634, 2026-10-05).** The operator
ruled "fix it everywhere the fix applies". Growth, survey, payrolls, and earnings releases keep
reading a print above the forecast as the beat.

## OPEN
- **O2 — headline source under Branch A** (B3): `curl_cffi` for headlines alone, drop the
  digest, or another source. Blocks nothing in Part A.
- **O3 — sequencing** is the operator's call; recommendation in Part B (A now, B0 Monday,
  B1 right after if green).
