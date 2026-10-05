# Priority order of the open plans, week of 2026-09-28

- **ORDER REPLACED 2026-10-04** by the operator (`tasks/operator-rulings.md`, 2026-10-04): (1) the
  heatmap, smooth and clean on all three products, NQ's patchiness first; (2) why large trades on ES
  and NQ show for a few hours and stop; (3) the volume profile go-live, after a discussion; (4) the
  intel redesign, after a discussion. Items 3 and 4 each open in their own terminal session. The
  rows below keep their state and no longer set the order. **Item 4 is carried by session
  `booksmart-terminal-e3`**, ruled the same day (same register, "the intel redesign gets its own
  session, and it is fresh work"). Its log is `tasks/intel-redesign-2026-10-04.md`. By the ruling of 2026-10-05 ("the signal removal has its go"), that session carries part 1, taking signals out of the terminal, and the operator plans part 2, the redesign, in a different session.
  **Part 2 is carried by session `booksmart-terminal-dd`** since 2026-10-05 (same register, "the
  intel redesign is carried in its own session, and it opens with a mockup"). Its log is
  `tasks/intel-redesign-part2-2026-10-05.md`.

- **STATUS:** delivered 2026-09-25 at `dd78cce2`, and revised the same day: the operator went with my
  recommendation on every open decision, and implementation moved to Cline. The order is a
  recommendation of mine (D298). Nothing here starts work: every row that builds product code still
  needs its own go in words (ruling 2026-09-22). The edge-confirmation script is the one row that
  doesn't, because it's read-only.
- **WORK STARTED 2026-09-26** on the operator's go ("start on implementing the first thing on the
  list", `tasks/operator-rulings.md`, 2026-09-26). Later rows start on the same words in list
  order; that reading is mine (D298). **Target since 2026-09-27 at about 05:15Z: every row done
  within 24 hours**, by about 2026-09-28T05:15Z ("i want these plans all done in 24 hours",
  `tasks/operator-rulings.md`, 2026-09-27), with rows 1, 2, and 7 deployed before the Globex
  reopen, Sunday 2026-09-27 at 22:00Z. Each row's own STATUS carries its detail. **State on
  2026-09-27, at 17:38Z, with the 19:09:27Z additions marked:**
  - Batch 1, rows 1 (P1 and P2), 2 and 7, is deployed and live since 05:29:01Z
    (`tasks/deploy-batch-2026-09-27.md`); its after-open checks wait for the 22:00Z open.
  - Batch 2, rows 1 (P3), 3, 4, 5 and 6, is fixed and gated on `batch-0927b` at `bb08f13e`
    (migration 0048). Its deploy waits for your go in words (`tasks/deploy-batch2-2026-09-27.md`).
  - Batch 3, rows 8 to 11, is merged on `batch-0927c` at `db67d85d`, cut from batch 2's head so
    one image carries both. Its gates pass, and its review says ship after fixes
    (`docs/deploy-batch3-2026-09-27-review.md`). The test-only fixes are running; row 11's widened
    resting flags need your call (`tasks/deploy-batch3-2026-09-27.md`). Row 8's emission floor
    count and the R3b note's wording come to you with that deploy; your "noted" of about 15:53Z
    ruled neither.
  - Row 14 (BOOK-1 route A): its plan is being written (`tasks/book1-screen-2026-09-24.md`).
    **19:09Z:** the first planner died on an API rate limit with notes W1 to W50 on disk; a fresh
    `opus-planner-xhigh` continues `tasks/book1-route-a-plan-2026-09-27.md` from those notes,
    reading HEAD `4a288320`; it writes that file only and doesn't commit. Shows what it left: the
    file's STATUS line.
  - Row 16 (VP upgrade): layer 1 is done and its full suite is green; layer 2's L2a is done, and
    L2b and L2c are running in parallel (`tasks/vp-upgrade-implementation-2026-09-22.md`).
    **19:09Z:** legs L2a, L2b, L2c and L2e are done. The parity phase found two defects in L2e's
    script before any verdict (a crash, and minutes out of order); a fix leg comes next, as that
    plan's NEXT states. **19:24Z: STOPPED for you.** The fix leg's defects are pinned, and the real
    parity run fails on NQ (recall 0.847, precision 0.809, against 0.90), so by the plan's rule no
    fit runs (that plan's OPEN item 5).
  - Row 17 (candlestick specialist): package A is done and gated at `21d67961`; package B is next
    (`tasks/candlestick-specialist-plan.md`). **19:09Z:** package B's leg stopped correctly at B3
    on a parity total the plan missed (`0/6` to `0/7`); a resume leg on Space Bunny runs B3 to B7
    from `f7fcf237` (`BRIEF-B-resume.md`, log `<scratchpad>\cs-b2-leg.log`). Shows what it left:
    `git -C ..\booksmart-candles log --oneline f7fcf237..HEAD`. **19:31Z:** B3 to B7 are done
    and B8's mutants, wording check and diff read pass; its full suite found one missed roster pin
    (a test counting six specialists), which a small leg is moving to seven. Then PC.
  - Row 15, the walk-forward tuner, joined the list at your word at about 05:20Z; its position is
    mine. **It's complete** (11:01Z): merged `021ccab2`, run once `acdcf82a`, recorded `f8d06ee1`.
    It passed nothing, so no arm goes to the holdout.
  - Row 18, Tower, moved to last place by your ruling of about 05:20Z. **Unpaused by your ruling of
    about 17:38Z** ("you can do it last"): this session resumes it from its port log's NEXT
    (`tasks/tower-port-2026-09-27.md`) once rows 14, 16 and 17 are done.
  - **Rows 12 and 13 leave this session's run, by your ruling of about 09:56Z**
    (`tasks/operator-rulings.md`): row 12, the replay view, is on hold for planning and for
    implementation, and row 13, the edge confirmation round, is run by another session. Neither
    counts toward this list's 24 hours.
  - **State at 2026-09-28T05:19Z, the 24-hour target's end.** Batch 1's after-open checks all
    pass; D592's proof recreate was refused to this session by the classifier and is yours to run
    (`tasks/deploy-batch-2026-09-27.md`). Batches 2 and 3 wait for your go in words on one deploy.
    Row 14's plan is complete and simulated (`ALL OK`, 05:21:25Z) and waits for your answers to
    Q1 to Q3 and a go in words (`tasks/book1-route-a-plan-2026-09-27.md`). Row 16 is stopped for you. Row
    17's review fixes are done and verified at `987e98a8`; its F1 and F2 and S3's go are yours.
    Row 18, Tower: its one fix brief is being written by a planner (`tasks/tower-port-2026-09-27.md`).
  - **CLOSED OUT 2026-09-28T06:06:43Z, by your ruling** ("the new week has started lets close
    weekend work out", `tasks/operator-rulings.md`, 2026-09-28). Nothing runs: no agent, leg or
    background job. Row 14's Q1 to Q3 and row 17's F1 and F2 are ruled (my recommendations taken;
    F1 is D614), so both rows are finished and wait only on a go in words. Row 18, Tower, is
    PAUSED for the week with the U18 planner's notes committed (`67efbafb`). The `bs-cs-verify`
    worktree is removed; `bs-vp-l2c` and `bs-vp-verify` stay while row 16 is open.
  - **GO 2026-09-28 at about 06:23Z on items 1 to 5 below, by your ruling**
    (`tasks/operator-rulings.md`, 2026-09-28: "run items 1-5 from whats waiting on me ill give
    permissions for 2 in a minute"). The same message ruled that nothing ships in shadow mode, so
    ES and NQ gates go live with the batch 2 and 3 deploy (D615), and archetype construction's
    enforce joins as row 19. Row 14's build is D616.
  - **State at 2026-09-28T07:15:48Z.** Items 1, 2 and 4 are done. Batches 2 and 3 (rows 1 P3, 3,
    4, 5, 6, 8, 9 and 10; row 11 held), row 17's S3 and D615 are live from one `deploy.ps1` at
    `c21295ed` (image 07:04:52Z, exit 0, alembic `0048`, no restarts;
    `tasks/deploy-2026-09-28.md`). ES and NQ resolve `enforce` in-process. D592 is proven by a
    GC-only recreate (`c4ecb3e3`). The per-row post-deploy checks run read-only, and row 17's S4
    reads at 07:35Z or later. Row 14's leg has all twelve commits and is running its last
    mutants; row 16's NQ diagnosis is running.
  - **CLOSED OFF 2026-09-28T07:56:55Z, by your ruling of about 07:25Z** ("dedicate our remaining
    efforts to whats essential then deploy everything and close off the weekend work",
    `tasks/operator-rulings.md`). Items 1 to 5 are done. Row 17 is complete (S4 passed, `67f2540c`).
    Row 14 is live on all three products from a second `deploy.ps1` at `92f43d33` (image
    07:50:30Z, exit 0, alembic `0048`, no restarts), with its review fixes (F1, F3, F4) and the
    UOA snapshot fix found by the post-deploy checks (D618); its F2 and F5 are deferred under the
    same ruling (`tasks/book1-route-a-plan-2026-09-27.md`). Row 16 is parked: NQ's live feed queue
    overflowed in 41.0% of its live minutes, and whether parity excludes those spans is yours
    (`tasks/vp-upgrade-implementation-2026-09-22.md`, OPEN item 5).
- **NEXT (2026-09-28T09:14Z; before that 08:58Z):** nothing runs. On return, row 20, the heatmap's
  grey bands (HC1b stage 3), is a priority by your ruling of 09:14Z. Row 11 is LIVE with D619's signal-floor fix on the
  two flags, deployed from `955255f5` (image Created 08:52:45Z; `tasks/deploy-batch3-2026-09-27.md`).
  Waiting on you: row 16's parity exclusion (my recommendation, D298: take it, and treat NQ's
  overflow as its own defect); batch 3's row 8 floor count and the R3b note's wording;
  row 18, Tower, stays paused; row 19, construction enforce, is queued (D615). Read-only and due
  today: D594's step 5.5 after 16:00Z, row 14's cash-open install at 13:30Z, and the post-deploy
  items not yet observable, whose queries are in `tasks/deploy-2026-09-28-postchecks.md`.
- **Earlier NEXT (2026-09-28T06:43:11Z, the commit that recorded it; first typed as 06:40Z):** items 1 to 5 run in this session. Batches 2 and 3 and row 17's S3
  ship as one deploy from an integration branch cut from main (`batch-0927c-no11` plus
  `candles-specialist`, the ES and NQ flip, and O9's frontend pair), and that deploy's GC recreate
  serves as D592's proof. Row 14's build runs in `..\booksmart-failed-auction`, then its review and
  its own deploy. Row 16's NQ parity failure goes to a diagnosis first. Each row's own NEXT carries
  its dispatch. Row 18 stays paused.
- **Earlier NEXT (06:06:43Z):** nothing runs until you say. Each of these waits on you:
  1. **Batches 2 and 3, one deploy** (`batch-0927c-no11`): a go in words
     (`tasks/deploy-batch3-2026-09-27.md`).
  2. **D592's proof recreate**: yours to run, with `--force-recreate`
     (`tasks/plan-shutdown-feed-order-2026-09-22.md`); the classifier refused it to this session.
  3. **Row 14, route A's build**: a go in words (`tasks/book1-route-a-plan-2026-09-27.md`).
  4. **Row 17, candles S3** (merge, O9's frontend pair, `deploy.ps1`): a go in words
     (`tasks/candlestick-specialist-plan.md`).
  5. **Row 16, the NQ parity failure**: what follows it; I have made no recommendation
     (`tasks/vp-upgrade-implementation-2026-09-22.md`, OPEN item 5).
  6. **Row 18, Tower**: your word to resume, then the port log's NEXT; P6's three held-back items
     are open there with my recommendation.
  The one read-only item that needs no go: D594's step 5.5, once RTH has run to 16:00Z on
  2026-09-28 (`tasks/plan-bbo-sampling-2026-09-22.md`).
  Earlier text (05:19Z): Tower's brief, its dry run and its leg (the port log's NEXT);
  beside it, your answers on row 17's F1 and F2, D592's recreate, and the batch 2 and 3 deploy.
  Earlier text: batch 3's review, then one deploy question to you for batches 2 and 3 together, as
  the NEXT of `tasks/deploy-batch3-2026-09-27.md` states it; beside it, the running legs of rows
  14, 16 and 17, as each row's own NEXT states it.
- **Implementer since 2026-09-28, about 06:58Z:** Gemini 3.8 Flash at `high` through Cline, for
  implementation and fixes, by your ruling for the work still open (`tasks/operator-rulings.md`):
  `cline -c <worktree> -m cline-free/gemini-3.8-flash --thinking high --auto-approve true "<one line
  pointing at the brief>"`. A leg's commands cap at 30,000 ms again. Route A's leg, running when the
  ruling came, finishes on Space Bunny (opencode Zen, max), the route since 2026-09-26, about 20:18Z.
- **Rulings it serves:** `tasks/operator-rulings.md`, 2026-09-25: "the week's priority is
  discretionary profitability", "the priority list's open decisions go with my recommendations", and
  "implementation runs on Cline with `deepseek-v4.1-flash`".
- **Source:** the in-flight sweep `tasks/tower-inflight-2026-09-25.md` (sections 3, 4.1, 4.4 and 6)
  plus the STATUS blocks of the plan files named below. Every figure is **observed** in the plan the
  row names unless marked. Size is my estimate from each plan's deliverables.

## The implementer route

- **opencode Go refused on 2026-09-25 at 16:56Z** with `Insufficient account funds`. The operator
  then ruled Cline with DeepSeek V4.1 Flash:
  `cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "<one line>"`.
- **Cline legs have run here since 2026-09-26**: the first screen's phases 1 to 5
  (`tasks/first-screen-2026-09-25.md`). So the probe this line once asked of you isn't needed. If
  the Claude Code classifier refuses one of my dispatches, the command comes to you.
- **Cline stops any command its leg starts at 30 s**, where opencode allowed 120 s. The finished
  plans below were written for 120 s, so each one's commands are checked against 30 s at dispatch.
  The two planners still running, Tower's and the first screen's, were given the 30 s cap and the
  Cline command on 2026-09-25 by the sessions that run them; Tower's design file names Cline since
  `934c4a12`.
- **No retention or training terms were found for the `cline-free` tier.** Go's zero-day retention
  covered opencode Go only.

## How it is ordered

1. A wrong or late read costs on every trade, so data freshness and correctness come first.
2. Then what makes the tools you use now easier to read.
3. Then new setups and edge research, which can't be built and measured inside one week. The
   signal side has no measured edge yet (edge screen round two: 15 discovery passes, 0 promoted), so
   a change to the signal stack ranks below a change to the data under your own reads.

## The order

| # | Plan | Kind | What changes for you | Why this position | Decided 2026-09-25 (my recommendation, taken) | Still needs from you | Size | Takes effect on |
|---|---|---|---|---|---|---|---|---|
| 1 | D581 and the ledger filing direction: `tasks/ba-vote-off-2026-09-22.md`; the fix is `tasks/tower-autodesk-2026-09-23.md` 2.11 row 19 | Correctness | The bias ledger stops filing a confirmed absorption for the absorbed side and a held level for the trend it held against; BREAK_ACCEPT filing returns (option a) | Production has run arm (b) since 09-23 09:48Z without a decision, and (b) scored -0.30 T3 (z -3.0) against (a)'s -0.01 in replay. The wrong-side filing feeds the bias you read every cycle. One replay scores both, and both fixes are small | C1 (a) and Q1 no. The filing fix ships with (a) if the replay scores the pair at or above (a) alone, and comes back to you if not | A go, after the replay (the replay itself needs none) | S | (a): the template key at the next process start (a `config/` deploy, ordering check first), or a rebuild. Filing fix: a rebuild |
| 2 | Feed lag, D592 and D594: `tasks/plan-shutdown-feed-order-2026-09-22.md`, `tasks/plan-bbo-sampling-2026-09-22.md` | Stability | A restart stops leaving the old process's option subscriptions on the bridge; the recorder keeps every BBO price change but only one size-only row a second | The slow platform of 09-22 was feed lag. One census found 269 orphaned GC option symbols carrying about 141 of 425 option msg/s (cleared by hand on 09-23). Both plans are small. The lag's state after 09-23 isn't recorded, so re-run `tasks/feed-latency-runbook.md` at Monday's RTH peak alongside (read-only) | Nothing was open. Dating the contracts is mine, at dispatch | A go | S + S | D592: a rebuild. D594: a rebuild, then `RECORDER_BBO_SIZE_SAMPLE_MS` in compose and a recreate |
| 3 | Feed-age emission gate: prompt refresh A6 (`tasks/ai-prompt-refresh-2026-09-06.md`) and plan-geometry escalation 4 (`tasks/plan-geometry-2026-09-22.md`) | Stability | No signal emits while the bridge's feed is stale | 11 signals went out while the bridge feed was 140 to 2,484 s stale. The gate that ships reads the Python-side tick age, which read 0.01 to 0.2 s while the tape ran late (08-31). You ruled A6 first on 09-07; no plan was written | 60 s on the bridge's `feed_age_seconds`. It would have held back 32 of 141 month-to-date signals: all 11 born-decided ones and 21 that were fine | Nothing before its plan (`opus-planner`, high); a go after it | S to M | A rebuild |
| 4 | Options fixes, package A: `tasks/options-fixes-a-2026-09-18.md` | Correctness | GC option roots map to their underlying future from the calendar, and a missing monthly root reports degraded instead of passing silently; OTM gets its own label; the zero-gamma marker sits on the right ladder row; times read in Harare time | A1 feeds GC's options regime and walls, the levels a gold read leans on most. Plan complete at revision 3 after two review rounds | Nothing was open. Dating the contract is mine, at dispatch | A go | M | A deploy (image and frontend) |
| 5 | Options fixes, package B: `tasks/options-fixes-b-2026-09-19.md` | Correctness | DTE counts trading days; P/C shows a dash, not a false 1.00; an empty 0DTE bucket shows its reason instead of gauges built on nothing; two dead labels go; NET GEX shows its change; the GEX weighting moves total GEX, the regime, and the walls on all three products | Stops the options card showing numbers with nothing under them. Behind A because it is larger and carries migration 0048. Ship A and B in one deploy | The eight choices in its "Read this first" stand, the absolute-dollar severity ladder (D-B5b/c) included | A go | M to L | A deploy with a migration |
| 6 | Plan geometry: `tasks/plan-geometry-2026-09-22.md` | Correctness | The stop floor becomes max(0.5 x ATR, min T1 ticks), so it never fails open; stops get wider and more signals emit | If you take a signal's levels as your plan, a stop that fails open loses on a correct read. Frozen and ready. Below the data rows because the signals have no measured edge yet | Wider stops accepted: size from the stop so a loss stays 1R | A go | M | A rebuild |
| 7 | Panel unblind: `tasks/panel-unblind-2026-09-22.md` | Stability | The flow panel says STALE_CLOCK instead of WARMING when its clock is stale; the 24h digest names each degraded class | Tells you when the flow read is blind rather than starting up. No vote or emission change. Frozen and small | Nothing was open | A go | S | A rebuild |
| 8 | Divergence gate: `tasks/divergence-gate-2026-09-22.md` | Signal quality | A continuation whose delta disagrees with price (5m to 1h) emits one conviction tier lower | Stops the platform overstating conviction where flow disagrees. Ready and frozen, but its support is a replay count (panels flagged move from 2 of 31 toward 16), not a measured edge | Nothing was open | A go | S to M | A rebuild |
| 9 | Placement path: `tasks/placement-path-parse-plan.md`, with the tracker-intra-second F1 fix | Usability | Mech cards show their Placement section, and a signal's path moves from PENDING_ENTRY to ACTIVE or TERMINAL within 60 minutes | You see on the card whether the entry filled and how it resolved, and PERF gets a mech population. It doesn't change what you read before entry | Nothing was open | A go (never dispatched) | M | A rebuild |
| 10 | Range presets in market time: `tasks/range-presets-market-time-2026-09-21.md` | Usability | Every date-range preset counts sessions (1, 3, 5, 21, 63) and ends at the last close | Review screens stop counting closed hours as a day. No effect on live reads; 11 files import the picker | D-RP1 to D-RP3: presets count sessions, `1M` clamps to the 30 days the SVI and Delta detail pickers keep, and presets grey out until HELLO lands | A go | M | A deploy (frontend and HELLO) |
| 11 | Resting column window and cap: `tasks/resting-column-window-and-cap-plan.md` | Usability | Retires the resting column's display cap and window as selectors | A one-function change to the order-book column you read live; planned 08-31 and never built | The gear default is (a), 0: the whole book draws on first load, and you dial the gear up once per product | A go | S | A rebuild |
| 20 | Heatmap continuity, HC1b stage 3: `tasks/heatmap-continuity-2026-09-07.md` (HC1b, at the end); D529, D531, D534 (added 2026-09-28) | Usability | The heatmap stops drawing grey vertical bands where the book briefly disagreed with the BBO, and reads as one continuous surface at every zoom | A priority for the return by your ruling of 2026-09-28: smooth and continuous matters more than exact accuracy, because the heatmap is one tool among several. Stage 1 (`f29cf000`, the rollup) and stage 2 (`14a5c624`, the diverged fraction in `get_byte(frame, 37)`) are live; stage 3, the renderer's dim, isn't built, so every `FLAG_DIVERGED` column still draws at 0.45 | Stage 3 is a priority; you question whether the diverged dim is needed at all | Whether to drop the dim or keep it past a threshold `f` (my recommendation at pickup, after reading stage 2's byte-37 distribution, and after checking what else reads the flag, such as the hover contract); whether O11's unconfirmed grey (D534, about 21% of NQ columns) gets the same treatment, which D534 frames as a data-integrity diagnosis; then a go | S to M (not measured) | A frontend deploy if only the renderer changes; a rebuild if the sampler stops setting the flag |
| 12 | Replay view, route A's recording half: `tasks/replay-view-2026-09-25.md` | Usability | An "as of T" view fills the four panels that are broadcast and never stored: COB, REGIME, the intraday volume profile and the GEX ladder, for the last 7 days | Lets you see what the platform showed at a past time, which a trade review needs. Below the live-read rows because it changes nothing you see in real time | A 7-day window, your ruling earlier the same day. Route A and no order-book recording are my readings of it | A go for its plan (`opus-planner`), then a go to build | M (not measured) | A deploy with a migration (one new table) |
| 13 | Edge confirmation round: `tasks/edge-confirmation-2026-09-23.md` | Edge | A read-only script scores the 15 discovery candidates on fresh sessions; its looks fall at 16 and 32 sessions | The only route in flight to a setup with a proven edge. Cheap, and the 10-03 interim needs the script. Nothing reaches your trading this week: look 1 is projected for 10-17 | The 09-24 no-build hold is lifted for this round's read-only script | Only the Cline probe (above); no go | S | Nothing ships; a host script |
| 14 | BOOK-1 route A, FAILED_AUCTION episodes: `tasks/book1-screen-2026-09-24.md` section 8 | Edge | A new episode type for failed auctions at the prior RTH (GC: the pit window), overnight and prior-week references, promoted on the reclaim | The setup closest to discretionary practice, and the census passed its value check on ES (2.54 a session). But the ES fade-side move was negative in 6 of the last 7 weeks, there is no holdout, and it needs its own multi-phase plan | Route A | The card text and the stop and target geometry when route A's plan proposes them, then a go | L | A deploy, image before the template key |
| 15 | Walk-forward tuner for the first screen's arms: `tasks/walk-forward-tuner-2026-09-26.md` (added 2026-09-27) | Edge research | A read-only tuner re-fits F1, F4, A4 and A5 on a training window and scores them only on the sessions after it, so what is tested is the tuning procedure, one test per arm | It measures ideas out of sample, the test you named on 09-26. Below BOOK-1 because it ships nothing, and the first screen's discovery (`9bc7fa1e`, 09-27 05:17Z) passed none of its 25 cells and none of its 9 permutation tests at the arms' fixed values, so tuning near those values has a low chance of finding an edge | Its plan's decisions of 09-26: GC discovery sessions, 9 anchored folds, 44 out-of-sample sessions, a 3 x 3 grid per arm around the fixed values | Done 2026-09-27: plan review waived, code review round 1 fixed, run once; 0 of 15 eligible tests passed (ledger 8.73) | M | Nothing ships; a host script |
| 16 | VP upgrade, layers 1 and 2: `tasks/vp-upgrade-implementation-2026-09-22.md` | Edge research | Research code toward the volume_profile card, which defers on every row today | Layers 1 and 2 change nothing you see; the visible layers (3 and F8b) need further plans and gos | Nothing was open. Dating the contract is mine, at dispatch | A go | M | Nothing ships |
| 17 | Candlestick specialist: `tasks/candlestick-specialist-plan.md` | Signal | A seventh specialist that votes on the 30m lean and denies a signal against a controlling 15m candle (H12) | Large, and it adds a vote to a stack with no measured edge, reading candles already on your chart. H12's deny is the part worth having; its replay is inside the plan | Nothing was open | A go to resume from A2 | L | A rebuild |
| 19 | Archetype construction enforce: Plan 4's Commit 4, `tasks/archetype-construction-build-sheet.md` and `tasks/plan4-commit-review-log.md` (added 2026-09-28) | Signal | Signal levels come from the archetype construction on all three products instead of the legacy geometry | The last shadow setting left, after your ruling of 2026-09-28 that nothing ships in shadow; `profiles.py` refuses `enforce` until Commit 4 lands | Its own list item, by your answer of 2026-09-28 | Its plan state is read at pickup | Not measured | A rebuild, then the template key |
| 18 | Tower, the discretionary desk: `tasks/tower-design-2026-09-11.md` | Usability | The redesigned desk | Last by your ruling of 2026-09-27 (it was row 15). Eight phases (P0 to P7), so no build reaches your screen this week. U01 to U17 are built on `tower/integration` at `fd70f529`; the pause of 10:41Z was lifted by your ruling of about 17:38Z, with Tower done last | Your go for the plan and its effort level, 09-25 16:40Z; the unpause, 09-27 17:38Z | The fix brief its port log's NEXT names, then the rest of P5, in this session after rows 14, 16 and 17 | L | A later sprint |

**Batching (my recommendation).** Rows 1, 2 and 7 are small: one batch, one review, one deploy in
the weekend closure, which runs from tonight, Friday 2026-09-25, at 21:00Z to Sunday at 22:00Z. Every
leg waits on the Cline probe, and row 1 also waits on its replay. Rows 3 to 6 are the second batch:
their decisions are made, and row 3 needs its plan first.

## Parked for this week

- **Options REVERSAL** (`tasks/options-reversal-2026-09-24.md`): Phase 3 not before about 11-06.
- **Quarterly roll, phases B and C** (`tasks/platform-freeze-fix-plan-2026-09-18.md`): the first
  alert fires about 11-20, and GC must be rolled by hand out of GCZ6 before about 11-25.
- **Combination screens and the strategy library** (`tasks/combination-ideas-2026-09-24.md`,
  `docs/strategy-library.md`): research. The first screen's arms are chosen (F1, F4, A4 and A5), and
  another session's planner is writing its plan (`tasks/first-screen-2026-09-25.md`, untracked).
- **AI prompt refresh, batches B and C**: `skills/` prose for the brief, while the narrative is off
  (D587).
- **ATR null at reopen** (`tasks/atr-null-daytime-2026-09-11.md`): ATR figures are blank for 3 h 45
  min after the 22:00Z reopen; it matters only if you trade the Asian session.
- **Heatmap continuity** (`tasks/heatmap-continuity-2026-09-07.md`): HC1 held at its gate, HC2
  accepted with fixes; not re-assessed here.
- **D563 autoheal alerting**: pinned by you on 09-14.
- **CVD badge, D386's template half**: ES and NQ read GC's floor of 200; a `config/` edit that
  touches ES and NQ only.
- **WebSocket `generate_brief` F1 and F2**: **measured** 2026-09-25 (Grep over `frontend/src`): the
  only sender is `MockDataSource.ts`, so no live client can trigger it until Tower's CHAT exists.
