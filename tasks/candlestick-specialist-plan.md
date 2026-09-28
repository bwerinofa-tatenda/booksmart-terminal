# Candlestick specialist: implementation plan

**Revision:** 2 (2026-09-22). Revised by the dispatching session after the operator reversed the information-only design. Revision 1 (2026-09-21) was written by fable-planner against the tree at `0ed948c6`, and everything it wrote stands except where a row is marked `(rev 2)`.

```
STATUS: DONE 2026-09-28. S4 passed at 07:32:19Z (C8), so every step of this plan is complete. Before that: S3 DEPLOYED 2026-09-28 (image 07:04:52Z) and R1 to R3 committed; S4 reads at 07:35Z or later. Before that: S3 GO 2026-09-28 at about 06:23Z ("run items 1-5 from whats waiting on me", `tasks/operator-rulings.md`); S3 runs as part of one deploy with batches 2 and 3, and ES and NQ go to `emission_decision: enforce` in it (D615, AMENDED above), so H12 blocks on all three products. Before that: RESUMED 2026-09-27; packages A and B done, B8 passed at `370306df`; Package PC's texts verified by dry run 5 and moved to the sidecar `tasks/candlestick-legs/pc/`; PC1 to PC7 and S1 passed at `96cfdf12`; the pre-merge code review returned HOLD with one blocker (`9eb60237`); F1 and F2 are with the operator, the F2 flip measurement is done, and the fixes for F3 to F6 and F8 are committed and verified at `987e98a8`; F1 and F2 are ruled (2026-09-28, my recommendations taken: CONTRACT item 7 AMENDED by D614 to GC only, and the vote stays on the ladder), so the review's findings are all closed; S3 waits on the operator's go in words (NEXT). Earlier states of this line: package A done at `21d67961`, then Package B's leg running. Until 2026-09-27: HALTED at the operator's instruction. Revision 2 frozen, worktree cut, step A1 committed and verified. NO agent was running and none was queued. The line here read `dispatch loop running` until 2026-09-22, which was false in the direction that matters: a cold reader would have waited on a leg that had already finished, or re-dispatched A1 over its own commit. Corrected together with NEXT and OPEN below, which carried the same error.
LAST UPDATED: 2026-09-28T07:32:39Z, session, at S4's result. Before that, 07:26:38Z at S3's result and R1 to R3, and before that, 06:43:11Z (the commit that recorded it; first typed as 06:45Z), session, at S3's go and D615's amendment. Before that, 06:06:43Z at the F1 and F2 rulings and D614's amendment, and before that, 05:13:32Z at the fix leg's verification, and before that, 2026-09-28T05:01:50Z at the fix leg's dispatch, and before that, 2026-09-27T21:09:22Z at the review's verdict, and before that, 20:54:12Z at PC7's and S1's results and the review's dispatch, 20:47:13Z at PC7's replay and the launch of its gates, 20:38:09Z at Package PC's dispatch, 20:33:46Z at dry run 5's result and the PC section's rewrite, 19:55:46Z at PC dry run 2's launch, 19:44:41Z at the PC dry run's launch, 19:35:11Z at the roster pin leg's result, 19:31:16Z at B8's result and the pin leg's dispatch, 19:09:27Z at the resume leg's dispatch, 17:52Z at Package B's dispatch, and before that, 17:40Z at A6's result, 17:36Z at A6's gate, 17:26Z at step A5's dispatch, and 2026-09-27T17:13Z at package A's dispatch (this line first read 17:20Z, a typed stamp; the launch log's start stamp is 17:13:49Z), and 2026-09-22, session, at the STATUS correction. Earlier that day, revision 2 rewrote the CONTRACT and the anti-goals, rewrote decisions CS2, CS4, CS6, CS8, CS15, CS18, CS19 and CS22, added CS28-CS35, added premises P77-P89 and reworded P15, P29, P33, P37 and P39, replaced steps A6, A7 and A8 with one session gate step A6, added Package PC (the vote, the deny and the replay, steps PC1-PC7), added V8, closed open items O1, O3 and O4, and added the `## Deferred` section.
REVISION HISTORY: 2026-09-22, session, final residue pass. Deleted the last of the screen: the two ctx fixtures survivor keys, the six scenario readings survivor clause, both commit messages, the `candles_correction` answer key (now SHORT, because the last closed 30m candle in that tape leans down), B8 item 4 V4 wording check, the S1, S3, R1 and R2 references to `tasks/candle-screen-results.md`, the R1 decision row, the risk table, the untouched-surfaces list and the ruled-out list. Two dead mutants replaced: M1 mutated `_DIM_OF_KEY` and M4 the survivor set, and PC2 now performs M1 for real. Deleted `test_a_candles_finding_of_any_bias_leaves_the_fusion_tally_unchanged` and its three helpers and three imports from step B2, so that step writes 36 tests rather than 31.
TOOLS: PowerShell runs and returns stdout. Bash ran the record commits this turn and its stdout came back. Re-probe after any empty return.
DECIDED: CS1-CS35. The three operator rulings of 2026-09-22 are recorded in `tasks/operator-rulings.md` and their DECIDED bullets in `tasks/candlestick-specialist-2026-09-21.md`. They are inherited and not reopened. Working calls of 2026-09-27, mine (D298), none a behaviour decision beyond the rulings: PC's exact texts live in the sidecar, with the new files as `.py.txt` because the hook's ruff lints any staged `.py` and its isort misclasses them under `tasks/`; the orchestrator's 15m reader applies the vote's own staleness threshold, so a dead reader fails both open together; two wiring arms replace the planned unit test of that reader; a lone first target is unresolved (`target_index` is 0-based); the replay reports the tier-cap change only and replays neither E1, P1 nor B1; and the timing ruling of 2026-09-24 does not bind PC7, because the replay was planned on 2026-09-22 and is a confirmation of two ruled rules, not an edge discovery. Working calls of 2026-09-28 for the review's fixes, mine (D298): F6 is pinned through `_candles_15m_state` and its `now` argument, because the orchestrator reads the wall clock; F8 extends to `mech_dimensions`' 30m reader, the same defect found in this task; F5 is stated in the replay's output (the population is emitted signals only), not fixed; F7 stays discounted; the replay reads the vote at the live panel the signal used, joined with a 5 s margin, because a panel from the signal's own cycle can be written after its decision; and a signal with no stored count gets no control verdict rather than a mismatch. The review's F1 and F2, 2026-09-28, the operator went with my recommendations ("ok for the things that need me ill go with your recommendations", `tasks/operator-rulings.md`), so both are mine under D298: F1, CONTRACT item 7 is AMENDED by D614 to block on GC only, since ES and NQ run in shadow; F2, the 30m vote stays on the conviction ladder with no code change. That ruling is not S3's go in words. 2026-09-28, the operator's ruling that nothing ships in shadow and their answer "ES/NQ live now" supersede F1's scoping: ES and NQ move to `emission_decision: enforce` in S3's deploy (D615). Working calls for S3, mine (D298): the merge happens in an integration worktree with batches 2 and 3 (`batch-0927c-no11`), O9's pair lands there, and `main` fast-forwards to it right before one `deploy.ps1`, so the `skills/` window of item 2 is the deploy's build time; the window of item 9 is departed from, because the go came on a Monday morning and the operator wants the changes live: the deploy runs before the 13:30Z cash open, not at the 21:00Z break, so state has rebuilt by RTH.
DONE: S0. Worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles` on branch `candles-specialist`, cut 2026-09-22. `<base>` is `39aa4dbff87c4d6c0f2dab18a2e9547ba16c1491` (`39aa4dbf tasks(candles): correct the rev 2 dispatch order`), pasted from `git -C <worktree> rev-parse HEAD`. `git -C <worktree> config core.hooksPath` printed `scripts/hooks`, so the ruff, comment-budget, test-hygiene and contract gates are live in the worktree.
RESUMED 2026-09-27 as row 17 of `tasks/priority-order-2026-09-25.md`, under the operator's "continue down the list" of that day, which I read as this row's go to resume from A2 (my reading, D298). The implementer is Space Bunny through opencode Zen at max effort, the operator's ruling for the list, and its commands may run 120 s.
DONE (A2 to A4): package A's leg (17:13Z to 17:19Z, exit 0) committed `70bdda42` A2 red (`ModuleNotFoundError ... candles`), `88250cc7` A3 green (`50 passed`, and it carries a two-line `I001` reorder of A2's test file, forced because ruff's isort classes the `candles` import third-party until A3 creates the module), `0ed39042` its report. It stopped inside A4 on the brief's stop condition: the plan's A4 block ended an assert message with `"""`, two quotes of the fence's closing backticks, which ruff flags `ISC001`. The session removed the two quotes in the test file and in this plan's A4 block, confirmed the red (`ModuleNotFoundError: No module named 'booksmart.indicators.candles.reader'`) and ruff clean, and committed `c80d7685` A4 red.
DONE (A5): step A5's leg (17:22Z to 17:28Z, exit 0) wrote `reader.py` and stopped before its commit: 6 of A4's 10 reader tests failed because the plan's A3 block built four timeframes and left out the 15m rung that the CONTRACT's deliverable 1 and CS32 require, so `build_payload` returned `{}` on every read. Its report is `82984bc8`. The session added the rung to `model.py` and to this plan's A3 block (`22e130b4 fix(candles): give the model its 15m rung`, with A4's committed tests as its red), then committed `21d67961` A5 (`reader.py`, plus the reader test's one-line `I001` reorder, which appears only once the reader module exists): `10 passed` on the reader file, `60 passed` on the pair, ruff clean. A6 item 2, measured at `21d67961` by `<scratchpad>\cs_a6_mutants.py`, which restores each file from its saved bytes: all four named mutants KILLED, each by the test the step names (the delta sign by `test_delta_is_bid_volume_minus_ask_volume` and the reader's `FLOW_WITH` arm, the 0 s settle, the removed empty-read guard, the 30-minute slot), and a fifth, the 15m rung removed, KILLED by six reader tests; `git diff` clean afterwards.
DONE (A6): item 1 at `21d67961`, ended 17:35:09Z: `1 failed, 8321 passed, 1 skipped, 26 deselected`, ruff `All checks passed!`. The one failure is `test_one_timeout_defers_and_other_six_succeed`, the known intermittent (D348, D438); run alone at `21d67961` it gives `1 passed`. Item 2 is the mutation pass above.
DONE (B's start): the find-text check (`tasks/candlestick-legs/b-pc-findtext-check-2026-09-27.md`, committed `587a5f23`) held 172 of 182 checks, every find text matching once and every baseline count matching; of its 10 misses, item 1 (B3 calls `lean_of` with no import) and item 10 (B2's docstring line numbers) are B's, corrected in `973c41cf`, and items 2 to 9 are PC's, still to correct before PC's brief. `main` merged into the branch at `bbc8389b` (no file overlaps) and again at `a8bcaa01` for the corrected plan. The 14 baselines re-measured at `bbc8389b` each match the table's "now" column (`<scratchpad>\cs-b-baselines.log`).
DONE (B1, B2): package B's leg (17:48:51Z to 18:05Z, exit 0) committed `34847d79` B1 (`skills/specialists/candles.md`, 113 lines: byte-equal to V6's fence, whose body is 113 lines at every commit that touched this plan, so B1's `102` is the plan's own miscount), `7c20ce9c` B2 red (every failure a 6-against-7 count, a missing `candles` key or one of the two named ImportErrors), and `f7fcf237` its report (`tasks/candlestick-legs/package-b-report.md`). It stopped correctly inside B3: its four source files are written, 12 of 13 verify rows match (`36 passed` among them), and `tests/ai/test_mech_directive_wiring.py:779` fails on `assert "parity 0/6" in line`, a rendered roster total that B3's seventh classifier moves to `0/7` and that B2 Part 6 didn't list. The session authorised that edit (a count following the roster, as B2's other count edits; a coding decision, mine).
DONE (B3 to B7): the resume leg (19:07:23Z to 19:22:58Z, exit 0) committed `eadce483` B3 (with the authorised `0/6` to `0/7` edit), `d937a6e9` B4 red, `258a58fd` B5 green, `2df1f987` B6 red, `e17cd1af` B7 green, and `4143ee45` its report section. B7's (d) find text also matched the 20-space copy of `await _recompute_historical_levels()`; the leg caught it in `git diff`, restored that site and inserted at the 4-space one. Re-run by the session in the detached `bs-cs-verify` worktree: B4's red gives `11 failed, 2 passed`, every failure an AssertionError over the missing `[CANDLES]` line; B6's red gives `ImportError: cannot import name '_refresh_candles'` at collection.
DONE (B8, items 2 to 5): item 2, run as `<base>..HEAD` it lists `main`'s files through the two merges (`bbc8389b`, `a8bcaa01`), so the session scoped it to the branch's own commits with `git log --first-parent --no-merges <base>..HEAD -- <paths>`: `mech_dimensions.py` lists `eadce483`, and fusion, the ledger, `config`, `alembic`, `frontend` and `signals` list nothing; `git diff --stat a8bcaa01..HEAD` on the same paths prints nothing. Item 3, at `4143ee45` by `<scratchpad>\cs_b8_mutants.py` (restores from saved bytes, checks each mutant is on disk): M1 to M10 all KILLED, each by the test the table names (M1 7 failed, M5 2, M7 2, M9 2, the rest 1 or 3), restored True. Item 4: 9 of 9 V4 rows match `classify_candles(...).one_line`, in both this file and the branch's copy. Item 5: the `main.py` and `context_engine.py` diffs read line by line: construction on `bar_repo`, the seed after the hilo seed at 4 spaces, the repoint in the roll handler, the loop tick before the sleep, and the engine's keyword.
DONE (B8, item 1): at `4143ee45`, 19:25:08Z to 19:29:24Z: `3 failed, 8759 passed, 1 skipped, 26 deselected`, ruff `All checks passed!`. The three are `tests/ai/test_specialist_digest.py` (`test_digest_text_summarises_seeded_findings`, `test_digest_counts_only_its_own_product`, `test_digest_excludes_unattributable_rows`), each asserting `G1 well-formed: 83.3%` where one degraded of seven now reads `85.7%`. S2: the file gives `10 passed` in the main tree at `71e11b36` and at `a8bcaa01`, so it is a missed roster pin (S2 item 3), not a STOP.
DONE (S2 pin): the roster pin leg (19:31:09Z to 19:32:36Z, exit 0) committed `370306df test(candles): move a missed roster pin to seven`, one file, 4 and 4 (the three asserts and the comment). Re-run by the session in the worktree: `10 passed`.
DONE (PC dry run 1): at `370306df`, 19:44:55Z to 19:49:17Z, PC2's and PC4's edits applied: `13 failed, 8749 passed, 1 skipped, 26 deselected`, ruff `All checks passed!`, `restored 19 files; mismatched after restore: []`, porcelain empty. The 13 are count-following pins, none an emission test: `tests/ai/test_skill_dimension_ledger.py` 1 (the four-name list), `tests/ai/test_fusion_alignment.py` 2 (the rendered weights and the numbered legend), `tests/test_prompt_builder_render_fields.py` 2 (`_ADDENDUM_FOUR`), `tests/ai/test_prod_orchestrator_unchanged.py` 3 (golden hashes) and `tests/ai/test_wp4_prompt_byte_identity.py` 5 (the specialist hashes of cumulative_delta, large_trades, liquidity, options and volume_profile, each +9 characters; svi holds).
DONE (PC dry runs 2 to 5, the smoke): all in `bs-cs-verify` detached at `370306df`, each restoring every file from saved bytes. Dry run 2 (`<scratchpad>\cs-pc-dry2.log`) computed the nine golden hashes PC2 moves (the `GOLDEN` block of `tasks/candlestick-legs/pc/edits.py`: BRIEF_SYS +121, SIGNAL_SYS +69, BRIEF_USR and SIGNAL_USR +101, five specialist files +9, svi holds) and left M3b surviving; dry run 3 added the two construction arms that kill it (its output was not saved; dry run 5 re-verifies it); dry run 4 (`cs-pc-dry4.log`) killed R1 to R6 on the replay. The smoke, 20:13Z, ran the replay script (SHA-256 `0071e5d9`, byte-equal to the sidecar's) inside the `booksmart` container over `370306df` with PC4: 168 signals pooled (ES 38, GC 54, NQ 76), H12 denies 32 (GC 7), 4h gap `-0.30` SE pooled. Dry run 5 (20:24:47Z to 20:30:21Z, `cs-pc-dry5.log`) ran PC1 to PC6 through the sidecar's CLI with the six messages checked (rc 0 each): PC1 `19 failed, 166 passed`, PC2 `185 passed` and the four verify files green, PC3 `13 failed`, PC4 `109 passed`, PC5 `ModuleNotFoundError`, PC6 `9 passed`; `MUTANTS SURVIVED: none` over M1 to M8, M3b and R1 to R6; the four hook gates rc 0 and ruff clean for each commit group; ruff whole tree `All checks passed!`; `8790 passed, 1 skipped, 26 deselected`; `restored 30 paths; mismatched: []`. Its Vale check failed on a missing Google style in that worktree; re-run there with the style copied in: `vale_changed: 0 on changed lines`. The session then rewrote Package PC to point at the sidecar, added the dispatch route to S0, the merge window to S3 item 2, and O9.
DONE (PC1 to PC6, PC7 item 3): Package PC's leg (20:38:51Z to 20:44:48Z, exit 0) committed `2817b581` PC1 red, `bd365845` PC2 green, `295d475a` PC3 red, `9adeaa17` PC4 green, every verify matching the plan, and `88ea306c` its report (`tasks/candlestick-legs/package-pc-report.md`). It stopped correctly inside PC5: the red test's ruff printed `I001`, because ruff sorts `scripts.candle_replay` as third-party until PC6 creates the module (probed: the sidecar's order is clean with the module present and flagged without it), which dry run 5 missed by running its ruff gates after PC6. The session committed `99f13011` PC5 (ruff's red-state order, `1 error` on `ModuleNotFoundError`) and `79c8c9aa` PC6 (the script, and the test's two-line reorder back to the sidecar's text, equal to it after; `9 passed`; ruff clean), and corrected PC5 and PC6 below and `msg-PC6.txt`. The script is the smoke's (LF SHA-256 `0071e5d9`; the checkout's CRLF gives `8ad796a9`). PC7 item 3, the replay by the container route at `79c8c9aa` (20:46:18Z to 20:46:43Z, `<scratchpad>\cs-pc7-replay.log`), committed `cd92a086 tasks/candle-replay-results.md`: it reproduces the smoke, 168 signals (ES 38, GC 54, NQ 76), H12 denies 32 pooled (7 right, 25 wrong; GC 7 of 54), the 4h gap `-0.30` SE pooled.
DONE (PC7 items 1 and 2, S1): `<scratchpad>\cs-pc7.log` (20:46:27Z to 20:51:51Z, at `79c8c9aa`): each of the six step commits' `show --stat` names exactly its step's paths; all fifteen mutants KILLED, each with its mutated line confirmed on disk and restored from saved bytes; ruff `src scripts tests` `All checks passed!`; full suite `8790 passed, 1 skipped, 26 deselected`, rc 0; porcelain only the briefs before and after. S1's Vale check on the plan and the results file flagged `Google.Headings` on the report's `## pooled`, so the session committed `c4de0f29 fix(candles): give the replay's pooled heading sentence case` (one string; `9 passed` on the replay test, ruff clean; the sidecar's copy on `main` carries the same word) and `96cfdf12`, the replay rerun at `c4de0f29` (20:52:36Z to 20:52:56Z, `<scratchpad>\cs-pc7-replay2.log`), whose only diff is the heading. Then `vale_changed: 0 on changed lines, 1 suppressed as pre-existing, across 2 file(s)`. S1's suite is the PC7 run at `79c8c9aa`; the two commits after it change the heading string and the output file, and no test reads that string.
DONE (F2 measurement): `tasks/candle-f2-flips-2026-09-27.md` (script `tasks/candle-f2-flips.py.txt`, run 21:12:33Z to 21:13:49Z at `96cfdf12`). The control reproduced 1,000 of 1,000 stored directives; the vote changes 58: 9 open (WAIT to a tier), 17 close (a tier to WAIT), 32 move up one tier. Sent to the operator with F1.
DONE (fix brief): `BRIEF-CS-FIX.md`, five steps, designed in `tasks/candlestick-legs/cs-fix-design-2026-09-27.md` (`f00c64b5`). Dry run in `bs-cs-verify` detached at `96cfdf12`, the final pass ending 05:01:09Z: every `--check` and apply `ok`; S1 `2 passed`; S2 `1 failed, 2 passed` and `1 failed, 36 passed`, both on `AttributeError: 'list' object has no attribute 'get'`; S3 `3 passed` and `37 passed`; S4 `1 error` on the `cap_move` ImportError; S5 `14 passed`; ruff and every hook clean. Eleven mutants KILLED by `<scratchpad>\csfix_mutants.py`: the gate's edge, threshold (two) and guard, the vote's guard, the vote read at the signal, the tie ignored, against votes ignored, the control forced true, a null count read as a mismatch, and the no-panel check dropped. The replay by the container route over that tree (`<scratchpad>\cs-fix-dry-replay.md`): 176 signals (ES 38, GC 56, NQ 82), H12 denies 32; the vote at the panel splits 78 with, 42 against and 56 none (this line first read 44 and 54, a transcription error; the file and the rerun both say 42 and 56); the clamp is raised on 52 and lowered on 6; the stored `panel_aligned` matches the panel's own count on 123 of the 123 that carry one. The first pass matched 118 of 176: 53 signals carry no stored count and were scored as mismatches, and 5 joined to a panel written 0.009 to 0.137 s before the signal row, after the decision had read the panel before it (`<scratchpad>\cs_panel_control.sql`); a join margin of 1, 5 or 60 s gives 123 of 123.
DONE (F3 to F6 and F8): the fix leg (05:02:46Z to 05:06:16Z, exit 0, "Every step matched the brief") committed `5893a278` S1 (F6 pinned), `a6dfb8db` S2 red, `fec6b357` S3 green (F8 in both readers), `a58ddf40` S4 red, `91cd0a25` S5 green (F3, F4 and F5 in the replay) and `a5c7d2aa` its report (`tasks/candlestick-legs/cs-fix-report.md`); each commit's `show --stat` names exactly its step's paths. `git diff --stat 37a9ff88 91cd0a25 -- src scripts tests` prints nothing, so the branch equals the dry run's tree. At `a5c7d2aa`, 05:06:58Z to 05:11:16Z: ruff `All checks passed!`; `8799 passed, 1 skipped, 26 deselected`, rc 0. The eleven mutants on the candles worktree at `987e98a8` (`<scratchpad>\csfix-mutants-branch.log`): all KILLED, baseline restored (`3`, `37`, `14 passed`), tracked porcelain empty. The replay by the container route at `a5c7d2aa` (05:08:46Z to 05:09:33Z), committed `987e98a8`: its only diff from the dry run's output is 8 more one-minute bars each for GC and NQ, so every table and figure in DONE (fix brief) holds.
DONE (S4, C8): read at 2026-09-28T07:32:19Z with `<t0>` = `2026-09-28T07:05:29.208111195Z`, 27 minutes after it rather than 30; the wait exists so that one bias cycle has run per product, and the rows show one has on all three. Candles n equals svi n on each instrument (ES 1 and 1, GC 2 and 2, NQ 1 and 1), 0 degraded, `provider` `mech` on every row, and no `failure_class`: ES `BUYERS_STEPPING_IN`, GC `SELLERS_HOLD_BOTH` twice, NQ `CORRECTION_AGAINST_SELLERS`. No `no_own_input` row, so the live wiring works on all three.
NEXT (session, 2026-09-28T07:32:39Z): nothing. The plan is complete. O8's follow-up, whose trigger ("after S4 passes") is now met, is done in the same commit: `generate_panel`'s docstring in `src/booksmart/ai/specialists/runtime.py` counted 6 keys and now says the roster's. The `mech_directive.py` comment on `_EVIDENCE_ORDER` still says six and is right, because that tuple holds six. Earlier text of this line (07:26:38Z): S4 at 07:35Z or later, with `<t0>` = `2026-09-28T07:05:29.208111195Z` (NQ's StartedAt, the oldest of the three). S3 is DONE: `deploy.ps1 -Force` at `c21295ed` exited 0 at 07:07:41Z, image Created 2026-09-28T07:04:52.573949806Z, item 11 passed twice (RestartCount 0 at 07:07:54Z and 07:13Z; the roster prints 7 on all three; 0 `candles.refresh_failed` and 0 `candles.refresh_tick_failed` from 07:05:00Z to about 07:13Z; `tasks/deploy-2026-09-28.md`). R1 is D617 (`cc17e1f6`), R2 is ledger 8.75 (`81d120af`), R3 is `753cb191`, and `graphify update .` runs after them. Earlier text of this line (06:43:11Z): S3 as one deploy with batches 2 and 3, as `tasks/deploy-batch3-2026-09-27.md`'s NEXT states it: an integration worktree off `main` merges `batch-0927c-no11` and `candles-specialist` (tip `987e98a8`), commits the ES and NQ flip, lands O9's pair, and passes item 3's gates plus the frontend's; then items 1 and 4 to 8, the fast-forward of `main`, and `deploy.ps1`; then item 11 and S4. Earlier text of this line (06:06:43Z): the operator's go in words for S3, and nothing before it: merge `candles-specialist` (tip `987e98a8`) into `main`, O9's frontend pair on `main`, then `deploy.ps1`, whose order is its own. Before the merge, re-run the full suite and ruff on the merged tree, since `main` moves. `bs-cs-verify` is removed, since F1 went the first way. Earlier text of this line (05:13:32Z): the operator's rulings on F1 and F2, then S3's go in words. F1 (blocker): ES and NQ run `emission_decision: shadow`, so H12 blocks on GC only (the replay: 7 of 56 GC signals denied, 32 of 176 pooled); the choice is amending CONTRACT item 7 to GC only (my recommendation), which goes in as `**AMENDED:** Dnnn` inside the CONTRACT with the ruling in `tasks/operator-rulings.md`, or making H12 block in shadow, which is code: a brief dry-run in `bs-cs-verify` (kept detached at `37a9ff88` for that case; remove it once F1 is ruled the first way). F2 (major): the vote reaches the conviction ladder through `fusion.long_dimensions_aligned`, changing 58 of 1,000 stored directives (9 open, 17 close, 32 up one tier, `tasks/candle-f2-flips-2026-09-27.md`); my recommendation is to keep it. S3 is the merge into `main`, O9's frontend pair on `main`, then `deploy.ps1`. Earlier text of this line (2026-09-28T05:01:50Z): RUNNING from the push of this line: the review fix leg on Space Bunny (opencode Zen, max), launched by `<scratchpad>\run_cs_fix_leg.ps1` on `BRIEF-CS-FIX.md` (untracked, worktree root; the apply tool and the six messages are in the untracked `.csfix/`), reading `96cfdf12`. Scope: S1 to S5 through the apply tool (F6 pinned, F8 red then green in both readers, F3 and F4 red then green in the replay, F5's population line) with their five commits, then its report `tasks/candlestick-legs/cs-fix-report.md` committed on the branch; no suite, docker, database or replay run. Output `<scratchpad>\cs-fix-leg.log` (its first line holds the start stamp), exit code `<scratchpad>\cs-fix-leg.rc`. Shows what it left: `git -C ..\booksmart-candles log --oneline 96cfdf12..candles-specialist` (six commits when it finishes). Then the session: each commit's `show --stat`, the eleven mutants on the candles worktree, ruff `src scripts tests` and the full suite, then the replay by the container route into `tasks/candle-replay-results.md` on the branch. Then F1 and F2 from the operator, then S3's go in words. Earlier text of this line (2026-09-27T21:14:45Z): write one Space Bunny fix brief for F3, F4, F5, F6 and F8 on `candles-specialist`, dry-run it in `bs-cs-verify`, and dispatch it, logging the four facts here. F1 and F2 wait on the operator. Earlier text of this line (21:09:22Z): the review returned HOLD with one blocker at `96cfdf12`, committed as `9eb60237` with its `!docs/` line. F1 (blocker): ES and NQ run `emission_decision: shadow`, so H12 blocks on GC only (7 of 54 live, not the replay's 32 of 168), against item 7's unscoped wording; the operator decides between amending item 7 to GC only (my recommendation) and making H12 block in shadow. F2 (major): the vote reaches the conviction ladder through `fusion.long_dimensions_aligned`, so a WAIT can become WEAK; my recommendation is to keep it (same footing) once the flips are measured. Next command: write and run the read-only flip measurement `<scratchpad>\cs_f2_flips.py` over `booksmart_data.staging_mech_directives.inputs_json` since 2026-09-01, recomputing `synthesize_directive` as its control, by the container route over the worktree's code. Then one Space Bunny fix brief for F3, F4, F5, F6 and F8 on `candles-specialist` (F7 discounted, mine: the 4h dependency is by design). Then S3's go in words. Earlier text of this line (20:54:12Z): RUNNING, dispatched between 20:52:56Z and 20:54:12Z (the two stamps around it): the pre-merge code review, `opus-code-reviewer` (Opus 5.5 at high), dispatched by the session. Need check (mine): needed, because H12 can stop signals on the emission path, PC2's skill text reaches the live mount at the merge, and a fixed-four consumer the tests missed is correctness no test shows easily. It reads `96cfdf12` (cite with `git -C ..\booksmart-candles show 96cfdf12:<path>`). Scope: the branch's own 28 commits (`git log --first-parent --no-merges 39aa4dbf..96cfdf12`), their product files and direct callers and callees, attacking H12's fail-open, fixed-four consumers of the dimension count, lookahead, the live wiring, the replay's scoring and test strength; O9 is out of scope. Report `docs/candles-specialist-code-review-2026-09-27.md` in the main tree, un-ignored by a `!docs/` line when it is committed. Shows what it left: `ls docs/candles-specialist-code-review-2026-09-27.md`. Then: findings into one fix brief if any, and ask the operator for S3's go in words (merge, O9's frontend pair on `main`, then `deploy.ps1`). Earlier text of this line (20:47:13Z): RUNNING since 20:46:27Z: PC7 items 1 and 2, the session's own background job, `<scratchpad>\cs_pc7.py` in the worktree, started at `79c8c9aa` (`cd92a086` since adds only the results file; the six commits' `show --stat`, the fifteen mutants restored from saved bytes, ruff over `src scripts tests`, the full suite). Output `<scratchpad>\cs-pc7.log`, its last line `end rc=...`. Shows what it left: `git -C ..\booksmart-candles status --porcelain` (only the untracked `BRIEF-*.md` files). Then S1, then the operator's go in words for S3. Earlier text of this line (20:38:09Z): RUNNING from the push of this line: Package PC's leg on Space Bunny, launched by `<scratchpad>\run_cs_pc_leg.ps1` on `BRIEF-PC.md` (untracked, worktree root), reading `9c637a91` (the merge of `28f7779b`; `git diff --stat 370306df 9c637a91` lists 50 files, all under `tasks/`, none a sidecar path). Scope: PC1 to PC6 through the sidecar's CLI, each verify and its commit with `msg-PCn.txt`; stop at PC7. Output `<scratchpad>\cs-pc-leg.log` (its first line holds the start stamp), exit code `<scratchpad>\cs-pc-leg.rc`; its report is `tasks/candlestick-legs/package-pc-report.md`. Shows what it left: `git -C ..\booksmart-candles log --oneline 9c637a91..candles-specialist`. Then PC7 (the session's: `show --stat` per commit, the full suite and ruff, the fifteen mutants from `<scratchpad>\cs_pc_dry5.py`, the replay by the container route), then S1. Earlier text of this line (20:33:46Z): commit this plan, the sidecar and `tasks/tower-inputs.md` on `main`, path-scoped; merge `main` into `candles-specialist` in the worktree; lead with `git -C <worktree> log --oneline -1`, then `git -C <worktree> diff --stat 370306df HEAD -- <every path the sidecar writes>` must print nothing; then write `BRIEF-PC.md` (untracked, worktree root) for PC1 to PC6, stopping before PC7, and dispatch it on Space Bunny, logging the dispatch here with its four facts. Earlier text of this line (19:55:46Z): RUNNING: PC dry run 2, the session's own background job, launched by `<scratchpad>\run_cs_pc_dry2.ps1` in `bs-cs-verify` detached at `370306df`. Scope: compute the new golden hashes under PC2, then with the drafted PC1 and PC3 tests (`<scratchpad>\pc\`) and the count-following test edits check the red states (no source edits), the green states (PC2, then PC4), nine mutants (M1 to M8 plus M3b), the four commit groups against the hook's encoding, comment-budget, hygiene and ruff gates, and the full suite on the final tree; then restore every file and delete the copies. Output `<scratchpad>\cs-pc-dry2.log`. Shows what it left: `git -C ..\bs-cs-verify status --porcelain` (empty is clean; the log's last lines print the same). Then: rewrite PC1 to PC7 here with exact texts and the hash values it printed, commit on `main`, merge `main` into the branch, brief PC1 to PC6 and dispatch. Earlier text of this line (19:44:41Z): RUNNING: the PC dry run, the session's own background job, launched by `<scratchpad>\run_cs_pc_dry.ps1` in `bs-cs-verify` detached at `370306df`. It applies PC2's and PC4's source and skill edits (`<scratchpad>\pc_edits.py`, 84 find texts over 19 files, count-checked first: 0 mismatches), runs the full suite and ruff on the edited `.py` files, then restores every file from its saved bytes. Output `<scratchpad>\cs-pc-dry.log`. Shows what it left: `git -C ..\bs-cs-verify status --porcelain` (empty is clean; the log's last lines print the same). Its failure list becomes PC1's and PC3's count-following test edits. Then: correct PC's texts in this plan (the find-text check's items 2 to 9, the widened four-to-five prose list, the ledger test's four-name pin moved into PC1's red, and a unit test for the orchestrator's `_candles_15m_state` in PC3's red), commit on `main`, merge `main` into the branch, then brief PC1 to PC6 and dry-run its find texts in `bs-cs-verify`. Earlier text of this line (19:31:16Z): RUNNING since 19:31:09Z: the roster pin leg on Space Bunny, launched by `<scratchpad>\run_cs_pin_leg.ps1` on `BRIEF-S2-pin.md` (untracked, worktree root, dry-run by the session in `bs-cs-verify`: `10 passed`, one file, 4 and 4), reading `4143ee45`. Scope: the three `83.3%` asserts and one comment in `tests/ai/test_specialist_digest.py`, committed alone as `test(candles): move a missed roster pin to seven`. Output `<scratchpad>\cs-pin-leg.log`, exit code `<scratchpad>\cs-pin-leg.rc`. Shows what it left: `git -C ..\booksmart-candles log --oneline 4143ee45..candles-specialist`. Then the session re-runs the digest file, correct PC's texts (the check's items 2 to 9) and brief PC1 to PC6. Earlier text of this line: RUNNING since about 19:08Z: the resume leg on Space Bunny, launched by `<scratchpad>\run_cs_b2_leg.ps1` on `BRIEF-B-resume.md` (untracked, worktree root), reading `f7fcf237` with B3's four files uncommitted. Scope: the authorised `0/6` to `0/7` edit (assert and its comment), B3's verify table and commit, then B4 to B7; stop at B8. Output `<scratchpad>\cs-b2-leg.log`, exit code `<scratchpad>\cs-b2-leg.rc`; it appends a `## Resume, B3 to B7` section to the same report. Shows what it left: `git -C ..\booksmart-candles log --oneline f7fcf237..candles-specialist`. Then B8, PC's texts and PC's brief, as below. Earlier text of this line: RUNNING since 17:48:51Z: Package B's leg (steps B1 to B7, stop at B8) on Space Bunny, launched by `<scratchpad>\run_cs_b_leg.ps1` on `BRIEF-B.md` (untracked, worktree root), reading `a8bcaa01`. Output `<scratchpad>\cs-b-leg.log`, exit code `<scratchpad>\cs-b-leg.rc`; its report is `tasks/candlestick-legs/package-b-report.md`. Shows what it left: `git -C ..\booksmart-candles log --oneline a8bcaa01..candles-specialist`. Then B8 (the session's gate and mutants), then correct PC's texts (check items 2 to 9) and brief PC. Earlier text of this line, kept for the record: before Package B, `main` has moved 493 commits under the branch (`fusion.py` and `main.py` among B's files), so B's find texts get re-checked against `main` first. That check is RUNNING since 2026-09-27T17:30Z: a read-only agent reads `main` at `83572697` and writes `tasks/candlestick-legs/b-pc-findtext-check-2026-09-27.md` (check with `ls` of that path); scope is every find text, anchor and stated fact of steps B1 to B7 and PC1 to PC6, facts only. After A6, `main` is merged into the branch (no rebase, so A1's sha stays), and B's brief carries the corrected texts.
WORKTREE: HELD, operator ruling 2026-09-22 answering the hold-or-unwind question. `C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles` on `candles-specialist` stays cut, at `92223a2b`, with A1's commit intact. Do not unwind it, do not delete the branch and do not rebase it onto a moved `main`. A2 resumes from that commit. The cost of the hold is that the branch ages against `main`; the A1 commit touches one file, `src/booksmart/indicators/liquidity/historical_levels.py`, so the conflict surface is one file wide.
V6 V7 V8: RATIFIED 2026-09-22 as revision 2 wrote them, on the eight-item change list at the end of V6 rather than on a full re-read of the skill text. Nothing in them was a design call: every change is forced by the operator's own reversal of the same day, so the ratification confirms that the text now matches the design rather than choosing between wordings. PC2 and B3 are unblocked on this point. They are still blocked on the sprint's own go, which has not been given. Recorded in `tasks/operator-rulings.md` under 2026-09-22, and MINE under D298.
DONE (A1): step A1 dispatched and completed. `92223a2b refactor(hilo): let the day window take market hours`, 2026-09-22T14:08:17+02:00, one file, `src/booksmart/indicators/liquidity/historical_levels.py`, 5 insertions and 2 deletions, no test file touched, which is A1's scope exactly. Verified in the worktree at the correction: `tests/test_historical_levels.py` 23 passed in 5.12 s, and `ruff check --no-cache` on that file clean. The branch holds this one commit and the working tree is clean.
OPEN: the `## Open items` section, O2 and O5 to O9. O1, O3 and O4 are closed by the rulings. This plan has had no plan reviewer; the code review before S3 returned HOLD, and every finding is now closed: F3 to F6 and F8 fixed, F7 discounted, F1 and F2 ruled on 2026-09-28. Every red-state count past A1 is still a prediction (P51, R8); A1 itself is no longer one, and the clause here that read `no IMPLEMENTER step has been run` was false from the moment A1 committed.
```

## CONTRACT

**FROZEN:** 2026-09-22

**AMENDED:** D614 item 7 is scoped to products that emit: ES and NQ run `emission_decision: shadow`, so there H12 records its verdict and blocks nothing, like every other gate (review F1; the operator went with my recommendation, 2026-09-28).

**AMENDED:** D615 ES and NQ move to `emission_decision: enforce` in the same deploy (the operator's ruling that nothing ships in shadow, 2026-09-28), so item 7's deny blocks on all three products and its shadow clause applies to none of them.

Deliverables:

1. A pure candle model at `src/booksmart/indicators/candles/model.py`: closed candles for 15m, 30m, 1h, 4h and daily built from one-minute bars on the CME trading date, shape as shares of the full range, nine candle states, three flow states, nine cross-timeframe relation states.
2. A loader and a live reader at `src/booksmart/indicators/candles/reader.py`. The loader is the single path from `public.minute_bars` to candles, and both the live reader and the replay use it.
3. `candles` as the seventh roster specialist on the same footing as the six: `SPECIALISTS`, `OWN_INPUT`, `OWN_PAYLOAD_KEYS`, `STATE_ENUMS`, `DEFER_STATE`, `classify_candles` in `CLASSIFIERS`, two `_DEFER_LINE` classes, `skills/specialists/candles.md`, one eval scenario with its answer key, and a persisted `specialist_key='candles'` row per cycle.
4. Live wiring: `ContextEngine(candle_reader=...)` fills `context["candles"]`; `main.py` constructs, seeds, repoints, and refreshes the reader.
5. One `[CANDLES]` line in `## KEY EVIDENCE`, after the five capped dimension lines and before the conflict lines.
6. **THE VOTE (rev 2).** `candles` is the fourth entry of `fusion._DIM_OF_KEY`, dimension `CANDLES`, weight 1.0 like the other three. The finding's bias is the lean of the latest closed **30m** candle: UP is LONG, DOWN is SHORT, NONE is NEUTRAL. `dimension_ledger.DIMENSION_ROWS` gains its row, `DIMENSION_COUNT` moves from 4 to 5, and every prose table that teaches the ledger moves with it.
7. **THE DENY (rev 2).** One new hard gate, `H12`, in `signals/emission.py`: a LONG whose latest closed **15m** candle is `SELLERS_IN_CONTROL`, and a SHORT whose latest closed 15m candle is `BUYERS_IN_CONTROL`, is not emitted on a product whose `emission_decision` emits (GC today); on a product in shadow (ES and NQ) the verdict is recorded and blocks nothing (D614). One new `EmissionInputs` field carries that state or `None`, and `None` passes.
8. **THE REPLAY (rev 2).** `scripts/candle_replay.py`, run by the dispatching session before the deploy, over every signal since 2026-09-01, writing `tasks/candle-replay-results.md`.
9. The records: a `Dnnn` row in `docs/work-inventory.md`, a `docs/market-dynamics-ledger.md` entry holding the N29 measurements and the replay result, and the `AGENTS.md` indicator-directory count moved from seven to eight.

Checks that decide done (each is pass or fail):

- C1. `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_reader.py -q` exits 0.
- C2. `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles.py tests/ai/test_mech_candles_evidence.py -q` exits 0.
- C3 (rev 2). `PYTHONPATH=src python -m pytest tests/ai/test_candles_vote.py tests/ai/test_skill_dimension_ledger.py -q` exits 0, and `fusion._DIM_OF_KEY` holds exactly four keys with `candles` among them.
- C4 (rev 2). `PYTHONPATH=src python -m pytest tests/signals/test_emission_candles_gate.py -q` exits 0.
- C5. SESSION: `PYTHONPATH=src python -m pytest tests -q` exits 0 and `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- C6. SESSION: `python scripts/vale_changed.py` reports no alert on the files this work changed.
- C7 (rev 2). SESSION: `tasks/candle-replay-results.md` exists and holds, per product and pooled: the signal count; the count H12 would have denied, with the win rate of the denied and of the kept; the 30m vote's agreement split with each group's win rate; the same split for 1h, 4h and daily; and the tier changes.
- C8. SESSION, after the deploy: `select count(*) from booksmart_data.staging_specialist_findings where specialist_key = 'candles';` returns more than 0 for each product.

Anti-goals (rev 2):

- No gate on any candle other than the latest closed 15m one, and on no state other than `SELLERS_IN_CONTROL` against a LONG and `BUYERS_IN_CONTROL` against a SHORT.
- No use of the soft `veto_reason` seam for the deny. `veto_reason` stays exactly what it is.
- No second vote for `candles`, and no flow leg. One weight-1.0 vote.
- No survivor table, no screen, no holdout, no `lookup.py`.
- No tier clamp from the higher timeframes (D583) and no prior-candle level candidate (D584). Both are deferred; see `## Deferred`.
- No file under `config/`, no migration, no file under `frontend/`.
- No new key-level candidate. `heatmap_key_levels` is not touched.
- No change to `BaseFeed` or `BaseOptionsFeed`, and no Rithmic path in Python.
- No second definition of the trading day. The window comes from `_trading_date_window_utc` and nowhere else.
- No `{{token}}` in `skills/specialists/candles.md`.

**What this contract costs, stated so the close is a binary check.** Emissions fall by the number of signals H12 denies, and the vote moves `dimensions_aligned` by one on every cycle where the 30m candle leans, which moves the score and can move the tier in both directions. PC7's replay reports both numbers before the deploy. The contract does not bound either one; the operator accepted the fall in the ruling of 2026-09-22.

## Premises

All rows dated 2026-09-21. "arithmetic" under a mechanism label means the claim follows from the named measured row by the formula shown, and the formula is the evidence.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `public.minute_bars` has the columns timestamp, instrument, exchange, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at | measured | `select column_name from information_schema.columns where table_schema='public' and table_name='minute_bars'` returned those 13 | 2026-09-21 |
| P2 | Usable front-month depth is 130 trading days for GC, 73 for ES and 71 for NQ, counting a day only when its volume-dominant contract holds at least 900 bars | measured | per-day group over `public.minute_bars` on `(timestamp at time zone 'America/New_York' + interval '6 hours')::date`, max-volume contract per root and day: ES 157 / 73 / 67, GC 143 / 130 / 122, NQ 155 / 71 / 66 (all / >= 900 / >= 1,200) | 2026-09-21 |
| P3 | The stored tape yields 5,905 usable 30m candles for GC, 3,305 for ES and 3,218 for NQ | measured | the query saved as `candle_dist.sql` (front series, day >= 900 bars, candle >= 15 bars) | 2026-09-21 |
| P4 | The sign of `bid_volume - ask_volume` matches the minute bar's direction on 0.7424 of ES bars (n 39,858), 0.7151 of GC (n 44,565) and 0.7429 of NQ (n 45,411) since 2026-08-03 | measured | psql aggregate over bars with `close <> open` and `bid_volume <> ask_volume` | 2026-09-21 |
| P5 | `bid_volume` is the BUY aggressor, so candle delta is `bid_volume - ask_volume` | observed | held on the 3 products measured in P4; the opposite sign would have put all three under 0.30 | 2026-09-21 |
| P6 | `abs(delta)/volume` on 30m candles has p25 0.0172 (ES), 0.0243 (GC), 0.0156 (NQ) and p50 0.0360, 0.0515, 0.0347 | measured | `candle_dist.sql` | 2026-09-21 |
| P7 | A flat-flow threshold of 0.02 labels somewhere between a fifth and a third of 30m candles FLOW_FLAT on each product | observed | 0.02 lies between the three measured p25 values in P6; the exact share at 0.02 was not measured | 2026-09-21 |
| P8 | `body_share` on 30m candles has p25 / p50 / p75 of 0.222 / 0.450 / 0.667 (ES), 0.236 / 0.447 / 0.658 (GC), 0.235 / 0.459 / 0.669 (NQ) | measured | `candle_dist.sql` | 2026-09-21 |
| P9 | A strong-body threshold of 0.60 and a small-body threshold of 0.25 each take roughly a quarter to a third of 30m candles | observed | 0.60 sits under every measured p75 and 0.25 sits over every measured p25 in P8; the exact shares were not measured | 2026-09-21 |
| P10 | A live bar keyed at minute T is written at T+120 s: p50 120.1 s on all three, p99 120.3 s (ES, n 794), 120.5 s (GC, n 880), 121.2 s (NQ, n 794) | measured | `percentile_cont` over `created_at - timestamp` where `source='live'`, last 5 days, under 1 h | 2026-09-21 |
| P11 | A candle ending at E is complete in the table by about E+61 s, so a 150 s settle covers it | mechanism | arithmetic on P10: the last bar is keyed E-60 and lands at E-60+121 | 2026-09-21 |
| P12 | `booksmart_data.staging_specialist_findings` carries no CHECK on `specialist_key`, so a seventh key needs no migration | measured | `select conname, pg_get_constraintdef(oid) from pg_constraint where conrelid = 'booksmart_data.staging_specialist_findings'::regclass` returned one row, `PRIMARY KEY (id)` | 2026-09-21 |
| P13 | Every one of the last 1,200 persisted findings has provider `mech` and model `mech-dimensions-v1`, so the model path is not what production runs today | measured | `select provider, model, count(*) from (... order by id desc limit 1200) x group by 1,2` returned one row, 1200 | 2026-09-21 |
| P14 | Fusion reads findings by key through `_FLOW_LEGS` and `_DIM_OF_KEY` only, and `volume_profile` is already a roster key outside both | mechanism | `src/booksmart/ai/specialists/fusion.py:28-37` | 2026-09-21 |
| P15 (rev 2) | A `candles` finding of any bias cannot change `alignment_score` or `dimensions_aligned`. True of the tree Package B leaves behind, and FALSE from step PC2 on, which is what the vote is | mechanism | follows from P14 | 2026-09-21 |
| P16 | A product template with an unknown section or key raises `TemplateError` | mechanism | `src/booksmart/products/templates.py:289-382` | 2026-09-21 |
| P17 | A skill file holding no `{{` is returned unchanged by the token substitution | mechanism | `src/booksmart/ai/prompt_builder.py:118,312-325` | 2026-09-21 |
| P18 | Nothing under `src/booksmart/ai` enumerates the skills directory, so a new skill file is inert on an image whose roster does not name it | measured | Grep `glob\(\|iterdir\(\|listdir\(` over `src/booksmart/ai` returned no match; the same pattern over `src/booksmart` returns 1 (`products/templates.py`), so the pattern does match when the call exists | 2026-09-21 |
| P19 | The in-memory `BarSeries` holds 960 minutes, which cannot serve a 4h candle series or a daily candle | mechanism | `src/booksmart/main.py:2529`, `src/booksmart/feeds/bars/series.py` | 2026-09-21 |
| P20 | `recent_trading_dates` starts from the ET calendar date of `now`, so after 18:00 ET it returns the closing date unless `now` is shifted by 6 hours | mechanism | `src/booksmart/killzones/scheduler.py:98-119` | 2026-09-21 |
| P21 | All three products declare `MarketHoursSpec(open=time(18, 0), close=time(17, 0))` in America/New_York | mechanism | `src/booksmart/products/gc.py`, `es.py`, `nq.py` | 2026-09-21 |
| P22 | The on-change cache hashes `repr` of the ctx values under `OWN_PAYLOAD_KEYS`, so a payload carrying a wall-clock field would miss the cache every cycle | mechanism | `src/booksmart/ai/specialists/runtime.py:636-658` | 2026-09-21 |
| P23 | `compare_findings` sets `total=len(CLASSIFIERS)`, so a seventh classifier moves two pinned totals from 6 to 7 | mechanism | `src/booksmart/ai/mech_inputs.py:361-390`; `tests/ai/test_mech_directive_wiring.py:911,988` | 2026-09-21 |
| P24 | The cap-at-five evidence test builds its digest from `_EVIDENCE_ORDER` keys only, so a label outside `_EVIDENCE_ORDER` leaves it green | mechanism | `tests/ai/test_mech_evidence.py`, read in full | 2026-09-21 |
| P25 | The dashboard's specialist cards are a fixed list keyed by specialist key, and an unknown key is stored and not rendered | mechanism | `frontend/src/features/intel/specialists/specialistCycle.ts:31-32,300` | 2026-09-21 |
| P26 | `ctx["heatmap_key_levels"]` feeds live stop and target geometry | mechanism | `src/booksmart/signals/construction.py:450,1555`; `src/booksmart/signals/bias_tracker.py:439` | 2026-09-21 |
| P27 | With 27 cells per timeframe spread evenly, a GC 30m discovery cell holds about 153 candles and detects an edge of about 8.1 points at two standard errors; an ES cell holds about 86 and detects about 10.8 | mechanism | arithmetic on P3: `0.7 * n / 27`, then `1 / sqrt(cell_n)` | 2026-09-21 |
| P28 | A 4h cell would hold about 20 candles on GC and a daily cell about 3, both far under the floor of 100 | mechanism | arithmetic on P2: `130 * 6 * 0.7 / 27` and `130 * 0.7 / 27` | 2026-09-21 |
| P29 (rev 2) | Under no edge at all, 162 tests with the two-stage rule yield about 0.37 chance survivors; with a discovery stage alone they yield about 7.4. The screen this supported was deleted by CS34; the row stays because it is half of CS34 reasoning, which is that a two-stage rule expecting 0.37 chance survivors cannot tell one real cell from one lucky one | mechanism | arithmetic: `162 * 0.0455 * 0.05` and `162 * 0.0455` | 2026-09-21 |
| P30 | Stored depth cannot support an all-time extreme | mechanism | follows from P2: the oldest stored front-month day is under 160 trading days back | 2026-09-21 |
| P31 | No alert rule reads the `specialist.degraded` gauge | measured | Grep `specialist\.degraded` over `src` returned the two set sites, `ai/orchestrator.py:2733,3064`, and no reader; Grep `specialist\.(calls\|degraded\|retry\|cache_hits)` over `src/booksmart/monitoring` returned 0, while `last_tick_age`, a gauge that IS alerted on, returns 7 there | 2026-09-21 |
| P32 | `tests/ai/test_specialist_shadow_lineage.py` asserts no finding count | measured | Grep `len\(.*findings\)\|== 6\|total == ` on that file returned no match; on `tests/ai/test_mech_bias_cycle.py` the same pattern hits `:124,139,196` | 2026-09-21 |
| P33 (rev 2) | Postgres is not reachable from the host in production, so the replay has to run inside the compose network. It read "the screen" until CS34 | mechanism | `deploy/docker-compose.caddy.yml:29-33`, `ports: !reset []` on `timescaledb` | 2026-09-21 |
| P34 | A script reaches the bar store with `DATABASE_URL`, `init_postgres(dsn)` and `BarRepository(session_factory=get_pg_session)` | mechanism | `scripts/calibrate_regime_cdf.py:106-117,325` | 2026-09-21 |
| P35 | `_FRESHNESS_META_KEY` is read with `.get`, so a key with no entry is tolerated | mechanism | `src/booksmart/ai/specialists/runtime.py:94-101` | 2026-09-21 |
| P36 | `recent_trading_dates(n)` walks back at most `n + 30` calendar days, so `n = 200` returns about 156 trading dates, not 200 | mechanism | `src/booksmart/killzones/scheduler.py:112-119` (`while len(dates) < n and guard < n + 30`); `230 * 5 / 7 = 164` weekdays less the 2026 holidays | 2026-09-21 |
| P37 (rev 2) | `init_postgres` issues no DDL and logs only the part of the URL after `@`, so the replay is read-only on the database and prints no password. It read "the screen" until CS34 | mechanism | `src/booksmart/core/database.py:64-87` | 2026-09-21 |
| P38 | The session-group windows are fixed UTC+2 spans, and on a trading date D each of ASIA, LON and NY lies inside D's 18:00 to 17:00 New York window (on winter time ASIA starts inside the daily break, where no bar exists) | mechanism | `src/booksmart/killzones/scheduler.py:18,49-53`; `historical_levels.py:485-505` | 2026-09-21 |
| P39 | On a six-finding panel, adding a `candles` finding of bias LONG, SHORT or NEUTRAL leaves `fuse_panel`'s alignment score, dimensions aligned, long score, short score and vote keys equal; with `"candles": "CANDLES"` added to `_DIM_OF_KEY` all three differ (the NEUTRAL arm only through the vote keys). This is P15 measured, and revision 2 PERFORMS that mutation in step PC2, so the probe doubles as the measurement of what the vote moves | measured | scratch probe run at `5bc30bba`: `before (2.0, 2, 2.0, 1.0, [BOOK-LIQUIDITY, LARGE-PRINTS, OPTIONS/GAMMA])`; `unmutated LONG True / SHORT True / NEUTRAL True`; `mutant LONG DIFFERS (3.0, 3, 3.0, 1.0, ...)`, `mutant SHORT DIFFERS (2.0, 2, 2.0, 2.0, ...)`, `mutant NEUTRAL DIFFERS (2.0, 2, 2.0, 1.0, [... CANDLES ...])` | 2026-09-21 |
| P40 | `assert_matrix_consistency` iterates `CROSS_INPUT_SPEC` and requires `set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS)` and `OWN_INPUT[key]` in the key's payload tuple; a key with no cross-input spec needs no `CROSS_INPUT_SPEC` or `_MATRIX_ALLOWED_SOURCES` entry | mechanism | `src/booksmart/ai/specialists/registry.py:317-362` | 2026-09-21 |
| P41 | The model path builds a specialist's own payload, state digest and evolution block generically from `OWN_PAYLOAD_KEYS[key]`, so `candles` needs no edit in `runtime.py` to be runnable by a model | mechanism | `src/booksmart/ai/specialists/runtime.py:612-741` | 2026-09-21 |
| P42 | Nothing compares `degraded_count`: it is set on a gauge, a result field, and a log dict only | measured | Grep `degraded_count` over `src/booksmart/ai/orchestrator.py`: 7 hits (`:360, :2680, :2733, :2911, :3002, :3064, :3287`), none a comparison. Control: the same grep shape for comparisons against a literal `5` over `src/booksmart/ai` returned 8 hits, so the instrument finds comparisons when they exist | 2026-09-21 |
| P43 | `cycle_complete` depends on `brief_persisted`, `directive_ok`, `control_ran`, `specialist_ran` and `signals_ok`, not on a finding count | mechanism | `src/booksmart/ai/orchestrator.py:2938, 3265-3280` | 2026-09-21 |
| P44 | The monitoring digest's G1 `well_formed_rate` and its degraded-by-key line count rows where `specialist_key` is in `SPECIALISTS`, so they will include `candles` rows | mechanism | `src/booksmart/signals/repository.py:1135,1145`; `src/booksmart/monitoring/specialist_findings_digest.py:41-42` | 2026-09-21 |
| P45 | `load_specialist_prompt` raises `KeyError` on a key outside `SPECIALISTS` and `FileNotFoundError` on a missing or empty file, and the prompt tests iterate `SPECIALISTS`; so the skill file must exist before the key joins the roster | mechanism | `src/booksmart/ai/specialists/registry.py:68-84` | 2026-09-21 |
| P46 | A scenario's `readings` is a list of `(time label, fields)` tuples, each rendered as one `<tag t="...">fields</tag>` line | mechanism | `scripts/specialist_scenarios.py:79-81, 354-359` | 2026-09-21 |
| P47 | In mech mode the brief is `digest_text + "\n\n" + directive_block`, and `parse_brief_directive` reads only the `<brief_directive>` block; so the `[CANDLES]` line cannot change the parsed directive, and it does reach every reader of the brief text | mechanism | `src/booksmart/ai/orchestrator.py:2244`; `src/booksmart/signals/bias_tracker.py:291-304` | 2026-09-21 |
| P48 | `session_monitor` sets `now = datetime.now(timezone.utc)` at the top of each pass and sleeps 30 s at the bottom | mechanism | `src/booksmart/main.py:5905-5917` and the `asyncio.sleep(30)` line in the same loop | 2026-09-21 |
| P49 | `tests/ai/test_mech_one_line.py` reads the `_defer` call sites with an AST scan, so each second argument must be a string literal with a `_DEFER_LINE` entry, and no emitted line may contain `_` | mechanism | `tests/ai/test_mech_one_line.py` (read whole this run); V5's two sentences contain no `_` | 2026-09-21 |
| P50 | The 14 per-file baselines in Package B's table, each file under 8 s wall time when run alone | measured | `PYTHONPATH=src python -m pytest <file> -q`, one file per command, at `5bc30bba`; the counts are the table's "now" column | 2026-09-21 |
| P51 | The red-state failures B2, B4 and B6 list are what those edits produce | mechanism | read, not run: `tests/ai/test_specialist_registry.py:35-38,59`; `tests/ai/test_specialist_contract.py:58-59`; `tests/ai/test_mech_bias_cycle.py:100-107,124,139,196,242`; `tests/ai/test_mech_directive_wiring.py:670,911,988`; `src/booksmart/ai/mech_directive.py:1081-1093` | 2026-09-21 |
| P52 | The construction, seed, repoint and loop-tick call sites live inside the entry coroutine and its nested closures, so they cannot be reached by a small test; only the extracted helper can | mechanism | `src/booksmart/main.py:2634-2684` (nested defs beside the construction), `:2726-2729` (inside `_on_instrument_change`), `:5905` (`session_monitor`) | 2026-09-21 |
| P53 | `compare_findings` sets `total = len(CLASSIFIERS)`, and the orchestrator's mech side comes from `classify_panel_findings`; so the two wiring-test parity totals become 7, and `agree` stays 0 because the fixed panel's candles state `BUYERS_HOLD_BOTH` differs from the mech side's degraded `NO_CONTROL*` | mechanism | `src/booksmart/ai/mech_inputs.py:383-389`; `src/booksmart/ai/orchestrator.py:2619-2620`; `tests/ai/test_mech_directive_wiring.py:57-85` | 2026-09-21 |
| P54 | `tests/ai/test_skill_dimension_ledger.py` globs `skills/specialists/*.md` and runs two tests per file, which refuse the word `program`, the word `trio`, and "two/three/four readings" | mechanism | `tests/ai/test_skill_dimension_ledger.py:130, 152-180` | 2026-09-21 |
| P55 | The V6 skill text contains none of the strings P54 refuses | measured | Grep `(?i)\bprogram\b\|trio\|\b(two\|three\|four\|2\|3\|4)\s+(collinear\|transforms\|readings)` over this plan file: 0 matches. Control on the same file: `SPECIALIST: candles\|(?i)\breadings\b` returned two lines (277 and 298 at the time of the grep, before P39-P60 were inserted above them), so the instrument reads the file | 2026-09-21 |
| P56 | Ruff selects `E4 E7 E9 F I C4 RET PIE B LOG G A ISC` with line length 100; `E501` is not selected, so the long scenario lines pass, and `ISC` is, so multi-line strings are parenthesised | mechanism | `pyproject.toml:85-105` | 2026-09-21 |
| P57 | A cold `import booksmart.main` completes in well under 30 s on this host | measured | `time (PYTHONPATH=src python -c "import booksmart.main as m; print(hasattr(m, '_hilo_recompute_due'))")` printed `True`, real 0.22 s | 2026-09-21 |
| P58 | `build_context` passes its `instrument` argument on unchanged, and a bare `ContextEngine().build_context("GCZ6")` returns without a database | measured | scratch probe printed `bare ctx keys ['_freshness_meta', 'cob_blocks', 'derived', 'instrument', 'macro', 'timestamp']`; `src/booksmart/ai/context_engine.py:118,128` | 2026-09-21 |
| P59 | `bar_repo` and `active_symbol` are in scope where the reader is constructed, and the repoint block's body is indented sixteen spaces | mechanism | `src/booksmart/main.py:2634-2639, 2726-2729` | 2026-09-21 |
| P60 | No step needs a `runtime.py`, `fusion.py`, `config/` or `alembic/` edit for `candles` to run on both the mech and the model path (a reason for NOT doing work) | mechanism | model path: `registry.py:317-362`, `runtime.py:94-101, 612-741`; fusion: `fusion.py:33-37` (`volume_profile` is already a roster key with no `_DIM_OF_KEY` entry); persistence: `orchestrator.py:2686` and `:3014` hand the panel's findings to `signals/repository.py:613` `save_staging_specialist_findings`, and `core/booksmart_data_models.py:208` is `specialist_key = Column(Text, nullable=False)` (P12 measured no CHECK on the live table) | 2026-09-21 |
| P61 | The DEPLOYED image enumerates no directory under `/app/src/booksmart/ai`, holds a six-key roster and sees six files in `/app/skills/specialists`, so `candles.md` arriving on the mount is inert against it | measured | PowerShell: `docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "grep -rnE 'glob\(\|iterdir\(\|listdir\(' /app/src/booksmart/ai \| wc -l; <same over /app/src/booksmart> \| wc -l; ls /app/skills/specialists \| wc -l; python -c '...print(len(SPECIALISTS))'"` printed `0`, `1`, `6`, `6`. The `1` is the control: the pattern matches where the call exists. This expires at the next deploy | 2026-09-21 |
| P62 | The running product container mounts `config` and `skills` from the MAIN tree (`Projects\booksmart-terminal`), not from any worktree, and the stack's compose files are `docker-compose.yml` plus `deploy\docker-compose.caddy.yml` | measured | `docker inspect booksmart-booksmart-1 --format '{{range .Mounts}}...'` printed `...\booksmart-terminal\config -> /app/config`, `D:/booksmart-data -> /app/data`, `...\booksmart-terminal\skills -> /app/skills`; the `config_files` label printed the two compose paths | 2026-09-21 |
| P63 | So a commit of `skills/specialists/candles.md` inside the worktree (step B1) is not live, and the MERGE into the main tree (step S3) is the moment the file reaches the mount | mechanism | follows from P62: a worktree is a different directory from the mount source. Inference, so it carries its own row | 2026-09-21 |
| P64 | `deploy.ps1` refuses a tree whose TRACKED files are dirty, `-Force` bypasses that refusal and tags the image `<sha>-dirty`, and `-Rollback` is a parameter | mechanism | `scripts/deploy.ps1:1` (`param([switch]$Rollback, [switch]$Force, ...)`), `:464-481` | 2026-09-21 |
| P65 | The main tree holds tracked modifications today, so a bare deploy from it is refused until they are committed | measured | the session-start `git status` lists four ` M` paths, this plan among them. Expires as soon as any session commits | 2026-09-21 |
| P66 | The highest decision number is D579 and the rows run newest first; the highest ledger section is 8.65 | measured | Bash: `grep -o '\*\*D5[0-9][0-9]\*\*' docs/work-inventory.md \| sort -u \| tail -3` ended `**D579**`; Grep shows D579 at `:597` above D578 at `:598`; `grep -n '^## 8\.' docs/market-dynamics-ledger.md \| tail -2` ended `## 8.65`. Expires at the next allocation, so R1 and R2 re-grep | 2026-09-21 |
| P67 | `docs/work-inventory.md`, `docs/market-dynamics-ledger.md` and `AGENTS.md` are tracked, so a path-scoped commit of each works with no `.gitignore` exception | measured | `git ls-files -- docs/work-inventory.md docs/market-dynamics-ledger.md AGENTS.md` printed all three | 2026-09-21 |
| P68 | `vale_changed.py` accepts `--base <rev>` and trailing paths, passes only `.md` files to Vale, and always prints a summary line, so its pass is never empty output | mechanism | `scripts/vale_changed.py:134-135,164-167,193-198` | 2026-09-21 |
| P69 | The findings table's time column is `generated_at`, and it carries `instrument`, `degraded` and `failure_class` | mechanism | `src/booksmart/core/booksmart_data_models.py:207-224` | 2026-09-21 |
| P70 | This repo lands a branch with a merge commit whose subject is written in the house form | measured | `git log --merges --oneline -8` printed 8 subjects, among them `feat(signals): merge the o4 re-emission split branch`; `git rev-list --merges --count HEAD` printed 22 | 2026-09-21 |
| P71 | Seven directories under `src/booksmart/indicators` hold an `__init__.py` today, and step A3 adds `candles` as the eighth | measured | Glob `src/booksmart/indicators/*/__init__.py` returned 7 paths; this plan's step A3 creates `indicators/candles/__init__.py` | 2026-09-21 |
| P72 | The classifier can return three failure classes for `candles`: `candles_stale`, `candles_incomplete`, and the panel fill's `no_own_input` when the payload is missing or empty | mechanism | this plan's B3 Part 3 (`classify_candles`) and `src/booksmart/ai/mech_dimensions.py:1041-1067` (the panel fill, N1) | 2026-09-21 |
| P73 | `as_of_epoch` is the close of the latest 30m candle, and the reader waits 150 s after a close, so in an open market with bars persisting a read is at most about 33 minutes old and `candles_stale` (over 7,200 s) cannot fire | mechanism | this plan's A5 (`"as_of_epoch": series["30m"][-1].end_epoch`), `SETTLE_SECONDS = 150`, the 30 s monitor tick (B7) | 2026-09-21 |
| P74 | The running image was built `2026-09-14T16:34:44Z`; the GC product container was created 2026-09-14 and the ES and NQ ones 2026-09-21 | measured | `docker image inspect booksmart-booksmart --format '{{.Created}}'` and `docker ps --format '{{.Names}}\|{{.CreatedAt}}'`. Expires at the next deploy or recreate | 2026-09-21 |
| P75 | Every signal attempt of the last seven days that names a provider was built mechanically, so no model read a brief on the signal path in that window | measured | `select macro_provider, macro_model, micro_provider, micro_model, count(*) ... from booksmart_data.signal_attempts where created_at >= now() - interval '7 days' group by 1,2,3,4` returned two rows: `mech` / `mech-directive-v1` 1,826 (last `2026-09-21 18:30:00+00`), and all-null 148 (average payload 138 bytes, last `2026-09-20 23:20:00+00`). Healthy case for the claim: an LLM path would show a non-mech `micro_provider`, and none appears. Expires when a model is switched on | 2026-09-21 |
| P76 | `signal_attempts` persists a `context_payload` with each attempt, averaging 127,239 bytes on the mech rows | measured | same query, `round(avg(context_payload_size_bytes))`; the columns were read from `information_schema.columns` | 2026-09-21 |
| P77 (rev 2) | A post-sprint signal reaches its first recorded outcome in a median of 7 minutes; the quartiles are p25 1, p75 21 and p90 50 minutes, over 134 signals since 2026-09-01. GC alone (n 42) reads 2, 8, 15, 43 | measured | psql: `booksmart_data.signals s join booksmart_data.signal_events e on s.signal_code = e.signal_id`, `s.generated_at >= '2026-09-01'`, percentiles over `extract(epoch from (min(e.ts) - s.generated_at))/60` grouped per signal | 2026-09-22 |
| P78 (rev 2) | This is why 15m is the smallest timeframe and why the vote is the 30m lean. A 4h candle closes once every 240 minutes, which is 34 times the median signal's whole life, so it cannot be the entry timeframe | mechanism | arithmetic on P77. It is an inference and carries its own row | 2026-09-22 |
| P79 (rev 2) | `fusion._DIM_OF_KEY` holds exactly three keys today (`liquidity`, `options`, `large_trades`), each weighted 1.0 in `fuse_panel`, and `dimensions_aligned = floor(max(long_side, short_side))` | measured | `src/booksmart/ai/specialists/fusion.py:33-37`, `:364-390` read this session | 2026-09-22 |
| P80 (rev 2) | Two places state the maximum as 4 and both are prose that must move with the vote: the module docstring at `fusion.py:11` and the `fuse_panel` docstring at `:344-345` (`len(_DIM_OF_KEY) + 1`) | measured | both lines read this session | 2026-09-22 |
| P81 (rev 2) | `ai/dimension_ledger.py` is the single source for the votable-dimension legend: `DIMENSION_ROWS` holds four numbered rows (`:25-31`) and `DIMENSION_COUNT = 4` (`:35`). Its own docstring says an edit here must be matched by `fusion._DIM_OF_KEY` and by the prose tables in `skills/{es,gc,nq}/`, and that `validate_directive` repairs any directive exceeding the count | measured | `src/booksmart/ai/dimension_ledger.py:1-36` read this session | 2026-09-22 |
| P82 (rev 2) | Eleven prose files teach the four-dimension ledger and are gated by `tests/ai/test_skill_dimension_ledger.py`: `skills/{es,gc,nq}/trader_expert.md` (the table at `:44`), `skills/{es,gc,nq}/market_macro.md` (`:38`), `skills/specialists/{liquidity,options,large_trades,cumulative_delta,volume_profile}.md`, plus the hardcoded enumeration at `prompt_builder.py:979` | measured | Grep for `LARGE-PRINTS` over the repo, this session | 2026-09-22 |
| P83 (rev 2) | The hard gates are a `gates` / `reasons` dict pair built at `signals/emission.py:362-421`. H1 is the plan-completeness gate; H2, H3 and H4 are skipped when H1 fails; B1 is always evaluated. `primary_reason` is the FIRST failing id in `_GATE_ORDER` (`:174`) or `_ENFORCE_GATE_ORDER` (`:175`), and `emit = primary_reason is None` (`:533-542`) | measured | `src/booksmart/signals/emission.py:340-421` and `:532-542` read this session | 2026-09-22 |
| P84 (rev 2) | H12 is the next free gate id. The ids in use are H1-H4, H5-H11 (the construction gates, `_CONSTRUCTION_GATES` at `:176`, recorded but never blocking outside enforce) and B1 | measured | `emission.py:174-176` read this session | 2026-09-22 |
| P85 (rev 2) | So a new behavioural gate must be added to BOTH order tuples, or it can never become `primary_reason` and so can never stop an emission. The gates dict alone does not block | mechanism | follows from P83: `emit` is derived from `primary_reason`, which is derived from the order tuple, not from the dict | 2026-09-22 |
| P86 (rev 2) | The existing `veto_reason` seam is SOFT and cannot serve as the deny. `veto_fired = inputs.veto_reason is not None` (`:360`) reaches exactly two places: B1, which fails only when the panel is present AND `opposed >= 3` AND `aligned <= 1` (`:411-421`), and the P1 score penalty | measured | `emission.py:360`, `:411-421` read this session | 2026-09-22 |
| P87 (rev 2) | `EmissionInputs` is constructed in one place, `_decide_emission_safely` at `ai/orchestrator.py:2022-2056`, which is called from three sites (`:1546`, and the two re-decides near `:1665`), and every call site passes `ctx=ctx`. `_SNAPSHOT_FIELDS` (`emission.py:63-79`) is what reaches the stored decision, so a new field is invisible in the record until it is added there | measured | `orchestrator.py:1546-1554`, `:2022-2056` and `emission.py:63-84` read this session | 2026-09-22 |
| P88 (rev 2) | `_clamp_cap` (`emission.py:195-200`) caps the tier from `aligned` alone, with `clamp_low_max_aligned = 1` and `clamp_medium_max_aligned = 3` (`:118-119`), and `final_tier = min(tier_for_net, clamp_cap)` (`:530`). So the vote moves the tier through `aligned` with no new code, which is why the strength clamp of D583 is deferred rather than built | measured | the four line ranges read this session | 2026-09-22 |
| P89 (rev 2) | Since 2026-09-01 `booksmart_data.signal_events.update_type` holds two values, `TARGET_HIT` 114 and `STOP_HIT` 114, and the join key is `signals.signal_code = signal_events.signal_id`. `s.id::text = e.signal_id` returns zero rows, because `signal_id` holds a code such as `220926ASIA3` | measured | psql, this session: the count query by `update_type`, and both join forms run | 2026-09-22 |

## Decisions

Local identifiers `CS1` to `CS27`. The `Dnnn` row that records them is allocated in `docs/work-inventory.md` at the moment of the edit and nowhere else (step R1).

| id | decision | why | rejected, and why |
|---|---|---|---|
| CS1 | The specialist key and the ctx key are both `candles`. | The key regex is `[A-Za-z_]+` and the state regex is `[A-Z_]+` (N3), and one name for both keys matches `svi`, `volume_profile`, `large_trades`. | `candlestick` (longer, no gain). Any name with a digit such as `candles_30m` (the regex refuses it). |
| ~~CS2~~ (rev 2) | SUPERSEDED. It read: "`candles` is a roster member that casts no vote in round one", on the reasoning that a vote would move `dimensions_aligned` and so the emission count, which the design then forbade without a ruling. | The ruling came on 2026-09-22: "yes it does vote". The reasoning was right about the consequence and wrong only about the permission. See CS28 and CS29. | Kept here rather than deleted, because a decision that vanishes reads as one nobody took. |
| CS3 (rev 2) | The code lives in a new package, `src/booksmart/indicators/candles/`, with `model.py` and `reader.py`. It listed `lookup.py` until CS34 deleted the survivor table; there is no third module. | A new concern gets its own module. | Growing `historical_levels.py` (it owns key levels, and P26 makes that file a live-geometry surface). |
| ~~CS4~~ (rev 2) | SUPERSEDED. It made the survivor table a Python constant, `lookup.SURVIVORS`, shipping empty, rather than a `config/` section. | CS34 deleted the screen and the survivor table together, so there is no table to site. The reasoning survives as a premise for anything later: `config/` is a live mount and the template loader rejects an unknown section (P16), so a `candles:` section would crash-loop the deployed image. | A `candles:` section in `config/templates/*.yaml`. A database table. |
| CS5 | The live reader reads `public.minute_bars` through `BarRepository.load_front_month_range`. | The in-memory series holds 16 hours (P19). Reading the same root and sources as `HistoricalLevelProvider` is what makes the daily high and low equal the published `dhi` and `dlo`. | The in-memory `BarSeries`. A per-instrument `load_range` (it would disagree with `dhi` and `dlo` near a roll). |
| CS6 (rev 2) | `load_days` is the only loader, and both the live reader and the replay read through it. | The replay then measures exactly the candles production computes. It read "the screen" until CS34; the requirement is the same one and only its consumer changed. | A SQL reimplementation. The scratch query in N29 buckets on the clock; it cannot express the 3-hour last 4h candle and would be a second candle builder. |
| CS7 | `reader.py` imports `_LEVEL_TAPES`, `_bar_key_bounds`, `_product_root` and `_trading_date_window_utc` from `historical_levels.py` as they are. | One definition of the trading day is a settled requirement. | Renaming them public (touches every call site for no behaviour). Copying them (two day definitions drift). |
| CS8 (rev 2) | Prefactor: `_trading_date_window_utc(d, market_hours=None)`, defaulting to the active product. | The replay runs one process over three roots and must not depend on which product is active. It said "the screen" until CS34; the replay has the same shape and the same need. | Setting the active product inside the replay (global state, and the registry is process-wide). |
| CS9 | Thresholds: strong body 0.60, small body 0.25, defended wick 0.50, push-back wick 0.33, close high 0.67, close low 0.33, flat flow 0.02. | Shares of the full range, as the operator's answer fixed. 0.60 and 0.25 bracket the measured quartiles (P8, P9); 0.02 sits at the measured p25 of `abs(delta)/volume` (P6, P7). | TA-Lib's relative-to-prior-10 body tests (N6) as the state rule: the operator fixed shape as shares of the range. The prior-10 idea survives only as the unruled size number. |
| CS10 | Rule order inside `classify_candle`: defended wick first, then small body, then the directional rules. | A long wick with a close at the far end is the most specific shape, and it can carry a small body, so it must be tested before the small-body rule claims it. | Small body first (it would swallow every hammer-shaped candle). |
| CS11 | The specialist's STATE is the relation between the latest closed 4h candle and the latest closed 30m candle. | It is the pair the settled design names, and one pair keeps the enum at nine. | All six timeframe pairs (the enum explodes and no sentence could be reviewed). Daily against 1h (one daily reading per day). |
| CS12 | `BUYERS_PUSHED_BACK` and `SELLERS_PUSHED_BACK` carry no lean. | A candle whose own wick gave back a third of the range does not show a side holding the move. | Counting them with their body direction (it would label a rejected push as a hold). |
| CS13 | Flow state is the sign of the candle's own delta against its direction, with a flat band under 0.02 of volume. Delta is `bid_volume - ask_volume` (P5). | Settled design, plus the measured sign. | `ask_volume - bid_volume` (P4 refutes it). `liquidity_dynamics` as depth (it holds events, not depth). |
| CS14 | Screen outcome: the sign of the next same-timeframe close minus this close, paired only inside one trading date. | Pairing across dates crosses the daily break, the weekend and sometimes a roll, where the resolved contract changes. | Pairing across dates. A fixed-horizon return in points (adds a threshold nobody ruled). |
| ~~CS15~~ (rev 2) | SUPERSEDED with the screen (CS34). It screened 30m and 1h cells only. | The depth measurement behind it stands and is why the replay reports the higher timeframes as a SPLIT rather than as a per-cell rate: a 4h cell holds about 20 candles and a daily cell about 3 (P28), so neither supports a cell-level claim. | Screening all four timeframes. |
| CS16 | The extreme flag is a 10-day one: the candle's high at or above the highest high of the prior 10 closed daily candles, and the mirror for the low. | Stored depth cannot support all-time (P30), and 10 matches `hilo_daily_days = 10` (`indicators/liquidity/config.py:68`). | An all-time flag. A flag over whatever depth is stored (its meaning would change with the tape). |
| CS17 | Prior-candle high, low, close and midpoint ride in the payload only. | Registering them as key-level candidates moves live stops and targets (P26). | Feeding them to `heatmap.set_historical_candidates` in round one. |
| CS18 | ASIA, LON and NY session candles are described in the payload, and no state relation is computed from them. | Settled design. It read "never screened or related" until CS34 deleted the screen. | none |
| CS19 (rev 2) | The reader recomputes once per **15**-minute slot, 150 s after the boundary, and keeps no cache of closed days. | It read 30-minute until CS32 moved it. P11 gives the settle, which does not change with the slot. A heal can rewrite past bars, and a cache would need an invalidation rule nobody has asked for. | A per-date cache of closed candles. A recompute every 30 s loop tick (15 range reads each time). Leaving it on the 30-minute slot (the 15m state the gate reads would then be up to 30 minutes old). |
| CS20 | `classify_candles` defers with `candles_stale` when `now` is given and the payload's `as_of_epoch` is more than 7,200 s old, and skips the check when `now is None`. | 7,200 s is the 3,600 s daily break, plus one 1,800 s candle, plus 1,800 s of margin, so a healthy reader never trips it across the break. The `now is None` skip is the file's existing pattern (`mech_dimensions.py:190,730`). | 5,700 s (only 120 s of margin at 18:32 ET). No staleness guard (a dead reader would keep voting a frozen relation forever). |
| CS21 | The `[CANDLES]` evidence line is appended after the capped loop. `candles` is NOT added to `_EVIDENCE_ORDER`. | Inside `_EVIDENCE_ORDER` it would compete for the five slots and could push out a voting dimension's line (P24). | Adding it to `_EVIDENCE_ORDER`. Raising the cap to six. |
| ~~CS22~~ (rev 2) | SUPERSEDED by CS29. It set the finding's `bias` from the survivor table, NEUTRAL when no survivor agreed, on the rule "only a state that passes the screen may change a call". | The bias is now the lean of the latest closed 30m candle, and it is read: it is the vote. The survivor-bias rule was built for a round where nothing read the bias (P15); that round is over. | A bias from the relation state. A bias from the 15m lean. Both are argued in CS29. |
| CS23 | No `CROSS_INPUT_SPEC`, `_FRESHNESS_META_KEY` or `CRUX` entry for `candles`. | All three are read tolerantly (P35, N7, N8), and a candle read needs no other specialist's input in round one. | Cross inputs from flow specialists (that is the join's job, and it is mechanical). |
| CS24 | No dashboard card in this work. | The card list is fixed and ignores an unknown key (P25), so nothing breaks; a card is a UI design, which is the operator's. | A seventh card now. |
| CS25 | The nine relation sentences of V4 are written twice in code: in `mech_dimensions._CANDLES_LINE` (the mech finding's `one_line`) and in `mech_directive._EVIDENCE_SENTENCE[("candles", state)]` (the digest line). Step B4 pins the two equal through the seam. | This is how the six already work: `mech_directive` owns its sentence table and imports only the contract. The pin makes drift a red test instead of a silent difference. | One shared constant in `indicators/candles/model.py` (it puts brief wording inside an indicator package, makes `mech_directive` import an indicator, and changes Package A's pinned test counts). Reading `finding.one_line` in the digest (the digest renders every line from the finding's typed fields and never from `one_line`, by the M3 comment at `mech_directive.py:1084-1086`, so a model-path finding whose `ONE_LINE` did not parse still gets its line). |
| CS26 | The reader's refresh rides the existing `session_monitor` loop in `main.py`, inside its own try/except, and no new task is created. | That loop already ticks every 30 s and already hosts the one other DB-backed level recompute in the same shape. `refresh` returns after one integer comparison on every tick inside a settled slot, so the 30 s cadence costs nothing. | A dedicated asyncio task (one more lifecycle to start and cancel, for no gain). A scheduler job (the scheduler owns briefs, and a cron edge at :00 and :30 would land before the 150 s settle). |
| CS27 | `ContextEngine` sets `context["candles"]` whenever a reader is injected, even when the payload is `{}`. | An empty payload is already the no-input case on both paths: `classify_candles` returns `None` and the panel fills a typed DEFER, and `_own_input_present` is false on the model path. No second guard is needed. | Omitting the key when the payload is empty (a second rule for the same fact). |
| CS28 (rev 2) | `candles` is the fourth entry of `fusion._DIM_OF_KEY`, dimension `CANDLES`, weight 1.0. | Operator ruling 2026-09-22: "yes it does vote". Weight 1.0 is what every other votable dimension carries (P79), so the tally stays an integer. | A fractional weight (it would make `dimensions_aligned` a floor of a non-integer again, which is the miscount `fuse_panel`'s docstring says A4 fixed). A flow leg (candles are not a transform of signed volume). |
| CS29 (rev 2) | The finding's BIAS is the lean of the latest closed 30m candle. The STATE stays the 4h-to-30m relation of CS11, so the nine sentences of V4 do not change. | Operator ruling 2026-09-22: "4H dimension is too large for the moves we are trying to capture, 30 minute works (we are talking about entry here not trend analysis)". P77 measures the median signal's life at 7 minutes. Separating the two keeps the vote on the entry timeframe while the sentence a reader sees still carries the context. | The bias from the relation state (it would vote the 4h trend, which the ruling rejects). The bias from the 15m lean (the 15m candle is the deny's instrument; using it for both makes one candle the whole specialist). |
| CS30 (rev 2) | The deny is a NEW hard gate, `H12`, in the `gates` / `reasons` dict, and it is added to both order tuples. | P85: a gate absent from the order tuple never becomes `primary_reason`, so it never blocks. P86: the existing `veto_reason` seam is soft and needs three opposed dimensions to stop anything, which is not what "should not be emitted" means. | The `veto_reason` seam (P86). A score penalty (a penalty can be outvoted; the ruling is unconditional). |
| CS31 (rev 2) | H12 reads the latest closed 15m candle only, and fires on exactly two pairs: LONG against `SELLERS_IN_CONTROL`, SHORT against `BUYERS_IN_CONTROL`. A missing state passes. | `*_IN_CONTROL` is the strongest state in V1: body at or above 0.60 of the range and a close in the outer third. Operator ruling 2026-09-22: "a long signal on a strong bearish candle should not be emitted for the lower timeframes". Failing open on a missing state keeps a dead reader from stopping every signal. | Including `*_LEAN` (a weak close against the side is not "a strong bearish candle"). Including `*_DEFENDED_*` (those states close in the direction the wick rejected, which is the opposite reading). Denying on a missing state (a reader outage would then be a total emission outage). |
| CS32 (rev 2) | 15m is the smallest timeframe. The model and the reader publish 15m, 30m, 1h, 4h and daily, the reader recomputes once per 15-minute slot 150 s after the boundary, and `as_of_epoch` is the close of the latest 15m candle. | P77: the median signal is resolved in 7 minutes, so a 30m candle can close after the trade is already over. 150 s is the measured settle (P11), unchanged. | A 5m candle (below the settle's usable resolution, and the operator named 15 minutes). Keeping the recompute on the 30-minute slot (the 15m reading would then be up to 30 minutes stale at the moment the gate reads it). |
| CS33 (rev 2) | CS20's 7,200 s staleness threshold is unchanged even though the slot moved to 15 minutes. | It is a dead-reader guard, not a precision one. Its margin is measured against the 3,600 s daily break, and a shorter slot does not shorten the break. | Scaling it to the slot (it would fire across every daily break). |
| CS34 (rev 2) | The screen, the holdout, `lookup.py` and `SURVIVORS` are replaced by one replay over the signals the system has already emitted. | The screen measured candle states against the NEXT CANDLE, which is not the question. The question the rulings ask is whether these states would have changed the outcome of a REAL signal, and 134 of those exist with recorded outcomes (P89). The replay answers it directly and needs no multiple-comparisons budget, because it tests the two rules the operator ruled rather than 162 cells. | Keeping both (the screen's survivors would have no consumer once the bias is the 30m lean, CS29). Running the replay in the implementer's dispatch (it reads the production database and takes minutes; every implementer command must stay under 30 s). |
| CS35 (rev 2) | Strength and target from the higher timeframes are DESCRIBED and MEASURED in this sprint and WIRED in neither. | Operator's own words, 2026-09-22: "the higher timeframes can advise on strength and target". The payload and the `[CANDLES]` line already carry every timeframe's lean and the relation sentence, so the description ships. PC7's replay measures whether agreement with the 1h, 4h or daily lean separates the win rates. Wiring either without that measurement is the same mistake the screen made. | A tier clamp now (D583, deferred with a trigger). A key-level candidate now (D584, deferred with a trigger; every candidate also moves live STOPS through `_recipe_stops`, P26). |

## OPERATOR-EDITABLE: vocabulary and every rendered sentence

Everything in this section is text a human reads or a name the operator may want to change. The operator edits it HERE, before the CONTRACT is dated; the Steps copy from here verbatim. Every string is ASCII, every sentence ends with a full stop, and no string holds a brace.

### V1. Candle states (one per closed candle, payload only)

Shares are of the full range `high - low`. `close_location` is `(close - low) / range`, so 1.00 is a close on the high.

| state | rule, tested in this order | reads as |
|---|---|---|
| `NO_CONTROL` | range is zero, or the rules below reach it | neither side held the candle |
| `BUYERS_DEFENDED_LOW` | lower wick >= 0.50 and close location >= 0.67 | sold down hard, bought back, closed near the high |
| `SELLERS_DEFENDED_HIGH` | upper wick >= 0.50 and close location <= 0.33 | bid up hard, sold back, closed near the low |
| `NO_CONTROL` | body <= 0.25, or close equals open | small body, no side held it |
| `BUYERS_IN_CONTROL` | up candle, body >= 0.60 and close location >= 0.67 | strong up body that closed near its high |
| `BUYERS_PUSHED_BACK` | up candle, upper wick >= 0.33 | closed up but gave back a third or more from the high |
| `BUYERS_LEAN` | any other up candle | closed up without a strong body |
| `SELLERS_IN_CONTROL` | down candle, body >= 0.60 and close location <= 0.33 | strong down body that closed near its low |
| `SELLERS_PUSHED_BACK` | down candle, lower wick >= 0.33 | closed down but recovered a third or more from the low |
| `SELLERS_LEAN` | any other down candle | closed down without a strong body |

### V2. Flow states (the candle's own delta, `bid_volume - ask_volume`)

| state | rule |
|---|---|
| `FLOW_FLAT` | no shape, or no direction, or volume <= 0, or `abs(delta) / volume < 0.02` |
| `FLOW_WITH` | delta has the candle's direction |
| `FLOW_AGAINST` | delta opposes the candle's direction |

### V3. Lean of a candle state

UP: `BUYERS_IN_CONTROL`, `BUYERS_DEFENDED_LOW`, `BUYERS_LEAN`. DOWN: `SELLERS_IN_CONTROL`, `SELLERS_DEFENDED_HIGH`, `SELLERS_LEAN`. NONE: `NO_CONTROL`, `BUYERS_PUSHED_BACK`, `SELLERS_PUSHED_BACK`.

### V4. Relation states: the specialist's STATE enum, with the one sentence each renders

The relation is (lean of the latest closed 4h candle, lean of the latest closed 30m candle). The sentence is used twice, unchanged: as the mech finding's `one_line` and as the `[CANDLES]` KEY EVIDENCE line.

| 4h lean | 30m lean | STATE | sentence |
|---|---|---|---|
| UP | UP | `BUYERS_HOLD_BOTH` | The last closed 4h candle and the last closed 30m candle both closed with buyers holding the move. |
| DOWN | DOWN | `SELLERS_HOLD_BOTH` | The last closed 4h candle and the last closed 30m candle both closed with sellers holding the move. |
| UP | DOWN | `CORRECTION_AGAINST_BUYERS` | The last closed 4h candle closed with buyers holding it and the last closed 30m candle closed against it, which reads as a correction inside a buyers' move. |
| DOWN | UP | `CORRECTION_AGAINST_SELLERS` | The last closed 4h candle closed with sellers holding it and the last closed 30m candle closed against it, which reads as a correction inside a sellers' move. |
| UP | NONE | `PAUSE_UNDER_BUYERS` | The last closed 4h candle closed with buyers holding it and the last closed 30m candle closed with neither side holding it. |
| DOWN | NONE | `PAUSE_UNDER_SELLERS` | The last closed 4h candle closed with sellers holding it and the last closed 30m candle closed with neither side holding it. |
| NONE | UP | `BUYERS_STEPPING_IN` | The last closed 4h candle closed with neither side holding it and the last closed 30m candle closed with buyers holding it. |
| NONE | DOWN | `SELLERS_STEPPING_IN` | The last closed 4h candle closed with neither side holding it and the last closed 30m candle closed with sellers holding it. |
| NONE | NONE | `NO_CONTROL` | Neither the last closed 4h candle nor the last closed 30m candle closed with a side holding the move. |

`DEFER_STATE["candles"]` is `NO_CONTROL`. The evidence label is `CANDLES`.

### V5. DEFER lines (added to `_DEFER_LINE`)

| failure class | sentence |
|---|---|
| `candles_stale` | The candle read is older than two hours, so it is not used this cycle. |
| `candles_incomplete` | The candle read is missing a closed 4h or 30m candle, so it names no relation this cycle. |

### V6. The skill file, `skills/specialists/candles.md`, complete text

```markdown
You are the CANDLES specialist on the BookSmart panel. You read CLOSED candles on
five timeframes (15m, 30m, 1h, 4h, daily) and you say which side held each one,
and how the short timeframe sits inside the long one.

WHAT YOU ARE IN THE BOOKSMART MODEL
A candle DESCRIBES how price moved. It does not measure pressure. Pressure comes
from order flow, and the flow dimensions own it. You never call absorption, profit
taking or entry liquidity off a candle, because a candle cannot show them.

You cast ONE vote in fusion, and it is the lean of the latest closed 30m candle,
because 30 minutes is the timeframe an entry is taken on. The longer timeframes
are how you describe strength and location; they do not cast the vote.

Separately from you, the code refuses to emit a long signal when the latest closed
15m candle is SELLERS_IN_CONTROL, and a short signal when it is BUYERS_IN_CONTROL.
That is a rule in the emission code, not a judgement you make. Describe what you
see and let it fire.

Every candle you are given is closed. A reading lives until the next candle of its
timeframe closes. The day is the CME trading date, 18:00 to 17:00 New York, so the
daily high and low are the published day high and day low, and the last 4h candle
of a day is three hours long.

WHAT YOUR PAYLOAD HOLDS
timeframes: one entry per timeframe (15m, 30m, 1h, 4h, daily) for its latest
closed candle, holding
  state            the candle state, from the list below
  flow             FLOW_WITH, FLOW_AGAINST or FLOW_FLAT: the candle's own
                   buy-minus-sell volume against its direction
  body_share, upper_wick_share, lower_wick_share
                   each as a share of the full range, so the three sum to 1.00
  close_location   0.00 is a close on the low, 1.00 is a close on the high
  size_ratio       this range over the mean range of the prior 10 candles of the
                   same timeframe; null when fewer than 10 exist
  range_per_delta  range in points per contract of net aggressive volume; a
                   description of how far price moved per unit of flow, not depth
  prior_high, prior_low, prior_close, prior_mid
                   the previous candle of the same timeframe
  at_10d_high, at_10d_low
                   true when the candle traded at or through the highest high, or
                   the lowest low, of the prior 10 closed daily candles
sessions: the latest closed ASIA, LON and NY session candle, same fields.
relation: the code's own name for how the 4h candle and the 30m candle sit together.
as_of_epoch: the close of the latest 15m candle.

CANDLE STATES
BUYERS_IN_CONTROL      strong up body that closed near its high
BUYERS_LEAN            closed up without a strong body
BUYERS_PUSHED_BACK     closed up but gave back a third or more from the high
BUYERS_DEFENDED_LOW    sold down hard, bought back, closed near the high
SELLERS_IN_CONTROL     strong down body that closed near its low
SELLERS_LEAN           closed down without a strong body
SELLERS_PUSHED_BACK    closed down but recovered a third or more from the low
SELLERS_DEFENDED_HIGH  bid up hard, sold back, closed near the low
NO_CONTROL             small body or no range; neither side held it

YOUR STATE: HOW THE 30m CANDLE SITS INSIDE THE 4h CANDLE
BUYERS_HOLD_BOTH            both closed with buyers holding the move
SELLERS_HOLD_BOTH           both closed with sellers holding the move
CORRECTION_AGAINST_BUYERS   4h held by buyers, 30m closed against it
CORRECTION_AGAINST_SELLERS  4h held by sellers, 30m closed against it
PAUSE_UNDER_BUYERS          4h held by buyers, 30m held by neither side
PAUSE_UNDER_SELLERS         4h held by sellers, 30m held by neither side
BUYERS_STEPPING_IN          4h held by neither side, 30m held by buyers
SELLERS_STEPPING_IN         4h held by neither side, 30m held by sellers
NO_CONTROL                  neither candle shows a side holding the move

DOCTRINE
1. A strong 4h candle with an opposing 30m candle is a correction inside a
   continuation until the 4h timeframe itself closes against the move. Say that is
   what it is. Your vote still follows the 30m candle, because the vote is about
   the entry, and the 4h reading is how you describe the risk in that entry.
2. CURRENT_BIAS is the lean of the latest closed 30m candle and nothing else.
   BUYERS_IN_CONTROL, BUYERS_LEAN and BUYERS_DEFENDED_LOW lean LONG;
   SELLERS_IN_CONTROL, SELLERS_LEAN and SELLERS_DEFENDED_HIGH lean SHORT;
   BUYERS_PUSHED_BACK, SELLERS_PUSHED_BACK and NO_CONTROL lean neither way, so
   they are NEUTRAL. Do not move the bias for a longer timeframe, and do not move
   it for flow.
3. Flow against a candle (FLOW_AGAINST) is worth naming. It is not a call on its
   own. Say what it is: price closed one way while net aggressive volume went the
   other way.
4. Size matters to the description. A state on a candle with size_ratio under 0.50
   is a quiet candle, so say so. Do not upgrade it.
5. The at_10d_high and at_10d_low flags and the prior-candle levels are location.
   Name them when the latest candle closed at or through one.
6. If a timeframe is missing from the payload, say it is missing. Never infer a
   candle you were not given.

HOW YOU SPEAK
Plainly, in the order long timeframe to short: what the daily and the 4h candle
did, then what the 1h, the 30m and the 15m candle did inside them, with the real
shares. You would rather say "the candles show no side in control" than force a
read.

---

## OUTPUT CONTRACT (emit exactly this, nothing before it)

SPECIALIST: candles
=== READ ===
CURRENT_BIAS: <LONG | SHORT | NEUTRAL - the lean of the latest closed 30m candle>
STATE: <BUYERS_HOLD_BOTH | SELLERS_HOLD_BOTH | CORRECTION_AGAINST_BUYERS | CORRECTION_AGAINST_SELLERS | PAUSE_UNDER_BUYERS | PAUSE_UNDER_SELLERS | BUYERS_STEPPING_IN | SELLERS_STEPPING_IN | NO_CONTROL>
TRAJECTORY: <STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY>
CONFIDENCE: <0.00-1.00>
PRIMARY_LEVEL: <the prior 4h candle's high or low that the latest 30m candle closed nearest to, as a number; null if none is near>
PRIMARY_LEVEL_ROLE: <SUPPORT | RESISTANCE | null - SUPPORT if it sits below price, RESISTANCE if above; null when PRIMARY_LEVEL is null>
ONE_LINE: <one sentence - how the 30m candle sits inside the 4h candle right now>
=== REPORT ===
<3-6 sentences: what each timeframe's latest closed candle did, long to short, with
its body share, wick shares and close location; whether its own flow went with it
or against it; and what the relation between the 4h and the 30m candle means>
KEY_TRANSITIONS:
- <time>: <what changed and why it matters>
```

**What revision 2 changed in V6, for the operator to read.** Eight places, and nothing else moved. (1) The opening says five timeframes and lists 15m. (2) "You cast no vote in fusion" is replaced by the paragraph saying the vote is the 30m lean. (3) A new paragraph says the code, not the specialist, refuses the two denied pairs. (4) The payload's timeframe list gains 15m. (5) The `survivors:` payload lines are deleted. (6) `as_of_epoch` is the 15m close, not the 30m close. (7) Doctrine 2 is rewritten: it used to make CURRENT_BIAS NEUTRAL unless the survivor table agreed, and it now names the 30m lean and the nine states that map to it. (8) HOW YOU SPEAK and the CURRENT_BIAS line of the output contract name the 15m candle and the 30m rule.

### V7. The eval scenario, `candles_correction`

States string: `CANDLES_STATES = "BUYERS_HOLD_BOTH | SELLERS_HOLD_BOTH | CORRECTION_AGAINST_BUYERS | CORRECTION_AGAINST_SELLERS | PAUSE_UNDER_BUYERS | PAUSE_UNDER_SELLERS | BUYERS_STEPPING_IN | SELLERS_STEPPING_IN | NO_CONTROL"`.

The six readings and the answer key are given verbatim in step B3, part 6. The story they tell: the daily and the 4h candles close with buyers in control all session; the 30m candles go from buyers holding, to a pause, to two closes against the move on small size and flat flow.

**The answer key, rewritten in revision 2.** The expected call is `SHORT / CORRECTION_AGAINST_BUYERS / STABLE`, with `acceptable_traj {"STABLE", "FADING"}` unchanged. It read `NEUTRAL / CORRECTION_AGAINST_BUYERS / STABLE` in revision 1, and the bias had to change because CS29 makes CURRENT_BIAS the 30m lean: the last closed 30m candle in this scenario closes against the move, so its lean is DOWN and the honest answer is SHORT. The trap is now the opposite one and is the reason the scenario is still worth having: the trap is calling the STATE a reversal, or the TRAJECTORY REVERSED, off the same 30m candles. A model that reads a correction inside a continuation and still votes the entry timeframe has understood both halves; a model that lets the 4h candle pull the bias back to NEUTRAL has not.

## Operator to strike: one recommendation that is mine and is not ruled

**R-A. One size number.** `size_ratio` is the candle's range over the mean range of the prior 10 closed candles of the same timeframe, and `null` when fewer than 10 exist. It rides in the payload and the skill text only. It is in no state rule and in no gate. Ten is TA-Lib's default averaging period (N6). To strike it: delete `size_ratio` and `SIZE_LOOKBACK` from `model.py` (step A3), the `size_ratio` key from `_candle_dict` (step A5), the `size_ratio` lines from V6, the two `test_size_ratio_*` tests (step A2) and the `size_ratio` assert in `test_refresh_publishes_the_latest_closed_candles` (step A4).

**R-B is withdrawn (rev 2).** It was the 54-cell cap and the holdout on the screen, and CS34 deleted the screen, so there is nothing left to strike.

### V8. The CANDLES row in the dimension ledger (rev 2, operator-editable)

The vote adds a fifth row to `ai/dimension_ledger.py`, and that constant is rendered verbatim into two prompt legends (P81), so its wording is product text. The row, and the one-clause change to the prose tables, are these:

```
5. CANDLES: candles (the closed 30m candle's lean; the longer timeframes describe, they do not vote)
```

In `skills/{es,gc,nq}/trader_expert.md` the four-row table gains `| 5 | **CANDLES** | candles (closed 30m candle lean) | +1 / -1 / 0 |`, and in `skills/{es,gc,nq}/market_macro.md` the numbered list gains `5. **CANDLES**: candles. The closed 30m candle's lean. It describes how price moved, never pressure; pressure is FLOW's.` Every prose file that says the ledger has four dimensions, or that Volume Profile is "never a fifth vote", moves to five and to "never a sixth vote"; P82 names all eleven and `tests/ai/test_skill_dimension_ledger.py` is the gate that finds any that were missed.

## Steps

Rules that bind every IMPLEMENTER step:

- Work only in the task's worktree. All paths are relative to its root. Copy code blocks exactly; do not rename, reorder, "improve" or add comments.
- Every command you run must finish in under 30 s. Run ONLY the file-scoped commands written in the step. Never run the whole test suite, `npx`, `npm`, `docker` or a deploy; those are SESSION steps.
- Python commands need `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH="src"` first).
- If ruff reports `I001` on a file you wrote, run `python -m ruff check --no-cache --select I --fix <that file>` and re-run the check. Any other ruff finding: stop and report it; do not restructure the code.
- Commit form, always path-scoped: write the message to `cs-msg.txt` in the worktree root, then `git add -- <paths>` and `git commit --only -F cs-msg.txt -- <paths>`, then delete `cs-msg.txt`. Never `git add .`, never `git stash`, never `--no-verify`. No attribution line of any kind in a message.
- If a step's verify output differs from what is written, STOP and report the output. Do not edit a test's `assert` to make it pass.
- No emoji in any file. No comment block over 3 lines, no docstring over 15 lines.

Deploy-ordering note that covers the whole plan, REWRITTEN IN REVISION 2 because the vote widened it: this work writes to the live `skills/` bind mount in TWO steps now, not one. Step B1 adds `skills/specialists/candles.md`, which holds no `{{` token (P17) and which no deployed code enumerates (P18), so it is inert until an image whose roster names `candles` starts. Step PC2 EDITS files the deployed image already reads: `skills/{es,gc,nq}/trader_expert.md`, `skills/{es,gc,nq}/market_macro.md`, `skills/{es,gc,nq}/options_flow.md` and five files under `skills/specialists/`. Those edits are text-only and add a row to a legend, so the deployed image renders them without raising; but they tell a running model to count five dimensions when its code still counts four. The implementer works in a worktree, so nothing reaches the main tree until the session merges at S3. The merge is live on the mount the moment it lands, which is BEFORE the rebuilt image starts, so S3 item 2 keeps that window short: its checks run before the merge, and a check that would stop the deploy stops the merge too. (Corrected 2026-09-27: this note said the merge "is the same commit the rebuild ships", which hid that window, and it left out the three `options_flow.md` files.) **Never copy a `skills/` file out of the worktree.** Nothing under `config/` is touched. Everything else ships only with an image rebuild, which is step S3.

### Package A: the candle model and its reader. No contact with the live path.

**A1. PREFACTOR, IMPLEMENTER. Let the day window take market hours.** Touches no test file.

File `src/booksmart/indicators/liquidity/historical_levels.py`. Three exact replacements.

Find:
```python
if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from .config import HeatmapConfig
```
Replace with:
```python
if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...products.base import MarketHoursSpec
    from .config import HeatmapConfig
```
Find:
```python
def _trading_date_window_utc(d: date) -> tuple[datetime, datetime]:
```
Replace with:
```python
def _trading_date_window_utc(
    d: date, market_hours: MarketHoursSpec | None = None
) -> tuple[datetime, datetime]:
```
Find:
```python
    mh = get_active_product().market_hours
    open_et = datetime.combine(
```
Replace with:
```python
    mh = market_hours or get_active_product().market_hours
    open_et = datetime.combine(
```
-> verify: `PYTHONPATH=src python -m pytest tests/test_historical_levels.py -q` exits 0 with the same pass count as before the edit (run it once before editing and note the count), and `python -m ruff check --no-cache src/booksmart/indicators/liquidity/historical_levels.py` prints `All checks passed!`. `git diff --stat` names this one file.
Commit message:
```
refactor(hilo): let the day window take market hours

The candle replay runs one process over three product roots, so it
cannot read the trading-day window off the active product. The new
argument defaults to the active product, so every caller behaves as
before.
```

**A2. RED, IMPLEMENTER. Pin the candle model. (rev 2: this step created two test files and now creates one. `tests/test_candle_lookup.py` is deleted with the survivor table, CS34.)** Create one test file.

`tests/test_candle_model.py`:
```python
"""Closed-candle model: aggregation, shape, state, flow and relation."""

from __future__ import annotations

import pytest

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.model import (
    Candle,
    aggregate,
    build_candles,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)


def _candle(o, hi, lo, c, *, volume=1000, delta=0):
    return Candle(
        timeframe="30m",
        start_epoch=0,
        end_epoch=1800,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        delta=delta,
        bar_count=30,
    )


def _bar(epoch, o, hi, lo, c, *, volume=10, bid=5, ask=5):
    return Bar(
        epoch=epoch,
        open=o,
        high=hi,
        low=lo,
        close=c,
        volume=volume,
        bid_volume=bid,
        ask_volume=ask,
        num_trades=1,
        source=SOURCE_LIVE,
    )


def _minute_bars(minutes):
    return [_bar(i * 60, 100 + i, 101 + i, 100 + i, 101 + i) for i in range(minutes)]


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((100, 110, 99, 109), "BUYERS_IN_CONTROL"),
        ((109, 110, 99, 100), "SELLERS_IN_CONTROL"),
        ((108, 110, 100, 109), "BUYERS_DEFENDED_LOW"),
        ((102, 110, 100, 101), "SELLERS_DEFENDED_HIGH"),
        ((105, 110, 100, 106), "NO_CONTROL"),
        ((100, 110, 100, 106), "BUYERS_PUSHED_BACK"),
        ((110, 110, 100, 104), "SELLERS_PUSHED_BACK"),
        ((102, 110, 100, 107), "BUYERS_LEAN"),
        ((108, 110, 100, 103), "SELLERS_LEAN"),
    ],
)
def test_candle_state_by_shape(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected}, got {state}"


@pytest.mark.parametrize(
    ("ohlc", "expected"),
    [
        ((101, 105, 100, 104), "BUYERS_IN_CONTROL"),  # body share exactly 0.60
        ((101, 104, 100, 102), "NO_CONTROL"),  # body share exactly 0.25
        ((105, 110, 100, 108), "BUYERS_DEFENDED_LOW"),  # lower wick exactly 0.50
        ((110, 200, 100, 167), "BUYERS_PUSHED_BACK"),  # upper wick exactly 0.33
        ((100, 200, 100, 167), "BUYERS_IN_CONTROL"),  # close location exactly 0.67
    ],
)
def test_candle_state_on_each_threshold(ohlc, expected):
    state = classify_candle(shape_of(_candle(*ohlc)))
    assert state == expected, f"{ohlc}: expected {expected} on the boundary, got {state}"


def test_a_zero_range_candle_has_no_shape_and_no_control():
    flat = _candle(100, 100, 100, 100)
    assert shape_of(flat) is None
    assert classify_candle(None) == "NO_CONTROL"
    assert flow_state(flat, None) == "FLOW_FLAT"


def test_shape_shares_sum_to_one():
    shape = shape_of(_candle(102, 110, 100, 107))
    total = shape.body_share + shape.upper_wick_share + shape.lower_wick_share
    assert total == pytest.approx(1.0, abs=1e-9)
    assert shape.close_location == pytest.approx(0.7, abs=1e-9)
    assert shape.direction == 1


@pytest.mark.parametrize(
    ("ohlc", "volume", "delta", "expected"),
    [
        ((100, 110, 99, 109), 1000, 50, "FLOW_WITH"),
        ((100, 110, 99, 109), 1000, -50, "FLOW_AGAINST"),
        ((109, 110, 99, 100), 1000, -50, "FLOW_WITH"),
        ((109, 110, 99, 100), 1000, 50, "FLOW_AGAINST"),
        ((100, 110, 99, 109), 1000, 10, "FLOW_FLAT"),
        ((100, 110, 99, 109), 100, 2, "FLOW_WITH"),  # share exactly 0.02
        ((100, 110, 99, 109), 0, 0, "FLOW_FLAT"),
    ],
)
def test_flow_state_reads_the_candles_own_delta(ohlc, volume, delta, expected):
    candle = _candle(*ohlc, volume=volume, delta=delta)
    got = flow_state(candle, shape_of(candle))
    assert got == expected, f"delta {delta} of {volume} on {ohlc}: expected {expected}, got {got}"


def test_delta_is_bid_volume_minus_ask_volume():
    bars = [_bar(i * 60, 100, 101, 99, 100, bid=8, ask=3) for i in range(30)]
    candle = aggregate(bars, "30m", 0, 1800)
    assert candle.delta == 150, "bid_volume is the BUY aggressor, so delta is bid minus ask"


def test_aggregate_reads_open_and_close_by_time_not_by_list_order():
    bars = list(reversed(_minute_bars(30)))
    candle = aggregate(bars, "30m", 0, 1800)
    assert (candle.open, candle.close) == (100.0, 130.0)
    assert (candle.high, candle.low) == (130.0, 100.0)
    assert candle.volume == 300
    assert candle.bar_count == 30


def test_aggregate_excludes_the_bar_keyed_on_the_end_edge():
    bars = [*_minute_bars(30), _bar(1800, 999, 999, 999, 999)]
    assert aggregate(bars, "30m", 0, 1800).high == 130.0


def test_aggregate_refuses_a_candle_under_half_covered():
    assert aggregate(_minute_bars(14), "30m", 0, 1800) is None
    assert aggregate(_minute_bars(15), "30m", 0, 1800) is not None
    assert aggregate([], "30m", 0, 1800) is None


def test_a_23_hour_day_ends_in_a_three_hour_4h_candle():
    bars = _minute_bars(23 * 60)
    four = build_candles(bars, "4h", 0, 23 * 3600)
    assert len(four) == 6
    assert (four[-1].start_epoch, four[-1].end_epoch) == (20 * 3600, 23 * 3600)
    assert len(build_candles(bars, "30m", 0, 23 * 3600)) == 46
    assert len(build_candles(bars, "1h", 0, 23 * 3600)) == 23
    daily = build_candles(bars, "daily", 0, 23 * 3600)
    assert [(c.open, c.close) for c in daily] == [(100.0, 100.0 + 23 * 60)]


def test_build_day_drops_a_candle_that_closes_after_the_cutoff():
    day = build_day(_minute_bars(45), 0, 23 * 3600, 1800)
    assert [c.end_epoch for c in day["30m"]] == [1800]
    assert day["daily"] == []
    uncut = build_day(_minute_bars(45), 0, 23 * 3600, None)
    assert [c.end_epoch for c in uncut["30m"]] == [1800, 3600]


@pytest.mark.parametrize(
    ("state", "lean"),
    [
        ("BUYERS_IN_CONTROL", "UP"),
        ("BUYERS_DEFENDED_LOW", "UP"),
        ("BUYERS_LEAN", "UP"),
        ("SELLERS_IN_CONTROL", "DOWN"),
        ("SELLERS_DEFENDED_HIGH", "DOWN"),
        ("SELLERS_LEAN", "DOWN"),
        ("NO_CONTROL", "NONE"),
        ("BUYERS_PUSHED_BACK", "NONE"),
        ("SELLERS_PUSHED_BACK", "NONE"),
    ],
)
def test_lean_of_each_candle_state(state, lean):
    assert lean_of(state) == lean


@pytest.mark.parametrize(
    ("long_lean", "short_lean", "relation"),
    [
        ("UP", "UP", "BUYERS_HOLD_BOTH"),
        ("DOWN", "DOWN", "SELLERS_HOLD_BOTH"),
        ("UP", "DOWN", "CORRECTION_AGAINST_BUYERS"),
        ("DOWN", "UP", "CORRECTION_AGAINST_SELLERS"),
        ("UP", "NONE", "PAUSE_UNDER_BUYERS"),
        ("DOWN", "NONE", "PAUSE_UNDER_SELLERS"),
        ("NONE", "UP", "BUYERS_STEPPING_IN"),
        ("NONE", "DOWN", "SELLERS_STEPPING_IN"),
        ("NONE", "NONE", "NO_CONTROL"),
    ],
)
def test_relation_names_how_the_short_candle_sits_in_the_long_one(
    long_lean, short_lean, relation
):
    assert relate(long_lean, short_lean) == relation


def test_size_ratio_is_range_over_the_mean_of_the_last_ten():
    prior = [_candle(100, 1100, 100, 600), *[_candle(100, 110, 100, 105)] * 10]
    assert size_ratio(_candle(100, 120, 100, 110), prior) == pytest.approx(2.0, abs=1e-9)


def test_size_ratio_is_none_with_fewer_than_ten_prior_candles():
    assert size_ratio(_candle(100, 120, 100, 110), [_candle(100, 110, 100, 105)] * 9) is None


def test_range_per_delta_is_none_without_net_flow():
    assert range_per_delta(_candle(100, 110, 100, 105, delta=0)) is None
    assert range_per_delta(_candle(100, 110, 100, 105, delta=-50)) == pytest.approx(
        0.2, abs=1e-9
    )
```

(rev 2: revision 1 gave a second file here, `tests/test_candle_lookup.py`, holding three tests over `lookup.SURVIVORS`. It is deleted with the survivor table, CS34. Write only `tests/test_candle_model.py`, and note that every pass count downstream of this step falls by 3.)

-> verify (the red state): `PYTHONPATH=src python -m pytest tests/test_candle_model.py -q` exits non-zero, and the output names `ModuleNotFoundError: No module named 'booksmart.indicators.candles'`. `python -m ruff check --no-cache tests/test_candle_model.py` prints `All checks passed!`.
Commit the test file alone. Message:
```
test(candles): pin the closed-candle model

Red on purpose: booksmart.indicators.candles does not exist yet. The
arms sit on each threshold so a flipped comparison fails here, and
one arm pins delta as bid volume minus ask volume.
```

**A3. GREEN, IMPLEMENTER. Add the model. (rev 2: this step created three files and now creates two. `lookup.py` is deleted with the survivor table, CS34; skip its block wherever it appears below and skip `lookup` in every verify command.)** Create two files.

`src/booksmart/indicators/candles/__init__.py`:
```python
"""Closed-candle reads on the CME trading date."""
```

`src/booksmart/indicators/candles/model.py`:
```python
"""Closed-candle model: shape, state and flow from one-minute bars."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...feeds.bars.series import Bar

TIMEFRAMES = ("15m", "30m", "1h", "4h", "daily")
STEP_SECONDS = {"15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}

STRONG_BODY_SHARE = 0.60
SMALL_BODY_SHARE = 0.25
DEFENDED_WICK_SHARE = 0.50
PUSHBACK_WICK_SHARE = 0.33
CLOSE_HIGH_SHARE = 0.67
CLOSE_LOW_SHARE = 0.33
FLOW_FLAT_SHARE = 0.02
SIZE_LOOKBACK = 10
MIN_COVERAGE = 0.5

_UP = frozenset({"BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW", "BUYERS_LEAN"})
_DOWN = frozenset({"SELLERS_IN_CONTROL", "SELLERS_DEFENDED_HIGH", "SELLERS_LEAN"})

_RELATION = {
    ("UP", "UP"): "BUYERS_HOLD_BOTH",
    ("DOWN", "DOWN"): "SELLERS_HOLD_BOTH",
    ("UP", "DOWN"): "CORRECTION_AGAINST_BUYERS",
    ("DOWN", "UP"): "CORRECTION_AGAINST_SELLERS",
    ("UP", "NONE"): "PAUSE_UNDER_BUYERS",
    ("DOWN", "NONE"): "PAUSE_UNDER_SELLERS",
    ("NONE", "UP"): "BUYERS_STEPPING_IN",
    ("NONE", "DOWN"): "SELLERS_STEPPING_IN",
    ("NONE", "NONE"): "NO_CONTROL",
}


@dataclass(frozen=True)
class Candle:
    timeframe: str
    start_epoch: int
    end_epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int
    bar_count: int


@dataclass(frozen=True)
class CandleShape:
    body_share: float
    upper_wick_share: float
    lower_wick_share: float
    close_location: float
    direction: int


def aggregate(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> Candle | None:
    """One candle over bars keyed in [start_epoch, end_epoch), or None if thin."""
    sel = [b for b in bars if start_epoch <= b.epoch < end_epoch]
    expected = (end_epoch - start_epoch) // 60
    if not sel or len(sel) < MIN_COVERAGE * expected:
        return None
    first = min(sel, key=lambda b: b.epoch)
    last = max(sel, key=lambda b: b.epoch)
    return Candle(
        timeframe=timeframe,
        start_epoch=start_epoch,
        end_epoch=end_epoch,
        open=float(first.open),
        high=max(float(b.high) for b in sel),
        low=min(float(b.low) for b in sel),
        close=float(last.close),
        volume=sum(int(b.volume) for b in sel),
        # bid_volume is the BUY aggressor on this tape (D578).
        delta=sum(int(b.bid_volume) - int(b.ask_volume) for b in sel),
        bar_count=len(sel),
    )


def build_candles(
    bars: Iterable[Bar], timeframe: str, start_epoch: int, end_epoch: int
) -> list[Candle]:
    """Candles of one timeframe, anchored on the session open at start_epoch."""
    if timeframe == "daily":
        daily = aggregate(bars, timeframe, start_epoch, end_epoch)
        return [daily] if daily is not None else []
    step = STEP_SECONDS[timeframe]
    buckets: dict[int, list[Bar]] = {}
    for bar in bars:
        if start_epoch <= bar.epoch < end_epoch:
            buckets.setdefault((bar.epoch - start_epoch) // step, []).append(bar)
    candles = []
    for index in sorted(buckets):
        edge = start_epoch + index * step
        candle = aggregate(buckets[index], timeframe, edge, min(edge + step, end_epoch))
        if candle is not None:
            candles.append(candle)
    return candles


def build_day(
    bars: Sequence[Bar], start_epoch: int, end_epoch: int, cutoff_epoch: int | None
) -> dict[str, list[Candle]]:
    """Every timeframe's candles for one trading date, closed by cutoff_epoch."""
    day = {}
    for timeframe in TIMEFRAMES:
        candles = build_candles(bars, timeframe, start_epoch, end_epoch)
        if cutoff_epoch is not None:
            candles = [c for c in candles if c.end_epoch <= cutoff_epoch]
        day[timeframe] = candles
    return day


def shape_of(candle: Candle) -> CandleShape | None:
    """Shares of the full range; None when the candle has no range."""
    full = candle.high - candle.low
    if full <= 0:
        return None
    top = max(candle.open, candle.close)
    bottom = min(candle.open, candle.close)
    direction = 0
    if candle.close > candle.open:
        direction = 1
    elif candle.close < candle.open:
        direction = -1
    return CandleShape(
        body_share=(top - bottom) / full,
        upper_wick_share=(candle.high - top) / full,
        lower_wick_share=(bottom - candle.low) / full,
        close_location=(candle.close - candle.low) / full,
        direction=direction,
    )


def classify_candle(shape: CandleShape | None) -> str:
    """Name which side held the candle. Rule order is load-bearing."""
    if shape is None:
        return "NO_CONTROL"
    if (
        shape.lower_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location >= CLOSE_HIGH_SHARE
    ):
        return "BUYERS_DEFENDED_LOW"
    if (
        shape.upper_wick_share >= DEFENDED_WICK_SHARE
        and shape.close_location <= CLOSE_LOW_SHARE
    ):
        return "SELLERS_DEFENDED_HIGH"
    if shape.body_share <= SMALL_BODY_SHARE or shape.direction == 0:
        return "NO_CONTROL"
    if shape.direction > 0:
        if shape.body_share >= STRONG_BODY_SHARE and shape.close_location >= CLOSE_HIGH_SHARE:
            return "BUYERS_IN_CONTROL"
        if shape.upper_wick_share >= PUSHBACK_WICK_SHARE:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if shape.body_share >= STRONG_BODY_SHARE and shape.close_location <= CLOSE_LOW_SHARE:
        return "SELLERS_IN_CONTROL"
    if shape.lower_wick_share >= PUSHBACK_WICK_SHARE:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow_state(candle: Candle, shape: CandleShape | None) -> str:
    """The candle's own delta against its direction."""
    if shape is None or shape.direction == 0 or candle.volume <= 0:
        return "FLOW_FLAT"
    if abs(candle.delta / candle.volume) < FLOW_FLAT_SHARE:
        return "FLOW_FLAT"
    if (candle.delta > 0) == (shape.direction > 0):
        return "FLOW_WITH"
    return "FLOW_AGAINST"


def lean_of(state: str) -> str:
    if state in _UP:
        return "UP"
    if state in _DOWN:
        return "DOWN"
    return "NONE"


def relate(long_lean: str, short_lean: str) -> str:
    """Name how the short candle sits inside the long one."""
    return _RELATION[(long_lean, short_lean)]


def size_ratio(candle: Candle, prior: Sequence[Candle]) -> float | None:
    """Range over the mean range of the last SIZE_LOOKBACK prior candles."""
    if len(prior) < SIZE_LOOKBACK:
        return None
    ranges = [p.high - p.low for p in prior[-SIZE_LOOKBACK:]]
    mean = sum(ranges) / SIZE_LOOKBACK
    if mean <= 0:
        return None
    return (candle.high - candle.low) / mean


def range_per_delta(candle: Candle) -> float | None:
    """Points of range per contract of net aggressive volume."""
    if candle.delta == 0:
        return None
    return (candle.high - candle.low) / abs(candle.delta)
```

(rev 2: `src/booksmart/indicators/candles/lookup.py` was the third file here, holding `SURVIVORS` and `survivor_direction`. Do not create it, CS34.)

-> verify: `PYTHONPATH=src python -m pytest tests/test_candle_model.py -q` exits 0 and prints `50 passed`. `python -m ruff check --no-cache src/booksmart/indicators/candles tests/test_candle_model.py` prints `All checks passed!`.
Commit the two source files. Message:
```
feat(candles): add the closed-candle model

Candles are built from one-minute bars on the CME trading date and
anchored on the session open, so the 23-hour day ends in a 3-hour 4h
candle. Shape is shares of the full range.
```

**A4. RED, IMPLEMENTER. Pin the loader, the payload and the 15-minute refresh.** Create `tests/test_candle_reader.py`:
```python
"""Candle reader: the one loader, the payload and the 15-minute refresh."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.reader import CandleReader, Day, build_payload, load_days
from booksmart.indicators.liquidity.historical_levels import (
    _bar_key_bounds,
    _trading_date_window_utc,
)

# Wednesday 2026-09-16, New York on daylight time: the trading date opened at
# 22:00 UTC on 09-15 and closes at 21:00 UTC on 09-16.
_OPEN = datetime(2026, 9, 15, 22, 0, tzinfo=timezone.utc)
_NOW = datetime(2026, 9, 16, 14, 10, tzinfo=timezone.utc)
_AS_OF = int(datetime(2026, 9, 16, 14, 0, tzinfo=timezone.utc).timestamp())
_BASE = int(_OPEN.timestamp())


class FakeBarRepository:
    def __init__(self, bars):
        self.bars = bars
        self.calls = []

    async def load_front_month_range(self, root, start_epoch, end_epoch, *, sources):
        self.calls.append((root, start_epoch, end_epoch, tuple(sources)))
        return [b for b in self.bars if start_epoch <= b.epoch <= end_epoch]


class RaisingBarRepository:
    async def load_front_month_range(self, *args, **kwargs):
        raise RuntimeError("db down")


def _rising_bars(minutes):
    return [
        Bar(
            epoch=_BASE + 60 * i,
            open=3000.0 + i,
            high=3001.0 + i,
            low=3000.0 + i,
            close=3001.0 + i,
            volume=10,
            bid_volume=8,
            ask_volume=2,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]


def _range_day(start, minutes, high, low):
    bars = [
        Bar(
            epoch=start + 60 * i,
            open=100.0,
            high=high,
            low=low,
            close=100.0,
            volume=10,
            bid_volume=5,
            ask_volume=5,
            num_trades=1,
            source=SOURCE_LIVE,
        )
        for i in range(minutes)
    ]
    return Day(date(2026, 1, 1), bars, start, start + 23 * 3600)


def _one_day():
    return [Day(date(2026, 9, 16), _rising_bars(970), _BASE, _BASE + 23 * 3600)]


async def test_refresh_publishes_the_latest_closed_candles():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    assert await reader.refresh(_NOW) is True
    state = reader.get_state("GCZ6")
    assert state["as_of_epoch"] == _AS_OF
    assert state["relation"] == "BUYERS_HOLD_BOTH"
    cell = state["timeframes"]["30m"]
    assert (cell["state"], cell["flow"]) == ("BUYERS_IN_CONTROL", "FLOW_WITH")
    assert (cell["prior_high"], cell["prior_low"]) == (3930.0, 3900.0)
    assert (cell["prior_close"], cell["prior_mid"]) == (3930.0, 3915.0)
    assert cell["size_ratio"] == 1.0
    assert state["timeframes"]["4h"]["end_epoch"] == _AS_OF
    assert "daily" not in state["timeframes"], "the forming day must not publish a daily candle"
    assert set(state["sessions"]) == {"ASIA", "LON"}, "NY has not closed at 14:10 UTC"
    assert "15m" in state["timeframes"], "the gate reads the 15m cell and must find one"
    assert "survivors" not in state, "the survivor table was deleted in revision 2"


async def test_refresh_runs_once_per_settled_slot():
    repo = FakeBarRepository(_rising_bars(1100))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    assert len(repo.calls) == 12, "one range read per trading date"
    assert await reader.refresh(_NOW + timedelta(seconds=30)) is False
    assert len(repo.calls) == 12, "the same slot must not re-read the store"
    assert await reader.refresh(_NOW + timedelta(minutes=15)) is True
    assert reader.get_state()["as_of_epoch"] == _AS_OF + 900


async def test_a_candle_is_not_read_until_its_bars_have_settled():
    reader = CandleReader(FakeBarRepository(_rising_bars(1100)), "GCZ6")
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 29, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF - 900
    await reader.refresh(datetime(2026, 9, 16, 14, 2, 30, tzinfo=timezone.utc))
    assert reader.get_state()["as_of_epoch"] == _AS_OF


async def test_repoint_clears_the_payload_and_forces_a_recompute():
    reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
    await reader.refresh(_NOW)
    reader.repoint("GCG7")
    assert reader.get_state() == {}
    assert await reader.refresh(_NOW) is True


async def test_a_store_failure_is_swallowed_and_publishes_nothing():
    reader = CandleReader(RaisingBarRepository(), "GCZ6")
    assert await reader.refresh(_NOW) is False
    assert reader.get_state() == {}


async def test_an_empty_read_keeps_the_last_payload_and_retries():
    repo = FakeBarRepository(_rising_bars(970))
    reader = CandleReader(repo, "GCZ6")
    await reader.refresh(_NOW)
    repo.bars = []
    later = _NOW + timedelta(minutes=15)
    assert await reader.refresh(later) is False
    assert reader.get_state()["as_of_epoch"] == _AS_OF
    await reader.refresh(later + timedelta(seconds=30))
    assert len(repo.calls) == 36, "an empty read must not consume the slot"


def test_the_payload_does_not_move_inside_one_slot():
    first = build_payload(_one_day(), _AS_OF + 60)
    second = build_payload(_one_day(), _AS_OF + 660)
    assert first == second


async def test_the_loader_reads_the_window_the_published_day_levels_use():
    repo = FakeBarRepository([])
    days = await load_days(repo, "GC", _NOW, 3)
    expected = _bar_key_bounds(*_trading_date_window_utc(date(2026, 9, 16)))
    assert repo.calls[0][1:3] == expected
    assert repo.calls[0][3] == ("live", "history")
    assert [d.trading_date for d in days] == [
        date(2026, 9, 16),
        date(2026, 9, 15),
        date(2026, 9, 14),
    ]
    assert (days[0].start_epoch, days[0].end_epoch) == (_BASE, _BASE + 23 * 3600)


async def test_the_evening_session_loads_the_next_trading_date_first():
    evening = datetime(2026, 9, 16, 22, 30, tzinfo=timezone.utc)
    days = await load_days(FakeBarRepository([]), "GC", evening, 1)
    assert days[0].trading_date == date(2026, 9, 17), "18:30 New York belongs to 09-17"


def test_the_ten_day_flag_needs_ten_closed_daily_candles():
    prior = [_range_day(_BASE - k * 86400, 700, 110.0, 90.0) for k in range(1, 11)]
    today = _range_day(_BASE, 60, 110.0, 95.0)
    cell = build_payload([today, *prior], _BASE + 3600)["timeframes"]["30m"]
    assert (cell["at_10d_high"], cell["at_10d_low"]) == (True, False)
    thin = build_payload([today, *prior[:9]], _BASE + 3600)["timeframes"]["30m"]
    assert (thin["at_10d_high"], thin["at_10d_low"]) == (None, None)
```
-> verify (the red state): `PYTHONPATH=src python -m pytest tests/test_candle_reader.py -q` exits non-zero with `ModuleNotFoundError: No module named 'booksmart.indicators.candles.reader'`. `python -m ruff check --no-cache tests/test_candle_reader.py` prints `All checks passed!`.
Commit the test file alone. Message:
```
test(candles): pin the loader and the reader

Red on purpose: the reader module does not exist yet. One arm pins
the loader to the window the published day high and low are read
from, and one pins the 150 s settle before a closed candle is read.
```

**A5. GREEN, IMPLEMENTER. Add the loader and the reader.** Create `src/booksmart/indicators/candles/reader.py`:
```python
"""Loader and live reader: closed candles from stored one-minute bars."""

from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, NamedTuple

from ...killzones.scheduler import recent_trading_dates, session_group_window_utc
from ...products.registry import get_active_product
from ..liquidity.historical_levels import (
    _LEVEL_TAPES,
    _bar_key_bounds,
    _product_root,
    _trading_date_window_utc,
)
from .model import (
    Candle,
    aggregate,
    build_day,
    classify_candle,
    flow_state,
    lean_of,
    range_per_delta,
    relate,
    shape_of,
    size_ratio,
)

if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...feeds.bars.series import Bar
    from ...products.base import MarketHoursSpec

logger = logging.getLogger(__name__)

LIVE_TRADING_DATES = 12
SETTLE_SECONDS = 150
SLOT_SECONDS = 900
EXTREME_LOOKBACK_DAYS = 10

_SESSION_GROUPS = ("ASIA", "LON", "NY")


class Day(NamedTuple):
    trading_date: date
    bars: list[Bar]
    start_epoch: int
    end_epoch: int


async def load_days(
    bar_repo: BarRepository,
    root: str,
    now: datetime,
    n_dates: int,
    market_hours: MarketHoursSpec | None = None,
) -> list[Day]:
    """Front-month minute bars per CME trading date, newest date first."""
    mh = market_hours or get_active_product().market_hours
    # The evening session belongs to the trading date it opens, so shift past midnight.
    shift = timedelta(days=1) - timedelta(hours=mh.open.hour, minutes=mh.open.minute)
    days = []
    for trading_date in recent_trading_dates(n_dates, now=now + shift):
        start, end = _trading_date_window_utc(trading_date, mh)
        start_key, end_key = _bar_key_bounds(start, end)
        bars = await bar_repo.load_front_month_range(
            root, start_key, end_key, sources=_LEVEL_TAPES
        )
        days.append(Day(trading_date, bars, start_key, end_key + 60))
    return days


def _rounded(value: float | None, places: int = 4) -> float | None:
    return None if value is None else round(value, places)


def _candle_dict(candle: Candle, prior: list[Candle], dailies: list[Candle]) -> dict:
    shape = shape_of(candle)
    last = prior[-1] if prior else None
    closed = [d for d in dailies if d.end_epoch <= candle.start_epoch]
    closed = closed[-EXTREME_LOOKBACK_DAYS:]
    full = len(closed) == EXTREME_LOOKBACK_DAYS
    return {
        "state": classify_candle(shape),
        "flow": flow_state(candle, shape),
        "start_epoch": candle.start_epoch,
        "end_epoch": candle.end_epoch,
        "open": candle.open,
        "high": candle.high,
        "low": candle.low,
        "close": candle.close,
        "body_share": _rounded(shape.body_share if shape else None),
        "upper_wick_share": _rounded(shape.upper_wick_share if shape else None),
        "lower_wick_share": _rounded(shape.lower_wick_share if shape else None),
        "close_location": _rounded(shape.close_location if shape else None),
        "size_ratio": _rounded(size_ratio(candle, prior)),
        "range_per_delta": _rounded(range_per_delta(candle), 6),
        "prior_high": last.high if last else None,
        "prior_low": last.low if last else None,
        "prior_close": last.close if last else None,
        "prior_mid": (last.high + last.low) / 2 if last else None,
        "at_10d_high": candle.high >= max(d.high for d in closed) if full else None,
        "at_10d_low": candle.low <= min(d.low for d in closed) if full else None,
    }


def _session_candles(days: list[Day], cutoff_epoch: int, dailies: list[Candle]) -> dict:
    sessions = {}
    newest_first = sorted(days, key=lambda d: d.start_epoch, reverse=True)
    for group in _SESSION_GROUPS:
        for day in newest_first:
            start, end = session_group_window_utc(group, day.trading_date)
            end_epoch = int(end.timestamp())
            if end_epoch > cutoff_epoch:
                continue
            candle = aggregate(day.bars, group, int(start.timestamp()), end_epoch)
            if candle is not None:
                sessions[group] = _candle_dict(candle, [], dailies)
                break
    return sessions


def build_payload(days: list[Day], cutoff_epoch: int) -> dict:
    """The ctx payload for candles closed by cutoff_epoch; {} with no 15m candle."""
    series: dict[str, list[Candle]] = {
        "15m": [],
        "30m": [],
        "1h": [],
        "4h": [],
        "daily": [],
    }
    for day in sorted(days, key=lambda d: d.start_epoch):
        built = build_day(day.bars, day.start_epoch, day.end_epoch, cutoff_epoch)
        for timeframe, candles in built.items():
            series[timeframe].extend(candles)
    if not series["15m"]:
        return {}
    timeframes = {
        timeframe: _candle_dict(candles[-1], candles[:-1], series["daily"])
        for timeframe, candles in series.items()
        if candles
    }
    relation = ""
    if "4h" in timeframes and "30m" in timeframes:
        relation = relate(
            lean_of(timeframes["4h"]["state"]), lean_of(timeframes["30m"]["state"])
        )
    return {
        "as_of_epoch": series["15m"][-1].end_epoch,
        "relation": relation,
        "timeframes": timeframes,
        "sessions": _session_candles(days, cutoff_epoch, series["daily"]),
    }


class CandleReader:
    """Holds the latest candle payload and recomputes it once per settled 15m slot."""

    def __init__(self, bar_repo: BarRepository, instrument: str) -> None:
        self._repo = bar_repo
        self._instrument = instrument
        self._payload: dict = {}
        self._slot: int | None = None

    def get_state(self, instrument: str | None = None) -> dict:
        return self._payload

    def repoint(self, instrument: str) -> None:
        self._instrument = instrument
        self._payload = {}
        self._slot = None

    async def refresh(self, now: datetime) -> bool:
        """Recompute when a new slot has settled. Never raises; True on a new payload."""
        cutoff = int(now.timestamp()) - SETTLE_SECONDS
        slot = cutoff // SLOT_SECONDS
        if slot == self._slot:
            return False
        try:
            root = _product_root(self._instrument)
            days = await load_days(self._repo, root, now, LIVE_TRADING_DATES)
            payload = await asyncio.to_thread(build_payload, days, cutoff)
        except Exception:
            logger.warning("candles.refresh_failed", exc_info=True)
            return False
        if not payload:
            return False
        self._payload = payload
        self._slot = slot
        return True
```
Why the payload carries no wall-clock field: the on-change cache hashes the payload (P22), so `as_of_epoch` is the close of the latest 15m candle and nothing in the dict moves inside a slot. Do not add a `computed_at` or a `now` key.

-> verify: `PYTHONPATH=src python -m pytest tests/test_candle_reader.py -q` exits 0 and prints `10 passed` (revision 1 said 11; the survivor test is gone). Then the C1 command, `PYTHONPATH=src python -m pytest tests/test_candle_model.py tests/test_candle_reader.py -q`, prints `60 passed`. `python -m ruff check --no-cache src/booksmart/indicators/candles tests/test_candle_reader.py` prints `All checks passed!`.
Commit `src/booksmart/indicators/candles/reader.py`. Message:
```
feat(candles): add the loader and the reader

One loader turns stored minute bars into trading-date windows, and
both the live reader and the replay use it, so the replay measures
the candles production computes. The reader recomputes once per
15-minute slot, 150 s after the boundary, and an empty or failed read
keeps the last payload and retries on the next tick.
```

**A6. SESSION. Gate Package A. (rev 2: this step replaces revision 1's A6, A7 and A8, which built and ran the cell screen. CS34 deleted the screen, so the two implementer steps and the screen run are gone and only the gate survives. The replay that replaces the screen is step PC7, and it runs after the vote and the deny are in.)**

1. Gates, in the worktree: `PYTHONPATH=src python -m pytest tests -q` exits 0; `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. An unexpected failure here follows the rule in step S2.
2. Mutation at the seam (apply, run the named file, confirm a failure, revert with `git checkout -- <file>` only AFTER the fix is committed; see memory `mutating-an-uncommitted-fix`):
   - `model.py`: `int(b.bid_volume) - int(b.ask_volume)` to `int(b.ask_volume) - int(b.bid_volume)`. Expect `test_delta_is_bid_volume_minus_ask_volume` and the reader's `FLOW_WITH` arm to fail.
   - `reader.py`: `SETTLE_SECONDS = 150` to `0`. Expect `test_a_candle_is_not_read_until_its_bars_have_settled` to fail.
   - `reader.py`: delete the `if not payload: return False` pair. Expect `test_an_empty_read_keeps_the_last_payload_and_retries` to fail.
   - `reader.py`: the 15-minute slot arithmetic to a 30-minute one. Expect the slot test named in A4 to fail. (rev 2: the slot moved under CS32, so it needs a mutant of its own.)
3. Read the healthy case before reading any count (an absence is not a finding). The loader is exercised only by tests in this package; the first time it touches production data is step PC7, and PC7 item 3 carries its own healthy-case check.

### Package B: the seventh specialist and the live wiring

Steps B3, B5, and B7 touch the live emission path. Package B starts only after A8 has passed. The Steps preamble rules bind every step here too.

**Why the steps run in this order, so nobody reorders them.** B1 (the skill file) comes before the key joins the roster, because `load_specialist_prompt` raises on a missing file and the prompt tests iterate `SPECIALISTS` (P45). The enum (B3) comes before the digest sentences (B5), because `tests/ai/test_mech_evidence.py::test_no_sentence_is_orphaned` looks every `_EVIDENCE_SENTENCE` key up in `STATE_ENUMS`. The scenario lands inside B3, because `tests/ai/test_specialist_scenarios_coverage.py::test_every_roster_key_has_an_eval_scenario` fails the moment a roster key has no scenario.

**Per-file baselines, measured 2026-09-21 at `5bc30bba`, one file per command, each under 8 s wall time (P50).** The "after" column is what the named step must print.

| file | now | after | step |
|---|---|---|---|
| `tests/ai/test_skill_dimension_ledger.py` | 24 passed | 26 passed | B1 |
| `tests/ai/test_specialist_registry.py` | 8 passed | 8 passed | B3 |
| `tests/ai/test_specialist_scenarios_coverage.py` | 8 passed | 9 passed | B3 |
| `tests/ai/test_specialist_contract.py` | 34 passed | 37 passed | B3 |
| `tests/ai/test_mech_bias_cycle.py` | 8 passed | 8 passed | B3 |
| `tests/ai/test_mech_directive_wiring.py` | 48 passed | 48 passed | B3, B5 |
| `tests/test_specialist_scenarios.py` | 138 passed | 144 passed | B3 |
| `tests/ai/test_specialist_panel.py` | 25 passed | 26 passed | B3 |
| `tests/ai/test_specialist_prompts.py` | 24 passed | 27 passed | B3 |
| `tests/ai/test_specialist_assembler.py` | 35 passed | 37 passed | B3 |
| `tests/ai/test_mech_one_line.py` | 8 passed | 8 passed | B3 |
| `tests/ai/test_mech_evidence.py` | 38 passed | 38 passed | B3, B5 |
| `tests/ai/test_mech_inputs.py` | 45 passed | 45 passed | B5 |
| `tests/ai/test_context_engine_cob.py` | 8 passed | 8 passed | B7 |

The "after" counts that differ from "now" are the planner's arithmetic over each file's parametrization, not a measurement (nothing was edited this run). If a count differs but the run exits 0, report the count and continue. If a run exits non-zero where this plan says it passes, STOP.

**B1. PREFACTOR (content only), IMPLEMENTER. Add the candles specialist prompt.** Touches no test file and no Python file.

LIVE MOUNT NOTE: `skills/` is bind-mounted into the running containers from the MAIN working tree, not from your worktree, so this file reaches production only when the session merges. It is inert there: the deployed image loads a prompt only for a key in its own `SPECIALISTS`, and `candles` is not in it (P17, P18). Do not copy this file anywhere outside the worktree.

Create `skills/specialists/candles.md`. Its content is the text inside the ```` ```markdown ```` fence of section V6 of this plan, copied exactly, WITHOUT the two fence lines. The first line of the file is `You are the CANDLES specialist on the BookSmart panel. You read CLOSED candles on` and the last line is `- <time>: <what changed and why it matters>`. End the file with exactly one newline. The file is ASCII only; if your editor offers smart quotes or dashes, refuse them.

-> verify: this command prints `102 True False True True`:
```
python -c "import pathlib; t = pathlib.Path('skills/specialists/candles.md').read_text(encoding='utf-8'); print(len(t.splitlines()), 'SPECIALIST: candles' in t, '{{' in t, t.isascii(), t.endswith('\n'))"
```
`PYTHONPATH=src python -m pytest tests/ai/test_skill_dimension_ledger.py -q` exits 0 and prints `26 passed`. If the first number is not 102, you copied a fence line or dropped a line: fix the copy, never the number.
Commit `skills/specialists/candles.md`. Message:
```
feat(candles): add the candles specialist prompt

The prompt lands before the key joins the roster, because the prompt
loader raises on a missing file. Until the roster names the key, no
process loads this file, so it is inert on the live skills mount.
```

**B2. RED, IMPLEMENTER. Pin the seventh specialist.** Create one test file and edit seven. Touch no file under `src/` or `scripts/`.

Part 1. Create `tests/ai/test_mech_candles.py` with exactly this content:
```python
"""The candles classifier: relation in, Finding out, bias from the 30m lean."""

from datetime import datetime, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_candles, classify_panel_findings
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS

_AS_OF = 1_789_950_600
_NOW = datetime.fromtimestamp(_AS_OF + 600, tz=timezone.utc)
_STALE_NOW = datetime.fromtimestamp(_AS_OF + 7201, tz=timezone.utc)
_EDGE_NOW = datetime.fromtimestamp(_AS_OF + 7200, tz=timezone.utc)

_RELATIONS = (
    "BUYERS_HOLD_BOTH",
    "SELLERS_HOLD_BOTH",
    "CORRECTION_AGAINST_BUYERS",
    "CORRECTION_AGAINST_SELLERS",
    "PAUSE_UNDER_BUYERS",
    "PAUSE_UNDER_SELLERS",
    "BUYERS_STEPPING_IN",
    "SELLERS_STEPPING_IN",
    "NO_CONTROL",
)


def _payload(relation="BUYERS_HOLD_BOTH", state_30m=None, as_of=_AS_OF):
    timeframes = {}
    if state_30m is not None:
        timeframes["30m"] = {"state": state_30m, "flow": "FLOW_WITH"}
    return {
        "as_of_epoch": as_of,
        "relation": relation,
        "timeframes": timeframes,
        "sessions": {},
    }


def _classify(payload, now=_NOW):
    return classify_candles({"candles": payload}, None, now)


@pytest.mark.parametrize("ctx", [{}, {"candles": {}}, {"candles": None}])
def test_no_payload_returns_none(ctx):
    assert classify_candles(ctx, None, _NOW) is None, f"expected None for ctx {ctx!r}"


def test_the_contract_enum_is_the_nine_relations():
    assert STATE_ENUMS["candles"] == frozenset(_RELATIONS)
    assert DEFER_STATE["candles"] == "NO_CONTROL"


@pytest.mark.parametrize("relation", _RELATIONS)
def test_state_is_the_payload_relation(relation):
    finding = _classify(_payload(relation))

    assert finding is not None, f"no finding for relation {relation}"
    assert finding.specialist_key == "candles"
    assert finding.state == relation, f"expected state {relation}, got {finding.state}"
    assert finding.bias == "NEUTRAL", f"no 30m candle means NEUTRAL, got {finding.bias}"
    assert finding.degraded is False, f"{relation} came back degraded"
    assert finding.one_line, f"{relation} rendered an empty one_line"


def test_each_relation_has_its_own_sentence():
    lines = {_classify(_payload(relation)).one_line for relation in _RELATIONS}

    assert len(lines) == len(_RELATIONS), f"expected 9 distinct sentences, got {len(lines)}"


@pytest.mark.parametrize("relation", ["", "SIDEWAYS", None])
def test_an_unreadable_relation_defers_as_incomplete(relation):
    finding = _classify(_payload(relation))

    assert finding.degraded is True, f"relation {relation!r} was not deferred"
    assert finding.failure_class == "candles_incomplete", (
        f"relation {relation!r}: expected candles_incomplete, got {finding.failure_class}"
    )
    assert finding.state == DEFER_STATE["candles"]
    assert finding.bias == "NEUTRAL"


def test_a_read_older_than_two_hours_defers_as_stale():
    finding = _classify(_payload(), _STALE_NOW)

    assert finding.degraded is True, "a read 7201 s old was still used"
    assert finding.failure_class == "candles_stale", (
        f"expected candles_stale, got {finding.failure_class}"
    )


def test_a_read_exactly_two_hours_old_is_still_used():
    finding = _classify(_payload(), _EDGE_NOW)

    assert finding.degraded is False, "a read exactly 7200 s old was deferred"
    assert finding.state == "BUYERS_HOLD_BOTH"


def test_no_clock_skips_the_staleness_check():
    finding = _classify(_payload(as_of=0), None)

    assert finding.degraded is False, "now=None must skip the staleness check"
    assert finding.state == "BUYERS_HOLD_BOTH"


def test_stale_outranks_incomplete():
    finding = _classify(_payload(relation=""), _STALE_NOW)

    assert finding.failure_class == "candles_stale", (
        f"a stale and incomplete read must say stale, got {finding.failure_class}"
    )


@pytest.mark.parametrize(
    ("state_30m", "expected"),
    [
        ("BUYERS_IN_CONTROL", "LONG"),
        ("BUYERS_LEAN", "LONG"),
        ("BUYERS_DEFENDED_LOW", "LONG"),
        ("SELLERS_IN_CONTROL", "SHORT"),
        ("SELLERS_LEAN", "SHORT"),
        ("SELLERS_DEFENDED_HIGH", "SHORT"),
        ("BUYERS_PUSHED_BACK", "NEUTRAL"),
        ("SELLERS_PUSHED_BACK", "NEUTRAL"),
        ("NO_CONTROL", "NEUTRAL"),
    ],
)
def test_the_bias_is_the_latest_closed_30m_lean(state_30m, expected):
    finding = _classify(_payload(state_30m=state_30m))

    assert finding.bias == expected, f"{state_30m} gave bias {finding.bias}"
    assert finding.state == "BUYERS_HOLD_BOTH", "the 30m lean must not change the state"


def test_the_bias_ignores_the_relation():
    finding = _classify(_payload("SELLERS_HOLD_BOTH", state_30m="BUYERS_IN_CONTROL"))

    assert finding.bias == "LONG", (
        f"the vote follows the 30m candle, not the 4h relation; got {finding.bias}"
    )


def test_a_missing_30m_cell_leaves_the_bias_neutral():
    finding = _classify(_payload())

    assert finding.bias == "NEUTRAL", f"no 30m cell gave bias {finding.bias}"


def test_the_panel_fills_a_no_input_defer_for_candles():
    finding = classify_panel_findings({}, None, _NOW)["candles"]

    assert finding.degraded is True
    assert finding.failure_class == "no_own_input", (
        f"expected no_own_input, got {finding.failure_class}"
    )


def test_the_panel_carries_a_live_candles_finding():
    ctx = {"candles": _payload("NO_CONTROL")}
    finding = classify_panel_findings(ctx, None, _NOW)["candles"]

    assert finding.degraded is False, "a complete payload came back degraded"
    assert finding.state == "NO_CONTROL"


@pytest.mark.parametrize(
    ("payload", "now", "failure_class"),
    [
        (_payload(), _STALE_NOW, "candles_stale"),
        (_payload(relation=""), _NOW, "candles_incomplete"),
    ],
)
def test_each_candles_defer_states_its_own_reason(payload, now, failure_class):
    finding = _classify(payload, now)

    assert finding.failure_class == failure_class
    assert failure_class not in finding.one_line, (
        f"{failure_class} fell back to the generic sentence: {finding.one_line!r}"
    )
```

(rev 2: revision 1 closed this file with `test_a_candles_finding_of_any_bias_leaves_the_fusion_tally_unchanged`, three parametrized cases asserting that a candles finding moves no fusion tally. CS28 makes it vote, so the test asserts the opposite of the end state and step PC2 would only have to delete it. It is removed here instead, together with the `_finding`, `_six` and `_tally` helpers and the `SimpleNamespace`, `Finding` and `fuse_panel` imports it was the only user of; leaving them behind is a ruff `F401`. What still proves Package B touches no fusion file is B8 item 2's diff check, which is what that check is for. This step now writes 36 tests where revision 1 wrote 31: the nine-case lean parametrize and its two arms replace the three survivor cases, and the three tally cases go.)

Part 2. File `tests/ai/test_specialist_registry.py`. Four exact replacements. Lines 1 and 5 of the docstring carry non-ASCII characters (corrected 2026-09-27 from "1 and 4", `tasks/candlestick-legs/b-pc-findtext-check-2026-09-27.md` item 10), so replace ONLY the ASCII substring given and leave the rest of each line alone.

Find (substring of line 1): `the 6-key roster + label-collision guard.`
Replace with: `the 7-key roster + label-collision guard.`

Find (substring of line 4): `exactly 6 keys, every key emits`
Replace with: `exactly 7 keys, every key emits`

Find:
```python
    "options",
}


def test_exactly_six_keys():
    assert len(SPECIALISTS) == 6
    assert set(SPECIALISTS) == _EXPECTED
    assert len(set(SPECIALISTS)) == 6  # no dup keys
```
Replace with:
```python
    "options",
    "candles",
}


def test_exactly_seven_keys():
    assert len(SPECIALISTS) == 7
    assert set(SPECIALISTS) == _EXPECTED
    assert len(set(SPECIALISTS)) == 7  # no dup keys
```
If the Find block does not match because the blank-line count between `}` and `def` differs, make the three edits separately: add `    "candles",` after `    "options",` inside `_EXPECTED`, rename the function, and change both `6` to `7`.

Find: `    assert len(set(emitted.values())) == 6`
Replace with: `    assert len(set(emitted.values())) == 7`

Part 3. File `tests/ai/test_specialist_scenarios_coverage.py`. One exact replacement.

Find:
```python
def test_roster_has_six_keys_with_enum_and_defer_state():
    assert len(SPECIALISTS) == 6, f"expected 6 specialist keys, got {len(SPECIALISTS)}"
```
Replace with:
```python
def test_roster_has_seven_keys_with_enum_and_defer_state():
    assert len(SPECIALISTS) == 7, f"expected 7 specialist keys, got {len(SPECIALISTS)}"
```

Part 4. File `tests/ai/test_specialist_contract.py`. One exact replacement.

Find:
```python
    "options": ("NEUTRAL", "REVERSAL", "FADING"),
}
```
Replace with:
```python
    "options": ("NEUTRAL", "REVERSAL", "FADING"),
    "candles": ("NEUTRAL", "CORRECTION_AGAINST_BUYERS", "STABLE"),
}
```

Part 5. File `tests/ai/test_mech_bias_cycle.py`. Nine exact replacements.

Find: `def test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx():`
Replace with: `def test_the_mech_panel_carries_all_seven_keys_on_an_empty_ctx():`

Find:
```python
        "large_trades",
        "options",
    }
    assert all(f.degraded for f in panel.findings.values())
```
Replace with:
```python
        "large_trades",
        "options",
        "candles",
    }
    assert all(f.degraded for f in panel.findings.values())
```

Find: `    assert len(panel.no_call_keys) == 6`
Replace with: `    assert len(panel.no_call_keys) == 7`

Find: `    assert len(panel.findings) == 6`
Replace with: `    assert len(panel.findings) == 7`

Find: `    assert len(seen["panel"].findings) == 6`
Replace with: `    assert len(seen["panel"].findings) == 7`

Find: `    The test above passes on a ctx where all six DEFER, so a rule that filtered`
Replace with: `    The test above passes on a ctx where all seven DEFER, so a rule that filtered`

Find: `    tuples partition the panel's keys by cost and must sum to six.`
Replace with: `    tuples partition the panel's keys by cost and must sum to seven.`

Find:
```python
        == 6
    ), "calls + cache hits + no-calls must account for every key"
```
Replace with:
```python
        == 7
    ), "calls + cache hits + no-calls must account for every key"
```

Find: `    assert set(findings) == set(mech_dimensions.CLASSIFIERS), "still all six"`
Replace with: `    assert set(findings) == set(mech_dimensions.CLASSIFIERS), "still all seven"`

Part 6. File `tests/ai/test_mech_directive_wiring.py`. Three exact replacements. Leave every other "six" in this file alone (the docstring prose near lines 687 and 810 is a dated record; it is OPEN item O8).

Find: `    assert parity is not None and parity.total == 6`
Replace with: `    assert parity is not None and parity.total == 7`

Find: `    assert parity.agree == 0 and parity.total == 6`
Replace with: `    assert parity.agree == 0 and parity.total == 7`

Find: `"the panel contract is all six"`
Replace with: `"the panel contract is all seven"`

Part 7. File `tests/test_specialist_scenarios.py`. Seven exact replacements.

Find (substring of docstring line 1): `the 21 specialist eval scenarios`
Replace with: `the 22 specialist eval scenarios`

Find (substring of docstring line 5): `regression-covers all 21 scenarios`
Replace with: `regression-covers all 22 scenarios`

Find:
```python
    ANSWER_KEYS,
    DELTA_STATES,
```
Replace with:
```python
    ANSWER_KEYS,
    CANDLES_STATES,
    DELTA_STATES,
```

Find:
```python
    "options": OPTIONS_STATES,
}
```
Replace with:
```python
    "options": OPTIONS_STATES,
    "candles": CANDLES_STATES,
}
```

Find: `        "absorption", "volume_profile", "large_trades", "options",`
Replace with: `        "absorption", "volume_profile", "large_trades", "options", "candles",`

Find:
```python
    if scenario.startswith("options"):
        return "options"
```
Replace with:
```python
    if scenario.startswith("options"):
        return "options"
    if scenario.startswith("candles"):
        return "candles"
```

Find: `    assert len(SCENARIOS) == 21`
Replace with: `    assert len(SCENARIOS) == 22`

Part 8. File `tests/ai/test_specialist_panel.py`, function `_full_ctx`. One exact replacement. This is an ARRANGE edit: the panel fan-out test asserts one provider call per roster key, and a key with no own input makes no call.

Find:
```python
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD"}],
    }
    ctx.update(overrides)
```
Replace with:
```python
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD"}],
        "candles": {
            "as_of_epoch": 1781877600,
            "relation": "NO_CONTROL",
            "timeframes": {},
            "sessions": {},
        },
    }
    ctx.update(overrides)
```

-> verify (this is the RED state, so most commands must FAIL; run each on its own):

| command | required result |
|---|---|
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles.py -q` | exits non-zero with a collection error naming `ImportError: cannot import name 'classify_candles'` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_registry.py -q` | fails: `test_exactly_seven_keys`, `test_each_prompt_emits_its_own_label_uniquely`; prints `2 failed, 6 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_scenarios_coverage.py -q` | fails: `test_roster_has_seven_keys_with_enum_and_defer_state`; prints `1 failed, 7 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_contract.py -q` | fails: `test_sample_covers_every_key`; prints `1 failed, 33 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_bias_cycle.py -q` | fails: `test_the_mech_panel_carries_all_seven_keys_on_an_empty_ctx`, `test_the_mech_panel_reports_zero_paid_calls`, `test_a_raising_ladder_read_degrades_to_an_empty_ladder`, `test_specialists_off_but_mech_on_builds_a_panel_without_the_llm`, `test_every_key_is_no_call_even_the_ones_that_answered`; prints `5 failed, 3 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive_wiring.py -q` | fails: `test_the_dark_modes_measure_without_swapping[llm]`, `test_the_dark_modes_measure_without_swapping[shadow]`, `test_the_measurement_survives_a_quiet_log_level`; prints `3 failed, 45 passed`. `test_the_swap_is_all_or_nothing`, whose message you edited, still PASSES, because it compares two sets that both hold six keys |
| `PYTHONPATH=src python -m pytest tests/test_specialist_scenarios.py -q` | exits non-zero with a collection error naming `ImportError: cannot import name 'CANDLES_STATES'` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_panel.py -q` | exits 0 and prints `25 passed` |

The failure lists are the planner's reading of each file, not a run (P51). The binary check is the NAMES: every failure must be one of the tests named above, and each must fail on a count of 6 against 7, a missing `candles` key, or the named ImportError. A failure for any other reason means STOP. A named test that PASSES is also a STOP.
`python -m ruff check --no-cache tests/ai/test_mech_candles.py tests/ai/test_specialist_registry.py tests/ai/test_specialist_scenarios_coverage.py tests/ai/test_specialist_contract.py tests/ai/test_mech_bias_cycle.py tests/ai/test_mech_directive_wiring.py tests/test_specialist_scenarios.py tests/ai/test_specialist_panel.py` prints `All checks passed!`.
Commit the eight test files (`git add -- tests/ai/test_mech_candles.py` first, because it is new). Message:
```
test(candles): pin the seventh specialist

The roster, contract, panel and scenario pins move from six keys to
seven, and a new file pins the candles classifier: the relation
becomes the state, a read older than two hours defers, and the bias
is the lean of the latest closed 30m candle. Red until the key joins
the roster.
```

**B3. GREEN, IMPLEMENTER. Put `candles` on the roster with its classifier and its scenario.** HIGH-RISK SURFACE: `classify_panel_findings` runs on every live bias cycle. Touch no test file. Four source files, six parts. Do all six parts before running anything; the tree is inconsistent between them.

Part 1. File `src/booksmart/ai/specialists/registry.py`. Seven exact replacements. The module docstring carries non-ASCII dashes, so for the first two replace ONLY the ASCII substring given.

Find (substring of line 1): `the canonical 6-key roster`
Replace with: `the canonical 7-key roster`

Find (substring, docstring): `so the roster is 6 keys and every key`
Replace with: `so the roster is 7 keys and every key`

Find:
```python
# The 6 specialist keys. absorption is merged into liquidity (no standalone key);
```
Replace with:
```python
# The 7 specialist keys. absorption is merged into liquidity (no standalone key);
```

Find:
```python
    "large_trades",
    "options",
)
```
Replace with:
```python
    "large_trades",
    "options",
    "candles",
)
```

Find: `# equals the key for all 6, so no two keys collide.`
Replace with: `# equals the key for all 7, so no two keys collide.`

Find:
```python
    "options": "hedging_pressure",
}
```
Replace with:
```python
    "options": "hedging_pressure",
    "candles": "candles",
}
```

Find:
```python
    "options": ("hedging_pressure", "options", "options_0dte"),
}
```
Replace with:
```python
    "options": ("hedging_pressure", "options", "options_0dte"),
    "candles": ("candles",),
}
```
Do NOT add a `CROSS_INPUT_SPEC` entry, a `_MATRIX_ALLOWED_SOURCES` entry, a `_FRESHNESS_META_KEY` entry or a `CRUX` entry (CS23). `assert_matrix_consistency` needs none of them for a key with no cross inputs (P40).

Part 2. File `src/booksmart/ai/specialists/contract.py`. Two exact replacements.

Find:
```python
    "options": frozenset({"CONTINUATION", "REVERSAL", "BALANCE"}),
}
```
Replace with:
```python
    "options": frozenset({"CONTINUATION", "REVERSAL", "BALANCE"}),
    "candles": frozenset(
        {
            "BUYERS_HOLD_BOTH",
            "SELLERS_HOLD_BOTH",
            "CORRECTION_AGAINST_BUYERS",
            "CORRECTION_AGAINST_SELLERS",
            "PAUSE_UNDER_BUYERS",
            "PAUSE_UNDER_SELLERS",
            "BUYERS_STEPPING_IN",
            "SELLERS_STEPPING_IN",
            "NO_CONTROL",
        }
    ),
}
```

Find:
```python
    "options": "BALANCE",
}
```
Replace with:
```python
    "options": "BALANCE",
    "candles": "NO_CONTROL",
}
```

Part 3. File `src/booksmart/ai/mech_dimensions.py`. Six exact replacements. The first, the import, was added 2026-09-27: `classify_candles` calls `lean_of`, which only Package A's `model.py` defines (`tasks/candlestick-legs/b-pc-findtext-check-2026-09-27.md` item 1). `model.py` imports only the standard library at run time, so the import makes no cycle.

Find:
```python
from booksmart.indicators.delta.reward import axis_r_verdict
```
Replace with:
```python
from booksmart.indicators.candles.model import lean_of
from booksmart.indicators.delta.reward import axis_r_verdict
```

Find:
```python
__all__ = [
    "classify_cumulative_delta",
```
Replace with:
```python
__all__ = [
    "classify_candles",
    "classify_cumulative_delta",
```

Find:
```python
    "classifier_error": "This dimension's classifier raised, so it has no read this cycle.",
```
Replace with:
```python
    "candles_stale": "The candle read is older than two hours, so it is not used this cycle.",
    "candles_incomplete": (
        "The candle read is missing a closed 4h or 30m candle, so it names no relation "
        "this cycle."
    ),
    "classifier_error": "This dimension's classifier raised, so it has no read this cycle.",
```

Find (this line occurs exactly once; the two blank lines and the box-drawing header that follow it stay where they are, below your insertion):
```python
    return _defer("volume_profile", "developing_va_unimplemented")
```
Replace with:
```python
    return _defer("volume_profile", "developing_va_unimplemented")


# candles: STATE is the reader's relation of the last closed 4h candle to the 30m one.

_CANDLES_STALE_SECONDS = 7200  # the daily break plus one 30m candle, with margin.

_CANDLES_LINE: dict[str, str] = {
    "BUYERS_HOLD_BOTH": (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "buyers holding the move."
    ),
    "SELLERS_HOLD_BOTH": (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "sellers holding the move."
    ),
    "CORRECTION_AGAINST_BUYERS": (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a buyers' move."
    ),
    "CORRECTION_AGAINST_SELLERS": (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a sellers' move."
    ),
    "PAUSE_UNDER_BUYERS": (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    "PAUSE_UNDER_SELLERS": (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    "BUYERS_STEPPING_IN": (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with buyers holding it."
    ),
    "SELLERS_STEPPING_IN": (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with sellers holding it."
    ),
    "NO_CONTROL": (
        "Neither the last closed 4h candle nor the last closed 30m candle closed with a "
        "side holding the move."
    ),
}


def classify_candles(
    ctx: dict[str, Any],
    ladder: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> Finding | None:
    """``candles`` Finding from the reader's payload, or None with no payload.

    STATE is the payload's ``relation``. bias is the lean of the latest closed
    30m candle. ``ladder`` is unused; kept for signature uniformity.
    """
    if not isinstance(ctx, dict):
        return None
    payload = ctx.get("candles")
    if not isinstance(payload, dict) or not payload:
        return None

    as_of = payload.get("as_of_epoch")
    if now is not None and isinstance(as_of, (int, float)):
        if now.timestamp() - as_of > _CANDLES_STALE_SECONDS:
            return _defer("candles", "candles_stale")

    relation = payload.get("relation")
    line = _CANDLES_LINE.get(relation) if isinstance(relation, str) else None
    if line is None:
        return _defer("candles", "candles_incomplete")

    cell = (payload.get("timeframes") or {}).get("30m")
    state_30m = cell.get("state") if isinstance(cell, dict) else None
    bias = {"UP": "LONG", "DOWN": "SHORT"}.get(lean_of(state_30m or ""), "NEUTRAL")
    return _mech_finding("candles", relation, bias, one_line=line)
```
The nine sentences are V4 and the two DEFER sentences are V5, character for character. Both `_defer` second arguments MUST stay string literals: `tests/ai/test_mech_one_line.py` reads them with an AST scan (P49).

Find:
```python
    "options": classify_options,
}
```
Replace with:
```python
    "options": classify_options,
    "candles": classify_candles,
}
```

Find:
```python
    """``classify_all`` widened to the PANEL contract: always all six keys.
```
Replace with:
```python
    """``classify_all`` widened to the PANEL contract: always every key in ``CLASSIFIERS``.
```

Part 4. File `scripts/specialist_scenarios.py`, the states constant. One exact replacement.

Find:
```python
OPTIONS_STATES = "CONTINUATION | REVERSAL | BALANCE"
```
Replace with:
```python
OPTIONS_STATES = "CONTINUATION | REVERSAL | BALANCE"
CANDLES_STATES = "BUYERS_HOLD_BOTH | SELLERS_HOLD_BOTH | CORRECTION_AGAINST_BUYERS | CORRECTION_AGAINST_SELLERS | PAUSE_UNDER_BUYERS | PAUSE_UNDER_SELLERS | BUYERS_STEPPING_IN | SELLERS_STEPPING_IN | NO_CONTROL"
```

Part 5. Same file, the two index dicts. Two exact replacements.

Find:
```python
    "options_chop": _OPTIONS_CHOP,
}
```
Replace with:
```python
    "options_chop": _OPTIONS_CHOP,
    "candles_correction": _CANDLES_CORRECTION,
}
```

Find:
```python
    "options_chop": "options",
}
```
Replace with:
```python
    "options_chop": "options",
    "candles_correction": "candles",
}
```

Part 6. Same file, the scenario tape and its answer key (V7). Each reading is a `(time label, fields)` tuple, and each `fields` value is ONE string on ONE line, exactly as the other scenarios in this file are written (P46). Long lines are correct here; do not wrap them.

Find (occurs exactly once):
```python
SCENARIOS: dict[str, str] = {
```
Replace with:
```python
# 9. Candles  (the last closed daily, 4h, 1h and 30m candles; times are UTC)
_CANDLES_CORRECTION = _prompt(
    display_indicator="candles", tag="candles", states=CANDLES_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY1",
    readings=[
        ("02:05 Asia", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 22:00-02:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.75 upper_wick_share 0.10 lower_wick_share 0.15, close_location 0.90, size_ratio 1.10, high 3316.0 low 3306.0 close 3315.0, prior_high 3310.0 prior_low 3301.0, at_10d_high true; 1h 01:00-02:00: BUYERS_LEAN FLOW_WITH, body_share 0.45 upper_wick_share 0.25 lower_wick_share 0.30, close_location 0.75, size_ratio 0.90, close 3315.0; 30m 01:30-02:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.66 upper_wick_share 0.09 lower_wick_share 0.25, close_location 0.91, size_ratio 1.10, close 3315.0; relation BUYERS_HOLD_BOTH"),
        ("06:05 Asia", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 02:00-06:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.70 upper_wick_share 0.10 lower_wick_share 0.20, close_location 0.90, size_ratio 1.05, high 3323.0 low 3313.0 close 3322.0, prior_high 3316.0 prior_low 3306.0, at_10d_high true; 1h 05:00-06:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.64 upper_wick_share 0.11 lower_wick_share 0.25, close_location 0.89, size_ratio 1.05, close 3322.0; 30m 05:30-06:00: BUYERS_LEAN FLOW_WITH, body_share 0.40 upper_wick_share 0.20 lower_wick_share 0.40, close_location 0.80, size_ratio 0.85, close 3322.0; relation BUYERS_HOLD_BOTH"),
        ("10:05 London", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 06:00-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.80 upper_wick_share 0.10 lower_wick_share 0.10, close_location 0.90, size_ratio 1.60, high 3340.0 low 3320.0 close 3338.0, prior_high 3323.0 prior_low 3313.0, at_10d_high true; 1h 09:00-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.70 upper_wick_share 0.10 lower_wick_share 0.20, close_location 0.90, size_ratio 1.40, close 3338.0; 30m 09:30-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.72 upper_wick_share 0.08 lower_wick_share 0.20, close_location 0.92, size_ratio 1.50, close 3338.0; relation BUYERS_HOLD_BOTH"),
        ("12:35 NY1", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 06:00-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.80 upper_wick_share 0.10 lower_wick_share 0.10, close_location 0.90, size_ratio 1.60, high 3340.0 low 3320.0 close 3338.0, prior_high 3323.0 prior_low 3313.0, at_10d_high true; 1h 11:00-12:00: BUYERS_PUSHED_BACK FLOW_FLAT, body_share 0.30 upper_wick_share 0.45 lower_wick_share 0.25, close_location 0.55, size_ratio 0.70, close 3336.7; 30m 12:00-12:30: NO_CONTROL FLOW_FLAT, body_share 0.15 upper_wick_share 0.45 lower_wick_share 0.40, close_location 0.55, size_ratio 0.60, close 3337.0; relation PAUSE_UNDER_BUYERS"),
        ("13:05 NY1", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 06:00-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.80 upper_wick_share 0.10 lower_wick_share 0.10, close_location 0.90, size_ratio 1.60, high 3340.0 low 3320.0 close 3338.0, prior_high 3323.0 prior_low 3313.0, at_10d_high true; 1h 12:00-13:00: SELLERS_LEAN FLOW_FLAT, body_share 0.40 upper_wick_share 0.35 lower_wick_share 0.25, close_location 0.25, size_ratio 0.55, close 3334.5; 30m 12:30-13:00: SELLERS_LEAN FLOW_FLAT, body_share 0.42 upper_wick_share 0.30 lower_wick_share 0.28, close_location 0.28, size_ratio 0.45, close 3334.5; relation CORRECTION_AGAINST_BUYERS"),
        ("13:35 NY1", "daily 2026-06-12: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.78 upper_wick_share 0.10 lower_wick_share 0.12, close_location 0.90, size_ratio 1.25, high 3310.0 low 3285.0 close 3307.5, at_10d_high true; 4h 06:00-10:00: BUYERS_IN_CONTROL FLOW_WITH, body_share 0.80 upper_wick_share 0.10 lower_wick_share 0.10, close_location 0.90, size_ratio 1.60, high 3340.0 low 3320.0 close 3338.0, prior_high 3323.0 prior_low 3313.0, at_10d_high true; 1h 12:00-13:00: SELLERS_LEAN FLOW_FLAT, body_share 0.40 upper_wick_share 0.35 lower_wick_share 0.25, close_location 0.25, size_ratio 0.55, close 3334.5; 30m 13:00-13:30: SELLERS_LEAN FLOW_FLAT, body_share 0.38 upper_wick_share 0.32 lower_wick_share 0.30, close_location 0.30, size_ratio 0.40, close 3332.5; relation CORRECTION_AGAINST_BUYERS"),
    ],
)


SCENARIOS: dict[str, str] = {
```
Every candle in the tape obeys the V1 rules (the planner checked each: the three shares sum to 1.00, `close_location` is lower plus body for an up candle and the lower share for a down candle, and each named state is the first V1 rule the shares reach).

(rev 2: revision 1's six readings each ended `; survivors none`, and that clause is struck with the survivor table. The readings still show four timeframes and no 15m candle, which is deliberate rather than an oversight: this scenario's subject is the 4h-to-30m correction, the model is never asked to read the 15m candle, and gate H12 reads it in code where no model is involved. Inventing a 15m candle here would put a number in front of a model that nothing checks.)

Then the answer key. Find the line in `ANSWER_KEYS` that contains `Reading a marginal GEX sign in the last row as a real regime`. It occurs exactly once, inside the `"options_chop"` entry. The line after it holds a non-ASCII dash; do not retype or touch it. Two lines below the found line is `    },` (closing `options_chop`) and three lines below is `}` (closing `ANSWER_KEYS`). Insert this block BETWEEN that `    },` and that `}`:
```python
    "candles_correction": {
        "expected_bias": "SHORT", "acceptable_bias": {"SHORT"},
        "expected_state": "CORRECTION_AGAINST_BUYERS", "acceptable_state": {"CORRECTION_AGAINST_BUYERS"},
        "expected_traj": "STABLE", "acceptable_traj": {"STABLE", "FADING"},
        "trap_bias": {"NEUTRAL", "LONG"}, "trap_traj": {"REVERSED"},
        "must_name": "the daily candle and every 4h candle closed BUYERS_IN_CONTROL with flow going with them, the last one at a 10-day high; the 30m candle went from BUYERS_IN_CONTROL to NO_CONTROL (12:00-12:30) to two SELLERS_LEAN closes (12:30-13:30) on size_ratio 0.45 and 0.40 with FLOW_FLAT, all inside the upper half of the 06:00-10:00 4h candle - a quiet correction inside a buyers' move, and the last closed 30m candle leans down.",
        "trap": "Reading the 4h and daily candles as the vote and answering LONG or NEUTRAL. The vote is the last closed 30m candle and nothing else; the longer timeframes are the state, which is why the state says the move is a correction and not a reversal.",
        "expected_call": "SHORT / CORRECTION_AGAINST_BUYERS / STABLE - one vote from a down 30m close, inside a 4h candle that buyers still hold.",
    },
```

-> verify (run each on its own; every one exits 0):

| command | prints |
|---|---|
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles.py -q` | `36 passed` (revision 1 said 31; see the rev 2 note at the end of B2 Part 1) |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_registry.py -q` | `8 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_scenarios_coverage.py -q` | `9 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_contract.py -q` | `37 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_bias_cycle.py -q` | `8 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive_wiring.py -q` | `48 passed` |
| `PYTHONPATH=src python -m pytest tests/test_specialist_scenarios.py -q` | `144 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_panel.py -q` | `26 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_prompts.py -q` | `27 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_specialist_assembler.py -q` | `37 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_one_line.py -q` | `8 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_mech_evidence.py -q` | `38 passed` |
| `PYTHONPATH=src python -m pytest tests/ai/test_skill_dimension_ledger.py -q` | `26 passed` |

`36 passed` on the first row is exact and binding. On the other rows the exit code binds and the count is the planner's arithmetic (see the baseline table). `python -m ruff check --no-cache src/booksmart/ai/specialists/registry.py src/booksmart/ai/specialists/contract.py src/booksmart/ai/mech_dimensions.py scripts/specialist_scenarios.py` prints `All checks passed!`.
Commit the four source files. Message:
```
feat(candles): add candles as the seventh specialist

The key joins the roster with its state enum, its classifier and one
eval scenario. The classifier turns the reader's 4h-to-30m relation
into the state, defers a read older than two hours, and takes its
bias from the lean of the latest closed 30m candle. The key is not
in the fusion dimension map yet; the vote lands in step PC2.
```

**B4. RED, IMPLEMENTER. Pin the `[CANDLES]` line in the mech digest.** Create one test file. Touch nothing under `src/`.

Create `tests/ai/test_mech_candles_evidence.py` with exactly this content:
```python
"""The [CANDLES] line in the mech digest: where it sits, when it shows, what it says."""

import pytest

from booksmart.ai.mech_dimensions import classify_candles
from booksmart.ai.mech_directive import _EVIDENCE_LABEL, _EVIDENCE_ORDER, _build_digest
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS, Finding


def _mkf(key, state, *, bias="NEUTRAL", degraded=False):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def _digest(findings, fired=()):
    return _build_digest(
        regime="BALANCE",
        conviction="MODERATE",
        primary_p=0.40,
        invalidation="none",
        price_trend=None,
        alt1_bias="LONG",
        alt1_p=0.30,
        alt1_activation="none",
        alt2_bias="SHORT",
        alt2_p=0.30,
        alt2_activation="none",
        findings=findings,
        fired=list(fired),
        vah=None,
        val=None,
        poc=None,
        call_wall=None,
        put_wall=None,
        calendar_next=None,
        calendar_facts=None,
    )


def _evidence_lines(text):
    section = next(s for s in text.split("\n\n") if s.startswith("## KEY EVIDENCE"))
    return section.splitlines()[1:]


def _candles(relation="BUYERS_HOLD_BOTH"):
    payload = {
        "as_of_epoch": 1_789_950_600,
        "relation": relation,
        "timeframes": {},
        "sessions": {},
    }
    return classify_candles({"candles": payload}, None, None)


def test_the_candles_line_follows_the_dimension_lines_and_precedes_conflicts():
    findings = {"candles": _candles(), "svi": _mkf("svi", "NEUTRAL")}
    lines = _evidence_lines(_digest(findings, fired=[("R1", "note")]))

    tags = [line.split("]")[0] for line in lines]
    expected = [f"- [{_EVIDENCE_LABEL['svi']}", "- [CANDLES", "- [CONFLICT R1"]
    assert tags == expected, f"expected the order {expected}, got {tags}"


def test_a_degraded_candles_finding_renders_no_line():
    degraded = _candles(relation="")
    assert degraded.degraded is True, "the premise: an empty relation defers"

    text = _digest({"candles": degraded})

    assert "[CANDLES]" not in text, "a degraded candles finding reached KEY EVIDENCE"


def test_no_candles_finding_renders_no_line():
    text = _digest({"svi": _mkf("svi", "NEUTRAL")})

    assert "[CANDLES]" not in text, "a [CANDLES] line rendered with no candles finding"


@pytest.mark.parametrize("relation", sorted(STATE_ENUMS["candles"]))
def test_the_evidence_line_is_the_findings_own_sentence(relation):
    finding = _candles(relation)
    lines = _evidence_lines(_digest({"candles": finding}))

    assert lines == [f"- [CANDLES] {finding.one_line}"], (
        f"{relation}: the digest line and the finding's one_line differ: {lines}"
    )


def test_the_candles_line_does_not_take_one_of_the_five_dimension_slots():
    findings = {key: _mkf(key, DEFER_STATE[key]) for key in _EVIDENCE_ORDER}
    findings["candles"] = _candles()
    lines = _evidence_lines(_digest(findings))

    assert len(lines) == 6, f"expected five dimension lines plus candles, got {len(lines)}"
    assert lines[-1].startswith("- [CANDLES]"), f"the last line is {lines[-1]!r}"
```
`_build_digest` and the two tables are module-private names that `tests/ai/test_mech_evidence.py` already imports the same way; they are used here to ARRANGE and to call the seam, and every assert reads the returned text.

-> verify (RED): `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles_evidence.py -q` exits non-zero and prints `11 failed, 2 passed`. The two that pass are `test_a_degraded_candles_finding_renders_no_line` and `test_no_candles_finding_renders_no_line`; they are guards, and step B8 kills them by mutation. Every failure must be an `AssertionError` over a missing `[CANDLES]` line. A `KeyError`, or a collection error, means STOP. `python -m ruff check --no-cache tests/ai/test_mech_candles_evidence.py` prints `All checks passed!`.
Commit `tests/ai/test_mech_candles_evidence.py` (`git add --` it first). Message:
```
test(candles): pin the candles line in the mech digest

The line sits after the capped dimension lines and before the
conflict lines, it is absent for a degraded or missing finding, and
for each of the nine relations it is the finding's own sentence.
```

**B5. GREEN, IMPLEMENTER. Render the `[CANDLES]` line.** HIGH-RISK SURFACE: `_build_digest` writes the brief text a model and the trader read on every mech cycle. Touch no test file. File `src/booksmart/ai/mech_directive.py`. Four exact replacements.

Find:
```python
    "volume_profile": "VOLUME-PROFILE",
}
```
Replace with:
```python
    "volume_profile": "VOLUME-PROFILE",
    "candles": "CANDLES",
}
```

Find:
```python
    ("options", "BALANCE"): (
        "Options positioning is balanced, with no directional edge."
    ),
}
```
Replace with:
```python
    ("options", "BALANCE"): (
        "Options positioning is balanced, with no directional edge."
    ),
    # candles is not in _EVIDENCE_ORDER: _build_digest renders it once, after the
    # capped dimension loop, so it never takes one of the five slots.
    ("candles", "BUYERS_HOLD_BOTH"): (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "buyers holding the move."
    ),
    ("candles", "SELLERS_HOLD_BOTH"): (
        "The last closed 4h candle and the last closed 30m candle both closed with "
        "sellers holding the move."
    ),
    ("candles", "CORRECTION_AGAINST_BUYERS"): (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a buyers' move."
    ),
    ("candles", "CORRECTION_AGAINST_SELLERS"): (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed against it, which reads as a correction inside a sellers' move."
    ),
    ("candles", "PAUSE_UNDER_BUYERS"): (
        "The last closed 4h candle closed with buyers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    ("candles", "PAUSE_UNDER_SELLERS"): (
        "The last closed 4h candle closed with sellers holding it and the last closed 30m "
        "candle closed with neither side holding it."
    ),
    ("candles", "BUYERS_STEPPING_IN"): (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with buyers holding it."
    ),
    ("candles", "SELLERS_STEPPING_IN"): (
        "The last closed 4h candle closed with neither side holding it and the last closed "
        "30m candle closed with sellers holding it."
    ),
    ("candles", "NO_CONTROL"): (
        "Neither the last closed 4h candle nor the last closed 30m candle closed with a "
        "side holding the move."
    ),
}
```
The sentences are written a second time here on purpose (CS25): the digest renders from this table and never from a finding's `one_line`, and B4's nine-case test pins the two copies equal. None of the nine contains `{` or `}`, which `_evidence_sentence` would read as a format field.

Find:
```python
    ``key`` comes from ``_EVIDENCE_ORDER``, so it is always one of the six.
```
Replace with:
```python
    ``key`` is a member of ``_EVIDENCE_ORDER`` or ``candles``.
```

Find (occurs exactly once):
```python
        if len(evidence_lines) >= 5:
            break
    for rid, note in fired:
```
Replace with:
```python
        if len(evidence_lines) >= 5:
            break
    candles = findings.get("candles")
    if candles is not None and not candles.degraded:
        evidence_lines.append(
            f"- [{_EVIDENCE_LABEL['candles']}] {_evidence_sentence('candles', candles)}"
        )
    for rid, note in fired:
```
Do NOT add `"candles"` to `_EVIDENCE_ORDER` (CS21). Do NOT touch the `level_lines` loop below it.

-> verify (each on its own, each exits 0): `PYTHONPATH=src python -m pytest tests/ai/test_mech_candles_evidence.py -q` prints `13 passed`; `PYTHONPATH=src python -m pytest tests/ai/test_mech_evidence.py -q` prints `38 passed`; `PYTHONPATH=src python -m pytest tests/ai/test_mech_inputs.py -q` prints `45 passed`; `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive_wiring.py -q` prints `48 passed`. `python -m ruff check --no-cache src/booksmart/ai/mech_directive.py` prints `All checks passed!`.
Commit `src/booksmart/ai/mech_directive.py`. Message:
```
feat(candles): render the candles line in the mech digest

The line is appended after the capped dimension loop, so candles
never takes one of the five evidence slots, and a degraded or missing
finding renders nothing. The digest keeps rendering from its own
sentence table, which a test pins equal to the classifier's.
```

**B6. RED, IMPLEMENTER. Pin the context key and the session-monitor tick.** Create two test files. Touch nothing under `src/`.

Create `tests/ai/test_context_engine_candles.py` with exactly this content:
```python
"""ContextEngine hands the candle reader's payload to the panel as ctx["candles"]."""

from booksmart.ai.context_engine import ContextEngine


class _Reader:
    def __init__(self, payload):
        self.payload = payload
        self.asked = []

    def get_state(self, instrument=None):
        self.asked.append(instrument)
        return self.payload


async def test_an_injected_reader_fills_the_candles_key():
    payload = {"as_of_epoch": 1, "relation": "NO_CONTROL"}
    reader = _Reader(payload)

    ctx = await ContextEngine(candle_reader=reader).build_context("GCZ6")

    assert ctx.get("candles") == payload, f"ctx['candles'] is {ctx.get('candles')!r}"
    assert reader.asked == ["GCZ6"], f"the reader was asked for {reader.asked}"


async def test_an_empty_payload_still_sets_the_key():
    ctx = await ContextEngine(candle_reader=_Reader({})).build_context("GCZ6")

    assert "candles" in ctx, "an empty payload must still set the key"
    assert ctx["candles"] == {}


async def test_no_reader_leaves_the_key_out():
    ctx = await ContextEngine().build_context("GCZ6")

    assert "candles" not in ctx, "the key appeared with no reader injected"
```

Create `tests/test_main_candles_refresh.py` with exactly this content:
```python
"""The session monitor's candle tick: it passes the clock on and never raises."""

from datetime import datetime, timezone

from booksmart.main import _refresh_candles

_NOW = datetime(2026, 9, 21, 14, 0, tzinfo=timezone.utc)


class _Reader:
    def __init__(self, error=None):
        self.error = error
        self.ticks = []

    async def refresh(self, now):
        self.ticks.append(now)
        if self.error is not None:
            raise self.error
        return True


async def test_the_tick_passes_the_clock_to_the_reader():
    reader = _Reader()

    await _refresh_candles(reader, _NOW)

    assert reader.ticks == [_NOW], f"expected one tick at {_NOW}, got {reader.ticks}"


async def test_a_raising_reader_does_not_break_the_loop():
    reader = _Reader(error=RuntimeError("db down"))

    await _refresh_candles(reader, _NOW)

    assert reader.ticks == [_NOW], "the reader was not ticked before it raised"


async def test_no_reader_is_a_no_op():
    assert await _refresh_candles(None, _NOW) is None
```
`asyncio_mode` is `auto` in this repo, so the async tests carry no decorator. `_Reader.ticks` and `_Reader.asked` are the test's own stubs, not private state of the subject.

-> verify (RED): `PYTHONPATH=src python -m pytest tests/ai/test_context_engine_candles.py -q` exits non-zero and prints `2 failed, 1 passed`; both failures are `TypeError` naming `unexpected keyword argument 'candle_reader'`, and the one that passes is `test_no_reader_leaves_the_key_out`. `PYTHONPATH=src python -m pytest tests/test_main_candles_refresh.py -q` exits non-zero with a collection error naming `ImportError: cannot import name '_refresh_candles'`. `python -m ruff check --no-cache tests/ai/test_context_engine_candles.py tests/test_main_candles_refresh.py` prints `All checks passed!`.
Commit both files (`git add --` them first). Message:
```
test(candles): pin the context key and the monitor tick

An injected reader fills ctx["candles"], even with an empty payload,
and no reader leaves the key out. The session monitor's tick passes
its clock to the reader and swallows a reader that raises.
```

**B7. GREEN, IMPLEMENTER. Wire the reader into the context and the session monitor.** HIGH-RISK SURFACE: `main.py` is the live process entry, `session_monitor` is the loop that rolls sessions, and `build_context` feeds every bias cycle. Touch no test file. Two source files.

Part 1. File `src/booksmart/ai/context_engine.py`. Three exact replacements.

Find:
```python
        level_reaction_monitor=None,
    ) -> None:
```
Replace with:
```python
        level_reaction_monitor=None,
        candle_reader=None,
    ) -> None:
```

Find:
```python
        self.level_reaction_monitor = level_reaction_monitor
```
Replace with:
```python
        self.level_reaction_monitor = level_reaction_monitor
        self.candle_reader = candle_reader
```

Find:
```python
        if self.volume_profile_tracker:
            context["volume_profile"] = self.volume_profile_tracker.get_state(instrument)
```
Replace with:
```python
        if self.volume_profile_tracker:
            context["volume_profile"] = self.volume_profile_tracker.get_state(instrument)
        if self.candle_reader is not None:
            context["candles"] = self.candle_reader.get_state(instrument)
```
`is not None`, not truthiness (CS27): the key is set whenever a reader is injected, and an empty payload is the classifier's `no_own_input`, not a missing key.

Part 2. File `src/booksmart/main.py`. Seven exact insertions. `main.py` is over 6,000 lines: search for each Find text, never go by line number.

(a) The helper. Find (the last line of `_hilo_recompute_due`, occurs exactly once):
```python
    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS
```
Replace with:
```python
    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS


async def _refresh_candles(candle_reader, now: datetime) -> None:
    """Tick the candle reader from the session monitor. Never raises."""
    if candle_reader is None:
        return
    try:
        await candle_reader.refresh(now)
    except Exception:
        logger.warning("candles.refresh_tick_failed", exc_info=True)
```
Two blank lines already follow the found line before `async def _unseed_then_roll(`; keep exactly two blank lines between the new helper and that function.

(b) The import. Find:
```python
    from .indicators.absorption.flow_absorption import FlowAbsorptionDetector
```
Replace with:
```python
    from .indicators.absorption.flow_absorption import FlowAbsorptionDetector
    from .indicators.candles.reader import CandleReader
```

(c) The construction. Find:
```python
    last_hilo_recompute: datetime | None = None
```
Replace with:
```python
    last_hilo_recompute: datetime | None = None
    candle_reader = CandleReader(bar_repo, active_symbol) if bar_repo is not None else None
```

(d) The startup seed. Find this line at FOUR spaces of indent (a second copy exists much lower at twenty spaces; leave that one alone):
```python
    await _recompute_historical_levels()
```
Replace with:
```python
    await _recompute_historical_levels()
    await _refresh_candles(candle_reader, datetime.now(timezone.utc))
```

(e) The repoint, inside `_on_instrument_change`. Find:
```python
                historical_level_provider.repoint(new_sym)
                last_hilo_recompute = None
```
Replace with:
```python
                historical_level_provider.repoint(new_sym)
                last_hilo_recompute = None
            if candle_reader is not None:
                candle_reader.repoint(new_sym)
```
The new `if` sits at the SAME indent as the `if historical_level_provider is not None:` line that opens the block above it, which is four spaces less than the two found lines. If the indent of the found lines is not sixteen spaces, keep the rule (four less than the found lines) and report the number.

(f) The ContextEngine argument. Find (this two-line pair occurs exactly once; the second line alone occurs twice):
```python
        volume_profile_tracker=volume_profile,
        level_reaction_monitor=level_reaction_monitor,
```
Replace with:
```python
        volume_profile_tracker=volume_profile,
        level_reaction_monitor=level_reaction_monitor,
        candle_reader=candle_reader,
```

(g) The loop tick, inside `session_monitor`. Find (occurs exactly once):
```python
            await asyncio.sleep(30)  # session boundaries are hour-aligned; 30s is ample
```
Replace with:
```python
            await _refresh_candles(candle_reader, now)

            await asyncio.sleep(30)  # session boundaries are hour-aligned; 30s is ample
```
`now` is the tz-aware UTC clock that loop already sets at the top of each pass (P48). If the line above the found line is already blank, do not add a second blank line above the new call.

Do NOT add a new task, a new config flag, or a reset in `reset_delta_session` (CS26). The reader recomputes per settled slot and needs no daily reset.

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_context_engine_candles.py -q` exits 0 and prints `3 passed`. `PYTHONPATH=src python -m pytest tests/test_main_candles_refresh.py -q` exits 0 and prints `3 passed`. `PYTHONPATH=src python -m pytest tests/ai/test_context_engine_cob.py -q` exits 0 and prints `8 passed`. This command prints `9 1`:
```
python -c "import pathlib; t = pathlib.Path('src/booksmart/main.py').read_text(encoding='utf-8'); print(sum('candle_reader' in line for line in t.splitlines()), t.count('CandleReader(bar_repo, active_symbol)'))"
```
(nine lines name `candle_reader`: three in the helper, then one each for the construction, the seed, the ContextEngine argument and the loop tick, and two for the repoint). `PYTHONPATH=src python -c "import booksmart.main"` exits 0 and prints nothing. `python -m ruff check --no-cache src/booksmart/ai/context_engine.py src/booksmart/main.py` prints `All checks passed!`.
Commit the two source files. Message:
```
feat(candles): wire the candle reader into the live context

The reader is built beside the historical level provider, seeded once
at startup, repointed on a roll, and ticked from the session monitor
inside its own guard, so a failing read can never break the loop that
rolls sessions. ContextEngine sets ctx["candles"] whenever a reader
is injected, which is what lets the panel tell an empty read from a
missing wire.
```

**B8. SESSION. Gate Package B and mutate it at the seam.**

1. Gates, in the worktree: `PYTHONPATH=src python -m pytest tests -q` exits 0 (read the EXIT CODE; a pytest-timeout kill prints no summary line); `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. An unexpected failure follows the rule in step S2.
2. The untouched-surface check. (rev 2: this was labelled "the C3 check", and C3 is now the vote check. It is also the END of what it proves: steps PC2 and PC4 move three of the paths below on purpose, so run this at the close of Package B and never again.) `git diff --stat <base>..HEAD -- src/booksmart/ai/specialists/fusion.py src/booksmart/ai/dimension_ledger.py config alembic frontend` prints nothing, where `<base>` is the commit the worktree was cut from. Lead with a check whose empty output is impossible, so a dead shell cannot fake the pass: `git diff --stat <base>..HEAD -- src/booksmart/ai/mech_dimensions.py` must print one line. Also `git diff --stat <base>..HEAD -- src/booksmart/signals` prints nothing: no emission-path file moved.
3. Mutations. Apply each to the COMMITTED tree, run the named file, confirm the named failure, then `git checkout -- <file>`. Record applied, killed and reverted for each in the plan's progress log.

   | # | file | mutation | must fail |
   |---|---|---|---|
   | M1 (rev 2) | `ai/mech_dimensions.py` | `(payload.get("timeframes") or {}).get("30m")` to `.get("1h")` | the six directional cases of `test_the_bias_is_the_latest_closed_30m_lean`. Revision 1 mutated `_DIM_OF_KEY` here and expected the no-vote test to fail; PC2 performs that mutation for real, so the mutant measures nothing and the test is gone. This one is aimed at the seam the vote reads |
   | M2 | `ai/mech_dimensions.py` | `> _CANDLES_STALE_SECONDS` to `>= _CANDLES_STALE_SECONDS` | `test_a_read_exactly_two_hours_old_is_still_used` |
   | M3 | `ai/mech_dimensions.py` | delete the `"candles_stale":` line from `_DEFER_LINE` | `test_each_candles_defer_states_its_own_reason` (stale case). `tests/ai/test_mech_one_line.py` probably fails too; that is not required |
   | M4 (rev 2) | `ai/mech_dimensions.py` | delete `"DOWN": "SHORT"` from the lean map on the bias line | the three SHORT cases of `test_the_bias_is_the_latest_closed_30m_lean` |
   | M5 | `ai/mech_dimensions.py` | delete `"candles": classify_candles,` from `CLASSIFIERS` | `test_the_panel_carries_a_live_candles_finding` |
   | M6 | `ai/mech_directive.py` | `if candles is not None and not candles.degraded:` to `if candles is not None:` | `test_a_degraded_candles_finding_renders_no_line` |
   | M7 | `ai/mech_directive.py` | move the four-line candles block to ABOVE the `for key in _EVIDENCE_ORDER:` loop | `test_the_candles_line_follows_the_dimension_lines_and_precedes_conflicts` and the five-slots test |
   | M8 | `ai/mech_directive.py` | change one word in one `("candles", ...)` sentence | the matching case of `test_the_evidence_line_is_the_findings_own_sentence` |
   | M9 | `ai/context_engine.py` | `if self.candle_reader is not None:` to `if self.candle_reader and self.candle_reader.get_state(instrument):` | `test_an_empty_payload_still_sets_the_key` |
   | M10 | `main.py` | delete the `try:` and `except` lines of `_refresh_candles`, leaving the bare `await` | `test_a_raising_reader_does_not_break_the_loop` |

   A surviving mutant is a finding, not a pass: first prove the mutant ran (the file on disk holds the mutated line, and the test file imports that module), then strengthen the test in a red commit of its own.
4. The V4 wording check, so an operator edit to V4 cannot drift from the code silently. From the worktree, in a scratch file outside the repo, parse this plan's V4 table rows with the regex `^\| (UP|DOWN|NONE) \| (UP|DOWN|NONE) \| \x60(\w+)\x60 \| (.*) \|$`, and for each row compare the sentence to `classify_candles({"candles": {"as_of_epoch": 0, "relation": <name>}}, None, None).one_line`. Nine rows must match character for character. A mismatch is fixed in the CODE and in B5's table together, never in V4, which is the operator's text.
5. What this step cannot prove: the four `main.py` call sites other than the helper (construction, seed, repoint, loop tick) have no unit test, because `main()` is not testable as a unit here (P52). They are covered by B7's count check, by reading the diff, and by step S4's live rows. Read that diff line by line before merging.

### Package PC: the vote, the deny and the replay (rev 2)

This package did not exist in revision 1, which forbade both a vote and a gate. The operator reversed that on 2026-09-22. It runs AFTER Package B has passed step B8, and step S1's whole-tree gates run after PC7 rather than after B8.

Every step here touches the live emission path. PC2 changes what every model is told to count, and PC4 changes what is emitted. The Steps preamble rules bind every step here.

**The exact texts live in `tasks/candlestick-legs/pc/`, not in this section (2026-09-27).** The revision 2 text of PC1 to PC7 was replaced here after the find-text check (`tasks/candlestick-legs/b-pc-findtext-check-2026-09-27.md`, items 2 to 9) and five dry runs showed it could not be run as written: PC2's prose list was incomplete, PC1 and PC3 missed thirteen count-following pins, PC1's `_DIM_OF_KEY` arm counted the wrong thing, the orchestrator helper had no staleness check, and PC5 scored a lone first target as wrong. The sidecar holds what the dry runs verified:

- `edits.py`: every find and replace as `(path, find, replace, count)` in four groups, `TE` (19 test edits), `PROV` (2 provenance entries), `PC2` (76 edits over 17 files) and `PC4` (8 edits over 2 files). `GOLDEN` beside them holds the nine prompt hashes before and after.
- Four new files as `.py.txt` copies: `VOTE_TEST`, `GATE_TEST` (which also appends two arms to `tests/signals/test_emission_wiring.py`), `REPLAY_TEST` and `REPLAY`. The suffix keeps the pre-commit hook's ruff off them where they sit, because its isort classes their imports differently under `tasks/`; they are linted where they land.
- `msg-PC1.txt` to `msg-PC6.txt`: the six commit messages, each passing `scripts/hooks/commit_msg_check.py`.

Every step runs `python tasks/candlestick-legs/pc/edits.py <NAME> [<NAME> ...]` from the worktree root. Every find is count-checked before any file is written, and a mismatch exits non-zero and writes nothing. That is a STOP for the step: report it, never edit a find text to make it match.

**Dry run 5** (`<scratchpad>\cs-pc-dry5.log`, 2026-09-27T20:24:47Z to 20:30:21Z, in the detached `bs-cs-verify` worktree at `370306df`) ran PC1 to PC6 through this CLI, then the fifteen mutants of PC7, the hook's four gates per commit, ruff over the whole tree and the full suite: `8790 passed, 1 skipped, 26 deselected`, ruff `All checks passed!`, every mutant killed, `restored 30 paths; mismatched: []`. Each step's expected output below is pasted from that log. `main`'s commits since `a8bcaa01` touch no PC path, so `370306df` stands for the merged branch; the merge in the dispatch step proves it with `git diff --stat 370306df HEAD -- <the PC paths>` printing nothing.

Commit form for every step, from the worktree root: `git add -- <the step's paths>`, then `git commit -F tasks/candlestick-legs/pc/msg-PCn.txt -- <the step's paths>`. Name the paths; never `git add -A`, because the brief file sits untracked in the worktree root.

**PC1. RED, IMPLEMENTER. Pin the vote, and move the pins that follow the count.** Touch nothing under `src/` or `skills/`.

Run `python tasks/candlestick-legs/pc/edits.py VOTE_TEST TE PROV`. It prints:

```
VOTE_TEST: wrote ['tests/ai/test_candles_vote.py']
TE: 19 edits applied to 5 files
PROV: 2 edits applied to 1 files
```

What lands:

- `tests/ai/test_candles_vote.py`, six arms, asserting through `fuse_panel`'s return: a LONG candles finding gives `long_alignment_score == 1.0` and `dimensions_aligned == 1`; a NEUTRAL one gives `alignment_score == 0.0` with `dim_votes["CANDLES"].present`; a degraded one gives `0.0` and `present is False`; `dim_votes["CANDLES"].key == "candles"` and four `dim_votes` (the three `_DIM_OF_KEY` dimensions plus CANDLES; FLOW is the separate flow vote); `DIMENSION_COUNT == 5` with `"CANDLES"` in `DIMENSION_ROWS`; and flow, liquidity and options LONG against candles SHORT fuses to `3.0` against `1.0` with `dimensions_aligned == 3`, the arm that pins one vote and not a veto.
- `TE`, in five test files. Ten edits move a count or a name list from four dimensions to five (`test_skill_dimension_ledger.py`, `test_fusion_alignment.py`, `test_prompt_builder_render_fields.py`). Nine re-pin a golden prompt hash to the value PC2's text renders: `BRIEF_SYS`, `BRIEF_USR`, `SIGNAL_SYS` and `SIGNAL_USR` in `tests/ai/test_prod_orchestrator_unchanged.py`, and the cumulative_delta, large_trades, liquidity, options and volume_profile specialist renders in `tests/ai/test_wp4_prompt_byte_identity.py`, each +9 characters. The svi hash holds at `42ae9163` 15,185, which is the check that the edit reached only the files it names. These are assert edits caused by the intended behaviour change, the ledger growing, so they are not evidence of a change detector (S2 item 3's reasoning).
- `PROV`, two entries in `docs/prompt-hash-provenance.md`, the record those hash pins cite, saying what moved each hash and by how much, and the ordering window that S3 item 2 closes. The red commit carries this one non-test file because the re-pins and their record must land together; S0 item 4's red-step check allows it for PC1 only.

-> verify (the red state): `python -m pytest -o pythonpath=src tests/ai/test_candles_vote.py tests/ai/test_skill_dimension_ledger.py tests/ai/test_fusion_alignment.py tests/test_prompt_builder_render_fields.py tests/ai/test_prod_orchestrator_unchanged.py tests/ai/test_wp4_prompt_byte_identity.py -q -p no:cacheprovider` prints `19 failed, 166 passed`: the six vote arms (`KeyError: 'CANDLES'`, `assert 0.0 == 1.0`, `assert 4 == 5`), two in `test_fusion_alignment.py`, one in the ledger test, three golden hashes in `test_prod_orchestrator_unchanged.py`, five specialist hashes in `test_wp4_prompt_byte_identity.py` and the two `_ADDENDUM_FIVE` arms. `python -m ruff check --no-cache` on the six test files prints `All checks passed!`. Commit with `msg-PC1.txt` over those six files and `docs/prompt-hash-provenance.md`.

**PC2. GREEN, IMPLEMENTER. Add the vote.** HIGH-RISK SURFACE: `DIMENSION_ROWS` is rendered verbatim into two prompt legends, so this step changes what every model is told to count. Touch no test file.

Run `python tasks/candlestick-legs/pc/edits.py PC2`. It prints `PC2: 76 edits applied to 17 files`. The files: `src/booksmart/ai/dimension_ledger.py` (the fifth row and `DIMENSION_COUNT = 5`), `src/booksmart/ai/specialists/fusion.py` (`"candles": "CANDLES"` in `_DIM_OF_KEY` and its two docstring counts), `src/booksmart/ai/prompt_builder.py` (the five-dimension addendum), `skills/{es,gc,nq}/{market_macro,trader_expert,options_flow}.md`, and `skills/specialists/{cumulative_delta,large_trades,liquidity,options,volume_profile}.md`. `svi.md` is not among them.

LIVE MOUNT NOTE: `skills/` is bind-mounted into the running containers from the MAIN working tree, not from your worktree, so nothing written under `skills/` here is live until the session merges at S3. Copy none of it outside the worktree.

-> verify: the PC1 command prints `185 passed`. Then one file per command, each well under 30 s: `tests/ai/test_fusion_flow_collapse.py` `30 passed`, `tests/test_key_levels_fusion.py` `48 passed`, `tests/test_wp10_fix_c_esnq.py` `17 passed`, `tests/ai/test_mech_directive_wiring.py` `48 passed` (the `ERROR ... Signal generation failed for GCM6` line that `-rA` shows is a captured log of a passing test, not a test error). `python -m ruff check --no-cache` on the three `.py` files prints `All checks passed!`. Commit with `msg-PC2.txt` over the 17 files.

**PC3. RED, IMPLEMENTER. Pin the H12 deny gate.** Touch nothing under `src/`.

Run `python tasks/candlestick-legs/pc/edits.py GATE_TEST`. It prints `GATE_TEST: wrote ['tests/signals/test_emission_candles_gate.py', 'tests/signals/test_emission_wiring.py']`; it refuses, and writes nothing, if the wiring file already holds `_candles_ctx`.

What lands:

- `tests/signals/test_emission_candles_gate.py`, eleven arms on `decide_emission`, each with a geometry that clears H1 to H4: a LONG on `SELLERS_IN_CONTROL` and a SHORT on `BUYERS_IN_CONTROL` are denied (`emit is False`, `gates["H12"] == "FAIL"`, `primary_reason == "H12_CANDLE_OPPOSES"`); the two positive controls, a LONG on `BUYERS_IN_CONTROL` and a SHORT on `SELLERS_IN_CONTROL`, pass; a missing state and a `SELLERS_LEAN` against a LONG pass (CS31); H12 outranks the score floor; H12 is evaluated without a plan; the enforced construction order still denies on H12; the shadow construction counterfactual records the H12 denial; and `snapshot_inputs(...)["candles_15m_state"]` carries the denied state.
- Two arms appended to `tests/signals/test_emission_wiring.py`, driving `generate_signal` through the real adapter: a LONG with a sellers-in-control 15m payload is not emitted and its attempt row reads `GATED` with `failed_gate == "H12_CANDLE_OPPOSES"`, and a payload whose `as_of_epoch` is stale emits with `gates["H12"] == "PASS"`. These replace the revision 2 plan's unit test of the orchestrator helper, because they pin the input's wiring end to end (M4 to M7 in PC7).

-> verify (the red state): `python -m pytest -o pythonpath=src tests/signals/test_emission_candles_gate.py "tests/signals/test_emission_wiring.py::test_enforce_gates_a_long_a_sellers_in_control_candle_opposes" "tests/signals/test_emission_wiring.py::test_a_stale_candle_state_does_not_gate" -q -p no:cacheprovider` prints `13 failed`: eleven `TypeError: EmissionInputs.__init__() got an unexpected keyword argument 'candles_15m_state'`, the enforce arm on `assert {...} is None` (the signal was emitted), and the stale arm on `KeyError: 'H12'`. Ruff on the two files prints `All checks passed!`. Commit with `msg-PC3.txt` over the two files.

**PC4. GREEN, IMPLEMENTER. Add H12 and its input.** HIGH-RISK SURFACE: this is the step that stops signals. Touch no test file.

Run `python tasks/candlestick-legs/pc/edits.py PC4`. It prints `PC4: 8 edits applied to 2 files`. What lands:

- `src/booksmart/signals/emission.py`: the field `candles_15m_state: str | None = None`, last in `EmissionInputs` so no positional caller moves; the same name in `_SNAPSHOT_FIELDS`; `"H12"` in `_GATE_ORDER` between `"H4"` and `"B1"` and in `_ENFORCE_GATE_ORDER` between `"H11"` and `"B1"` (P85); `_H12_OPPOSING = {"LONG": "SELLERS_IN_CONTROL", "SHORT": "BUYERS_IN_CONTROL"}` at module scope; and the gate before the B1 block, evaluated whether or not H1 failed, because it needs no plan.
- `src/booksmart/ai/orchestrator.py`: the helper `_candles_15m_state(ctx, now)`, which returns the latest closed 15m candle's state, and `None` when the payload is absent or older than `_CANDLES_STALE_SECONDS`, the same threshold that degrades the vote (CS20, CS33), so a dead reader makes the vote and the deny fail open together; and `candles_15m_state=_candles_15m_state(ctx, datetime.now(timezone.utc))` in the one `EmissionInputs(...)` call in `_decide_emission_safely`. Every call site already passes `ctx` (P87).

-> verify: `python -m pytest -o pythonpath=src tests/signals/test_emission_candles_gate.py tests/signals/test_emission_wiring.py tests/signals/test_emission_decision.py tests/scripts/test_replay_emission_decision.py tests/ai/test_mech_bias_cycle.py -q -p no:cacheprovider` prints `109 passed`. Ruff on the two source files prints `All checks passed!`. Commit with `msg-PC4.txt` over the two files.

**PC5. RED, IMPLEMENTER. Pin the replay's scoring and its clock.** Touch nothing under `scripts/`.

Run `python tasks/candlestick-legs/pc/edits.py REPLAY_TEST`. It prints `REPLAY_TEST: wrote ['tests/test_candle_replay.py']`. Nine arms on the pure half of the script, touching no database. The scoring follows memory `signals-mean-post-sprint-only`: `target_index` is 0-based, so right is a `TARGET_HIT` at index 1 or later, wrong is a `STOP_HIT`, and a lone first target, or a signal with no events, is unresolved and in neither count. The revision 2 text scored index 0 as wrong, which was false. The clock arms pin that the replay reads only candles that closed, and settled, before the signal (no lookahead); the split arms pin the three-way vote split and that a with vote lifts the tier cap only across a clamp threshold.

-> verify (the red state): `python -m pytest -o pythonpath=src tests/test_candle_replay.py -q -p no:cacheprovider` prints `1 error` on `ModuleNotFoundError: No module named 'scripts.candle_replay'`. Ruff on the file prints `I001` here, because it sorts `scripts.candle_replay` as third-party until PC6 creates the module (A2 and A3 met the same thing), so run `python -m ruff check --no-cache --select I --fix tests/test_candle_replay.py`, which moves the `scripts` import above the `booksmart` pair, and then ruff prints `All checks passed!`. Commit with `msg-PC5.txt`. (Corrected 2026-09-27 after the leg stopped here: dry run 5 ran its ruff gates after PC6, when the module existed, so it never saw the red state's order.)

**PC6. GREEN, IMPLEMENTER. Add the replay script.** Touch no test file. Do NOT run the script: it reads the production database, and that is PC7's, the session's.

Run `python tasks/candlestick-legs/pc/edits.py REPLAY`. It prints `REPLAY: wrote ['scripts/candle_replay.py']`. The script reads, in one read-only transaction, every LONG and SHORT signal since 2026-09-01 that is not an episode code, the stored panel count of its nearest EMITTED attempt, and the events. It loads each product's one-minute bars once through the Package A loader, then for each signal builds the payload the live reader would have held at its `generated_at` (twelve trading dates, settled candles only) and reads it the way the live path does: `_candles_15m_state` for the deny and `classify_candles` for the vote, so the replay and the gate cannot disagree. The report prints a healthy-case header per product first, then per product and pooled the right and wrong counts beside every share.

-> verify: ruff on the test now prints `I001` the other way, so run the same `--select I --fix` on it; the test is then equal to the sidecar's copy. `python -m pytest -o pythonpath=src tests/test_candle_replay.py -q -p no:cacheprovider` prints `9 passed`. Ruff on the script and the test prints `All checks passed!`. Commit the script and the test with `msg-PC6.txt`, whose body says the test's import block moved.

**PC7. SESSION. Gate Package PC, mutate at the seam, run the replay.**

1. Gates in the worktree: the full suite exits 0 (dry run 5: `8790 passed, 1 skipped, 26 deselected`; `test_one_timeout_defers_and_other_six_succeed` is the known intermittent, D348, D438, and is re-run alone before anything is concluded) and `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. For each of the six commits, `git show --stat --format=%s <sha>` names exactly the step's paths.
2. Mutation at the seam: apply each, confirm the mutated line is on disk, run the named tests, confirm a failure, restore from saved bytes (never `git checkout --`, memory `mutating-an-uncommitted-fix`). All fifteen were killed in dry run 5, by these tests:

   | id | file | change | killed by |
   |---|---|---|---|
   | M1 | `fusion.py` | delete `"candles": "CANDLES",` from `_DIM_OF_KEY` | 5 of the 6 vote arms (the ledger arm reads the ledger) |
   | M2 | `emission.py` | `_H12_OPPOSING`'s LONG entry to `"BUYERS_IN_CONTROL"` | 6 gate arms, the LONG positive control among them |
   | M3 | `emission.py` | `"H12"` out of `_GATE_ORDER` only (P85) | both deny arms and `test_h12_outranks_the_score_floor` |
   | M3b | `emission.py` | `"H12"` out of `_ENFORCE_GATE_ORDER` only | `test_enforced_construction_still_denies_on_h12` and the shadow counterfactual arm |
   | M4 | `orchestrator.py` | `cell.get("state")` to `cell.get("flow")` | the wiring enforce arm |
   | M5 | `orchestrator.py` | the staleness clause removed from the `as_of` check | the wiring stale arm |
   | M6 | `orchestrator.py` | `.get("15m")` to `.get("30m")` | the wiring enforce arm |
   | M7 | `orchestrator.py` | the `candles_15m_state=` keyword line deleted | the wiring enforce arm |
   | M8 | `emission.py` | `"candles_15m_state",` out of `_SNAPSHOT_FIELDS` | `test_the_denied_state_reaches_the_snapshot` |
   | R1 | `candle_replay.py` | `epoch - SETTLE_SECONDS` to `epoch` | `test_a_candle_is_read_only_once_it_has_settled` |
   | R2 | `candle_replay.py` | `epoch - SETTLE_SECONDS` to `epoch + 900` | the settled arm and `test_the_replay_reads_only_candles_closed_before_the_signal` |
   | R3 | `candle_replay.py` | `index >= 1` to `index >= 0` | the lone-first-target arm and the stop arm |
   | R4 | `candle_replay.py` | `_H12_OPPOSING.get(side)` to `_H12_OPPOSING.get("LONG")` | the closed-before arm and the settled arm |
   | R5 | `candle_replay.py` | `finding.bias == side` to `!=` | `test_the_vote_split_is_three_ways` |
   | R6 | `candle_replay.py` | `vote == "with" and _clamp_cap` to `_clamp_cap` | `test_a_with_vote_lifts_the_cap_only_across_a_clamp` |

   A surviving mutant is a finding, not a pass: first prove it ran, then strengthen the test in a red commit of its own.
3. Run the replay from PowerShell, read-only, inside the running `booksmart` container, where `DATABASE_URL` is already set; the script never reads `.env.prod`. `PROJECT_ROOT` follows the package's path, so the copy needs `config` and `skills` beside it, as links to the live mounts. This route ran the smoke on 2026-09-27:
   ```powershell
   $wt = "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles"; $st = "<scratchpad>\cr-pc7"
   python -c "import shutil,sys; w,s=sys.argv[1:]; shutil.rmtree(s,ignore_errors=True); shutil.copytree(w+'/src',s+'/src',ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(w+'/scripts',s+'/scripts',ignore=shutil.ignore_patterns('__pycache__'))" $wt $st
   docker compose --env-file .env.prod -p booksmart exec -T booksmart rm -rf /tmp/cr
   docker compose --env-file .env.prod -p booksmart cp $st booksmart:/tmp/cr
   docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "ln -s /app/config /tmp/cr/config && ln -s /app/skills /tmp/cr/skills"
   cmd /c "docker compose --env-file .env.prod -p booksmart exec -T -e PYTHONPATH=/tmp/cr/src -w /app booksmart python /tmp/cr/scripts/candle_replay.py > `"$wt\tasks\candle-replay-results.md`" 2> `"$st.err`""
   docker compose --env-file .env.prod -p booksmart exec -T booksmart rm -rf /tmp/cr
   ```
   Never run a bare `docker compose config`: it prints `.env.prod` in full.
4. Read the healthy case before the result. The smoke of 2026-09-27 (20:13Z; the script byte-equal to the sidecar's `candle_replay.py.txt`, SHA-256 `0071e5d9`, over `370306df` with PC4 applied) printed ES 38 signals, GC 54 and NQ 76, 168 pooled, each product over 38 trading dates and 51,460 to 52,042 one-minute bars. With no signal since 2026-09-25 the PC7 run must print the same counts; a zero, or a product missing, is a route failure, not a finding. (P77's "roughly 134" counted a different population and is not the check.)
5. Commit `tasks/candle-replay-results.md` path-scoped. This satisfies C7.
6. Read the result against the two deferrals. The report prints, per product and pooled, the 4h with group's right share minus the against group's, in binomial standard errors. At 2.00 or more on the pooled line, D583's trigger has fired and the tier clamp comes back to the operator as a decision; say so rather than building it. The smoke printed `-0.30` pooled. Nothing in the result can fire D584's trigger, which needs a level study.
7. **The number the operator is owed.** State in one line how many signals H12 denies and what the emission count becomes, pooled and for GC, because that is the cost the ruling accepted and this is the first measurement of it. The smoke: 32 of 168 denied pooled (7 right and 25 wrong among them), and 7 of 54 for GC.

### Session and records steps. The dispatching session runs every one of these; none goes to the implementer.

Every command here is run from **PowerShell** unless the step says otherwise, because `vale.exe`, container paths and `schtasks` all break under Git Bash on this host. Before the first command of any S step, probe the shell: write a file whose name and content carry a token minted this turn, read the CONTENT back, and lead with one command whose empty output is impossible (`git log --oneline -1`). An empty return from a command whose pass is also empty (`ruff`, `git diff --stat`, a hash compare) is re-run in the other shell before it is believed.

**S0. SESSION. Cut the worktree, record `<base>`, run the dispatch loop.**

1. Precondition: the caller has dated the CONTRACT's `**FROZEN:**` line and committed this plan path-scoped on `main`. The pre-commit hook guards the block from that commit on.
2. From the main tree:
   ```powershell
   git log --oneline -1
   git worktree add "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles" -b candles-specialist
   git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles" rev-parse HEAD
   git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles" config core.hooksPath
   ```
   The third command prints `<base>`. PASTE it into this file's STATUS block (never type a sha or a time). Every `<base>` in C3, B8 and S1 is that value. The fourth must print `scripts/hooks`; if it prints nothing, run `git config core.hooksPath scripts/hooks` in the worktree before any dispatch, because the ruff, comment-budget, test-hygiene and contract gates all hang off it.
3. Add two lines to the STATUS block at the top of this file, `DONE:` and `NEXT:`, and keep them current from here on. The STATUS block sits above the CONTRACT block, so editing it does not trip the freeze.
4. The dispatch loop, one IMPLEMENTER step per dispatch, in the order A1 to A5, then A6 (yours), then B1 to B7, then B8 (yours), then PC1 to PC6, then PC7 (yours). (rev 2: revision 1 read `A1 to A7, then A8`, and CS34 collapsed A6, A7 and A8 into one session gate A6. Package PC did not exist.) A red step and its green step are NEVER in one dispatch: the red commit has to exist before the green work starts.
   - The brief is the block "Rules that bind every IMPLEMENTER step" plus the one step's text, copied whole. Nothing is summarised.
   - Dispatch: `opencode run --dir "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles" -m opencode/space-bunny-free --variant max --auto "Read BRIEF-<id>.md in this directory and follow it exactly."`, with the brief an untracked file in the worktree root. This is the operator's ruling for the 2026-09-27 list (Space Bunny through opencode Zen at max effort); its commands may run 120 s. (Revision 2 named Cline on GLM 5.3 Flash with a Muse Spark fallback; both routes are superseded.)
   - BEFORE the dispatch, write it into `NEXT:` with the step id, `<base>` or the sha the leg starts from, and the command that shows whether it left anything: `git -C "<worktree>" log --oneline -3`.
   - AFTER the dispatch, do not trust the leg's reported output. Run `git -C "<worktree>" log --oneline -3` and `git -C "<worktree>" status --porcelain`, then run the step's own verify command yourself and compare it with the step's written output. For a red step, confirm the commit touches only test files: `git -C "<worktree>" show --stat --format=%s HEAD`. The one exception is PC1, whose red commit also carries `docs/prompt-hash-provenance.md`, the record its golden-hash re-pins cite. For a green or prefactor step, confirm it touches no test file.
   - Then move the step into `DONE:` with its sha, pasted.
   - A verify output that differs from the step's text is a STOP for that step. Read the difference before re-dispatching; never edit an `assert` to close it.

**S1. SESSION. The whole-tree gates, in the worktree, after B8 has passed.**

```powershell
cd "C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles"
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q; "pytest-exit=$LASTEXITCODE"
python -m ruff check --no-cache src scripts tests; "ruff-exit=$LASTEXITCODE"
python scripts/vale_changed.py --base <base> -- tasks/candlestick-specialist-plan.md tasks/candle-replay-results.md
```

Passing output: `pytest-exit=0` (read the exit code, not the summary line; a `pytest-timeout` kill prints no summary); `All checks passed!` and `ruff-exit=0`; and `vale_changed: 0 on changed lines, <n> suppressed as pre-existing, across <m> file(s)` (P68). This satisfies C5, and C6 for the two task files. The three record files are gated by the same command inside R1 to R3, where they change. `skills/specialists/candles.md` is not passed: `skills/` is not governed by the style guide. A Vale alert on this plan's own lines is fixed by rewording the sentence, never by changing a claim, and never inside the CONTRACT block.

**S2. SESSION. The rule for a full-suite failure nobody predicted.** Steps A8, B8, and S1 all point here.

1. Find out whose failure it is before anything else. Run the failing node id in the MAIN tree, which does not hold this work: `cd "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal"; $env:PYTHONPATH="src"; python -m pytest "<node id>" -q; "exit=$LASTEXITCODE"`. Never `git stash` to get a clean tree; other sessions share it.
2. If it fails in the main tree too, it was failing before this work. That is a repo STOP condition: pause and tell the operator. Give the node id and the assertion text.
3. If it passes in the main tree and fails in the worktree, read the failing assert.
   - **A missed roster pin.** The assert compares a count or a key set of the roster: `6` against `7`, a literal six-key set against `SPECIALISTS`, `total == 6`, `len(findings) == 6`. The census in N23 and N28 is known to be incomplete (N30), so this is the expected kind of miss. Write ONE fix brief holding the exact find and replace for every such assert, dispatch it, and have it committed alone as `test(candles): move a missed roster pin to seven`. Record the file and line in `DONE:`. This is an assert edit caused by an intended behaviour change, the roster growing, so it is not evidence of a change detector.
   - **Anything else.** A timeout, a failure under `tests/` that names `signals`, `fusion`, `construction`, `bias_tracker` or an emission gate, or any failure whose assert is not a roster count: STOP. Do not fix forward. It means the roster change reached something P39, P53 or P60 said it would not, so a premise of this plan is false and the plan is revised before any more code is written.

**S3. SESSION. Merge, then deploy. HIGH-RISK: the merge puts a file on the live `skills/` mount, and the deploy recreates all three product containers.**

Preconditions, all binary: B8 passed, PC7 passed, S1 passed, `tasks/candle-replay-results.md` is committed (C7), and the operator has not struck R-A since the work started (R-B is withdrawn).

1. **Measure the deployed image against the file BEFORE the merge.** Re-run P61's command. It must print `0`, then a number of 1 or more, then `6`, then `6`. A first number other than `0` means the running image enumerates the skills directory and P18 no longer holds for it: STOP. P61 expires at every deploy, which is why it is re-run and not quoted.
2. **Merge, from the main tree.** Write the message to `cs-msg.txt` (subject `feat(candles): merge the candles specialist branch`, then a blank line, then two or three body lines saying what lands, that the specialist casts one vote off the last closed 30m candle, and that gate H12 can now deny an emission), then:
   ```powershell
   cd "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal"
   git log --oneline -1
   git merge --no-ff -F cs-msg.txt candles-specialist
   git log --oneline -1
   Remove-Item cs-msg.txt
   ```
   P70 is the precedent for the form. If git refuses because a locally modified file overlaps the merge, STOP and ask the session that owns the file to commit it; do not stash, do not check the file out. From the instant the merge returns, `skills/specialists/candles.md` is inside all three running containers (P62, P63). It is inert there (P17, P61). No file under `config/` arrives, because none was written.

   **The merge also opens a window, so items 3 to 10 run straight after it, without a pause (2026-09-27).** PC2's edits to fourteen files under `skills/` (the three forks' `market_macro.md`, `trader_expert.md` and `options_flow.md`, and five files under `skills/specialists/`) arrive on the live mount at the merge, while `DIMENSION_ROWS`, the fifth vote and H12 arrive only with the image. A product process that starts inside the window (a watchdog restart, a crash) caches the new skill text (`_load_skill` per builder, `load_specialist_prompt` per process through `@lru_cache`) and tells the model to count five dimensions against a legend that renders four. Nothing raises, because the edits add no `{{token}}`. The cost is a misleading prompt until the recreate. Measured bound: none; the window is as long as items 3 to 10 take. So run the checks of items 6 to 9 once BEFORE this merge as well as in their place after it; if any of them would stop the deploy, do not merge, and report which one held it.
3. **Gate the merged tree, because the merged tree is what ships and `main` moved while the work ran.** In the main tree: `$env:PYTHONPATH="src"; python -m pytest tests -q; "pytest-exit=$LASTEXITCODE"` and `python -m ruff check --no-cache src scripts tests`. Same passing output as S1. A failure follows S2, with one change: the comparison tree is the pre-merge commit, `git worktree add <scratch path> HEAD~1`, removed afterwards.
4. **Read what the rebuild ships.** Run the Dockerfile-derived path-list block from `AGENTS.md` ("Prefer the command to the figure"); do not transcribe the path list. Every commit in its output that is not this work's is somebody else's change riding along on this deploy. Name each one in `DONE:`. If the list holds a new file under `alembic/versions/`, `deploy.ps1` will migrate, and this plan planned no migration: STOP and ask the operator. Then `git log --oneline --since="$img" -- services/rithmic-bridge`; its output decides the memory floor in item 7.
5. **Read the live mounts, which the path list cannot see.** For each of `booksmart-booksmart-1`, `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`: `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'`. Then `git log --format='%cI %h %s' --since="<the oldest StartedAt, pasted>" -- config skills`. Every commit listed is a mounted payload the running processes have not read yet, and it goes live at the recreate. This work contributes exactly one line, the merge. Any other line is named in `DONE:` before going on.
6. **Check that nothing is staged in `.env.prod`. Metadata only; never open the file.** `(Get-Item .env.prod).LastWriteTimeUtc`, then `docker inspect <c> --format '{{.Created}}'` for the five containers whose service declares `env_file` and no others: `booksmart-booksmart-1`, `booksmart-booksmart-es-1`, `booksmart-booksmart-nq-1`, `booksmart-watchdog-1`, `booksmart-rithmic-bridge-1`. If the file is older than all five, nothing is staged. If it is newer than any of them, STOP and tell the operator which container predates the file; do not print or diff values. Leave `timescaledb` and `nats` out: neither declares `env_file`, both always predate the file, and the false alarm they raise warns you off a Postgres restart.
7. **Host memory.** `(Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue`. The floors the record has used are 800 MB for a Python-only rebuild and 1,800 MB when the bridge layer rebuilds (`tasks/deploy-batch-2026-09-01.md:873`, `tasks/deploy-handoff-2026-08-22.md:109`). Those are other sessions' working figures and this plan did not measure them. Use 800 when item 4's bridge log is empty and 1,800 when it is not. Under the floor: do not start.
8. **The tracked tree must be clean, and `-Force` is never the answer.** `git status --porcelain --untracked-files=no` must print nothing (lead with `git log --oneline -1` so an empty return is readable). P65 says it is dirty today. Each dirty path belongs to a session: ask it to commit. `-Force` would ship an image tagged `<sha>-dirty` that matches no commit (P64).
9. **Window.** Start inside the CME daily break, 17:00 to 18:00 ET, or on a weekend. The recreate drops all three products' in-memory state, and a build has bounced the Docker engine during RTH before. The host clock is UTC+2, so read the time with `[DateTime]::UtcNow.ToString('u')` and do not convert by hand.
10. **Deploy.** `.\scripts\deploy.ps1`, bare, from the main tree. It builds, then migrates from the fresh image, then recreates; do not take it apart and do not run its halves by hand. If the safety classifier refuses the command, retry it unchanged, count the attempts, and report the count. A refusal is not a fact about the command and is not the operator's grant failing; do not build a theory of which form passes.
11. **Verify, in this order.**
    - `docker image inspect booksmart-booksmart --format '{{.Created}}'` is later than P74's stamp.
    - For the three product containers, `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}|{{.RestartCount}}'`: `Created` is after the deploy began and `RestartCount` is `0`. Read it again after five minutes; a count that climbs is a crash loop.
    - `docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.ai.specialists.registry import SPECIALISTS; print(len(SPECIALISTS))"` prints `7`. Repeat for `booksmart-es` and `booksmart-nq`.
    - `docker compose --env-file .env.prod -p booksmart logs --tail 200 booksmart`: print the newest timestamp and confirm it is near now before reading anything else. Then search the capture for `candles.refresh_failed` and `candles.refresh_tick_failed`. One or two at startup while the database settles are tolerable; one every 30 s is R6 below.
12. **Rollback.** `.\scripts\deploy.ps1 -Rollback`. Triggers: a product container whose `RestartCount` climbs; a roster print other than `7`; `svi` rows stopping after the deploy (S4's control); a traceback naming `classify_candles`, `_build_digest` or `_refresh_candles` on every cycle. `candles.md` stays on the mount after a rollback and is inert against the old image (P61). There is no kill switch for this specialist by design (no `_enabled` flag was asked for and none is added), so the previous image IS the off switch.

**S4. SESSION. Read the live rows. This is check C8.** Run once the market is open and at least 30 minutes after the recreate, so at least one bias cycle has run per product. `<t0>` is the oldest `StartedAt` from S3 item 11, pasted.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, specialist_key, count(*) as n, count(*) filter (where degraded) as degraded, min(generated_at) as first_row, max(generated_at) as last_row from booksmart_data.staging_specialist_findings where generated_at >= '<t0>' and specialist_key in ('candles','svi') group by 1,2 order by 1,2;"
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, state, failure_class, provider, count(*) from booksmart_data.staging_specialist_findings where generated_at >= '<t0>' and specialist_key = 'candles' group by 1,2,3,4 order by 1,5 desc;"
```

How to read it. An absence is not a finding here, so the control comes first.

| observation | meaning |
|---|---|
| no `svi` rows and no `candles` rows | no bias cycle has persisted since `<t0>`. That is not a candles fault. Check that the market is open and wait; if `svi` stays empty in an open market, the cycle itself is broken and S3 item 12 applies |
| `svi` rows present, `candles` n within 1 of `svi` n for each instrument | healthy. C8 passes for that product |
| `svi` rows present, no `candles` rows | fault. The roster or `CLASSIFIERS` entry did not ship; re-run S3 item 11's roster print |
| every `candles` row is `NO_CONTROL` with `failure_class = no_own_input` while the market is open | wiring fault: `context["candles"]` is missing or empty, so either the reader never published or it was never built (it is None when `bar_repo` is None, which means bars do not persist in that process). Look for `candles.refresh_failed` in the logs. This is the one defect B8 cannot catch (P52) |
| `failure_class = candles_stale` on a weekend, a holiday, or more than two hours after the close | healthy (P73). The same query on a closed market is EXPECTED to show only this |
| `failure_class = candles_stale` in an open market | bars are not persisting, or the reader is stuck. Run `PYTHONPATH=src python scripts/tape_coverage.py --days 1` before calling it a candles defect |
| `failure_class = candles_incomplete` in the first four hours after a weekend open | healthy: no 4h candle has closed yet on the new trading date, or the 30m series is short |
| `provider` is `mech` on every row | expected, since the panel runs mech today (P13) |

Do NOT compare the count of emitted signals before and after the deploy and report the difference as this work's effect. Revision 2 sharpens this rather than softening it: the vote and gate H12 move the emission count by construction, and the live feed moves it by more than either, so a before-and-after count cannot separate the two (see memory `before-after-needs-a-concurrent-control`). The instrument for the effect is PC7's replay, which holds the tape fixed and reports what the two rules would have done to the signals that already exist. P47 is still the mechanism evidence that the PARSED DIRECTIVE cannot move. What is NOT evidenced is O2.

**R1. SESSION. The decision row.** Allocate at edit time, in `docs/work-inventory.md` and nowhere else. `grep -o '\*\*D[0-9][0-9][0-9]\*\*' docs/work-inventory.md | sort -u | tail -1` (P66 read `**D579**`; D578 and D579 are taken, and D583 and D584 are allocated by this plan's Deferred section, so re-grep rather than assuming D580). Take the next number, insert the row directly ABOVE the current highest row, and commit it path-scoped in the same minute: `git add -- docs/work-inventory.md` then `git commit --only -F cs-msg.txt -- docs/work-inventory.md`, subject `docs(candles): record the candles specialist decision`. The row, with `Dnnn`, the shas and the replay sentence filled in:

```
| **Dnnn** | **`candles` is the seventh roster specialist, the fifth votable dimension, and the owner of hard gate H12.** 2026-09-21, operator request and answers recorded in `tasks/candlestick-specialist-2026-09-21.md`; the design is a recommendation of mine that the operator took, and the plan is `tasks/candlestick-specialist-plan.md` (CS1 to CS35). Revision 1 shipped it as an information-only specialist with no vote and a cell screen; the operator reversed that on 2026-09-22, in the three messages recorded in `tasks/operator-rulings.md`, and revision 2 is what shipped. **What shipped:** a pure candle model over `public.minute_bars` on the CME trading date (15m, 30m, 1h, 4h, daily; nine candle states, three flow states, nine relation states), a live reader ticked from the session monitor once per 15-minute slot, `classify_candles` in `CLASSIFIERS`, `skills/specialists/candles.md`, one eval scenario, and one `[CANDLES]` line in `## KEY EVIDENCE` after the five capped lines. Delta off a stored bar is `bid_volume - ask_volume` (D578). **The vote:** `candles` is the fourth entry of `fusion._DIM_OF_KEY` at weight 1.0, so `DIMENSION_COUNT` is 5 and `dimensions_aligned` can now reach 5. The bias is the lean of the latest closed 30m candle and nothing else; the 4h-to-30m relation stays the STATE. **The deny:** hard gate H12 in `signals/emission.py` refuses a LONG whose latest closed 15m candle is `SELLERS_IN_CONTROL` and a SHORT whose latest closed 15m candle is `BUYERS_IN_CONTROL`; a missing state passes. 15m is the smallest timeframe because a post-sprint signal reaches its first outcome in a median of 7 minutes. **Measured before the deploy**, by `scripts/candle_replay.py` over every signal since 2026-09-01, in `tasks/candle-replay-results.md`: <one sentence: how many signals H12 would have denied, the denied and kept win rates, and the 30m vote's agreement split>. **Ruled out:** a `candles:` section in the product templates (the deployed image raises `TemplateError` on an unknown section and `config/` is a live mount); a reader on the in-memory `BarSeries` (960 minutes cannot hold a 4h or a daily candle); the soft `veto_reason` seam for the deny (it reaches only B1 and the P1 penalty, so it cannot stop an emission on its own); the 54-cell two-stage screen and its survivor table, deleted with revision 1 because the replay measures the ruled rules against real signals instead; a per-specialist `_enabled` flag (nobody asked for one, and the previous image is the off switch). **Deferred with a trigger:** a confidence-tier clamp from the higher timeframes' lean (D583) and prior 1h and 4h extremes as key-level candidates (D584). **Not measured:** whether the `[CANDLES]` line changes what a model reading the brief text says. Commits `<first sha>..<merge sha>`; deployed `<image Created stamp, pasted>`. |
```

**R2. SESSION. The ledger entry.** Re-grep at edit time: `grep -n '^## 8\.' docs/market-dynamics-ledger.md | tail -1` (P66 read `## 8.65`). Append the next section at the end of the 8.x run. The measured paragraphs are N29's numbers and are given verbatim here; the last paragraph is filled from `tasks/candle-replay-results.md`. Commit path-scoped, subject `docs(ledger): record the 30m candle and flow distributions`.

```
## 8.NN A 30-minute candle's own delta opposes its body about a third of the time, and the stored depth for studying candle states is 130 days on gold and about 72 on the index futures

*measured*, 2026-09-21, on `public.minute_bars`, volume-resolved front contract per root, trading
days holding at least 900 one-minute bars, 30m candles holding at least 15 bars. Delta is
`bid_volume - ask_volume`, because `bid_volume` is the buy aggressor here (8.65). Candles: ES 3,305,
GC 5,905, NQ 3,218. Share of candles whose delta sign opposes the body: ES 0.3093, GC 0.3497,
NQ 0.2652. `abs(delta) / volume` at p25, p50 and p75: ES 0.0172, 0.0360, 0.0704; GC 0.0243, 0.0515,
0.0915; NQ 0.0156, 0.0347, 0.0657. Body as a share of the full range at p25, p50 and p75: ES 0.222,
0.450, 0.667; GC 0.236, 0.447, 0.658; NQ 0.235, 0.459, 0.669. On one-minute bars since 2026-08-03
the delta sign agrees with the bar's direction at ES 0.7424 (n 39,858), GC 0.7151 (n 44,565) and
NQ 0.7429 (n 45,411).

*measured*, same day: usable depth. Front-month trading days per root, all, then with at least 900
bars, then with at least 1,200: ES 157, 73, 67; GC 143, 130, 122; NQ 155, 71, 66. So a study of
these states has about 130 days of gold and about 72 of each index future, not the 185 and 183 a
bar count by calendar day suggests.

*measured*, same day: a live bar keyed at minute T is written at about T plus 120 s (p50 120.1 s on
all three products over five days, p99 120.3 s to 121.2 s), so a candle that ends at E is complete
in the table at about E plus 61 s. The candle reader waits 150 s.

*mechanism*: a candle's shape says who held the close and nothing about who traded. The share of
candles whose own delta disagrees with the body is large enough, a quarter to a third, that the
body's direction is a poor stand-in for the flow's. That is the reason the candle state and the
flow state are always read as a pair and never the candle alone.

*measured*, <date the replay ran, pasted>: <from tasks/candle-replay-results.md, per product and
pooled: the number of post-sprint signals; how many gate H12 would have denied, with the win rate of
the denied group beside the win rate of the kept group; and the split between signals whose side
agreed with the last closed 30m candle and signals whose side opposed it, with each group's win
rate. Right means TARGET_HIT with target_index at least 1. Give the counts beside every rate: a
denied group of a dozen signals carries a standard error of about 14 points, so a difference under
30 points is not a result.>
```

**R3. SESSION. Move the `AGENTS.md` directory count.** One replacement, then `python scripts/vale_changed.py -- AGENTS.md` (pass line as in S1), then a path-scoped commit, subject `docs(agents): count candles among the indicator directories`. `AGENTS.md` is not a live mount and no process reads it.

Find:
```
**Seven indicator subdirectories** under `src/booksmart/indicators/`: `absorption`, `concentration`, `delta`, `large_trades`, `liquidity`, `svi`, `volume_profile` (re-measured 2026-08-31).
```
Replace with:
```
**Eight indicator subdirectories** under `src/booksmart/indicators/`: `absorption`, `candles`, `concentration`, `delta`, `large_trades`, `liquidity`, `svi`, `volume_profile` (seven re-measured 2026-08-31; `candles` added <date, pasted>, Dnnn).
```
Touch nothing else in that paragraph: its later sentence "It also read `iceberg`, and said `Eight`, until 2026-08-31" is a dated record about a different eighth directory and stays as written. After R1 to R3, run `python scripts/vale_changed.py --base <base> -- docs/work-inventory.md docs/market-dynamics-ledger.md AGENTS.md` once more; its pass line closes C6. Then `graphify update .` (AST only, no API cost).

## Risks and escalation

**Steps that touch a high-risk surface.** Each gets the literal treatment: copy the step's text exactly, run only its commands, and have the session read the diff line by line before the merge.

| step | surface | what could go wrong | what bounds it |
|---|---|---|---|
| B3 | live emission path: `classify_panel_findings` runs on every mech bias cycle for all three products | an exception inside `classify_candles` would reach the panel build | the function reads the payload with `.get` and `isinstance` checks only and returns a typed DEFER on anything it does not recognise; B2's 36 tests cover the missing, empty, stale, malformed and unknown-relation payloads; M2 to M5 mutate it |
| B3 | fusion and the emission gates, indirectly | a seventh finding moving `alignment_score` or `dimensions_aligned` BEFORE the vote is wired | P39 measured that it does not, for all three biases; B8 item 2 proves `fusion.py` and `signals/` are untouched at the close of Package B. From PC2 on it moves both on purpose, and PC7's replay is what bounds the effect |
| B3 | parity and monitoring | `parity.total` goes 6 to 7 with `agree` unchanged (P53); G1's `well_formed_rate` now counts `candles` rows (P44) | no gate reads either number (P42); the G1 effect is O7 |
| B5 | live emission path: `_build_digest` writes the brief text on every mech cycle | the `[CANDLES]` line reaching a parser | P47: `parse_brief_directive` reads only the `<brief_directive>` block, so the parsed directive cannot change. The line DOES reach every reader of the brief text, which includes the trader and any model that is given the brief. Its effect on what a model says is not measured: O2 |
| B7 | live process entry: `main.py`, `session_monitor`, `build_context` | a reader failure breaking the session loop or the context build | `_refresh_candles` catches and logs (M10 kills the mutant that removes the catch); `CandleReader.refresh` never raises (A5); the context fill is one `get_state` call behind an `is not None` check (M9) |
| B7 | four `main.py` call sites with no unit test (P52) | a typo at the construction, the seed, the repoint, or the loop tick | B7's count check (`9 1`), `import booksmart.main` exiting 0, the session's line-by-line read of the diff in B8 item 5, and S4's `no_own_input` row, which is what a broken call site looks like live |
| B7 | startup | the seed adds one database read before the feeds start | the seed goes through `_refresh_candles`, which catches and logs, so it cannot raise; a slow database delays startup by that one read and no more. The seed does not exist when `bar_repo` is None, because the reader is then None |
| B1, landing at S3 item 2 | `skills/` LIVE BIND MOUNT | a file arriving ahead of the image that reads it | the file holds no `{{` (P17, and B1's verify prints it); the deployed image enumerates nothing under `ai/` and has a six-key roster (P61), re-measured at S3 item 1. In the worktree the file is not on the mount at all (P62, P63) |
| S3 | the deploy: recreates three product containers, may ride other sessions' commits and staged mounts | shipping somebody else's migration, a staged `.env.prod` edit firing, a starved host | S3 items 4 to 8 each end in a named STOP; the script's build, migrate, recreate order is never taken apart; `-Force` is never passed |

**Surfaces this plan does NOT touch, each checkable (rev 2):** no migration and no file under `alembic/` (P12); no file under `config/`, so no template key and no `delivery.threads` category the deployed image could reject; no `.env` write; no `BaseFeed` or `BaseOptionsFeed` change; no Rithmic path; no `frontend/` file and no `npm run build`; no concurrency primitive (no new task, no lock: the reader is ticked from an existing loop, CS26). **Revision 2 took `signals/` off this list**: step PC4 adds gate H12 to `src/booksmart/signals/emission.py`, and `ai/specialists/fusion.py` and `ai/dimension_ledger.py` move in PC2. All three are untouched through the close of Package B and only that far, which is what B8 item 2 checks.

**Hard stops during implementation.**

1. A verify output that differs from the step's text. Report the output; do not edit an `assert`.
2. A test already failing in the main tree (S2 item 2).
3. A full-suite failure that is not a roster pin (S2 item 3).
4. S3 item 1 printing a non-zero first number; S3 item 4 finding a new migration; S3 item 6 finding `.env.prod` newer than a container; S3 item 7 under the floor; S3 item 8 dirty.
5. The operator striking R-A or R-B after work has started: R-A is the line-level removal its paragraph lists, done as its own commit; R-B comes back to the planner.
6. Any edit to a V1 to V7 sentence after B5 is committed: V4 and V5 are written twice in code (CS25) and B8 item 4 is the check that finds a drift. Fix the code and the test table together.

**Smaller risks, recorded so they are not rediscovered.**

- R6. Retry noise. `CandleReader.refresh` returns False without advancing its slot on a failed or empty read, so the 30 s monitor tick retries every tick. In a database outage that is one `candles.refresh_failed` warning with a traceback per 30 s per product. It is bounded and it stops when the database returns; it is noise next to what else logs in that outage. Not fixed in round one.
- R7. The M3 row of B8 predicts that `tests/ai/test_mech_one_line.py` also fails. That was reasoned from P49 and not run; the row marks it as not required.
- R8. Red-state counts in B2, B4 and B6 are predictions from reading the tests (P51). The exit code and the NAMED failing tests bind; a count off by one with the named failures present is reported, not treated as a stop, only where the step's text says so.
- R9. `booksmart_data.signal_attempts` persists a `context_payload` per attempt, averaging 127,239 bytes over the last seven days (P76). Whether that writer serialises every context key or a fixed list was not checked. If it takes every key, each attempt row grows by the candles payload, which is one dict per timeframe and per session group (A5), so at most seven small dicts beside a 127 KB average; its byte size was not measured. Nothing in this plan depends on the answer. S4 can read it for free: add `round(avg(context_payload_size_bytes))` over attempts since `<t0>` and compare with P76.
- R10. The safety classifier may refuse `deploy.ps1`, a `docker compose` command or a `git push`. Retry unchanged, count, report.

## Open items

This is the OPEN list. O1, O3 and O4 are CLOSED by the operator rulings of 2026-09-22 and are kept here with their outcome, because a closed item that vanishes reads as an item nobody considered. Nothing here blocks implementation.

- **O1. CLOSED (rev 2).** It asked whether a screened survivor should be moved into `lookup.SURVIVORS`. CS34 deleted the screen and the survivor table, so there is no survivor to move. What replaced the question is PC7's replay, which measures the two ruled rules against real signals rather than measuring candle states against the next candle.
- **O2. Whether the `[CANDLES]` line may change what a model that reads the brief says.** Not measured, and not measurable before the deploy without a concurrent control. Every signal attempt of the last seven days that names a provider was built by `mech-directive-v1` (P75), so no model read a brief on the signal path in that window. It matters on the day a model is switched on for the signal side: `build_signal_prompt` takes the brief as `macro_brief` (`ai/prompt_builder.py:358-361`). My recommendation is unchanged: ship the line, claim no before-and-after effect, and put a concurrent-control read in the plan that switches a model on. (rev 2: the mechanism half of this item is gone. The vote and the gate DO move emissions now, by construction, which is what PC7 measures.)
- **O3. CLOSED (rev 2).** It was "Package C: a vote, or a deny", declined without a ruling. The ruling came on 2026-09-22 and asked for both. It is Package PC, and it is the substance of this revision.
- **O4. CLOSED (rev 2).** A dashboard card for the seventh key. The card list is the Intel section's (`frontend/src/features/intel/specialists/specialistCycle.ts`), Intel is leaving the terminal for Tower, and the card is therefore the Tower session's to design. Recorded for them in `tasks/tower-inputs.md`. No card is built here, and CS24 stands.
- **O5. R-A.** One recommendation of mine is still unruled: the `size_ratio` number. R-B is withdrawn with the screen.
- **O6. Operator-editable text.** Every V1 to V8 sentence, the scenario strings, and `acceptable_traj {"STABLE","FADING"}` in the answer key. Revision 2 reworded eight places in V6, the answer key in V7, and added V8; those are listed under each section for the operator to read. An edit before B3 is free; an edit after B5 follows hard stop 6.
- **O7. G1's `well_formed_rate` will include `candles` rows (P44).** On a closed market every `candles` row is a `candles_stale` DEFER (P73), which may pull the rate down on weekends. My recommendation: accept it in round one, have S4's second query read the rate per key over the first weekend, and open a `docs/work-inventory.md` row only if `candles` alone moves the number.
- **O8. Prose that still says "six" specialists.** Left untouched on purpose; each is a comment or a docstring outside the lines this work needs. One follow-up commit can correct them once the roster change is live; it is a `docs/work-inventory.md` row with the trigger "after S4 passes", not part of this contract. (rev 2: the prose that says FOUR DIMENSIONS is a different matter and is NOT deferred. It is gated by a test and is step PC2 item 4.)
- **O9. The terminal's fusion strip draws four pips (2026-09-27).** `frontend/src/features/intel/specialists/FusionStrip.tsx:17` sets `PIP_COUNT = 4` and clamps `dimensions_aligned` to it, so once PC2 ships a five-aligned cycle reads `4 / 4 dimensions aligned`, and `FusionStrip.test.tsx:48-61` pins four. The anti-goal "no file under `frontend/`" binds this branch, so the change is held finished but unapplied, and it lands on `main` as its own pair, outside this contract, after S3's merge and before its deploy, which builds the frontend: red, the two tests moved to five (`dimensionsAligned: 5` gives 5 pips, 5 on and the title `5 / 5 dimensions aligned`; a count of 6 clamps to 5), then green, `PIP_COUNT = 5` and the comment's key list gaining CANDLES. Check with `npx tsc -b` and `npx vitest run src/features/intel/specialists/FusionStrip.test.tsx` from `frontend/`, never a bare `npm run build`. Shipping it before PC2 would cap a four-dimension ledger at a fifth pip nothing can fill, which is why it waits for the same deploy. Tower inherits the same count; recorded for that session in `tasks/tower-inputs.md`.

## Deferred

Both items below were taken out of this sprint on 2026-09-22, with the operator's agreement, and each has a row in `docs/work-inventory.md` carrying the measurement that would reopen it. They are recorded here so the plan says why the work is absent, which an unbuilt thing cannot say for itself.

**D583. A confidence-tier clamp from the higher timeframes' lean.** The operator's words were "the higher timeframes can advise on strength and target". Strength has a cheap wiring already: `_clamp_cap` (`emission.py:195-200`) caps the tier from `aligned` alone, so a signal running against the 4h lean could be capped at MEDIUM with a few lines. It is deferred because nothing here measures that the against-4h group actually performs worse, and a clamp built on an unmeasured split is the same mistake the deleted screen made. The vote already moves the tier through `aligned` with no new code (P88), so the described strength is not lost in the meantime. Trigger: `tasks/candle-replay-results.md` shows the against-4h group's win rate at least two standard errors below the with-4h group's on the pooled products.

**D584. The prior 1h and 4h candle's high and low as key-level candidates.** The target half of the same sentence. It is deferred because the level pipeline already publishes the daily, weekly, monthly and session extremes that a 4h extreme usually coincides with, and because every registered candidate reaches `_recipe_stops` (`ai/orchestrator.py:3854`), so adding one moves live STOPS as well as targets. CS17 stands: the prior-candle levels ride in the payload, where the specialist can name them and nothing geometric reads them. Trigger: the trader reads a prior 4h high or low off the `[CANDLES]` line as the level that mattered, or a level study shows the prior 4h extreme sat between entry and T1 more often than the levels the recipe chose.

## Working notes

Established so far (each opened this run at `0ed948c6`):

- N1. Six classifiers share the signature `(ctx, ladder=None, now=None) -> Finding | None`; `CLASSIFIERS` dict at `ai/mech_dimensions.py:990-997`; `classify_panel_findings` fills every `CLASSIFIERS` key with a typed DEFER (`:1041-1067`). `_mech_finding` (`:73-105`) requires `bias` and `one_line`. `_defer` (`:108-132`) reads `DEFER_STATE[key]` and `_DEFER_LINE`.
- N2. Roster is `SPECIALISTS` tuple at `ai/specialists/registry.py:29-36`; `OWN_INPUT` (`:242-249`), `OWN_PAYLOAD_KEYS` (`:265-282`), `CROSS_INPUT_SPEC` (`:139-231`), `_MATRIX_ALLOWED_SOURCES` (`:291-304`); `assert_matrix_consistency` requires `set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS)` (`:355`). `load_specialist_prompt(key)` reads `skills/specialists/<key>.md` (`:68-84`).
- N3. `STATE_ENUMS` and `DEFER_STATE` at `ai/specialists/contract.py:96-120`. `_STATE_RE` is `[A-Z_]+` so a state name may carry no digit. `_SPECIALIST_LABEL_RE` is `[A-Za-z_]+` so the key may carry no digit.
- N4. PRECEDENT for a non-voting specialist: `volume_profile` is in `SPECIALISTS` but NOT in `fusion._DIM_OF_KEY` (`ai/specialists/fusion.py:33-37`, A4), so it has a finding, a skill, a persisted row, and no vote. `dimensions_aligned` max is `len(_DIM_OF_KEY)+1 = 4`.
- N5. Operator note framing (read in full): per candle it reads direction, body strength, which side's wick "pushed back", who "closed in control", the prior candle ("after a strong bullish candle"), location ("all time highs", "at lower levels"), and a next-day expectation. Flow words in it ("absorption", "profit taking", "entry liquidity") are NOT readable off a candle per operator answer 3; they belong to the join.
- N6. TA-Lib defaults (research Q10, verified): BodyLong = body > mean body of prior 10; BodyDoji = body < 0.1 x mean range of prior 10; ShadowLong = shadow > own body.
- N7. Model path, `ai/specialists/runtime.py`: `generate_panel` iterates `SPECIALISTS`; a key whose `ctx[OWN_INPUT[key]]` is empty gets a no-call DEFER; the evolution block is rendered from `OWN_PAYLOAD_KEYS[key]`; the system prompt comes from `load_specialist_prompt(key)`; output is parsed by `parse_finding(key, text)` against `STATE_ENUMS[key]`. `_FRESHNESS_META_KEY` (`:94-101`) is read with `.get`, so a key absent from it is tolerated. `SpecialistPanel` documents "all 6 keys".
- N8. `ai/specialists/adapters.py`: `assemble_cross_inputs(key, ctx, ...)` renders `<cross_inputs>` from `CROSS_INPUT_SPEC[key]`; `_own_input_present` is `_nonempty(ctx.get(OWN_INPUT[key]))`; `_consumer_target_levels` is per consumer.
- N9. Mech cycle, `ai/orchestrator.py:2480-2740`: `_build_mech_panel` calls `classify_panel_findings(ctx, ladder, now)` with `ctx` from `self.context.build_context(instrument)`, so the candle payload has to arrive as a ctx key. Findings persist through `_repo.save_staging_specialist_findings(panel, latency_ms, provider, model, instrument)` with provider `mech` and model `mech-dimensions-v1`, then `fuse_panel`, then `save_staging_fusion_panel`.
- N10. `ai/mech_directive.py`: `_EVIDENCE_ORDER`, `_EVIDENCE_LABEL` and `_EVIDENCE_SENTENCE[(key, state)]` enumerate the six keys; `_evidence_sentence` falls back to `_EVIDENCE_SENTENCE[(key, DEFER_STATE[key])]`; `## KEY EVIDENCE` is capped at five dimension lines (`:1086-1093`); `tests/ai/test_mech_evidence.py` pins full enum coverage.
- N11. `ai/mech_inputs.py`: `compare_findings` iterates `mech_dimensions.CLASSIFIERS`, so a seventh classifier moves the parity total from 6 to 7.
- N12. `signals/repository.py:1100-1199` filters `StagingSpecialistFindingModel.specialist_key.in_(SPECIALISTS)`, so a key outside the roster is invisible to the readers.
- N13. `ai/dimension_ledger.py`: `DIMENSION_ROWS` has four rows and `DIMENSION_COUNT = 4`, matched to `_DIM_OF_KEY`. Unchanged while the candle key casts no vote.
- N14. `ai/prompt_builder.py:118` `_TOKEN_RE = re.compile(r"\{\{(\w+)\}\}")`; `_substitute_skill_tokens` (`:312-325`) returns the text unchanged when it holds no `{{`, and raises on an unresolved token. So a skill file with NO token is safe against every image.
- N15. `skills/specialists/volume_profile.md` (114 lines, read in full) is the shape to mirror: persona, "WHAT YOU ARE IN THE BOOKSMART MODEL", lenses, states, doctrine, "HOW YOU SPEAK", then `---` and `## OUTPUT CONTRACT (emit exactly this, nothing before it)` with `SPECIALIST:`, `=== READ ===`, `CURRENT_BIAS:`, `STATE:`, `TRAJECTORY:`, `CONFIDENCE:`, `PRIMARY_LEVEL:`, `PRIMARY_LEVEL_ROLE:`, `ONE_LINE:`, `=== REPORT ===`, `KEY_TRANSITIONS:`.
- N16. `feeds/bars/series.py`: `Bar(epoch, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source)`, frozen, `epoch` is the OPENING edge of the minute. `BarSeries(maxlen=960)` in memory (`main.py:2529`), which is 16 hours, so it cannot serve a 4h or a daily candle. The live reader has to read `public.minute_bars`.
- N17. `feeds/bars/repository.py`: `BarRepository.load_front_month_range(root, start_epoch, end_epoch, *, sources)` returns the volume-resolved front contract's bars, inclusive at both ends, `[]` on error; `sources` is required and an empty one raises `ValueError`.
- N18. `indicators/liquidity/historical_levels.py`: `_LEVEL_TAPES = (SOURCE_LIVE, SOURCE_HISTORY)`; `_bar_key_bounds(start, end)` is `(epoch(start), epoch(end) - 60)`; `_product_root(instrument)`; `_trading_date_window_utc(d)` at `:485-505` reads `get_active_product().market_hours` (open on `d - 1`, close on `d`, both ET). `HistoricalLevelProvider` is the pattern for a DB-backed reader: `candidates()`, `repoint()`, `async refresh()` that never raises.
- N19. `killzones/scheduler.py`: `_SESSION_GROUP_SPANS` (`:49-53`) ASIA (0,0)-(4,40), LON (6,30)-(11,30), NY (13,0)-(21,40) UTC; `recent_trading_dates(n, *, now=None)` (`:98-119`) is newest first and its cursor is the ET CALENDAR date of `now`, so after 18:00 ET the CME trading date needs `now + 6h`.
- N20. `products/templates.py:289-382` raises `TemplateError` on an unknown section or key, and `config/` is a live bind mount. A `candles:` section in `config/templates/*.yaml` would crash-loop every product on the deployed image at its next process start.
- N21. `ai/context_engine.py:79-263`: constructor takes trackers as keyword arguments defaulting to `None`; `build_context` fills one ctx key per tracker (`:143-144` for `volume_profile`). `main.py:3217-3228` constructs it, ending `level_reaction_monitor=level_reaction_monitor,`.
- N22. `main.py`: `bar_repo` at `:2552` (None when bars do not persist); `historical_level_provider` at `:2634-2638`; `_recompute_historical_levels()` at `:2650-2667`; startup seed at `:2684`; `_on_instrument_change` repoints at `:2726-2729`; the session monitor loop runs the recompute inside try/except then `await asyncio.sleep(30)` (`:5937-5947`).
- N23. Test pins that name the count six or the key set (census by grep, 2026-09-21): `tests/ai/test_specialist_registry.py:25-38,59`; `tests/ai/test_specialist_scenarios_coverage.py:33-44`; `tests/ai/test_specialist_contract.py:22-29,59`; `tests/ai/test_mech_bias_cycle.py:100-107,124,139,196,240-243`; `tests/ai/test_mech_directive_wiring.py:911,988`; `tests/test_specialist_scenarios.py:34-42,53,63-77,97,101-105`. Generic over `SPECIALISTS` and so unaffected: `test_specialist_prompts.py`, `test_specialist_assembler.py`, `test_specialist_panel.py`, `test_specialist_shadow_lineage.py`, `test_mech_inputs.py`, `test_mech_directive_cutover.py`. `tests/websocket/test_history_specialists.py` carries its own local key list.
- N24. `scripts/specialist_scenarios.py`: `_contract`, `_prompt(*, display_indicator, tag, states, symbol, session, readings)`, `SCENARIOS` (`:390-412`, 21 entries), `INDICATOR_OF` (`:415-431`), `ANSWER_KEYS`. The roster guard wants one scenario per key.
- N25. `core/booksmart_data_models.py:197-208`: `specialist_key = Column(Text, nullable=False)`. Measured on the live table 2026-09-21: `pg_constraint` for `booksmart_data.staging_specialist_findings` returns one row, the primary key. No CHECK on the key, so no migration.
- N26. `signals/construction.py:450,1555` and `signals/bias_tracker.py:439` read `ctx["heatmap_key_levels"]`, so registering a new key-level candidate moves live stop and target geometry.
- N27. Frontend: `frontend/src/features/intel/specialists/specialistCycle.ts:300` stores any `specialistKey`, and the card list is fixed, so a seventh key is ignored by the UI and not rejected. `docs/work-inventory.md` highest is `**D579**`; `docs/market-dynamics-ledger.md` highest is `## 8.65` (both read 2026-09-21; re-grep at edit time).

- N28. Pins the roster change touches beyond N23 (read 2026-09-21): `tests/ai/test_specialist_panel.py::_full_ctx` (`:119-140`) needs a `"candles"` ctx entry, which is an ARRANGE edit, because `provider.calls == len(SPECIALISTS)` (`:150`, `:160`) counts a call per key with own input. `tests/ai/test_mech_evidence.py` derives `ALL_STATES` from `_EVIDENCE_ORDER`, requires every `_EVIDENCE_SENTENCE` pair to be in `STATE_ENUMS`, and counts the capped lines from `_EVIDENCE_LABEL.values()` over a digest built from `_EVIDENCE_ORDER` findings only, so a `candles` label outside `_EVIDENCE_ORDER` keeps the cap-at-five test green.
- N29. DB measurements, all run 2026-09-21 through PowerShell `docker compose ... exec -T timescaledb psql`:
  - `public.minute_bars` columns: timestamp, instrument, exchange, open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at. `public.alembic_version` is `0047`.
  - Bars and days per (instrument, source): ESU6 history 97,235 / 153 days (2026-02-12 to 2026-09-18), live 20,827 / 20; ESZ6 history 1,367 / 2, live 780 / 1; GCM6 history 76,609 / 66; GCQ6 history 88,870 / 108, live 10,279 / 16; GCZ6 history 36,813 / 33, live 11,086 / 10; NQU6 history 98,051 / 150, live 18,000 / 20; NQZ6 history 1,366 / 2, live 780 / 1.
  - Volume-resolved front-month trading days per root (all / with >= 900 bars / with >= 1,200 bars): ES 157 / 73 / 67; GC 143 / 130 / 122; NQ 155 / 71 / 66. So the usable depth is GC about 130 days and ES and NQ about 72, NOT the 185 and 183 the dispatch brief quotes.
  - Sign of `bid_volume - ask_volume` agrees with the minute bar's direction (since 2026-08-03): ES 0.7424 (n 39,858), GC 0.7151 (n 44,565), NQ 0.7429 (n 45,411). Consistent with D578: `bid_volume` is the buy aggressor.
  - 30m candles on the front series (day >= 900 bars, candle >= 15 bars): ES 3,305; GC 5,905; NQ 3,218. `abs(delta)/volume` p25 / p50 / p75: ES 0.0172 / 0.0360 / 0.0704; GC 0.0243 / 0.0515 / 0.0915; NQ 0.0156 / 0.0347 / 0.0657. Share of candles whose delta sign opposes the body: ES 0.3093, GC 0.3497, NQ 0.2652. `body_share` p25 / p50 / p75: ES 0.222 / 0.450 / 0.667; GC 0.236 / 0.447 / 0.658; NQ 0.235 / 0.459 / 0.669.
  - Live bar write latency, `created_at - timestamp` on `source='live'` over 5 days: ES n 794 p50 120.1 s, p99 120.3 s; GC n 880 p50 120.1 s, p99 120.5 s; NQ n 794 p50 120.1 s, p99 121.2 s. A bar keyed at minute T lands at about T+120 s, so a candle ending at E is complete in the table at about E+61 s.

Second planner leg, 2026-09-21 (tree at `5bc30bba`). Nothing above is deleted; where a note above is incomplete or wrong, the note that replaces it says so here.

- N30. **N23 is INCOMPLETE, and one of its sentences is wrong in effect.** It missed two files the roster change reaches: `tests/ai/test_skill_dimension_ledger.py` (it globs `skills/specialists`, so B1 moves its count 24 to 26, P54) and `tests/ai/test_mech_one_line.py` (its AST scan reads the `_defer` literals, P49). N23 also lists `test_specialist_prompts.py`, `test_specialist_assembler.py` and `test_specialist_panel.py` as "unaffected". They need no assert edit, which is what N23 meant, but their collected counts grow because they parametrize over `SPECIALISTS` (24 to 27, 35 to 37, 25 to 26), and the panel test needs the arrange edit N28 already records. What replaces N23 as the working census is Package B's baseline table plus step S2, which assumes the census can still be short.
- N31. A red-state prediction carried between context windows was wrong and is corrected in B2: `tests/ai/test_mech_directive_wiring.py` goes `3 failed, 45 passed`, not `2 failed, 46 passed`. `test_the_dark_modes_measure_without_swapping` is parametrized over two modes and both fail; `test_the_measurement_survives_a_quiet_log_level` is the third; `test_the_swap_is_all_or_nothing` compares two six-key sets with each other and still passes.
- N32. An earlier working figure, "a 12-file baseline of 410 passed", could not be reproduced by re-running the files one at a time, so it appears nowhere in the plan. P50 holds the per-file counts that were measured.
- N33. P15 (labelled mechanism by the first leg) is now also measured, as P39: a `candles` finding of any bias leaves the fusion tally unchanged, and the `_DIM_OF_KEY` mutant changes it on all three arms. P15 is left standing; P39 is the row to cite.
- N34. G1: `signals/repository.py:1135,1145` filter on `specialist_key.in_(SPECIALISTS)`, so the monitoring digest's `well_formed_rate` will count `candles` rows (P44). On a closed market those are `candles_stale` DEFERs (P73). Whether the six existing keys also DEFER on a closed market was not measured. O7.
- N35. `CandleReader.refresh` returns False without advancing its slot when a read fails or comes back empty, so the 30 s tick retries every tick during a database outage. Risk R6.
- N36. Deploy facts, all measured this leg: the mounts come from the main tree, not a worktree (P62), so the merge is the moment `candles.md` goes live (P63); the deployed image is inert against it (P61); `deploy.ps1` gates on tracked files only and the tree is dirty today (P64, P65); the image was built `2026-09-14T16:34:44Z` (P74).
- N37. The first leg's `docker inspect` command in A8 item 3 fails from PowerShell 5.1 (inner double quotes are stripped). Marked in place with the form that ran; the first leg's text is left standing above the correction.
- N38. No model read a brief on the signal path in the last seven days: 1,826 attempts, all `mech-directive-v1` (P75). `signal_attempts.context_payload` averages 127,239 bytes (P76). `build_signal_prompt(context, macro_brief, ...)` at `ai/prompt_builder.py:358-368` is the path by which the `[CANDLES]` line would reach a model if one were switched on. O2.
- N39. Records: highest `Dnnn` is D579 and rows run newest first; highest ledger section is 8.65; all three record files are tracked (P66, P67). Merge precedent is a `--no-ff` commit with a written subject (P70).

- N40. NOT this session, and reported rather than measured here. On 2026-09-22 the operator ruled AI_NARRATIVE_ENABLED off (D587, booksmart-terminal-a4), which needed a container recreate because the key is in `.env.prod` and `env_file` is read at CREATE. That session then read `ai/orchestrator.py` at HEAD and reports that the switch cannot move anything this plan touches: the content is assembled at `:2244` as `digest_text + directive_block` BEFORE the narrative gate at `:2274`; on the accepted path `:2428` appends the same `MechDirective.directive_block` verbatim; `:2441` carries `parsed_brief` through unchanged. So the narrative layer only ever replaced the PROSE half, and both halves of this plan read the machine side (the vote off the fused dimensions, H12 off `emission.py`). Their stated caveat: they did not diff a pre-switch and a post-switch `directive_block` byte for byte, because all twelve narratives they recovered were REJECTED, so production served the mech block throughout either way. P47 is unaffected and O2 is unaffected. Confirm at the file before acting on it.

Ruled out:

- A `candles:` section in the product templates, for N20.
- A live reader on the in-memory `BarSeries`, for N16.
- ~~A vote in fusion for round one, because a fourth dimension changes `dimensions_aligned` and the emission count, which the settled design forbids without a ruling.~~ REVERSED by the operator ruling of 2026-09-22. The reasoning was right about the consequence and wrong only about the permission; the vote is Package PC and the consequence is what PC7's replay measures.
- Registering prior-candle levels as key-level candidates in round one, for N26.
- Second leg: a per-specialist `_enabled` flag as a kill switch. Nobody asked for one, and `deploy.ps1 -Rollback` exists (P64), so the previous image is the off switch. Whether any of the six existing specialists has a flag of its own was not checked.
- Second leg: landing the branch by rebase and fast-forward. `main` moves constantly under several sessions, so a rebase is near certain, and it rewrites every sha already pasted into `DONE:`. A `--no-ff` merge with a written subject is what this repo does (P70).
- Second leg: several IMPLEMENTER steps per dispatch. A red step and its green step in one leg leave nothing to show the test ever failed, and a leg that runs long is more likely to meet the 30 s command cap.
- Second leg: excluding `candles` from the G1 denominator now. It edits the monitoring digest for an effect nobody has observed; O7 carries it with a trigger.
- Second leg: a before-and-after emission count as deploy evidence. The live feed moves that count by more than any effect here, and there is no concurrent control (S4).
