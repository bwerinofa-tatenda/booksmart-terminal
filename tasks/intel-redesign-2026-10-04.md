# Intel redesign, in two parts: signals leave the terminal, then Intel is redesigned

## STATUS

- **STATUS:** part 1, the removal, is PLANNED and waits for the operator. No product code is
  written, and none starts without the operator's go in words (ruling 2026-09-22). Nothing runs: no
  agent, leg, or background job. Part 2, the redesign, is not started and opens with a discussion
  after part 1.
- **LAST UPDATED:** 2026-10-04T20:57:36Z (pasted), session `booksmart-terminal-e3`, when the plan
  was filed. Before that, 20:25:59Z, at the planner's dispatch.
- **DONE:**
  - The session's ownership of priority item 4 is recorded and pushed (`6afb3a93`), and both peer
    sessions were told by message.
  - The size of the removal was measured for the operator's question (section "Seed measurements").
  - The operator's scope ruling and go for planning are in the register. The same commit carries
    this file and logs the planner's dispatch (`c54a948f`).
  - The removal plan, `tasks/terminal-signal-removal-plan-2026-10-04.md`, written by `opus-planner`
    (Opus 5.5 at high) against `c54a948f` and filed in the commit that carries this line. Its
    STATUS is complete and its CONTRACT is unfrozen. It left nothing else in the tree: the only
    other change `git status` showed at 20:54Z was another session's `.gitignore` line. I changed
    five places in it for the prose linter (four serial commas and one ellipsis), and one heading
    lost its comma with them.
- **NEXT:** the operator rules on the list under OPEN and gives or withholds a go. On a go in
  words:
  1. Date the plan's `**FROZEN:**` line, and record the go in the register.
  2. Make the worktree the plan names, `D:\bs-worktrees\bs-signal-removal` on branch
     `terminal-signal-removal`, with the `node_modules` junction of its D-14.
  3. Run the plan's step 0 there: the three headless pictures and the `README.md` of
     `tasks/signal-card-reference-2026-10-04/`, committed alone, before any delete.
  4. Run the plan's step 1P. Any output means the news marks fix has landed in the chart files, and
     Phase 1's two steps go back to `opus-planner` for a revision against the new base before an
     implementer sees them.
  5. Dispatch each phase to DeepSeek V4.1 Flash through Cline from a brief file, with this
     session running the gates after each green commit.
- **DECIDED:**
  - Two parts, in this order: the removal, then the redesign (operator, 2026-10-04).
  - Everything signal-related leaves the terminal, on the chart and in Intel (operator,
    2026-10-04). That takes in the signal board, the gated attempts table, the decision and
    placement panels, the chart's signal pins, and its episode-emission markers.
  - Intel stays in the terminal and is redesigned in part 2. This is not Tower's U08, which removed
    Intel whole (operator, 2026-10-04).
  - The design of the signal cards is kept (operator, 2026-10-04). Where is mine (D298): a tracked
    reference outside `frontend/src`, whose floor is a picture of every card state and the last
    commit that carries the source. The planner picks the form.
  - "The terminal" is the frontend under `frontend/`. The backend keeps producing signals, and
    Telegram keeps delivering them. My reading (D298); I stated it to the operator before the scope
    ruling, and the ruling didn't change it.
  - The planner tier is `opus-planner` at high: I estimate two or three phases (chart, Intel, the
    shared residue). If it finds four or more, it stops for the xhigh tier. It found three: the
    chart, Intel, and the wire layer.
  - Review need check (rule of 2026-09-23). No plan review: a find text that doesn't match stops
    the implementer instead of doing damage, `tsc` and the test suite catch a broken import, and the
    change is frontend only and undone by `deploy.ps1 -Rollback`. One code review of the whole
    branch before the merge, as the plan's D-13 says, because the change reaches the running
    terminal and deletes 245 tests.
  - The technical borderline items are taken as the planner recommends, as coding decisions of
    mine: B4 and B6 to B11, B13, and B14 of the plan. B13 is the one with a shape to it: the
    contract file keeps every signal key, because the server still publishes them, and gains a
    `terminal_unused` list that names the four the terminal no longer reads.
- **OPEN:**
  - For the operator, each with the planner's recommendation, which I share: B1 (the killzone chip
    stays), B2 (the brief's own fields stay), B3 (the specialists page stays untouched), B5 (a news
    tablet that a capsule covered now draws whole), B12 (the options page's UOA "signal type" words
    stay), and the wording W1 to W6, where W1 is the only new string a trader reads (`Event pins`
    in place of `Event + signal pins`).
  - The order against the news marks fix. Its branch `news-marks-fix` held 13 unmerged commits at
    20:55Z and edits the chart files Phase 1 edits. The plan puts the news merge first. The
    alternative is Intel first and the chart last, which the plan allows and which reverses the
    operator's order.
  - A go in words for the implementation, and later a separate go for the deploy.
  - Not measured: whether the three headless pictures show every card state. Step 0 checks it by
    eye and adds a picture where one is missing.
  - What becomes of Tower. It is paused since 2026-09-28 at `fd70f529` on `tower/integration`
    (`tasks/tower-port-2026-09-27.md`), and it was designed to carry Intel outside the terminal. The
    operator's words say this work isn't that removal; they don't say Tower is cancelled. It is a
    question for the part 2 discussion, and the removal plan doesn't touch Tower.
  - Part 2's content. Nothing is decided.

## The request

The operator, 2026-10-04, verbatim (`tasks/operator-rulings.md`, "the intel redesign is two parts,
and the removal is planned first"):

<!-- vale off -->
> I want to do 2 things: take signals out of the terminal completely, from the charts and then from intel. this is the first part: cleaning up. is this task so big that it needs its own planning or we can just implement directly? answer first

> everything signal related goes, proceed to planning. so the old intel removal was the complete removal here we are redesigning it. I like the design of the signal cards keep that somewhere. but lets start here the removal comes first then we will do the redesign
<!-- vale on -->

The second message answers two questions of mine. The first asked what counts as signals in Intel:
the signal board certainly, and whether the gated attempts table and the decision and placement
panels go too, which would leave Intel with briefs and specialists. The second asked whether only
the signal pins leave the chart, or the episode-emission markers as well.

## Seed measurements

Taken by `Grep` on the working tree at `6afb3a93`, 2026-10-04. They size the task and are not a
census: the planner measures its own.

| Pattern | Path | Result |
|---|---|---|
| `useSignalFeed\|store/signals\|signalCard\|useSignalEvents\|useSignalRange\|SignalBoard\|signalReducer\|GatedAttempts\|useGatedAttempts\|PlacementSection\|DecisionPanel` | `frontend/src` | 186 occurrences in 36 files, 26 of them under `features/intel` |
| `signal`, case-insensitive | `frontend/src`, excluding `features/intel` | 456 occurrences in 63 files |
| `signal`, case-insensitive | `frontend/**/*.mjs` | 42 occurrences in 4 files: `headless-p8`, `p9`, `p13`, `p15` |

The second row is an upper bound. The word has other uses in this tree, and a hit under
`features/options` or `features/flow` may have nothing to do with a trading signal.

The ten files outside `features/intel` in the first row: `app/App.tsx`, `store/signals.ts`,
`features/chart/useOverlayData.ts` and its test, `features/chart/MarkerInfoCard.tsx`,
`features/chart/markerCardContent.test.ts`, `services/ws/topics.ts`, `services/mock/history.ts`,
`services/mock/fixtures/events.ts`, and `products/format.test.ts`.

## Planner brief

**Deliverable.** One plan file, `tasks/terminal-signal-removal-plan-2026-10-04.md`, in the shape
your definition gives. It plans part 1 only. Write nothing else, and commit nothing.

**The requirement.** After the plan is carried out, the terminal shows nothing signal-related and
holds no signal code: not on the chart, not in Intel, and not in what the two share. Intel remains
a working page with what isn't signal-related, which I expect to be the briefs reader and the
specialists page. The operator's order is the chart first and Intel second.

**What you decide, and lock.**

1. **The census.** Every file and symbol under `frontend/` that is signal-related, sorted into
   goes, stays, and edited. Classify each hit of the word rather than counting it: a trading
   signal, a gated attempt, an emission decision, a placement path, an episode emission, and a signal
   outcome all go; an `AbortSignal` or an options field that happens to use the word stays.
2. **The shared residue.** `store/signals.ts`, the feed hook that `App.tsx` mounts, the overlay
   setting for the pins, the marker info card's signal branch, the mock data source with its
   fixtures, the topics, the typed events, and the headless scripts. Say which commit each leaves
   in, so that no commit leaves an importer without its import.
3. **The WebSocket contract.** `frontend/contract/ws_contract.json` is pinned on both sides, by
   `tests/websocket/test_frontend_contract.py` and by the frontend's contract test. The server
   keeps publishing signals, and nothing under `src/` changes. Measure what each side's test pins,
   then pick the shape that leaves the terminal with no signal code and keeps both tests honest. If
   no such shape exists without an edit under `src/` or to a Python test, say so first under OPEN
   and stop there; don't plan the edit.
4. **Stored settings.** The overlay settings persist in the browser. A stored value written by the
   current build, with the signal pins' key in it, must load cleanly in the new build.
5. **What Intel looks like in between.** The summary strip loses its signal chips, and the grid
   loses the board and the gated attempts. Plan the smallest layout that reads as a finished page
   with what is left. No new content: the redesign is part 2.
6. **The signal card design, kept.** A deliverable of its own, done before the delete. The floor
   is a picture of every card state (collapsed, expanded with the decision and placement sections,
   each outcome) and the last commit that carries the source, in a tracked reference outside
   `frontend/src`. Check whether `tower/integration` at `fd70f529` still carries a copy of the
   board, and cite it if it does. Pick the form and say what you rejected. A picture taken by a
   headless run is the orchestrating session's step, not the implementer's.
7. **The tests.** Red before green. A removal's red test asserts the absence through a seam the
   user observes: a route, a rendered page, an overlay menu, a subscription. The deleted tests are
   listed by file, and the test count is given before and after. Nothing here is on the signal and emission
   path of the backend, so the committed red-then-green pair is the bar, not the mutation routine.

**What you bring back for the operator, not decide.**

- **Borderline items.** Anything whose classification isn't forced by "everything signal related
  goes", each with your recommendation. The card-level bias on the board, the killzone chip, and
  the brief's own signal fields are three to look at.
- **Wording.** Every user-visible string the plan adds or changes (an empty state, a chip label, a
  section title), in a "Wording for the operator" section. Text a person reads is the operator's.

**Constraints.**

- The implementer is DeepSeek V4.1 Flash through Cline, which kills any command at 30,000 ms. Give
  it file-scoped commands and the baseline counts. `npx tsc -b`, the whole `npx vitest run`, eslint,
  knip and the headless scripts are the orchestrating session's gates; name them and their baseline
  output at the commit you read.
- Never a bare `npm run build`: `frontend/dist` is mounted into caddy and served live. The deploy
  is `scripts/deploy.ps1`, it is the orchestrating session's, and it waits for its own go.
- Implementation happens in a worktree of its own. Name it and the branch.
- Other sessions have chart work in flight in this tree. Read the file lists of
  `tasks/heatmap-look-plan-2026-10-04.md` and `tasks/news-marks-fix-plan-2026-10-04.md`, name every
  file both they and this plan touch, and say what order avoids a conflict. Read their CONTRACT and
  step headings with `Grep` and a `limit`; they are long.
- `tasks/tower-plan/U08-intel-removal.md` and the working notes of `tasks/tower-plan.md` measured
  how the chart pins hang off the signal feed. They are a different scope and a recorded
  hypothesis, not evidence: re-measure what you use. `tasks/tower-plan.md` is one very long line
  per STATUS field, so search it with `Grep` and never read it whole.
- `frontend/DESIGN.md` binds any UI change.

**Anti-goals.** No redesign and no new Intel content. No edit under `src/`, `config/`, `skills/`,
`alembic/`, `services/` or `deploy/`. No change to Telegram delivery. No edit to a Tower worktree
or branch. No removal of anything on the chart that isn't signal-related: the large trades, the
news marks, the heatmap, the key levels and the profile stay as they are.
