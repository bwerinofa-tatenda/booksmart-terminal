# The volume-crossover roll gate: build log

Executing `docs/gc-roll-volume-crossover-plan-2026-07-23.md`. That document is the design
authority and is not re-argued here; this file is the progress log the AGENTS.md rule
requires, plus the corrections the plan's own premises need after four weeks.

> **STATUS: ALL FIVE PHASES COMPLETE, AND THE ADDENDUM WITH THEM. The build is done and the phase 3 review is discharged in full (3 majors, 8 minors, nothing outstanding), so it PASSES under D252. `ROLL_GATE_ENABLED` now ships the gate INERT on all three products, which is what makes deploying it routine; what remains is not build work at all. Arming a product, and the `RITHMIC_CONTRACT_OVERRIDE` removal, are the operator's two one-word steps.**
> **LAST UPDATED:** 2026-08-18, after `bc58cb3` (the rollout flag) and D287. Phase 5 closed at
> `fd0016a` with D285; the settled-session bound at `9dfc58f` and the flag are both things
> found while closing, not phases.
>
> **DONE**
> - `e9da06d` spec plus **D278** in `docs/work-inventory.md`.
> - `5f262dc` RED. `tests/test_contract_state.py`, 17 guards, committed alone and
>   failing at collection on no `booksmart.core.contract_state`.
> - GREEN: `alembic/versions/0036_active_contract_state.py`, `ActiveContractModel` in
>   `core/models.py`, `core/contract_state.py`, three read-only properties on
>   `ActiveInstrumentProvider` (`exchange`, `contract_override`, `last_instrument`),
>   and the boot wiring in `main.py`.
> - Mutation pass: **17 applied, 16 killed, 1 removed as dead code.** M16 (an empty
>   volume read falls back to the bare product root) survived because the branch it
>   mutated is unreachable: the anchor row satisfies every predicate of the query that
>   follows it. The branch is now one expression with the reason written next to it,
>   rather than a guard nothing can pin. M17 was added because two guards had killed
>   nothing on the first pass; it kills both.
> - **The full suite caught one real failure and it was mine.**
>   `tests/test_core_postgres_migration.py::test_0005_covers_all_core_model_tables_not_already_migrated`
>   asserts that migration 0005 covers exactly the public-schema core models minus an
>   explicit exclusion set, so a new model with no migration fails it. `active_contract`
>   HAS a migration, 0036, so it joins that set for the same stated reason
>   `heatmap_columns` did for 0035: one comment and one entry, which is the precedent
>   already in the file. Nothing about the guard was loosened beyond the one table.
> - Verified: `1 failed, 5871 passed, 27 skipped` on the tree before the exclusion, then
>   `21 passed` on the two affected files after it; `ruff check src scripts tests alembic`
>   clean. **The two runs together cover the committed tree and no third run was made**,
>   which is stated rather than glossed: the only difference between the tree the full
>   suite read and the tree that was committed is one string added to a set literal
>   inside the failing test's own module, so a full re-run could only re-confirm 5871
>   results it had already produced. The next full run happens at the end of phase 2 and
>   covers both phases.
>
> - **Phase 2 RED, committed.** `tests/test_confirmed_contract.py` (13 guards) plus the
>   three inversions in `tests/test_active_instrument_bridge.py`
>   (`test_seed_mismatch_no_longer_triggers_a_roll`,
>   `test_an_actual_bridge_change_fires_nothing`,
>   `test_async_listener_is_not_scheduled_by_a_push`). **12 failed, 36 passed**, and the
>   reasons are the two the phase exists to fix: `no attribute 'commit_roll'`, and a
>   confirmed contract losing to the bridge cache (`'GCQ6:COMEX' == 'GCM6:COMEX'`) or
>   falling all the way to the calendar. The three guards that must NOT change already
>   pass: the override still beats the confirmed contract in both paths, and a provider
>   with no feed still resolves through env.
>
> - **Phase 2 GREEN, `1edb8f3`.** `_confirmed_contract` plus its tier in `_resolve_sync`
>   and `resolve_active_instrument_async`, `commit_roll(new, *, source)`,
>   `_on_feed_front_month_change` reduced to two log lines, the `main.py` comment that D9
>   falsified, and `set_feed`'s docstring, which still described the push as propagating
>   instrument-change events. 48/48 pass; ruff clean.
> - Phase 2 mutation pass: **12 applied, 12 killed**, file restored byte-identical. Two
>   weaknesses were found in the FIRST pass and both were mine:
>   - **P12 was a degenerate mutant.** Rewriting `try:` as `if True:` is a SyntaxError, so
>     the module stopped importing and all sixteen guards "killed" it, including guards
>     with nothing to do with listener failure. A mutant that breaks the import measures
>     nothing. Rewritten to let the listener's exception escape instead; it is now killed
>     by exactly one guard, which is the correct result.
>   - **`test_async_listener_is_not_scheduled_by_a_push` killed nothing.** It primed no
>     contract, so both of its pushes fell short of the branch that used to roll, and it
>     would have passed against a provider that still rolled on every push. Primed now,
>     and it kills P10.
>
> - **The phase-2 full suite found a cross-session collision, and it was a real defect
>   rather than a test that needed rewriting. Recorded as D280.** The other session landed
>   `fix(recorder): scope the capture to the active contract` (`8e1fd8f` red, `26058d8`
>   green) on top of my phase-2 red, and its
>   `test_a_mid_session_roll_invalidates_the_cached_scope` went red against my phase-2
>   green. Its own premise assertion names the collision: *"the push must move the provider
>   itself"*, which is exactly what D9 removes.
>   - **The defect is wider than that test.** The recorder's capture scope is a union built
>     off `provider.get_symbol()`. Before D8 an early flag flip made that union
>     `{incoming}` and dropped the outgoing month; after D8 the confirmed contract wins, so
>     the same flip leaves it `{outgoing}` and drops the **incoming** month. The 2026-08-14
>     ruling rejects both: over-capture is deletable, live rows on a contract that is
>     genuinely trading are not.
>   - **Fixed, not worked around.** `ActiveInstrumentProvider.bridge_front_month` exposes
>     the flag, which since D8 is unreachable through `get_symbol()`; `_contract_scope`
>     unions it in and keys its cache on `(date, flag)` instead of the date alone. The
>     other session's test then passes **unchanged**, premise assertion included.
>   - RED `00ba79e`, one new guard in the other session's file. Verified red at HEAD for the
>     stated reason: `assert 'ESZ6' == 'ESU6'` on the premise, because pre-D8 the flag
>     outranks the confirmed contract.
>   - Mutation pass: **7 applied, 7 killed**, both files restored byte-identical. Dropping
>     the flag from the union dies only to the new guard; forgetting the flag in the cache
>     key dies only to the other session's guard. Two separate behaviours, two separate
>     pins.
>
> - **Phases 1 and 2 verified together: `5885 passed, 27 skipped` in 462 s**, ruff clean
>   across `src scripts tests alembic`. That run covers the recorder fix below, and the
>   other session's `test_a_mid_session_roll_invalidates_the_cached_scope` passes in it
>   unedited.
>
> - **Phase 3 RED, `8c55694`.** `tests/test_roll_gate.py`, 19 guards, failing at
>   collection on no `booksmart.core.roll_gate`.
> - **Phase 3 GREEN, written and 22/22 passing, NOT yet committed.**
>   `core/roll_gate.py` (`crossover_confirmed` plus `RollGate`),
>   `ContractCalendar.contract_for_symbol`, an `ActiveInstrumentProvider.calendar`
>   property, and `CONTRACT_SOURCE_CROSSOVER` in `core/contract_state.py`.
> - **A twentieth guard was added before the mutation run rather than after it**, from
>   reading the mutant list rather than from the harness: every other gate test happened
>   to run with the confirmed contract sitting on the calendar's front month, so a gate
>   that consulted the calendar instead of the confirmed contract would have passed all
>   of them. `test_the_gate_fetches_the_contract_after_the_confirmed_one` primes `GCQ6`,
>   a month behind the calendar, and reads the fetch actually issued.
>
> - **D5's half of phase 3 written, red first, NOT yet committed.**
>   `tests/test_roll_gate_scheduling.py` (6 guards) against two new module-level
>   functions in `main.py`, `_roll_gate_due` and `_register_roll_gate_jobs`, plus the
>   nested `run_roll_gate_once` / `run_roll_gate_scheduled` and the startup catch-up.
>   Module-level and injected because that is how `_register_news_jobs` is made
>   testable here, and `tests/test_news_scheduling.py` is the precedent for the file
>   split. Two premises were checked rather than assumed, and one was false:
>   `maintain_daily_bars` runs ONLY in startup recovery and not on a cron, which does
>   not matter because the gate fetches its own daily bars from the bridge instead of
>   reading the bar tables; and `connect_market_feeds()` (`main.py:6084`) runs BEFORE
>   `run_startup_recovery()` (`:6178`), so the catch-up lands after the subscriptions
>   are up, not before them as first written. That is fine on the merits rather than by
>   luck: `commit_roll` fires the change listeners and `_on_instrument_change`
>   (`main.py:2589`) unseeds, resubscribes and resets the indicators exactly as it does
>   for a mid-session roll.
>
> - **Phase 3 mutation pass, re-run in full: 17 applied, 17 killed, SURVIVORS none**, both
>   files restored `identical=True`. Four survived the first pass and only one was noise:
>   - **R3, a test that passed for the wrong reason.** The today-exclusion guard also
>     returned False under the mutant, but through the session-count floor rather than
>     through exclusion. It needed a THIRD session, so that admitting today slides the
>     two-session window off a losing session and flips the answer.
>   - **R13, a branch first read as dead code and it is not.** The two awaited fetches sit
>     between reading `last_instrument` and calling `commit_roll`, so the startup catch-up
>     and the 21:15 cron can interleave there, both confirm the same crossover, and the
>     loser must not write a second row or fire a second round of change listeners. The
>     new guard drives that race from inside the fetcher, so the interleaving is
>     deterministic rather than timing-dependent.
>   - **R17 was an equivalent mutant hiding a real defect.** Reading the last year digit
>     rather than the first cannot be killed, because `build_symbol` emits exactly one
>     (`year % 10`, `contract_calendar.py:105-106`). The fix was not a test but a
>     tightening: the parser now requires exactly one digit, because a leading zero parsed
>     to a valid year and resolved "GCZ06" silently to the real Dec-2026 contract. That is
>     the silent-wrong-answer class the gate exists to prevent, so it is parametrized.
>   - **R14 was a false KILL caused by my own edit racing the harness**, not a missing
>     guard. Re-run correctly, it dies to
>     `test_the_fetch_window_covers_the_configured_lookback`. Written up in
>     `tasks/lessons.md`.
>
> - **`trace-to-request` run against the plan before committing, and it found two
>   deviations a defect review would not have.** Both applied:
>   - The cron was registered at **:20**; D5 says **21:15/22:15**. The plan is the design
>     authority and :20 bought nothing, so it reverts, in `_register_roll_gate_jobs` and in
>     all six scheduling guards.
>   - **D3 names `ROLL_CONFIRM_SESSIONS=2` and it was unimplemented**, existing only as a
>     constructor default. Now read at the construction site as a plain env var, because
>     that is the shape the other roll knobs already have (`RITHMIC_ROLL_DAYS`
>     `active_instrument.py:217`, `RITHMIC_CONTRACT_OVERRIDE` `:193`) and `config.py`
>     carries no `ROLL_` field to join. Bare `int()` with no guard, matching
>     `RITHMIC_ROLL_DAYS` exactly rather than inventing a more careful idiom here.
>   - Nothing else in phase 3 is missing, unasked or misread: D1, D2, D4, D5 and D10 each
>     trace to a hunk, and the three extensions past the plan (`contract_for_symbol`,
>     `CONTRACT_SOURCE_CROSSOVER`, `lookback_days`) are all load-bearing for D2 and D1.
> - Verified after the conformance fix: `tests/test_roll_gate.py` plus
>   `tests/test_roll_gate_scheduling.py` **32 passed**, `ruff check src scripts tests`
>   clean.
>
> - 🛑 **THE OTHER SESSION COMMITTED MY UNCOMMITTED `main.py` WORK, AND IT PUSHED A TREE
>   THAT CANNOT BOOT.** Found while scoping my own commits, not by any test.
>   - `7e8bdde feat(reseed): wire the lever into the market connect` is theirs, and
>     `git log -S"_register_roll_gate_jobs" -- src/booksmart/main.py` returns exactly that
>     commit. So all of D5's wiring, `_roll_gate_due`, `_register_roll_gate_jobs`,
>     `run_roll_gate_once`, `run_roll_gate_scheduled` and the startup catch-up, shipped
>     inside a commit about the book re-seed lever. This is the failure the working-tree
>     rule names: a path-scoped commit is scoped by PATH, and we were both editing
>     `main.py`.
>   - **The tree it pushed is broken at runtime.** `run_roll_gate_once` imports
>     `.core.roll_gate` as its first statement, `roll_gate.py` is untracked and absent
>     from `HEAD` (`git cat-file -e HEAD:src/booksmart/core/roll_gate.py` fails), and
>     `main.py:6269` awaits it unguarded straight after `run_startup_recovery()`. A boot
>     off `HEAD` raises `ModuleNotFoundError` after `ws_server.start()` and
>     `scheduler.start()` have already run. **No test catches this**, because module-level
>     import of `main` succeeds; only calling the coroutine fails.
>   - **Not deployed**, because `src/` is not a bind mount and no deploy has run since.
>   - **Fixed forward, not by rewriting history.** `7e8bdde` is already on `origin/main`,
>     so a rebase would rewrite a pushed commit belonging to another session. Committing
>     `roll_gate.py` repairs `HEAD` in the same act as landing phase 3.
>   - ⚠️ **A cost that cannot be repaired: `tests/test_roll_gate_scheduling.py` has no red
>     in git history.** Its green was committed first, by `7e8bdde`, before its test file
>     existed. The red WAS observed, by swapping `main.py` for its `HEAD` version and
>     running the file, which gave `ImportError: cannot import name
>     '_register_roll_gate_jobs' from 'booksmart.main'`; that observation now lives only in
>     this log, which is exactly the durability gap the red-before-green rule exists to
>     close. The commit message says so plainly rather than implying an ordering it does
>     not have.
>
> - **Phase 3 COMMITTED AND PUSHED**, four commits, `a7d9071..9a5311e`:
>   - `073e950` phase 3 green, which also repairs the un-bootable `HEAD` above.
>   - `cf54bbb` the six scheduling guards, with the missing-red note in its own message.
>   - `b1021d7` the two plan-conformance fixes, plus a prose double hyphen dropped from
>     the startup catch-up comment.
>   - `9a5311e` **D282** (the five phase 3 calls taken alone) and **D283** (the shared-tree
>     incident and the fix-forward call) in `docs/work-inventory.md`.
> - **Full suite green over the whole of phase 3: `5941 passed, 27 skipped` in 485 s**,
>   `ruff check src scripts tests` clean. That is 5,938 from the other session's last green
>   plus my 32, minus the 29 that were already counted, and no failure appeared in any
>   file either session was editing.
> - **One docstring claim was false and was corrected before the commit rather than
>   shipped.** `contract_for_symbol` explained the one-digit check with `"GCZ26"`, which is
>   refused anyway because no year satisfies `year % 10 == 26`. The check exists for the
>   leading zero, where `int("06")` is 6 and `"GCZ06"` resolves silently to the real
>   December 2026 contract. The parametrized guard already pinned the right case; only the
>   prose was wrong.
>
> - **Phase 4 RED, both halves, each committed alone.**
>   - `af278ff` D11. `tests/test_roll_broadcast.py`, 5 guards, failing at collection on no
>     `_broadcast_roll_hello` in `booksmart.main`. The subject is a module-level seam
>     rather than the listener itself, because `_on_instrument_change` is a closure inside
>     a 6,000-line `main()` that no test constructs; `_unseed_then_roll` was extracted from
>     that same closure for that same reason and records it in its own docstring
>     (`main.py:301`).
>   - `ae346a2` D12. Four guards in `tests/websocket/test_history_bars_large_trades.py`,
>     three of them failing on the resolver still being consulted. Both request forms are
>     pinned, because the initial load uses the end/limit form and the scroll-back uses the
>     `before` cursor, and a bypass on only one of them opens the chart on the wrong
>     contract and then pages correctly.
> - **Phase 4 D12 GREEN, `b951c71`.** `named` is read once and honoured by both forms; the
>   count form skips the anchor query as well as the resolver, since the anchor exists only
>   to hand the resolver a window that contains bars.
> - **D12 mutation pass: 6 applied, 6 killed, SURVIVORS none**, `server.py` restored
>   `identical=True` after every mutant. Two things worth carrying:
>   - **M4 found a real gap, not an equivalent mutant.** `str(named) if named else None`
>     against `... if named is not None else None` genuinely differ on
>     `{"instrument": ""}`, which is what a client sends when it initialises its contract
>     state before the first HELLO arrives: the falsy test gives it the resolver, the
>     `is not None` test gives it a blank chart. A fifth guard now pins the falsy reading.
>   - **Three anchors first reported `SKIPPED anchor matched 0 times` and none of them was
>     a wrong anchor.** The file is checked out CRLF, so every multi-line anchor written
>     with `\n` matched nothing while the three single-line ones matched fine. A skip that
>     looks like a mismatch is worth naming, because the harness reports it in the same
>     column as a genuine miss; it now prints the file's newline and translates.
>
> - **Phase 5's rehydrate half, RED `8bfddad` then GREEN `efc5d43`.** `useChartHistory` takes
>   the contract HELLO carries, names it on both `get_bars` forms, and treats a change to it
>   exactly as a product change. Taken out of order because it is the only remaining piece
>   that touches no file the phase 3 reviewer is holding.
>   - The red failed twice over: 7 of 8 new guards, plus `tsc -b` rejecting all sixteen
>     existing call sites with `Expected 3 arguments, but got 4`, which is this file's
>     equivalent of a collection error.
>   - **The hook waits for the contract rather than loading without one.** The alternative,
>     load now and reset when HELLO lands, costs a wasted 1440-bar query and a visible reset
>     on every page open, and paints the outgoing contract in between. Waiting costs one
>     round trip, and the rest of the UI already renders a placeholder while facts are null.
>   - **The timeframe effect depends on the contract too, and that is not decoration.** The
>     reset clears the daily buffer along with the minute buffer, so without it a 1D chart is
>     blank from the roll onward rather than merely stale.
>   - Mutation pass: **6 applied, 6 killed, SURVIVORS none**, file restored `identical=True`.
>     C6 adds the contract to the DAILY request and the suite refuses it, so the plan's
>     out-of-scope call on `daily_bars` is pinned rather than only written down.
>   - Verified: `tsc -b` clean, `eslint src` exit 0, and the whole frontend suite
>     **1526 passed across 135 files**.
>
> - **The phase 3 review is IN, SAVED and its three majors are FIXED.** Report at
>   `docs/roll-gate-phase3-review.md`, committed `2379295` before any of it was acted on,
>   against `b1021d7`; resolve a citation with `git show b1021d7:<path>` rather than by
>   opening the working copy, which has moved. Verdict **fix-first**: 3 major, 8 minor, no
>   blocker, so **phase 3 does not PASS** under D252's definition until they are closed.
>   - ⚠️ **The report could run nothing.** Its Bash tool returned empty output for every
>     command including a bare `echo`, so every mutation claim in it is by READING. All
>     three majors were therefore re-measured here before being acted on, and all three
>     mutants did survive all 32 guards exactly as claimed.
>   - ⚠️ **`2379295`'s own commit message says "two majors and eight minors" and the text
>     it committed has three.** The agent rewrote the report between the Read and the
>     `git add`, so the message describes the mid-write version. The commit is pushed; the
>     record is corrected here rather than by rewriting history.
>   - **MAJOR 1 fixed, `555915d` red then `5d9dc16` green.** The startup catch-up ran 47
>     lines before `bar_feed.connect()`, so every startup roll raised inside the listener's
>     resubscribe and left the bar feed on the rolled-off contract. Moved to after the
>     bar-feed block, which also closes the seed-concurrency minor.
>   - **MAJOR 2 fixed, `e3b8546`.** The union guard answered through the session-count
>     floor, so reading the session list off the candidate alone left all 32 green. Three
>     sessions now, and the same commit closes the `settled[-sessions:]` minor.
>   - **MAJOR 3 fixed, `7b87b0e`.** The fake carried one status for every symbol, so both
>     fetches always failed together and the None-versus-empty property was unpinned. A
>     per-symbol fake plus one guard parametrized over the throw and the unusable status.
>
> - **Phase 4 D11 GREEN, `4aa35eb` seam then `36eb25b` red and `a3dadad` wiring.** The
>   `_StubProvider` in the committed red test needed a `root_symbol`: `build_hello` asks
>   the provider for the contract directly and for the root a step away, through
>   `get_active_product`, so a stub carrying only the contract raises inside the builder.
>   Assertions unchanged.
>   - A second guard was needed and it is not padding: the five original guards all drive
>     `_broadcast_roll_hello` directly, so every one stays green against a listener that
>     never calls it. The new guard reads `main()`'s source and asserts the call is present
>     AND after the resets. Mutation: moving it ahead of them kills it.
>   - ⚠️ **The first attempt at that mutation reported six passed and read as a survivor.**
>     `main.py` is CRLF, so a PowerShell anchor written with `\n` matched nothing and the
>     file was rewritten unchanged. Same trap as the D12 anchors, one file over.
>
> - **All EIGHT of the review's minors are closed, `701fc53` red then `4e667be` green,
>   plus `3e71e37`.** So the review's verdict is discharged in full: no blocker, no major
>   and no minor outstanding, which is what D252 defines a PASS as.
>   - Two of the eight were behaviour and got guards. The **short-read check** refuses a
>     fetch whose bar count disagrees with the bridge's own, in either direction; the
>     premise was verified rather than assumed, because `historical.py:260` also writes a
>     `bar_count` and had it been the normal path the check would have been dead code. It
>     is only the timeout-fabricated status, which `_USABLE_STATUSES` already rejects.
>   - **`lookback_days` now derives from `sessions`** at three calendar days each, so
>     `ROLL_CONFIRM_SESSIONS=8` no longer disables the gate silently against a fixed
>     ten-day window. The floor stays, so nothing narrows.
>   - The other six are text and shape: the `int()` moved inside its `try`, the
>     `rolled is None` comment corrected to stop claiming it protects the change listeners
>     (`commit_roll` short-circuits at `active_instrument.py:445-447` and returns before
>     `_fire_change_listeners_sync`), the two test docstrings that repeated that claim,
>     `_status_of` inlined with its `Any` import removed as an orphan, and the two DST
>     switchover days given the cases the file's own docstring claims.
>   - Mutation: **13 applied, 13 killed** on `roll_gate.py`, **1 applied, 1 killed** on the
>     DST boundary, every file restored byte-identical. The pass exposed a guard that was
>     already weak before this change: `test_the_fetch_window_covers_the_configured_lookback`
>     asked for ten days, which is also the old constant default, so it could not tell a
>     configured window from an ignored one. Strengthened to thirty in `3e71e37`.
> - **`D284` in `docs/work-inventory.md`, `95e8a68`**, carrying the four calls taken alone
>   and the two causes ruled out.
> - **`trace-to-request` against the plan found a genuine Missing item and it is now
>   built:** phase 5's per-contract overlay re-init, `ad538b2` red then `0d63ec9` green.
>   The defect review could not have found it, which is the split that skill exists for:
>   nothing in the hook is incorrect, it simply never implemented a request nobody traced.
>   `useOverlayData` keyed its subscription effect on the product alone and
>   `resetOverlayData` runs only in that effect's cleanup, so a roll left every ring
>   holding the retired contract's events; the hydrate cannot repair that, because
>   `runOverlayHydrate` EXTENDS coverage and `hydratedOldest` is a closure variable the
>   roll never resets. Two mutants, two killed. Counts: **2 Missing (this one, now closed,
>   and D13 below), 0 Unasked, 0 Misread**, with two judgement calls labelled as such (the
>   short-read check reads the plan's history-plant risk line as asking for it, and the
>   daily branch stays contract-free because the plan does not address daily).
> - **Full suite green apart from the handed-over failure: `1 failed, 5965 passed, 27
>   skipped in 445.80s`**, the one failure being
>   `tests/feeds/test_book_reseed.py::test_wait_starts_only_after_drain_goes_live`, which
>   is the other session's and is diagnosed with its patch under OPEN below. 5961 to 5965
>   is exactly the four guards added here. `tsc -b` exit 0.
>
> - **D13's roll marker is built, which closes phase 5 and the sprint.** Backend `20ea21a`
>   red (11 guards across three files) then `1b7bc19` green; frontend `eeffbbe` red then
>   `fd0016a` green. Recorded as **D285**.
>   - **The epoch is the server's, held on the provider, stamped BEFORE the change
>     listeners run**, and the ordering is the whole of it: `roll_gate.py:167` calls
>     `commit_roll`, which reaches `_fire_change_listeners_sync` at
>     `active_instrument.py:460`, and the row is not written until `roll_gate.py:181`. D11
>     broadcasts the fresh HELLO from one of those listeners, so an epoch read from the
>     store at HELLO time would announce this roll carrying the PREVIOUS roll's stamp. The
>     second constraint is that `build_hello` is synchronous and cannot reach the store at
>     all. Both are written into the code, because the obvious simplification is exactly to
>     read the store.
>   - **The seed carries a stamp only for a persisted `CONTRACT_SOURCE_CROSSOVER` row.**
>     The other three sources are boot deciding where to START and their `confirmed_at` is
>     the moment the seed ran, so passing them on draws a line on every fresh deploy at a
>     time nothing happened.
>   - Frontend: `overlays/rollMarker.ts` registered FIRST (registration order is z-order at
>     `ChartEngine.ts:1158`, and the marker is background context), culled against the plot
>     bounds because `tsToFracIndex` extrapolates rather than returning a sentinel, and
>     captioned `ROLL` because an unlabelled vertical line is the same primitive as the
>     Locate flash. The epoch lives on `ChartController` and SURVIVES `resetForProduct`,
>     since the roll is exactly when that reset fires.
>   - `parseProductFacts` reads `roll_epoch` leniently and it is NOT in the required set: an
>     older server omits the key, and failing the whole product block would take tick size
>     and sessions down over a chart marker.
>   - Mutation: **26 applied, 26 killed** (11 backend, 15 frontend), every file restored
>     byte-identical. **Two guards were passing for the wrong reason and both were
>     rewritten.** The re-confirmation guard's two `commit_roll` calls landed microseconds
>     apart and this host's clock resolution is 15.625 ms, so a version that DOES re-stamp
>     returned the identical value; it now freezes the clock and moves it a day, which is
>     the interval the gate runs at. The null-epoch guard had bars at 100/200/300, where a
>     `null` coerces to 0 in `tsToFracIndex`'s arithmetic and the plot-bound cull swallows
>     it, so the null check was doing nothing; the window now starts at epoch 0, where a
>     coerced 0 lands INSIDE the plot.
>   - `npx tsc -b` exit 0, `npx eslint src` exit 0, frontend suite `1539 passed (136 files)`.
>
> - **A roll-safety defect found while closing the sprint, fixed under the autonomous-fix
>   ruling.** `7940915` red, `9dfc58f` green, recorded as **D286**. D4 excludes today's bar
>   with `d < today`, which is the same question as "the session is over" only if the bar's
>   date is its trade date, and nothing establishes that: `Ssboe = response.Marker`
>   (`HistoryPlantClient.cs:358`) is copied straight through by `historical.py:92` and the
>   proto documents no meaning for it on a daily bar. Under the other ordinary reading, the
>   session-open instant, which is the CME shape, a bar carries the date BEFORE its trade
>   date and the startup catch-up counts a session hours old as settled. Red on
>   `assert 'GCZ6:COMEX' is None`: the gate rolled off a partial session where the candidate
>   led at the open, which is the case D4's own docstring describes.
>   - **The convention was not measured and the fix does not need it.** `_daily_volume` now
>     drops any bar whose stamp is under `_SETTLED_AFTER_HOURS = 24` old, a bound that holds
>     under either reading and under any where the stamp falls inside the session it names.
>     The 24 is measured, not assumed: production `public.minute_bars` for GC over nine days
>     breaks 61 minutes at 21:00 UTC every weekday and from Fri 21:00 to Sun 22:01, so the
>     trading day runs 22:00 to 21:00 UTC and is 23 hours.
>   - **Two things deliberately unchanged.** `crossover_confirmed` keeps `d < today`, so the
>     new bound sits in front of it and the two are independent. The short-read check still
>     reads `len(bars)` as delivered: filtering ahead of it would make every fetch inside a
>     live session look short.
>   - Mutation: **7 applied, 7 killed**, file restored byte-identical. The controls are what
>     shape the fix, so they are named: one guard sits at exactly 24 hours, so the fix cannot
>     be "drop the newest bar", and one announces three bars and delivers three with one too
>     fresh, so the fix cannot filter ahead of the count check.
>
> **NEXT**
> - ✅ **THE ADDENDUM IS DONE. `ROLL_GATE_ENABLED` is built, red `4e4ecfa` and green
>   `bc58cb3`, recorded as D287.** Nine mutants applied, nine killed, all three files restored
>   byte-identical: eight die to the AST guard alone and the default flip dies only to the
>   `Settings` field guard, which is the one thing the AST cannot see. `ruff check src scripts
>   tests alembic` clean. All three services read `"false"`, so the gate now ships inert.
>   **The spec that stood here is kept below, because it is the argument for the call and not
>   a work list.**
> - ▶ **ADDENDUM, opened 2026-08-18 after the sprint closed: `ROLL_GATE_ENABLED`, a
>   per-product rollout flag, default OFF.** The sprint is built and reviewed; what this adds
>   is the lever that decides WHEN it goes live, and the reason it is being added now is that
>   without it the roll gate cannot be deployed at all without also arming it.
>   - **Why it is mine to decide.** `tasks/book-persistence-plan.md`'s C3 step 12 is a deploy
>     of an unrelated feature off the same tree, and it is currently an operator item for one
>     stated reason: the deploy would carry this gate live and unflagged on all three
>     products. That block considered exactly this flag and rejected it, on the grounds that
>     it would mean *"editing another owner's work mid-review"*. That reason has expired: the
>     review is discharged, phases 4 and 5 are closed, and both roll-safety candidates it
>     named are fixed (the `bar_count` check at D284, the forming session at D286). What is
>     left is a coding decision on my own surface.
>   - **Why a flag rather than waiting.** It is the pattern this repo already uses twice for
>     this exact hazard, `HEATMAP_STORE_ENABLED` and `BOOK_RESEED_ENABLED`, both staged in
>     `docker-compose.yml` per service because all three products share one `.env.prod` and
>     it cannot express a one-product rollout. `tests/test_compose_rollout_flags.py` already
>     pins the declaration and gains a third flag. It also strictly REDUCES how active the
>     tree is on deploy, which is the direction the standing flag-before-shipping rule wants.
>   - **The shape, and the four calls inside it.** The `Settings` default is `False`, not
>     `True`, so a product with no compose line stays inert; that is the opposite of
>     `book_reseed_enabled` and deliberate, because the failure here moves a live traded
>     contract. The guard goes at the top of `run_roll_gate_once` in `main.py` rather than
>     inside `RollGate.run`, so one check covers both the startup catch-up and the two crons
>     and no existing `RollGate` construction changes. It is pinned on the AST, following
>     `tests/feeds/test_book_reseed_wiring.py::test_process_feed_sets_the_drain_first`, since
>     the function is a closure inside a `main()` no test constructs. And `RollGate` itself is
>     left alone, so the 42 guards in `tests/test_roll_gate.py` neither move nor weaken.
>   - Steps: red on the compose declaration and the AST guard, committed alone; green as the
>     `Settings` field, the `main.py` guard and the three compose lines; then a mutation
>     round on the guard; then `Dnnn` and the pointer into the persistence plan's `NEXT`.
> - **After it: the deploy is routine and mine, and ARMING is the operator's.** `deploy.ps1`
>   is no longer a blocked probe (operator ruling 2026-08-16), and with the flag off on all
>   three services the deploy no longer changes roll behaviour anywhere. Turning
>   `ROLL_GATE_ENABLED` to `"true"` on a product is the separate one-word step, and it is the
>   operator's, because it lets the gate move the traded contract on ES and NQ, which carry
>   no `RITHMIC_CONTRACT_OVERRIDE` pin. D278's correction records that as the arm decision.
>   GC stays inert either way while D10 keeps its override ahead of the gate.
> - **NOT mine, and it is the operator's other one-word step:** removing
>   `RITHMIC_CONTRACT_OVERRIDE` after the first proven boot.
> - Do not edit `src/` or `tests/` while a suite is running: two sessions share this tree
>   and a torn read reads exactly like a flake.
> - ⚠️ **The other session is active in `src/booksmart/recorder/capture.py` and
>   `tests/test_recorder_contract_scope.py`.** D280 edits both. If a conflict appears,
>   theirs is the recorder's design and mine is only the flag term plus the cache key.
>
> **DECIDED**
> - **Why this is being built now at all, when the implementation order files it under
>   tier 6, "deliberately not scheduled".** That tier names one trigger for this item and
>   only this item: *"it should be pulled forward if the frontend chain runs long."* The
>   frontend chain closed at `0b3ffa4`; tier 4 is closed to its C2 operator tail; tier 5's
>   one actionable item is in flight in the other session and the rest of that tier is
>   operator-blocked. So the trigger is met and this is the only unblocked, unclaimed work
>   left. It is also the only item anywhere in the order with a DATE on it: ES and NQ hit
>   the same premature-roll exposure in mid-September, which is about three and a half
>   weeks out. Recorded as **D278**.
> - **The backend lands INERT ON GC, and that is what makes it safe to build alone.** D10
>   gives `RITHMIC_CONTRACT_OVERRIDE` absolute precedence over the gate, and the GC service
>   is running with `RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX` right now, measured from the
>   container rather than read from `.env.prod`. So phases 1 to 3 cannot move a live
>   contract while that pin stands, no matter what the gate concludes. **Removing the pin
>   is the operator's one-word step and is not part of this task**, per the standing
>   no-shadow-launch flag on anything that makes the system more active.
>   ⚠️ **ES AND NQ HAVE NO PIN, measured the same day across all three containers rather
>   than one, and D278 is corrected for it.** `RITHMIC_CONTRACT_OVERRIDE` is set only on
>   `booksmart-booksmart-1`; `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`
>   return nothing. So on the two products carrying the September deadline the gate is
>   armed by the deploy itself, with no operator word in front of it. That is the sprint
>   working as intended rather than a defect, and it does not change one line of what is
>   built here, because this task commits and never deploys. What it changes is the close:
>   the deploy cannot be described as covered by a pin, because only one product has one.
> - **Migration number is 0036, not the plan's 0023.** Head is `0035_heatmap_columns.py`
>   (`down_revision = "0034"`), and the `0023` slot the plan reserved has been
>   `0023_signal_attempt_error_message.py` for weeks. Nothing else about D6 moves.
> - **Commit per phase, deploy never.** The plan's "1 to 3 land as ONE backend unit" is a
>   DEPLOY constraint, not a commit constraint: the three are inert separately but only
>   coherent together. Red-first per phase, and no `deploy.ps1` run in this task.
>   ⚠️ **And phase 1 alone is the one combination that is worse than not shipping.**
>   Without an override it pins the contract to the persisted row from the second boot
>   onward, and phase 3 is the only thing that can ever move that row. Shipped alone it
>   would freeze the product on whatever contract the tape last showed. The pin covers GC
>   and covers neither ES nor NQ, which is the bullet above; the ordering constraint is
>   therefore a hard deploy gate rather than decoration, and it is what this task honours
>   by building all of 1 to 3 before anything ships.
> - **Recorded volume reads the LIVE tape only, and reads one session rather than the
>   whole window.** Neither is in the plan and both change the answer, so both are here.
>   A history replay writes bars for whichever contract was active when the replay ran
>   and one runs on every startup, so a history row is evidence about the replay. And a
>   window that spans a roll is owned by the contract that just died, because it held
>   the volume for most of the window: summing across it hands back exactly the contract
>   this sprint exists to stop following. The window therefore starts one day before the
>   newest LIVE bar rather than one day before now, so a weekend or an outage shortens
>   nothing.
>
> - **The review's minors that offered a choice, and which side was taken.** Both are
>   coding decisions, so they were taken rather than surfaced.
>   - **The short-read check goes IN rather than the docstring's truncation clause coming
>     out.** The review offers either. The clause is inert as written, because the bridge
>     only stamps `truncated` at the 5000/10000 server cap and a ten-day daily fetch
>     returns about seven bars. But the short read it describes is real at this call site:
>     `_fetch_once` waits a fixed 0.2 s for bars still in flight when the status lands, and
>     a lost tail drops the NEWEST dates, which are exactly the ones the comparison reads.
>     The asymmetry decides it. A false None costs one day's delay on a decision that
>     already demands two settled sessions; a false confirm moves the product. And the
>     check is exact rather than heuristic, because the bridge already publishes
>     `bar_count` and Python already carries it through untouched.
>   - **The lookback is derived from the session count rather than the floor being made to
>     log.** `ROLL_CONFIRM_SESSIONS=8` against a fixed ten-day window makes
>     `len(settled) < sessions` true forever, so the gate silently stops being able to
>     roll: a documented knob at a plausible value disables the thing it configures.
>     Deriving fixes it; a log only makes the breakage visible.
>
> **OPEN**
> - **What `Ssboe` actually means on a daily bar. Nothing waits on it**, because D286's
>   bound holds under either reading; it is carried here so the next session does not
>   re-derive the ambiguity from scratch, and because knowing it would let the bound come
>   down from 24 hours if that lag ever costs something.
>   - **The command**, from PowerShell so no path is rewritten, against a symbol with known
>     recent volume:
>     ```
>     docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "..."
>     ```
>     calling `HistoricalBarFetcher.fetch_minute_bars(..., bar_kind='daily')` over the last
>     three days and printing each `bar.timestamp` in UTC. If the stamps land at 22:00 UTC
>     the marker is the session open and a bar's date is the day BEFORE its trade date; if
>     they land at midnight UTC it is the trade date.
>   - **The condition for running it, and it is why it was not run.** A daily fetch is a
>     history-plant login, the plant allows ONE session, so it evicts the live bar feed for
>     2 to 6 RTH minutes. Run it outside RTH. It was declined at 12:32 UTC on a Tuesday,
>     which is 08:32 ET.
>   - `public.daily_bars` offers no free answer: it is EMPTY. `maintain_daily_bars` runs
>     only in startup recovery and has never written a row.
> - Otherwise none inside this task. The one decision that is the operator's is the
>   override removal, and it is stated above rather than carried as an open item, because
>   nothing here waits on it.
> - 🛑 **NOT MINE, and raised here because it exists nowhere else: the other session's
>   `tests/feeds/test_book_reseed.py::test_wait_starts_only_after_drain_goes_live` is red
>   under load and the CODE IS CORRECT. Diagnosed in full and deliberately unapplied.**
>   Found by the phase-4 full suite, `1 failed, 5961 passed, 27 skipped in 449.23s`. It
>   is disjoint from everything in this task: `git diff --stat ce3a441..HEAD` shows no
>   commit of mine touching `feeds/book_reseed.py` or its test, and the module was added
>   by the other session's own `ce3a441`.
>   🔎 **Root cause, and it is sharper than "a timing test".** The guard asserts
>   `published_at - live_at >= WAIT_S` with `WAIT_S = 0.05`, over two `time.monotonic()`
>   samples. `time.get_clock_info("monotonic").resolution` on this host is **0.015625**,
>   so that difference is quantised to multiples of 15.625 ms and **0.05 is not on the
>   grid**: the two achievable values either side are 0.046875 and 0.0625. Both observed
>   failures read exactly `0.047`, and every timestamp printed lands on a 1/64 boundary
>   (`.734375`, `.78125`, `.09375`, `.140625`). So the assertion is a coin flip by
>   construction rather than a flake, which is why it survived the author's own run.
>   Measured: alone **5 of 5 pass**, whole file **2 of 3 fail**, full suite fails. The
>   load dependence is the second half of the same cause, since CPython fires a timer up
>   to one clock resolution early (`BaseEventLoop._run_once` compares against
>   `self.time() + self._clock_resolution`).
>   🔑 **`book_reseed.py` needs no change.** `ensure_book_seeded` awaits `drain_live` and
>   only then sleeps (`:67-68`), which is the order the guard exists to pin.
>   ✅ **The exact change, so the decision is one word.** In the test, after
>   `published_at = nats.published[0][2]`:
>   ```python
>   # asyncio fires a timer up to one clock resolution early, and on this host
>   # that resolution is 15.625 ms against a 50 ms wait, so the difference can
>   # only be 0.046875 or 0.0625. The mutant this kills, sleeping BEFORE awaiting
>   # the drain, publishes at live_at + ~0, so one tick of slack cannot admit it.
>   slack = time.get_clock_info("monotonic").resolution
>   assert published_at - live_at >= WAIT_S - slack
>   ```
>   ⛔ **Why it is unapplied rather than fixed.** Two rules, either one sufficient. The
>   STOP condition *a test was already failing before your changes started* fires and
>   outranks the autonomous-fix ruling by its own terms. And the file is the other
>   session's live sprint surface, committed two commits before mine; D283 is the record
>   of what cross-session editing on this shared tree costs, and a path-scoped commit
>   takes their working-tree content whatever my `Edit` wrote.

---

## 1. What the plan says that is no longer true

Three premises, all re-measured on 2026-08-18. None of them touches a design decision;
all three would waste a step if followed literally.

| The plan says | Measured today | Consequence |
|---|---|---|
| The mitigation in place is `RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX` (`:8`) | `RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX` on `booksmart-booksmart-1` | The Aug pin was itself the bug once GCQ6 expired and left GC dark for four days; it was repointed to December. The override tier is unchanged and D10 still holds |
| Migration `0023_active_contract_state.py` (D6, and the primary-files list) | Head is `0035`; `0023` is `0023_signal_attempt_error_message.py` | The new migration is **0036**, `down_revision = "0035"` |
| The context is GCV6 flagged over GCQ6 (`:3-6`) | That specific event is long past | The DESIGN is unaffected: it never depended on which pair collided. What carries the urgency now is ES and NQ in mid-September |

Everything else in the plan was checked against the tree and stands. `ContractCalendar`
is at `core/contract_calendar.py:65` and `get_next_contract` at `:356` (D2).
`ActiveInstrumentProvider._resolve_sync` has the five tiers D8 modifies
(`core/active_instrument.py:409-427`), `check_for_roll` is at `:370`,
`_on_feed_front_month_change` at `:443`, and `_last_instrument` is the field D8 repoints.
`commit_roll` does not exist, which is what D9 adds. None of
`core/contract_state.py`, `core/roll_gate.py` or
`frontend/src/features/chart/overlays/rollMarker.ts` exists.

## 2. The five phases, each with the check that closes it

Each phase is red first, in its own commit, then green in a second commit, then a
mutation pass on every guard the phase adds.

1. **Persistence and boot adoption.** Migration 0036 `active_contract`;
   `ActiveContractModel` in `core/models.py`; `core/contract_state.py` as the store; the
   boot seed order **override then persisted then recorded-max-volume then
   async-resolve**. Closes when the seed order is pinned by a test per tier, including
   the one that matters: a persisted row is ignored while an override is set.
2. **Provider gating.** The persisted contract becomes the authoritative answer below the
   override and above the bridge cache, in both `_resolve_sync` and the async path; roll
   firing is stripped out of `_on_feed_front_month_change`, which keeps logging;
   `commit_roll(new, *, source)` becomes the only live-mode transition. Closes when the
   existing push-to-roll assertions in `tests/test_active_instrument_bridge.py` have been
   rewritten to assert the opposite, which the plan's risk list says in terms is intended.
3. **The gate.** `core/roll_gate.py`: candidate from the calendar, both contracts' daily
   volume fetched on demand, strictly-greater in each of the last two complete settled
   sessions, wired to a DST-guarded daily cron plus one startup catch-up, live mode only.
   Closes when a single down-session is shown to break the confirmation, because that is
   the property D3 exists for and a two-session counter is easy to write without it.
4. **The roll broadcast.** A fresh HELLO on `_on_instrument_change`; `get_bars` honours an
   explicit `instrument`. Closes when a `get_bars` naming a contract returns that
   contract's bars rather than the active one; the plan marks this load-bearing and says
   do not descope it, because `BARS_lookback_hours=16` is under two sessions and the heal
   window would otherwise re-stitch the new contract's live bars onto the old one's
   history.
5. **The chart.** `useChartHistory` requests the confirmed contract and rehydrates on a
   contract change; the roll marker overlay. Closes on `npx tsc -b` and `npx vitest run`,
   never on `npm run build`, which writes straight into the live caddy mount.

## 3. Blast radius, and the one thing that is not mine

`core/models.py`, `core/active_instrument.py`, `core/contract_state.py` (new),
`core/roll_gate.py` (new), `alembic/versions/0036_active_contract_state.py` (new),
`main.py`, `websocket/server.py`, and the chart feature directory.

The migration is additive: one new table, no column dropped and no existing row touched,
so it is reversible by `DROP TABLE`. It is NOT applied to production by this task.

**What is not mine:** removing `RITHMIC_CONTRACT_OVERRIDE`. That is the step that lets
the gate decide anything at all, it makes the system more active on the live path, and
the plan's own first-deploy risk says to keep the pin through the first boot and remove
it only once the seed is proven. Everything up to it is built here.
