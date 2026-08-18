# The volume-crossover roll gate: build log

Executing `docs/gc-roll-volume-crossover-plan-2026-07-23.md`. That document is the design
authority and is not re-argued here; this file is the progress log the AGENTS.md rule
requires, plus the corrections the plan's own premises need after four weeks.

> **STATUS: PHASE 1 COMMITTED. PHASE 2 GREEN, plus a recorder fix its own suite forced. Phases 3 to 5 not started.**
> **LAST UPDATED:** 2026-08-18, after the recorder contract-scope mutation pass.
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
> **NEXT**
> - Phase 3, `core/roll_gate.py`, red first. Two units, and the split is what makes D3 and
>   D4 testable without a bridge, a database or a clock:
>   `crossover_confirmed(confirmed, candidate, *, today, sessions=2)` as a pure function
>   over two `{trade_date: volume}` maps, and `RollGate(provider, *, store, fetcher,
>   sessions, lookback_days)` around it.
> - Facts already measured for it, so phase 3 does not re-derive them:
>   `fetcher.fetch_minute_bars(symbol=, exchange=, start_utc=, end_utc=, timeout_s=,
>   bar_kind="daily")` is the call (`backfill/orchestrator.py:520-537`), `bar.timestamp
>   .date()` is the trade date and `bar.volume` the volume (`:339-346`), and the failure
>   test is `status.get("status") not in {"complete", "empty"}` (`:323`).
> - ⚠️ **One gap found that the plan does not mention.** D2 says the candidate is
>   `calendar.get_next_contract(confirmed)`, but that method takes a `FuturesContract` and
>   the calendar exposes no symbol parser, so the confirmed SYMBOL cannot be passed to it.
>   Resolve the candidate by matching the confirmed symbol inside `get_contract_chain`
>   rather than by constructing a `FuturesContract` from its dates. The provider also has
>   no public `calendar` accessor yet.
> - Phase 3's guard list is drafted and is NOT yet in the tree: the pure
>   `crossover_confirmed` function (8 guards) and the `RollGate` (8 guards), with the
>   candidate coming from `calendar.get_next_contract(confirmed)` and a DST-guarded daily
>   cron at 21:15/22:15 UTC mirroring the OI cron at `main.py:4339`.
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
> **OPEN**
> - none inside this task. The one decision that is the operator's is the override
>   removal, and it is stated above rather than carried as an open item, because nothing
>   here waits on it.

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
