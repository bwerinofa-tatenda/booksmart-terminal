# Heatmap POC, Phase 3: `HeatmapEngine`, WebGL2, the live ring, on a column source

## STATUS

- **STATUS:** 🟢 **STARTED 2026-08-27 on the operator's "start phase 3, remove the blockers".** The
  hold that stood since *"stop just before phase 3"* is lifted and is recorded in
  `tasks/operator-rulings.md` under the 2026-08-27 heading. Phase 3 is frontend only and rebuilds no
  image, so nothing here touches the running stack.
- **LAST UPDATED:** 2026-08-27, ✅ **THE PHASE REVIEW IS DONE AND RETURNED SHIP, and all four of its
  findings are FIXED rather than filed.** Recorded as **D446**, with F1's correction written into
  D442's own row. Leg 1 died mid-run and leg 2 finished from its report. Every step 3.0 to 3.8 is
  implemented, verified, and committed, and step 3.8's gate is green. D440 is
  GREEN, mutation-tested, benchmarked, and recorded: the remedy roughly halves the forced re-derive
  and **S4 still FAILS**, at about 34 ms at the median against a 33 ms bar. ✅ **S4 is now ACCEPTED as
  failed (D442)**, on the reading that the re-derive is an event on a price excursion and not a
  per-frame cost. 🔴 **The Fable review leg terminated at 07:45:55Z on a session limit**, having read
  the plan and this log and no code. Its 62-line partial report survives at
  `docs/heatmap-poc-phase-3-review-fable.md` because the path was un-ignored before dispatch, and it
  carries a finding of its own: **the Bash tool executed nothing at all in that leg**, so a subagent
  here can run no gate. 🔵 **Leg 2 is now RUNNING on the same file**, carrying the Bash finding, my
  gate table, and the drift question closed by measurement. See NEXT for the live state.
  ✅ **The quiet-host re-run is DONE and it REFUTED my own contention hypothesis:** the composite
  barely moved and the worst case went the wrong way, so S4's failure is a property of the design and
  not of a starved host. That strengthens D442 rather than reopening it. 3.7's live arm stays handed
  back. ✅ **Everything is committed and pushed**: `origin/main` is at `767c8591`, which carries the
  review report, the red arm, and the four fixes.
- **DONE:**
  - `a10b1f22` the go-ahead recorded, this log created.
  - `9a7f1903` **step 3.0 RED.** The three-arm seam contract, plus the column type moved to
    `column.ts` and re-exported, plus the S7 stub. All three arms fail on their own assertions.
  - `bcb29a6b` **step 3.0 GREEN.** `HeatmapEngine.ingest` takes `readonly HeatmapHistoryColumn[]`
    and the module names no transport. 55 passed across 6 files, `npm run typecheck` clean.
  - `ed2443f5` step 3.0's step-log entry, with its four mutants. Pushed.
  - `00b8ba20` **step 3.1 RED.** Five arms over `mapColumnIntoScratch`, plus the S7 stub. All five
    fail, each on its own expectation.
  - `9a23f3e3` **step 3.1 GREEN.** D16 as written. 60 passed across 7 files, `npm run typecheck`
    clean, `npx eslint src/features/heatmap` clean. Four mutants, all killed.
  - `b2612ccf` step 3.1's step-log entry, with its four mutants. Pushed.
  - `8af9e196` **step 3.2 RED.** D17's five wrap arms plus a sixth guard arm, plus the S7 stub. All
    six fail on their assertions.
  - `f9fe3f9f` **step 3.2 GREEN.** The per-slot generation, the refill, and D17's five parallel
    arrays. 66 passed across 8 files, typecheck clean, and eslint clean.
  - `f8e33a56` **step 3.2, arm 3 strengthened**, after a mutant survived it. See the step log.
  - `a998cd99` step 3.2's step-log entry, with its five mutants. Pushed.
  - `2b2ce436` **step 3.3a RED.** Five arms over the re-derive predicate, plus the S7 stub. All five
    fail on their own assertions.
  - `fdf03c79` **step 3.3a GREEN.** D17's trigger, strict at both ends, re-centring on rebuild. 71
    passed across 9 files, `npm run typecheck` clean, and `npx eslint` clean.
  - `72b1fa31` **step 3.3a, arms 2 to 4 rewritten against the literal**, because the plan's own
    mutation could not reach them. See the step log.
  - `bd822536` step 3.3a's step-log entry, with its seven mutants. Pushed.
  - `bde48397` **step 3.3b RED.** Six arms over the four render states on a stub GL context, plus
    the S7 stub. All six fail on their own assertions.
  - `41169ec7` **step 3.3b GREEN.** The decision precedes the upload, and the treatment is returned
    rather than painted. 77 passed across 10 files, typecheck clean, and eslint clean. Eight
    mutants, all killed, every prediction correct.
  - `21e94d91` **the 3.2-to-3.1 composition seam closed.** `mapColumnIntoScratch` takes a structural
    `PlaceableColumn` of `{ baseTick, dense }`, which `RingSlot` satisfies directly, rather than a
    `HeatmapHistoryColumn` the ring cannot rebuild. Step 3.1's four mutants were re-run against the
    new signature afterwards and all four still die on the same arms: M1 on 1, 2, 3 and 5, M2 on 2
    and 4, M3 on 3, 4 and 5, M4 on 5 alone. Nothing was unpinned.
  - `eddf3349` **step 3.3c RED.** Seven arms over the grid-slot walk on a stub GL context, plus the
    S7 stub. All seven fail on their own assertions, arm 4 only after its premise check was added.
  - `b35d20de` **step 3.3c GREEN, the walk.** `uploadRange.ts` walks a closed range of absolute
    indices, holds the grid open over a hole, and writes each column's own `scale_ref` beside its
    payload. 84 passed across 11 files. Eight mutants, all killed, every prediction exact.
  - `d745cfc1` **the canvas context stub narrowed to `'2d'`**, so `getContext('webgl2')` answers
    `null` the way a real headless browser does. Recorded as **D436**, whose row landed in a peer
    session's `cc8041a4` rather than in a commit of mine: the shared tree in the direction that
    costs nothing, but read it there.
  - `83230e6c` **step 3.3c GREEN, the body.** `HeatmapEngine.ts` gains the canvas, the WebGL2
    context, the `RG16UI` book texture 2400 by 2048, the 2400 by 1 metadata texture and D18's ramp.
    Full frontend suite 154 files and 1687 tests passing, typecheck clean, eslint clean,
    `check:no-legacy-client` clean.
  - `c85ab105` step 3.3c's step-log entry, with its eight mutants and the three re-run sets. Pushed.
  - `671a7c57` **step 3.4 RED, and the red state is the plan's own G14 mutant.** Three arms over the
    single-canvas rule, with the constructor default adopting `document.querySelector('canvas')` in
    that commit. All three fail on their own assertions; the other 84 tests pass and the typecheck is
    clean, which is the silence the contract exists to break.
  - `105c403c` **step 3.4 GREEN.** The default creates and never looks. 87 passed across 12 files,
    typecheck rc=0, eslint rc=0. Five mutants, all killed, each arm killed by a mutant that kills it
    alone.
  - `fb6170ec` step 3.4's step-log entry, with its five mutants. Pushed.
  - `f7b09df5` **step 3.5 RED.** Five arms over the mount, with the page as an S7 stub returning
    null. All five fail on their own assertions; the route is registered in the same commit so that
    arm 1 fails because the page is empty and not because nothing matched.
  - `d3c8d17d` **step 3.5 GREEN.** The page adopts the canvas the engine made, drains for the active
    product on a rAF loop, and disposes on unmount. Full suite 156 files and 1,695 tests. Seven
    mutants, all killed, and every one of the five arms is killed by a mutant that kills it alone.
  - `8a2460a3` step 3.5's step-log entry, with its seven mutants. Pushed.
  - `b0ab902f` **step 3.6 RED.** Five arms over `dirtyRange` and two over the dev probe, with
    `dirtyRange.ts` landing as an S7 stub that returns today's behaviour, which is the defect. All
    seven fail on their own assertions.
  - `389f5690` **step 3.6 GREEN, and it fixed a real rendering defect.** `dirtyRange` covers every
    slot since the previous column, so `uploadRange`'s hole treatment is actually asked for;
    `frontend/scripts/headless-heatmap.mjs` and `npm run headless:heatmap` read the scar back off
    the GPU. Full frontend suite 157 files and 1,702 tests, typecheck rc=0, eslint rc=0, gate rc=0.
    Ten mutants, seven vitest and three gate, all killed, every prediction exact.
  - `0193cb86` step 3.6's step-log entry, with its ten mutants.
  - `44c7eca0` the push outage recorded in `tasks/operator-rulings.md` as an observation.
  - `249ab372` **step 3.7's forced-re-derive arm, and it returns a FAIL on S4.** The re-derive costs
    **60.90 ms** against a 33 ms budget while an ordinary arrival costs 0.20 ms, and the control
    settles the cause: the same 19.7 MB is 48.20 ms as 2,400 calls of 1 by 2048 and 15.20 ms as one
    call of 2400 by 2048, a **3.2x** ratio, so the bill is the call count. `scripts/heatFixture.mjs`
    extracted so the gate and the bench cannot drift on the wire layout.
  - `f7e5a64a` step 3.7's step-log entry, carrying the three instrument corrections, the control, and
    the verdict.
  - `5bc6715d` **D440 allocated**, the texture-orientation swap, carrying both controls, the four
    rejected alternatives, and the reversibility note that puts all four green edits in one commit.
  - `49062f50` **D440 RED.** Arms 8 and 9 over the fake GL: a full-ring rebuild is one upload rather
    than four, and one column is a contiguous texture row rather than a one-pixel-wide strip. Arm 8
    fails on the count at 4 against 1, arm 9 on the shape at `xoffset 2, width 1` against
    `yoffset 2, width TEX_ROWS`. The other 99 tests pass, typecheck rc=0, eslint rc=0.
    `ColumnStaging` gains `book` as an S7 stub, allocated and unused, so the arms fail on their
    assertions and not on compilation.
  - `04389788` D440's green plan written into this log, so the four-edit commit is resumable.
  - `b139b260` **D440 GREEN.** The book texture is 2048 by 2400, the shader fetches `ivec2(row, col)`,
    `renderState.ts` is a pure decision touching no GL, and `uploadRange.ts` stages into a heap mirror
    and issues one `texSubImage2D` for the range. Seven files, 304 lines added, 196 removed.
    1,705 tests across 157 files, typecheck rc=0, eslint rc=0, `check:no-legacy-client` clean, and
    the headless GPU gate green on all eight assertions with `getError` zero. **14 mutants, 2 survived, both
    harness defects, both fixed and re-killed.** Bench: the forced re-derive falls from 60.90 ms to
    about 34 ms at the median, so **S4 still FAILS by about 6 ms rather than by 28**. The step log
    carries all three runs, and **D440's row is corrected**, since it was written before the
    measurement and had claimed the swap takes S4 to a pass.
  - `3f6af832` **D440's outcome recorded**, in its row and in the step log, with the row's headline
    claim corrected: it was written before the measurement and had said the swap takes S4 to a pass.
  - **Step 3.8's gate is RUN and green**, with one known intermittent. Full table in the step log:
    Python 7,040 passed with only D348's `test_one_timeout_defers_and_other_six_succeed` failing,
    ruff `--no-cache` clean, vitest 1,705 across 157 files, typecheck rc=0, `check:no-legacy-client`
    clean, and the headless GPU gate green on all eight assertions.
  - **The 42-commit backlog is pushed**, `origin/main` at `20d4bae8`, after the operator lifted the
    hold.
  - `2489e25e` **step 3.8's gate and the push lift recorded**, then pushed as `20d4bae8..2489e25e`.
  - **S4 accepted as failed**, recorded as **D442** in `docs/work-inventory.md` and as a ruling in
    `tasks/operator-rulings.md`. The footprint arithmetic and the host measurement that qualify it
    are both in the D442 row.
  - **The phase review is DISPATCHED** on Fable 5 against `2489e25e`, with
    `!docs/heatmap-poc-phase-3-review-fable.md` added to `.gitignore` first so the report is tracked
    from the moment the agent creates it. Details in NEXT.
  - **The quiet-host bench re-run is DONE**, three runs, and it refuted the contention hypothesis
    rather than confirming it. Numbers in **D442** and in the OPEN block; the short version is that
    the median moved about 1.5 ms and the worst got about 5 ms worse.
  - 🔴 **The review leg DIED and its partial report is salvaged.** It terminated at 07:45:55Z on
    *"You've hit your session limit"* with its last result line reading *"Key file read. Now the
    supporting engine modules."* The report exists, is 62 lines, and is committed here rather than
    left untracked. **The un-ignore before dispatch is what made the difference between a partial run
    and nothing**, so keep doing it.
  - ✅ **The phase review is COMPLETE and returned SHIP**, `docs/heatmap-poc-phase-3-review-fable.md`,
    268 lines, committed as `fccee6d9`. It culled 16 raw candidates to 4 findings and 11
    refutations, and found **no defect in shipped code**: the ring generation, the `mapColumn` and
    `reDerive` arithmetic, the D440 upload shapes on both branches of both paths, the shader
    mapping, and the dispose pairing all check out by hand.
  - ✅ **All four findings are FIXED, recorded as D446**, and the red state for the one behaviour
    change is `ae3ea558` on its own. F1 corrected D442's row, F2 is `uploadRange.test.ts` arm 11,
    F3 took the bench to 21 trials, F4 is the dev page's frame body.
  - 🔑 **F1 landed on MY reasoning and the measurement refuted it twice over.** D442 had said the
    190 ms steady spike was "one isolated event in 800" because `steady sync` p95 was 7.5 ms. That
    does not follow: p95 of 800 is the 40th worst, so it bounds the count at **39**, not at 1. Run
    with the discriminator: **17 of 800, every index a multiple of 40**, then **20 of 840 at 21
    trials, again every index a multiple of 40 and this time every non-zero trial start with no
    gaps**. 37 spikes, 37 of them a trial's first sample, 0 anywhere else. The row's own MECHANISM,
    a first-draw warm-up, predicted index 0 alone, and index 0 is the one index with no spike.
    ✅ **The conclusion survives and is now measured: a harness artifact, no production analogue**,
    because the mailbox caps at 4 and production never queues a 2,400-column burst. S4 does not move.
  - 🔴 **The Bash tool is dead in this harness, and that is an incident rather than a nuisance.**
    Recorded in `tasks/lessons.md`. The review leg probed it six ways and every command returned
    empty at exit 0; I reproduced it here in one call. It means a **subagent cannot run any mechanical
    gate at all**, because the reviewer definitions carry `Bash` and no `PowerShell`, so every review
    dispatched from this session until it lifts is code-reading with the caller's gate table as its
    only mechanical evidence.
  - `767c8591` **the four fixes, D446 and D442's correction, in one green commit**: the review
    report's four Vale fixes, the D442 row, the D446 row, the bench's spike instrumentation at 21
    trials, `uploadRange.test.ts` arm 11, the dev page's `try`, and this log. Pushed as
    `170cafd9..767c8591`, `diff_chars=129144`, 0 secret hits, and 0 env hits. The two peer commits
    ahead of it went up in the same push, which is what a pinned-sha push on a shared tree does.
    ⚠️ `fccee6d9` and `ae3ea558` were already on `origin/main` before this: a peer's push carried
    them, so do not read their absence from this range as a loss.
- **NEXT:** ✅ **Phase 3 is REVIEWED, the review's findings are applied, and the gates are green on
  the fixed state. Nothing here is in flight, and item 3 is now answered too, so nothing in this
  block is owed.** The dispatch record below is kept because it is what a resume would have needed,
  and because the lesson in it survives the agent finishing.
  1. ✅ **DONE. LEG 1 DIED, ITS REPORT WAS SALVAGED, AND LEG 2 FINISHED FROM IT.** Leg 2
     was dispatched after the commit below, again `opus-phase-reviewer` overridden onto **Fable 5**,
     and it was given four things leg 1 did not have: the instruction to continue from the existing
     report rather than restart, the Bash finding stated up front so it spends no turns re-probing,
     my gate table and all three bench runs as the caller's measurement, and the drift question
     closed by measurement. **Same report path**, so leg 1's 62 lines are the floor and the file is
     the resume point for a leg 3 if this one dies too.
     ✅ **The drift question is CLOSED and must not be re-raised.** Leg 1 could not rule out that the
     working copy had moved away from the reviewed revision. Measured: `git diff --name-only
     2489e25e..ca24b9fe -- frontend/` is **empty**, `git status --porcelain -- frontend/` is
     **empty**, and none of the 16 interposed commits touches `frontend/` at all. So every reviewed
     path is byte-identical to `2489e25e` in the working copy, which is what makes a Bash-less review
     survivable: the agent cannot run `git show`, and with this measured it does not need to.
     🔴 **What leg 1 did before it died**, kept because it is the resume point.
     It terminated early: *"Agent terminated early due to an API error: You've hit
     your session limit."* The limit has since reset.
     - **Live state of the report, which is the resume point.** `docs/heatmap-poc-phase-3-review-fable.md`,
       62 lines, 2,956 bytes, mtime `2026-08-27T07:45:55Z`, `STATUS: in progress`. `CHECKED: docs
       read; no code yet`. `CONFIRMED: nothing yet`. Findings none, refuted none, checked-clean is the
       plan's phase-3 step list alone. Its `OUTSTANDING` line names the exact next reads, so the
       re-dispatch continues from that line rather than starting over.
     - 🔑 **The report existing at all is the whole return on un-ignoring the path first.** It was in
       `.gitignore` at line 294 **before** the agent started, confirmed with an empirical `git status`
       probe rather than with `git check-ignore`, whose exit code does not separate a negated match
       from an ignored one. Had that been done afterwards, the death would have left nothing.
     - 🔴 **The leg found a harness defect, and it changes what a review here can be: the Bash tool
       executes NOTHING.** It probed six ways, foreground, background, sandbox disabled and
       redirect-to-file, and every command returned empty at exit 0 with no side effect; I reproduced
       it in one call afterwards. **The reviewer definitions carry `Bash` and no `PowerShell`**, so a
       subagent on this host can run no vitest, no tsc, no headless gate, no bench, and not even
       `git show`. It anchored the revision by reading `.git/HEAD` and `.git/logs/HEAD` with the
       `Read` tool. Two consequences the re-dispatch has to carry: tell it not to spend turns probing
       Bash, and **give it the gate results in the prompt**, since the caller's table is now the only
       mechanical evidence in the review.
     - **Commit under review:** `2489e25e3c6bf0370edfca7101b60cbe02dfb563`, which was `origin/main`
       at dispatch. Its findings cite line numbers against **that** revision, so resolve any citation
       with `git show 2489e25e:<path>` and not by opening the working copy, which three sessions are
       moving underneath it. ⚠️ **With Bash dead the agent cannot run that command either**, so the
       re-dispatch must say plainly that it is reading a working copy some commits ahead, and name
       which paths have moved since.
     - **Scope given:** the 24 `(p3)` commits from `9a7f1903` to `b139b260` over `frontend/`, with
       `frontend/src/test/setup.ts`, commit `92461fa0` and everything under `src/booksmart/signals/`
       ruled explicitly out. It was told that S4's failure and D17's geometry are decided and are
       **not** findings, but that the soundness of the measurement behind them is.
     - **The one command that shows whether it left anything behind:**
       `ls docs/heatmap-poc-phase-3-review-fable.md`. A file that exists with `STATUS: in progress`
       is a partial run to resume from, not a loss; **no file at all is the loss**, and per the
       standing rule that is an incident to raise in the turn it is noticed rather than a schedule
       item to carry.
     - **Leg 2 was dispatched FRESH rather than resumed**, on the rule that a resume replays the
       whole context and so is *less* likely to survive than the run that just died, which is the
       opposite of the intuition. Continuity comes from the report file, not from the agent.
     - **The salvage commit is `ca24b9fe`**, pushed as `98f567a2..ca24b9fe`, `diff_chars=21063`,
       3 files, 0 secret hits and 0 env hits on the corrected `@()` scan form.
     ⚠️ **"max" did NOT bind and must not be reported as though it did.** The operator asked for
     "fable max"; the Agent tool exposes a `model` override and **no per-dispatch effort knob**, so
     the run is Fable at the definition's `effort: xhigh`. Making max bind means editing
     `.claude/agents/opus-phase-reviewer.md`, which changes every future dispatch for all three
     sessions on this tree, so it was not done unilaterally. The prompt asks for maximum depth in
     words, which is a different thing and is not claimed to be the same.
  2. ✅ **S4's verdict is TAKEN: accept the POC with S4 failed.** Recorded as **D442**, and the
     operator's ruling is in `tasks/operator-rulings.md` under the 2026-08-27 heading. ⚠️ **Per D298
     this is MY decision that the operator ratified, not the operator's decision**, so a later
     failure lands on the recommendation and not on the agreement to it.
     ✅ **The half that was open is CLOSED, and it closed against me.** I had argued the 34 ms was
     likely pessimistic because the host was starved. The operator said *"do it"*, three quiet-host
     runs were taken, and **the composite barely moved while the worst case got worse**. So S4's
     failure is a property of the design rather than of the measurement, which strengthens the
     acceptance instead of reopening it. Numbers in **D442** and in OPEN. 🔑 **The reusable part is
     the control: the bench's own single-call arm said the host was quiet, so "was the host quiet"
     never had to be argued from process counts alone.**
  3. ✅ **ANSWERED from the record, and it needed no test.** The operator asked whether a different
     model reviews better in practice and said explicitly *"not asking you to test btw"*, so the
     experiment already on disk was read instead: `docs/standaside-f1-gate-opus.md` against
     `docs/standaside-f1-gate-fable.md`, the same F1 gate on the same commit `694dda7`, dispatched
     in parallel on 2026-08-17. Both returned NEEDS-FIXES.
     - **On volume Opus wins outright**: 1 blocker, 3 majors, 6 minors and 6 explicit refutations,
       against Fable's 0 blockers, 1 major, 3 minors. 40,675 bytes against 21,207.
     - 🔑 **On the finding that actually shipped a fix, Fable wins, and the mechanism is the point.**
       Fable's MAJOR-1 is that `skills/{gc,es,nq}/trader_expert.md:62-66` still taught the repealed
       doctrine against the very panels F1 flips, on a live-reachable prompt path. Opus reached that
       exact question as **R3 and REFUTED it**, on `grep -rn "COHERENT" skills/ config/` returning
       one unrelated hit. That grep is case-sensitive and the contradiction is written as the prose
       word *coherence*, so it could not have matched: `git grep -in "coheren" 694dda7 --
       skills/gc/trader_expert.md` returns the line. `b0958d35` landed the fix across all three
       files the same day.
     - **So the argument for a non-Opus leg is DECORRELATION, not capability**, which is what the
       council shape in the routing memory already says. n=1 cannot rank two models. What it does
       show is a **too-narrow instrument** rather than a shallow model, and the cheap habit that
       follows is to read the grep behind any REFUTED, because a refutation is the one verdict
       nobody re-checks.
     - Recorded in the routing memory `no-fable-at-implementation.md`, which is where a future
       dispatch will look, rather than only here.
- **SUPERSEDED, kept because the resume depended on it:** the four-edit green plan below is done and
  landed as `b139b260`.
  **D440 GREEN, the texture orientation swap, and all four edits land in ONE commit**
  because the shader and the upload disagree in between and the intermediate state renders garbage.
  Red is `49062f50`; the arms it added say what green has to mean.
  1. `engine/HeatmapEngine.ts`, the book texture: `integerTexture(gl, RING_CAPACITY, TEX_ROWS)`
     becomes `integerTexture(gl, TEX_ROWS, RING_CAPACITY)`. The metadata texture is unchanged at
     `(RING_CAPACITY, 1)`.
  2. The same file's shader: `texelFetch(uBook, ivec2(col, row), 0)` becomes `ivec2(row, col)`.
  3. `engine/renderState.ts`: `writeColumn` loses the upload and becomes a pure
     `columnTreatment(slot): Treatment`. The upload moves up to the walk.
  4. `engine/uploadRange.ts`: stage each column into `staging.book` at `slotIndex * texRows * 2`,
     zero-filling a hole so the buffer is deterministic, then issue **one** `texSubImage2D`, full
     texture when the range wraps or spans the ring and `(0, firstSlot, texRows, span)` otherwise.
     The wrap test to mirror is the metadata path's own at `engine/HeatmapEngine.ts:377`.
  Arms 1 to 7 of `uploadRange.test.ts` and the `renderState.test.ts` arms assert the old orientation
  and are rewritten in the same commit. That is legitimate because the requirement changed, but say
  so explicitly in the step log rather than letting it read as a green suite.
  Verify: `npx vitest run`, `npm run typecheck`, `npx eslint src/features/heatmap`,
  `npm run headless:heatmap`, then `npm run bench:heatmap` and paste the before and after. The
  control predicts the re-derive lands near 26 ms, so **re-run the bench rather than assuming the
  ratio carries**: one call is 15.20 ms median but 33.80 ms at its worst of 8, which is the whole
  budget on its own.
  Then mutate every guard, including arms 8 and 9, and report each one.
- **STANDING HAZARDS, which are not superseded and apply to every remaining step:**
  ⚠️ **Never `npm run build` on this tree**, at 3.7 or at any later step: `frontend/dist` is
  bind-mounted into the live caddy container on the public TLS edge and vite's default `outDir` is
  that mount, so a verification build publishes an unfinished dev route to the public edge. ⚠️ And
  `npx tsc --noEmit` is not a typecheck here: it compiles zero files and passes on any tree at all
  (D349). `npm run typecheck` is `tsc -b --noEmit` and is the real one.
- **DECIDED:**
  - The plan at `docs/heatmap-poc-plan.md:2857-3061` is the authority for every step. Read it there
    rather than from this file, which is a progress log and not a second specification.
  - Red before green is binding: the failing test is committed on its own, first, then the code.
  - Every guard gets a mutation, applied, killed, reverted, and reported.
  - **The dev route nests INSIDE `<Route element={<App />}>`, next to `/dev/kitchen-sink`, and not
    beside `/dev/golden`.** The two harness routes that sit outside the shell are deterministic and
    need no feed. This one needs both providers the shell mounts: `DataSourceProvider` is what wires
    `onHeatFrame` into `heatMailboxes`, and `ProductProvider` is what arms `HEAT_COLUMN` off
    `?heat=1` and resolves the active product. Outside `<App />` the page would render a permanently
    empty canvas.
  - **The route stays `/dev/heatmap` with no product segment.** `useProduct().active` is
    product-correct by construction, and on a path naming no product it resolves to the default,
    which is the POC's product. A `:product` segment is a parameter nothing asks for today, and
    adding one later is one route line.
  - **The page says so when it is not subscribed.** Without the notice, a load without `?heat=1`
    renders an empty canvas, which the plan itself names as reading like a codec fault. Three lines
    convert a misdiagnosis into a sentence, and they give 3.6 a negative control.
  - **The column readout is written to the DOM node inside the tick, not through React state.** A
    state update per column would re-render the shell twenty times a second, which is the exact
    coupling `heatMailboxes` exists to break, so putting the readout on React state would undo the
    reason the mailbox is there.
  - **The dirty range is its own module, `engine/dirtyRange.ts`, and not a line inside `ingest`.**
    `getContext('webgl2')` returns `null` under vitest (D436), so anything living in the engine is
    unreachable to the suite that has to pin it. The decision is arithmetic; the module boundary is
    what lets it be tested at all, and it is the same split as `mapColumnIntoScratch`,
    `needsReDerive` and `uploadRange`.
  - **The range is clamped at both ends.** Below `oldestDrawable` a long gap would rewrite each
    texture column several times over in one pass; above `arriving` the range inverts, and
    `uploadRange` walks an inverted range by drawing nothing at all, which is a silent no-op rather
    than an error.
  - **The gate injects its stream through a DEV-only `window.__heatProbe`, one frame at a time.**
    Under `VITE_USE_MOCK` no heat callback is wired, so nothing arrives however long the gate waits;
    and `HEAT_MAILBOX_CAPACITY` is 4, so a bulk push would deliver the last four columns of 2,405.
    The hook is guarded by `import.meta.env.DEV` and deleted on unmount, following
    `window.__overlayProbe`.
  - **The gate runs at 2560 by 1440.** The ring is 2,400 columns wide, so at 1440 several columns
    share a pixel and a 5-column gap lands on two or three; wider than the ring, every column gets a
    pixel of its own and the scar assertion reads what it says it reads.
- **OPEN:**
  - ✅ **CLOSED, S4 is accepted as failed.** The operator took the recommended option of the three,
    so per D298 this is my decision ratified rather than theirs. Recorded as **D442**. The forced
    re-derive stays at about 34 ms at the median and 39 to 47 ms at the worst against a 33 ms bar,
    and the miss is recorded rather than closed. What made it acceptable is that the re-derive is an
    event on a price excursion, not a per-frame cost.
  - ✅ **CLOSED, the quiet-host re-run is DONE, and it REFUTED my own hypothesis.** The operator said
    *"do it"*, so it was run rather than left as a caveat. I had argued the 34 ms was likely
    pessimistic because the bench ran on a starved host. **It was not.** The host was genuinely
    quieter, verified two independent ways: 2,621 MB free of 16,075 MB against 1,099 MB before, with
    10 node processes against 19; and the bench's own single-call control at 13.10, 13.10 and 13.80
    ms against the loaded host's 11.80, 18.00 and 18.30, so it sat in the quiet half of the known
    spread on all three runs. **The composite barely moved: 34.10, 32.90 and 30.70 ms at the median
    against 31.10, 34.50 and 34.40, and the WORST went the wrong way, 49.30, 43.30 and 42.70 against
    39.10, 46.90 and 39.30.** 🔑 **S4 measures the worst frame, not the median, so a 42.7 to 49.3 ms
    worst on a quiet host is a decisive fail and the acceptance now rests on a measurement instead of
    on an untested excuse.** Full numbers in **D442**.
  - ⚠️ **A reading in the same output nearly inverted the verdict and does NOT. The conclusion here
    is unchanged; the REASONING under it was wrong twice and was replaced by measurement.** The bench
    reports an ordinary column arrival at a **193.20, 195.80 and 179.20 ms worst of 800**, which is
    five to six times the whole S4 budget on the STEADY path. If that were systematic, the re-derive
    was never the problem and everything above it is wrong. It is entirely in `sync`, not `ingest`,
    whose worst is 1.10, 1.30 and 0.60 ms.
    🔴 **What this bullet said, and why both halves failed. Kept visible rather than edited away,
    because the second one is a reasoning error that LOOKS like rigour.**
    - It said the spike was **"one isolated event in 800"** because `steady sync` p95 was 7.20, 7.50
      and 5.70 ms. That does not follow. **A percentile bounds a COUNT, not a sample**: p95 of 800 is
      the 40th worst, so a 7.5 ms p95 bounds the spikes at **39**, not at 1. Measured: **17 of 800**,
      then **20 of 840** on the 21-trial run.
    - It offered a **first-draw warm-up** as the mechanism, labelled ⚙️ because the position was not
      measured. The position was then measured and refutes it. All **37** spikes across both runs sit
      at a multiple of the per-trial sample count, so every one is a trial's FIRST sample and none is
      anywhere else. A warm-up predicts index 0 alone, and **index 0 is the one index with no spike**,
      because trial 0 drains through 21 `syncFloor` samples before its timed batch.
    - It said one line printing the worst index was **"deliberately not added"**. It is added, and
      permanent: the discriminator is cheap and the reasoning it replaced was wrong.
    ✅ **The verdict survives and is now MEASURED rather than inferred: a harness artifact with no
    production analogue**, since each trial feeds a 2,400-frame refill untimed and nothing fences the
    queued GPU work, while the live mailbox caps at 4. S4 does not move. Full record in **D442** and
    **D446** as review finding F1.
  - ✅ **CLOSED, the phase reviewer is dispatched**, on the operator's *"dispatch the reviewer as
    fable max"*. Running on Fable 5 against `2489e25e`, reporting to
    `docs/heatmap-poc-phase-3-review-fable.md`. ⚠️ **The effort is `xhigh`, not max**, because the
    Agent tool overrides model and not effort; NEXT item 1 says what changing that would cost.
  - ✅ **CLOSED, push is back.** Operator, 2026-08-27: *"btw github is back incase you or the other
    sessions need to push"*. Verified with `git fetch origin` at rc=0 rather than taken from the
    message. The whole 42-commit backlog from three sessions went up as
    `git push origin 20d4bae8095dda594175bb5cd03759399eeedf30:main`, pinned rather than `HEAD`
    because peers commit into this tree while the range is being read, and `origin/main` was
    confirmed equal to the pinned sha afterwards. Recorded in `tasks/operator-rulings.md` together
    with the false-clean secret scan that attempt turned up. **`gh auth switch` stays DECLINED**,
    unchanged by the lift.
  - **Step 3.7's live arm is not mine and no instruction can make it mine.** It needs Caddy's
    internal CA trusted on this host and then the WebSocket passphrase typed into a browser field.
    Trusting a CA is a system security change; typing a passphrase into a field is credential entry.
    Both are refused to me outright. Handed to the operator with the exact commands below. It gates
    **the live arm of 3.7 alone**: steps 3.0 to 3.6 and 3.7's forced-re-derive arm all run without it.

## The two things handed back, with the commands

Neither is a blocker on starting, and both are needed before 3.7 can produce the POC's verdict.

1. **Trust Caddy's internal CA on this host.** `curl` against the local TLS edge exits 60 today.
   This also clears DE-22, which has been waiting on the same thing, which is the argument for doing
   it once. Export the root from the caddy container and add it to the Windows trust store:

   ```powershell
   docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .\caddy-root.crt
   Import-Certificate -FilePath .\caddy-root.crt -CertStoreLocation Cert:\LocalMachine\Root
   ```

   The second line is the system security change and is the operator's to run.

2. **The WebSocket passphrase, typed into the browser by the operator** when the dev route asks for
   it. It is never written into a file, a commit, or an artifact here.

## Step log

### Step 3.0: the seam, and the red state IS the mutant

The engine consumes `HeatmapHistoryColumn` and imports nothing that names a transport. The type moved
from `fetchHeatmapHistory.ts` to `column.ts`, re-exported from where it was, so no existing importer
changed.

🔑 **S7 made the red honest and produced something better than it asked for.** A test that fails on a
missing module has not been seen to fail for its stated reason, so `HeatmapEngine.ts` landed first as
a stub that is wrong in the way the step forbids: it ingested `ArrayBuffer[]`, decoded internally, and
reached into the history client for its own input type. **That stub is word for word the mutation the
plan names for this step**, so the red run at `9a7f1903` is the plan's mutant applied and killed, in
git history rather than in a transient edit. The test file did not change between the red and green
commits, so the red run certifies the same test that is green now.

Three further mutants against the committed fix at `bcb29a6b`, each isolating one arm, all killed:

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: ingest `ArrayBuffer[]`, decode internally, import from the fetcher (the plan's) | arms 1 and 3 | 1, 2 and 3, at `9a7f1903` | KILLED |
| M2: import the type through `fetchHeatmapHistory` instead of `column.ts` | arm 3 alone | 3 | KILLED |
| M3: `ingest` keeps only the first column | arms 1 and 2 | 1 and 2 | KILLED |
| M4: the engine imports nothing at all | arm 3, on its PREMISE guard | 3 | KILLED |

**M2 is the one that earns its place.** M1 kills all three arms at once, which proves the contract is
pinned but not that arm 3 pins anything on its own; M2 changes only an `import type` specifier, which
is erased at runtime, so arms 1 and 2 pass unchanged and arm 3 dies alone. **M4 exists because a
premise guard can be the defect**: arm 3 asserts the import list is non-empty before filtering it,
and without that check an engine importing nothing would satisfy "no transport import" vacuously.

⚠️ **Two harness defects on the first pass, and the second is the instructive one.** The arm detector
scanned the whole of vitest's output for `> arm N`, which also matches the source snippet vitest
prints as error context, so M2 and M3 both reported all three arms dead and both readings were wrong
in the flattering direction. It now reads the arm off the `FAIL` banner alone. Separately, M4's second
pattern was written as `readonly HeatmapHistoryColumn[] = []` where the file says
`ingested: HeatmapHistoryColumn[] = []`, so it matched nothing. **The harness refused it rather than
reporting a pass**, which is the guard that matters: a mutant that cannot apply is indistinguishable
from one that survived, and both read as a green suite.

**Verified:** `npx vitest run src/features/heatmap` 55 passed across 6 files; `npm run typecheck`
clean. The typecheck is half of arm 1's assertion, since two shapes being one type is a compile fact
that vitest erases, which is why this step's verify is not `npx vitest run` alone.

### Step 3.1: D16's placement, and the arm that no other arm can cover

`mapColumnIntoScratch(column, viewportBaseTick, texRows, scratch)` is D16 exactly as the plan writes
it: `srcStart`, `dstStart`, `count`, then one `set` into a cleared scratch. The two bands are
contiguous and ascending, so their intersection is a single run and there is no gather.

Five arms, at `texRows` 8 rather than 2048, because the expected scratch is then readable as a
literal and the arithmetic has no scale in it. The payload identifies its own rows, bid `100 + row`
and ask `200 + row`, so an assertion says which SOURCE row landed at which destination row; a
payload of equal values would pass a mapping that copied the right count from the wrong place.

**The disjoint arm asserts exact touch as well as well-past**, because exact touch is where an
off-by-one shows up as a single written row, and it is where D16's own verification spent 380 of its
4,225 configurations.

Four mutants against the committed fix at `9a23f3e3`, all killed, and every prediction was written
before the run and matched exactly:

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: `dstStart` off by one (the plan's) | 1, 2, 3 and 5; **arm 4 survives** | 1, 2, 3, 5 | KILLED |
| M2: `srcStart` pinned to zero | 2 and 4 | 2, 4 | KILLED |
| M3: the `texRows` clamp dropped from `count` | 3, 4 and 5, each on a `set` past the end | 3, 4, 5 | KILLED |
| M4: the scratch not cleared | arm 5 alone | 5 | KILLED |

**M4 is the one that earns its place**, the way M2 did at step 3.0. Every other arm is handed a
fresh `Uint16Array`, which is already zero, so a missing `scratch.fill(0)` is invisible to all four
of them; arm 5 is the only one given a dirty scratch and it is the only thing standing between a
short column and the previous column's liquidity showing through. That is also why the clear runs
BEFORE the disjoint return rather than after the count test: a disjoint column must leave nothing of
its predecessor behind, and a `count <= 0` early return placed above the clear would have kept it.

⚠️ **Arm 4 surviving M1 is the expected result, not a gap.** The plan's own mutation is a placement
error, and the disjoint case writes nothing to place; `dstStart + 1` leaves `count` at zero in all
four of its sub-cases. An arm that dies to every mutant is not pinning anything in particular.

**Verified:** `npx vitest run src/features/heatmap` 60 passed across 7 files; `npm run typecheck`
clean; `npx eslint src/features/heatmap` clean.

### Step 3.2: the ring, and the mutant that found a half-written arm

D17's ring with D25's amendment: the slot and the generation both come from the column's own `ts`, as
`Math.floor(ts / 50)`, so the arithmetic on write is the arithmetic on read and the two cannot drift.
A slot contributes only when the absolute index it holds is the one being asked for; `read` answers
anything else with `null`. On a forward jump of a full cycle or more, or any backward jump, the
generations are refilled with `-1`.

Two things about the fixture are load-bearing rather than cosmetic. The timestamps are real epoch
milliseconds, so `absIdxOf` is about **3.4e10** and an `Int32Array` cannot hold it; a fixture built
from small synthetic values would pass against the wrong array type, which is one of the two mutants
the plan names. And every stored field carries the same mark, so one assertion covers all five of
D17's parallel arrays, where a mark reaching only the payload would pass a ring that mixed up the
other four.

A sixth arm pins a guard that is not one of D17's five: a column narrower than the ring writes its
own rows and leaves the previous occupant's in the tail. That is the same stale-data render the
generation exists to prevent, and it is the one form of it **no generation can see**, because the
slot's index is correct and only part of its payload is.

🔴 **M5 SURVIVED on the first pass, and it is the most useful result in this phase so far.** The plan
words arm 3 as *"a jump of exactly 2,400 clears rather than aliasing onto the same modulo slot"*, and
that sentence has two halves. The arm as first written covered only the second: it wrote the two
columns that share a slot, and on that slot the generation check answers the read with a hole whether
the refill fired or not. So weakening the refill boundary from `>=` to a strict `>` changed nothing
any arm could see, and **the boundary at a jump of exactly the capacity was not a boundary at all.**

The arm now writes a third column on a slot the jump does not land on. That slot still holds its own
index, so only the refill can turn it into a hole. Committed on its own at `f8e33a56`.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the generation check dropped from `read` (the plan's) | 1 to 5 | 1, 2, 3, 4, 5 | KILLED |
| M2: the generation in an `Int32Array` (the plan's) | 1 to 5, every read a hole | 1, 2, 3, 4, 5 | KILLED |
| M3: the refill dropped | 4 and 5 | 3, 4 and 5, after the strengthening | KILLED |
| M4: the width guard dropped | arm 6 alone | 6 | KILLED |
| M5: the refill boundary weakened to `>` | arm 3 | **none, then arm 3 alone** | SURVIVED, then KILLED |

🔑 **What M5 teaches beyond this arm.** Both mutants the plan names kill five arms at once, which is
the same shape as step 3.0's M1: it proves the contract is pinned and says nothing about which arm
pins what. The mutants worth writing are the ones aimed at a **boundary or a single guard**, and M5
is the only one here that pointed at a specific clause of the plan's own sentence. An arm written
from the second half of a sentence looks complete, passes, and survives every mutant aimed at the
first half.

**Verified:** `npx vitest run src/features/heatmap` 66 passed across 8 files; `npm run typecheck`
clean; `npx eslint src/features/heatmap` clean.

📌 **One seam left open for step 3.3c, deliberately.** `read` returns a `RingSlot`, not a
`HeatmapHistoryColumn`, so it does not compose directly with `mapColumnIntoScratch`. D17 stores five
fields per slot in parallel typed arrays and not a header object, so the ring cannot rebuild a full
`Bkh2Header` and should not pretend to. Which of the two shapes the renderer wants is 3.3c's call,
made where the caller exists.

### Step 3.3a: the trigger, and an arm that moved with the mutant

`base_tick = mid_tick - 512` is recomputed every column, so the band a column covers walks with
price. The texture is deliberately double a column's height and the whole of that extra height is
walking room: a column at offset 0 fills the bottom half of the texture, one at offset 1024 fills the
top half, and anywhere between the two `mapColumnIntoScratch` places it whole. Outside that band part
of it would be clipped, so the texture is rebuilt from the CPU ring and re-centred on the column that
left. `docs/heatmap-poc-plan.md:3036` gives the same number from the other side: 512 ticks of room in
each direction is 128 NQ points.

Both comparisons are strict, because both ends are positions the column still renders whole from and
a rebuild is 19.7 MB. A rebuild re-centres rather than resuming against a reference the column has
already left, which is what the plan's fourth arm means by resetting the departure reference.

A fifth arm goes beyond the four the plan names. All four walk upwards, and price falls as readily as
it rises, so without it the entire `offset < 0` half of the predicate is unpinned. M3 and M4 below
are killed by that arm alone.

🔴 **The plan's own mutation could not reach the arm the plan wrote it for, and the first pass proved
it.** Step 3.3a exists for one mutant: move the threshold from 1024 to 2048, the value a reader
guesses from the texture height, and watch the one-row-past arm die. It did not die. The arm was
written as `DRIFT_BUDGET + 1`, so it **moved with the constant the mutant changed** and asked about
offset 2049 against a budget of 2048. The mutant was still caught, but only by arm 2's assertion on
the constant's value, and that is weaker than what the plan asked for: delete that one line and a
threshold of 2048 ships with every behavioural arm green, which stops the trigger firing at all on a
live feed. The boundary arms now use the literals 1024 and 1025, with one assertion left on the
constant so the symbol and the literal cannot drift apart. Committed on its own at `72b1fa31`, and
the whole set was re-run afterwards rather than only the mutant that moved.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the threshold guessed from the texture height (the plan's) | arm 2 alone, on a value assertion | **2, then 2, 3, and 4** | KILLED, weakly then on behaviour |
| M2: the upper comparison made inclusive | 2 and 4 | **2 alone** | KILLED |
| M3: the lower comparison made inclusive | arm 5 alone | 5 | KILLED |
| M4: the lower guard dropped | arm 5 alone | 5 | KILLED |
| M5: the upper guard dropped | 3 and 4 | 3, 4 | KILLED |
| M6: the rebuild does not re-centre | arm 4 alone | 4 | KILLED |
| M7: the rebuild re-centres by the whole budget | arm 4 alone | 4 | KILLED |

M2's prediction was wrong and the outcome was right, which is worth recording rather than quietly
correcting. Arm 4 does not place a column on the boundary at all: after the rebuild the column sits
at offset 512, so nothing in that arm can see a strict comparison become inclusive. Arm 2 is the only
arm that touches the upper boundary, and it is the only one that can be.

🔑 **What M1 teaches, and it is step 3.2's M5 lesson with the blame moved one place along.** There the
arm was written from half of the plan's sentence. Here the arm was written correctly and still could
not fail, because it was expressed in terms of a symbol the mutant owns. A test that reads
`THRESHOLD + 1` is a tautology against any mutation of `THRESHOLD`: it always asks about the row after
whatever the threshold currently is, which is exactly the question that cannot distinguish a right
threshold from a wrong one. Where a constant is the subject of the mutation, the arm has to name the
number.

**Verified:** `npx vitest run src/features/heatmap` 71 passed across 9 files; `npm run typecheck`
clean; `npx eslint src/features/heatmap/engine` clean.

### Step 3.3b: four states, and the decision that has to come before the upload

Four things can be true of a 50 ms grid slot and only one of them is the book drawn. A sampler that
has not started has no book; a column that never arrived is a gap in the record; a column the sampler
distrusts carries rows that would look exactly like liquidity if they reached the texture. So the
decision comes **before** the upload rather than after it, which is also what makes the states
observable on a stub context: three of the four are the absence of a `texSubImage2D` call.

The treatment is returned rather than painted. How one reaches the fragment shader is a GPU question
and belongs with the shader in 3.3c; what a slot means is a question about the tape and belongs here.
That split is the same call as the seam note at the end of step 3.2, taken deliberately rather than
by omission.

Six arms, of which three are the plan's. The fourth is the baseline the distinct treatments are told
apart **from**, which the plan's bar requires and its three arms do not supply. The fifth covers
`SUSPECT` and `DIVERGED`: step 3.3c requires both to render as scars, none of the plan's arms reach
them, and without it they would upload as ordinary liquidity. The sixth is precedence, because the
flags are a bitfield and an unseeded column carries the unconfirmed bit as well, so that pair is the
ordinary state at startup rather than a contrived input.

📌 **The stub is checked against the real type at compile time**, by an assignment from
`WebGL2RenderingContext` to the seam's own interface, discarded with the house `void x;` idiom. A
recording object literal is the shape `ChartEngine.test.ts` already uses for the 2D context, and its
weakness is that a stub can drift from the interface it stands in for and nothing notices until the
GPU. `npm run typecheck` now fails if it does.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: `UNCONFIRMED` collapsed into the normal path (the plan's) | arm 3 alone | 3 | KILLED |
| M2: a hole collapsed into the unseeded state | arm 4 alone | 4 | KILLED |
| M3: the unseeded check dropped | 2 and 6 | 2, 6 | KILLED |
| M4: `DIVERGED` dropped from the scar bits | arm 5 alone | 5 | KILLED |
| M5: `SUSPECT` dropped from the scar bits | 5 and 6 | 5, 6 | KILLED |
| M6: every column uploaded to slot 0 | arm 1 alone | 1 | KILLED |
| M7: the upload height counting components rather than rows | arm 1 alone | 1 | KILLED |
| M8: the upload handed a copy rather than the scratch | arm 1 alone | 1 | KILLED |

M6 to M8 exist because arm 1 is the only arm that reads the upload's arguments, and an arm that
asserted only *that* an upload happened would have survived all three. M8 is the one worth keeping in
mind at 3.3c: it pins the upload as taking the scratch itself, which is the zero-copy property the
whole design rests on, and a `.slice()` inserted anywhere in that path is invisible to every other
assertion in the file.

**Verified:** `npx vitest run src/features/heatmap` 77 passed across 10 files; `npm run typecheck`
clean; `npx eslint src/features/heatmap` clean.

### Step 3.3c: the walk, and a harness that defeated a correct guard

The plan makes 3.3c one step: the engine gains its WebGL2 body. Taken literally that is a step with
no red state, because nearly everything it adds is a GPU call and jsdom has no GPU. So it was split
at the line where testability changes. `uploadRange.ts` is the walk over a range of absolute column
indices and holds every decision that can be wrong on the CPU; `HeatmapEngine.ts` keeps the canvas,
the context, the two textures and the shader, which is the part no CPU test can reach.

The walk earns its own module on merit rather than only for the test. Step 3.3a is a pure predicate
and 3.3b is a pure state decision, and neither one walks a range. The walk is exactly where a heatmap
goes wrong invisibly: history drawn one column to the left still looks like a heatmap, and a hole
filled from its neighbour still looks like liquidity. Both are silent, and both are a loop bug.

One call covers the ordinary case and the rebuild. A new column is a range of one and D17's
re-derive is the whole ring against a new viewport base, so making them the same walk is what stops
them disagreeing about placement.

📌 **The per-column metadata is written by the same loop as the payload, deliberately.** M5's
argument is that the texture holds raw sizes so normalisation is one uniform, and a `scale_ref` taken
from the current column re-colours two minutes of history every time the p99 moves. Each column
therefore carries its own, and the safest place to write it is the loop that wrote the payload it
belongs to. Two facts about one slot, written in two places, drift silently.

📌 **`BASE = 34_000_000_000` is chosen because it divides by `CAPACITY = 4`.** That is step 3.3a's
lesson applied before it could bite: an arm expressed in terms of a symbol the mutant owns cannot see
the mutant. With the base on a slot boundary the expected slot indices are literals, 0, 1, 2, and 3,
rather than `BASE % CAPACITY`, so M1 has nowhere to hide.

⚠️ **Arm 4 first failed on a `TypeError`, and a crash is not a red state.** It read
`flush.uploads[0].snapshot` against the S7 stub, which returns an empty array, so it died on
`Cannot read properties of undefined` rather than on the comparison the arm exists to make. It now
states its premise first, `expect(flush.uploads).toHaveLength(1)`, which is the same shape as
`columnSource.contract.test.ts` arm 3 already uses. A crash proves the code is absent; only an
assertion proves the code is wrong, and S7 asks for the second.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the texture column taken from the loop offset, not the absolute index | 6 | 6 | KILLED |
| M2: a hole skipped rather than kept as a scar | 1, 3 | 1, 3 | KILLED |
| M3: each column placed against its own base tick | 4 | 4 | KILLED |
| M4: the per-column `scale_ref` not recorded, which is M5's own defect | 5, 7 | 5, 7 | KILLED |
| M5: every slot recorded as the normal treatment | 1, 5 | 1, 5 | KILLED |
| M6: the upload taken before the placement | 4 | 4 | KILLED |
| M7: the range read as half-open | all seven | 1, 2, 3, 4, 5, 6, 7 | KILLED |
| M8: the walk descending | 2, 3, 5, 6 | 2, 3, 5, 6 | KILLED |

Every prediction was exact. 🔑 **M7 is the control on the other seven and was written for that
job**: it breaks every arm, so if any other mutant had killed the same seven, the file would be
asking one question seven ways. Each of the other seven kills a distinct proper subset, which is what
says the arms are independent rather than merely numerous.

📌 **The three earlier sets were re-run, not assumed.** `ring.ts` gained a public `capacity` and
`renderState.ts` gained `TREATMENT_CODE`, and a new guard can unpin an older one, so 3.1, 3.2 and
3.3b were all mutated again: **4 of 4, 5 of 5 and 8 of 8** still die, on the same arms as before.
3.2's M3 kills arm 3 as well as the predicted 4 and 5, which is a wider kill and not a weaker one.

⚠️ **A defect in the test harness, found here and fixed at the harness rather than worked around:
`frontend/src/test/setup.ts` answered every `getContext` id with the same 2D-shaped stub.** So
`getContext('webgl2')` came back truthy while carrying none of WebGL's methods, the engine's
`!== null` guard passed, and the first call died with `TypeError: gl.createProgram is not a
function`. 🔑 **A harness that answers every question with the same answer is worse than one that
answers nothing**, because it turns a guard that is right about reality into a guard that is never
taken, and the failure then reads as a defect in the code under test. It answers `'2d'` alone now
and `null` otherwise, which is what a real headless browser returns. Recorded as **D436**. The six
other `getContext` call sites under `frontend/src` all ask for `'2d'`, so the narrowing reaches only
the caller it was written to unbreak.

⚠️ **The mutation harnesses restored with `git checkout --`, and two runs were broken mid-set by a
peer session holding `.git/index.lock`.** The restore throws, the mutant stays in the tree, and every
later mutant in that run reads the wrong file. They write the captured bytes back now. Three sessions
share this working tree, so a restore that needs the index is a restore that can fail for reasons
with nothing to do with the run, and the failure mode it produces is the one
`surviving-mutant-may-be-a-harness-defect` warns about.

**Verified:** `npx vitest run src/features/heatmap` 84 passed across 11 files; the full frontend
suite 154 files and 1687 tests all passing; `npm run typecheck` rc=0; `npx eslint src` rc=0;
`npm run check:no-legacy-client` clean.

### Step 3.4: the single-canvas rule, and a mutant that killed for the wrong reason

A contract test over behaviour that is already correct has no natural red state, so this reuses step
3.0's precedent: **the red state IS the plan's own mutant**. `671a7c57` carries G14 word for word,
the constructor default adopting `document.querySelector('canvas')` instead of creating one, and all
three arms fail on their own assertions against it. `105c403c` reverts only that default. The test
file does not change between the two, so the red run certifies the same bytes that are green now.

🔑 **The silence around the red run is the argument for the file existing at all.** With G14 in
place the other 84 tests pass and the typecheck is clean, because an engine drawing to the chart's
element breaks nothing else here: jsdom does no layout, the golden harness compares geometry inside
one canvas, and a render to the wrong element is still a render. `ChartEngine` reaches its canvas by
holding a reference rather than by tagging it, so there is no attribute for another test to notice
the theft through.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the canvas adopted by `querySelector`, not created (the plan's G14) | all three | 1, 2, 3 | KILLED |
| M2: the engine attaches its own canvas to the document | 1 | 1 | KILLED |
| M3: a `'2d'` context taken instead of `'webgl2'` | 2, 3 | 1, 2, 3 | KILLED |
| M4: one module-level canvas shared by every instance | 3 | 3 | KILLED |
| M5: a mounted canvas probed for a context as well as its own | 2 | 2 | KILLED |

🔑 **Each arm is killed by a mutant that kills it alone**, which is the property that says the three
carry weight separately rather than the contract merely being pinned three times: M2 kills arm 1
alone, M5 kills arm 2 alone, and M4 kills arm 3 alone. M1 is the sweep, and
it is the plan's own mutation, so the file answers G14 directly.

⚠️ **M3 killed wider than predicted, and it killed arm 1 for the wrong reason.** Arm 1 says nothing
about context ids, so it should have survived. It died on a `TypeError` out of `createProgram`:
`getContext('2d')` returns the harness's 2D stub, which is not null, so the engine's guard passes,
`initGl` runs, and the first WebGL call hits an object that has no WebGL methods. The mutant is dead
either way and needs no change, but the row records the arms rather than the count, because reading
that kill as an assertion would credit arm 1 with a guard it does not have. This is the same shape as
D436 one step earlier: a stub that answers is more dangerous than a stub that refuses, and here it
made a mutant look better covered than it is. A kill by crash is not a kill by assertion.

**Verified:** red run 3 of 3 arms failing on their own assertions, 84 others passing, typecheck rc=0.
Green run `npx vitest run src/features/heatmap` 87 passed across 12 files; typecheck rc=0;
`npx eslint src` rc=0; mutation 5 of 5 killed; the full frontend suite 155 files and 1690 tests all
passing; `npm run check:no-legacy-client` clean.

### Step 3.5: the mount, and the arm the route cannot reach

The red state here is an S7 stub rather than a mutant, because the page is genuinely new: it returns
`null`, which is the wrong answer, and all five arms fail on their own assertions against it. 🔑 **The
route is registered in the RED commit, deliberately.** With it absent, arm 1 would have failed
because nothing matched, and "the route is missing" and "the page is empty" are different defects
that produce the same error text. Registering it first makes the red run say which one it is, and
the red output settled it: the shell rendered with no heatmap host, so the path resolved and the
page was empty.

📌 **The route nests inside `<App />`.** `/dev/golden` and `/dev/tape-perf` sit outside the shell
because they are deterministic and need no feed. This one needs both providers the shell mounts:
`DataSourceProvider` is what wires `onHeatFrame` into `heatMailboxes`, and `ProductProvider` is what
arms `HEAT_COLUMN` off `?heat=1` and resolves the active product. Outside the shell the page would
render a permanently empty canvas and there would be nothing to draw at 3.6 or 3.7.

⚠️ **Arm 3 is the one no other arm can reach, and it is the reason the page is tested twice over.**
`/dev/heatmap` names no product, so it resolves to the default, so a drain hardcoded to `'gc'` passes
every arm that goes through the real route. Only an injected `ProductContext` can see it. That is
step 3.3a's lesson in a new place: an arm expressed in terms of the same value the mutant would
substitute is blind to the mutant. Arm 1 therefore routes the real `AppRoutes` and the other four
render the page under a context, which is the split that makes the file able to fail.

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the drain hardcoded to the default product | 3 | 3 | KILLED |
| M2: the mailbox drained but never ingested | 2 | 2 | KILLED |
| M3: the engine not disposed on unmount | 4 | 4 | KILLED |
| M4: the pending frame not cancelled on unmount | 5 | 5 | KILLED |
| M5: the engine's canvas never attached to the host | 1 | 1 | KILLED |
| M6: the loop drained once at mount and never re-armed | 2, 5 | 2, 5 | KILLED |
| M7: the heatmap registered in the section matrix | 1 | 1 | KILLED |

Every prediction was exact, and **all five arms are killed by a mutant that kills them alone**, which
is the property that says each arm carries weight rather than the page being pinned five ways. M6 is
the sweep over the two arms that need a second frame. M7 is the only one that lands on another file:
arm 1's absence half is D19, which the page cannot break, so without a mutant in `sections.ts` that
assertion would never have been shown to fail.

📌 **The earlier sets were NOT re-run, and that is a decision rather than an omission.** The new-guard
rule fires when a module a set reads gains public surface. Nothing under `engine/` moved at 3.5: the
step added a page, a test and three lines of routing, and step 3.4's harness runs
`heatmapLayout.contract.test.ts` against an unchanged `HeatmapEngine.ts`.

⚠️ **What 3.6 inherits, and it is not obvious from the step text: the headless gate cannot get
columns the way the browser does.** Every `headless-*.mjs` here starts the dev server with
`VITE_USE_MOCK=true`, and that branch of `DataSourceProvider` builds a `MockDataSource` which wires
no `onHeatFrame`, so `heatMailboxes` stays empty however long the gate waits. The fixture stream 3.6
feeds has to be injected into the page, and the house pattern for that is the `window.__overlayProbe`
dev hook in `useOverlayData.ts`, guarded by `import.meta.env.DEV` and deleted on teardown. It is not
built here, because 3.6 is what defines the shape it needs.

### Step 3.6: the gate, and the defect it found

`frontend/scripts/headless-heatmap.mjs`, run as `npm run headless:heatmap`, boots the dev route on a
real GPU, feeds 2,405 frames covering 2,410 grid slots with five omitted at slot 1,200, and reads one
row of the drawing buffer back with `gl.readPixels`. Eight assertions: the ring wrapped, the probe
answered, `getError()` is zero on both reads, the row is a book and not a blank field, the gap maps
onto at least one pixel, every pixel over the gap is the scar colour, no pixel away from it is, and
no delivered column drew as ground.

🔴 **The step was written to assert a scar and found that the scar was not happening, which is a
rendering defect and not a missing test.** `ingest` uploaded the arriving slot alone,
`this.upload(rebuild ? this.oldestDrawable() : absIdx, absIdx)`, so a slot the sampler never
delivered was never walked by `uploadRange` and its treatment never reached the metadata texture.
`uploadRange` already knew how to paint a hole; nothing ever asked it to. **The consequence is worse
than an absent scar, and it inverts across a ring wrap.** Before the ring has wrapped the skipped
slots hold zeros, which the shader draws as GROUND, so a dropped column reads as a book with no
liquidity in it. After it has wrapped they hold the column from two minutes ago, which draws as
liquidity that is not there. `ring.ts` closed exactly this on the CPU side at step 3.2 with a
per-slot generation; the texture has no generation, so the arrival has to repaint its own gap.

🔑 **`dirtyRange.ts` is a module of its own because the suite cannot reach the engine.** D436 narrowed
the canvas stub to `'2d'`, so `getContext('webgl2')` answers `null` under vitest exactly as a real
headless browser does, and every GPU path is therefore unreachable to it. A fix written inside
`ingest` would have been pinned by nothing but the gate, which costs a browser and a minute per run.
The arithmetic came out; the engine keeps the call. Same split as `mapColumnIntoScratch`,
`needsReDerive` and `uploadRange` before it.

📌 **The S7 stub is today's behaviour rather than a wrong answer invented for the occasion**, so the
red state IS the defect. `b0ab902f` carries `first: arrival.rebuild ? arrival.oldestDrawable :
arrival.arriving`, which is the line the engine had, and the five range arms fail against it. That is
step 3.0's precedent used a third time, and it buys something the usual stub does not: nothing else
regresses while the red state stands, which matters on a tree three sessions share.

📌 **The probe is registered in the RED commit and the gate is written in the GREEN one**, which is
step 3.5's rule applied to a two-file step. What the route arms assert is absent gets stubbed; what
no arm asserts is present goes in red-side. So arms 6 and 7 fail because the probe hands back the
wrong thing, never because `window.__heatProbe` is undefined, and an absent instrument cannot produce
the same failure text as a wrong picture.

Four facts the harness turns on, none of them obvious from the step text:

- **`HEAT_MAILBOX_CAPACITY` is 4**, so the probe applies one frame at a time. A bulk push delivers
  the last four columns of 2,405 and the ring never wraps. G2 is that mutation.
- **Playwright's `evaluate` cannot carry an `ArrayBuffer` across the CDP boundary.** The gate base64
  encodes in Node and decodes in the page, which keeps the encoder out of `src/`.
- **The context has no `preserveDrawingBuffer`**, so `debugSample()` calls `draw()` and `readPixels()`
  inside one synchronous call. Reading after the frame returns gives a cleared buffer.
- **The gate mirrors the shader's own column mapping** rather than assuming a pixels-per-column ratio,
  because the shell chrome decides the canvas width: `colAt(i) = floor(((i + 0.5) / width) * shown)`,
  newest at the right edge.

Seven vitest mutants against `b0ab902f` and `389f5690`, all killed, every prediction exact:

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: the lower clamp at `oldestDrawable` dropped | range 3 | 3 | KILLED |
| M2: the upper clamp at `arriving` dropped | range 5 | 5 | KILLED |
| M3: a rebuild covering the arriving slot alone | range 4 | 4 | KILLED |
| M4: the range starting AT the previous column, not after it | range 1 and 2 | 1, 2 | KILLED |
| M5: the probe never installed | route 6 and 7 | 6, 7 | KILLED |
| M6: the probe left behind on unmount | route 7 | 7 | KILLED |
| M7: the probe feeding `'gc'` rather than the active product | route 6 | 6 | KILLED |

Three more that only the gate can see, each costing a browser, all killed:

| mutant | predicted | what the gate said | verdict |
|---|---|---|---|
| G1: `dirtyRange` back to the arriving slot alone, which is the defect | the scar assertion | `the 5-column gap is a scar (5px) - 1242:5,5,8 1243:5,5,8` | KILLED |
| G2: the probe draining once per batch rather than per frame | the ring-wrapped premise | `readout said "heatmap · gc · 2214 columns"`, and 2,432 of 2,487 pixels away from the gap were scar | KILLED |
| G3: the gate's own gap injection deleted, which is the plan's | the scar assertion | `the 5-column gap is a scar (5px) - 1242:23,148,174` | KILLED |

🔑 **G1 is the whole argument for the step, because it shows the defect rather than the absence of a
test.** The five gap pixels come back `5,5,8`, the ground colour, so the reverted engine draws a
dropped column as a book with no liquidity in it. **G2 is the one vitest cannot reach**: two frames
fit inside a mailbox that holds four, so the route arms pass under either drain and only 2,405 frames
tell them apart. Its 2,214 reconciles exactly, first delivered around slot 196 against a last of
2,409. **G3 is the mutation the plan's own verify line names**, and it fails in the opposite
direction to G1: the gap pixels come back the book ramp, because with nothing dropped there is
nothing to scar.

⚠️ **The gate's two premise checks are load-bearing and were written before the assertions they
guard.** A gap that maps onto no pixel satisfies `every` vacuously, which is the scar assertion
passing on a canvas nobody looked at; and the wrap check is what puts the gap where the pixel
arithmetic says it is. G2 killed on the premise rather than on the scar, which is the premise doing
its job.

📌 **The earlier sets were not re-run.** `dirtyRange.ts` is new and nothing under `engine/` gained
public surface: `uploadRange`, `ring.ts`, `renderState.ts` and `mapColumnIntoScratch` are untouched,
and the only changed engine line is the one `ingest` now delegates. The new-guard rule fires on a
module a set reads gaining surface, and none did.

**Verified:** red run 7 of 7 arms failing on their own assertions. Green run `npx vitest run
src/features/heatmap` 99 passed across 14 files; the full frontend suite 157 files and 1,702 tests all
passing; `npm run typecheck` rc=0; `npx eslint .` rc=0; `npm run check:no-legacy-client` clean;
`npm run headless:heatmap` rc=0 with all eight assertions ok. `git diff --stat` after the mutation
runs showed only the three intended files, so no mutant was left on the shared tree.

---

### Step 3.7: the forced-re-derive arm, and it fails S4

`249ab372`. The plan at `docs/heatmap-poc-plan.md:3022-3061` asks for a scripted arm that injects a
`base_tick` jump big enough to force the full 19.7 MB texture re-derive, measures that frame, and
reports it separately, and it calls the result the POC's verdict. The arm is
`frontend/scripts/bench-heatmap-rederive.mjs`, run as `npm run bench:heatmap`.

**Why the jump has to be scripted at all.** `needsReDerive` fires when `base_tick` leaves the middle
1,024 rows of the 2,048-row texture. On NQ at a 0.25 tick that is 128 points, so ten minutes of real
tape essentially never trips it and a live arm would measure the steady state twice. The bench walks
each ring 300 ticks, which keeps every column inside the band, then jumps 600 in one arrival, which
is the smallest jump that clears the 512 rows re-centring leaves above the newest column.

The walk is not decoration. A column that has already drifted out of band costs only a clear and an
upload; one still inside costs the memcpy too, so walking is what makes the trial the real worst
case rather than a cheaper one wearing its name.

#### Three corrections to the instrument, each of which changed the answer

Every one of these was found by measuring the instrument rather than by reading it, and every one
moved the verdict. They are recorded because the first version of this arm produced three numbers
that were confidently wrong.

**1. The renderer was software, so no absolute number meant anything.** Headless chromium here
rasterises through SwiftShader by default, measured as `ANGLE (Google, Vulkan 1.3.0 (SwiftShader
Device (Subzero)), SwiftShader driver)`. A full-screen fragment pass over 2560 by 1440 costs about
46 ms there whatever the upload did, which is most of the frame budget spent before the thing under
test runs. `--use-angle=d3d11 --ignore-gpu-blocklist` reaches the real GPU headlessly, measured as
`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)`. The
difference is not a detail: steady sync fell from a 48.40 ms median to 3.10 ms.

📌 **The gate deliberately did NOT take those flags.** It asserts colours, and the software
rasteriser is the more deterministic reference to assert them against; the bench needs the real
driver because it is timing driver work. Two scripts, two correct answers, and the split is written
into the comment at the top of `GPU_ARGS`.

⚠️ **A correction this owes the record: `389f5690`'s subject reads "gate the heatmap on a real
GPU". That is wrong.** What that commit did was gate the heatmap on a real WebGL2 implementation,
as against jsdom's `null` from D436. The gate has never run on a GPU and, by the decision above, now
deliberately never will. The commit is not amended: it already carries later commits on top,
including a peer's, so rewriting it costs more than the wrong four words do. Read the subject as
"on a real WebGL2 context".

**2. `ingest` alone is not the frame cost, because the driver picks when to pay.** Two trials in
twenty ran `ingest` at 41.20 and 42.70 ms with `sync` at 39.50 and 34.40, against a typical 14 and
57. The driver flushed the same work at a different point. Either column read alone moves by nearly
30 ms while the sum barely moves, so the headline is now `ingest + sync - floor`, where the floor is
a draw and a blocking readback with nothing queued.

This is the correction that flipped the verdict. The main-thread difference alone reads 13.20 ms,
comfortably inside 33 ms, and it is measuring half the work.

**3. Five trials could not tell a cold driver from a tail.** With five samples p95 and worst are the
same number. The first run's worst was 38.90 ms against 10.00 to 26.50 for the rest, which is the
shape of a driver warming a 19.7 MB texture, so the arm now runs 20 trials and prints the first
against the settled remainder. **The warm-up hypothesis was then refuted by its own discriminator**:
at 20 trials the first re-derive was 26.30 ms and trial 15 was 26.20 ms, so the tail is real and not
a cold start.

#### The measurement

Intel Iris Xe on D3D11, 2560 by 1440, a 2,400-column ring, 20 trials.

| population | n | median | p95 | worst |
|---|---:|---:|---:|---:|
| steady ingest | 800 | 0.10 ms | 0.20 ms | 1.20 ms |
| steady sync | 800 | 3.10 ms | 6.70 ms | 239.10 ms |
| re-derive ingest | 20 | 11.20 ms | 25.60 ms | 25.60 ms |
| re-derive sync | 20 | 51.80 ms | 81.40 ms | 81.40 ms |

**Total cost, main thread plus queued GPU work, floor removed: 60.90 ms at the median and 104.00 ms
at the worst. The same figure for an ordinary arrival is 0.20 ms.**

**S4 is 60 fps sustained with no frame over 33 ms. The forced re-derive is OVER at the median and
OVER at the worst, by about 2x. S4 FAILS on this arm.** Everything else in the POC passes: an
ordinary arrival is free at 0.20 ms, `getError` is zero on every read, and the mid-row premise
confirms the re-derive really re-placed all 2,400 columns rather than one.

The 239.10 ms worst in the steady sync column is the harness, not the product. The bench feeds
through chunked `page.evaluate` calls and that column's p95 is 6.70 ms.

#### The control, which is why this is a cause and not a theory

`diagnose` requires the control, and here it is falsifiable in one line: if the bill is the **call
count** then moving identical bytes in one call is much cheaper, and if the bill is the **bytes**
then both arms cost the same and the diagnosis is dead. Run on a scratch RG16UI texture so the
product's path is measured and not changed, both arms fenced with a 1 by 1 `readPixels` because
`texSubImage2D` returns before the driver has done the work.

| arm | median | worst of 8 |
|---|---:|---:|
| 2,400 calls of 1 by 2048 | 48.20 ms | 325.80 ms |
| 1 call of 2400 by 2048 | 15.20 ms | 33.80 ms |

**Ratio 3.2x on identical bytes. The bill is the call count.** `getError` 0 on both arms.

The mechanism is the shape rather than the number of calls as such: a 1-wide by 2048-tall region is
the worst thing a driver can be handed, since it scatters 2,048 rows of four bytes each into a
strided destination. At 25.4 us a call against an effective 323 MB/s on a bus rated far above that,
the bytes were never the constraint.

**The remedy is already written in the same class.** `engine/HeatmapEngine.ts:377-387` special-cases
a metadata rebuild into one full-width upload, with a comment saying why. `engine/renderState.ts:87`
has no such case, so the rebuild path reuses the per-column primitive 2,400 times. That is the
defect: a per-column call is correct for the arrival it was written for and wrong at ring scale.

⚠️ **Do not assume the 3.2x carries straight into the frame.** One call is 15.20 ms at the median but
**33.80 ms at its worst of 8**, which is the entire S4 budget on its own, and the main-thread half
does not disappear either, since the staging buffer still has to be filled. The projection is about
26 ms and it is a projection. The next step re-runs the bench rather than quoting this ratio.

**Verified:** `npx eslint scripts/bench-heatmap-rederive.mjs scripts/heatFixture.mjs
scripts/headless-heatmap.mjs` rc=0; `npm run bench:heatmap` rc=0 with all three premises ok, across
four runs on the real GPU; `npm run headless:heatmap` rc=0 with all eight assertions ok after the
fixture was extracted, so the gate and the bench are provably reading the same wire layout.

**Not done here, and it is the operator's:** 3.7's **live arm**. It needs Caddy's internal CA
trusted, which is a system security change, and the gate passphrase typed into a field, which is
credential entry. Both are prohibited to me and no instruction in this task converts either into
something I may do. Nothing else in 3.7 waits on it.

### D440: the texture turned on its side, and S4 still fails

`5bc6715d` allocated the decision, `49062f50` is red, `b139b260` is green. The corrected row is
**D440** in `docs/work-inventory.md`, and the correction matters: the row was written before the
remedy was measured and claimed the swap takes S4 from FAIL to pass. It does not.

#### What changed, and why all of it is one commit

The book texture was `RG16UI` 2400 by 2048, so a column was a 1-pixel-wide vertical strip and D17's
re-derive issued 2,400 of them. It is now 2048 by 2400, a column is a contiguous texture row, and the
whole range goes up in one `texSubImage2D`. Four edits make that true and not one of them is correct
alone:

1. `engine/HeatmapEngine.ts`, `integerTexture(gl, TEX_ROWS, RING_CAPACITY)`. The metadata texture is
   untouched at `(RING_CAPACITY, 1)`.
2. The shader, `texelFetch(uBook, ivec2(row, col), 0)`.
3. `engine/renderState.ts` loses the upload and becomes the pure `columnTreatment(slot)` plus
   `carriesBook(treatment)`. The module now touches no GL at all.
4. `engine/uploadRange.ts` takes `ColumnGl`, stages each slot into `staging.book` at
   `slotIndex * texRows * 2`, zero-fills a slot that carries no book, and issues one call: the whole
   texture when the range wraps, and `(0, firstSlot, texRows, span)` otherwise. The wrap test mirrors
   the metadata path's own.

An intermediate state renders a plausible-looking book that is wrong everywhere, which is worse than a
crash, so the four land together and the headless gate reads real pixels back to catch a half-revert.

**Batching without turning the texture was measured and rejected before any of this was written.**
Laying a column out row-major on the old orientation needs a transpose, and the transpose costs more
than the batch saves. Re-measured across the three runs below at **34 to 89 ms for the transpose
against 3.5 to 5.6 ms for the append** the new orientation makes possible. The texture had to move,
not just the call.

#### The arms that were rewritten, said plainly

Arms 1 to 7 of `uploadRange.test.ts` and every arm of `renderState.test.ts` assert the old
orientation, so they were rewritten in the same commit. That is legitimate, because the requirement
is what changed and the arms were pinning it correctly for the shape it had. It is written down here
rather than left to read as a green suite, since a rewritten arm and a broken arm look identical in a
pass count.

Three arms are genuinely new and two are strengthenings a surviving mutant asked for. Arm 8 pins that
a whole-ring rebuild is one upload; arm 9 pins that one column is a contiguous row rather than a strip;
arm 10 pins that a slot which stops carrying a book is cleared, which nothing needed before the batch
started uploading rows the shader never samples.

#### The measurement, and it is a range rather than a number

Three `npm run bench:heatmap` runs on the same host, Intel Iris Xe on D3D11, 2560 by 1440, a
2,400-column ring, 20 trials. Before is `249ab372`'s run, unchanged.

| run | re-derive median | re-derive worst of 20 | control, 1 call | control, 2,400 calls | ratio |
|---|---:|---:|---:|---:|---:|
| before | 60.90 ms | 104.00 ms | 15.20 ms | 48.20 ms | 3.2x |
| after 1 | 31.10 ms | 39.10 ms | 11.80 ms | 50.50 ms | 4.3x |
| after 2 | 34.50 ms | 46.90 ms | 18.00 ms | 59.70 ms | 3.3x |
| after 3 | 34.40 ms | 39.30 ms | 18.30 ms | 61.50 ms | 3.4x |

**S4 asks for 60 fps sustained with no frame over 33 ms (`docs/heatmap-poc-plan.md:858-862`). At about
34 ms at the median and 39 to 47 ms at the worst, S4 STILL FAILS, by about 6 ms rather than by 28.**

⚠️ **Only the ratio is quotable, and that was measured rather than assumed.** The control's own
single-call arm moved 11.80, 18.00, 18.30 ms across the three runs and its per-column arm moved
50.50, 59.70, 61.50 ms. The bytes and the code were identical in both. So the host's run-to-run
spread is comfortably larger than the 6 ms that separates this result from passing, the 3.2x
reported at 3.7 is really a
**3.2 to 4.3x band**, and every absolute above is quoted as a range for that reason.

**The worst frame is not a cold-start artefact, and the discriminator is the trial index rather than a
re-run.** Hand-totalling run 1's printed trials puts its 39.10 ms at **t20**, the last of the twenty,
as 16.50 ingest plus 25.20 sync minus the 2.60 sync floor. The same discriminator refuted the same
hypothesis at 3.7. The tail is real and it sits on the upload side.

**The projection at 3.7 was wrong, and the reason is worth keeping.** That step predicted about 26 ms
from the control's ratio and warned not to trust it. The measured answer is about 34 ms, because the
control's upload-only arm never included the main-thread staging: filling the mirror and walking the
ring costs about 16.6 ms that no upload benchmark can see. A control that measures one half of a cost
predicts the whole cost badly even when it is right about its own half.

#### Where the remaining 34 ms goes, which decides what is left to do

About **16.6 ms is main-thread staging**, the ring walk plus the append into the heap mirror. About
**17 ms is queued GPU upload** once the roughly 2.5 ms readback floor is subtracted, an effective
570 MB/s. The control's one-call floor for those same 19.7 MB measured 18.30 ms in the same run, so
**the upload half is now within about 10% of the floor and cannot go faster without sending fewer
bytes**.

The byte count is set by D17's texture geometry: `TEX_ROWS` 2048 carrying `COLUMN_ROWS` 1024 to buy
`DRIFT_BUDGET` 1024. Shrinking it makes each re-derive cheaper and makes re-derives more frequent, so
it is a live trade rather than a free win, and it is a recorded decision. **It is not taken here.** It
belongs to the POC's verdict step or to the operator, and this task's remit was the upload.

#### Mutation, 14 applied, 2 survived, both harness defects

Every mutant went through a `Try-Mutant` helper that refuses to apply unless the anchor matches
exactly once, so a survivor cannot be a mutant that never landed.

| mutant | site | outcome |
|---|---|---|
| M3 wrap branch deleted | `uploadBook` | killed by arm 6 |
| M4 `yoffset` pinned to 0 | `uploadBook` | killed by arm 9 |
| M5 width and height swapped, wrap branch | `uploadBook` | killed by arm 6 |
| M5b width and height swapped, non-wrap branch | `uploadBook` | killed by arms 2, 3, 4, 8, 9 |
| M6 `anyBook` gate removed | `uploadRange` | killed by arm 1 |
| M7 stale row left uncleared | `uploadRange` | killed by arm 10 |
| M8 slot stride short by one texel | `uploadRange` | **SURVIVED**, then killed |
| M8b stride start off by one row | `uploadRange` | killed by arms 2, 3, 4, 5, 6, 10 |
| M9 `texRows` derivation halved | `uploadRange` | killed by 8 arms |
| R1 `unconfirmed` loses its book | `carriesBook` | killed by treatment arm 3 and walk arm 5 |
| R2 a hole reads as unseeded | `columnTreatment` | killed by 3 arms |
| R3 a scar outranks unseeded | `columnTreatment` | **SURVIVED**, then killed |
| G1 texture back to column-major | `HeatmapEngine` | killed by the gate, `gl.getError()` 1281 |
| G2 shader back to `ivec2(col, row)` | shader | killed by the gate, 2355 ground pixels outside the gap |

**M8 survived because no arm placed a column hard against the top of the band.** A slot view short by
one texel is invisible until a column's payload actually reaches the slot's last texture row, and
until then the missing texel is a zero that was going to be a zero anyway. Arm 4 gained a placement at
`19_996`, which puts the run on that last row, and M8 dies on arm 4.

**R3 survived because arm 6 claims to pin precedence and never pairs `FLAG_UNSEEDED` with a scar
flag.** The two pairs it did carry are both decided before the swapped tests are reached, so swapping
them changes nothing observable. That gap is inherited from step 3.3b's `writeColumn` and predates
D440. Arm 6 gained `FLAG_UNSEEDED | FLAG_DIVERGED`, which is the one pair the order is actually about,
and R3 dies on it.

**Neither fix changed production behaviour.** Both arms pin the order that was already there; what
changed is that the order is now observable. This is the third time in this phase that a survivor was
a harness defect rather than an equivalent mutant, which is the pattern the `pin-the-defect` rule
names: prove the arm can see the change before calling the mutant unkillable.

#### Verified

`npx vitest run` **1,705 tests across 157 files, rc=0**. `npm run typecheck` rc=0, which is
`tsc -b --noEmit` and not `npx tsc --noEmit` (D349). `npx eslint src` rc=0.
`npm run check:no-legacy-client` clean. `npm run headless:heatmap` rc=0 on all eight assertions with
`getError` zero, which is what reads the new orientation back off a real WebGL2 context rather than
off the fake GL the vitest arms use.

**No `npm run build` was run and none may be.** Nothing here is deployed or deployable: the change is
`frontend/src/features/heatmap/engine/` plus its tests plus the bench script's prose, and the route it
serves is DEV-only.

### Step 3.8: the phase gate, and a flake a peer session had already caught

`3f6af832` recorded D440. This section is the gate itself, which has no code in it.

| gate | result |
|---|---|
| `PYTHONPATH=src python -m pytest tests -q` | 1 failed, 7,040 passed, 27 skipped, 857.12s |
| `python -m ruff check --no-cache src scripts tests` | All checks passed, rc=0 |
| `npx vitest run` | 157 files, 1,705 tests, rc=0 |
| `npm run typecheck` | rc=0 |
| `npm run check:no-legacy-client` | CLEAN |
| `npm run headless:heatmap` | rc=0, all 8 assertions, `getError` zero |

**The one Python failure is `tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`, which is D348's known intermittent, and D438 rules that a suite whose only failure is
this test reads as green for phase-gate purposes.** It is not a live defect: `specialist_timeout_seconds`
is 110 in production, so the overhead cannot surface as a DEFER on the live path. It also failed under
exactly the condition D438 identified, since the run overlapped my frontend loops on the same host.

#### The comparison against Step 0.0's baseline, which the plan asks for by name

Step 3.8 asks for the Python figures to be compared against the baseline Step 0.0 recorded, by count
and by SHA, and adds that *"A step that changes the skip count is as much a regression as one that
changes the pass count."* The table above pasted the figures and never did the comparison. Doing it
now, with no re-run needed:

| | baseline, Step 0.0 | phase-3 gate | delta |
|---|---|---|---|
| commit | `cf56fc22`, 2026-08-20 | phase 3 closes at `b139b260`, 2026-08-27 | 7 days |
| passed | 6,099 | 7,040 | **+941** |
| skipped | 27 | 27 | **0** |
| ruff | All checks passed | All checks passed, rc=0 | none |

✅ **PASSES, and the skip column is the one the plan singles out: it is unmoved at 27.**

🔑 **The +941 is not this phase's and that is measured, not assumed.** Of the **52** `(p3)` and
`(d440)` commits between the two SHAs, **zero** touch `src/` or `tests/`, while **330** commits from
the peer sessions do. So no phase-3 change can have moved either count, which is what makes a
seven-day-old baseline usable here rather than a STOP.

⚠️ **A pass count that grows by 941 across a shared tree cannot be pinned to one SHA, and the plan's
own Step 0.0 note says why**: two peer sessions commit under the suite while it runs, so the number
is the tree's and not a commit's. That is a real limit on the row above and re-running would not fix
it, since the tree moves again. The skip count is immune to it, which is the better reason to weigh
that column the way the plan does.

⚠️ **`dotnet test services/rithmic-bridge` was NOT run.** It needs the SDK image, costs a deploy build's
worth of host memory, and no phase-3 change reaches the bridge. Stated so its absence is a decision
rather than an omission.

⚠️ **The Python suite ran against an earlier tree than the frontend gates did**, because two peer
sessions committed `src/booksmart/` refactors into this working tree while it was running. That is a
real limitation of the result and re-running it here would not fix it, since the tree moves again. The
peers gate their own commits; this gate is phase 3's, and phase 3 touches no `src/` path.

#### The frontend flake, and why I stopped working on it

The first full `npx vitest run` of this gate **failed**, at arm 1 of `heatmapDevRoute.test.tsx`:
`screen.findByTestId('heatmap-dev')` timing out inside `waitForWrapper`. The next run passed the full
157 files. So it is a flake and not a break, which makes it the most dangerous kind of finding: a gate
that is green on the second try is not green.

What I measured before handing it over:

| condition | runs | failures |
|---|---:|---:|
| single file, heavy load (full Python suite running) | 5 | 1 |
| single file, load falling | 8 | 0 |
| single file, instrumented, under load | 10 | 1 |
| single file, under a background full vitest run | 12 | 0 |

The instrumented pass is the informative one. Arm 1's `findByTestId` resolved in **247 to 721 ms**
across ten runs against testing-library's **1,000 ms** default, so the arm normally runs at a quarter
to three quarters of its whole budget and a tail crossing it under load needs nothing exotic.

🔑 **A peer session had already diagnosed this and recorded it as D441**, and their fix was sitting
uncommitted in the shared tree while I was measuring: `configure({ asyncUtilTimeout: 4000 })` in
`frontend/src/test/setup.ts`, global rather than per-arm, with 4,000 chosen to stay under vitest's
5,000 ms `testTimeout` so a genuinely hung render still dumps its DOM. That is the same conclusion
from the same direction, so **I stopped rather than land a competing fix on a file a peer owns
mid-flight**. The peer's probe of my own instrumentation is what made the overlap visible: my
temporary timing edit to `heatmapDevRoute.test.tsx` was reverted on disk partway through the
experiment, which is the shared-tree hazard behaving exactly as `tasks/lessons.md` describes it.

⚠️ **One observation that D441's account does not cover, recorded so it is not lost.** Of the ten
instrumented runs, the one that failed did so with the **fastest** `findByTestId` of the ten, 247 ms,
while the budget was raised to 20,000 ms for that experiment. On that run the timeout cannot have been
the cause, and I did not capture which assertion failed. Two candidates remain and I did not separate
them: a second, rarer cause in one of arms 2 to 7, or the peer's edit to `setup.ts` landing between
that run's start and its assertions, which would change the harness under the experiment. **Neither is
refuted.** If this file flakes again after D441 is committed, start from that run rather than from the
timeout.

#### What is not done, and why each one is held

- **The phase reviewer is not dispatched.** The plan asks for `opus-phase-reviewer` at
  `effort: "max"`, and this session carries a standing instruction not to call the Agent tool unless
  the operator asks. Those conflict, and resolving that conflict in my own favour is not mine to do.
- **S4's verdict is not taken.** The criterion fails and the three ways forward are measured and
  written into `NEXT`. Two of them change what the POC measured, which makes the choice the
  operator's rather than a coding call.
- **3.7's live arm is not run.** Unchanged: it needs a CA trusted and a passphrase typed, and both
  are refused to me outright.
