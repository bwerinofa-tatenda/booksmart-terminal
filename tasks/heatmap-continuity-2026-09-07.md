STATUS: 2026-09-28: STAGE 3 IS A PRIORITY FOR THE RETURN, row 20 of `tasks/priority-order-2026-09-25.md`. The operator ruled that smooth and continuous rendering matters more than exact accuracy, and questions whether the diverged dim is needed at all (`tasks/operator-rulings.md`, 2026-09-28). Stages 1 and 2 are live; stage 3 isn't built. Measured 2026-09-30 over `public.heatmap_columns`, 2026-09-29 13:30 to 20:00Z: `FLAG_DIVERGED` at tiers 0 to 4 is ES 0.87, 1.92, 5.13, 13.70, 36.26%; GC 1.57, 3.12, 7.59, 18.36, 41.76%; NQ 99.03% at tier 0 and 100% above it. `FLAG_UNCONFIRMED` is 0.00% on ES and GC and 0.45 to 0.55% on NQ, and `FLAG_SUSPECT` is 0.00% everywhere, so O11's grey is gone and DIVERGED is the whole dim. NQ tier 0 by day: about 31% on full weekdays (09-23, 09-24, 09-28, 09-29), with mean byte 37 of 196 to 228 on the diverged rows, so an NQ cash-session column is diverged on most of its sources and no threshold `f` would clear it. That NQ figure is unexplained; the NQ feed-queue overflow in row 16's note is a hypothesis, not tested. Before that: HC1 IS STOPPED BY MEASUREMENT, 2026-09-07, AND ITS REPLACEMENT DIRECTION IS RULED. HC2 remains accepted and unstarted. O1 is CLOSED and it closed by firing C1's rank-1 blocking outcome, so the plan's first recommendation is withdrawn rather than pending. ⛔ **The replacement direction is D531, ROLLUP POLICY, and D532 shows it is the SECOND of two defects rather than the whole cause.** The replacement package is HC1b, at the end of this document: the operator ruled it lands in this same file rather than a new one. No implementation or deployment has been performed. The remaining measurements in OPEN are blocking gates on HC2, not assumed results. Two review reports: `tasks/heatmap-continuity-gate-2026-09-07.md` (this session's gate, and the adjudication of both) and `docs/heatmap-continuity-plan-fable.md` (the blind second leg).
LAST UPDATED: 2026-09-09, after THE PRE-REGISTERED OUTCOME TABLE WAS AMENDED TO THE PAIRED WITHIN-SESSION CONTRAST, D542. The operator went with the recommendation I made, so per D298 the call stays MINE. Two absolute-rate rows leave and two ratio rows arrive; the three control rows are untouched. ⚠️ **The direction is part of the criterion rather than a reading of it: `short_pct` must FALL and `full_pct` must NOT RISE, since a ratio converging because the full-bucket rate rose is stage 1 moving a population it may not touch.** ✅ **The defence against "you changed a pre-registered criterion after seeing the data" is measured rather than asserted: the running image was built 2026-09-07T06:28:59Z, both stage commits are later, and `src/` reaches the image by `COPY` rather than a bind mount, so NOT ONE COLUMN has ever been written under the new rule.** The gate moves from a matched pair of sessions, which a live feed cannot supply, to one normal session after stage 1 is deployed. Before that, THE STAGE 2 PHASE REVIEW CLOSED AND ALL SIX OF ITS FINDINGS WERE ACTIONED, D540. Verdict **ACCEPT WITH FIXES**, one major and five minors, no blocker; report committed byte-exact at `cfaf73a3`. Three seams no test reached are now pinned at `9cdef589`, two comment defects are fixed at `0c11afc7`, and F6 is rejected on a measurement rather than a preference. ⚠️ **The leg was KILLED at the session limit before it reported, and the review survived only because the 2026-09-09 incremental-report ruling makes a leg write to disk before it verifies anything. That ruling was load-bearing for the first time here.** ⚠️ **Its two "mutant survives" claims were re-run in the shared tree before being believed, since it mutated a scratch copy and a mutant that never applied looks exactly like one that survived; `test_sampler.py` reading 73 against its reported 71 is what corroborates its harness.** Before that, STAGE 2 SHIPPED TO `main` AND WENT GREEN: `770e7953` red, `14a5c624` green, 7788 passed and ruff clean, all five mutants killed. ⛔ **Stage 2 is observation only. No flag rule changed and no rendered pixel moved; what it buys is the distribution stage 3 needs before `f` can be chosen, readable in production as `get_byte(frame, 37)` once this is deployed.** ⚠️ **It was implemented here rather than dispatched, because the timing premise of my own recommendation expired between recommending and acting: Docker came back up and free memory fell from 5,093 MB to 2,832 MB, against two prior kills at 1,704 and 1,717 MB. Per D298 that is mine to handle.** Before that, STAGE 2 WAS GRANTED by D537 and D538. ⛔ **The grant closed an authorization gap this file created itself and then hid: `:1061` claimed stage 2 touched `sampler.py` only and the STATUS bullet at `:50` inherited that claim, while `:1159` had already moved `column.py` into stage 2 when the Codex review's finding 9 was sustained. Both are corrected, and the pre-flight for the dispatch is measured in D537 and D538.** Before that, O2 RAN OVER THE 2026-09-08 SESSION AND BROKE THE PRE-REGISTERED OUTCOME TABLE. ⛔ **Read the first NEXT bullet before anything else: the tier-0 prediction is below the arithmetic floor of a perfect fix (P82), five pre-fix sessions vary more than the predicted effect (P81), and the repair is measured and available (P84). The criterion is pre-registered, so replacing it is the operator's call and is NOT taken here.** Before that, the STAGE 1 REVIEW FIXES SHIPPED. The phase review returned ACCEPT WITH FIXES, its eight findings were adjudicated into a batched fix brief, and the six that became code are merged to `main` at `f29cf000` with all six acceptance mutants killed. Before that, STAGE 1 WAS IMPLEMENTED on the throwaway branch and both gates went green. Before that, the Codex plan review returned REJECT, all thirteen findings were sustained, and HC1b was revised against them. ⛔ **HC1b as written at `6c4d5971` is superseded; the revised package is what stands.** Two findings changed the design rather than the prose: the stage-1 gap rule is deleted and replaced by an exact skip signal, and Q2's argument is replaced by a measured in-band discriminator. **A finding the review could not reach is now the largest open question in the package: `FLAG_DIVERGED` is not the only bit greying the chart, and a perfect fix here leaves NQ tier 2 at 21.38% grey against 61.23% today (O11).** ⚠️ **That figure read 11.23% until 2026-09-08 and was my arithmetic error; P76a carries the correction and this was the fourth site of it, found while logging the implementation dispatch.** **O11 is now RULED, D534: out of HC1b's scope, and opened as its own `diagnose`.**
DONE:
- No implementation commits were created by this planning run.
- The implementation baseline was checked against `32a6b839`. HEAD was `04ff8c89`, whose intervening commit records the planning dispatch. The inspected implementation paths had no diff against `32a6b839`.
- The blind second plan-review leg ran, returned and was adjudicated. Report `docs/heatmap-continuity-plan-fable.md`, committed byte-exact as returned at `da3408bd`. Verdict ACCEPT WITH FIXES for HC2, HC1 stays held. All 12 findings accepted; the adjudication table is in the gate report.
- **The fold is COMPLETE, `bac283da`.** C1's hypothesis table went from four rows to seven with blocking outcomes on ranks 1, 4, 6 and 7; C2 split into C2a and C2b; M2's hover contract, M3's acceptance device and noise floor, M5's blast-radius additions and m1 to m6 are all in the steps they name; premises P05a, P06a, P06b, P45, P46, P47, P47a and P48 added, P37 amended, P39 split. Vale returns 0 on changed lines.
- **C0 is CLOSED by that same commit.** The plan is tracked, `tasks/todo.md` points at it and at both review reports without carrying a competing specification, and both reports name the revision they read.
- **C1 has STARTED and its first two results are in.** `node scripts/headless-heatmap.mjs` passes on the pre-change tree, so the correctness baseline is green and any later red is this change's. And O4's acceptance device is measured, P49: the gate has been running on SwiftShader, the real GPU is three launch flags away, and headless reaches it, so no attended session is needed for the timing work.
- ⛔ **O1 is CLOSED and HC1 is STOPPED, `add560f4`.** Measured against `public.heatmap_columns` rather than a browser: the screenshot is NQ at tier 2 in the window 2026-09-04 09:56 to 11:56 UTC, and the dim treatment there is `FLAG_DIVERGED` alone, at 58.33% after a rollup that starts at 32.28%. Premises P50, P50a, P50b, P51, P51a, P51b. C1's rank-1 blocking outcome fired as pre-registered. Cross-product control: GC and ES amplify 8.21x and 8.11x tier 0 to tier 4 despite a 3.5x difference in base rate, so the amplification is a property of the code.
- ✅ **The replacement direction is RULED and recorded, D531.** Rollup policy in `sampler.py`; treatment policy rejected; root-cause-first deferred. Registered in `tasks/operator-rulings.md` under 2026-09-07 with the destination named, and per D298 attributed to me as the recommender. **Still zero lines of `src/` touched.** The row carries the correction that the option preview's implementation is not what ships, and why.
- ⛔ **D532, `5453f67d`: the root cause is in `divergence.py`, a file no turn of this diagnosis had opened.** Every turn asked how `FLAG_DIVERGED` propagates and none asked what sets it. The dwell is timed on the wall clock from the first *observed* disagreement and an episode ends only on an *observed* agreement, so both halves depend on the sample cadence, which differs 20x between NQ and the other two products. Premises P52 to P68. **D531 survives as the second defect** and reads cleanly on GC and ES, whose buckets are complete.
- ✅ **The ledger is amended, `9ab01043`.** §8.53 compared a fraction of one-second columns across three products, and a one-second column is one observation on GC and ES against twenty on NQ, so its headline ratio is confounded with the sampling rate and the stored data cannot recover the underlying figure. §8.53a carries the amendment; the heading is left as written because the wording of a headline claim is the operator's call.
- ⛔ **The Codex plan review RAN on attempt 3 and returned REJECT, committed byte-exact as returned at `37656617`, report `docs/heatmap-hc1b-plan-codex.md`.** Thirteen findings: seven blockers, five majors, one minor. It read the plan at `6c4d5971`.
- ✅ **All thirteen are adjudicated and SUSTAINED. None disputed.** The adjudication table is at the end of this document, and each finding names where the revision landed. Two changed the design: blocker 6 deleted the stage-1 gap rule and blocker 7 replaced Q2's argument.
- ✅ **O2's normal-session survey is RUN and the queries are a tracked artifact, `scripts/heatmap_flag_survey.sql`.** Nine queries over `public.heatmap_columns`, no browser and no credential, exactly the route that closed O1. Premises P69 to P78 plus the four correction rows P53a, P54a, P62b, and P66a. **This also closes the review's blocker 1**, which was that the plan's evidence cells could not be reproduced by a reader.
- ⛔ **The survey found something the review could not: the render greys on `FLAG_UNCONFIRMED | FLAG_SUSPECT | FLAG_DIVERGED`, and this package touches only the third.** NQ tier 2 is 61.23% grey; removing every false divergence leaves **21.38%**, which is an honest unconfirmed-seed report from a different subsystem. `FLAG_SUSPECT` never fires at all. **O11, and it returns to the operator as a scope question.**
- ✅ **STAGE 1 IS IMPLEMENTED AND GREEN on `hc1b-stage1`.** `81802507` the brief, `b9f821b1` the six red tests alone, `87fe5be7` the nine source edits S1-E1 to S1-E9, then `85f9126c` and `eed5baed` from me. The red commit returned `5 failed, 1 passed` exactly as pre-registered: T1 to T5 red, one per skip site plus the two controls, and T6's regression guard green before any source edit. The implementer ran the six mutants and **all six were killed**. Its report is accurate rather than taken on trust: I reproduced its gate independently at `11 failed, 7771 passed, 1 skipped, 26 deselected` with ruff clean, and read the whole diff against the appendix. Two deviations it disclosed are both sound, and the first is a defect in my brief rather than in its work: T6 wires the spy after construction because the brief demanded both that T6 pass in the red state and that the spy arrive through a constructor argument that does not exist until S1-E3, which cannot both hold; and it used `-F` message files after the `commit-msg` hook refused backtick-n joined `-m` bodies.
- ⚠️ **THE BLAST RADIUS WAS WRONG, and the eleven failures are its evidence.** `_SamplerDouble` and `_DyingSampler` in `tests/heatmap/test_store_wiring.py` both mirror the `ColumnSampler` constructor with no `**kwargs`, on the deliberate rule that the constructor arguments are the assertion rather than scaffolding. S1-E3 adds a keyword-only argument, so all eleven tests in that file raised `TypeError` while the production wiring was correct. Neither this plan nor the brief named the file. **Repaired at `85f9126c`.** The implementer stopped at the brief's own stop condition and handed the fix over finished but unapplied, which was right for it and not for me: the brief binds the implementer, and a coding decision inside the task belongs to the task.
- ⛔ **S1-E9 WAS UNPINNED, and this is the more serious of the two.** Deleting `on_missed_observation=monitor.observation_missed` from `_start_column_sampler` left **all 146 heatmap tests green**, so the whole of stage 1 could be disconnected in production with nothing at all to say so. The six mutants sat on `sampler.py` and `divergence.py` internals; the wiring between them was never mutated, because the plan's mutation matrix only covered the edits and not the seam they meet at. **Pinned at `eed5baed`**, red against that mutant first (`assert None is not None`, "the sampler was built with no missed-slot sink") and green once the line was restored. The second arm pins the design premise that both callbacks reach the same monitor instance, since a second instance would leave every episode uncleared.
NEXT:
- ⛔ **O2 IS RUN OVER 2026-09-08 AND IT BREAKS THE PRE-REGISTERED OUTCOME TABLE. This is the first thing to read on a resume, and the decision it forces is the operator's.** The session qualifies: `scripts/tape_coverage.py` scores it 99.8% covered with **971 of 971 rows written live**, against Labor Day's 162% at 1% live, so there is no heal contamination and the day is genuinely normal. The survey file is now parameterized (`-v day=`), and a bare run still reproduces every figure in P69 to P78 byte for byte, which is the control that says the instrument was not bent to fit the new sample. **Three findings, and the first is fatal to the table as written.**
  1. ⛔ **The tier-0 prediction is arithmetically unreachable, P82.** The table says NQ tier 0 falls from 34.06% toward "roughly 8%". That 34.06% decomposes as full buckets at 21.36% over 76.28% of columns plus short buckets at 74.90% over 23.72%. Stage 1 can only make a short bucket behave like a full one, so **21.36% is the floor even if the fix is perfect**. The 8% was Q2's all-history full-bucket rate, read against a single day's overall rate: two different populations. **The tier-2 row is unaffected and remains sound (P83)**, which is exactly why this got past both reviews.
  2. ⛔ **Session-to-session variation swamps the predicted effect, P81.** Five pre-fix sessions run 18.39% to 64.73% at tier 0 in US RTH. The predicted fall is about 26 points; the spread with no fix at all is 46. **Two of the five pre-fix sessions already sit below the value the table treats as evidence the fix worked.** A single before-day cannot support a before-and-after, which is the `before-after-needs-a-concurrent-control` memory landing on this package.
  3. ✅ **The repair exists and is measured, P84.** Short-bucket divergence exceeds full-bucket divergence on **all five** sessions and in both windows, ratios 1.26x to 6.24x, never once reversed. It is paired inside one session, so P81's variation cannot touch it. Restated on it, stage 1's claim is that `short_pct` converges on `full_pct` within the same session, with a clean null of the gap persisting.
  ✅ **THE TABLE IS REWRITTEN, D542, and this bullet is CLOSED.** It read "I have NOT rewritten the outcome table, deliberately" until 2026-09-09, because changing a pre-registered criterion after seeing the data is the one thing pre-registration exists to prevent, and an acceptance criterion is text a human reads, so per §9 it went to the operator rather than being taken here. **The operator went with the recommendation I made, so per D298 it stays MINE**: the two absolute-rate rows are replaced by the paired within-session `short_pct / full_pct` ratio and every control row stands as written. The amended table is at the end of stage 1, the ruling is registered in `tasks/operator-rulings.md` under 2026-09-09, and the defence is measured rather than argued: the running image predates both stage commits, so **no post-fix data exists to have been influenced by** and what P82 and P81 refute is the instrument rather than a result.
- ⚠️ **A fourth result, and it is NOT a finding: today carries 19.8% unseeded columns, and it is one contiguous 00:00 to 04:00Z block at 100% on all three products (P86).** Every prior day reads 0.00 to 0.19%. **The block is the evening directly after Labor Day and that explanation is not excluded, so it is not reportable as a fault (P86a)**; the refuting query is Q12 on a session that does not follow a non-trading day, and it has not been run. Handed to **D534's `diagnose`** as evidence rather than diagnosed here, since D534 scoped O11 out of HC1b. ⚠️ **It also contaminates today's whole-day rates**, which is why every cross-session figure above is quoted on a window that excludes it.
- ⚠️ **W10 IS NOT TAKEN TONIGHT AND IS MOVED TO WEDNESDAY 2026-09-09 US RTH.** Its own gate is "a normal session with a real near-mid book" and it says in terms that a width chosen off a thin book is chosen on the worst sample available. RTH closed at 20:00Z and the measurement was reached at about 20:25Z. **Nothing about W10 expires**, because a reseed snapshot is the exchange's book off the wire and is deploy-independent, so the whole cost of waiting is one day and the alternative is a sample that would need a caveat attached to a product decision. O2 was the only item with an expiring property and it is now taken.
- ⛔ **THE STAGE-1 PHASE REVIEW IS DISPATCHED, 2026-09-08, and these are the four facts a resume cannot re-derive.** **(1) The report path** is `docs/hc1b-stage1-phase-review.md`, un-ignored at `.gitignore:446`. **If that file is absent the leg died and the review has not happened**, whatever any summary says; the command is `ls docs/hc1b-stage1-phase-review.md`. **(2) The commit it reads** is `1e310659`, so its citations resolve with `git show 1e310659:<path>` and not against the working copy. **(3) Its scope** is the five-commit range `11a93ec0..1e310659` and nothing else: stages 2 and 3 are unwritten and HC1 and HC2 are closed history. **(4) It is `opus-phase-reviewer`, not the council**, which is the per-phase default under `AGENTS.md`; the blast radius is the heatmap data path and not the live trading path, so the council's threshold is not met. It was given both gaps I had already fixed so it does not spend the leg re-reporting them, and its highest-ranked question is whether a THIRD unpinned seam exists, on the reasoning that one already did. ⛔ **ITS FINDINGS DO NOT COME TO ME TO FIX. Operator ruling 2026-09-08:** review fixes go to `muse spark` as well, so the accepted findings become **one batched fix brief** written to the same quote level as `tasks/hc1b-stage1-brief.md`, and that brief is the next artifact after the report rather than a diff of mine. Registered in `tasks/operator-rulings.md` under 2026-09-08. Two things the ruling does not reach: anything in the report that is a judgement call is resolved by me into a concrete edit **before** it enters the brief and is never handed over as a question, and the gates are still run and read here. ✅ **THIS DISPATCH IS CLOSED.** The report exists and is committed byte-exact as returned at `62772e88`. Verdict **ACCEPT WITH FIXES, no blockers**: fourteen raw candidates, eight verified, and **five refuted by running a mutant rather than by argument**, which is the property that makes the eight worth acting on. Three majors, and all three are evidence defects rather than behaviour defects, so stage 1's production code stands exactly as merged. Its highest-ranked question was answered YES: a third unpinned seam does exist, and it is the one I created. **F1 is a defect in `1e310659`, which is mine.** I considered a method-identity check there and rejected it under the simplicity rule, reasoning that the two assertions already covered deletion and cross-wiring; the reviewer disproved that by running the mutant rather than by arguing with it. `on_missed_observation=monitor.check` survives all 7,782 tests and does not merely disable stage 1, it **inverts** it, because a skipped slot then reads the current book and dates it to a stamp that was never observed.
- ⛔ **THE REVIEW FIXES ARE DISPATCHED, 2026-09-08, and these are the four facts a resume cannot re-derive.** **(1) Where the work lands:** the git worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-hc1b-fixes` on the throwaway branch **`hc1b-stage1-fixes`**, based on **`e2d4c646`**, which is `main` plus the brief. Not to push, not to merge, not to touch `main`. **(2) What it is reading:** `tasks/hc1b-stage1-fixes-brief.md` at `e2d4c646`, which is self-contained and wins over the report where the two differ; the report is `docs/hc1b-stage1-phase-review.md` at `62772e88`. **(3) Its scope:** seven edits over four files, **no production behaviour change**. `tests/heatmap/test_store_wiring.py`, `tests/heatmap/test_sampler.py`, `tests/heatmap/test_divergence.py`, and two comments in `src/booksmart/heatmap/divergence.py`. `sampler.py` and `main.py` are read-only and are touched only by mutants that are reverted. **(4) The one command that shows whether it left anything behind:** `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-hc1b-fixes" log --oneline hc1b-stage1-fixes`. **If that returns only `e2d4c646` and earlier, the run died and produced nothing**, whatever any summary says. ⚠️ **Attempt 1 was KILLED by the harness for low memory, 2026-09-08, and it died CLEAN**: the recovery command returned only `e2d4c646` and `git status --porcelain` was empty, so there is no partial edit set to unwind. It got as far as confirming the baseline at 146 passed on the right branch. Free memory was 1,704 MB of 16,075, with `vmmemWSL` at 3,591 MB (production Docker, not reclaimable) and Chrome at 1,489 MB (the operator's). **Nothing on this host was safe to free**, so per `AGENTS.md` this is a retryable event and the attempt count is recorded rather than explained. **Attempt 2 is dispatched FRESH rather than resumed**, per the `resume-a-dead-agent-or-dispatch-fresh` memory: a resume replays the context that died and its retries get less likely, not more. It is told to skip the section 4 baseline, which is already measured, and that `wc` does not resolve on this host. ⚠️ **Attempt 2 was killed for the same reason and died DIRTY**, having applied E1, E1b, and E2 correctly and left them uncommitted. Memory was 1,717 MB, unchanged, and no orphaned `opencode` process existed, so the kills are the host's steady state rather than a leak either attempt created. **The partial work was kept rather than reverted, because it matched the brief's quoted replacements exactly.** ✅ **Attempt 3 SUCCEEDED and this dispatch is CLOSED**, on a restructure rather than a third identical retry: it ran in the **foreground**, since both kills named a background command, and its scope was cut to the remaining edits with **the mutation table removed from it**. That removal costs nothing, because the ruling routes *fixes* to the implementer and this file already recorded that the gates are run and read here. **`68dcda74`** the six test edits, **`f29cf000`** the two comment corrections, both on `main` after a rebase (they were `3b2e995d` and `bb365ab9` on the branch). Its one disclosed deviation is a defect in **my** instruction rather than in its work: I told it to expect 146 passed after each commit, but 146 is the pre-edit baseline and E4 and E5 add two tests, so 148 is the correct figure and it said so instead of adjusting anything to reach mine.
- ✅ **THE ACCEPTANCE TABLE IS RUN AND ALL SIX MUTANTS ARE KILLED, each by exactly the one test that is supposed to catch it and by no other.** M1 and M11 die to `test_the_divergence_monitor_watches_the_same_book`; M9c and M10+M9b to `test_a_late_but_taken_slot_is_not_a_missed_observation`; M2 to `test_a_missed_observation_with_no_open_episode_is_not_a_gap`; M8 to `test_a_gap_splits_one_event_into_two_counted_firings`. Every one was `1 failed, 147 passed` against the 146 that each of them returned before these edits. **The M9b positive control also killed**, which is what makes the M10 row readable: without it, that row cannot distinguish the rename mattering from the mutant simply being live. Each mutant was applied from a byte-exact backup with the anchor asserted to match exactly once (three times for the rename), and `git status --porcelain` was empty afterwards. Driver in the session scratchpad; the table is reproducible from the brief's section 7 without it. **Full gates on the branch: 7784 passed, 1 skipped, 26 deselected**, which is the 7782 baseline plus exactly the two new tests, and `ruff check --no-cache` clean at exit 0.
- 🔑 **The acceptance criterion for this dispatch is the MUTATION TABLE, not the suite, and that is the whole point of it.** All six mutants named in the brief survive today, so a green run proves nothing: the suite was green before these edits with every one of them alive. Each fix is paired with the mutant it must start killing, and a mutant that does not die is a stop rather than a prompt to tune the test.
- ✅ **Six of the eight findings become code; two do not, and both of those are mine to write rather than the implementer's.** **F8** is a process note: `980d56f8` left the suite red because the doubles were taught *after* the green commit instead of before the red one, so `git bisect` across that range lands on a tree whose eleven failures are unrelated to whatever is being bisected. Renumbering shipped history is worse than the defect, so nothing is done to it, and what carries forward is the rule for stages 2 and 3, both of which touch the same doubles: **when a constructor signature has to grow, teach the doubles in their own commit, first and alone.** That is D497's third legal prefactor shape and it costs nothing. **F6's second half** asks whether `gaps` should become a real gauge registered with `monitoring/service.py`; the comment is corrected now, and the gauge is a stage 2 design question that is not taken here.
- ✅ **Two findings are folded into ONE test, which is an adjudication rather than a shortcut.** F5's surviving mutant (a partial clear on the gap path, leaving `_counted_firing` set) and F7's observation (stage 1 redefined `firings` from divergence EVENTS to observed-contiguous RUNS) are the same seam read from two sides: the test that pins the new semantics is exactly what kills the mutant, because the mutant's only visible effect is that the second run after a gap is not counted.
- ✅ **The review's open question 3 is ANSWERED here rather than carried: no, the `firings` redefinition does not reach stage 3's acceptance.** It cannot. F6 establishes that `firings`, `suppressions` and `gaps` are write-only across the whole of `src/` and that the monitor is a local nothing retains, so no acceptance criterion anywhere is able to read them. Stage 3 calibrates off the `heatmap_columns` flag rate, which is what `scripts/heatmap_flag_survey.sql` queries. The outcome table's row C says "manufactures firings" as prose about the mechanism, not as an instrument.
- ⚠️ **The review's open question 1 is adjudicated INTO the brief rather than left open, as E1b.** `extra_flags` carries the same identity hole as the missed-slot sink: mutant M11 swaps it for `observation_missed` and 146 tests still pass, and the wiring test derives `monitor` from `extra_flags.__self__`, which makes its receiver check circular by construction. The reviewer's reason for not raising it was that the wrong method would crash loudly in production, and it says plainly that it did not verify that claim. An unverified reason is not a reason, the fix is the line next to F1's, and per §9 getting far enough to verify a thing is getting far enough to fix it.
- ✅ **The direction is RULED, D531: ROLLUP POLICY, in `sampler.py`.** The operator went with the option I recommended, so per D298 it stays mine. Treatment policy in the renderer is rejected, because it discards the signal at tier 0 where the flag is accurate. Root-cause-first (why NQ diverges 19x ES, ledger §8.53) is deferred, not killed. ⚠️ **The old instruction "do not edit `sampler.py`" is LIFTED for this direction and for nothing else.** ⛔ **And `divergence.py` is OUTSIDE that grant.** D531 named one file, and D532 shows the dominant cause is in another; the grant does not stretch to cover a file the ruling never saw. **HC1b's stage 1 therefore needs the operator's word before it is written, and that is the one item in this package that is not mine to take.**
- ⛔ **The next action is the HC1b PLAN, NOT an edit, and the operator ruled it lands in THIS file.** It is a behaviour change on the heatmap data path with a wider blast radius than HC1 had, so `AGENTS.md`'s "Plan first" binds: a `## Premises` table, one row one claim one label, and a plan review. **The sentence that stood here, "it does not belong in this document", is superseded by that ruling and is corrected rather than deleted**, because it was my recommendation and the operator went the other way. This document's HC1 material stays closed history; HC1b is a separate section at the end.
- **HC1b is WRITTEN, `6c4d5971`, and the review leg is DISPATCHED.** The operator ruled the review runs on Codex at max effort, with a token-efficient instruction, rather than on `fable-plan-reviewer`. Four facts a resume cannot re-derive: the report path is **`docs/heatmap-hc1b-plan-codex.md`** (un-ignored at `.gitignore:441`); the agent reads the plan at **`6c4d5971`**, so its line citations resolve with `git show 6c4d5971:tasks/heatmap-continuity-2026-09-07.md` and not against the working copy; its scope is **the HC1b section and premises P52 to P68 only**, with HC1 and HC2 as closed history it must not reopen; and the one command that shows whether it left anything behind is `ls docs/heatmap-hc1b-plan-codex.md`. **If that file is absent, the leg died and the review has not happened**, whatever any summary says. ⚠️ **Attempt 1 DIED and wrote nothing**, 2026-09-08 07:34Z: the `codex-companion` invocation returned empty stdout with no error, and `Test-Path docs/heatmap-hc1b-plan-codex.md` returned `False`. **The check above is what made that legible as a loss rather than as nothing.** Free memory was 1,401 MB of 16,075 and a Codex run had already been killed for memory earlier in the session, so a failure to start is the likely cause; per `AGENTS.md` this is a retryable event and the attempt count is recorded rather than explained. **Attempt 2 died identically**, empty stdout, no report, 33.7 s. ⛔ **A `codex.exe` at PID 8352 started 07:02:06 belongs to the OTHER session on this host, half an hour before either attempt, and must not be killed to free memory.** 🔑 **Attempt 3 runs Codex DIRECTLY and the diagnosis is that the wrapper is at fault, not Codex, and not memory.** `codex --version` returns `codex-cli 0.153.4` at exit 0, and `codex exec --skip-git-repo-check "Reply with exactly: PROBE_OK"` returns `PROBE_OK` at exit 0 on `gpt-6-astra`, so the CLI works on this host with 1,270 MB free. **Two legs and about 151,000 subagent tokens were spent before anyone invoked the underlying tool by hand**, which is the cheap probe that separates a broken wrapper from a broken host. Attempt 3 pipes the prompt into `codex exec -c model_reasoning_effort="max"`, writing the same report path. ✅ **Attempt 3 SUCCEEDED and this dispatch is CLOSED**: the report exists at `docs/heatmap-hc1b-plan-codex.md`, committed at `37656617`, verdict REJECT, and it is adjudicated in full at the end of this document. The lesson from the two dead legs is recorded in `tasks/lessons.md` under 2026-09-08.

- ✅ **ALL THREE ARE RULED, 2026-09-08. The operator went with the recommendations I made, so per D298 all three stay MINE and are recorded that way; ratifying is not authoring and it is not a second review.** D533, D534, D535.
  1. ✅ **O7 GRANTED, D533. `divergence.py` is now in scope for exactly one new method on `BboDivergenceMonitor`, and for nothing else.** The grant is extended by new evidence rather than stretched: blocker 6 replaced the wall-clock gap rule with an exact skip signal, and that is what put the second file in scope. Three call sites in `sampler.py` were already inside D531. **Stage 1 is UNBLOCKED.**
  2. ✅ **O11 RULED OUT OF HC1b, D534, and opened as its own `diagnose`, ranked ABOVE the remaining rendering work.** Two measurements decided it and they point opposite ways: the residue does not overlap the screenshot window at all (P79), so HC1b alone fixes the reported symptom; and it is not cosmetic, because `mark_unseeded` deliberately does not clear the book, so a book shared with the analytics pipeline served unconfirmed levels for 2 h 07 m on NQ and 3 h 19 m on GC in one session (P80). **HC1b's scope does not change.**
  3. ✅ **O10 WITHDRAWN as a question, D535, and the criterion is CORRECTED in stage 3 below.** `X` was inert: an episode diverged at every observation has fraction `1.0`, which clears every `f <= 1.0`, so the criterion returned `f = 1.0` for any `X`. The real dependency is **O9**, not stage 2's histogram, and the no-threshold branch is now pre-registered.
- ⛔ **THE IMPLEMENTER IS `opencode/muse-spark-1.3` AT `--variant xhigh`, VIA THE LOCAL `opencode` CLI, AND THE PLAN AS WRITTEN AT `bf5e8cc0` WAS NOT READY FOR IT.** Operator instruction 2026-09-08. The measured profile of that model is in the `opencode-as-implementer` memory and its one failure is the one that matters here: *where it had to read the codebase rather than the brief, it missed*, and the evidence "does not yet reach work inside existing code, async, or anything needing domain reasoning about the tape". **HC1b is all three of those.** So the mitigation is not to re-route the model, it is to remove the need to infer: every edit is specified to quote level in "Exact edits for the implementer" below, with the current text and the replacement text, so no pattern has to be recovered from the surrounding code. **A step that cannot be written that way does not go to this implementer.**
- ⚠️ **`opencode` must be driven from PowerShell this session, not Bash.** The memory says to shell out from Bash; D484's fault is live on this host as of 2026-09-08, measured twice in this session, so Bash cannot be trusted to run anything. See the pre-flight record below.
- ✅ **PRE-FLIGHT IS COMPLETE, 2026-09-08, and every item was measured rather than assumed.** Baseline on `ac394216`: **7776 passed, 1 skipped, 26 deselected** and `ruff check --no-cache` clean, so no test was already failing and that STOP condition does not fire. `opencode` resolves from PowerShell at `%APPDATA%\npm\opencode.ps1`, version **1.18.29** (the memory records 1.18.27, so it has moved). ⚠️ **The model id is `opencode/muse-spark-1.3-contributor-free`, not `opencode/muse-spark-1.3`**; `opencode models` lists only the `-contributor-free` form and the bare name would not resolve. No `src/` commit has landed since `bf5e8cc0`, so every anchor quoted in the appendix is still exact against `ac394216`, and `_RESYNC_DRIFT_MS` is **2000** and `_RELOG_EVERY_SLOTS` **1200**, which the red tests need.
- ⛔ **THE STAGE-1 IMPLEMENTATION IS DISPATCHED, 2026-09-08, and these are the four facts a resume cannot re-derive.** **(1) Where the work lands:** the git worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-hc1b` on the throwaway branch **`hc1b-stage1`**, based on **`ac394216`**, with the brief committed there at **`81802507`**. The agent was told not to push, not to merge, and not to touch `main`. **(2) What it is reading:** `tasks/hc1b-stage1-brief.md` at `81802507` plus the appendix items S1-E1 to S1-E9 in this file at `ac394216`, so any line citation resolves with `git show ac394216:tasks/heatmap-continuity-2026-09-07.md` and not against the working copy, which has moved since. **(3) Its scope:** stage 1 only, three source files (`heatmap/divergence.py`, `heatmap/sampler.py`, `main.py`), six red tests, six mutation passes, both gates. The `S2-*` items are explicitly excluded. **(4) The one command that shows whether it left anything behind:** `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-hc1b" log --oneline hc1b-stage1`. **If that returns only `81802507` and `ac394216`, the run died and produced nothing**, whatever any summary says. The console transcript is teed to the session scratchpad as `hc1b-oc-run.log`, which is a temp path and does not survive the session; the commits are the durable artifact. ✅ **THIS DISPATCH IS CLOSED.** The run completed and the recovery command returns five commits, so nothing was lost. The agent did not push, did not merge and did not touch `main`, as instructed. ✅ **AND IT HAS REACHED `main`.** The branch was rebased onto `main` and fast-forwarded, so the red-before-green order survives in linear history: `2231f9ba` brief, `62a17958` red, `980d56f8` green, `71cddf05` doubles, `1e310659` wiring pin. Full gate on the worktree before the move: **7782 passed, 1 skipped, 26 deselected**, ruff clean, which is the 7776 baseline plus exactly the six new tests. ⚠️ **A `git cherry-pick` was REFUSED first and the reason is worth recording because it will recur on this tree:** the other session had staged additions in the shared index, and cherry-pick needs a clean index whatever paths it touches, so the refusal had nothing to do with my seven files, which were clean and were checked first. **Rebase inside the worktree, where the index is this session's own, then fast-forward `main`** is the route that works when two sessions share a working tree.
- 🔑 **The brief adds the six red tests, which the plan specified only as a mutation matrix, and that gap was real.** The matrix names the guards; it does not say which file, which helper, or how to trigger each of the three skip branches, and recovering that means reading `sampler.py`'s run loop and `test_sampler.py`'s harness - which is exactly the inference this implementer is measured to fail at. Three of the six assert on a **spy** wired as `on_missed_observation` rather than on the monitor, so each fails for exactly one site. **T2 and T6 are the controls and neither is optional:** T2 stops a fix that simply disables the detector from passing T1, and T6 stops a merely late slot being reported as missed, which is the design blocker 6 rejected. T6 must **pass before** the source edits, because it is a regression guard rather than a test of new behaviour.
- ✅ **STAGE 2 IS GRANTED AND STARTED, D537 and D538, 2026-09-09.** ⚠️ **This bullet read "stage 2 can start immediately and is inside D531's grant as written", and that was FALSE from the moment the Codex review's finding 9 moved `column.py` into stage 2.** It is the STATUS block, so it is the first thing a cold resume reads, and it would have sent one straight into a dispatch outside the grant. The contradiction sat 98 lines apart in this file (`:1061` against `:1159`) and survived a plan review, a phase review and a resume. **D537 extends D531 to `column.py` for the `diverged_fraction` parameter and the two header writes, and for nothing else; D538 closes Q1-b and Q2.** Commits 4 to 6 of the sequence depend on nothing in stage 1. Only the stage-3 calibration depends on stage 1 having shipped.
- ✅ **STAGE 2 IS COMPLETE AND GREEN ON `main`, 2026-09-09.** `d881114a` the brief, `770e7953` the four red tests alone, `14a5c624` the nine source edits S2-E1 to S2-E9. Full gates: **7788 passed, 1 skipped, 26 deselected**, which is the 7784 baseline plus exactly the four new tests, and `ruff check --no-cache` clean at exit 0. **All five mutants killed, and mutants 2, 3 and 4 each killed exactly one test and no other**, which is the property that says each test reaches the seam it names rather than the whole mechanism.
- ⛔ **IT WAS NOT DISPATCHED, and the reason is a premise of MY OWN recommendation expiring between the recommendation and the act.** I recommended running stage 2 now on a measured timing argument: free memory was **5,093 MB** against the **1,704 MB** and **1,717 MB** at which the two earlier `opencode` legs were killed, precisely because Docker was down. At dispatch time Docker was back up (9 processes) and free memory was **2,832 MB**, so the margin over the two kill points had gone from 3x to 1.66x. **Per D298 that recommendation stays mine, so its premise expiring is mine to handle rather than a question for the operator.** The second and larger reason is independent of memory: the `opencode-as-implementer` memory records that model's one measured failure as *work inside existing code*, which is exactly what stage 2 is, and every anchor had already been verified here, so the dispatch was buying a kill risk and a review burden for work that was already fully specified.
- ⛔ **THE STAGE-2 PHASE REVIEW IS DISPATCHED, 2026-09-09, and these are the four facts a resume cannot re-derive.** **(1) The report path** is `docs/hc1b-stage2-phase-review.md`, un-ignored at `.gitignore:450`. **If that file is absent the leg died and the review has not happened**, whatever any summary says; the command is `ls docs/hc1b-stage2-phase-review.md`. **(2) The commits it reads** are `770e7953..14a5c624` plus the brief at `d881114a`, so its citations resolve with `git show 14a5c624:<path>` and not against the working copy. **(3) Its scope** is stage 2 only: stage 1 is closed history and was reviewed separately, stage 3 is unwritten, HC1 and HC2 are closed. **(4) It is `opus-phase-reviewer`, not the council**, which is the per-phase default under `AGENTS.md`; the blast radius is a header byte that was already always zero, so the council's threshold is not met. It was given the gate figures and the five-mutant table so it does not spend the leg reproducing them, and it is briefed to write its report incrementally with a STATUS block first, per the 2026-09-09 ruling.
- 🔑 **Its highest-ranked question is whether an unpinned seam exists, on the reasoning that one did at stage 1 and this stage has the same shape.** `encode_column` is keyword-only with the new parameter defaulting to 0, so a caller that silently stops passing it **degrades to zero rather than raising**. Stage 1's F1 was exactly that shape: a wiring line whose deletion left all 146 heatmap tests green. ⚠️ **The five mutants here all sit on `sampler.py` and `column.py` internals, and not one of them touches the seam between `_pack_tier` and the stored table**, which is the same gap that produced F1.
- 🔑 **The brief is not wasted by that and is the package's spec regardless of who executed it.** Three things in it are not in the appendix, and the third is the one that would have cost a leg the package. **(1)** `decode_column` discards byte 37 into `_reserved1` (`column.py:155`) and neither decoded dataclass carries a field for it, so the assertion has to read the raw frame; exposing it on the decoder would sit outside D537. Measured 2026-09-09: the header is 40 bytes, byte 36 is `tier`, **byte 37 is the field**, bytes 38-39 are `source_count`. **(2)** A fourth test covers the header-only pack site, because `encode_column` has two and S2-E9 alone passes the other three; mutant 4 confirms it, dying to that test alone. **(3)** The `encode_column` call at `sampler.py:185` is prohibited outright: it is the **live** frame, `sampler.py:216-220` says `emit` takes the stored roll-up while `live` takes the sample-grid frame under D345, and threading the parameter through it would change the wire contract with no `VERSION` bump and destroy the discriminator D538 rests on.
- ⛔ **THE PHASE-REVIEW DISPATCH IS CLOSED, AND THE LEG DIED BEFORE IT REPORTED**: *"Agent terminated early due to an API error: You've hit your session limit"*, model `claude-opus-5`, request `req_011CesRYqZzRyXqHAdrcUTjK`. Its last visible line was *"M-E survives the full suite. Running the prefactor (D497 resilience axis) now."* ✅ **The report survived anyway, 25,296 bytes on disk, because the 2026-09-09 ruling makes every leg write its report incrementally with a STATUS block FIRST and treat its final message as a courtesy. This is the first time that ruling has been load-bearing here, and without it the entire review would have died with the context.** Committed byte-exact as returned at `cfaf73a3`. Verdict **ACCEPT WITH FIXES**: one major, five minors, no blocker, two candidates refuted by running them. ✅ **The shared tree was checked before anything else and `git status --porcelain -- src/ tests/` came back EMPTY**, so the leg left no mutant and no prefactor applied.
- ✅ **ALL SIX FINDINGS ARE ACTIONED, D540, and the review is closed.** F1 (major), F2 and F3 were seams no test reached and are now pinned by three arms at `9cdef589`. F4 and F5 were defects in **this file's own S2-E5 step** rather than in its application, so both sites are fixed: `sampler.py` at `0c11afc7` and S2-E5 itself, re-anchored and re-cited, or a re-application restores them. F6, substituting `math.ceil`, is **REJECTED**: the byte is stage 3's calibration input, and `ceil` is strictly larger on **333 of the 820 `(d, s)` pairs with `s <= 40`**, a systematic upward shift across two fifths of the distribution `f` gets fitted to. ⚠️ **The leg's two survival claims were RE-RUN in the shared tree before being believed, because it mutated a scratch copy resolved through `PYTHONPATH`, and a mutant that never applied is indistinguishable from one that survived.** All three applied at `anchor_hits=1`, ran, and died to exactly the test naming their seam and to no other. 🔑 **The leg's harness is corroborated by a count rather than by trust: `test_sampler.py` reads 73 where the leg reported 71, which is exactly the two arms added since.** Gates: `tests/heatmap` **154 passed** at exit 0, `ruff check --no-cache` clean on both touched files, and the closing full suite **7790 passed, 1 skipped, 26 deselected** in 370.78 s at exit 0, which is the 7788 baseline plus exactly the two arms F1 and F2 added (F3 amended an existing parametrized test rather than adding one). ⚠️ **The first full-suite run exited 1 on a `pytest-timeout` kill and the re-run was clean, so it is load-dependent rather than structural, and the three candidate structural causes are measured and REFUTED so nobody re-derives them:** `test_suite_sizes.py::TestTheDefaultRunExcludesLarge` spawns a nested pytest but takes 7.0 s against a 300 s medium budget; all 379 tests in `tests/scripts/` shell out to real `git` yet the slowest is 0.73 s against a 30 s small budget; and every one of those `git` calls runs in a throwaway `git init` repo under `tmp_path`, so the shared index two sessions would contend for is never touched. 🔑 **The timing-out test cannot be named, and that is a defect in my capture rather than in the suite: a `pytest-timeout` kill emits its stack dump and then exits with no summary line at all, and the run was piped through `Select-Object -Last N`, which keeps the tail of the dump while the frame naming the test sits near its top.** Recorded as a memory; the fix is OS-level redirection, which is what AGENTS.md already prescribes for `docker logs`.
- ⚠️ **This bullet read "Still zero lines of `src/` touched by this package" and STAGE 2 MADE THAT FALSE on 2026-09-09.** It is corrected rather than deleted because it is the same shape as the `:1061` against `:1159` contradiction this block already carries: a STATUS claim that stayed true for weeks, went stale on one commit, and is read first by every cold resume. **Two `src/` files are now touched, `heatmap/sampler.py` and `heatmap/column.py`, at `14a5c624` and `0c11afc7`.** The only other tracked artifact the package has added is `scripts/heatmap_flag_survey.sql`, which is a query and reaches the image on a rebuild without changing any runtime behaviour.
- 🔑 **The plan opens on two design questions, and neither is settled by the ruling.** **(1) The threshold rule.** The preview the operator saw showed `FLAG_DIVERGED` dropped from `_MONOTONE_FLAGS` at `:48`, and reading `_pack_tier` afterwards shows that is the wrong shape: the seed-bit exemption at `:459-466` is a *replacement* rule, where the strong claim needs unanimity and the mixed case routes to an honest middle state, not a drop. A bare drop lets a fully divergent bucket encode itself as clean, which is a worse and quieter error than the bands. ⚠️ **And the seed analogy does not transfer for free: seeding RESOLVES monotonically, divergence RECURS per sample**, so unanimity is not automatically right for it. **(2) The persisted-history question.** Columns are written to `public.heatmap_columns`, so after a deploy that table holds rows under two rules distinguished only by time. The header has a `version` byte at offset 4; whether to bump it, and what a reader of old rows is promised, is a real decision with a cost. ⚠️ **Both are answered in HC1b, and question 1's "honest middle state" is REFUTED there rather than adopted: P64 shows `renderState.ts:44-48` puts `FLAG_UNCONFIRMED`, `FLAG_SUSPECT` and `FLAG_DIVERGED` in one set that `HeatmapEngine.ts:158-160` dims identically, so routing the mixed case to the middle state changes nothing the operator can see.** The seed analogy assumed a visually distinct middle state and there is not one.
- **O2 feeds this plan and is no longer only a stranded measurement.** It sizes the `FLAG_DIVERGED` problem over a normal session, which is what a threshold rule has to be calibrated against. It needs Tuesday 2026-09-08.
- **HC2 can proceed independently once O3 and O4 close**, and it is unaffected by the stop. Both need a browser: O3 the real chart geometry, O4 the completed-frame cost. Capture route is the dev server against the production socket, `VITE_WS_URL` (never a bare `npm run build`, which writes into the live caddy mount). O4 also needs C5's `--continuity-perf` harness, which does not exist yet, and its acceptance device is already measured (P49).
- ⚠️ **The blocker on the browser route is a credential, and it is a genuine handover rather than a workaround target.** The production socket needs a passphrase this session must not read. O1 escaped it because the frame headers are in Postgres; O3 and O4 cannot, because they measure the renderer.
- ✅ **THAT SESSION IS NOW LIVE and O2 should run AFTER the 20:00 UTC close, on the whole day.** Checked 2026-09-08 15:15 UTC: RTH opened 13:30 UTC and has about 4 h 45 m left, so running the survey now buys a partial denominator for no reason. 🔑 **And today is a clean PRE-FIX baseline, which is a property that expires the moment anyone deploys.** Stage 1 is merged to `main` and is **not** in the running image, so every column this session writes is under the old rule. That makes today the only before-side sample stage 3's calibration gets without arranging one. ⚠️ **It is also the argument for not deploying mid-session:** a deploy at, say, 17:00 UTC splits one day into two rules distinguished only by time, which is precisely the confound that made ledger §8.53's headline ratio unrecoverable, and the memory `before-after-needs-a-concurrent-control` says a live feed moves 28x in 40 minutes, so the two halves would not be comparable even before the rule change.
- **O2 needs a normal session and cannot run before Tuesday 2026-09-08.** 2026-09-07 is Labor Day, so a scheduled-session denominator is unobtainable until then. W10's NQ band-width capture is booked for the same session. ⚠️ **O2's purpose has narrowed**: it was pricing HC1's information-loss tradeoff, and HC1 is stopped, so what it now measures is the size of the `FLAG_DIVERGED` problem over a normal session rather than the cost of a fix.
- Superseded dispatch record, kept because a resume may still need the citation anchor: the second leg read this plan at commit `3df755fc`, so its line numbers resolve with `git show 3df755fc:tasks/heatmap-continuity-2026-09-07.md` and not against the working copy, which has since moved. It was told not to read the gate report, which is what makes the two legs independent.
DECIDED:
- HC1: Paint confirmed unavailable-time regions as ground. Preserve their flags and the absence of a liquidity readout. Do not carry an observed column into an unobserved interval.
- HC2: Replace the heatmap’s fixed price bins with MAX over the tick cells intersecting each device pixel’s price interval.
- Preserve the volume profile’s four-CSS-pixel floor and the resting band’s ten-CSS-pixel floor.
- Replace the heatmap’s bin-phase mechanism and its 64-tick reduction cap as part of HC2. Preserve the shared constants for their other consumers.
OPEN:
- ✅ **O1: CLOSED 2026-09-07, and it closes with a STOP.** The bands are the `unconfirmed` dim at `HeatmapEngine.ts:158-160`, on NQ, at tier 2, set by `FLAG_DIVERGED` 0x10 alone, arriving through the monotone rollup. P47 and P47a settled the branch; P51, P51a and P51b settle the product, the window, the bit, and the tier. **C1's rank-1 blocking outcome has therefore fired: HC1 is STOPPED.** The brief's proposed `meta.g == empty` diagnosis is refuted, and so is every one of the four hypotheses this plan originally carried.
  - 🔑 **The route was not the one the plan specified, and the difference is worth recording because it removes a blocker rather than working around one.** C1 said the capture "must come from the decoded history reply", which needs a browser against the production socket, which needs a passphrase this session must not read. It does not: `public.heatmap_columns` persists the frame header, and the header carries `flags` at byte 5, `tier` at 36 and `source_count` at 38 (`column.py:43`), which are exactly the three fields `RingSlot` drops and P48 named as unanswerable from a PNG. So the question was answerable in SQL, with no browser, no credential, and no normal session. **P48 was right that the ring and the PNG cannot answer it and wrong that nothing available could.**
- ✅ **O2: CLOSED 2026-09-08, and it closes by breaking the thing it was meant to feed.** The scheduled-session denominator and the healthy control are both in place: `scripts/tape_coverage.py` scores 2026-09-08 at 99.8% with 971 of 971 rows live-written, and Q11 returns 0.00% on the Saturday and the Labor Day, which is the control proving the instrument is not always positive (P87). Premises P81 to P87. **Its output is not a size for the `FLAG_DIVERGED` problem but a refutation of the pre-registered acceptance table**, because that table's tier-0 target is unreachable by arithmetic (P82) and its single before-day is one draw from a distribution wider than the effect (P81). The replacement instrument is P84 and the decision to adopt it is the operator's.
- O3: Measure the actual chart canvas, drawing buffer, DPR, price window, and draw regions. No real chart geometry was available in this run.
- O4: Measure completed-frame cost for the proposed pixel reduction on the target browser/GPU. Arithmetic counts below are not GPU timings. ✅ **Its ACCEPTANCE DEVICE is closed, P49, measured 2026-09-07: Intel Iris Xe via ANGLE D3D11, reached from headless Playwright with `--use-angle=d3d11 --use-gl=angle --enable-gpu`.** The gate as it stands runs on SwiftShader, so it has never measured performance and cannot. **What is still open is the timing itself**, which needs C5's `--continuity-perf` harness and a noise floor established by running the baseline against itself; neither exists yet, and no timing has been taken on either backend.
- O5: PARTLY CLOSED 2026-09-07, D529, and it splits. **(a) The partial supersession of D500 is ACCEPTED.** HC2 supersedes the mechanism (`binTicks`, `binPhase`, `MAX_BIN_TICKS`, the heatmap's own 4 px floor) and not D500's finding, which was that a wall between two sampled ticks is absent rather than thin; the profile's `MIN_ROW_PX` and the resting band's `REST_MIN_ROW_PX` survive. The trader's cost is that a lone tick with size renders 1 px tall instead of 4. **(b) HC1's information-loss tradeoff stays OPEN and blocking.** Its price is set by how much of a normal session is unseeded or no-mid, which is O2, and O2 needs a normal session. Per D298 the recommendation behind this split is the gating session's own and stays so if it proves wrong.
- O6: ACCEPTED BY THE OPERATOR 2026-09-07, D529, verbatim *"yes to G1"*. What that buys is a row in C1's ranked table, ranked first, with its discriminator and a blocking outcome; it does NOT authorise a `sampler.py` edit, because if the cause is rollup amplification the fix is server-side and belongs to a different package. HC1 is held. The gate at `tasks/heatmap-continuity-gate-2026-09-07.md` finds a fifth hypothesis that outranks all four in C1 and that neither HC1 branch touches: the `unconfirmed` dim at `HeatmapEngine.ts:158-160`, reached by `FLAG_DIVERGED` through the monotone rollup at `sampler.py:48`. The bands in the screenshot retain internal structure, so they are not any flat fill. C1's ranked table needs that row, and it needs a blocking outcome for its own hypothesis 3, before the measurement runs. HC2 is unaffected.
  - ⚠️ **UPGRADED 2026-09-07 by the blind second leg's B1, adjudicated in the gate report. The branch is now MEASURED and not suspected**, P47 and P47a: 11 exact bright-to-dim pairs within 1.8 units per channel of a constant 0.45 mix toward ground, over seven hues spanning 167 degrees, in 874 of 1,510 columns. So HC1 as specified would ship and change nothing the operator can see, and the hold is on a measurement rather than on a doubt. **What is still open is the flag and its origin, P48**, which is O1's remaining job and which no PNG can answer.
  - ⛔ **RESOLVED 2026-09-07, and the resolution is a STOP.** The fifth hypothesis the gate found is the correct one. Measured on the screenshot's own product, window and tier: the bit is `FLAG_DIVERGED`, it is the only bit contributing, and it arrived through the rollup (P51, P51a, P51b). HC1 is stopped, and the constraint this item carried was the operative instruction: **O6 does NOT authorise a `sampler.py` edit.** The fix is server-side rollup policy or renderer treatment policy, both outside HC1 and HC2, and choosing between them is a product decision that returns to the operator rather than a coding decision this session takes.
  - ✅ **The operator has since ruled it, D531, 2026-09-07: ROLLUP POLICY.** ⚠️ **That ruling still does not authorise an edit under THIS plan.** It authorises a replacement package with its own plan, its own premises table and its own review; O6's constraint is superseded by D531 rather than satisfied by it, and the distinction matters because O6's whole point was that a `sampler.py` change is not HC1 work and must not be smuggled in as if it were.
  - ⚠️ **The `1.8% of columns at tier 0 against 38.1% at tier 4` figures this item used to carry are REMOVED from it, second leg's m3.** They are a prior session's measurement of 2026-08-27, carried here from a register rather than re-run, and they were doing load-bearing work in the sentence that named `FLAG_DIVERGED` as the specific bit. Under `AGENTS.md`'s own premise-table rule, evidence is never a citation to another document. **The rollup mechanism stands on its own reading** (`sampler.py:48` `_MONOTONE_FLAGS` includes `FLAG_DIVERGED`, ORed at `:420`, with the seed-bit exemption at `:45-47` not extended to it), and it is a *mechanism* claim; the tier-over-tier rates are an OPEN measurement that O1 takes, against the captured headers, on the columns actually in the screenshot.

# Heatmap continuity and price compression

This plan answers two requests recorded verbatim in the brief:

> those vertical grey areas are making the heatmap hideous, I want it to be continuous.

> it looks like zooming out doesnt combine levels that are close to each other, levels just look closer together cause the price scale is changing, this makes it look smooth when its zoomed out and in. I want us to implement this in our own project.

The recommended result is a common background through unavailable time and price levels that compress to display resolution without a four-pixel minimum thickness. Missing observations remain missing. The renderer must never extend a resting wall through an interval merely because that wall existed before it.

The second change goes beyond changing a floor constant. This run found counterexamples to the brief’s candidate one-device-pixel floor: fixed bins can omit a clipped edge tick and paint a wall in a neighbouring pixel whose price interval does not contain that wall. The chosen reduction therefore follows the actual pixel interval.

The first recommendation is gated on attribution. It is a specified treatment for confirmed unavailable-time regions; it is not a verified diagnosis of the interior stripes in the supplied screenshot. If C1 identifies valid-book intensity variation as the complaint, HC1 must be replanned at that boundary. Changing the colour ramp or normalisation is not an authorised substitute.

⛔ **THAT GATE HAS NOW CLOSED AGAINST HC1, 2026-09-07, and this paragraph is the record of a recommendation that was withdrawn rather than shipped.** The attribution ran and returned a branch HC1 does not touch: the stripes are the `unconfirmed` dim carrying `FLAG_DIVERGED`, on NQ, at tier 2. HC1 is stopped and everything below about it is superseded design, kept because the reasoning is what a replacement package starts from. **Read the rest of the HC1 material as history.** HC2 is unaffected and the plan for it stands. Full evidence in the OPEN block's O1 entry and in premises P50 to P51b.

## Completion criteria

The implementation is complete only when all of these are demonstrated:

1. Every reported grey interval used for acceptance has a captured timestamp range, draw-region mapping, branch classification, and column evidence.
2. Confirmed unavailable-time regions use ground and produce no invented liquidity or liquidity readout.
3. Missing ring slots retain their scar treatment. Price regions outside the texture retain their existing unavailable-price treatment.
4. Price reduction includes every tick cell intersecting the displayed pixel, including clipped first and last cells.
5. A wall outside a pixel’s price interval cannot determine that pixel’s colour.
6. Hover names the largest observed level contributing to that pixel and reports the contributing tick range.
7. Changing DPR, resizing, panning, and re-deriving the texture preserve the pixel/hover contract.
8. Volume-profile and resting-band behaviour remains unchanged.
9. The baseline, red states, green states, mutations, performance measurements, and both review axes are recorded against explicit commits.
10. All verification gates pass, and any production acceptance is performed through the repository’s deployment procedure.

A background change alone cannot establish that historical book coverage has improved.

## Premises

All entries below were checked during this run. Source citations refer to the implementation at `32a6b839`; the relevant implementation paths were unchanged at the measured HEAD.

M1–M4 are the reproducible commands and outputs included later in this document. They are evidence from this run, not citations to earlier diagnoses. Synthetic dimensions in those probes are explicitly fixtures.

| ID | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P01 | HEAD had advanced to `04ff8c89` during the planning dispatch. | measured | `git rev-parse HEAD` returned `04ff8c89b085a4c6f199791d8855545d2fd66d5f`; `git log --oneline 32a6b839..HEAD` returned the dispatch-record commit. | 2026-09-07 |
| P02 | The inspected implementation paths were unchanged from `32a6b839`. | measured | `git diff --name-only 32a6b839 -- frontend src scripts services AGENTS.md` returned no paths. | 2026-09-07 |
| P03 | The supplied terminal screenshot is 1726 × 947 pixels. | measured | M1: `image (1726, 947)`. | 2026-09-07 |
| P04 | The terminal screenshot’s displayed time axis identifies 4 September. | observed | Visual inspection of `docs/Screenshots/Screenshot 2026-09-07 154752.png`, bottom axis. | 2026-09-07 |
| P05 | The inspected interior screenshot crop contains zero pixels equal to RGB(33,33,41). | measured | M1: crop `(53,106,1561,920)`, 1,227,512 pixels, `unseeded 0`. | 2026-09-07 |
| P05a | ⚠️ **P05 is TRUE and licenses nothing, because under P45 no raw shader triple can appear inside the plot at all. P46 is its control and returns the same zero for a colour that is certainly painted.** Do not argue from P05. | mechanism | P45, P46. Added 2026-09-07 by the second leg's M1. | 2026-09-07 |
| P06 | The same interior crop contains zero pixels equal to the dominant right-edge grey, RGB(39,38,46). | measured | M1: that crop returned `right_grey 0`. | 2026-09-07 |
| P06a | **P06 is the load-bearing half of the refutation, because RGB(39,38,46) is `uUnseeded` UNDER the shade** (P45 predicts (38.5,38.8,46.9)), so it is what unseeded actually looks like in the plot. | mechanism | P45 arithmetic against P07's observed colour. | 2026-09-07 |
| P06b | ⚠️ **P06's zero is CROP-SENSITIVE and is not a property of the interior.** On crop `(53,95,1563,918)` the same colour returns **1,578**, which is still far below the ~2,469 pixels a single 3 px full-height band needs, so the refutation holds either way. | measured | Counter over the PNG on that crop; 1,578. | 2026-09-07 |
| P07 | The right-edge control crop contains 58,887 pixels equal to RGB(39,38,46). | measured | M1: crop `(1562,110,1640,910)`, 62,400 pixels, `right_grey 58887`. | 2026-09-07 |
| P08 | A time-window column outside the ring intersection paints `uUnseeded`. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:98-102`. | 2026-09-07 |
| P09 | A sampled price row outside the texture paints `uUnseeded`. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:112-115`. | 2026-09-07 |
| P10 | A missing ring slot receives the scar treatment. | mechanism | `frontend/src/features/heatmap/engine/renderState.ts:62-70`; shader treatment at `HeatmapEngine.ts:119-121`. | 2026-09-07 |
| P11 | Either `FLAG_UNSEEDED` or `FLAG_NO_MID` produces the empty treatment. | measured | M2 invokes the actual `columnTreatment`: flags `2` and `128` each returned `empty`. | 2026-09-07 |
| P12 | The empty-treatment branch returns before the shader reads book levels. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:123-125`, before the book fetch at `:142`. | 2026-09-07 |
| P13 | Areas between draw regions are cleared transparently. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:749-753`, `:789-803`. | 2026-09-07 |
| P14 | Dark-mode unseeded colour is `[0.13,0.13,0.16]`. | mechanism | `frontend/src/features/heatmap/engine/palettes.ts:65-70`. | 2026-09-07 |
| P15 | Coarse UNSEEDED is computed from the contributing seed states rather than inherited by blanket OR. | mechanism | `src/booksmart/heatmap/sampler.py:48`, `:420-421`, `:459-466`. | 2026-09-07 |
| P16 | A coarse bucket can be marked partial when fewer samples contributed than expected. | mechanism | `src/booksmart/heatmap/sampler.py:452-457`. | 2026-09-07 |
| P17 | A missing mid produces a header-only `FLAG_NO_MID` frame. | mechanism | `src/booksmart/heatmap/column.py:118-122`. | 2026-09-07 |
| P18 | The ring indexes received timestamps as bucket closes. | mechanism | `frontend/src/features/heatmap/engine/ring.ts:37-47`; `HeatmapEngine.ts:384`. | 2026-09-07 |
| P19 | History selection uses server tiers of 1, 4, 16, 64, and 256 seconds. | mechanism | `src/booksmart/heatmap/sampler.py:43`; `repository.py:64-74`. | 2026-09-07 |
| P20 | The client installs the returned history period in the engine. | mechanism | `frontend/src/features/heatmap/chart/useChartHeatmap.ts:216`. | 2026-09-07 |
| P21 | Price-window scaling maps price directly to tick rows. | mechanism | `frontend/src/features/heatmap/engine/priceWindow.ts:53-60`. | 2026-09-07 |
| P22 | The current heatmap bin derives from CSS height and the four-pixel floor. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:577-580`. | 2026-09-07 |
| P23 | The drawing buffer height is rounded from CSS height multiplied by DPR. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:741-747`. | 2026-09-07 |
| P24 | The volume profile independently consumes the shared four-pixel floor. | mechanism | `frontend/src/features/chart/engine/profileBand.ts:80`, `:374`; `priceBins.ts:9`. | 2026-09-07 |
| P25 | The resting band has its own ten-pixel floor. | mechanism | `frontend/src/features/chart/engine/priceBins.ts:12`; `restingBand.ts` consumes `REST_MIN_ROW_PX`. | 2026-09-07 |
| P26 | Fixed heatmap bins use an absolute-tick phase. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:135`, `:585-588`. | 2026-09-07 |
| P27 | The existing heatmap reduction takes MAX of bid-plus-ask size within a bin. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:135-144`. | 2026-09-07 |
| P28 | The current shader reduction is capped indirectly by `MAX_BIN_TICKS = 64`. | mechanism | `frontend/src/features/chart/engine/priceBins.ts:15-21`; `HeatmapEngine.ts:137`, `:770`. | 2026-09-07 |
| P29 | `sampleAt` returns the winning level and the current fixed bin’s endpoints. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:618-638`, `:655-660`. | 2026-09-07 |
| P30 | The chart’s hover string consumes `binLo` and `binHi`. | mechanism | `frontend/src/features/heatmap/chart/useChartHeatmap.ts:74-80`, `:392-400`. | 2026-09-07 |
| P31 | The texture has 4096 rows and the client’s column stride has 2048 rows. | measured | M4 prints actual imported values: `TEX_ROWS:4096`, `BAND_ROWS:2048`. | 2026-09-07 |
| P32 | Point sampling visits 1362 of 4096 rows in the 1362-device-pixel fixture. | measured | M3: `pointSampledRows 1362`, `pointMissedRows 2734`. | 2026-09-07 |
| P33 | A fixed one-device-pixel-floor bin omits one row in the 1703-pixel, 4096-row fixture. | measured | M3: `fixedBin 3`, `fixedCovered 4095`. | 2026-09-07 |
| P34 | The fixed-bin candidate paints the third pixel with a wall outside that pixel’s interval in the six-tick fixture. | measured | M3: pixel `y=2`, `fixedMax 900`, intersecting ticks `[3,4]`, `footprintMax 0`. | 2026-09-07 |
| P35 | Pixel-interval reduction covers all 4096 rows in the 1703-pixel fixture. | measured | M3: `footprintCovered 4096`. | 2026-09-07 |
| P36 | A four-pixel-high view of 4096 rows needs 1024 intersecting rows per pixel. | measured | M3: `maxFetch 1024`; the 64-tick candidate covers only 256 rows overall. | 2026-09-07 |
| P37 | The actual current hover method returns the neighbouring wall in **M4's** six-tick fixture, which is the CURRENT code at bin 6. | measured | M4: querying price `103.5` returns price `102`, bid `900`, range `102..107`. ⚠️ **Wording corrected 2026-09-07, second leg's m6: "the six-tick fixture" names two fixtures, M3 at bin 2 (the candidate) and M4 at bin 6 (current), and the row read as if M4 had tested the candidate.** | 2026-09-07 |
| P38 | Changing texture filtering alone would not replace the explicit reduction. | mechanism | Integer texture allocation at `HeatmapEngine.ts:286-288`; explicit `texelFetch` at `:142`. | 2026-09-07 |
| P39 | Reseeding cycles a market-data subscription. | mechanism | `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:248-275`, which sends unsubscribe and subscribe requests. | 2026-09-07 |
| P39a | **Reseeding does NOT reconstruct historical columns**, which is the half that carries the rejection of reading 3. | mechanism | Same method: it sends subscription requests and nothing that writes history. ⚠️ **Split out 2026-09-07, first gate's G4.** Both halves are `mechanism` off the same method, so the label does not change; one row one claim exists precisely so an inference cannot ride in on a measurement's label, and here the second half is what a rejection rests on. | 2026-09-07 |
| P40 | Docker inspection was unavailable to this sandbox. | measured | `docker ps --format '{{.Names}}\|{{.Ports}}'` returned permission denied connecting to `npipe:////./pipe/docker_engine`. | 2026-09-07 |
| P41 | No browser surface was connected through the available browser tool. | measured | `await cua.getState()` returned `{"apps":[],"browsers":[]}`. | 2026-09-07 |
| P42 | The existing GPU gate starts Vite and writes screenshots. | mechanism | `frontend/scripts/headless-heatmap.mjs:111-114`, `:144-145`, `:183`. | 2026-09-07 |
| P43 | TypeScript build checking can write build metadata. | mechanism | `frontend/tsconfig.app.json:3` and `frontend/tsconfig.node.json:3` declare `tsBuildInfoFile`. | 2026-09-07 |
| P44 | The deployment configuration mounts `frontend/dist` into caddy. | mechanism | `deploy/docker-compose.caddy.yml:54`. The running mount was not independently inspected because of P40. | 2026-09-07 |
| P45 | **The chart paints a session shade over the whole plot**, so every plot pixel is `0.955*shader + 0.045*(155,163,173)`. | mechanism | `ChartEngine.ts:1224-1235`: `fillStyle` mixes `C.mid` at 0.045 and `fillRect(ax, 0, bx - ax, H - padB)` covers the plot, one band per session. `C.mid` is `--ink-mid` `#9BA3AD` at `tokens.css:20` and `lib/colors.ts:57`. **Added 2026-09-07, second leg's M1. Any pixel test on a composited screenshot must strip this first.** | 2026-09-07 |
| P46 | **Raw ground RGB(5,5,8), a colour certainly being painted, returns ZERO on the interior crop, while its shaded form (12,12,15) returns 116,148.** | measured | Counter over the PNG, crop `(53,95,1563,918)`. This is the control for P05: the healthy case returns the same observation, so P05's zero is not evidence. | 2026-09-07 |
| P47 | **The bands are the `unconfirmed` treatment at branch level.** 11 exact bright-to-dim pairs among the 60 commonest interior colours, all within 1.8 units per channel of a constant 0.45 mix toward ground; 874 of 1,510 columns more than 80% dim in 57 runs quantised at 3 px. | measured | Shade-stripped pair search over the PNG, reproduced from the second leg's B1. | 2026-09-07 |
| P47a | **A constant mix fraction across seven hues excludes a ramp move and excludes the A-D5 partial bucket**, because both act by lowering `t`, and `t` moves along the thermal ramp so it shifts hue. | mechanism | The seven principal bright members span 167 degrees of hue (66.1, 98.5, 153.8, 208.4, 216.6, 227.0, 232.8) and each keeps its hue. Ramp stops at `palettes.ts:27-35`. **Separate row from P47: P47 is the observation, this is the inference, and the inference is not `measured`.** | 2026-09-07 |
| P48 | **What P47 does NOT establish**: which of `FLAG_SUSPECT` 0x08, `FLAG_DIVERGED` 0x10 or `FLAG_UNCONFIRMED` 0x20 is set, or whether it arrived through the rollup. | mechanism | `ring.ts:50-61`: `RingSlot` keeps `flags` and `scaleRef` and drops `tier` and `source_count`, so a PNG cannot answer it and neither can the ring. This is O1's remaining half. **Also the row m3 asked for**, since C1's capture instruction depends on it. | 2026-09-07 |
| P49 | **The GPU gate runs on SwiftShader, a CPU software rasteriser, and the real GPU is reachable from headless Playwright with `--use-angle=d3d11 --use-gl=angle --enable-gpu`.** | measured | `UNMASKED_RENDERER_WEBGL` over four launch configurations on this host, 2026-09-07. Bare launch returns `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), SwiftShader driver)`; the flagged launch, `--headless=new --disable-software-rasterizer`, and headed mode all return `ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)`. Chromium 149.0.7827.55, DPR 1, `MAX_TEXTURE_SIZE` 8192 on SwiftShader. **This is O4's acceptance device, and it closes M3's first requirement.** | 2026-09-07 |
| P49a | **C5's timing harness therefore needs its own launch configuration**, because a software rasteriser measures the CPU and this change's saving is in fragment fetches. | mechanism | Inference from P49, filed separately because it is an inference. It is not `measured`: no timing has been taken on either backend yet. | 2026-09-07 |
| P50 | **The flag is `FLAG_DIVERGED` 0x10.** On GC, `FLAG_SUSPECT` is 0.00% at every tier, `FLAG_UNCONFIRMED` is flat at 5.93% to 6.43%, and `FLAG_DIVERGED` runs 3.20% to 26.28%. | measured | `select ... count(*) filter (where (get_byte(frame,5)&16)>0) ... from public.heatmap_columns where instrument='GCZ6' group by tier`, 544,735 tier-0 columns over 2026-08-31 to 2026-09-07. Header offset 5 is the `flags` byte, `column.py:43`. **The flat `FLAG_UNCONFIRMED` is the internal control**: both bits reach the same dim branch through `UNCONFIRMED_FLAGS`, so a rendering artefact would move them together, and only the one in `_MONOTONE_FLAGS` grows with tier. | 2026-09-07 |
| P50a | **The tier gradient is present on all three products.** Tier 0 to tier 4 `FLAG_DIVERGED`: GC 3.20% to 26.28% (8.21x), ES 0.92% to 7.46% (8.11x), NQ 17.24% to 55.33% (3.21x). | measured | Same query over `ESU6` and `NQU6`. ⚠️ **The clause "and their base rates span 19x" is REMOVED from this row, 2026-09-08.** A tier-0 column is one observation on GC and ES and twenty on NQ (P52, P53), so the three base rates are not the same quantity and no ratio between GC or ES and NQ is meaningful. The GC-to-ES half stands. **The observation is unchanged; only the comparison drawn from it is withdrawn.** | 2026-09-07 |
| P50b | **The amplification is a property of the CODE, not of the tape.** Solving `1-(1-p_fine)^k = p_coarse` for the effective independent sources per 4x widening gives GC and ES **2.211 and 2.215** at the 64s-to-256s step, and they track within 0.1 at every step, despite ES's base rate being 3.5x lower. A tape property would scale with the base rate. NQ's 1.448 is saturation, which is the expected deviation at a 42.69% input. | mechanism | Arithmetic over P50a; script kept at the scratchpad path named in C1. `k` rises 1.27, 1.60, 2.04, 2.21 as the bucket widens, consistent with divergence episodes of a characteristic duration. **This is the inference, filed separately from P50a which is the observation.** ⚠️ **PARTLY WITHDRAWN 2026-09-08. The GC and ES half stands and is strengthened by P62; the NQ reading is WRONG.** NQ's 1.448 is not saturation, it is the composition effect of P61a: NQ's tier gradient is a changing mix of full and short buckets, not amplification of either. The row is corrected rather than deleted because its GC-to-ES agreement within 0.1 is what still carries D531. | 2026-09-07 |

| P51 | **The screenshot is NQ, not GC or ES**, and its window is 2026-09-04 09:56 to 11:56 UTC. | measured | Direct observation of `docs/Screenshots/Screenshot 2026-09-07 154752.png`: the `NQ · NASDAQ` header tab is the selected one, and the price axis runs 29632.00 to 29706.00, which is NASDAQ range and not gold's 4477 or the S&P's 7715. The axis reads `4 Sept 11:56` to `4 Sept 13:55` and the corner label is `CAT`, UTC+2. **This closes the `Product and exact instrument` line of C1's capture list.** | 2026-09-07 |
| P51a | **In that exact window the dim treatment is `FLAG_DIVERGED` and nothing else.** `pct_dim` equals `pct_diverged` to the last decimal at all five tiers, 32.28, 42.58, 58.33, 80.56, 92.59; `FLAG_UNCONFIRMED` is 0.00% at every tier and so is `FLAG_SUSPECT`. | measured | Same query as P50, `instrument='NQU6'` and `ts` in `[2026-09-04 09:56Z, 11:56Z)`, 6,889 tier-0 columns. **An exact identity between the two columns leaves no room for a second contributing bit**, so this is stronger than P50's inference from a flat rate. | 2026-09-07 |
| P51b | **The screenshot rendered at tier 2, 16 s buckets**, so the bands the operator is complaining about carry a rollup that has already amplified divergence from 32.28% to 58.33%. | mechanism | Two instruments sharing no code path agree, each by its own criterion. Dim-pixel count: tier 2 predicts 880.8 against 874 observed, **+0.8%**, where tiers 0, 1, 3 and 4 predict -44.2%, -26.4%, +39.2% and +60.0%. Column width: tier 2 draws one column **3.50 px** wide against P47's measured 3 px quantum with 26 runs of exactly 3, where the others draw 0.22, 0.87, 13.98 and 55.93 px. Script at the scratchpad path named in C1. **The mean dim run falls out as 4.4 columns, 70 s of chart time**, which is a plausible divergence-episode length and corroborates P50b independently. ⚠️ **Read the 70 s as an UPPER estimate, 2026-09-08.** It is derived from run length after the rollup, and P59 shows a sampler stall merges two unrelated episodes into one, so the figure inherits that merging. | 2026-09-07 |

The rows below are HC1b's, added 2026-09-08. P52 to P59a establish the first defect, P60 to P63 the second, and P64 to P68 the design constraints the package is built on.

| P52 | **NQ samples the book at 50 ms; GC and ES sample it at 1000 ms.** | measured | `docker inspect` for `HEATMAP_SAMPLE_INTERVAL_MS` over the three product containers: set to `50` on `booksmart-booksmart-nq-1`, absent on `booksmart-booksmart-1` and `booksmart-booksmart-es-1`, where `config.py:498` defaults it to 1000. | 2026-09-07 |
| P52a | That split is declared in a tracked file, so changing it is a compose edit and a recreate, not an operator `.env.prod` write. | mechanism | `docker-compose.yml:206`, under the NQ service. Its own comment at `:189-199` records why: `.env.prod` is shared by all three products and cannot express a one-product rollout at all. **This corrects an assumption I nearly wrote into this plan**, which was that the cadence was an env value out of reach of this session. | 2026-09-08 |
| P53 | **A one-second NQ column carries 20 sources; a GC or ES column carries 1.** | measured | `get_byte(frame,38)+256*get_byte(frame,39)` grouped by tier over `public.heatmap_columns`: NQ tier 0 max 20; GC and ES tier 0 min and max both 1. Offset 38 is `source_count`, `column.py:43`. **Independent instrument from P52**: this is the wire, that is the setting, and they agree. | 2026-09-07 |
| P54 | **Every tier accumulates every raw sample independently, not hierarchically.** | mechanism | `sampler.py:397` `for tier in range(len(self._tiers))`, with `:419` `tier_state.sources += 1` and `:420` `tier_state.flags \|= flags & _MONOTONE_FLAGS` inside that loop. A tier-4 bucket therefore ORs 5,120 raw samples on NQ and 256 on GC. | 2026-09-07 |
| P55 | **`BboDivergenceMonitor` times its dwell on the wall clock, from the first OBSERVED disagreement.** | mechanism | `divergence.py:87-94`: `now_ms = round(self._monotonic() * 1000)`, `_since_ms` set on the first disagreeing sample, then `if now_ms - self._since_ms < self.dwell_ms: return 0`. `dwell_ms` defaults to 100. | 2026-09-07 |
| P56 | **An episode ends only on an OBSERVED agreement or an incomparable reading.** | mechanism | `_end_episode()` is called on the `not _comparable(...)` branch and on the `quote.bid == bid and quote.ask == ask` branch, and nowhere else. Unobserved time neither ends an episode nor fails the dwell. | 2026-09-07 |
| P57 | **One continuous 150 ms disagreement fires once at a 50 ms cadence and is invisible at 1000 ms.** | measured | Probe A, `<scratchpad>/dwell_probe.py`: identical scripted truth in both rows, injected monotonic clock, no socket, no subprocess, no sleep, no database, and no wall clock. NQ cadence 1 firing, GC cadence 0. | 2026-09-07 |
| P58 | **Two separate 60 ms disagreements 1000 ms apart, with agreement between them, fire zero times at 50 ms and once at 1000 ms.** | measured | Probe B, same harness. The coarse cadence never observes the agreement, so P56 leaves the episode open while P55's wall clock spans both events. **The firing is manufactured: no disagreement in that timeline lasted 100 ms.** | 2026-09-07 |
| P59 | **With the truth held identical and the cadence held identical, one 950 ms sampler stall turns zero firings into two.** | measured | Probe C, same harness, `gaps=(950, 50)`. Both rows at 50 ms; the only difference between them is one skipped interval. ⚠️ **This arm silently did not run on its first draft** and returned 0 vs 0, which reads exactly like a refutation: its trigger `t == 40` never lands on a 50 ms grid. **A probe returning the expected-if-false answer must first be checked for having run at all.** | 2026-09-07 |
| P59a | The effective detection threshold is therefore about `max(dwell_ms, sample_interval_ms)`: 100 ms on NQ; 1000 ms on GC and ES. | mechanism | Inference from P55, P57 and P52, filed apart from the probe rows because those are the observations and this is the reading. **The detector answers a different question per product**, which is what makes any cross-product rate comparison invalid. | 2026-09-07 |
| P60 | **On NQ, divergence is INVERSELY related to `source_count`, with a 6x cliff between 19 and 20.** | measured | Grouped by `source_count` over NQ tier 0: 1 source n=345 at 44.3%, 2 to 15 sources at 85 to 90%, 19 sources n=18,503 at 60.8%, 20 sources n=501,092 at **10.0%**. | 2026-09-07 |
| P61 | **On NQ, full buckets fall with tier while short buckets stay flat across a 256-fold width range.** | measured | Full buckets: 10.00, 9.13, 9.01, 6.39, 0.82% at tiers 0 to 4. Short buckets: 74.02, 72.63, 70.96, 70.98, 74.16%. Short share of all buckets: 10.5, 19.0, 32.9, 54.3, 72.2%. | 2026-09-07 |
| P61a | **NQ's 3.21x tier gradient is therefore a composition effect, not amplification.** | mechanism | Reweighting P61's two populations by P61's short shares reproduces the recorded 17.24% at tier 0 and 55.33% at tier 4. A flat short-bucket rate across a 256-fold width cannot be the OR amplifying anything. **P50a's observation stands; the reading drawn from it does not.** | 2026-09-07 |
| P62 | **On GC and ES every tier-0 bucket is full, so their gradient is uncontaminated by that composition effect.** | measured | `min(source_count) = max(source_count) = 1` at tier 0 on both. Full-bucket `FLAG_DIVERGED` rises GC 3.11 to 24.03% (7.7x) and ES 0.89 to 5.81% (6.5x) across tiers 0 to 4. | 2026-09-07 |
| P62a | That residual gradient is the unthresholded OR, and it is the defect D531 named. | mechanism | P54 with P62: once the composition effect is excluded by construction, nothing but the OR remains to grow the rate with bucket width. **D531 survives D532's correction as the second defect.** | 2026-09-07 |
| P63 | **In the screenshot's own window, 70% of the bands are short buckets, and they diverge 6.7x more than the full ones.** | measured | NQ tier 2, 2026-09-04 09:56 to 11:56Z: 129 full buckets at 11.63% against 303 short buckets at **78.22%**, mean `source_count` 288.8 against an expected 320. | 2026-09-07 |
| P64 | **Routing the mixed case to `FLAG_UNCONFIRMED` would change nothing the operator can see.** | mechanism | `renderState.ts:44-48` sets `UNCONFIRMED_FLAGS = FLAG_UNCONFIRMED \| FLAG_SUSPECT \| FLAG_DIVERGED`, and `HeatmapEngine.ts:158-160` mixes 0.45 toward ground for the whole set. **This refutes the seed-bit analogy as the NEXT block proposed it**, which assumed the middle state is visually distinct from the strong one. | 2026-09-08 |
| P65 | **`reserved1` at header offset 37 is spare in production and asserted zero by exactly three tests.** | measured | `column.py:145` packs a literal `0`; `:155` unpacks it to `_reserved1` and discards it; `bkh2.ts` never reads offset 37. Asserted zero at `tests/heatmap/test_column.py:82`, `frontend/src/features/heatmap/bkh2.test.ts:97` and `frontend/src/features/heatmap/engine/columnSource.contract.test.ts:60`. | 2026-09-08 |
| P66 | **No decoder validates the `version` byte, so a bump is free at both decoders and inert until a reader branches on it.** | measured | `column.py:157` raises on `magic` alone and passes `version` through untested; `bkh2.ts:74` reads it into the struct and nothing branches on it. `VERSION = 2` at `column.py:19`, asserted at `test_column.py:70`, `test_column.py:213` and `bkh2.test.ts:200`. | 2026-09-08 |
| P67 | **The threshold `f` cannot be calibrated from stored data, because no per-bucket diverged count exists to calibrate against.** | mechanism | `sampler.py:420` ORs a bit and `_TierState` carries `sources` but no diverged count, so every stored frame carries one bit and not a proportion. **This is a blocker on any `f` chosen now, and it is why stage 2 below observes before stage 3 decides.** | 2026-09-08 |
| P68 | **A sampler stall is SUFFICIENT to manufacture firings with no change in the truth. Its share against a common cause is NOT measured.** | not measured and it matters | P59 establishes sufficiency deterministically. Whatever stalls the sampler could independently disturb the book, and nothing here separates the two: **P63's 78.22% would be produced by either.** Stage 2 is what measures the split. | 2026-09-08 |

⚠️ **P69 to P78 were added 2026-09-08 after the Codex review returned REJECT. Its blocker 1 was that P57 to P63 cite a scratchpad probe and give results without the query that produced them, so none of it is reproducible by a reader.** That is sustained and fixed here rather than argued with: **the queries are now a tracked artifact at `scripts/heatmap_flag_survey.sql`**, every row below names the query inside it, and the file's header carries the one invocation that runs all nine. The rows above keep their original figures and dates; where a recorded query disagrees with one, the disagreement is recorded rather than smoothed over (P72).

| P69 | **The sampler fires a late slot with no sleep at all, so ordinary jitter produces observation gaps from just under one period to nearly two.** | mechanism | `sampler.py:239-244`: `delay > 0` sleeps, `delay < -period` re-anchors, and everything between those two falls through to take the slot immediately. **This refutes the gap rule this plan specified at `6c4d5971`**: a `gap > interval_ms` restart fires on healthy scheduling, so the detector would never reach its dwell. Codex blocker 6 said so and understated it. | 2026-09-08 |
| P70 | **One skip path already drives the monitor, deliberately, and three do not.** | mechanism | `sampler.py:274-277` calls `self._extra_flags()` before its `continue`, under a comment naming it F1's fix because "the monitor is stateful". The three that do not: `:242-244` re-anchor, `:255-266` resync, `:281-294` failed slot. **The fix completes an existing decision rather than introducing a new one.** | 2026-09-08 |
| P71 | **Rows already persisted carry `FLAG_DIVERGED` with `reserved1` at zero, and no row anywhere has a non-zero `reserved1`.** | measured | `scripts/heatmap_flag_survey.sql` Q5: flagged with byte 37 zero, NQ 108,047, GC 20,593, ES 3,914; non-zero byte 37, zero on all three. **This refutes this plan's Q2 reasoning at `6c4d5971`**, which claimed both zero readings carry a clear flag. Codex blocker 7. | 2026-09-08 |
| P72 | **The screenshot window re-measured from a recorded query: 129 full buckets at 11.63%, 303 short at 78.22%.** | measured | `scripts/heatmap_flag_survey.sql` Q4. Counts and both rates reproduce P63 exactly. ⚠️ **The mean `source_count` does not: P63 records 288.8 and the query returns 298.1 over the identical 432 rows.** P63's figure has no recorded query, so it cannot be re-derived and the reproducible number stands. **This is Codex blocker 1 demonstrated on this plan's own evidence rather than in the abstract**, and it is why the artifact exists. | 2026-09-08 |
| P73 | **`FLAG_PARTIAL` is the short-bucket signal, by construction, and is already in every persisted frame.** | mechanism | `sampler.py:456-457`, `if tier_state.sources < expected: flags \|= FLAG_PARTIAL`, with the comment "recomputed here, never inherited". | 2026-09-08 |
| P73a | The identity holds on the wire as well as in the source. | measured | `scripts/heatmap_flag_survey.sql` Q6 gives NQ tier-0 `pct_partial` 23.72% for 2026-09-04; Q8's run lengths sum to 19,563 short buckets of 82,464, which is 23.72%. Two independent computations, same figure. **Filed apart from P73 because that is the mechanism and this is the observation.** | 2026-09-08 |
| P74 | **Short buckets cluster: 5,538 runs covering 19,563 buckets, mean run 3.53 s, longest 178 s, 2,919 singletons.** | measured | `scripts/heatmap_flag_survey.sql` Q8 and Q9, NQ tier 0, 2026-09-04. A 178 s run is a stall by any reading; a singleton is consistent with one lost slot **or** with Codex blocker 5's bucket that starts partway through its period. **The distribution constrains the attribution and does not settle it**, which is why O9 stays open. | 2026-09-08 |
| P75 | **Normal-session flag rates by product and tier, the package's before-measurement.** | measured | `scripts/heatmap_flag_survey.sql` Q6 and Q7, 2026-09-04, 82,464 NQ tier-0 columns. `FLAG_DIVERGED` NQ 34.06 to 74.38% across tiers 0 to 4, GC 15.03 to 42.90%, ES 0.51 to 12.04%. `FLAG_UNCONFIRMED` NQ 21.18 to 22.22%, GC 25.13 to 26.23%, ES 15.42 to 16.36%. | 2026-09-08 |
| P75a | **Two flags share one any-of aggregation over the same buckets; one climbs with tier on every product and the other is flat on every product.** | mechanism | `sampler.py:420` for `FLAG_DIVERGED` and `:465-466` for `FLAG_UNCONFIRMED`, both any-of over the bucket's sources. With the aggregation held common, the difference is in how long-lived the underlying condition is: an unconfirmed seed spans whole buckets, a divergence episode does not and is smeared by the OR. **This replaces P61a's reweighting argument, which Codex finding 4 correctly rejected as unable to show a within-population contribution.** | 2026-09-08 |
| P76 | **`FLAG_DIVERGED` is not the only bit greying the chart. Removing all of it leaves NQ tier 2 at 21.38% grey against 61.23% today.** | measured | `scripts/heatmap_flag_survey.sql` Q7, `pct_grey` against `pct_unconfirmed`. The render predicate is `FLAG_UNCONFIRMED \| FLAG_SUSPECT \| FLAG_DIVERGED` (P64), so the residue is real and this package does not touch it. **Scope consequence in O11.** | 2026-09-08 |
| P76a | ⚠️ **P76 read 11.23% until 2026-09-08 and that was MY arithmetic error, not the review's and not the query's.** | mechanism | 11.23% is Q7's `pct_grey_not_div`, which counts columns grey **and not diverged**. The residue after a divergence fix is every column carrying `FLAG_UNCONFIRMED`, which also includes the ones currently carrying **both** bits; those stay grey because unconfirmed alone greys them. The two differ by exactly the overlap, measured at 6,489 of 82,464 NQ tier-0 columns. **The correct residue is `pct_unconfirmed`**: NQ 21.18 / 21.24 / 21.38 / 21.66 / 22.22% across tiers 0 to 4. Line 25 of the STATUS block had 21.2% and was right; three other sites were wrong and are corrected. | 2026-09-08 |
| P79 | **The unconfirmed residue is a handful of multi-hour blocks per day, not scattered noise, and none of them fall in the screenshot window.** | measured | Ad-hoc run-length query over `public.heatmap_columns`, tier 0, 2026-09-04. NQ 9 runs / 17,467 s / mean 1,940.8 / max **7,641 s** (21:00:37 to 23:08:03, which is the last row of the day, so the run is still open at the boundary). GC 5 runs / 20,754 s / max 11,960 s. ES 12 runs / 12,715 s / max 7,627 s. NQ's earliest run starts **11:59:09**, three minutes after the operator's screenshot window closes, which is why P51a independently read `FLAG_UNCONFIRMED` at 0.00% in that window. **So HC1b fixes the reported screenshot completely**; the 21% is a daily average earned at other times of day. | 2026-09-08 |
| P80 | **`SeedState.UNCONFIRMED` is derived fresh on every call and means the book has had no confirmed snapshot for `SEED_WAIT_SECONDS`. It is a true report.** | mechanism | `feeds/rithmic/order_book.py:213-230`. `seed_state()` returns UNCONFIRMED only when `_seeded` is false and `now - _unseeded_since >= SEED_WAIT_SECONDS`; the docstring records that a latch was deliberately removed so a book that reseeds recovers. `mark_unseeded` (`:232-238`) moves the flag and **does not clear the book**, because clearing would blank the analytics pipeline and emit spurious level-removal events on the live signal path. **So during those blocks a shared book keeps serving levels that are not a confirmed image.** Consumers of `seed_state()` are two, both in `sampler.py` (`:169`, `:465`); the underlying `_seeded` condition is not surveyed here. | 2026-09-08 |
| P77 | **`FLAG_SUSPECT` never fires. It is 0.00% on all three products at all five tiers.** | measured | `scripts/heatmap_flag_survey.sql` Q7, `pct_suspect`. The render's three-bit predicate is effectively two bits in production. **Not acted on here**, and noted because a reader of `renderState.ts` would assume otherwise. | 2026-09-08 |
| P78 | **The `reserved1` byte cannot express an exact fraction above tier 0.** | mechanism | At NQ tier 4 there are 5,120 sources, so `max(1, round(255n/5120))` maps counts 1 to 30 onto 1, and 5,119 and 5,120 both onto 255. At tier 0 with 20 sources it is `round(12.75n)`, which is distinct and invertible for every `n`. **This is why `f` is calibrated at tier 0**, and it sustains Codex finding 8. | 2026-09-08 |
| P81 | **NQ tier-0 divergence varies by a factor of 3.5 across five pre-fix trading sessions.** | measured | `scripts/heatmap_flag_survey.sql` Q11, US RTH 13:30 to 20:00Z: 09-01 64.73%, 09-02 18.53%, 09-03 50.03%, 09-04 64.28%, 09-08 18.39%. Over 04:00 to 20:17Z the same five read 33.60 / 12.71 / 24.11 / 44.57 / 15.14%. Every one of the five is pre-stage-1, so the spread is session variation and not an effect of anything. | 2026-09-08 |
| P82 | ⛔ **The pre-registered tier-0 prediction sits BELOW the arithmetic floor of a perfect stage-1 fix, so no quality of implementation can reach it.** | mechanism | The outcome table predicts 34.06% falls toward "roughly 8%". Q10 for 2026-09-04 decomposes that 34.06% exactly: full buckets 21.36% over 76.28% of columns, short buckets 74.90% over 23.72%, and `0.7628*21.36 + 0.2372*74.90 = 34.06`. Stage 1 can only make a short bucket behave like a full one, which floors the result at **21.36%**. The 8% is Q2's **all-history** full-bucket rate of 8.43%, a different population from the single day the 34.06% was read on. The achievable fall is 12.7 points, not 26. | 2026-09-08 |
| P83 | **The same prediction is sound at tier 2, which is why the tier-0 error survived review.** | mechanism | Q10 for 2026-09-04 tier 2: full 12.37% over 44.53% of columns, short 80.21% over 55.47%, and `0.4453*12.37 + 0.5547*80.21 = 50.00`. A perfect fix floors at 12.37%, a fall of 37.6 points, and the table's tier-2 row claims only "falls", which holds. The defect is confined to the tier-0 row's numeric target. | 2026-09-08 |
| P84 | **The within-session full-versus-short contrast holds on every trading session measured, in both windows, and never reverses.** | measured | Q11 plus the 04:00 to 20:17Z run. Short-bucket divergence exceeds full-bucket divergence on all five sessions: RTH ratios 1.54 / 3.71 / 2.47 / 1.26 / 4.06, and 04:00 to 20:17Z ratios 2.95 / 6.24 / 5.70 / 2.38 / 5.31. The magnitude moves; the sign does not. **It is a paired comparison inside one session, so P81's variation cannot reach it.** | 2026-09-08 |
| P85 | **2026-09-04, the session every premise from P69 to P78 was measured on, is the most extreme of the five.** | measured | Five-day tier-0 comparison, 04:00 to 20:17Z. GC divergence 16.97% on 09-04 against 0.61 / 0.38 / 0.52% on 09-01 to 09-03 and 0.12% on 09-08, a 30x anomaly. GC unconfirmed 16.61% on 09-04 and 0.00% on all four other days. NQ short-bucket share 28.85% against 10.51 to 16.76%. **This does not falsify those premises**, most of which are mechanism, but every RATE among them is an extreme draw rather than a typical one. | 2026-09-08 |
| P86 | **The 19.8% unseeded on 2026-09-08 is ONE contiguous block, 00:00 to 04:00Z, at 100% on all three products.** | measured | `scripts/heatmap_flag_survey.sql` Q12 for 2026-09-08. Hours 00 to 03 read 100.0 / 100.0 / 100.0 across NQ, GC and ES; hour 04 reads 0.3 / 0.6 / 0.6 and hours 05 to 19 read 0.0. It is neither a rate change nor scattered noise. | 2026-09-08 |
| P86a | ⚠️ **Whether that block is a FAULT is not established, and the holiday explanation is not excluded.** | not measured | The block is the evening directly after Labor Day, a session `scripts/tape_coverage.py` scores at 240 expected minutes against 973 on a normal day, at 1% live-written. A book with no confirmed snapshot after a shortened holiday session is what the healthy case also produces. **The refuting query is Q12 on a session that does not follow a non-trading day, and it has not been run.** Evidence handed to D534's `diagnose`; not reportable as an incident. | 2026-09-08 |
| P87 | **The instrument returns 0.00% on a closed market, which is the control saying it is not simply always positive.** | measured | Q11: 2026-09-05 (Saturday) and 2026-09-07 (Labor Day) both return `all_pct` 0.00 over 17,763 and 23,400 tier-0 RTH columns, with short-bucket shares of 0.03% and 0.21%. Columns are still written; nothing disagrees because nothing is flowing. | 2026-09-08 |

⚠️ **Four rows above this block combine an observation with a conclusion, which Codex finding 3 called out and which the one-row-one-claim rule forbids. They are corrected here rather than edited in place, because they are dated records and the correction is itself evidence.**

| P53a | P53 reads "a one-second NQ column carries 20 sources". **The measurement was a maximum.** | measured | `scripts/heatmap_flag_survey.sql` Q1: 20 is the modal and maximum value, holding for 465,188 of 512,319 NQ tier-0 columns, which is 90.8%. The remaining 9.2% carry 1 to 19. **P60 in the same table already contradicted the unconditional reading.** | 2026-09-08 |
| P54a | P54 reads "a tier-4 bucket ORs 5,120 raw samples on NQ". **That is the expected capacity, not the observed count.** | measured | `scripts/heatmap_flag_survey.sql` Q2: 67.40% of NQ tier-4 buckets are short of expected. The mechanism in P54 is unaffected; only the count is. | 2026-09-08 |
| P62b | P62a reads "nothing but the OR remains". **That exclusive claim is withdrawn.** | mechanism | Codex finding 4: full and short buckets at different tiers are different selected populations, so reweighting reproduces a marginal rate without showing what the OR contributes inside either. P75a is the replacement and it claims a contribution, not an exclusion. | 2026-09-08 |
| P66a | P66 reads "a bump is free". **The decoder behaviour is measured; "free" is the conclusion drawn from it.** | mechanism | Free means no reader branches on `version` today, so nothing changes behaviour when it moves. It does not mean costless: it spends the one-way door of a format version, which is worth spending only where a reader must tell the cohorts apart. **P71's in-band discriminator means stage 2 does not need one**, which is the whole of Q2. | 2026-09-08 |

These premises do **not** establish their duration, a normal-session gap percentage, actual chart DPR, or GPU performance. ⚠️ **O2 is now partly discharged by P71 to P77**, which are that normal-session survey; O3 and O4 remain. ⚠️ **They no longer fail to establish the branch: O1 is CLOSED**, see the OPEN block and C1's rank 1.

## What this run changes about the brief

The source confirms three `uUnseeded` returns and one separate scar return in the four-site table. An out-of-ring edge can occur at the edge of any draw region, not just the whole canvas. ⚠️ **The sentence that stood between those two, "their geometry is not sufficient to identify the screenshot's cause", is now FALSE and is corrected here rather than deleted.** It is true of geometry alone and false of the screenshot, because the four-site table was not the whole set: there are seven branches, and once the chart's session shade is undone the screenshot identifies which one at branch level. See the amended C1 table.

The screenshot is dated 7 September by filename, but its displayed chart time is 4 September.

⚠️ **The claim that used to follow, "its interior crop lacks both the shader's nominal grey and the dominant grey found at the right edge", is HALF VACUOUS, and the correction matters more than the sentence.** The chart paints a session shade over the whole plot at 0.045 of `#9BA3AD` (`ChartEngine.ts:1224-1235`, `tokens.css:20`), so **no raw shader triple can appear anywhere inside the plot**. 🔑 **The control that settles it costs one query and was never run: raw ground RGB(5,5,8), a colour certainly being painted, also returns ZERO on the interior crop, while its shaded form (12,12,15) returns 116,148.** The healthy case returns exactly the observation that was read as evidence, which is this repository's own rule about an absence applied to an instrument rather than to a table. **The refutation survives on the other half**: the right-edge control RGB(39,38,46) is shaded `uUnseeded`, predicted (38.5,38.8,46.9), and that is what unseeded looks like inside a shaded plot. Its interior count is **1,578** on the crop x 53-1563, y 95-918, not zero; a single 3 px full-height band would need about 2,469 pixels, so 1,578 scattered pixels cannot form one. **Any future pixel test on a composited screenshot must strip the shade first.**

It remains true that the screenshot is composited output and that neither its columns nor its rendering state were captured with it, so what it cannot say is which flag bit is set and whether it arrived through the rollup.

The rollup claim also needs narrower wording. UNSEEDED means all **contributing** seed states were unseeded. A partial bucket can have missing expected samples. That flag alone cannot establish that every instant in the bucket was observed to be unseeded.

D500’s height remains an earlier measurement. This run used 1362 as a synthetic input and reproduced the current bin of 13; it did not remeasure a 1362-pixel chart canvas. Point sampling at 1362 pixels over 4096 rows omits 2734 rows, approximately two thirds. “Twelve of every thirteen rows” is not the point-sampling count for that geometry.

Finally, the four-CSS-pixel choice was deliberate. DPR 2 makes its physical pixel count larger, but that does not independently prove a perceptual defect twice as strong. The new request changes the desired display policy.

## Decisions and trader tradeoffs

### HC1: ground through unavailable time

Accept reading 1, **paint the gap as ground**, for confirmed unavailable-time branches. Keep the source classifications intact.

| Branch or region | Planned treatment | Consequence |
|---|---|---|
| `k < 0 || k >= uCount` | Change its return to `uGround`. | Unavailable history and an unobserved right edge no longer form grey columns. No book is stretched into them. |
| `meta.g == empty` | Change its return to `uGround`. | UNSEEDED and NO_MID columns remain unreadable as liquidity. |
| `meta.g == scar` | Preserve `uScar`. | Missing received columns retain their existing conspicuous loss cue. |
| Price interval wholly outside the texture | Preserve `uUnseeded`. | The unavailable-price boundary remains visible. This task does not widen the captured band. |
| Between draw regions | Preserve transparent clearing. | Closed-session geometry is not filled with invented time. |

The trader loses the at-a-glance distinction between an unseeded/no-mid interval and a valid interval containing no visible size. That is the material cost of HC1. Flags remain available to diagnostics, and hover must continue returning no liquidity for unavailable columns, but those facts do not replace the lost visual cue.

Do not introduce a new legend, status rail, setting, or tooltip vocabulary in this package. The proposed UI decision is the simple ground treatment and its stated loss of information. If that loss is unacceptable at O5, revise HC1 before implementation.

Reject reading 2, **carry the last column forward**. It represents persistence of orders through time the system did not observe. The previous wall may have been cancelled, moved, or traded. A distinct carried-data visual treatment would be a different product decision; this plan does not propose it.

Reject reading 3, **reseed as this rendering fix**. The existing lever changes a current subscription; it does not recover the historical observations missing from this screenshot. No current seeding fault was measured here. If C1 finds a server or feed cause, record the boundary evidence and stop that implementation branch. Do not add automatic reseeding, change its policy, or modify server tiering.

HC1 must not be reported as resolving the operator’s pictured complaint until O1 ties that complaint to the branches it changes.

### HC2: reduce over each device pixel’s price interval

Accept the operator’s outcome: changing the price scale should compress levels without imposing a minimum block height.

Keep MAX as the display reduction, but replace fixed price bins with the actual pixel footprint. This retains an observed wall when several tick cells share a pixel. It also avoids assigning that wall to a neighbouring pixel merely because both pixels sampled the same fixed bin.

| Option | Decision | What the trader loses |
|---|---|---|
| Keep D500’s four-CSS-pixel bins | Reject. The fixed bins impose the block thickness being removed, P22 and P27. | Nearby prices remain indistinguishable across those bins. |
| Force one tick per sample | Reject. P32 demonstrates omitted rows during minification. | Resting walls between samples disappear entirely. |
| Give the heatmap a one-device-pixel floor while retaining fixed bins | Reject. P33 and P34 are counterexamples to complete, correctly located pixel coverage. | A clipped edge level can disappear; a wall can colour an adjacent pixel outside its price interval. |
| Reduce by MAX over each pixel’s actual interval | Accept. P35 verifies coverage in the tested geometry; the interval definition is specified below. | Levels sharing a pixel cannot be distinguished. The strongest masks weaker levels within that pixel. |
| Sum levels within a pixel | Reject. It changes the quantity feeding the existing per-level colour normalisation, P27 and `HeatmapEngine.ts:150-157`. | A cluster’s combined size can appear as a stronger individual wall. |
| Change texture filtering | Reject as a standalone fix. The renderer explicitly fetches integer texels, P38. | It does not supply the required observed-level reduction or hover range. |
| Change shared `MIN_ROW_PX` | Reject. The volume profile consumes it independently, P24. | The profile would lose its current row granularity without a request to change that surface. |

MAX over a partially covered tick cell can light a whole output pixel. That is the unavoidable display-resolution tradeoff chosen here. It uses a level observed in that column; it does not invent an observation at another time.

### Explicit supersession of D500

Read and preserve `docs/work-inventory.md:531` and `tasks/heatmap-zoom-bins-2026-09-04.md` as the historical decision.

Before changing implementation, record that this recommendation supersedes D500’s heatmap-specific choices for:

- The four-CSS-pixel minimum row height.
- Fixed absolute-tick bin grouping through `binPhase`.
- The heatmap’s 64-tick reduction ceiling.

Retain D500’s MAX reduction, volume-profile policy, resting-band policy, and unrelated settings decisions.

Absolute **prices** remain anchored. Fixed **groups of prices** do not. As the pane moves, a pixel can cover a different combination of source cells; its readout must follow that combination. Do not claim the old invariant that a bin never changes under a pan.

The recommendation remains the planner’s if the operator accepts it.

## Rendering and hover contract

Let:

- `H` be the actual drawing-buffer height produced by the existing rounded CSS-height/DPR calculation.
- `y` be an integer framebuffer row counted from the bottom.
- `bottom` be `priceView.rowAtBottom`.
- `span` be `priceView.rowSpan`.

The pixel covers:

```text
a = bottom + y       * span / H
b = bottom + (y + 1) * span / H
```

Retain the existing tick-cell convention: texture row `r` represents `[r, r + 1)`.

The contributing rows are:

```text
first = max(0, floor(a))
end   = min(TEX_ROWS, ceil(b))     // exclusive
```

If `first >= end`, the pixel has no intersection with the texture and takes the existing unavailable-price treatment. Otherwise, take MAX of `bid + ask` over `[first, end)` in the selected time column.

Apply the existing reference, exposure, gamma, filter, palette, and unconfirmed dimming to that maximum. Their definitions do not change.

### Loop bound

Do not silently retain the 64-row ceiling. P36 demonstrates a reachable renderer input for which it omits most texture rows.

Clamp the interval **before** fetching and bound the loop by the clamped interval, whose maximum length is `TEX_ROWS`, currently 4096. This changes the heatmap’s worst-case per-fragment bound from 64 to 4096. It changes neither texture dimensions nor transport width.

The common tested geometries require three to five fetches per fragment, but that is not a GPU speed claim. The four-pixel stress fixture requires 1024. O4 gates this decision on measured frame cost. A failed performance gate triggers replanning; it does not authorise truncating the interval, imposing a new zoom limit, or widening the texture.

### Hover

Keep the `HeatSample` fields, including `binLo` and `binHi`, to avoid an unrelated readout-format migration. Their range becomes the inclusive tick-price range contributing to the displayed pixel.

`sampleAt(tMs, price)` must:

1. Resolve the same time column as today.
2. Reject columns without drawable book data.
3. Locate the device pixel containing the pane-derived pointer price.
4. Resolve that pixel’s interval using the same drawing-buffer height and price view as rendering.
5. Intersect the interval with both the texture and the selected column’s band.
6. Return the largest contributing level, preserving the current lowest-tick tie behaviour.
7. Apply the existing hover/filter eligibility rule.

⚠️ **Amended 2026-09-07 by the second leg's M2, which found that this contract required a test no mechanism could make pass. Three defects, and the third is a plain bug.**

**(a) Do not round-trip through a price.** `useChartHeatmap.ts:391` recovers a price from the pointer's CSS `y` as `price = hi - (y / plotH) * (hi - lo)`, and step 3 above then maps that price back to a row and a device pixel. That is a lossy float64 round trip whose `floor` flips at exact boundaries. **Pass the pointer's device row to `sampleAt` directly**, derived from the CSS `y` with the same rounding the draw uses. `sampleAt(tMs, price)` keeps its signature for existing callers, which `engineRingRef.test.ts` exercises 11 times; the row is what it uses internally.

**(b) CPU float64 and GPU float32 cannot be made to agree at a boundary, so do not write a test that requires it.** The shader computes `a = bottom + y * span / H` in `highp`, a 24-bit mantissa, and GLSL ES permits fma contraction. At `a` of order 4096 the float32 ulp is about 0.0005 of a tick, so the two disagree precisely when the true `a` falls within 0.0005 of an integer, which is exactly the case "parity at exact interval boundaries" selects for. **The test as originally written was flaky by construction.**

🔑 **The fix is to split one impossible test into two possible ones, and it costs nothing:**

1. **GPU-to-CPU parity is asserted at the pixel CENTRE**, `y + 0.5`, where the two agree by a margin of half a pixel against an error of 0.0005 ticks. This is the assertion that matters to a user, because it is where a pointer actually lands.
2. **Boundary behaviour is asserted against the CPU interval function alone**, as a pure unit test with no GPU in it. Exercise `first = max(0, floor(a))` then `end = min(TEX_ROWS, ceil(b))` at three points each: exactly on an integer, just below it, just above it. This pins the semantics without requiring two arithmetics to agree.

⚖️ **REJECTED: compute `first`/`end` per device row on the CPU once per frame and upload them as an `H`-entry integer texture or UBO that both the shader and `sampleAt` read.** It is parity by construction and it is the right answer if boundary parity ever proves to matter in production. It is rejected **now** because it adds a per-frame upload of order 20 KB, growing with pane height, to a change whose entire purpose is to make the draw cheaper, and nothing has measured that cost. It is available if O4 shows the upload is free.

⚖️ **REJECTED: mirror the shader's float32 step by step with `Math.fround` and state a tolerance.** `Math.fround` cannot model fma contraction, which the driver is permitted to apply and which is not observable from JavaScript, so this buys an agreement that holds on one GPU and is not guaranteed on the next. It is also the "second thing to keep in step" shape whose failure `D473`'s mutation pass already found in this repository, where a constant exported so a test could assert on it went decorative and a mutant survived 149 arms.

**(c) The pointer bound is off by one row and is corrected.** Pointer bounds follow the canvas convention, **bottom-inclusive and top-exclusive in price terms**: `price == hi` maps to device row 0, not to `y == H`. The original wording put `price == hi` outside `[0, H)`, so a literal implementation returns no readout on the top row of the pane. A pointer outside the rendered pane still produces no readout. State the `1e-9` nudge convention once, here, and do not restate it per call site.

Use one shared drawing-buffer-height calculation for drawing and sampling. Do not read a stale `canvas.height` before a resize has been applied. Verify the first draw and hover after resize and DPR changes.

CPU/GPU parity must be tested at fractional viewport origins and tick size `0.1`. Passing integer-centred fixtures alone is insufficient.

⚠️ **That sentence read "and exact interval boundaries" and the clause is removed, 2026-09-07, because it is the exact requirement (b) above proves cannot be met.** The boundary cases do not go untested; they move to the CPU-only unit test in (b)(2), where they can be asserted deterministically. Fractional origins and `0.1` tick size stay in the parity test, asserted at the pixel centre, because neither of those is a boundary case and both are where a naive implementation actually breaks.

## Blast radius

| Path | Planned responsibility |
|---|---|
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | Pixel reduction, loop bounds, hover interval selection, shared buffer-height calculation, and the two HC1 return colours. Remove superseded bin getters, uniforms, and imports. |
| `frontend/src/features/heatmap/engine/priceWindow.ts` | A small pure pixel-interval helper alongside the existing price-window mapping. Keep the current price mapping intact. |
| `frontend/src/features/heatmap/engine/engineBins.test.ts` | Replace obsolete fixed-bin policy assertions with observable pixel/hover contracts. Preserve unrelated filter and data-quality guards. |
| `frontend/src/features/heatmap/engine/engineBandWidth.test.ts` | Adjust only arrangements that query outside their declared pane, preserving the assertions about narrow/wide frame placement and the wide-frame ask. |
| `frontend/src/features/heatmap/chart/useChartHeatmap.test.tsx` | Verify that the displayed hover names the contributing level and range. |
| `frontend/src/features/heatmap/chart/useChartHeatmap.ts` | Only changes required to pass the pixel-consistent hover contract. Keep the readout format and settings behaviour. |
| `frontend/src/features/heatmap/HeatmapDevPage.tsx` | DEV-only forwarding of existing draw and sample methods for GPU/hover comparison and timing. |
| `frontend/scripts/headless-heatmap.mjs` | Behavioural pixel tests, revised fixed-bin phases, continuity tests, and opt-in performance measurement. |
| `frontend/scripts/heatFixture.mjs` | Only fixture support needed for sparse levels and individual metadata flags. |
| `frontend/src/features/chart/engine/priceBins.ts` | Constants and functions remain unchanged. Correct only consumer comments made inaccurate by removing the heatmap dependency. ⚠️ **Its TEST is also a consumer of the claim: `priceBins.test.ts:30` names "which bounds the shader loop", which is false after C5. Rename it in C5** (second leg, m2). |
| `frontend/src/features/heatmap/engine/engineRingRef.test.ts` | ⚠️ **ADDED 2026-09-07, second leg's M5. Not previously listed and it is a `sampleAt` consumer**: 11 assertions of the form `sampleAt(..., 3400.7)` between `:106` and `:286`. Its fixture is `engineOn(400)` over a 100-tick window at 4 px per tick, so it should survive unchanged. **Re-run, expected unchanged**; if it moves, the hover contract moved with it. |
| Task, decision, and review records | Plan status, measurements, supersession, mutation results, and review artifacts. |

The shader, hover range, phase mechanism, and loop bound are one coordinated behaviour change. This is not a one-line constant edit.

No planned edits to the volume-profile or resting-band implementation, Python runtime, bridge, server tiers, storage, captured band width, colour-ramp definitions, exposure, gamma, filter policy, configuration, or environment files.

## Commit sequence and gates

All commands below are for the later writable implementation session. They were not run as verification gates in this read-only planning session.

Commit only owned paths or explicitly staged owned hunks. Do not sweep the existing shared index into a commit. Do not stash. Update this document’s STATUS block with every state-changing step and record committed SHAs as they become available.

### C0 — Preserve the plan and review state

**Completion criterion:** This complete plan is tracked, its owning task points to it, and the plan review reports identify their reviewed revision and OPEN blockers.

**Verification:**

```powershell
git ls-files --error-unmatch tasks/heatmap-continuity-2026-09-07.md
git diff --check
```

Save this document verbatim. Link it from `tasks/todo.md` without creating a competing specification. Route it through the repository’s plan-review process. Persist full reports before acting on them.

For each dispatch, record the report path, reviewed commit, scope, and the command that checks whether the report exists. Reports under `docs/` require a verified matching ignore exception.

Do not allocate a decision number in this commit.

### C1 — Measure the reported bands and establish the baseline

**Completion criterion:** O1–O4 each have either measured results or an explicit blocking result. Synthetic GPU tests are not accepted as attribution of the screenshot.

**Verification commands:**

From `frontend/`:

```powershell
node scripts/headless-heatmap.mjs
npx tsc -b
npx vitest run
```

From the repository root:

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

A pre-existing failing test invokes the repository STOP condition.

First establish the running bundle and the working-tree version separately. Capture the actual chart through the existing engine draw path. Do not change production behaviour to obtain the measurement.

⚠️ **The capture route named here was a debugger breakpoint in `HeatmapEngine.draw`, and it is replaced. Amended 2026-09-07, second leg's m4.** The deployed bundle is minified, so `HeatmapEngine.draw` is not a name a breakpoint can be set on there, and the source map is not shipped to the TLS edge; a breakpoint in the working-tree source is a breakpoint in a bundle nobody is looking at. **Run the Vite dev server against the production socket instead**, which is the route already documented in `tasks/heatmap-zoom-bins-2026-09-04.md`: set `VITE_WS_URL` to the production WebSocket, `npm run dev` in `frontend/`, and the page is unminified and identical in source to the tree under review. Two things that follow and are not optional. **Record the working-tree commit at the moment of capture**, because this route measures the tree and not the deployment, so the two can differ; and **confirm the tree is behaviourally identical to the running bundle for the paths under test before attributing anything**, or the capture answers a question about a chart the operator has never seen. `npm run dev` is safe here and a bare `npm run build` is not: the build writes straight into the caddy bind mount (AGENTS.md, fourth live-from-the-tree path).

Capture:

- Product and exact instrument.
- Displayed date range and timezone.
- Canvas CSS width/height and bounding rectangle.
- Drawing-buffer width/height and DPR.
- `priceView`, each `DrawRegion`, and the ring intersection for each region.
- Returned `tier_seconds`.
- Decoded headers for each candidate interval and adjacent controls.
- Raw pixel samples from the corresponding rendered columns.

The ring does not retain every original header field, **P48**. Capture `source_count`, tier, and flags from the decoded history reply rather than inventing them from `RingSlot`. This is load-bearing rather than a note on tidiness: `RingSlot` keeps `flags` and `scaleRef` and drops `tier` and `source_count` (`ring.ts:50-61`), so the ring cannot separate rank 1's three flag bits from each other, and it cannot separate a bit set in the source samples from one the rollup ORed in. Both separations are what O1 exists to make.

Run the following ranked hypotheses against the captured state:

⚠️ **This table was four rows and is now seven, and its ranking is no longer provisional at the top. Amended 2026-09-07 by the blind second leg's B1, adjudicated and reproduced in `tasks/heatmap-continuity-gate-2026-09-07.md`.** Enumerating every path in `HeatmapEngine.ts` that can paint a full-height vertical region gives seven, not four; three were missing, and one of the three is what the screenshot measures.

| Rank | Hypothesis | Discriminator |
|---|---|---|
| 1 | **The `unconfirmed` dim treatment**, `colour = mix(uGround, colour, 0.45)` at `HeatmapEngine.ts:158-160`, routed by `renderState.ts:44-48`. **Measured at branch level from the screenshot; what remains is the flag-level cause.** | The column keeps its structure and its hue and loses a constant 0.45 fraction toward ground. The header carries one of `FLAG_SUSPECT` 0x08, `FLAG_DIVERGED` 0x10 or `FLAG_UNCONFIRMED` 0x20, and `columnTreatment` returns `unconfirmed`. Separate the three bits, and separate a bit set in the source samples from one that arrived through the rollup at `sampler.py:420`. |
| 2 | A draw window extends past available history. | The affected pixels resolve to `k` outside the region’s ring intersection. Adjacent covered columns resolve inside it. |
| 3 | Columns are classified empty. | The corresponding headers carry UNSEEDED or NO_MID and enter the empty branch. Separate the two bits and combinations. |
| 4 | A region boundary or clipping seam is involved. | The pixels fall between regions or at independently mapped region edges; transparent and opaque pixels separate the cases. |
| 5 | The apparent stripes contain valid book data. | Normal or unconfirmed columns render varying book colours at those x positions. A metadata-background edit leaves them unchanged. |
| 6 | **A server-side partial bucket**: sizes divided by the expected sample count, `sampler.py:453-454` (A-D5), flag at `:456-457`. | `FLAG_PARTIAL` is set and the dim ratio equals `source_count / expected`. 🔑 **The separator from rank 1 is HUE, not brightness**: a size division lowers `t`, and `t` moves *along* the thermal ramp (`palettes.ts:27-35`, blue to cyan to yellow to red), so the colour shifts hue. Rank 1 preserves it. |
| 7 | **The column's band does not cover the visible rows**, so every fetched texel is 0 and `size == 0.0` returns `uGround` at `:157`. Band placement is `uploadRange.ts:93-101`. | Flat ground with **no** internal structure, and `size == 0` across every visible row. Distinguishable from rank 1 by exactly the property that separated the bands from a flat fill in the first place. |

The ordering below rank 1 is provisional; the captured state decides among them. **Rank 1 is not provisional**: the measurement below closes it at branch level, and O1's remaining job is the flag and its origin.

**What the screenshot already settles, and how.** The chart paints a session shade over the whole plot (`ChartEngine.ts:1224-1235`, mixing `C.mid` at 0.045; `C.mid` is `--ink-mid` `#9BA3AD`, `tokens.css:20`), so a pixel test must undo it first: `src = (observed - 0.045*mid) / 0.955`. Predicting each bright colour's dim partner as `0.955*(0.55*ground + 0.45*src) + 0.045*mid` finds **11 exact pairs among the 60 commonest interior colours, every one within 1.8 units per channel**, with the two commonest interior colours both dim members; **874 of 1,510 columns more than 80% dim, in 57 runs**, widths quantising at 3 px with 26 runs of exactly 3. The seven principal bright members span **167 degrees of hue** and each keeps its hue while losing the same 0.45 fraction. A constant mix fraction across seven hues is what rank 1 does and is what ranks 6 and 5 cannot do.

For each unavailable run, report its start/end, bucket count, period, whole-bucket duration, visible clipped duration, and pixel extent. Convert through the captured region mapping and close-stamped grid. Do not infer the tier from “1m”, use the 50 ms live period for history, or convert the screenshot’s width using an assumed two-hour span.

Measure a retained normal session, preferably the screenshot’s session if its necessary data remains available. Use the product’s session schedule to define the denominator. Report separately:

- Outside coverage.
- Missing slots.
- UNSEEDED only.
- NO_MID only.
- Both bits.
- Partial buckets.
- Drawable normal/unconfirmed columns.

Use adjacent valid NQ columns and the same-period GC/ES results as controls where available. Do not pool overlapping tiers or multiply every coarse flag by its period and call that exact feed downtime. Do not use 7 September’s holiday data as a normal-session estimate.

An incident claim must include the query that could refute it and its result. The brief’s illustrative “twenty percent” is not an incident threshold established by this run.

For GPU timing, add only DEV forwarding and harness instrumentation needed to time repeated draws. This is measurement support, not the production prefactor. Preserve the existing baseline assertions.

Measure completed draws with `draw()` followed by GPU completion, excluding screenshot writing and fixture construction. Record browser, GPU/backend, geometry, warm-up, sample count, p50, and p95. If GPU timer queries are available, record them separately; completed-draw wall time must not be labelled pure shader time.

**Blocking outcomes.** ⚠️ **Every hypothesis in the table now carries one. Three did not, which was the gate's G2 and the second leg's B1 agreeing independently: a hypothesis with a discriminator and no outcome lets an implementer close O1 and ship HC1 anyway against a complaint HC1 does not address.**

- **Rank 1, the `unconfirmed` dim: STOP HC1.** HC1 changes the out-of-range return and the `empty` return; neither is this branch, so HC1 would ship and change nothing the operator can see. The fix is a rollup policy in `sampler.py` or a treatment policy in the renderer, and either is **a different package from HC1 and HC2**. Record the boundary evidence, name which of the three bits is set and whether it arrived through the rollup, and stop.
  - ⛔ **THIS OUTCOME HAS FIRED, 2026-09-07. Rank 1 is CONFIRMED and HC1 IS STOPPED.** The three things this outcome asked to be recorded before stopping are P51, P51a and P51b: the product is NQ and the window is 09:56 to 11:56 UTC on 4 September; the bit is `FLAG_DIVERGED` 0x10 and only that bit, since `pct_dim` equals `pct_diverged` exactly at all five tiers; and it arrived through the rollup, since the same window reads 32.28% at tier 1 s and 58.33% at the tier 2 the screenshot rendered at. **No HC1 implementation may begin.** Note what firing this outcome cost and did not cost: it was pre-registered before the measurement, so the stop is the execution of a rule the operator ratified as G1, not a fresh judgement made after seeing a result.
  - **What HC2's status is, and it is unchanged: HC2 is unaffected and still accepted.** Rank 1 is a statement about the *dim treatment*, and HC2 is about *price binning*. The operator's two complaints were always separable and this measurement separates them: the grey bands are `FLAG_DIVERGED` reaching a 0.45 mix, and the level chunkiness is the fixed bins. Stopping HC1 does not touch the second.
- **Rank 4, a region boundary or clipping seam: STOP HC1.** `P13` records that between-region areas are cleared transparently and the HC1 table preserves that, so none of HC1's edits touches a seam. Record the region mapping that produced the seam and stop; the fix is in region placement.
- **Rank 6, a partial bucket: STOP.** This is A-D5 behaving as designed. Record the `source_count / expected` ratio against the observed dim ratio and stop; changing it is a sampler-policy decision, not a rendering defect.
- **Rank 7, a band that does not cover the visible rows: STOP HC1.** The fix is band placement in `uploadRange.ts`, not the metadata background.
- If the pictured issue is valid-book colour variation, stop HC1 and revise its scope at the colour-policy boundary.
- If the cause is server-side, record the exact input/response evidence and stop at that boundary.
- If the original scenario cannot be recovered, state that loss. A synthetic empty column does not close O1.
- HC2 may proceed once its own geometry, baseline, review, and performance-measurement prerequisites are available. HC1 remains blocked independently.

Commit the measurement record and any necessary DEV measurement support. Do not claim the baseline suite or GPU timing passed without its output.

### C2 — Record the accepted decisions

⚠️ **C2 WAS ONE STEP AND IS NOW TWO. Amended 2026-09-07 by the second leg's M4, and the defect it closes is a real coupling rather than a tidiness point.** C2's completion criterion required "the verified branch attribution and ruled-out hypotheses", which is O1, which is **HC1's** gate; and C3 to C5, which are **HC2**, follow C2. So HC2 waited on HC1's attribution through the sequencing while this plan's own blocking outcomes say HC2 may proceed independently. ⚠️ **Second half: the acceptance is already recorded. `docs/work-inventory.md` D529 holds the operator's ruling, HC2's acceptance and the D500 partial supersession, so "allocate the next decision number" for that acceptance would record it twice. CITE D529; do not re-allocate for it.**

#### C2a: record the pixel-interval decision, before C3

**Completion criterion:** the design record for HC2 exists, cites D529 for the acceptance rather than re-recording it, and carries the preserved policies and the supersession pointer. It does **not** depend on O1.

**Verification:**

```powershell
git diff --check
python scripts/vale_changed.py
```

Edit D529 in `docs/work-inventory.md` rather than allocating a new number, because D529 already holds this acceptance and a second row for it is the duplication M4 found. Record there:

- Pixel-interval MAX.
- Removal of the heatmap floor, the fixed bin phase, and the 64-tick cap.
- Unchanged profile and resting policies.
- The measured counterexamples to the fixed one-device-pixel-floor candidate.
- The trader tradeoff, which is that a lone tick carrying size renders one device pixel tall rather than four.

Add an explicit supersession pointer to D500 and to `tasks/heatmap-zoom-bins-2026-09-04.md`. **Preserve their historical text**; do not rewrite the earlier decision as though it had always chosen this design. Note that what is superseded is the mechanism and not D500's finding, which was that a wall between two sampled ticks is absent rather than thin.

#### C2b: record the band attribution or its replanning, after C1

**Completion criterion:** O1 has closed, and the record carries the verified branch attribution with the ruled-out hypotheses from the seven-row table, plus either the exact unavailable-time treatment or the statement that HC1 is replanned at the boundary C1's blocking outcome named.

**Verification:** as C2a.

Record the remaining blockers. Per D298, record the operator's acceptance as acceptance of **this recommendation**, never as their own choice.

### C3 — Prefactor the drawing-buffer calculation

**Completion criterion:** The existing height calculation has moved into one named helper/accessor without changing dimensions, rendering policy, public sampling behaviour, test selection, or assertions.

**Verification:** Run the frontend typecheck, full Vitest suite, and existing GPU gate before and after. Compare test selections and outputs.

Move the exact current drawing-buffer-height expression out of `draw()` and call it from the original location. The later pixel sampler will use the same calculation.

Do not change bin selection yet. Do not move unrelated engine code. Touch no test assertion.

This is the production resilience measurement. If an assertion must change, first prove whether the prefactor changed behaviour. Do not classify an assertion change as test brittleness merely because the commit was called a prefactor.

Commit the prefactor alone, with its status record.

### C4 — Commit the red pixel and hover contracts

**Completion criterion:** The current implementation fails the new observable pixel contracts for the stated reasons, and the failing tests are committed without the implementation.

⚠️ **This step and C6 leave the SHARED working tree red, and the plan did not say so. Added 2026-09-07, second leg's m5.** Red-before-green is binding here and is not in question; what needs stating is its cost on this repository, because two sessions share one working tree with no branches. Between C4 and C5, and again between C6 and C7, `npx vitest run` and `node scripts/headless-heatmap.mjs` both fail for the other session as well as for this one, and a red suite there is indistinguishable from a regression that session caused. Three consequences.

- **Keep each red window to one commit and close it in the next.** Do not interleave other work, and do not stop for the day inside one.
- **Say so in the red commit's own body**, naming the step that turns it green, so the other session reads the failure as intended rather than diagnosing it.
- **The repository STOP condition on a pre-existing failing test still applies in the other direction**: before committing the red, confirm the suite is green apart from the tests being added, or the red window hides someone else's breakage.

**What the red window does NOT block, measured rather than assumed: the other session can still deploy.** `scripts/deploy.ps1` runs neither gate; a grep of the whole script for `vitest`, `headless-heatmap`, `tsc -b` and `check:no-legacy-client` returns nothing, and its only frontend action is the `npm run build -- --outDir dist.next` that the AGENTS.md deploy bullet already describes. So what is blocked is the other session's *verification*, not its deployment, which is the more dangerous half of that pair rather than the safer one: a deploy can proceed while the suite that would have objected is red for an unrelated reason. That is the argument for the one-commit window above, not a reason to relax it.

**Verification:**

```powershell
npx vitest run src/features/heatmap/engine/engineBins.test.ts src/features/heatmap/engine/engineBandWidth.test.ts src/features/heatmap/chart/useChartHeatmap.test.tsx
node scripts/headless-heatmap.mjs
```

Name the principal red tests:

- `hover_does_not_name_a_wall_outside_the_display_pixel`
- `compression_keeps_separate_resolvable_levels`
- `gpu_reduces_only_the_ticks_intersecting_the_pixel`

Use the literal six-tick fixture: a four-device-pixel pane over prices `[100,106)`, tick size 1, bid 700 at 101 and bid 900 at 102. At pointer price 103.5, the contributing pixel contains tick cells 103 and 104 and must report no liquidity. M4 demonstrates the current incorrect return.

Include the guards listed in the test matrix below. Some controls already pass before the change; label them as controls rather than claiming each was red.

Replace only assertions that prescribe the superseded fixed-bin policy. Retain filter, missing-data, wide-band, and price-placement coverage. Adjust an off-pane arrangement when its purpose is testing band width, keeping its band-width assertions.

Replace the old GPU phase’s mirrored `binFor` oracle and its assumption that every neighbouring source tick has its own sampleable pixel. Expectations must come from explicit fixture intervals, not the production helper or renamed floor arithmetic.

The red failure must be a wrong price, extent, or rendered pixel. A missing import, absent method, or GLSL compilation error is not the required red state.

### C5 — Implement pixel-interval MAX and hover parity

**Completion criterion:** C4 passes; the pixel and hover contracts agree; all new guards kill their assigned mutations; profile/resting tests remain green.

**Verification:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
node scripts/headless-heatmap.mjs --continuity-perf
```

`--continuity-perf` is a harness mode added for this task, not an existing command claimed to have run.

Implement the interval definition in the price-window helper and shader. Update `sampleAt` to select the displayed pixel and return its winning observed level and range.

Remove the now-superseded heatmap:

- `binTicks` and `binPhase` getters.
- Bin uniforms, declarations, lookups, and uploads.
- Fixed-bin-start calculation.
- Imports from `priceBins.ts`.

Keep `HeatSample.binLo` and `.binHi` as the readout contract. Correct only comments made inaccurate by this removal.

**Rename `priceBins.test.ts:30`** in this step, second leg's m2: its name says "which bounds the shader loop", and after the uniforms and lookups above are removed the shader has no such loop, so the name states a relationship that no longer exists. The test itself still pins a real constant for its remaining consumers and stays; only the name changes. Per D497 this is a name edit and not an assert edit, so it is arithmetic rather than evidence of a change detector.

Test resizing and DPR changes through the actual draw path, then sample pixels and hover in the same browser evaluation so a later animation frame cannot invalidate the comparison.

Performance acceptance budgets for this change, chosen here rather than asserted as measurements:

⚠️ **Amended 2026-09-07 by the second leg's M3, which merges with the first gate's G3. Both found that "the acceptance device" is never named; M3 adds the two things that make the gate non-binary in practice.**

- **NAME THE DEVICE BEFORE MEASURING, and record it in C1's capture.** This host, with the GPU and backend recorded verbatim, and with the Playwright launch flags fixed and written down. ⚠️ **`headless-heatmap.mjs:145` calls a bare `chromium.launch()`, which commonly lands on SwiftShader.** The budget below forbids reporting an unmeasured fallback backend but never says which backend is *accepted*, so on a single-operator deployment the gate is otherwise satisfied by whichever backend the implementer happened to get.
- ✅ **MEASURED 2026-09-07 rather than left as an instruction, P49, and the prediction was right: the gate runs on SwiftShader today, and the real GPU is three flags away.** A bare `chromium.launch()` returns `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), SwiftShader driver)`, which is a CPU software rasteriser. Adding `--use-angle=d3d11 --use-gl=angle --enable-gpu` returns `ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)`, and so do `--headless=new --disable-software-rasterizer` and headed mode. **Headless reaches the real GPU, so no headed run and no operator-attended session is needed.**
- 🔑 **The consequence for C5's harness, and it is a design decision taken here rather than left open: `--continuity-perf` launches on the REAL GPU, and the correctness arms stay on SwiftShader.** They want opposite things. A timing gate on a software rasteriser measures the CPU, so its absolute 16.7 ms budget is meaningless and its ratio is dominated by rasterisation this change does not touch. A correctness gate wants determinism, and SwiftShader is the more reproducible instrument for "is this pixel ground"; switching the existing arms to a driver would be a blast-radius change to a gate the peer session also runs, for no gain. **So C5 adds a second launch configuration rather than editing `:145`.**
- ⚠️ **What this does NOT say: that the existing GPU-gate arms have been validating nothing.** They are correctness arms and SwiftShader runs them faithfully. What it says is that this harness has never measured performance and cannot, which is why the budget below needs its own device.
- **ESTABLISH THE NOISE FLOOR FIRST, by running the baseline against itself.** A "median of three p95" compared at a 5% threshold means nothing until the baseline-versus-baseline spread is known. Run it, record it, and **set the regression threshold above that spread**; if the spread exceeds 5%, the threshold moves rather than the measurement being reported as a pass.
- On the measured normal chart panes, the median of three p95 completed-draw measurements must not regress by more than the threshold so established against the matched baseline.
- The compressed stress cases, including the four-pixel-high pane, must complete within a 16.7 ms p95 draw budget on the named device.
- WebGL errors, missing context, or an unmeasured fallback backend cannot be reported as performance passes.

📌 **For the implementer, so the gate is not misread as a likely failure: the common case gets CHEAPER, not more expensive.** At today's bin of 13 the shader does 13 fetches per fragment; the pixel-interval reduction does about 3 to 5 on a normal pane. This budget exists for the stress geometry, and the four-pixel pane is genuinely reachable, because `chart.css:58` sets `#chartwrap { min-height: 0 }` and nothing else floors `plotH`.

A failed budget triggers replanning before the green commit is accepted. Do not hide it with a truncated reduction.

### C6 — Commit the red unavailable-time treatment

**Entry gate:** O1 and O2 are closed for the scenario HC1 is intended to address.

**Completion criterion:** Named continuity tests fail because unavailable-time pixels are grey, while neighbouring observed data and preserved scar/out-of-texture controls are correct.

**Verification:**

```powershell
npx vitest run src/features/heatmap/engine/engineBins.test.ts
node scripts/headless-heatmap.mjs
```

Name the red tests:

- `unseeded_interval_uses_ground_without_carrying_a_wall`
- `no_mid_interval_uses_ground_without_a_liquidity_readout`
- `uncovered_time_uses_ground_without_stretching_history`

Use seeded–unavailable–seeded columns with distinct walls on the two sides. Include flagged payloads with nonzero dense data so the CPU no-book guard cannot pass merely because the fixture is zero-filled.

Test dark and light ground sets. Keep null-slot scars and wholly out-of-texture price regions as explicit controls.

Commit these failing tests alone.

### C7 — Apply HC1’s two branch changes

**Completion criterion:** C6 passes; source flags and classifications are unchanged; unavailable intervals contain no carried wall and no liquidity readout.

**Verification:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
```

Change only the out-of-ring time return and the empty-metadata return to `uGround`.

Do not change palette definitions globally: `uUnseeded` still serves the unavailable-price branch. Do not change `columnTreatment`, rollup rules, ring contents, or subscription behaviour.

⚠️ **THREE GPU-GATE ARMS ASSERT THE COLOUR HC1 CHANGES, and until 2026-09-07 this plan did not name them while C1 instructed "preserve the existing baseline assertions". Second leg's M5. An implementer following both cannot make C7 green.** They are `headless-heatmap.mjs:354-356` (the left half must be `UNSEEDED` rather than stretched book), `:451` (the future must be `UNSEEDED`), and `:719-722` (a second region must be `UNSEEDED` where its window has no data). **Name all three in the C7 commit as deliberate policy flips**, not as incidental test churn, and say in the message that the colour changed while the classification did not.

🔑 **And note what the flip costs the gate, because it is the reason C6's fixture is load-bearing rather than decorative.** The gate's own comment at `:365` warns that an arm of this shape is satisfied by a shader drawing the asserted colour *everywhere*. That warning applied to `UNSEEDED` and applies to ground the moment these three flip. **C6's seeded-unavailable-seeded fixture is what keeps them meaningful**, because it is two-sided: it fails an everywhere-ground shader where a one-sided arm does not. Do not simplify C6 to a one-sided fixture.

Replay the attributed original scenario. Record what changed in the picture and what remained absent from the underlying observations.

Commit the green change with mutation results and updated status.

### C8 — Run final verification and the two review axes

**Completion criterion:** All checks pass on the recorded implementation revision, both reviews are persisted, and every finding is fixed, refuted with evidence, or held under a named STOP condition.

**Verification from `frontend/`:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
npm run check:no-legacy-client
```

**Verification from the repository root:**

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
git diff --check
```

Show complete result summaries and exit codes. Record the start/end revision if another session commits during a run; investigate a straddled failure before attributing it to this change.

Run separately:

1. A defect review of rendering, bounds, precision, hover parity, performance, mutation results, and implementation size.
2. `trace-to-request` over the operator’s two requests, with Missing, Unasked, and Misread findings kept separate.

Persist the full reports before the next action. Log dispatch state with the report path, reviewed SHA, scope, and existence-check command.

Fix review findings through their own red/green sequences. Re-run the affected gates and the final required checks. Do not count a surviving mutant, skipped mutation, missing GPU result, or unresolved original-scenario attribution as complete.

### C9 — Production acceptance through the existing deployment procedure

**Completion criterion:** If deployment is authorised, the approved bundle is served through caddy and the accepted scenarios pass on that bundle. Otherwise, record “verified, not deployed” accurately.

**Verification procedure:** Re-read and execute `scripts/deploy.ps1` under the repository’s current deployment gates; then verify the served bundle identity, edge response, chart behaviour, and rollback pairing.

The script builds more than this frontend change. Re-establish the complete deploy contents and current shared-tree state immediately before running it. Do not presume a frontend-only mode.

Only the deployment script produces and swaps the distributable. Do not build directly into the mounted directory or recreate part of the deployment sequence manually.

Record any deployment refusal as the actual blocked action and reason. Do not substitute an inferred production result.

## Test size and mutation matrix

Every new test declares its size. Small tests use a 30-second timeout and only memory/source-tree operations, with no sockets, subprocesses, sleep, database, or wall clock. GPU/local-browser tests are medium, with a 300-second budget. Production replay/acceptance is large, with a 900-second budget per bounded case.

| Contract | Size | Observable assertion | Required mutation |
|---|---|---|---|
| `hover_does_not_name_a_wall_outside_the_display_pixel` | small | Price 103.5 in the literal fixture returns no liquidity. | Restore fixed-bin sampling in the hover path. |
| `compression_keeps_separate_resolvable_levels` | small + medium | Distinct visible tick cells keep distinct winners and pixels. | Restore the four-CSS-pixel grouping. |
| `gpu_reduces_only_the_ticks_intersecting_the_pixel` | medium | The third pixel in the six-tick fixture stays ground. | Restore fixed-bin grouping in the shader alone. |
| `clipped_edge_tick_remains_visible` | small + medium | A wall in the fractional last tick cell remains represented. | Replace the upper `ceil` boundary with `floor`. |
| `minification_keeps_a_wall_between_pixel_centres` | medium | An intersecting wall missed by centre sampling remains visible. | Reduce to the centre tick only. |
| `pixel_reduction_reports_maximum_not_sum` | small + medium | Winner, size, and colour reflect the largest individual level. | Use SUM in the CPU or shader path, separately. |
| `hover_matches_pixels_after_dpr_or_resize` | small + medium | **After `devicePixelRatio` changes and one draw, the hover at price P names the level the pixel at P shows, and a pointer on a half-CSS-pixel boundary returns the interval the formula predicts at DPR 1 and at DPR 2.** | Use CSS height or the previous buffer height in one path. |
| `absolute_prices_survive_texture_rederivation` | small + medium | The same observed wall remains at the correct displayed price after a base change. | Anchor the interval to a column base instead of the texture/price view. |
| `pixel_reduction_reads_beyond_sixty_four_rows` | medium | A wall beyond the first 64 intersecting cells is rendered. | Reintroduce the 64-row cap. |
| `partial_texture_intersection_keeps_in_bounds_levels` | small + medium | A partially intersecting pixel keeps its valid level without reading outside the texture. | Reject by centre row alone or cut the valid interval short. |
| `unseeded_interval_uses_ground_without_carrying_a_wall` | medium | The unavailable interval is ground between distinct observed controls. | Restore grey or render a neighbouring observed wall into the interval, separately. |
| `no_mid_interval_uses_ground_without_a_liquidity_readout` | small + medium | Ground pixels and no returned liquidity despite nonzero test payload data. | Remove the CPU no-book eligibility condition for NO_MID. |
| `uncovered_time_uses_ground_without_stretching_history` | medium | Uncovered time is ground; adjacent covered time still renders. | Stretch or clamp the observed column into uncovered time. |
| Preserved scars and unavailable-price regions | medium | The two preserved treatments remain distinguishable from HC1 ground. | Redirect the relevant preserved branch to ground. |

Use existing filter and band-width tests as retained controls; do not rewrite them to mirror the new helper.

⚠️ **One row's observable assertion was a MECHANISM and is corrected, 2026-09-07, second leg's m1.** `hover_matches_pixels_after_dpr_or_resize` read *"The first resulting draw and readout use the rounded physical height"*, which names the implementation the test is supposed to be free of; a test written to it asserts on the height the code chose, so it passes whenever the code is self-consistent and fails on any restructuring that changes nothing observable. That is the change-detector shape `pin-the-defect` and D497 exist to keep out, and it would have survived the mutation column, because the listed mutant changes the height in one path and a mirror-test notices. **The corrected assertion is at the seam the user sees**: after DPR changes and one draw, the hover at price P names the level the pixel at P shows. The mutant is unchanged and still kills it.

**Two more rows in this table share the shape and are left alone deliberately**, so the exception is visible rather than silent. `pixel_reduction_reads_beyond_sixty_four_rows` and `partial_texture_intersection_keeps_in_bounds_levels` both name an internal bound in their assertion. In each the bound *is* the contract under test rather than an incidental choice, and each is still asserted through a rendered pixel and not through private state.

Apply each mutation independently, prove it reached the intended path, record the named test that failed, restore byte-exact source, and confirm green. Compilation failures are not behavioural kills.

Run mutations away from the shared deployable working tree, using a disposable detached checkout with independently managed test dependencies. Do not use a directory junction whose cleanup can traverse into the shared tree.

## Measurements reproduced from this run

### M1 — Screenshot pixels

Run from the repository root:

```powershell
@'
from PIL import Image
from collections import Counter

im = Image.open(
    'docs/Screenshots/Screenshot 2026-09-07 154752.png'
).convert('RGB')
print('image', im.size)

for box in [(53, 106, 1561, 920), (1562, 110, 1640, 910)]:
    counts = Counter(im.crop(box).getdata())
    print(
        box, 'pixels', sum(counts.values()),
        'right_grey', counts[(39, 38, 46)],
        'unseeded', counts[(33, 33, 41)]
    )
'@ | python -B -
```

Observed output:

```text
image (1726, 947)
(53, 106, 1561, 920) pixels 1227512 right_grey 0 unseeded 0
(1562, 110, 1640, 910) pixels 62400 right_grey 58887 unseeded 156
```

The right crop is a control for the screenshot’s visible grey signature. These counts do not recover raw flags or establish normal-session coverage.

### M2 — Actual TypeScript functions, in memory

```powershell
@'
const fs = require('node:fs');
const ts = require('./frontend/node_modules/typescript');

require.extensions['.ts'] = (m, f) => m._compile(
  ts.transpileModule(fs.readFileSync(f, 'utf8'), {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2022
    }
  }).outputText,
  f
);

const { HeatmapEngine } =
  require('./frontend/src/features/heatmap/engine/HeatmapEngine.ts');
const { columnTreatment } =
  require('./frontend/src/features/heatmap/engine/renderState.ts');

const engine = new HeatmapEngine({
  clientHeight: 1362,
  getContext: () => null
});

console.log(engine.priceView.rowSpan, engine.binTicks);
for (const flags of [0, 2, 128, 16, 18, 130]) {
  console.log(flags, columnTreatment({ flags }));
}
'@ | node
```

Observed values:

```text
4096 13
0 normal
2 empty
128 empty
16 unconfirmed
18 empty
130 empty
```

This executes the CPU path with a canvas stub. It is not a browser or GPU measurement.

### M3 — Sampling counterexamples

```powershell
@'
const cases = [
  [1362, 1, 4096],
  [1362, 2, 4096],
  [1362, 1.25, 4096],
  [400, 1, 1000],
  [400, 2, 1000],
  [4, 1, 4096]
];

for (const [css, dpr, span] of cases) {
  const H = Math.max(1, Math.round(css * dpr));
  const bin = Math.min(64, Math.max(1, Math.ceil(span / H)));
  const points = new Set();
  const fixed = new Set();
  const footprint = new Set();
  let maxFetch = 0;
  let totalFetch = 0;

  for (let y = 0; y < H; y++) {
    const centre = Math.floor((y + 0.5) * span / H);
    points.add(centre);
    const start = Math.floor(centre / bin) * bin;
    for (let r = start; r < start + bin && r < span; r++) fixed.add(r);

    const first = Math.max(0, Math.floor(y * span / H));
    const end = Math.min(4096, Math.ceil((y + 1) * span / H));
    maxFetch = Math.max(maxFetch, end - first);
    totalFetch += end - first;
    for (let r = first; r < end; r++) footprint.add(r);
  }

  console.log({
    css, dpr, span, H, bin,
    pointSampledRows: points.size,
    pointMissedRows: span - points.size,
    fixedCovered: fixed.size,
    footprintCovered: footprint.size,
    maxFetch, totalFetch
  });
}

const levels = [0, 700, 900, 0, 0, 0];
for (let y = 0; y < 4; y++) {
  const centre = Math.floor((y + 0.5) * 6 / 4);
  const start = Math.floor(centre / 2) * 2;
  const first = Math.floor(y * 6 / 4);
  const end = Math.ceil((y + 1) * 6 / 4);
  console.log({
    y,
    fixedMax: Math.max(...levels.slice(start, start + 2)),
    footprintTicks: [first, end - 1],
    footprintMax: Math.max(...levels.slice(first, end))
  });
}
'@ | node
```

Measured reduction counts:

| Fixture CSS height | DPR | Rows | Physical height | Fixed candidate bin | Fixed rows covered | Pixel-interval rows covered | Maximum fetches per pixel | Pixel-interval fetches per x position |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1362 | 1 | 4096 | 1362 | 4 | 4096 | 4096 | 5 | 5456 |
| 1362 | 2 | 4096 | 2724 | 2 | 4096 | 4096 | 3 | 6816 |
| 1362 | 1.25 | 4096 | 1703 | 3 | 4095 | 4096 | 4 | 5798 |
| 400 | 1 | 1000 | 400 | 3 | 999 | 1000 | 3 | 1200 |
| 400 | 2 | 1000 | 800 | 2 | 1000 | 1000 | 2 | 1600 |
| 4 | 1 | 4096 | 4 | 64 | 256 | 4096 | 1024 | 4096 |

The first fixture’s point sampler visited 1362 rows and omitted 2734.

The six-tick fixture returned:

```text
y=0 fixedMax=700 footprintTicks=[0,1] footprintMax=700
y=1 fixedMax=900 footprintTicks=[1,2] footprintMax=900
y=2 fixedMax=900 footprintTicks=[3,4] footprintMax=0
y=3 fixedMax=0   footprintTicks=[4,5] footprintMax=0
```

These are arithmetic measurements of specified fixtures. They do not establish GPU timings or the actual chart’s geometry.

### M4 — Actual current hover counterexample

Using M2’s in-memory TypeScript loader:

```javascript
const { BAND_ROWS, TEX_ROWS } =
  require('./frontend/src/features/heatmap/engine/reDerive.ts');

const engine = new HeatmapEngine({
  clientHeight: 4,
  getContext: () => null
});
const dense = new Uint16Array(BAND_ROWS * 2);
dense[2] = 700;
dense[4] = 900;

engine.ingest([{
  ts: 1800000000000,
  header: {
    version: 2, flags: 0, symbol_id: 0,
    epoch_ms: 1800000000000,
    base_tick: 100,
    row_count: BAND_ROWS,
    scale_ref: 1000,
    mid_tick: 100 + BAND_ROWS / 2,
    level_count: 2, dropped: 0, tier: 0, source_count: 1
  },
  dense
}]);
engine.setPriceWindow({ loPrice: 100, hiPrice: 106, tickSize: 1 });

console.log({
  TEX_ROWS, BAND_ROWS,
  currentBin: engine.binTicks,
  sample: engine.sampleAt(1799999999975, 103.5)
});
```

Observed output:

```json
{
  "TEX_ROWS": 4096,
  "BAND_ROWS": 2048,
  "currentBin": 6,
  "sample": {
    "price": 102,
    "bid": 900,
    "ask": 0,
    "binLo": 102,
    "binHi": 107
  }
}
```

## Scope and stop boundaries

NQ band width remains with its normal-session capture and existing work item. This plan does not use the holiday snapshot to settle it.

The colour ramp, exposure, gamma, filter policy, ring reference, server tiering, and storage remain outside this request. Current code was inspected where necessary to preserve those contracts; their files are not a cleanup list.

The prose and comment gates apply only to new or changed material. Do not sweep existing plans, comments, manuals, or decision history.

The repository STOP conditions still apply, including pre-existing failing tests, substantial deletion beyond the specified supersession, feed-interface changes, a new Python Rithmic path, and environment-file writes.

No tests, typecheck, GPU gate, mutations, deployment, or decision-number allocation were performed by this planning run. The deliverable is this plan and its explicitly bounded evidence.

---

# The false divergence bands

**This package is HC1b.** Written 2026-09-08, in this file by operator ruling. HC1 is stopped and HC2 is untouched by this package; both stay above as written. HC1b replaces HC1 as the answer to the operator's original complaint, which was that the vertical grey areas make the heatmap hideous.

## What changed since the ruling

D531 ruled the fix is rollup policy in `sampler.py`. That ruling was ratified on evidence I supplied, and per D298 the recommendation stays mine including where it turns out to be incomplete. It was incomplete. Every turn of the diagnosis asked how `FLAG_DIVERGED` propagates and no turn asked what sets it, so `divergence.py` was never opened. D532 opens it.

**There are two defects, not one.**

**Defect A, in `divergence.py`: the dwell cannot distinguish unobserved time from agreement.** `_since_ms` is timed on the wall clock from the first observed disagreement (P55) and an episode ends only on an observed agreement (P56). Unobserved time therefore counts toward the dwell and cannot end an episode. A single 950 ms sampler stall turns zero firings into two with the truth held identical (P59).

**Defect B, in `sampler.py`: `FLAG_DIVERGED` is ORed across a bucket's sources with no threshold** (P54). This is D531's defect and it is real.

⚠️ **The evidence offered for it at `6c4d5971` was a reweighting of full and short buckets, and the Codex review's finding 4 is sustained: reweighting reproduces a marginal rate and cannot show the OR contributes anything within a population. That argument is withdrawn and replaced with an internal control, which is stronger and was available all along.**

`FLAG_UNCONFIRMED` is the control. It is set by an any-of over the same bucket's sources (`sampler.py:465-466`) exactly as `FLAG_DIVERGED` is (`:420`), over the same buckets, the same tiers, and the same populations, so it carries every selection effect the divergence rate carries. Measured on 2026-09-04 (P75):

| Product | Flag | Tier 0 | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|---|---|
| NQ | `FLAG_DIVERGED` | 34.06 | 41.11 | 50.00 | 61.64 | 74.38 |
| NQ | `FLAG_UNCONFIRMED` | 21.18 | 21.24 | 21.38 | 21.66 | 22.22 |
| GC | `FLAG_DIVERGED` | 15.03 | 16.40 | 19.93 | 27.30 | 42.90 |
| GC | `FLAG_UNCONFIRMED` | 25.13 | 25.13 | 25.25 | 25.52 | 26.23 |
| ES | `FLAG_DIVERGED` | 0.51 | 1.06 | 2.36 | 5.41 | 12.04 |
| ES | `FLAG_UNCONFIRMED` | 15.42 | 15.58 | 15.80 | 16.09 | 16.36 |

Two flags, one aggregation rule, six tiers of the same buckets. One climbs on every product and the other is flat on every product. **The aggregation is common, so the difference is in the underlying condition: an unconfirmed seed is long-lived and an any-of over a longer window adds almost nothing, while a divergence episode is short and the same any-of smears it across the whole window.** That smear is defect B, stated without needing to claim it is the only thing present.

**Hypothesis: defect A is the dominant cause of what the operator is looking at.** In the screenshot's own window, 303 of 432 bands are short buckets and they diverge at 78.22% against 11.63% for the full ones (P72). A short bucket is one the sampler did not fill, which is the exact condition P59 shows manufactures firings.

⚠️ **This was written as a finding at `6c4d5971` and is demoted to a hypothesis. The Codex review's blocker 5 is sustained.** Shortness counts missing contributions and does not identify why they are missing, and a bucket that starts partway through its period is short with no observation gap at all. Two further measurements sharpen the position without closing it. `FLAG_PARTIAL` is recomputed as `sources < expected` at `sampler.py:456-457`, so it *is* the short-bucket signal and needs no new instrument (P73). And shortness is clustered rather than scattered: on 2026-09-04 NQ tier 0 has 5,538 short runs covering 19,563 buckets, mean run 3.53 s and longest 178 s, with 2,919 singletons (P74). A 178 s run is a stall; a singleton may be an edge. **The hypothesis is tested by stage 1, which is an intervention, not by more of this.**

## The ordering, and it returns to the operator

⛔ **Recommendation: fix A before B. This reverses D531's implied order and is not mine to take.**

**One technical reason, and one boundary that is not a reason.**

1. **The reason: B's threshold is calibrated against A's output.** `f` is chosen from a distribution of diverged fractions, and fixing A changes that distribution. Calibrate first and the number is fitted to input that will not exist after stage 1 ships. This holds whether or not A turns out to be dominant, so it does not depend on the hypothesis above.
2. **The boundary: `divergence.py` is outside D531's grant.** That ruling lifted the "do not edit `sampler.py`" instruction "for this direction and for nothing else", and it named one file because the evidence it saw named one file. ⚠️ **This is an authorization fact and it was presented as a second argument for the ordering at `6c4d5971`, which the Codex review's blocker 5 correctly called out.** It says who decides, not what order the work goes in. It is listed because the operator needs it, not because it supports the recommendation.

⛔ **What this said was STALE, and it is corrected in place rather than deleted because it is the sentence the STATUS block inherited.** It read: *"stage 2 below touches `sampler.py` only, is observation-only, and is inside D531's grant as written. It can proceed while stage 1 waits."* That stopped being true the moment the Codex review's finding 9 was sustained and moved `column.py` into stage 2 (`:1159`), and nothing updated it. Stage 2 touches **two** files, and by the rule in point 2 directly above, `column.py` is a file the ruling never saw, so it needed exactly the grant `divergence.py` needed. ✅ **It now has one: D537, 2026-09-09.** The half of the old sentence that survives is that stage 2 is observation-only and can proceed while stage 1 waits.

## Q1: the threshold rule

⚠️ **The middle-state option in the NEXT block is refuted, not adopted.** It proposed following `_pack_tier`'s seed-bit shape: unanimity sets the strong claim, the mixed case routes to an honest middle state. That assumed the middle state looks different. It does not: `renderState.ts:44-48` puts `FLAG_UNCONFIRMED`, `FLAG_SUSPECT` and `FLAG_DIVERGED` in one set and `HeatmapEngine.ts:158-160` dims all of it 0.45 toward ground (P64). Routing the mixed case there paints exactly the same bands.

| Option | Shape | Cost | Verdict |
|---|---|---|---|
| Q1-a | Fractional threshold on the bit: set when `diverged / sources >= f`, else clear. | A diverged counter in `_TierState`. | Viable, but `f` is unknowable today (P67). |
| Q1-b | Q1-a, plus the observed fraction written to the spare `reserved1` byte. | Q1-a, plus three test asserts (P65). | **Recommended.** |
| Q1-c | Q1-a, plus a renderer change to a partial dim for the middle band. | Treatment policy, which D531 rejected. | Rejected, out of scope. |

**Why Q1-b rather than the simpler Q1-a.** The fraction byte is not speculative flexibility, which §2 forbids. It is the measuring instrument for `f`. There is no per-bucket diverged count anywhere today (P67), so `f` cannot be calibrated from stored data at all; writing the fraction into a header field that `public.heatmap_columns` already persists makes it answerable in SQL, which is the same instrument that closed O1 with no browser and no credential. Q1-a alone leaves `f` a guess forever.

**Rounding rule:** `0 if n == 0 else max(1, round(255 * n / sources))`. Without the `max(1, ...)`, a single diverged source in a tier-4 NQ bucket is `round(255 / 5120) = 0` and reads as no divergence at all.

⚠️ **The byte is a lossy encoding and the Codex review's finding 8 is sustained. It does not support an exact threshold at every tier.** At NQ tier 4 there are 5,120 sources, so counts 1 to 30 all encode as 1 and counts 5,119 and 5,120 both encode as 255, which loses unanimity. Reading that byte as `n/255` overstates a one-source bucket by about twenty times.

🔑 **The resolution is free, because the encoding is exact where the calibration happens.** At NQ tier 0 a full bucket has exactly 20 sources, so the byte takes `round(12.75 n)` for `n` in 0 to 20. Every value is distinct and invertible. **Calibrate `f` at tier 0 and nowhere else.** Tier 0 is also the right population on its own merits: it is the atom the higher tiers are built from, it is the largest sample by two orders of magnitude, and it is the only tier where a source count is not itself an aggregate.

**Inverse quantization, for any reader of a higher tier.** A byte `b` in 2 to 254 means `n` in `[(b - 0.5) * sources / 255, (b + 0.5) * sources / 255)`. A byte of 1 means `n` in `[1, 1.5 * sources / 255)` because of the floor, and 255 means `n` in `[254.5 * sources / 255, sources]`, which includes but does not identify unanimity. **Stage 3 compares counts, never the byte**, and the byte exists to describe the distribution rather than to carry the decision.

## Q2: persisted history and the version byte

**Recommendation: do not bump at stage 2. Bump `VERSION` to 3 at stage 3.**

⚠️ **The reasoning this section gave at `6c4d5971` was false and the Codex review's blocker 7 is sustained by measurement.** It said an old row and a new undiverged row both have a clear flag, so the two zero readings agree. They do not. `column.py:145` writes zero to `reserved1` unconditionally while the flag comes from the OR, so a legacy row can carry `FLAG_DIVERGED` set with byte 37 at zero. Measured, not argued: 108,047 such rows on NQ, 20,593 on GC, and 3,914 on ES, against zero rows anywhere with a non-zero byte 37 (P71).

🔑 **That measurement also hands the stage-2 cohort a clean in-band discriminator, which is why the recommendation survives its broken argument.** After stage 2 deploys, the `max(1, ...)` floor guarantees any newly written row with the flag set carries byte 37 at 1 or more. So `flag set and byte 37 = 0` identifies a legacy row exactly, with no version bump, no deployment timestamp, and no citation to another document:

```sql
-- the stage-2 calibration cohort, legacy rows excluded in band
where (get_byte(frame,5)&16) = 0 or get_byte(frame,37) > 0
```

**The floor is therefore load-bearing twice over.** It was introduced to stop a single diverged source in a 5,120-source bucket rounding to zero. It also makes zero unambiguous, which is what separates the cohorts. Removing it breaks calibration as well as representation, and the mutation matrix now tests both.

Stage 3 changes what a set bit means, from "at least one source" to "at least `f`". A reader comparing rates across the deploy boundary must be able to tell, and the only alternative to an in-band marker is a timestamp recorded in a decision log, which is precisely the "evidence is never a citation to another document" failure the premises rule exists to stop.

The bump is free at both decoders and inert until something branches on it (P66): `column.py:157` raises on `magic` alone, and `bkh2.ts:74` reads `version` into the struct without branching. **Inert is the honest description and it is worth stating plainly:** the bump costs three assert edits and buys a marker, not a behaviour. The one reader taught to branch on it is the analysis SQL, not the render path.

## Stages

Each stage works end to end on its own and is deployable alone. That ordering is "grow in layers": nothing here trades a working product for an unfinished one.

### Stage 1: the dwell, unblocked by D533

⚠️ **The change below replaces the wall-clock gap rule this section carried at `6c4d5971`. The Codex review's blocker 6 sustained, and re-reading the scheduler showed the rule could not work at all.** `sampler.py:239-244` sleeps only when `delay > 0` and re-anchors only when `delay < -period`; between those two the slot fires late with no sleep. Ordinary jitter therefore produces observation gaps running from just under one period to nearly two, so a `gap > interval_ms` restart fires on healthy scheduling and the detector never reaches its dwell. The review said this; reading the loop shows it understated it (P69).

**The change.** The sampler tells the monitor when it skipped an observation, and the monitor ends the open episode on that signal. No interval is passed, no tolerance is chosen, and no wall-clock arithmetic is involved.

🔑 **This is not a new idea. It completes one already ratified in this file.** `sampler.py:270-277` is the live-disabled path, and it calls `self._extra_flags()` before its `continue` under a comment naming it F1's fix, "the monitor is stateful" (P70). A previous review found that skipping a sample without driving the monitor corrupts it, and fixed the one path it was looking at. Three other paths skip a slot and none of them drives the monitor:

| Site | Skip | Monitor driven today |
|---|---|---|
| `sampler.py:242-244` | `delay < -period`, so `k` jumps forward and the intervening slots are never taken | No |
| `sampler.py:255-266` | Drift past `_RESYNC_DRIFT_MS` re-anchors the grid and restarts `k` at zero | No |
| `sampler.py:281-294` | `sample()` raised, `failed_slots` increments, the slot is abandoned | Not reliably; `_extra_flags` runs inside `sample()`, so whether it ran depends on where the exception was raised |
| `sampler.py:270-277` | Live output not wanted | **Yes**, and this is the precedent |

**Why this beats the gap rule on every axis.** It is exact rather than heuristic, so there is no constant to calibrate and nothing for jitter to trip. A late slot is still a taken slot, so healthy scheduling produces no signal at all and blocker 6's failure mode cannot occur. It needs no `interval_ms` argument and no tolerance constant.

⛔ **The clause that used to close that paragraph, "so the `main.py:1985` edit leaves the package and the blast radius shrinks by a file", is FALSE and is corrected here, 2026-09-08. `main.py` is still in the blast radius.** It surfaced only when the edits were written out to quote level for the implementer, which is the exercise justifying itself on its first use. **The sampler does not hold the monitor.** `main.py:1998` passes `extra_flags=monitor.check`, so what the sampler has is a bound `Callable[[], int]` and nothing else; `grep` over `src/` returns exactly one construction site and no other reference. Telling the monitor about a skipped slot therefore needs a **second** callable, a new keyword argument on `ColumnSampler`, and one line at `main.py:1998` to wire it. The edit is different from the one blocker 6 removed, and smaller, but the file count is unchanged at three for stage 1.

✅ **The grant boundary is settled, D533.** The three call sites are in `sampler.py`, inside D531's grant. The method they call is one new method on `BboDivergenceMonitor` in `divergence.py`, granted 2026-09-08 for that method and nothing else. **`divergence.py` is not otherwise open**: no change to `check()`, `_counters_rising()`, `_end_episode()`, `_comparable()`, the constructor, or the module docstring.

**The primitive is not `check()`.** At a skipped slot the book at that instant was never read, so calling `check()` late would record the current book against a missed timestamp. The monitor needs to be told that continuity broke, which ends an open episode without recording an agreement. That is a different operation from an observation and gets its own name.

**What this fixes and what it does not, stated precisely, because two of the three probe cases are not defects.**

| Probe | Case | After stage 1 |
|---|---|---|
| C | A sampler stall merges unrelated episodes and manufactures firings. | **Fixed.** The sampler reports the skipped slots, so the open episode ends and the unobserved time cannot count toward the dwell. |
| B | At 1000 ms, two 60 ms events with agreement between them read as one long one. | **Not fixed, and not fixable in code.** At that cadence the agreement is never observed. This is an information limit of the sampling rate. |
| A | The same 150 ms disagreement fires on NQ and is invisible on GC. | **Not fixed, and not a defect.** The detector answers what its cadence can support. |

⚠️ **Probe B and probe A are recorded, not coded around.** The detector's claim is "disagreed at every observation across at least `dwell_ms`", and at a 1000 ms cadence that is a weaker statement than at 50 ms. Nothing in code can recover unobserved time. What is wrong today is not that the claim is weak, it is that nothing says so and the ledger drew a cross-product comparison from it; §8.53a now does say so.

**Pre-registered expected outcome, so this is a binary check rather than a narrative.** The prediction is registered here, before the change, against measurements taken on 2026-09-08 over the five sessions 2026-09-01 to 2026-09-08 (P81, P84) and the session of 2026-09-04 (P75, P72), and it is checked with the same SQL over one normal session after stage 1 ships.

⛔ **AMENDED 2026-09-09, D542: the two ABSOLUTE-RATE rows are replaced by a PAIRED WITHIN-SESSION contrast. The operator went with a recommendation I made, so per D298 this stays MINE.** The rows that left said *NQ tier 0 `FLAG_DIVERGED` 34.06% falls toward "roughly 8%"* and *NQ tier 2 `FLAG_DIVERGED` 50.00% falls*. Two independent defects killed them. **P82:** the 8% target sits below **21.36%**, the arithmetic floor of a *perfect* fix, because 8.43% is Q2's all-history full-bucket rate while 34.06% is one day; the achievable fall is 12.7 points, not 26. **P81:** five pre-fix sessions span 18.39% to 64.73% at tier 0 while the predicted fall is about 26 points, so a single before-day cannot support a before-and-after at all.

🔑 **The defence against the obvious objection, that a pre-registered criterion is being changed after seeing the data, is that NO POST-FIX DATA EXISTS to have been influenced by, and it is measured rather than asserted.** The running image was built `2026-09-07T06:28:59Z`, stage 1 is `1e310659` at 2026-09-08T15:12Z, stage 2 is `14a5c624` at 2026-09-09T06:08Z, and `src/` reaches the image by `COPY` rather than by a bind mount, so **not one column has ever been written under the new rule**. What P82 and P81 refute is the instrument, not a result, and the amendment makes an unreachable criterion reachable rather than making a failed one pass.

| Quantity | Before | If defect A is dominant | If it is not |
|---|---|---|---|
| NQ tier-0 `short_pct / full_pct` inside ONE session, US RTH | 1.26 to 4.06 across five pre-fix sessions, never once below 1.0 (P84) | Falls to about 1.0, and below the 1.26 pre-fix floor | Stays inside 1.26 to 4.06 |
| The same ratio over 04:00 to 20:17Z | 2.38 to 6.24 across the same five sessions (P84) | Falls to about 1.0, and below the 2.38 pre-fix floor | Stays inside 2.38 to 6.24 |
| NQ short-bucket divergence, screenshot window | 78.22% | Falls toward the full-bucket 11.63% | Unchanged |
| NQ full-bucket divergence, screenshot window | 11.63% | **Unchanged**, and this is the control | Unchanged |
| NQ `FLAG_UNCONFIRMED`, any tier | 21.2% to 22.2% | **Unchanged**, and this is the second control | Unchanged |

⚠️ **A ratio falls two ways and only one of them is the fix, so the DIRECTION is part of the criterion rather than a reading of it: `short_pct` must FALL and `full_pct` must NOT RISE.** A convergence produced by the full-bucket rate rising is stage 1 moving a population it cannot legitimately touch, which is the failure the fourth row exists to catch, and it would pass a ratio test read on its own.

⚠️ **1.26 is the minimum of five draws, so it is a tie-breaker and not the primary reading.** The primary reading is convergence toward **1.0**, which is what the mechanism predicts: stage 1 makes a short bucket account for dwell the way a full one already does, so the two populations should stop differing. The floor is what settles an ambiguous fall. ⚠️ **And nothing establishes how much within-session noise the ratio itself carries**, since no repeat measure exists; the paired design removes between-session variance from the contrast, not from the statistic.

🔑 **The instrument is already tracked and needs no new query: `scripts/heatmap_flag_survey.sql` Q11 emits `full_pct` and `short_pct` per session for NQ tier 0**, and its own comment at `:157-158` states the design, *"full_pct is divergence on buckets that lost no observation, so stage 1 cannot move it; short_pct is the population it targets"*. ⚠️ **Q11 is RTH-only, so the second row's 04:00 to 20:17Z window came from Q11 widened by hand and has to be widened again to check it.**

🔑 **The last two rows are what make this a test rather than a before-and-after.** A full bucket lost no observations, so stage 1 must not move it; if it does, the change did something other than what it claims. `FLAG_UNCONFIRMED` is untouched by either defect, so it holds the session-to-session variation that would otherwise be read as an effect. **A concurrent control is required because the alternative is comparing two different days of a live feed.** ✅ **The first two rows now carry their own control, which is the point of the amendment: the comparison happens INSIDE one session, so it needs one post-fix session rather than a matched pair, and the old table's "equivalent session" was never obtainable on a live feed.**

**If the short-bucket rate does not move, P68's common cause is the explanation instead and stage 3's threshold carries the whole fix.** Both outcomes are informative and the second is not a failure of the package.

### Stage 2: observe inside the existing grant

`_TierState` gains a diverged-source count; `_pack_tier` passes the rounded fraction down to the encoder. **The bit's rule is unchanged**, so no rendered pixel moves and no rate changes. What lands is the distribution needed to choose `f`, queryable as `get_byte(frame,37)` over `public.heatmap_columns`.

**The serialization path is decided here, closing the Codex review's finding 9: `encode_column` gains a `diverged_fraction: int = 0` parameter and both of its packing branches write it in place of the literal zero at `column.py:121` and `:145`.** The rejected alternative was patching the returned bytes inside `_pack_tier`, which is shorter and wrong: it puts frame-layout arithmetic in the sampler, where a later change to `_HEADER` would corrupt frames silently instead of failing at the one module that owns the layout. The default of zero keeps every existing caller compiling and behaving identically, so the parameter is not speculative flexibility under §2, it is the one call the new behaviour needs.

⚠️ **This moves `column.py` into stage 2.** The blast radius below is corrected for it, and stage 3's edit to that file is then only the `VERSION` constant.

⚠️ **Stage 2 does not settle P68, and the claim that it did is withdrawn.** The Codex review's blocker 5 is sustained on the point that matters: a stall artefact and a disturbance that causes both book disagreement and sampling loss produce the same within-hour fractions, so a fraction distribution cannot apportion them. What stage 2 does deliver is the distribution `f` needs, which is its actual job. **O9 stays open**, and the pre-registered stage-1 outcome below is what tests the attribution, because it is an intervention rather than another observation.

### Stage 3: the threshold, blocked on stage 2's data

Set `f` from stage 2's distribution, threshold the bit, bump `VERSION` to 3. **`f` is deliberately not chosen here.** Choosing it now would be the "reason for not doing work" failure in reverse: an estimate nobody ran, presented with the same confidence as a measurement. D480 is the worked example of what that costs.

⚠️ **What the plan owed and did not supply, closing the Codex review's finding 11: a histogram describes occupancy and contains no criterion. The criterion is specified here; the number is not.**

| Question | Answer |
|---|---|
| Population | NQ tier-0 buckets with `sources = 20`, on a normal session after stage 1 has shipped. Tier 0 because the encoding is lossless there; full buckets because a short one is the artefact stage 1 removes. |
| Scope of `f` | **One global value. Not per product, and not per tier.** A per-tier `f` would make the flag mean different things at different zoom levels, which is the defect this package exists to remove. Revisit only if the tier-0 distributions of the three products separate. |
| Criterion | ⚠️ **CORRECTED 2026-09-08, D535. See the degeneracy note below.** The largest `f` at which every episode in the **genuine** cohort still greys, where the genuine cohort is O9's output and not a fraction cut. `X` is the share of that cohort allowed to fall below `f`, and it is meaningful only once the cohort exists. |
| Owner of `X` | **The operator, but not yet, and not on stage 2's timetable.** It is a false-negative budget on a trader-visible signal, so it is a product decision. It arrives behind **O9**, which needs stage 1 shipped, because only an intervention separates artefact from genuine divergence. |
| ⛔ If O9 cannot separate them | **Stage 3 ships NO threshold and the byte stays diagnostic-only.** Pre-registered here so the branch is a decision rather than an improvisation. Stage 2's value is independently useful, so this is a real outcome and not a stall. Shipping an arbitrary `f` because the plan left a slot for one is precisely the D480 failure. |
| Release gates | Stage 2 shipped and one full session of data; **O9 answered**; `X` chosen or the no-threshold branch taken; the mutation rows for the threshold killed; the before-and-after table above re-run. |

⚠️ **Why the criterion had to change, and it is a defect the Codex review did not catch: `X` was inert in it.** A bucket greys when `diverged_fraction >= f`. An episode diverged at every observation has fraction `1.0`, which satisfies `1.0 >= f` for **every** `f <= 1.0`, so "the largest `f` keeping at least `X` of unanimous episodes" returns `f = 1.0` whether `X` is 1% or 100%. The parameter never bound anything.

⚠️ **And the anchor sentence had the direction backwards.** It called `f = 1.0` "the conservative end". `f = 1.0` greys the **fewest** columns and therefore drops the **most** genuine divergence; it is the aggressive end for suppression. The conservative end for a trader-visible warning is small `f`, which is today's any-of behaviour and no improvement at all. Both readings were available in one sentence, which is what a threshold criterion cannot carry.

**Stage 2 is independently actionable and is not gated on any of this**, which is the point of splitting them.

**Three things the stage 2 phase review adds to this section, 2026-09-09** (`docs/hc1b-stage2-phase-review.md`, findings F2 and open questions 1 and 2). None is actionable before stage 1 deploys, because byte 37 is zero in every stored row until it does, so each is recorded here rather than built now.

1. ⛔ **A live column and the same second reloaded from history DISAGREE on byte 37, and stage 3 must not assume otherwise.** The stored path carries the tier roll-up; the live path packs a literal zero, because `emit` and `live` are separate sinks under D345 and the live `encode_column` call is deliberately left alone. The renderer consumes both through one decode, so a greying rule written off byte 37 alone greys a live column and its own history differently. **Stage 3 greys off the FLAG, which both paths carry, and uses the byte only to set `f` offline.** This asymmetry is now pinned by `test_the_live_frame_never_carries_the_diverged_fraction`, so a later change that quietly makes the two agree fails rather than shipping.
2. **The survey has no query for the distribution stage 2 exists to produce.** `scripts/heatmap_flag_survey.sql` Q5 counts byte 37 as zero against nonzero, which is D538's legacy discriminator and not a histogram; nothing in the file buckets `get_byte(frame,37)`. Choosing `f` needs the histogram, so it is a **stage 3 release gate**, and it belongs in stage 3's own calibration script rather than in the survey, whose job is cohort identification.
3. **Q5 has no `ts` boundary, so it will report a permanent legacy count.** Legacy rows persist for the life of the table, which is correct and harmless for identifying the cohort and wrong as a calibration population. **Scope stage 3's population by the stage 2 deploy timestamp or by `byte37 > 0`, never by row count.**

## Exact edits for the implementer

⛔ **Written 2026-09-08 because the implementer is `opencode/muse-spark-1.3` at `--variant xhigh`, whose one measured failure is that it misses when it has to read the codebase rather than the brief.** Every edit below carries the **current** text verbatim and the **replacement** text verbatim. Anchor on the quoted text, not on the line number: this file's own line numbers have drifted before, and `AGENTS.md` says to anchor on the identifier.

**Rules that bind the implementer and are not negotiable.**

1. **Red before green, and the red test is its own commit.** Commit the failing test alone so the red state is in git history. Then the code that turns it green.
2. **Do not touch any file not named below.** In particular `divergence.py` is open for **one added method and one added counter**, and for nothing else.
3. **Comment budget:** 3 consecutive comment lines, 15-line docstrings, and past 10 net added comment lines a diff caps at 50% comment share. `scripts/comment_budget.py` runs off the pre-commit hook and will refuse the commit.
4. **No emoji anywhere in a code file or a commit message.**
5. **Gates are `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`.** The `--no-cache` is load-bearing; without it the check reports clean on a tree that is not.
6. **If any edit's quoted current text is not found exactly, STOP and report it.** Do not search for something similar. A near-match means the tree moved and the brief is stale.

### Stage 1 edits

**S1-E1. `src/booksmart/heatmap/divergence.py`, add the counter.** Current:

```python
        self.firings = 0
        self.suppressions = 0
```

Replacement:

```python
        self.firings = 0
        self.suppressions = 0
        # Episodes cut short because the sampler never took the slot. Stage 1's
        # control: a flag rate that does not move cannot otherwise be told from
        # a fix that never fired. D532.
        self.gaps = 0
```

**S1-E2. `src/booksmart/heatmap/divergence.py`, add the method.** Insert immediately **before** this existing line:

```python
    def _counters_rising(self) -> bool:
```

The inserted text, followed by one blank line:

```python
    def observation_missed(self) -> None:
        """End the open episode because a slot was never sampled.

        The flag claims disagreement at EVERY observation across the dwell. A
        skipped slot was never observed, so it cannot extend that claim, and
        carrying the episode across it lets unobserved time count toward the
        dwell. This is not ``check()``: the book at that instant was never
        read, so checking now would date the current book to a missed stamp.

        ``_last_counts`` is deliberately left alone, so the next ``check()``
        compares across the gap and M8 still suppresses a rise that happened
        during it.
        """
        if self._since_ms is not None:
            self.gaps += 1
        self._end_episode()
```

**S1-E3. `src/booksmart/heatmap/sampler.py`, the constructor signature.** Current:

```python
        extra_flags: Callable[[], int] | None = None,
```

Replacement:

```python
        extra_flags: Callable[[], int] | None = None,
        on_missed_observation: Callable[[], None] | None = None,
```

**S1-E4. `src/booksmart/heatmap/sampler.py`, store it.** Current:

```python
        self._extra_flags = extra_flags
```

Replacement:

```python
        self._extra_flags = extra_flags
        self._on_missed_observation = on_missed_observation
```

**S1-E5. `src/booksmart/heatmap/sampler.py`, the helper.** Insert immediately **before** this existing line:

```python
    def _to_ticks(self, levels) -> dict[tuple[int, int], int]:
```

The inserted text, followed by one blank line:

```python
    def _missed_observation(self) -> None:
        """Tell the divergence monitor a slot was skipped. D532 stage 1."""
        if self._on_missed_observation is not None:
            self._on_missed_observation()
```

**S1-E6. Call site 1, the re-anchor.** Current:

```python
                elif delay < -period:
                    k = math.floor((self._monotonic() - t0) / period)
                    continue
```

Replacement:

```python
                elif delay < -period:
                    k = math.floor((self._monotonic() - t0) / period)
                    self._missed_observation()
                    continue
```

**S1-E7. Call site 2, the resync.** Current:

```python
                    first_ms = ((epoch_now // self._interval_ms) + 1) * self._interval_ms
                    t0 = self._monotonic() + (first_ms - epoch_now) / 1000.0
                    k = 0
                    continue
```

Replacement:

```python
                    first_ms = ((epoch_now // self._interval_ms) + 1) * self._interval_ms
                    t0 = self._monotonic() + (first_ms - epoch_now) / 1000.0
                    k = 0
                    self._missed_observation()
                    continue
```

**S1-E8. Call site 3, the failed slot.** Current:

```python
                            consecutive,
                            self.failed_slots,
                        )
                    continue
```

Replacement:

```python
                            consecutive,
                            self.failed_slots,
                        )
                    self._missed_observation()
                    continue
```

⚠️ **Site 3 is deliberately unconditional even though it is ambiguous, and the implementer must not "improve" this.** `_extra_flags()` runs inside `sample()`, so an exception raised after it means the observation *was* taken, and one raised before it means it was not. Nothing outside can tell which. Ending the episode is the conservative choice in the direction this package exists to serve, which is fewer false firings, and a failed slot is already rare and counted in `failed_slots`.

**S1-E9. `src/booksmart/main.py`, wire it.** Current:

```python
            extra_flags=monitor.check,
```

Replacement:

```python
            extra_flags=monitor.check,
            on_missed_observation=monitor.observation_missed,
```

### Stage 2 edits

**S2-E1. `sampler.py`, `_TierState.__slots__`.** Current:

```python
    __slots__ = ("bucket", "flags", "levels", "mid_tick", "seen_states", "sources")
```

Replacement:

```python
    __slots__ = (
        "bucket", "diverged_sources", "flags", "levels", "mid_tick",
        "seen_states", "sources",
    )
```

**S2-E2. `sampler.py`, `_TierState.__init__`.** Current:

```python
        self.sources = 0
        self.flags = 0
        self.mid_tick: int | None = None
        self.seen_states: list[SeedState] = []
```

Replacement:

```python
        self.sources = 0
        self.diverged_sources = 0
        self.flags = 0
        self.mid_tick: int | None = None
        self.seen_states: list[SeedState] = []
```

**S2-E3. `sampler.py`, `_TierState.reset`.** Current:

```python
        self.levels = {}
        self.sources = 0
        self.flags = 0
        self.mid_tick = None
        self.seen_states = []
```

Replacement:

```python
        self.levels = {}
        self.sources = 0
        self.diverged_sources = 0
        self.flags = 0
        self.mid_tick = None
        self.seen_states = []
```

**S2-E4. `sampler.py`, count the diverged sources.** Current:

```python
                tier_state.sources += 1
                tier_state.flags |= flags & _MONOTONE_FLAGS
```

Replacement:

```python
                tier_state.sources += 1
                if flags & FLAG_DIVERGED:
                    tier_state.diverged_sources += 1
                tier_state.flags |= flags & _MONOTONE_FLAGS
```

**S2-E5. `sampler.py`, `_pack_tier`, compute the byte.** Current:

```python
            flags |= FLAG_PARTIAL  # recomputed here, never inherited

        # A-D25: bit1 only when EVERY source was unseeded, because one seeded
```

Replacement:

```python
            flags |= FLAG_PARTIAL  # recomputed here, never inherited

        # The share of OBSERVED sources that diverged, not of expected ones, so
        # a short bucket is not diluted by slots it never had. The floor of 1
        # keeps any divergence distinguishable from none, which is also what
        # makes an unset byte an exact legacy discriminator. D538.
        # budget: four lines, and the last sentence is the Q2 argument.
        diverged_fraction = (
            max(1, round(255 * tier_state.diverged_sources / tier_state.sources))
            if tier_state.diverged_sources
            else 0
        )

        # A-D25: bit1 only when EVERY source was unseeded, because one seeded
```

⚠️ **This step is RE-ANCHORED and RE-CITED after the phase review, 2026-09-09, and both corrections are applied to `sampler.py` at `0c11afc7`.** As first written it anchored on `seen = tier_state.seen_states`, which is the code A-D25's comment explains, so the insertion necessarily landed BETWEEN that comment and its own branch and left A-D25 reading as a preamble to the diverged fraction (review F5). It also cited **D532**, which is the root-cause row about `BboDivergenceMonitor`'s cadence in `divergence.py` and says nothing about the byte, the floor or the legacy cohort; the decision the last sentence makes is **D538** (review F4). The original text was transcribed faithfully by the implementer, so the defect was in this step and not in the application of it. **The general lesson, and it is why the anchor moved rather than only the citation: anchoring an insertion on a line that already carries a comment above it puts the new text inside somebody else's paragraph.** Anchor on the statement that ENDS the preceding block instead.

⚠️ **`tier_state.sources` is never zero on either emit path**, so the division is safe and must not be guarded. The rollover emit is gated by `if tier_state.sources > 0`, and the bucket-close emit is reached only after `tier_state.sources += 1` in the same call. Adding a guard for an impossible case is what the project's simplicity rule forbids.

**S2-E6. `sampler.py`, pass it.** Current:

```python
            tier=tier,
            source_count=min(tier_state.sources, MAX_U16),
```

Replacement:

```python
            tier=tier,
            diverged_fraction=diverged_fraction,
            source_count=min(tier_state.sources, MAX_U16),
```

**S2-E7. `src/booksmart/heatmap/column.py`, the signature.** Current:

```python
    tier: int = 0,
    source_count: int = 1,
```

Replacement:

```python
    tier: int = 0,
    diverged_fraction: int = 0,
    source_count: int = 1,
```

**S2-E8. `column.py`, the header-only pack.** Current:

```python
            0, row_count, 1, 0, 0, 0, tier, 0, source_count,
```

Replacement:

```python
            0, row_count, 1, 0, 0, 0, tier, diverged_fraction, source_count,
```

**S2-E9. `column.py`, the full pack.** Current:

```python
        len(entries), min(dropped, MAX_U16), tier, 0, source_count,
```

Replacement:

```python
        len(entries), min(dropped, MAX_U16), tier, diverged_fraction, source_count,
```

⚠️ **The changed field is `reserved1`, the `B` at byte offset 37 in `_HEADER = "<4sBBHIQiHHiHHBBH"`, sitting between `tier` at 36 and `source_count` at 38-39.** It is the field the survey reads as `get_byte(frame,37)`. **Do not renumber, reorder or reformat the pack calls**: the byte layout is the on-wire contract and `tests/fixtures/golden_config_gc.json` and the frame fixtures pin it.

**S2-E10. `sampler.py` imports: NO EDIT NEEDED, verified 2026-09-08.** `FLAG_DIVERGED` is used by S2-E4 and is already imported from `.column` at `sampler.py:27`, because `_MONOTONE_FLAGS` at `:48` uses it. **Add no import.** This item exists so the implementer does not add a duplicate one.

## Commit sequence

Red before green is binding throughout, and the red test is committed on its own so the red state is in git history.

⚠️ **Reordered after the Codex review's finding 13. Each decision record now precedes the edits it authorizes, which is what "allocate immediately before the `Edit`" already required and the previous table contradicted.**

| # | Commit | Stage |
|---|---|---|
| 1 | Record: `Dnnn` for the stage-1 direction, allocated in `docs/work-inventory.md`. | 1 |
| 2 | Red: the skipped-slot case. A monitor driven over a scripted truth, with one slot skipped rather than observed, fires where it should not. Fails against current `divergence.py`. | 1 |
| 3 | Green: the new method on `BboDivergenceMonitor` and the three call sites in `sampler.py`. | 1 |
| 4 | Record: `Dnnn` for Q1-b and Q2, including the `encode_column` signature change. | 2 |
| 5 | Red: a frame emitted through the sampler's public seam carries a non-zero diverged fraction. | 2 |
| 6 | Green: the counter in `_TierState`, the `diverged_fraction` parameter on `encode_column`, and the two writes in `column.py`. | 2 |
| 7 | Measure: `f` from stage 2's data at tier 0, written into this file as a premise row with its query. | 3 |
| 8 | Record: `Dnnn` for the chosen `f`, carrying the criterion and the operator's acceptance. | 3 |
| 9 | Red, then green: the threshold and the `VERSION` bump, with the `test_column.py:82` assert edit. | 3 |

**Stage 2 may run first if the operator holds stage 1.** Commits 4 to 6 depend on nothing in 1 to 3. Only commit 7's calibration depends on stage 1 having shipped, for the reason in the ordering section.

⚠️ **P65's cost figure is corrected here, closing the Codex review's finding 10.** It counted three assert edits and two of the three are not asserts: `bkh2.test.ts:97` and `columnSource.contract.test.ts:60` **write** zero into synthetic frames, which is an arrange, and an arrange edit is explicitly not change-detector evidence under `pin-the-defect`. They stay valid as legacy and default-zero cases and need no edit at all. The only assert is `test_column.py:82`, on an encoder call with no divergence input, which also stays valid because the new parameter defaults to zero. **So the real cost is zero forced edits, and the red test at commit 5 is a new assertion rather than a changed one** on a frame from the sampler's seam, which is where the review's smallest fix points and where the mutation matrix now aims.

**Commit 9 edits one assert and that is not a change-detector signal.** `pin-the-defect` reads an assert edit as evidence only once the change is shown behaviour-preserving. A `VERSION` of 3 is a real contract change, so the assert is correctly objecting. Recording it because a reviewer should ask.

## Test size and mutation matrix

All tests in this package are **small** by the project taxonomy: one process, memory, no socket, no subprocess, no sleep, no database, no wall clock. The divergence probe already meets it with an injected `monotonic`, which is what makes the stall case reproducible at all.

⚠️ **Rewritten after the Codex review's finding 12, which is sustained in full including the charge that one sentence here had the logic backwards.**

| Guard | Mutation | Must fail |
|---|---|---|
| A skipped slot ends the open episode | Delete the method body, so the skip is not recorded | The skipped-slot test |
| Every skip site reports | Remove the call at `sampler.py:242-244`, then at `:255-266`, then at `:281-294`, one at a time | A per-site test, one each |
| A late slot is not a skip | Report a skip whenever the slot ran late | A jittered persistence test at 50 ms with observations at 0, 51, 100, 151 ms, which must still fire |
| The detector still fires at all | Force `check()` to return 0 | The continuous-disagreement test |
| Diverged counter increments | Drop the increment | The emitted-frame fraction test |
| Counter resets per bucket | Delete the reset, so it accumulates across buckets | Consecutive divergent then clear buckets, where the second must read zero |
| Rounding floor | Replace `max(1, ...)` with a bare `round` | A one-source-in-5120 test, and the legacy-cohort test, because the floor is what makes zero unambiguous |
| Threshold comparison | `>=` to `>` | An emitted frame with `diverged / sources` exactly `f` |
| Threshold is applied | Keep the existing OR below `f` | Emitted frames below and above `f`, where the one below must be clear |

**Three properties of this matrix, each fixing something the previous one got wrong.**

1. ⚠️ **The old note said mutations that make the detector quieter "are all killed by the stall test". That is backwards and is corrected.** A `check()` that always returns 0 makes the stall test pass, because the stall test asserts the detector does *not* fire. The guard against silence is the continuous-disagreement test, which asserts it *does*, and row 4 exists to kill exactly that mutant.
2. **The threshold rows assert on emitted frames, not on the counter.** Retaining the existing OR below `f` passes any test that only checks equality at `f`, so the cases run below, at, and above it, read back through the frame the renderer would receive.
3. **Mutate at the seam the caller observes**, the return value of `check()` and the bytes of an emitted frame, not at the line the test names. Aiming at the named line lets the test choose its own mutant.

**Row 3 is the regression guard for the design the Codex review's blocker 6 forced.** The old gap rule would have failed it, which is the point: it is written to fail against the fix that was specified at `6c4d5971` and pass against the one specified now.

## Blast radius

| File | Stage | Change |
|---|---|---|
| `src/booksmart/heatmap/divergence.py` | 1 | One new method and one counter on `BboDivergenceMonitor` (S1-E1, S1-E2) |
| `src/booksmart/heatmap/sampler.py` | 1 | New keyword argument, one private helper, three call sites (S1-E3 to S1-E8) |
| `src/booksmart/main.py` | 1 | **One line**, wiring the second callable at `:1998` (S1-E9) |
| `src/booksmart/heatmap/sampler.py` | 2 | Diverged counter in `_TierState`, passed through `_pack_tier` (S2-E1 to S2-E6) |
| `src/booksmart/heatmap/column.py` | 2 | `diverged_fraction` parameter on `encode_column`, two writes (S2-E7 to S2-E9) |
| `src/booksmart/heatmap/column.py` | 3 | The `VERSION` constant |
| New test cases | 1, 2, 3 | The mutation matrix above; one existing assert edited, at `test_column.py:82`, at stage 3 |

⛔ **CORRECTED 2026-09-08: `src/booksmart/main.py` is BACK IN, at one line.** The row that stood here said it "leaves the package entirely" because the redesigned stage 1 needs no `interval_ms` argument. That reasoning was sound about `interval_ms` and wrong about the file: `main.py:1998` passes `extra_flags=monitor.check`, so the sampler holds a bound callable and has no reference to the monitor at all. A second callable has to be wired, and there is nowhere else to wire it. **The error surfaced only when the edits were written to quote level**, which is the argument for having done that.

⚠️ **The second correction against `6c4d5971` still stands.** "Six test asserts" was wrong in both count and kind: two of the named lines are arranges that need no edit, and the real cost is one assert at stage 3.

**Not touched:** the render path, the ramp, `renderState.ts`, `HeatmapEngine.ts`, the ring, the WebSocket protocol, HC2's pixel work, and every file HC1 named.

⚠️ **`sampler.py` is on the heatmap data path for all three products, and its output is persisted.** A defect here writes bad frames that outlive the deploy, which is a wider radius than HC1 had and is why this package carries its own review.

## Scope and stop boundaries

The sampling cadence is **not** changed by this package. P52a establishes that the 50 ms setting is a tracked compose value rather than an `.env.prod` write, so it is reachable, and it is still out of scope: it is a live rollout decision with its own history at `docker-compose.yml:189-199`, and defect A is fixable without touching it.

Ledger §8.53's headline wording stays as the operator's call. §8.53a carries the amendment.

The repository STOP conditions apply unchanged. Nothing here deletes implemented logic that is not this package's, touches `BaseFeed` or `BaseOptionsFeed`, adds a Python Rithmic path, or writes an environment file.

## Open items

- ✅ **O7 CLOSED 2026-09-08, GRANTED, D533.** One new method on `BboDivergenceMonitor` in `divergence.py`, and nothing else in that file. Stage 1 is unblocked. ⚠️ **This was called "the only blocking item" at `6c4d5971` and that was wrong, per the Codex review's finding 11.** It was the only item blocking stage 1; stage 3 still carries O8 and, behind it, O9.
- **O8: `f` is unchosen and unchoosable until stage 2 has run** (P67). It is not a number this plan withholds; it is a number that does not exist yet.
- **O9: the split between a stall artefact and a common cause is not measured, and stage 2 does not measure it.** The claim that it would is withdrawn (P68 stands as first written: sufficiency established, share **not measured and it matters**). The pre-registered table under stage 1 is what tests it, because an intervention can and an observation cannot.
- ✅ **O10 CLOSED 2026-09-08, WITHDRAWN as a question, D535.** `X` was inert in the criterion as written, so it was never a number anyone could have supplied. The criterion is corrected in stage 3, the real dependency is **O9**, and the no-threshold branch is pre-registered so stage 3 has defined behaviour either way.
- **O11: `FLAG_DIVERGED` is not the only thing greying the operator's chart, and this package does not touch the rest.** Measured on 2026-09-04, `FLAG_UNCONFIRMED` alone greys 21.2% of NQ columns, 25.1% of GC and 15.4% of ES, flat across every tier (P75, P76). **NQ tier 2 is 61.23% grey today; removing every false divergence leaves 21.38%** (P76a corrects an earlier 11.23% here). That residue is an honest report of an unconfirmed order-book seed, so the fix for it is to make the book confirm faster, which is a different defect in a different subsystem. ✅ **RULED 2026-09-08, D534: out of HC1b's scope, and opened as its own `diagnose` ranked above the remaining rendering work.** Two measurements decided it and they point opposite ways. **None of NQ's unconfirmed runs overlap the screenshot window** (P79), the earliest starting three minutes after it closes, so HC1b alone fixes the reported symptom and the residue is not a loose end on this package. And it is **not cosmetic** (P80): `mark_unseeded` deliberately does not clear the book, so a book shared with the analytics pipeline served levels that were not a confirmed image for 2 h 07 m on NQ and 3 h 19 m on GC in one session. ⚠️ **What is measured is that the book was UNCONFIRMED. Whether its levels were WRONG is not measured, and nothing here says any signal was affected** - that is the diagnosis to run, not its conclusion.

  ⚠️ **Two measurements taken 2026-09-08 change what this question is asking, and they point opposite ways.** First, the residue is **not** the operator's complaint: it arrives as 5 to 12 discrete multi-hour blocks per day and **none of NQ's overlap the screenshot window**, whose earliest run begins three minutes after that window closes (P79). So HC1b alone fully fixes the reported symptom, and O11 is not a loose end on this package. Second, the residue is **not cosmetic**: `mark_unseeded` deliberately does not clear the book, so for 2 h 07 m on NQ and 3 h 19 m on GC a book shared with the analytics pipeline kept serving levels that were not a confirmed image (P80). **The greying is the renderer correctly reporting that.** Recommended disposition is under "Recommendations" below.
- **O2 is unblocked as of 2026-09-08 and is now partly discharged.** The session of 2026-09-04 answered it in SQL, with no browser and no credential, exactly as O1 was answered; P71 to P76 are its output. W10's NQ band-width capture still needs today's session and is booked for it.

## Recommendations on the three open questions

Offered 2026-09-08 in answer to a direct request, covering O7, O11, and O10. ⚠️ **Per D298, anything taken from here is recorded as *the operator went with a decision I recommended*, never as *the operator decided*.** Ratifying is not authoring and it is not a second review, because the operator is agreeing to reasoning I claim to have already done.

### O7: grant it

**Recommend granting the one new method on `BboDivergenceMonitor`.**

| Property the recommendation turns on | Verified |
|---|---|
| There is no in-grant alternative | `divergence.py:80` and `:84` are the only two paths that end an episode, and both fire on a **reading**, which comes from `self.book.get_bbo()` and not from the caller. The sampler cannot manufacture one. The only other route is the sampler writing `_since_ms` directly, which is another module's private state and is forbidden here. |
| The change is additive | No existing method is altered. The three call sites are inside D531's grant. |
| It is fully reversible | Deleting the method and its three calls restores prior behaviour exactly. No data migration. No format change. |
| The blast radius is small and legible | `divergence.py` is 145 lines, one class, an injected clock, no I/O and no persistence. |

**Why D531 named one file is the point, not an obstacle**: it named `sampler.py` because the evidence in front of it named `sampler.py`. Blocker 6 moved the fix from a wall-clock gap rule to an exact skip signal, and that is what put the second file in scope. The grant is being extended by new evidence rather than stretched past its intent.

### O11: do not scope it into HC1b, and open it as a `diagnose` run rather than a rendering package

**Two measurements taken on 2026-09-08 point in opposite directions, and both change the answer.**

**It is not a loose end on this package.** The residue arrives as 5 to 12 discrete multi-hour blocks per day and **none of NQ's overlap the operator's screenshot window** (P79). HC1b alone fixes the reported symptom completely. The earlier framing, that a perfect fix still leaves the chart grey, was reading a daily average against a two-hour complaint.

**It is also not cosmetic, and this is the part worth acting on.** `mark_unseeded` deliberately does not clear the book, because clearing would blank the analytics pipeline and emit spurious level-removal events on the live signal path (P80). So for 2 h 07 m on NQ and 3 h 19 m on GC on a single ordinary session, a book **shared with that pipeline** kept serving levels that were not a confirmed image. The greying is the renderer reporting that correctly. **The question is therefore not "is the grey acceptable" but "why does the book go unconfirmed for hours", and that is a feed question with a possible signal-path consequence, not a rendering one.**

⚠️ **Stated precisely, because the overclaim is available and I am not making it:** what is measured is that the book was **not confirmed**. Whether its levels were **wrong** during those blocks is not measured, and nothing here establishes that a signal was affected. That is the diagnosis, not its conclusion.

**So: leave HC1b as scoped, and open the unconfirmed blocks as a separate `diagnose`, ranked above the remaining rendering work** on the grounds that it may touch the signal path where HC1b touches pixels. Its Phase 0 grep is `_unseeded_since`, `SEED_WAIT_SECONDS` and `mark_unseeded` across `tasks/` and `docs/`, and its Phase 1 command is the P79 run-length query widened to a week.

### O10: withdraw it as an operator question, because the criterion is degenerate

⚠️ **`X` cannot be chosen, and not because the data is missing. The criterion at "Stage 3" is malformed and `X` is inert in it.** A bucket greys when `diverged_fraction >= f`. An episode diverged at every observation has fraction `1.0`, which satisfies `1.0 >= f` for **every** `f <= 1.0`. So the largest `f` that "keeps at least `X` of unanimous episodes" is `f = 1.0` whatever `X` is set to. The criterion returns the same answer for `X = 1%` and `X = 100%`.

**And the anchor sentence has the direction backwards.** `f = 1.0` is called "the conservative end". It greys the **fewest** columns and therefore drops the **most** genuine divergence; it is the aggressive end for suppression. The conservative end for a trader-visible warning is small `f`, which is today's any-of behaviour and no improvement at all. Both readings of "conservative" are available in that sentence, which is exactly the ambiguity a threshold criterion cannot carry.

**The real tradeoff needs a population of genuine episodes**, and identifying those is **O9**, which stage 2 explicitly cannot settle. So the dependency is `stage 1 ships` → `O9 answered by the pre-registered intervention` → `the criterion has a population` → `X becomes a real product decision`. It is not downstream of stage 2's histogram, which is what the plan currently says.

**Recommended, in order:**
1. **Correct the criterion now**, as a plan edit rather than a deferred question. It is a defect the review did not catch and it is free to fix before any code exists.
2. **Pre-register the fallback so stage 3 has defined behaviour**: if O9 cannot separate artefact from genuine divergence, **stage 3 does not ship a threshold at all** and the byte stays diagnostic-only. Stage 2's value is independently useful, so this is a real branch and not a stall. Shipping an arbitrary `f` because a slot exists for one is the D480 failure.
3. **Keep `X` deferred**, and note that it now arrives behind O9 rather than behind stage 2.

## Adjudication of the Codex plan review

The review is `docs/heatmap-hc1b-plan-codex.md`, verdict REJECT, gpt-6-astra at max effort, reading `6c4d5971`. **All thirteen findings are sustained. None is disputed.** Two changed the design rather than the prose, and they are the two worth reading first.

| # | Severity | Verdict | Disposition |
|---|---|---|---|
| 6 | BLOCKER | **Sustained, and understated** | The gap rule is **deleted**, not patched. `sampler.py:239-244` fires a late slot with no sleep, so healthy jitter alone would have kept the detector permanently silent (P69). Replaced by an exact skip signal from the sampler, which needs no constant and cannot be tripped by jitter. Row 3 of the mutation matrix is the regression guard, written to fail against the old design. |
| 7 | BLOCKER | **Sustained by measurement** | 132,554 persisted rows carry `FLAG_DIVERGED` with byte 37 at zero (P71). The Q2 argument was false. The recommendation survives on a different and better basis: the `max(1, ...)` floor makes `flag set and byte 37 = 0` an exact legacy discriminator, in band, with no version bump. |
| 1 | BLOCKER | Sustained | Queries are now a tracked artifact, `scripts/heatmap_flag_survey.sql`, cited per row. P72 records where a recorded query disagrees with an unrecorded figure. |
| 2 | BLOCKER | Sustained | Each of the four claims either got a row (P71, P73, P78) or was withdrawn (stage 2 settling P68). |
| 5 | BLOCKER | Sustained | Dominance demoted to a hypothesis with a pre-registered before-and-after table carrying two concurrent controls. The authorization boundary is relabelled as one, not as an argument for ordering. O9 stays open. |
| 3 | MAJOR | Sustained | P53a, P54a, P62b, P66a split the fused rows. Originals kept as dated records. |
| 4 | MAJOR | Sustained | Reweighting withdrawn. Replaced by P75a's internal control: two flags, one aggregation rule, one climbs and one is flat. |
| 8 | MAJOR | Sustained | Inverse quantization bounds specified; `f` calibrated at tier 0 where the encoding is lossless; stage 3 compares counts, not the byte. |
| 9 | MAJOR | Sustained | Path chosen: `encode_column` gains `diverged_fraction: int = 0`. `column.py` moves into stage 2 and the blast radius is corrected. |
| 10 | MAJOR | Sustained | P65 counted two arranges as asserts. Real cost is zero forced edits at stage 2; the red test is a new assertion at the sampler's seam. |
| 11 | MAJOR | Sustained | Population, scope, criterion, owner, and release gates specified for `f`. O7 is no longer described as the only blocker. O8 and O10 join it. |
| 12 | MAJOR | Sustained | Matrix rewritten. The backwards sentence is corrected in place. `check() -> 0`, an unreset counter, and a retained OR below `f` each get a killing test. |
| 13 | MINOR | Sustained | Commit sequence reordered so each decision record precedes the edits it authorizes. The stage-2-first branch is stated. |

**What the review did not reach, and it is the largest thing in this package: `FLAG_DIVERGED` is not the only bit greying the chart.** The review read the plan, and the plan never measured the render predicate, so nothing in either document could have caught it. It surfaced only when the survey queried `flags & 0x38` rather than `flags & 0x10`. **NQ tier 2 is 61.23% grey and a perfect fix to this package leaves 21.38%** (P76, corrected by P76a). That is O11 and it returns to the operator as a scope question.

⚠️ **A second-reader note, because it is the pattern this repo keeps paying for.** The two blockers that changed the design, 6 and 7, were both cases where I reasoned from a mechanism I had read and not from the one that runs: the scheduler's fall-through branch and the unconditional zero at `column.py:145` were each three lines from code I had already quoted in a premise row. Reading further in the same file would have found both. The review is worth what it cost, and the cheaper instrument was available first.