# The regime chip on the order book card: an unstaled magnitude, the shift in ticks, and the dwell

**Owner of the design:** this file. **Implementer:** Opus 5 at `high` effort.
**Planner:** Opus 5 at `max`; finalized under Fable 5 on 2026-09-01 after a mid-session
`/model` switch, with the same standing model-routing rule in force both sides of it: the
planning session must not touch `src/`, `frontend/src/` or write a test. Every line of code
below is therefore folded into this plan for the implementer to apply. If you are the
implementer, you design nothing: §3 is closed, §6 is the diff, §7 is the mutation matrix.

---

## STATUS

- **STATUS:** **CLOSED.** C1 to C8 implemented, all gates green, pushed. All six OPEN items are
  adjudicated as of 2026-09-02 and recorded as **D499**; the two that need code are handed to
  `tasks/cob-regime-followups-2026-09-02.md`, which is where work continues. The plan stays closed
  to design changes. §3 was NOT reopened: item 5 asked for it and was rejected on a measurement,
  and §3.3 carries an appended correction rather than an edited claim.
- **LAST UPDATED:** 2026-09-02
- **DONE:**
  - Investigation complete and measured (previous session, this task file's §2 carries the
    findings). 441 production transitions read from `public.liquidity_regimes`, GCZ6, 7 days.
  - The market-dynamics half is committed: `docs/market-dynamics-ledger.md` §1.5 carries the
    dwell distribution and the confidence-saturation measurement.
  - Two design questions put to the operator and answered. See DECIDED.
  - `9cb13701`: this plan, the D490 row in `docs/work-inventory.md`, the rulings section in
    `tasks/operator-rulings.md`, and the ledger append. Gates at that sha:
    `vale_changed.py` 0 on changed lines, `check_doc_paths.py` 0 unresolved on this file.
    No `src/` or `frontend/src/` path is touched, so nothing is deployable yet.
  - `6348b613`: both §11 items closed, and the D490 row extended with the §11.2 measurement.
    Gates at that sha: `vale_changed.py` 0 on changed lines, `check_doc_paths.py` 0 unresolved
    on this file.
  - Caption wording signed off by the operator, unchanged (§11.1).
  - §11.2 measured and closed: nothing branches on `get_summary()`'s hardcoded
    `signal_horizon`, so §6.4 stays in this batch as a one-line fix. The same trace found that
    the constant IS rendered into the liquidity specialist's prompt, and that C4's new fields
    cost the specialist cache nothing. Both are written up in §11.2.
  - `907259fc`: finalized 2026-09-01. Gates at that sha: `vale_changed.py` 0 on changed lines
    (761 suppressed as pre-existing), `check_doc_paths.py` 0 unresolved. §3.7 added—the trader-facing
    reading guide the operator asked for, recorded so the §6.3 strings serve one story; DE-46
    and DE-47 written into `docs/work-inventory.md`'s DEFERRED EVALUATIONS table, closing the
    open D373 breach in §10.2/§10.3, which until then said "with a row" while no row existed;
    header amended to record the Fable 5 finalization. A post-final addendum (sha in this
    file's own git log) adds the implementer-effort line to §9: `xhigh` for C2 and C8,
    `high` for the rest.
  - Implementation baseline measured before the first edit: `PYTHONPATH=src python -m pytest
    tests -q` -> **7304 passed, 27 skipped** in 637.55s, and `ruff check --no-cache src scripts
    tests` -> `All checks passed!`. No pre-existing failure, so the STOP condition on an already
    red suite does not fire.
  - **C1** (sha in this file's git log): the red test
    `TestRegimeConfidence::test_confidence_rewritten_when_label_holds`. Fails for the stated
    reason—`assert 0.7 == 1.0`, the magnitude latched at the transition while the label held
    across a second evaluation with a larger shift.
  - **C2** (sha in this file's git log): the hoist in §6.1(e), confidence only. The in-branch
    write is deleted, so the two do not accumulate. Gates: `PYTHONPATH=src python -m pytest
    tests -q` -> **7305 passed, 27 skipped** in 583.97s (one more than the 7304 baseline, which
    is C1 turning green), `ruff check --no-cache src scripts tests` -> `All checks passed!`.
    Frontend untouched, but its baseline was measured the same night: `npx tsc -b` exit 0 and
    `npx vitest run` 188 files / 2445 tests passed.
    Mutations, applied through `Edit` and reverted through `Edit` rather than `git checkout`,
    because HEAD held the test and not the fix:
    - **M1** put `self._regime_confidence = confidence` back inside the `if` branch ->
      `test_confidence_rewritten_when_label_holds` FAILED. Killed.
    - **M1b** (§7's "a new guard can unpin an old one" check) `confidence = 0.0` in place of the
      clamp -> the pre-existing `test_confidence_set_after_regime_change` FAILED, along with two
      others. So C2 did not unpin the guard at `tests/test_liquidity_indicator.py:1314`.
    - Restored diff re-read with `git diff` before committing: exactly the hoist, nothing else.
- **C2 COUNCIL, OPUS LEG: REPORTED.** `docs/cob-regime-c2-council-opus.md`, committed at the sha
  in this file's git log. **APPROVE WITH FIXES — 0 blockers, 1 major, 3 minors**, from 16
  hypotheses of which 10 were refuted. It ran five mutations, applied and reverted through
  `Edit`, and confirmed the revert three ways. Full suite 7257 passed at its selection,
  `ruff --no-cache` clean. **Ten refutations worth not re-deriving:** the pairing invariant holds
  under exhaustive case analysis and under concurrency (there is no `await` in the write window
  and no thread offload anywhere in the liquidity package); no consumer applies a threshold, as
  there is no `if regime_confidence > x` anywhere in `src/`; `public.liquidity_regimes.confidence`
  is bit-for-bit unaffected because the event carries the local, so **no deploy boundary in that
  column**; and the §11.2 cache claim holds by a *stronger* argument than the plan's, since
  `_update_imbalance` runs unconditionally on the line immediately before the throttled
  `_detect_regime`, so the confidence can never be the sole digest-changer.
  - ⚠️ **The MAJOR lands on C3, not on C2, and it is the reason C3's drafted arms were wrong.**
    Mutation **S1** (`avg_shift` -> `max_shift` in the UPTREND confidence arm, one change)
    **SURVIVES** the whole file, because every `TestRegimeConfidence` arm uses symmetric skews,
    where `avg_shift == max_shift` identically. §7's **M2** does not catch it: M2 as written
    ("write `max_shift, "max"` instead of `avg_shift, "avg"`") targets the tuple **C3 adds**, not
    the confidence line, and it is a two-change mutant killed by the cheaper half, the basis
    string. So after C3 the UPTREND arm would hold two expressions reading `avg_shift`, one
    pinned and one not.
    **Arithmetic re-derived here before acting on it** (`git show 7738a156:...`, config
    `regime_trend_shift=3.0`): bid_shift 3.1 / ask_shift 4.5 -> UPTREND, `avg_shift` 3.8,
    `min(1.0, 3.8/5.0)` = **0.76**, against the mutant's `4.5/5.0` = **0.90**. Confirmed.
  - **Minors, and what is being done about each.** **S2**, the new write hoisted one line *above*
    the clamp, SURVIVES: it would ship an unrounded, uncapped `0.7333...` into the prompt, and it
    is the most realistic variant of this exact commit. **M4**, dropping the `max(0.1, ...)`
    floor, SURVIVES: the floor is unreachable at the shipped config, where every arm's minimum is
    at least 0.3. The third minor is analytic and needs no code—a held label's confidence
    oscillates between two producers, which is a pre-existing shape that C2 made visible by
    unfreezing the value, and which C3/C4's `shift_ticks` and `shift_basis` are exactly what
    explains on the card.
  - **DECIDED, and it is a coding call so it is taken rather than referred:** a new **C2b** lands
    before C3, carrying the council-driven arms for C2's own surface. They are GREEN by
    construction and that does not breach red-before-green, which binds behaviour changes and
    this is not one—C2's code is already correct and these are regression pins for mutants §7
    missed. Three arms: asymmetric UPTREND confidence at 0.76 and its DOWNTREND mirror (kills
    S1), and a cap arm using shifts of +6.0/+6.0, whose raw `6.0/5.0` = 1.2 clamps to 1.0, so it
    fails under S2 while passing today (kills S2). M4 is killed with a fourth arm on a synthetic
    `regime_trend_shift` small enough for the floor to bind. **C3 then keeps its own fix
    independently: its shift arms move to asymmetric input**, so `shift_ticks` reporting the max
    is distinguishable from it reporting the avg, which the drafted symmetric arms could not see.
  - **§7 is corrected rather than followed:** M2 splits into two one-change mutants, the statistic
    and the basis string, and gains S1 and S2 as members. Recorded here because §7 is an
    implementer instrument; nothing in §3 moves.
- **C2 COUNCIL, CODEX LEG: REPORTED, then died at the verification transcript.**
  `docs/cob-regime-c2-council-codex.md`, committed at the sha in this file's git log. Verdict line
  reads **PENDING — 1 blocker, 1 major**, and the "Verification transcript" section is the single
  word `Pending`, so the findings are complete and the leg's own summary of its instrument runs is
  not. Every finding it did write carries its command output inline, which is why the report is
  usable at all. Attempt 2 died the same way attempt 1 did: process gone, `status` still
  `running`, phase `verifying`.
  - **It left the tree dirty and the diff was EMPTY.** `git status` flagged
    `src/booksmart/indicators/liquidity/dynamics.py` as modified while `git diff` showed nothing.
    A byte probe found **796 CRLF and 2 bare LF**, at lines 634 and 676—`half = n // 2` and the
    UPTREND confidence line, which are precisely the two lines its surviving mutants target. So
    the content was correctly reverted and only the line endings drifted, which is the known
    `write_text` hazard. Restored from HEAD, content-identical and therefore lossless.
    🔑 **`git status` alone would have read as an unreverted mutation.** The discriminator is
    `git diff` plus a byte probe, not the porcelain flag.
  - **The two legs DISAGREE on the cache question, and the disagreement was settled here rather
    than by picking a leg.** Codex called it a BLOCKER: `_state_digest` joins `repr(value)` over
    the full owned payload and deliberately excludes `ctx["timestamp"]`, so a confidence that
    moves without a label change is a new cache invalidator on the live model path. Opus called
    the same question refuted: `_update_imbalance` runs unconditionally immediately before the
    throttled `_detect_regime`, so the confidence can never be the sole digest-changer.
    **Both were read against the code and both are right about different halves.**
    `runtime.py:636-658` confirms Codex's mechanism verbatim, including the docstring sentence
    *"Excludes the timestamp so a stable own state reuses across cycles"*.
    `dynamics.py:599-623` confirms Opus's frequency argument: `_last_imbalance` carries
    `bid_total`, `ask_total`, `near_bid` and `near_ask`, four **integer** sums over the whole book,
    recomputed every frame.
    **Resolution.** Codex's probe held all four fixed by hand, which proves the mechanism and
    says nothing about the rate. For the confidence to be the sole changed value, all four integer
    sums must repeat exactly while the window's centres of mass move—volume redistributed across
    levels with identical totals. Real, and narrow. **So §11.2's claim is corrected rather than
    upheld: "costs the specialist cache nothing" was too strong as an absolute and is true only as
    a rate.**
  - ⚠️ **This is NOT a blocker to C2, and Codex's own report is what settles that.** It writes:
    *"This does not show that invalidation is undesirable—the point of C2 is to give the model the
    current magnitude, and reusing a finding computed from the old magnitude would undercut
    that."* The extra miss IS the fix working. Reverting it would reinstate the 56-minute latch
    that D490 exists to remove, and the operator ruled D490 with that trade already in front of
    them. **Taken as a coding call, per the autonomy ruling**, with the cost recorded rather than
    left latent: an upper bound of one extra liquidity-specialist call per cycle in which that
    coincidence lands, against a defect that mislabels every prompt in a 56-minute window.
    Codex's own recommended fix is what shipped—the invalidation is now **pinned by a test**
    rather than accidental, so a later change that quietly re-latches it fails.
  - **Codex's MAJOR is the same defect Opus found, reached by a different mutant**, which is the
    council working: Opus mutated `avg_shift` to `max_shift`, Codex mutated it to `bid_shift`, and
    both survived for the one reason—every existing arm uses symmetric skews. Both are killed by
    the same C2b arm. Codex additionally found `half = (n + 1) // 2` surviving, which Opus's
    `half = n // 2 + 1` did not catch: the two differ only on an **odd** frame count, and
    `_inject_regime_frames` appends `2 * (n_frames // 2)`, so no existing arm could ever reach one.
- **C2 COUNCIL DISPATCH RECORD—both legs reported, so this block is history.** Kept whole
  because the two attempt-1 deaths below are the reusable part. Dispatched 2026-09-02 in the
  same turn they were launched, per §9.
  - **Reports:** `docs/cob-regime-c2-council-opus.md` (`opus-reviewer`, Opus 5 max) and
    `docs/cob-regime-c2-council-codex.md` (`codex:codex-rescue`, xhigh). Both paths un-ignored
    in `.gitignore`; one file per leg so two concurrent agents cannot overwrite each other.
  - **Commit they are reading: `7738a156`.** Their findings cite line numbers against that
    revision, so resolve a citation with `git show 7738a156:<path>` and not against the working
    copy, which will have moved.
  - **Scope given:** the hoist only. Six attack lines—the branch-pairing argument against the
    real control flow, every consumer of `regime_confidence` and whether any relied on it being
    transition-scoped, the specialist prompt and `_state_digest` cache identity (with the §11.2
    saturation claim put up to be refuted rather than assumed), orphans created by the move, a
    mutation that SURVIVES the whole file, and whether `public.liquidity_regimes.confidence`
    changes meaning at the deploy.
  - **Did they leave anything behind:** `ls docs/cob-regime-c2-council-*.md`.
  - ⚠️ **ATTEMPT 1 OF THE OPUS LEG DIED, 2026-09-02, and it produced no findings.** Terminated
    by an API error: `You've hit your session limit - resets 5:50am (Africa/Harare)`, rate_limit
    HTTP 429, request `req_011Cedbvc7Lyr6hznuMF5d7Q`, model `claude-opus-5`. Its last line was
    *"The decisive measurement for the cache question is in production. Let me query it."*, so
    it died on attack line 3, the `_state_digest` cache identity question.
    **Nothing was lost to a compaction**, because the leg wrote its skeleton to the report path
    before investigating: `docs/cob-regime-c2-council-opus.md` holds the diff shape, a live
    toolset preflight (Bash and PowerShell both confirmed by side effect, not by `echo`) and
    three `_pending_` sections. That is the write-it-first rule working exactly as intended.
    The leg also recorded that it refused a mid-run instruction to read files with
    `cat`/`head`/`sed -n`, on the 2026-08-13 operator ruling. Correct call.
    **Retry, counting attempts**, and do not read one failure as the council being unavailable.
    A refusal or an error here is a retryable event rather than a fact about the command.
  - ⚠️ **ATTEMPT 1 OF THE CODEX LEG ALSO DIED, and it died SILENTLY, which is the worse shape.**
    Job `task-mtja651w-pufcwu`, thread `01a05f3d-3b05-7cc1-883e-20355497338b`, PID 7520. It ran
    for 2 minutes 30 seconds and stopped: last log line `2026-09-01T23:13:07Z`, no termination
    record, no error, no report. Six hours later the job record still read
    `"status": "running", "phase": "running"` with a growing `elapsed`, while the process was
    gone and the log had not been touched since. **The status field is not evidence the agent is
    alive.** The three-command discriminator, and it costs nothing:
    `Get-Item <logFile> | Select LastWriteTimeUtc` against `[DateTime]::UtcNow`, then
    `Get-Process -Id <pid>`, then `ls docs/cob-regime-c2-council-codex.md`. Here: log frozen at
    `23:13:07Z` against `05:22:36Z`, PID gone, no report, and `git status --porcelain -- src
    tests` empty so it left no mutation behind.
    **Two frictions it hit before dying, both carried into the attempt-2 prompt so they are not
    rediscovered:** bare `git` fails in that sandbox on a repository-ownership guard (`git status
    --short` -> exit 1), needing a command-local
    `-c safe.directory="C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal"`; and the leg
    spent almost its entire life on `graphify` skill-loading probes, so attempt 2 is told to grep
    and read directly instead.
    **Re-dispatched FRESH rather than resumed**, per `resume-a-dead-agent-or-dispatch-fresh`: a
    resume replays the context that killed it, so retries get less likely, and a broken toolset
    looks exactly like a flake. Attempt 2 also carries the write-it-first discipline that saved
    the Opus leg's skeleton—open the report file early and append each finding as it lands.
    **Attempt 2 is job `task-mtjnib1m-ublmwx`**, and it is the only leg still out. Check it with
    the same three-command discriminator above, not with its `status` field.
  - ✅ **The freeze on `dynamics.py` and `tests/test_liquidity_indicator.py` is LIFTED**, both
    legs having reported. It stood because the Codex leg was asked to find a surviving mutant
    and so could apply and revert edits on this shared tree. It cost nothing: C3 was going to
    wait for the council anyway.
- **C2b** (sha in this file's git log): the council-driven arms for C2's surface. **Five** arms
  on `TestRegimeConfidence`, not the four first drafted, and one on the specialist digest.
  Asymmetric UPTREND confidence at 0.76 (bid_shift 3.1, ask_shift 4.5, avg 3.8) and its DOWNTREND
  mirror, killing **S1** and Codex's `bid_shift` variant of it; the published value rounded to
  three decimals, killing **S2**; the 0.1 floor binding under a synthetic
  `regime_trend_shift=0.1`, killing **M4**; and an odd frame count, killing Codex's
  `half = (n + 1) // 2`. Gates: the two touched files 111 passed,
  `ruff check --no-cache src scripts tests` -> `All checks passed!`, full suite **7374 passed, 2
  skipped, 25 deselected** in 453.21s. Every mutation applied and reverted through `Edit`;
  `git diff -- src` empty afterward.
  ⚠️ **The S2 arm is NOT a cap arm, and the reason is worth keeping.** Every branch of the
  classifier applies its own `min`/`max` before the outer
  `round(max(0.1, min(1.0, confidence)), 3)`, so the outer cap can never be observed and no input
  exists that would fail on it. The rounding is the whole of the observable contract, which is why
  the arm drives `BREAKOUT_IMMINENT` on `ask_shift` 5.551—a raw 0.5551 against a published 0.555,
  a difference `pytest.approx` sees.
  ⚠️ **The one full-suite failure was NOT C2b and is worth recording, because it is the shape a
  shared tree produces.** `tests/test_suite_sizes.py::TestTheDefaultRunExcludesLarge::
  test_nothing_else_under_e2e_is_deselected` failed in the batch and passes in isolation. Five
  `tests/e2e/*.py` files carry mtimes of 06:12:40 to 06:14:15 UTC, inside my 453s run window,
  written by the concurrent session, which then committed `f8301df4`. A torn read of another
  session's in-flight edit, not a regression.
  ⚠️ **The commit was REFUSED first, by a hook that landed minutes earlier (D497):** *"an assert
  reads private state `._regime_confidence` ... Private state may arrange, never assert."* Fixed
  by asserting through `dyn.get_summary()["regime_confidence"]`, which is the seam
  `serializers.py` and `prompt_builder.py` actually read, then re-running S1a through the new
  seam to confirm the guard still kills. `get_summary()` returns the field verbatim
  (`dynamics.py:793`), so the change is value-identical and strictly better placed.
- **C3** (sha in this file's git log): the red arms. **Nine, not the drafted seven**—eight on a
  new `TestRegimeShiftAndDwell(TestRegimeTransitional)` in `tests/test_liquidity_indicator.py`
  and one on `tests/websocket/test_new_events.py`. All nine fail, and all nine fail on the
  missing key: `KeyError: 'regime_shift_ticks'` or `'regime_since'` from the eight, and the
  serializer arm on *"Right contains 3 more items"*. `ruff --no-cache` clean on both files.
  **Two corrections C3 inherited from C2b, both invisible in §6.** The arms use **asymmetric**
  input, because a symmetric skew makes `avg`, `max` and each single side numerically
  identical and so pins none of them—that is the whole of the council's MAJOR. And every assert
  goes through `dyn.get_summary()[...]`, never `dyn._regime_shift_ticks`, or the D497 hook
  refuses the commit.
  **Arithmetic verified per arm BEFORE the commit**, so C4 cannot surprise: UPTREND avg 3.800000
  against max 4.500000, DOWNTREND avg -3.800000 against max 4.500000, RANGE max 1.800000 against
  avg 1.050000, BREAKOUT max 6.000000 against avg 3.000000, and the held label avg 5.500000
  against max 6.500000. **Every arm separates the two statistics**, which is the property that
  makes M2a killable.
  **The dwell gets two arms rather than the drafted one.** Asserting only that `since` is SET
  passes under M3, so the pair is a held label keeping its epoch while the shift beside it moves,
  and a label change restarting it. A third pins the `reset_session` clear (M6).
- **C4** (sha in this file's git log): the additive change, exactly §6.1(a), (d), (e), (f), (g) and
  §6.2, with `git diff -- src` read whole before committing and carrying nothing else.
  ⚠️ **§6 gave a concrete diff for four files and the commit touches TEN.** Two are the C3 tests it
  turns green. The other four are fixtures that break on a widened type, and only the count is a
  surprise: §4's table does carry `frontend/src/**/*.test.tsx` as a row, so the two `CobModule`
  fixtures are covered generically there. The three below are the ones no reading of the plan
  reaches, and the last is outside both §4 and §6:
  - `frontend/src/features/flow/FlowModules.test.tsx:363`, a third `CobView` fixture beyond the two
    §6 flagged. Found by `npx tsc -b`, which is the instrument for this class.
  - `frontend/src/types/guards.test.ts:97`, an exact `toEqual` on `parseCobRegime`'s output.
  - `frontend/src/services/mock/fixtures/events.ts`, `buildCobSnapshot`'s `regime` block. **This one
    is a judgement call and it was taken rather than referred**, being a coding decision: without it
    the OFFLINE harness renders the C6 chip with a permanently absent shift, which is a state the
    live path can produce only before the first evaluation. The file names that failure class
    itself, at `:613-615`, over the block floor. The mock therefore follows §3.2: `max` and unsigned
    for RANGE and BREAKOUT_IMMINENT, `avg` and signed otherwise, and all three null under UNKNOWN,
    which doubles as the older-backend shape.

  `frontend/contract/ws_contract.json` needs **no** change: it enumerates top-level keys, and
  `regime` is already one.
  **Mutations, all applied and reverted through `Edit`, `git diff -- src` empty afterward.** M2a
  (both trend arms write `max_shift`) killed by 3 arms. M2b (both write `"max"`) killed by 2. M5
  (drop `shift_ticks` from the serializer) killed by 2. M6 (drop the three from `reset_session`)
  killed. M7, added here (`_regime_shift_ticks` initialised to `0.0` rather than `None`), killed by
  the pre-detection arm, which pins absent against zero.
  🔑 **M3 SURVIVED, and the defect was in MY TEST, not in the code.** Moving
  `self._regime_since = timestamp` out of the transition branch turns the dwell into an age of last
  evaluation, and both dwell arms passed. Cause:
  **`pytest.approx` defaults to a RELATIVE tolerance of `1e-6`, and a Unix epoch is about `1.79e9`,
  so the band is 1788 seconds.** The arm compared `t0 + 600s` against `t0` and read them as equal.
  Fixed with an explicit `abs=1e-6` (`EPOCH_TOL` on the class), after which M3 is killed by the
  same-label arm and a second mutant, `if self._regime_since is None:` in front of the write, is
  killed by the label-change arm. **Neither arm substitutes for the other**, which is why the dwell
  carries two. Full record: `tasks/lessons.md`, 2026-09-02.
  **Gates at `51e5f6ee`:** `PYTHONPATH=src python -m pytest tests -q` -> **7394 passed, 2 skipped,
  25 deselected** in 414.01s, exit 0, no torn read this run; `ruff check --no-cache src scripts
  tests` -> `All checks passed!`; from `frontend/`, `npx tsc -b` exit 0, `npx vitest run` 188 files
  / 2445 tests passed, `npm run check:no-legacy-client` clean. No bare `npm run build` was run.
- **C4 PHASE REVIEW: DIED PART WAY, REPORT SAVED.** `docs/cob-regime-c4-phase-review.md`, committed
  at the sha in this file's git log. The agent hit an account rate limit (HTTP 429, reset 10:50
  Africa/Harare) after finishing the Python trace and before starting the frontend one.
  🔑 **The gate-report rule paid for itself here and this is the case it was written for.** The
  findings are on disk because the agent wrote them before its next action, so a review that lost
  its context window lost nothing else. Its own STATUS block names the outstanding scope: frontend
  consumers of `CobRegime`, persistence writers, `scripts/`, the contract and snapshot fixtures,
  test load-bearingness, the mock builder, and all four mechanical gates, none of which it ran.
  **So C4 is NOT reviewed. The report is a partial, not a verdict**, and the re-dispatch below
  covers C4 and C6 together.
  **One MAJOR, F1, and I confirmed its mechanism myself rather than taking it on report.**
  `heatmap_dynamics` is in `OWN_PAYLOAD_KEYS["liquidity"]` (`registry.py:272`), fed whole by
  `context_engine.py:154`, and `runtime.py:704` emits `<field name="{field}">{value!r}</field>`.
  So C4's three keys are rendered into the liquidity specialist's prompt, and `regime_since` is a
  bare Unix epoch float there with no unit and no label.
  🔑 **The decisive fact is one the report did not have, and it is in the same dict:
  `get_summary()` ALREADY publishes time to the model as an ISO string.** A stacking entry carries
  both `"timestamp": timestamp.isoformat()` and `"timestamp_raw": timestamp`
  (`dynamics.py:481-482`), and `_filter_recent` strips the raw one before publication
  (`:806`). So the file has a settled convention, C4 broke it, and the fix has a precedent
  three hundred lines above the line that needs it.
  **Finished but unapplied, and it is bin 2 rather than bin 1.** §3.3 locks the epoch for the
  WIRE, §9 reserves a prompt change for a council, and the plan is closed to design changes, so
  the representation the MODEL sees is the operator's to reopen. The change is one line and the
  test is one arm; see §11.3.
- **C5** (sha in this file's git log): the red test, a new `describe` in `CobModule.test.tsx`.
  **13 of 20 arms fail** and they fail for §3.1's reason: the badge reads `UPTREND 0.83` where it
  should read `UPTREND +5.2t · 12m`, and neither the caption nor the hover copy exists.
  The clock is frozen with `vi.setSystemTime` because **three arms sit ON a `fmtDwell` boundary**
  rather than near one, at 59, 3599 and 86399 against 60, 3600 and 86400; a real clock ticking
  between the fixture and the render moves the 3599 arm across it.
  **Two arms pass today and are positive controls**: a null regime keeps the `—` placeholder, and
  a null regime carries no hover copy, so C6 cannot introduce copy about nothing.
- **C6** (sha in this file's git log): §6.3(c) and (d) exactly, plus the `:2` docstring.
  ⚠️ **§7 cleared `CobModule.test.tsx` of badge-text coupling and the coupling was in the OTHER
  file.** `FlowModules.test.tsx:378` asserted `toContain('BALANCED 0.71')`, which is precisely what
  §3.1 removes. It is now `toContain('BALANCED')` plus `not.toContain('0.71')`, and the test name
  loses the word "confidence". **This is the same class of gap as §6's file count**: the plan
  audited one file by name and the sibling was never opened. M12 below proves the edit is
  load-bearing rather than a rubber stamp, because the updated arm is one of its killers.
  **Mutations, all applied and reverted through `Edit`, `git diff` read whole afterward:**
  - **M4** (§7): `fmtDwell` loses its hours and days branches -> 3 arms failed. Killed.
  - **M4b**: `s < 86400` becomes `s <= 86400` -> **only the 86400 arm failed**. Killed, and this is
    the arm-on-the-boundary rule earning its place: an arm at 86399 alone survives this.
  - **M8**: `fmtShift` drops `Math.abs` for a `max` basis -> the BREAKOUT arm failed. Killed.
  - **M9**: `fmtShift` signs a `max` basis too -> the BREAKOUT arm failed. Killed.
  - **M10**: `fmtShift` drops the sign entirely -> 7 arms failed. Killed.
  - **M12**: the clamped confidence returns to the chip -> **12 arms failed across BOTH files**.
    Killed.
  - **M13**: `regimeHelp` names the same statistic for both bases -> the hover arm failed. Killed.
  - **M14**: `Badge` drops the `title` pass-through -> the hover arm failed. Killed.
  - **M15**: `regimeHelp` returns copy for an absent regime -> 4 arms failed, the dedicated
    no-copy-about-nothing arm among them. Killed.
  - **M16**: the permanent caption is removed -> the caption arm failed. Killed.
- **C4+C6 REVIEW: LANDED, verdict FIX-FIRST (NEEDS-FIXES).** Report at
  `docs/cob-regime-c4-c6-phase-review.md`, committed at `75925416`, 394 lines, read against
  `51e5f6ee` / `6189774e` / `1703dcd4`. It ran all four gates itself and all four are clean:
  pytest **7407 passed, 2 skipped, 25 deselected** in 585.40s exit 0; `ruff --no-cache`
  `All checks passed!`; `npx tsc -b` and `--force` both exit 0; vitest 188 files / 2460 tests;
  legacy-client clean. **11 findings** (3 MAJOR: F1 the unpinned rename, F2 the mock drawing a
  sign independent of its label, F3 three of §3.2's seven branches with no shift arm; 8 MINOR)
  and **8 refutations**.
  ⚠️ **R7 refuted MY OWN dispatch premise and the correction belongs here, because I put the
  error into the prompt.** I told the reviewer C4's tests "were NOT written red-first". That is
  false: `2ce7ef5b test(cob): red arms for the shift, its basis, and the dwell` is the commit
  directly beneath `51e5f6ee`. C4 was red-first and this file's own C4 entry says so. The cost
  was one leg of reviewer effort spent proving a fact already in the log I wrote.
  **Two things it raised that are NOT mine to close and are carried in OPEN below**: an
  escalation note that C4 meets §9's own council criterion while routed one tier under it, and
  an out-of-scope observation that §3.3's "ticks smoothly on the client" justification for the
  absolute epoch is not realised, because `CobModule` has no timer and the dwell advances on the
  10s snapshot cadence.
- **A, `c3e0eb9d`, the PREFACTOR.** F7: `fmtDwell`'s null branch was dead, since `headerBadge`
  already gates on `since !== null`. Narrowed the signature to `number` and dropped the branch.
  **It touched no test file, which is the D497 resilience evidence** - the arms do not know the
  shape of the function they exercise.
- **B, `bda4acdc`, the missing guards. Green on arrival and that is correct**: all four pin
  behaviour that is already right, so red-first does not bind (no behaviour change). The
  mutation pass is what makes them load-bearing rather than decorative.
  - **F1** `guards.ts:370-372`: the snake-to-camel rename is pinned by nothing.
  - **F3** `dynamics.py:693-704`: both TRANSITIONAL arms and the final `else` had no shift arm.
    The existing RANGE arm cannot reach the `else`, because its `max_shift` of 1.8 is under
    `regime_range_max_shift` and takes the FIRST RANGE branch.
  - **F5** `CobModule.tsx:22`: the clock-skew clamp §3.3 names as its whole mitigation.
  - **F6** `dynamics.py:713`: `round(shift_ticks, 2)` was deletable-green. Five assertions move
    from `approx` to exact equality.
  🔑 **F6 is the SECOND time `approx`'s relative default has bitten this task, in the opposite
  direction to M3.** M3 was a band of 1788s on an epoch, too WIDE to see a 600s error. F6 is a
  band of 3.8e-6 on a shift, wide enough to swallow the 1.2e-12 of float noise that `round()`
  exists to remove. Same defaulting rule, both failure directions, one task.
  **Mutations, six applied and six killed, all through `Edit` and `git diff` empty afterward:**
  - **N1**: `parseCobRegime` returns null for all three -> **1 failed, 21 passed**. The count is
    the finding: only the new arm sees it.
  - **N2**: TRANSITIONAL up writes `max_shift, "max"` -> `assert 2.6 == 1.6`. Killed.
  - **N3**: TRANSITIONAL down the same -> `assert 2.6 == -1.6`. Killed, and separately from N2,
    because the sign is the whole content of the label.
  - **N4**: the final `else` writes `avg_shift, "avg"` -> `assert 0.5 == 4.0`. Killed.
  - **N5**: `fmtDwell` loses the clamp -> 1 failed, and the message renders the exact
    `UPTREND +5.2t · -30s` F5 predicted. Killed.
  - **N6**: `round(shift_ticks, 2)` deleted -> **8 failed, 11 passed**, `assert
    5.499999999999552 == 5.5`. Killed. Under the old `approx` this mutant survived every arm.
- **C, `1f5c1782`, the RED commit. Committed alone and it failed, so the red state is in git
  history rather than asserted here.** Ten arms fail, each for its own reason; the rest are
  positive controls that had to stay green through D. F2's coverage arm is the load-bearing one:
  the label is drawn, so a sweep that happened to produce no UPTREND would pass having asserted
  nothing.
- **D, `253d2345`, the GREEN commit.** F2 draws the sign from the label (UPTREND +1, DOWNTREND
  -1, TRANSITIONAL keeps the coin because it genuinely has an arm each way); F4 gates each clause
  of the hover on the field it describes; F8 signs only `avg`; F9 gates the caption on the chip
  carrying a label; F10 normalises a naive parse to UTC at `replay_feed.py:194-203`.
  🔑 **F11 was worse than the label typo it looked like.** `state: 'BALANCED'` is not on the COB
  regime axis at all - it is a **book-balance** label, the exact confusion `events.ts:643-644`
  warns about in its own comment - and it was steering an assertion in a third file nobody had
  connected to it, `FlowPage.test.tsx:81`'s `'58/42 BALANCED'` on the BookChip, which reads
  `regime.state` at `FlowPage.tsx:78`. So one wrong fixture value had produced a *pinned
  expectation* that the BOOK chip renders a label the backend cannot emit.
  **Mutations, seven applied and seven killed, all through `Edit` or a `sed` on a backed-up copy
  with `git diff` read whole afterward:**
  - **N7**: `_get_timestamp` overwrites an existing offset -> the offset control failed. This is
    the mutant that matters for F10, because the obvious fix is the over-reaching one.
  - **N9**: the mock's sign returns to the coin -> UPTREND drew -3.96. Killed.
  - **N10**: `regimeHelp` unconditional again -> both copy arms failed. Killed.
  - **N11**: the signed test returns to `basis !== 'max'` -> the unrecognised-basis arm failed.
  - **N12**: the caption unconditional again -> both no-caption arms failed. Killed.
  - **N13**: **the caption gated on `bidPct !== null` rather than on the label** -> ONLY the
    empty-live-book arm failed. 🔑 **This is the most valuable mutant of the whole task and it
    is not a mutant of the defect, it is a mutant of the PLAUSIBLE WRONG FIX.** Gating on the
    depth bar passes both no-caption arms and looks correct; the one arm written from the
    caption's own stated purpose is the entire difference. A defect-shaped mutation set would
    not have contained it.
  - **N8** is the unfixed state itself, and it is already measured at `1f5c1782` (3 failed).
  **Gates after D:** pytest **7424 passed, 2 skipped, 25 deselected** in 235.03s exit 0; `ruff
  --no-cache src scripts tests` -> `All checks passed!` exit 0; `npx tsc -b --force` exit 0;
  `npx vitest run` **188 files / 2474 tests** exit 0; `check:no-legacy-client` CLEAN. No bare
  `npm run build` was run.
  ⚠️ **One failure surfaced only in the FULL frontend run and not in the affected-file run**:
  `FlowModules.test.tsx:380` still asserted `toContain('BALANCED')` against the fixture I had
  just corrected. Caught and fixed before D was committed. The lesson is the ordinary one - a
  targeted re-run is not the gate, and the file list I chose did not include the file I had
  edited two steps earlier.
  - `aaf78e0a` **C7, red on purpose and committed alone**, two arms in
    `TestRegimeWindowIsMeasuredNotNominal`. The horizon arm says §6.4 in one line: `assert
    'STRUCTURAL' == 'TACTICAL'`. Both read the published seams, the event on the bus and the
    dict handed to the liquidity specialist, and neither touches `_regime_frames`, so C8
    widening that tuple must not move them. The draft's third arm was deliberately dropped and
    the reason is in the commit message: a cold detector has no measured span, and whether it
    seeds the nominal or classifies 0.0 is a question §6.4 does not answer, so it goes to the
    C8 council rather than being presumed by a test written ahead of the decision.
    ⚠️ **HEAD IS RED HERE BY DESIGN.** Those two arms are C8's target, not a defect to report.
    The pre-commit `comment_budget` hook refused the first attempt at
    `tests/test_liquidity_indicator.py:1873` (5 lines added to a block, cap 3). Fixed by naming
    the values rather than narrating them, which is D429 rule 1, and no `# budget:` was
    reached for: the block was compressible and the arithmetic was already in the docstring.
  - `1f98ae63` **C8, the §6.4 fix**, turning `aaf78e0a` green. All three sites, because §6.4 was
    never two sites disagreeing: `core/types.py`'s comment reasoned from "6000 frames * 100ms"
    where `config.py:81` is 12000, so the real nominal was 1200s and SESSION rather than 600s
    and STRUCTURAL, and both defaults are **removed** rather than corrected, since a measured
    window admits no constant and both construction sites already pass the pair explicitly.
    `_RegimeScalar` gains a sixth float, the monotonic stamp off `on_frame`'s single `now_mono`
    read, and the window is the span of the frames the evaluation ran on.
    🔑 **The clock is MONOTONIC and it is now pinned by a test rather than argued**, which
    answers the second of the three council findings recorded below.
    **Two deviations from §6, both coding calls and both behaviour-identical**: the span reads
    `_detect_regime`'s existing `frames` local instead of rebinding `_regime_frames`, and
    `_last_window_seconds` is written OUTSIDE the transition branch, per §6.4's instruction to
    put it alongside the magnitude.
    **Mutations N14-N19, six applied, five killed and one surviving by design.** N16 (latch the
    window at the transition), N17 (drop the `reset_session` reset) and N18 (wall clock instead
    of monotonic) all survived their first pass and each one bought a new arm; N16 is the one
    worth reading, because it is the same latch D490 removed from the confidence, one field
    over, and it passes every other arm. **N19, the `0.0` cold-state seed, SURVIVES on purpose**:
    the reset arm compares against a freshly built detector and names no horizon, so the council
    can change that answer without editing a test.
    **Gates:** pytest **7429 passed, 2 skipped, 25 deselected** exit 0; `ruff --no-cache` clean.
    ⚠️ **Two files had been flipped to bare LF by a `write_text` round trip and were restored to
    CRLF before the commit.** The repo's worktree convention is CRLF for `.py` under
    `core.autocrlf=true`, git's object store was uniform LF throughout, so nothing wrong
    shipped; the flip is the known `write-text-flips-line-endings` trap and the byte probe is
    what caught it.
- **C8 COUNCIL: BOTH LEGS LANDED, and they disagree about one thing only.** Both reports were
  committed before anything was acted on, per the gate-report rule:
  `docs/cob-regime-c8-council-opus.md` at `b89e5a3b` (**NEEDS-FIXES**, 1 blocker, 8 majors, 4
  minors, 22 raw findings cut to 13 verified with 8 refuted) and
  `docs/cob-regime-c8-council-codex.md` at `27ac0ad7` (**REJECT**, 1 blocker, 1 major, 3 minors).
  Both were written blind against `1f98ae63`.
  **Three answers are unanimous and were reached independently, and one of them is §6.4's
  question:**
  - **The cold state is `None`, not the nominal look-back.** Opus's §6.4 answer and Codex's M1
    are the same argument: the nominal is a config expression rather than an observation; it is
    the only fabricated key in a dict whose five sibling regime fields correctly report that they
    do not know; at `frame_interval_ms=250` it would have a zero-frame detector announcing the
    longest horizon the ladder has; and **no test ever saw the production value**, because every
    arm runs at a config whose nominal is 2.0s against production's 1200.0s. So N19, which
    `1f98ae63` recorded as surviving on purpose, is now killed by an arm.
  - **The `600.0` / `STRUCTURAL` pair in `tests/test_indicator_persistence.py` is incoherent**
    against `classify_horizon`, which puts 600.0 in SESSION.
  - **The §10.5 ledger entry is absent.**
  ⚠️ **And both legs found the clock recommendation recorded below INVERTED.** `1f98ae63` pinned
  the monotonic clock on that recommendation, and it is wrong: `on_frame`'s `timestamp` is
  `bbo.timestamp` (`heatmap.py:211`, `order_book.py:180-191`), so under replay it is the honest
  market time and the HOST clock is the artifact.
  🔑 **THE ONE CONFLICT, resolved by reading what §3 locks rather than by picking a leg.** Both
  blockers are about the 1800s crossing and their remedies are incompatible.
  - **Opus B1** says classify the horizon from the NOMINAL and publish the measured span, on the
    `:124` / `:537` / `:566` precedent of *measure the window, classify from the config*. Its rate
    table is the evidence: at 10.00 book updates/s the 12000-frame deque spans 1199.9s and reads
    SESSION, at 6.00/s it spans 1999.8s and reads STRUCTURAL, so the label flips below about 6.67
    updates/s with nothing about the market having changed.
  - **Codex B1** says keep the classification and change WHICH CLOCK measures the span, because
    `window_seconds` is currently in process time. `ReplayFeed` divides its inter-event sleep by
    `speed` and re-emits recorded timestamps verbatim (`replay_feed.py:81-134`), so one recording
    published at 1x and at 10x reports different windows and different horizons.
  **Codex B1 is a coding call and Opus B1 is not.** §2 Defect C item 2 and §9 both state that the
  SESSION-to-STRUCTURAL flip on a real measured span is the POINT of C8, so reversing it reopens
  §3, which the implementer may not do; Codex B1 preserves §3 exactly and only corrects the
  instrument. **Adopted Codex B1, escalated Opus B1 to the operator** (OPEN item 5). Its mechanism
  was verified by reading `replay_feed.py` and `order_book.py` rather than taken on report.
- **`72db9bbf`, the fixture pair both legs flagged.** `_regime_event()`'s `window_seconds` goes
  600.0 to 2400.0 and the expected row with it, so the factory keeps STRUCTURAL and the enum stays
  covered while the pair stops contradicting `classify_horizon`.
- **`e5d39ac1`, RED and committed alone**, five arms failing each for its stated reason against the
  small config whose nominal seed is 2.0s: cold `'TACTICAL' is None`, reset `'TACTICAL' is None`,
  playback invariance `'SESSION' == 'TACTICAL'`, the 1800s boundary `'TACTICAL' == 'SESSION'`,
  backwards feed clock `'TACTICAL' == 'SESSION'`. Three pre-existing arms stayed green, which is
  the point: neither council finding rewrites what C7 and C8 had already pinned.
- **`12776ae1`, a correction to the invariance arm, still ahead of the fix.** Its last two
  assertions expected the emitted EVENT to carry the drive's full span; the event fires on a label
  change, so it carries the transition's, which is shorter. Re-deriving that arithmetic in the
  assertion would also have made the arm mirror the implementation. The two drives' events now
  assert against each other, which IS the invariance claim, and the value is pinned on the summary
  seam. **The arm's real claim was already proven red at `e5d39ac1`**, on the summary comparison
  one line above both corrected lines, which never executed in that run.
- **`56e3dafb`, the GREEN fix**, +30/-19 in `dynamics.py`. The span reads the feed timestamp,
  carried as a sixth float on `_RegimeScalar`. The deque is cleared when a frame arrives stamped
  earlier than its OLDEST retained frame, which is `ReplayFeed(loop=True)` restarting the recorded
  clock and is not the sub-second reordering a live feed can produce. `_last_window_seconds` is
  `None` until an evaluation has run and returns to `None` on `reset_session()`, and
  `_nominal_window_seconds` is deleted with its last reader. The `else 0.0` fallback becomes a
  floor of 2 on the existing early return, because it wrote 0.0 into the field three lines from
  the comment rejecting 0.0 and was reachable only below a look-back of 8 against a smallest
  tested 20. The span is unpacked rather than indexed, so a widened tuple fails loudly at the one
  live-path read that had no name on it.
  🔑 **Opus m3 was closed WITHOUT the NamedTuple it suggested**, which would have forced every test
  that hand-appends a plain tuple to `_regime_frames` to change. Full positional unpacks raise on
  an arity change at zero cost to those ARRANGES.
  **Gates:** pytest **7438 passed, 1 skipped, 26 deselected, 3 failed** in 250.45s; `ruff
  --no-cache src scripts tests` -> `All checks passed!`; `tests/test_liquidity_indicator.py` alone
  **113 passed**.
  ⚠️ **The three failures are NOT mine and the STOP condition does not fire.** They are the other
  session's in-flight work on `tests/scripts/test_comment_budget.py`,
  `tests/scripts/test_test_hygiene.py` and `tests/test_suite_sizes.py`, two of which are modified
  in the working tree right now and all of which that session last committed at 13:01-13:06 the
  same day. Nothing on this path touches them.
- 🔑 **The eleven C4+C6 review findings are CLOSED and nothing from them is carried forward.** F1,
  F3, F5, F6 by commit B; F7 by commit A; F2, F4, F8, F9, F10, F11 by commits C and D. What is
  left of that review is only the two things it raised that are not an implementer's to take, and
  both are in OPEN below.
- **`f55ef1d0`, the D497 MUTATION PASS on `56e3dafb`. Six mutants, two survived, both killed by an
  arm the survivor bought.** Every one applied and reverted through `Edit`, with `git diff` on
  `dynamics.py` and `core/types.py` read empty afterwards, and the whole set re-run against the two
  new arms because a new guard can unpin an old one.
  | Mutant | Change | Arms failed |
  |---|---|---|
  | N20 | `feed_ts` back to `time.monotonic()` | 4 |
  | N21 | the backwards-epoch guard deleted | 1 |
  | N22a | cold state seeded to the nominal | 2 |
  | N22b | `reset_session` drops the window reset | 1 |
  | N23 | the floor of 2 removed | 1 |
  | N24 | the window latched at the transition | 4 |
  🔑 **Both survivors were the same shape, a guard whose arms sit NEAR it rather than ON it, and
  neither is a defect in the fix.**
  - **N25 is not in the table because it was never run against a passing suite in that form.**
    Widening the SESSION ceiling from 1800 to 1850 left the whole suite green: the boundary arm
    drove 1800.0 and 1900.0, so both spans kept the labels they started with and the arm never saw
    the boundary move. The upper drive is now `1800.0 + 0.05`, the smallest crossing a value rounded
    to two places can represent. **Third time the arm-on-the-boundary rule has paid inside this
    task**, after M4b on `fmtDwell` at 86400 and F6 on the shift.
  - **N23 is an EQUIVALENT mutant on today's config surface, which is a prompt rather than a pass.**
    Reaching `n < 2` needs a look-back under 8 and the smallest anywhere in the tree is 20, which
    the opus leg had already measured at its `:515`. So the realistic defect was re-derived instead:
    at a look-back of 4 the quarter-rule admits a single frame, whose span against itself is 0.0,
    and the detector announces TACTICAL off one book snapshot. The new arm is that config line and
    the mutant now fails it with exactly that.
  **Both new arms are green on arrival and that is correct**, on the same footing as commit B: they
  pin behaviour that is already right, so red-first does not bind, and the mutation is what makes
  them load-bearing. **N24 is the N16 re-run** and now dies four times over.
  **Gates:** pytest **7450 passed, 1 skipped, 26 deselected, 1 failed** in 250.58s; `ruff
  --no-cache` `All checks passed!`.
  ⚠️ **The single failure is the other session's, at HEAD and not in my working tree**:
  `tests/test_suite_sizes.py::TestTheDefaultRunExcludesLarge::test_nothing_else_under_e2e_is_deselected`,
  about `tests/e2e/test_uoa_live.py::test_live_uoa_status_on_connect` being deselected without an
  allowlist entry. That file carries three commits from that session inside the last hour. Two of
  the three failures present at `56e3dafb` are already gone, so it is being worked.
- **`412b1309`, the §10.5 ledger entry**, in `docs/market-dynamics-ledger.md` §1.5, whose own
  lesson is that no fixed number of book updates equals a duration. It carries the rate arithmetic
  (12000 frames, a 10 fps **ceiling** rather than a cadence, so 1200 s is the BEST case and the
  1800 s boundary is crossed at 6.67 fps), Codex's correction that feed AGE and inter-capture SPAN
  are different measurements, and the deploy boundary for both surfaces.
  🔑 **It contributes a third measurement to §1.15's unresolved rate conflict rather than only
  citing it, and the number was already in the ledger.** The first readable regime needs
  `12000 // 4 = 3000` frames, so §1.5's own warm-up timings of 12m32s, 13m21s, 15m12s and 17m56s
  imply **2.79 to 3.99 frames a second**, all below the crossing, for a full-deque span of 50 to 72
  minutes. §1.15's wire family says SESSION and its warm-up family says STRUCTURAL; these four
  timings agree with the warm-up family. **This bears on OPEN item 5**: it is evidence that the
  measured span really is STRUCTURAL on gold, so classifying from the nominal would publish SESSION
  and be wrong. It does not settle §1.15 and does not decide item 5.
  ⚠️ **And the deploy boundary is a THREE-ROW TABLE rather than one line, because the two stored
  surfaces disagreed with each other beforehand and that is invisible from either one alone.** Read
  against `1f98ae63^`, not from memory: `liquidity_regimes` carried the nominal **1200.0** and
  **SESSION**, while the AI context carried a hardcoded **STRUCTURAL** and no window field at all.
  One detector, two horizons, same instant, neither an observation. The `600.0` dataclass default
  is recorded as **dead**: both construction sites always passed the pair, so no row ever carried
  it.
- **`5f7d772b`, this log closed down to the batch close.** Also carries §11.2 hop 6 and §4's
  `core/types.py` row, which are the Opus M6 and M7 records.
- **THE BATCH CLOSE IS RUN AND ALL FIVE GATES ARE GREEN**, at `5f7d772b`:
  | Gate | Result |
  |---|---|
  | `PYTHONPATH=src python -m pytest tests -q` | 7454 passed, 1 skipped, 26 deselected, 244.05s |
  | `python -m ruff check --no-cache src scripts tests` | All checks passed! |
  | `npx tsc -b --force` | exit 0 |
  | `npx vitest run` | 188 files, 2474 tests passed |
  | `npm run check:no-legacy-client` | CLEAN |
  | `python scripts/vale_changed.py` | 0 on changed lines, 13 suppressed as pre-existing |
  ⚠️ **The first pytest run of this close was RED and the failure was not mine, and the way it
  cleared is the part worth recording.** It failed
  `tests/test_suite_sizes.py::TestEverySizeIsBudgeted`, a different arm of the same file that was
  red at `f55ef1d0`, and the file is the other session's: `git status` showed it modified in the
  shared working tree with three commits from that session inside the hour. Re-running that class
  alone passed, because `daf9e7d3` had landed while my suite was still running. **Two sessions share
  this tree with no branches, so a four-minute suite can straddle someone else's commit and a red
  gate can be an artifact of when it started rather than of what it ran.** The re-run is the number
  above. Neither of my two subjects had any diff against HEAD at either run, which is the check that
  makes "not mine" a measurement rather than an assumption.
  🔑 **`npm run build` was NOT run and must not be**: `frontend/dist` is bind-mounted into the
  running caddy container and served per request, so a bare build is a deploy. Nothing in this batch
  touches the frontend after commit D, so the three frontend gates above are a regression check
  rather than a review of new work.
- **NEXT: nothing in this file. Work continues in `tasks/cob-regime-followups-2026-09-02.md`**,
  whose own STATUS block carries the live NEXT. The push is done (`bd1a1779..55388716`) and the
  handoff is done: all six OPEN items came back from the operator in one message and are
  adjudicated under **D499**, allocated and committed at `a29c2a36` along with **DE-50**.
  ✅ **The push gate was REVIEWED and COMPLETED for the batch as a whole**, so it was one push
  rather than one per commit.
  The `Dnnn` for this plan was already allocated and written (D490, §10.1); the follow-up sprint
  allocated its own.
- **C7 IS DRAFTED, was HELD, and the hold is now EXPIRED.** The draft is at
  `<scratchpad>/c7_draft.py`; it is written, not sketched. It was held because C7 is red by
  definition and the C4+C6 reviewer ran `pytest` on the WORKING TREE, so committing it then
  would have handed that agent a red suite and a false blocker against its own scope. **That
  review's gate run is in** (7407 passed, exit 0), so the collision is gone and C7 applies
  whenever the C/D remediation pair is clear of it. The §9 line saying C7 runs concurrently was
  written before the gate collision was noticed; the two were reconciled in favour of holding,
  and the reconciliation is recorded rather than taken silently.
  **The premise is verified, not assumed**, and all three horizons come out distinct so every
  arm discriminates: nominal `20 * 100 / 1000` = 2.0s -> TACTICAL, the measured span of 19
  frames 5s apart = 90.0s -> SESSION, today's hardcode -> STRUCTURAL.
  **Three findings for the C8 council, from reading rather than from the reviewer:**
  - 🔑 **The hardcode has a SOURCE and it is not `get_summary()`.** `core/types.py:763-767`
    carries `signal_horizon: SignalHorizon = STRUCTURAL` and `window_seconds: float = 600.0`
    under a comment reasoning from "the GC default of 6000 frames * 100ms = 10 minutes".
    `config.py:81` is **12000** frames, commented "20 minutes", so the window is 1200s and
    `classify_horizon(1200.0)` is **SESSION**. The comment is stale in both numbers and
    therefore wrong in its conclusion, and the dataclass defaults encode that wrong answer.
    **So §6.4 is not two sites disagreeing; it is one stale comment propagated into a default
    and then copied into `get_summary()`.** C8 fixes all three or the next reader re-derives it.
  - ⚠️ **§6.1(h) takes an unstated design decision: WHICH CLOCK.** `frames[-1][5] - frames[0][5]`
    measures whatever `on_frame` appends, and `on_frame`'s `timestamp` (`:156`) is **wall
    clock**, while the marker path's already-truthful `window_seconds` (`:183`) is
    `time.monotonic()`. They disagree under replay and backfill, where historical timestamps
    advance far faster than elapsed time - and that lands exactly on the 1800s
    `classify_horizon` boundary §9 calls C8's risky part. **Recommend monotonic**, for
    consistency with `:183` and because the quantity is a duration. The council decides.
    ⚠️ **The council decided, and it decided AGAINST this recommendation, unanimously.** The
    finding is correct that the two clocks disagree under replay; the recommendation reads the
    disagreement the wrong way round. Under replay the recorded timestamps ARE the market time
    and the host clock is the artifact, so monotonic makes one recording publish two different
    windows at two playback speeds. Kept here unedited because a recommendation of mine that the
    council overturned is the record, not a line to quietly correct. See the C8 COUNCIL entry.
  - **Widening `_RegimeScalar` edits five test arranges, and that is the designed-for loud break
    rather than a change detector.** The 5-tuple is hand-appended at
    `tests/test_liquidity_indicator.py:272`, `:580`, `:590`, `:636`, `:1442` and `:1446`, all
    ARRANGES on private state, which D497 permits for exactly this reason. No ASSERT reads the
    tuple. Do not read the edit count as coupling.
  **A precedent worth putting to the council:** the marker path already has
  `test_thin_tape_flushes_on_wall_time_with_truthful_window_seconds` (`:426`), asserting a
  MEASURED value on the same field name. Truthful `window_seconds` is already settled for one
  of the two paths; C8 only extends it to the other.
- **DECIDED:** see §3. Nothing in §3 is reopenable by the implementer.
- **OPEN: NONE. All six were adjudicated on 2026-09-02 and the record is D499.** The operator
  handed all six back rather than deciding them one at a time: *"fix the six items, Ill go with
  your recommendations where decisions are needed"*. Per D298 every call is therefore mine and
  stays mine if it proves wrong. Disposition:

  | Item | Outcome | Where it lives now |
  |---|---|---|
  | 1, the bare epoch in the prompt | Add `regime_since_iso`, KEEP the epoch, because `serializers.py:841` reads it for the wire | `tasks/cob-regime-followups-2026-09-02.md` §2.1, code folded at §4.1 |
  | 2, the skill enumerates no regime fields | Extend `skills/specialists/liquidity.md:385` to §3.2's table, AFTER the deploy | followups §2.2; the prose itself is back with the operator |
  | 3, the escalation note | One council over the follow-up batch, SCOPED to include C4, rather than a retro-review of C4 alone | followups §2.3 |
  | 4, §3.3's "ticks smoothly" clause | Claim CORRECTED in place above; no timer added | §3.3's correction block, followups §2.4 |
  | 5, Opus B1 | **REJECTED.** The measured span stays; the nominal is wrong in 95.6% of GCZ6 pairs, and B1's instability is an NQ phenomenon | followups §2.5, measurement at §1 |
  | 6, the three open questions | (a) keep the horizon and add `window_seconds` beside it; (b) MEASURED, GC median 3.39 fps; (c) the consequence does not exist on the seeder path | followups §2.6 to §2.8 |

  🔑 **The one thing item 5 exposed that is bigger than item 5 is DE-50**, opened the same day: a
  count-bounded deque makes the horizon a function of activity rather than of the market, and
  widening the count does not fix that, because the crossing moves with it.

  **What follows is the block as it stood when the batch closed, kept unedited as the record of
  what was actually handed over.** Each was *finished but unapplied* in the bin-2 sense: the
  finding confirmed and the change named, so the decision was one word rather than a new sprint.
  1. **§11.3, the prompt representation.** `regime_since` reaches the liquidity specialist's
     prompt as a bare Unix epoch float, breaking a convention the same dict already keeps for
     every other timestamp it publishes (`dynamics.py:481-482`, ISO plus a `_raw` that
     `_filter_recent` strips before publication). Confirmed by tracing the path, one-line fix
     recommended in §11.3. Not applied because §9 sends a prompt change to a council and the
     plan is closed to design changes.
  2. **§11.3's second half, found by the reviewer and NOT in §11.3 as first written.**
     `skills/specialists/liquidity.md:385` never enumerates the regime fields at all, so the
     signed/unsigned meaning of `avg` against `max` - the distinction §3.2 exists to draw, and
     the one the chip spends a character on - is documented nowhere the model can see. It reads
     three keys it has no schema for. Same council, same reason, and `skills/` is a **live bind
     mount**, so the edit is a deploy the instant it returns.
  3. **The reviewer's escalation note.** C4 changes what the liquidity specialist prompt reads,
     which is §9's own stated criterion for a council, while C4 was routed to
     `opus-phase-reviewer` at `xhigh`, one tier under it. The reviewer recommends
     `opus-reviewer` at `max` for the §11.3 fix. **I am not escalating on my own authority**:
     the routing is §9's and §9 is locked, so whether the criterion was met is the operator's
     read, not mine.
  4. **An out-of-scope design observation, flagged and not acted on.** §3.3 justifies the
     absolute epoch partly because it "ticks smoothly on the client". It does not: `CobModule`
     has no timer, so the dwell advances only when a snapshot arrives, on the 10s cadence. The
     wire format is still correct for its other reasons and nothing is broken; the observation
     is that one clause of the justification is not realised. §3 is locked, so this is a note
     for the operator rather than an implementer change.
  5. **Opus B1, the council blocker I did NOT apply.** Publish the measured span but classify the
     horizon from the nominal look-back, following the `:124` / `:537` / `:566` precedent. The
     finding is confirmed and the change is two lines: a quiet book stretches a fixed-length
     deque's span with nothing about the market having changed, and the flip sits at about 6.67
     book updates/s. It is unapplied because §2 Defect C item 2 makes that flip the POINT of C8,
     so applying it reverses a locked §3 decision. **One word reopens §3 or closes this.**
  6. **Opus's three open questions, none of them an implementer's.** Does the chip need the
     horizon at all, given the field reaches neither the WebSocket serializer nor the frontend?
     What is GC's actual overnight book-update rate, which is the number deciding how often item 5
     would fire in production? And is the replay consequence accepted, given `get_summary()` is
     not gated by `SEEDING_ACTIVE` while `_persist_liquidity_regime` is?

---

## 1. Where this came from

The operator looked at the COB card at 09:42 SAST on 2026-09-01 and read `UPTREND 1.00` as a
statement that price was trending up. It is not. It is a statement about where resting size
sits relative to the live mid. Three defects came out of running that question down.

Two design calls were put to the operator:

- **Label names.** Keep `RANGE` / `UPTREND` / `DOWNTREND` / `TRANSITIONAL` /
  `BREAKOUT_IMMINENT` and explain the semantics in place, rather than renaming them. The
  operator went with this, which was my recommendation, so it stays my call and my
  attribution: a ratified recommendation is not an operator decision.
- **Chip content.** The operator pushed back on my first proposal (replace the confidence
  with an age) with: *"confidence means little to a trader who isn't sure how it's
  calculated."* That objection is correct and it produced a better answer than my original,
  which is in §3.1. The operator's reply to the revised proposal was "sounds solid", which I
  am taking as ratification—again a recommendation of mine that was taken, not an operator
  decision.

---

## 2. Trader necessity, per defect

The operator asked for this first and explicitly: does a trader looking at this card actually
need each fix. Ranked by necessity, which is not the order they are implemented in.

### Defect A—the label reads as a price call. **Necessity: must fix.**

`UPTREND` describes the volume-weighted centre of mass of each side of the resting book
migrating relative to the live mid, measured as the recent half of a 12,000-frame window minus
the older half, in ticks. The classifier's own module docstring says so at
`src/booksmart/indicators/liquidity/dynamics.py:1-8`: *"Regime labels are historical; they now
describe book pressure relative to the live mid, not absolute price drift."* So the code knows
and the card does not say.

The trading cost is not theoretical and it is not rare. Resting bids climbing toward the mid
while price falls is ordinary—it is what absorption into a decline looks like. A trader who
reads `UPTREND` as directional confirmation is therefore most likely to be wrong in exactly
the tape where the reading matters. This is the defect that started the thread, and it is the
only one of the three whose failure mode is a wrong trade rather than a degraded input.

### Defect B—the magnitude is frozen at the last transition. **Necessity: fix, one line.**

`_regime_confidence` is written only inside the `if new_regime != self._current_regime:`
branch at `dynamics.py:698-699`. The label itself is live—the classifier re-evaluates every
5s and simply does not rewrite an unchanged label, so `_current_regime` is trivially always
current. Only the magnitude is stale. Measured on the operator's own screenshot: the `1.00`
visible at 09:42:17 SAST was written at 09:33:37.952 SAST and was not rewritten until
10:29:47.369, a 56-minute latch, with `sample_count` 12000 and `window_fill_pct` 1.0000, so it
is not a warm-up artifact.

**On the card** this is now moot, because §3.1 takes the number off the chip.

**On the model path it is not moot**, and this is the part that earns the fix:
`src/booksmart/ai/prompt_builder.py:1455` reads `regime_confidence` and `:1458` renders
`regime_confidence="{regime_conf}"` straight into the macro and specialist prompts. The model
is handed a magnitude that can be an hour old with nothing marking it stale.

**How wrong can it be—stated honestly, because it is bounded.** The label has not changed,
so the branch conditions still hold. A stale trend confidence of `1.00` can really be anything
in `[0.60, 1.00]`, which is the entire width of the trend band, but it cannot say "up" when
the classifier now reads "down". So the number is uninformative *and* wrong, not
category-wrong. It earns the fix because the fix is one line and the error spans the field's
whole useful range, not because it is an emergency.

### Defect C—`window_seconds` is a nominal constant. **Necessity: real, deferrable, and it is the riskiest of the three.**

`dynamics.py:702-706` computes `window_seconds` as
`trend_shift_lookback_frames * frame_interval_ms / 1000`, a pure constant of 1200.0. The true
span is different and the error is one-sided. `heatmap.py:201-204` throttles frame capture to
one per 100 ms, so 12,000 frames take **at least** 1,200 s; and because `:204` consumes the
throttle slot *before* the BBO validity guard at `:207-208`, a rejected frame burns a slot
without appending. So the measured span is `>= 1200 s` and unbounded above.

No trader reads this field. It is not on the card. Its direct necessity is near zero. It
matters in two indirect ways, and **the second one is a great deal more than a rounding
error**:

1. Column 9 of `public.liquidity_regimes` (`core/models.py:856`). Any later study of regime
   behaviour that assumed a 1,200 s lookback would misdate every window. This repo has already
   measured chronic feed lateness with 1,440-2,791 s peaks on 2026-08-24..28, so the stored
   lookback is most wrong exactly when the regime read is least trustworthy.

2. **It feeds `classify_horizon()`, and 1200 sits one bucket below a boundary that a degraded
   feed will cross.** `core/types.py:94-106`: `< 60 → TACTICAL`, `60..1800 → SESSION`,
   `> 1800 → STRUCTURAL`. `classify_horizon(1200.0)` is **SESSION**. A measured span past
   **1800 s** flips the published `LiquidityRegimeEvent.signal_horizon` to **STRUCTURAL**—and
   the lateness peaks above are already past 1800. So commit C8 is not a cosmetic accuracy fix:
   it changes an emitted event's horizon classification, intermittently, precisely during feed
   degradation.

**And running that down surfaced a third thing, which is a live inconsistency and not
speculation.** `get_summary()` at `dynamics.py:790` hardcodes
`"signal_horizon": SignalHorizon.STRUCTURAL.value`, while the event published from the same
method for the same window computes `SESSION` from 1200.0. Two surfaces disagree about the
horizon of one window, today, with no feed degradation required. By the project's own
classifier the hardcode is the wrong one. It is folded in as C7/C8's companion in §6.4 rather
than left as an observation. **Measured since, in §11.2: nothing branches on the constant, but it
is rendered verbatim into the liquidity specialist's prompt every cycle**, so the fix is a
one-liner and the defect is a false statement shown to a model rather than a dormant field.

**Verdict: sequence C7/C8 last so the batch can ship without them.** That is the answer to the
operator's "is it not overkill"—this is the piece to drop if the batch feels large, and
dropping it costs nothing already built.

---

## 3. Locked decisions

The implementer designs nothing here. Each item says what and why, so a review can attack the
reasoning without reopening the choice.

### 3.1 The chip reads `LABEL ±X.Xt · Nm`

Example: `UPTREND +5.2t · 12m`. `BREAKOUT_IMMINENT 8.1t · 41m`. `RANGE 0.9t · 2m`.

**The normalised confidence comes off the chip and stays on the wire.** Three reasons, and the
second is the operator's:

- The printed confidence is a clamp restatement, measured. A trend label cannot print below
  **0.60** by construction, because both shifts must exceed 3.0 ticks, so `avg_shift > 3` and
  `conf = avg/5 > 0.6`; and it saturates at `avg_shift >= 5`. Confirmed against 441 production
  transitions: UPTREND min 0.624, DOWNTREND min 0.628, TRANSITIONAL max exactly 0.700 (the
  `min(0.7, ...)` cap), BREAKOUT min exactly 0.500, RANGE min 0.400 (the else-branch constant).
  **52 of 62 UPTREND prints (84%) and 60 of 64 DOWNTREND prints (94%) are exactly 1.000.**
- **A derived index with a hidden floor is worse than under-informative, it is misleading.**
  An uncalibrated `12m` is a true elapsed time that just lacks a base rate. An uncalibrated
  `1.00` reads as certainty when it means "at or past the top of a two-tick band". Failing
  under-informative degrades safely; failing misleading does not.
- **The index destroys the information a trader would actually want.** `confidence` is
  `avg_shift / 5` clamped at 1.0, so a book leaning 5 ticks and a book leaning 15 ticks print
  identically. The raw statistic in ticks is unbounded and keeps discriminating past the point
  the clamp goes blind, and ticks are the trader's native unit, so it needs no calibration
  knowledge to read as a real quantity.

**Where this argument is NOT airtight, stated so a reviewer can weigh it.** The 84%-at-ceiling
figure is measured on transition rows only, because `liquidity_regimes` stores nothing between
transitions. It shows the confidence saturates *at the instant a label fires*; it says nothing
about what a live confidence does *mid-regime*, where it could decay toward the 0.60 floor and
act as an early warning of the flip. Taking it off the chip forecloses noticing that. §10.2
carries the deferred item that would settle it, and §3.2's `shift_ticks` gives the same signal
unclamped, which is why the loss is acceptable rather than merely accepted.

### 3.2 The number shown is the statistic the branch's own confidence formula consumes

One rule, no judgement:

| Branch | Statistic | `shift_basis` | Sign |
|---|---|---|---|
| `RANGE` (first branch, `max_shift < range_max`) | `max_shift` | `"max"` | unsigned |
| `UPTREND` | `avg_shift` | `"avg"` | signed, positive |
| `DOWNTREND` | `avg_shift` | `"avg"` | signed, negative |
| `BREAKOUT_IMMINENT` | `max_shift` | `"max"` | unsigned |
| `TRANSITIONAL` (both arms) | `avg_shift` | `"avg"` | signed |
| `RANGE` (else branch) | `max_shift` | `"max"` | unsigned |

`shift_basis` ships on the wire even though the sign nearly implies it, because "nearly" is
not a contract and the hover copy in §3.4 has to name the statistic exactly.

### 3.3 The dwell ships as an absolute epoch, not a precomputed age

Wire field `since`, a Unix epoch in seconds. The client subtracts from `Date.now()`.

**Not a server-computed `age_seconds`**, because `cob_ws_loop` in `src/booksmart/main.py`
broadcasts COB_SNAPSHOT on a **10-second** loop, so a server-side age would visibly jump in
10 s steps. An absolute epoch ticks smoothly on the client. This is already the established
pattern in this very file: `MarkerRow` renders `fmtAge(m.ts)` from an absolute marker
timestamp at `CobModule.tsx:48`, so client-side clock skew is a tolerance this card already
lives with, and `Math.max(0, ...)` already clamps it.

**`fmtAge` at `CobModule.tsx:29-34` must NOT be reused for this.** It has no hours branch, so
the measured maximum dwell of 181,064 s would render `3017m 44s`. A separate, coarser
`fmtDwell` is specified in §6.3. Do not "DRY" the two together; they format different things
at different resolutions and the marker one is correct as it stands.

⚠️ **CORRECTION, 2026-09-02, D499 item 4. The clause "An absolute epoch ticks smoothly on the
client" is FALSE, and it is appended here rather than edited above because a claim the record
made and then refuted is worth more visible than tidy.** `CobModule` has no timer, so the dwell
advances only when a COB_SNAPSHOT arrives, on the same 10 s loop a server-computed age would
have used. Read against `fmtDwell` as shipped, the clause is false in exactly the band it
describes: below 60 s `fmtDwell` renders whole seconds, so the client-computed dwell steps in
10 s jumps indistinguishable from the server-computed one this paragraph rejects; at or above
60 s the resolution is a minute, so the cadence is invisible either way and neither form has an
advantage.

**No timer is added, and the epoch stays.** A `setInterval` re-rendering the chip every second
would make the clause true, and it buys almost nothing: GCZ6 averages one transition per about
31 minutes, so the sub-60s band where per-second rendering is even visible is roughly 3.2% of
wall time, against a permanent per-second re-render on a live dashboard. **The other two
reasons in this section are untouched and they are what the decision now rests on**: the
`MarkerRow` precedent, and the fact that clock skew is already a tolerance this card lives with
and clamps. Recorded in D499; the follow-up sprint is `tasks/cob-regime-followups-2026-09-02.md`.

### 3.4 The explanation is a permanent caption plus a native `title`, not a new component

There is **no** tooltip primitive in `frontend/src`—no `Tooltip`, no `role="tooltip"`, no
`aria-describedby`. The native HTML `title` attribute is this codebase's established help-text
mechanism, with a close precedent at
`frontend/src/features/flow/modules/SessionCvdModule.tsx:81-86` carrying a full explanatory
sentence, and `frontend/src/components/Chip.tsx:12,27,39` already accepting a `title?: string`
prop and forwarding it to the native attribute. `Badge` does not accept one yet; §6.3 adds it,
mirroring `Chip` exactly. `Popover` exists but is a click-anchored focus-trapped dialog and
would need an anchor button in the module header—far more surface than this needs.

**A hover-only explanation is not enough on its own for the highest-necessity defect**, so the
chip is backed by a permanent one-line caption directly under the depth bar. Six words, muted,
always on screen:

```
book drift · not price
```

That is the literal form of the ratified "explain in place". The `title` then carries the
mechanism for whoever wants it.

**`title` is hover-only: no touch, no keyboard.** That is a real accessibility limit and it is
recorded as a deferred item in §10.3 rather than silently accepted. The permanent caption is
what makes the limit tolerable, because the caption alone kills the misread.

### 3.5 Every new wire field is optional, and both deploy directions degrade safely

`parseCobRegime` at `frontend/src/types/guards.ts:365-368` collapses missing, null and
wrong-type to `null` and, per `frontend/src/lib/guard.ts`, **never coerces to `0`**. So:

- **Old frontend against new backend:** extra keys ignored by structural typing. No change.
- **New frontend against old backend:** `shift_ticks` and `since` parse to `null`, the chip
  renders `UPTREND` alone. Degraded, not broken.

This is the same shape as the `block_min_size` precedent already in the payload at
`serializers.py:818-821`. `deploy.ps1` ships both halves together anyway, so the window is
theoretical—but a viewer holding a cached bundle is not, which is why it is a requirement
and not a nicety.

### 3.6 Staleness and dwell are different questions and only one of them is this task's

`since` cannot distinguish a genuinely 3-hour-old regime from a regime frozen by a dark feed.
It is not supposed to. The `ts` field on `CobSnapshotEvent` in `frontend/src/types/events.ts`,
plus the existing `bumpAsOf(finiteNumber(ev.ts))` in
`frontend/src/features/flow/useFlowLive.ts`, already carry feed freshness for this card. **Do not
add a staleness field here** and do not conflate the two; a long dwell is a market fact and a
stale feed is an infrastructure fact, and merging them would make both unreadable.

### 3.7 How to read the chip, recorded so every later surface tells one story

The operator asked for a reading guide after sign-off. It lives here because the chip, the
caption and the `title` copy must stay consistent with one story, and because the implementer
writing §6.3's strings should know what they mean, not only what they say. Nothing in this
section changes the diff; it is the contract the strings serve.

The chip reads like `UPTREND +4.2t · 12m` over the caption `book drift · not price`.

| Part | What it is | What it is not |
|---|---|---|
| `UPTREND` | Where resting depth is migrating, relative to the live mid | A price call |
| `+4.2t` | The book's centre-of-mass drift in ticks, signed, unclamped | A probability or a score |
| `12m` | How long the label has held (the dwell) | Feed freshness—`ts` owns that, per §3.6 |

**The sentence that carries the whole card:** the chip describes the order book, not the tape.
`UPTREND` means depth is stacking toward or above the mid—bids climbing, asks pulling away—and
price can fall through every minute of it. When the chip and the tape disagree, the
disagreement is the information: `UPTREND` into a decline is the book leaning against the
move, which is what absorption into a decline looks like, not a broken indicator. That misread
is defect A, and it is why the caption is permanent rather than hover-only.

**Why ticks instead of the old confidence:** the confidence is `avg_shift / 5` clamped at 1.0
with a 0.60 floor on trend labels, so a book leaning 5 ticks and one leaning 15 ticks printed
identically, and 84% of UPTREND prints were exactly `1.00` (§3.1). The tick figure is the same
measurement before the clamp destroys it. The trend threshold is 3.0 ticks, so `+3.1t` is
barely qualifying and `+9t` is emphatic; the number keeps discriminating exactly where the old
index went blind.

**What the dwell buys:** the trend labels run a quarter hour at the median (UPTREND 1,125 s,
DOWNTREND 916 s, BREAKOUT_IMMINENT 873 s), while TRANSITIONAL and RANGE turn over in seconds
to a couple of minutes, and every label has a minimum under 15 s
(`docs/market-dynamics-ledger.md` §1.5). So a label seconds old is noise until proven
otherwise, and one that has held past its median is established: `12m` against `40s` on the
same label is a different market state, and the dwell is the only place the card shows which
one is on screen. A long dwell is a market fact; a frozen feed is an infrastructure fact and
stays on `ts`, per §3.6.

---

## 4. Blast radius and deploy ordering

### What is touched

| Path | Kind | Goes live on |
|---|---|---|
| `src/booksmart/indicators/liquidity/dynamics.py` | code | rebuild + recreate |
| `src/booksmart/core/types.py` | code | rebuild + recreate |
| `src/booksmart/websocket/serializers.py` | code | rebuild + recreate |
| `frontend/src/components/Badge.tsx` | code | `deploy.ps1` build + caddy recreate |
| `frontend/src/features/flow/modules/CobModule.tsx` | code | same |
| `frontend/src/types/events.ts`, `types/guards.ts` | code | same |
| `tests/`, `frontend/src/**/*.test.tsx` | tests | never deployed |

### What is NOT touched, stated so nobody goes hunting

**No** `config/`, **no** `skills/`, **no** `.env.prod`, **no** `deploy/Caddyfile`, **no**
`scripts/docker_autoheal.ps1`. All five of this repo's live-from-the-tree hazards are out of
scope. There is no deploy-ordering trap in this batch beyond the ordinary one.

### The one frontend rule that will bite

⚠️ **Never run a bare `npm run build`.** `frontend/dist` is bind-mounted into the running caddy
container and served to the public TLS edge per request, with no image, no restart, and no gate.
`package.json:8` has no `outDir`, so vite's default `dist` *is* the live mount. Check the
frontend with `npx tsc -b` and `npx vitest run`, which touch nothing, and let
`scripts/deploy.ps1` produce the only build that is allowed to make a `dist`—it builds into
`dist.next`, aborts there on failure without touching a container, and swaps atomically.

### Two things that will cost a round trip at this batch's own deploy

Both measured by the session that ran the 2026-09-01 21:14:34Z batched deploy, and passed over
on 2026-09-02. Recorded here rather than in the reply, because a reply dies with the window.

- `deploy.ps1` aborts at preflight with `ERROR: CADDY_DOMAIN is not set in this shell`. The key
  is absent from `.env.prod` by design, and shell state does not persist between tool calls, so
  set `$env:CADDY_DOMAIN` in the **same call** as the script and read the value off
  `booksmart-caddy-1`. The abort is clean and touches no container.
- `BookSmartDockerAutoHeal` is enabled and Ready. Disable it around the deploy with a re-enable
  in a `finally`. ⚠️ `Test-MarketClosed` is **weekend-only**
  (`scripts/market_window.ps1:50-53`), so the daily 21:00-22:00Z CME break is not
  market-closed to that script and buys no protection.

### The live-signal-path change

C2 (the confidence hoist) changes what `prompt_builder.py:1455-1458` renders into the macro and
specialist prompts. That is the live trading path. It gets a council review, not a phase
review—see §9.

### The stored column changes meaning, if C7/C8 ship

`window_seconds` changes meaning **at the deploy, not at the commit**. This repo has been burned
by exactly this once: `sample_count` changed meaning mid-column and the boundary turned out to
be the F14 *deploy*, not the commit sha, which cost a later analysis real time. So if C8 ships,
record the deploy timestamp in `docs/market-dynamics-ledger.md` and in the `Dnnn` row, and say
plainly that rows before it carry the nominal 1200.0 and rows after carry a measured span.

**Change the column in place; do not add a second one.** The old value is a pure constant fully
recoverable from `sample_count * frame_interval_ms`, so nothing is lost, and adding a column to
preserve a derivable constant is the accumulation the design principles forbid.

⚠️ **There is a SECOND stored surface and this section missed it. Found by the C8 council (opus
M7), confirmed by reading the call chain, and traced in §11.2 hop 6.** The whole context dict is
gzipped into `signal_attempts.context_gz`, `heatmap_dynamics` with it, so every attempt row
carries `signal_horizon` too. It is worse than the column in one respect and better in another.
Worse: a gzipped blob **cannot be split by query**, so a later study cannot ask the table which
rows carry the constant and which carry a span; the deploy timestamp is the only discriminator
and it lives outside the data. Better: the same recovery holds, since the pre-deploy value is the
constant `STRUCTURAL` on every row without exception. **So the ledger entry names both surfaces**,
and it is the ledger rather than the column comment that has to carry it, because nothing in the
blob can.

---

## 5. Commit sequence

Red before green is binding for behaviour changes here, and the evidence is the commit: the
failing test is committed **on its own, first**, so the red state is in git history. Eight
commits for four changes is the mechanical consequence of that rule, not scope.

| # | Commit | Kind | Review |
|---|---|---|---|
| C1 | red: regime confidence is latched at the transition | test only, must fail | none |
| C2 | fix: publish the regime magnitude on every evaluation | **live signal path** | council (§9) |
| C3 | red: summary carries no shift or dwell | test only, must fail | none |
| C4 | feat: ship shift ticks, basis, and dwell on the COB wire | additive | phase |
| C5 | red: the COB chip shows a clamped confidence | test only, must fail | none |
| C6 | feat: chip reads label, shift in ticks, and dwell | display | phase |
| C7 | red: window seconds is nominal, not measured | test only, must fail | none |
| C8 | fix: measure the regime window from the frame span | **event horizon** | council, conditional (§9) |

**C1-C6 ship as a batch. C7/C8 are droppable and unpick nothing**—that is the answer to
"overkill". If the batch feels large when C6 lands, stop there and leave §10.4's row.

Commit subjects above are already inside the 72/50 gate and carry no em dash, which
`scripts/hooks/commit_msg_check.py:133` rejects. No AI attribution footer, per the global rule.

---

## 6. The code

### 6.1 `src/booksmart/indicators/liquidity/dynamics.py`

**(a) `__init__`, after the existing `self._regime_confidence` line at `:130`.** The confidence
keeps its `0.0` initial value; the existing test at `tests/test_liquidity_indicator.py:1307`
pins that and there is no reason to widen the diff. The three new fields init to `None` because
`frontend/src/lib/guard.ts` is explicit that absent must never be coerced to `0`, and a
`0.0`-ticks reading is a real reading.

```python
        self._regime_confidence: float = 0.0
        self._regime_shift_ticks: float | None = None
        self._regime_shift_basis: str | None = None
        self._regime_since: datetime | None = None
```

**(b) `_RegimeScalar` at `:33`, and `_regime_scalar` at `:191-209`.** C8 only. This is a plain
tuple alias, not a NamedTuple, so both consumers destructure positionally and the monotonic
stamp goes last to keep those edits to one `, _` each.

```python
_RegimeScalar = tuple[float, float, float, float, float, float]
```

`on_frame` already reads the clock once into `now_mono` at the top of the method. Pass that
down rather than calling `time.monotonic()` a second time, so every field of one frame shares
one clock read:

```python
    def _regime_scalar(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        mid_price: float,
        now_mono: float,
    ) -> _RegimeScalar:
        ...
        return (bid_com, bid_vol, ask_com, ask_vol, mid_price, now_mono)
```

and at the call site in `on_frame` (currently `dynamics.py:159`):

```python
        self._regime_frames.append(
            self._regime_scalar(bid_levels, ask_levels, mid_price, now_mono)
        )
```

**(c) The two unpack sites inside `_detect_regime`.** C8 only. One `, _` each:

```python
            for bid_com, bid_vol, _, _, mid, _ in frame_slice:
```
```python
            for _, _, ask_com, ask_vol, mid, _ in frame_slice:
```

**(d) The classifier branches.** C4. Each branch gains one line, assigning the statistic its
own confidence formula consumes, per §3.2. Nothing else in the branch changes.

```python
        if max_shift < range_max:
            new_regime = "RANGE"
            confidence = max(0.3, 1.0 - max_shift / (range_max * 2))
            shift_ticks, shift_basis = max_shift, "max"
        elif bid_shift > trend_shift and ask_shift > trend_shift:
            new_regime = "UPTREND"
            confidence = min(1.0, avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif bid_shift < -trend_shift and ask_shift < -trend_shift:
            new_regime = "DOWNTREND"
            confidence = min(1.0, -avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif abs(bid_shift) > breakout_shift or abs(ask_shift) > breakout_shift:
            new_regime = "BREAKOUT_IMMINENT"
            confidence = min(1.0, max_shift / (breakout_shift * 2))
            shift_ticks, shift_basis = max_shift, "max"
        elif avg_shift > trend_shift / 2:
            new_regime = "TRANSITIONAL"
            confidence = min(0.7, avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif avg_shift < -trend_shift / 2:
            new_regime = "TRANSITIONAL"
            confidence = min(0.7, -avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        else:
            new_regime = "RANGE"
            confidence = 0.4
            shift_ticks, shift_basis = max_shift, "max"
```

**(e) The hoist. This is C2, and it is the whole of C2.**

The existing code at `dynamics.py:696-699` is:

```python
        if new_regime != self._current_regime:
            prev = self._current_regime
            self._current_regime = new_regime
            self._regime_confidence = confidence
```

Replace the clamp-and-branch region with:

```python
        confidence = round(max(0.1, min(1.0, confidence)), 3)
        self._regime_eval_count += 1

        # D490. Written on every evaluation, not only at a transition: latching
        # it made a 56-minute-old magnitude read as current on the card and in
        # the specialist prompt.
        self._regime_confidence = confidence
        self._regime_shift_ticks = round(shift_ticks, 2)
        self._regime_shift_basis = shift_basis

        if new_regime != self._current_regime:
            prev = self._current_regime
            self._current_regime = new_regime
            self._regime_since = timestamp
            logger.info(
                "Liquidity regime change: %s -> %s (confidence=%.2f bid_shift=%.2f "
                "ask_shift=%.2f)",
                prev, new_regime, confidence, bid_shift, ask_shift,
            )
```

⚠️ **Delete the `self._regime_confidence = confidence` line from inside the branch.** Leaving
both is the accumulation the design principles forbid, and it would make the mutation in §7 M1
unkillable.

⚠️ **`self._regime_since = timestamp` stays INSIDE the branch.** It is the one field that must
still be transition-scoped—that is what makes it a dwell. Mutation M3 exists to pin it there.

**The naive worry about this hoist is wrong and the plan states so on purpose**, so nobody
re-derives it in review: it looks like the hoist could pair a latched label with a confidence
computed for a different label. It cannot. If the branch is not taken then
`new_regime == self._current_regime`, so the confidence being written is always the one
computed for the label currently held.

**(f) `get_summary()` at `:786-794`.** C4.

```python
    def get_summary(self) -> dict:
        return {
            "regime": self._current_regime,
            "regime_confidence": self._regime_confidence,
            "regime_shift_ticks": self._regime_shift_ticks,
            "regime_shift_basis": self._regime_shift_basis,
            "regime_since": (
                self._regime_since.timestamp() if self._regime_since is not None else None
            ),
            "signal_horizon": SignalHorizon.STRUCTURAL.value,
            **self._last_imbalance,
            "active_stacking": self._filter_recent(self._recent_stacking),
            "active_pulling": self._filter_recent(self._recent_pulling),
        }
```

**(g) `reset_session()`, after `:759`.** C4. Miss this and a session boundary leaves a dwell
pointing into the previous session, which is the worst possible reading of that field.

```python
        self._regime_shift_ticks = None
        self._regime_shift_basis = None
        self._regime_since = None
```

**(h) `window_seconds` at `:702-706`.** C8 only, and read §11.2 before writing it.

```python
            frames = self._regime_frames
            window_seconds = (
                (frames[-1][5] - frames[0][5]) if len(frames) >= 2 else 0.0
            )
```

### 6.2 `src/booksmart/websocket/serializers.py`

C4. The `regime` block at `:834-837` becomes:

```python
        "regime": {
            "state": dynamics.get("regime"),
            "confidence": dynamics.get("regime_confidence"),
            "shift_ticks": dynamics.get("regime_shift_ticks"),
            "shift_basis": dynamics.get("regime_shift_basis"),
            "since": dynamics.get("regime_since"),
        },
```

`confidence` **stays on the wire**. It is coming off the chip, not off the payload—the field
still feeds `prompt_builder.py` through a different path, and §10.2's deferred study needs it.

### 6.3 Frontend

**(a) `frontend/src/types/events.ts`, the `CobRegime` interface at `:600-603`.** C4.

```ts
export interface CobRegime {
  state: string | null;
  confidence: number | null;
  /** Ticks of book centre-of-mass drift; the statistic that decided `state`. */
  shiftTicks: number | null;
  /** Which statistic that is: 'avg' (signed) or 'max' (unsigned). */
  shiftBasis: string | null;
  /** Unix epoch seconds at which `state` last changed. Null on an older backend. */
  since: number | null;
}
```

**(b) `frontend/src/types/guards.ts`, `parseCobRegime` at `:365-368`.** C4. Same style as the
sibling `parseCobBalance`—`isObject` first, then per-field primitive guards, never a coerced
default.

```ts
export function parseCobRegime(v: unknown): CobRegime | null {
  if (!isObject(v)) return null;
  return {
    state: str(v.state),
    confidence: finiteNumber(v.confidence),
    shiftTicks: finiteNumber(v.shift_ticks),
    shiftBasis: str(v.shift_basis),
    since: finiteNumber(v.since),
  };
}
```

**(c) `frontend/src/components/Badge.tsx`.** C6. One optional prop, mirroring
`Chip.tsx:12,27,39` exactly.

```tsx
export interface BadgeProps {
  variant?: BadgeVariant;
  children: ReactNode;
  className?: string;
  title?: string;
}

export function Badge({ variant = 'neut', children, className, title }: BadgeProps) {
  return (
    <span className={`badge ${variant}${className ? ` ${className}` : ''}`} title={title}>
      {children}
    </span>
  );
}
```

`Badge.css` needs no change: it sets no `max-width`, `white-space` or `overflow`, so a longer
chip grows rather than clipping. The `.mod-summary` ellipsis rule at `ModuleCard.css:11` applies
only to the collapsed-only `summary` slot, not to `.badge`.

**(d) `frontend/src/features/flow/modules/CobModule.tsx`.** C6.

```tsx
function fmtDwell(sinceEpoch: number | null): string {
  if (sinceEpoch === null) return '—';
  const s = Math.max(0, Math.floor(Date.now() / 1000) - sinceEpoch);
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s / 60)}m`;
  if (s < 86400) return `${Math.floor(s / 3600)}h`;
  return `${Math.floor(s / 86400)}d`;
}

function fmtShift(ticks: number | null, basis: string | null): string | null {
  if (ticks === null) return null;
  // 'max' is a magnitude and has no meaningful sign; 'avg' is signed and the
  // sign is the direction of the drift, so it must survive to the chip.
  const n = basis === 'max' ? Math.abs(ticks) : ticks;
  const sign = basis === 'max' ? '' : n > 0 ? '+' : '';
  return `${sign}${n.toFixed(1)}t`;
}

function headerBadge(regime: CobRegime | null): string {
  if (!regime || regime.state === null) return '—';
  const parts = [regime.state];
  const shift = fmtShift(regime.shiftTicks, regime.shiftBasis);
  if (shift !== null) parts.push(shift);
  if (regime.since !== null) parts.push(`· ${fmtDwell(regime.since)}`);
  return parts.join(' ');
}

function regimeHelp(regime: CobRegime | null): string | undefined {
  if (!regime || regime.state === null) return undefined;
  const stat = regime.shiftBasis === 'max' ? 'the larger side' : 'both sides';
  return (
    `Book structure, not price. ${stat} of the resting book moved its ` +
    `volume-weighted centre of mass by this many ticks relative to the mid, ` +
    `comparing the recent half of the depth window against the older half. ` +
    `The time is how long this label has held.`
  );
}
```

and in the card, the header plus the permanent caption:

```tsx
      badge={
        <Badge variant="neut" title={regimeHelp(cob?.regime ?? null)}>
          {headerBadge(cob?.regime ?? null)}
        </Badge>
      }
```

```tsx
      <div className="muted low" style={{ marginTop: 4 }}>
        book drift · not price
      </div>
```

Place the caption immediately after the `DepthBar` / `EmptyState` conditional and before the
marker block, so it sits under the balance bar and above the markers.

⚠️ **Update the module docstring at `CobModule.tsx:2`.** It currently reads
`Header badge = "{state} {conf}"`, which C6 makes false. This is the file's own contract line
and a stale one here is exactly the "stale mechanism stated as fact" failure this repo keeps
paying for.

### 6.4 The horizon inconsistency

⚠️ **Relayed operator request, 2026-09-02, and it changes this item's status from folded-in to
asked-for.** A second session (`booksmart-terminal-92`) reported that the operator asked for the
`signal_horizon` hardcode to be fixed, and verified the finding independently before relaying it:
`get_summary()` is the only one of four horizon sites that does not derive its value, since
`:729` passes `classify_horizon(window_seconds)` into the published regime event and `:522` and
`:551` use `self._marker_horizon`. Ownership confirmed as this batch's, in C8, with the red arm
in C7 and the council in §9. That session is staying off `dynamics.py` while this batch is open,
because two sessions share this tree with no branches.

⚠️ **One thing the plan does NOT settle, and it is a coding call taken here rather than a
design change.** `get_summary()` has no `window_seconds` in scope, which is why §6.4 stores
`self._last_window_seconds` rather than computing it. Before the first evaluation that value is
`0.0`, and `classify_horizon(0.0)` is **TACTICAL**—a different arbitrary answer from today's
arbitrary `STRUCTURAL`, not a correct one. Resolve it in C7/C8 and put the choice in front of the
C8 council explicitly instead of letting it pass as a detail.

C8's companion. **§11.2 came back clean, so apply this with C8.** `dynamics.py:790` hardcodes
`SignalHorizon.STRUCTURAL.value` while the event computes `SESSION` from the same window. By
`classify_horizon`'s own bounds the hardcode is wrong. The fix is to compute it:

```python
            "signal_horizon": classify_horizon(self._last_window_seconds).value,
```

which needs `self._last_window_seconds: float = 0.0` in `__init__` and a write alongside the
magnitude in §6.1(e).

**What §11.2 settled, and it cuts both ways.** No consumer branches on this field, so the change
cannot alter a decision anywhere. It is still not cosmetic: the dict reaches the liquidity
specialist through `context_engine.py:154`, and `runtime.py:686-696` renders the whole payload
into that specialist's prompt, so today the model is told `STRUCTURAL` about a window the
classifier calls `SESSION`. Fixing it changes prompt text on the live model path, which is why
C8 keeps its council review in §9 rather than dropping to phase review.

---

## 7. Mutation matrix

`pin-the-defect` binds. Every guard gets a mutation, applied, killed, reverted, and reported. A
green test only proves the test and the code agree.

| # | Mutation | Must kill |
|---|---|---|
| M1 | Put `self._regime_confidence = confidence` back inside the `if` branch | C1's test |
| M2 | In the `UPTREND` branch, write `max_shift, "max"` instead of `avg_shift, "avg"` | C3's basis test |
| M3 | Move `self._regime_since = timestamp` out of the `if`, onto every evaluation | C3's dwell-does-not-move test |
| M4 | `fmtDwell` returns minutes for `s >= 3600` | the `2d` / `3h` arms |
| M5 | Drop `shift_ticks` from the serializer `regime` block | C3's serializer test |
| M6 | Drop the `reset_session` reset of `_regime_since` | the session-boundary arm |
| M7 | (C8) `window_seconds = frames * interval` again | C7's test |

**Three things this repo has been caught by before, all of which apply here:**

- **M3 needs its own arm and it is the one most likely to be missing.** A test that only asserts
  `since` is *set* passes under M3. The arm has to assert `since` does **not** move across a
  same-label re-evaluation. Without it M3 survives and the dwell silently becomes an age-of-last-
  evaluation, which would read as a 5-second-old regime forever.
- **Count arms by side of the boundary, not by count.** `fmtDwell` needs 59/60, 3599/3600 and
  86399/86400. An arm written to sit *near* a boundary does not pin where the boundary *is*.
- **A new guard can unpin an old one.** After C2 lands, re-run the whole existing mutation set
  for `_detect_regime`, not just the new arms. Specifically check that a mutation zeroing the
  confidence is still killed by the pre-existing test at
  `tests/test_liquidity_indicator.py:1307-1343`.

**On that pre-existing test:** its four assertions all survive C2 unchanged—`0.0` initially
holds, `0.0 < c <= 1.0` after a change holds (the clamp floor is 0.1), the summary/attr
identity holds, and `0.0` after reset holds. Only its docstring goes stale
(`"set on regime change"` → set on every evaluation). Fix the docstring in C2, do not touch the
assertions.

**On `CobModule.test.tsx`:** no assertion in it is coupled to the badge text. Its five
`container.textContent` checks target `'no book data · market closed'`, `'book empty'`,
`'BID 55%'`, `'no stacking or pulling yet'` and `'STACKING'`. So C5 must add a **new** test; C6
will not break an existing one. Its two `CobView` fixtures set
`regime: { state: 'RANGE', confidence: 0.7 }` and will need the three new fields added to
typecheck.

---

## 8. Verification

Run and paste the output. Not "tests pass".

```bash
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

⚠️ **`PYTHONPATH=src` is mandatory here**—the editable install points at the sibling repo, so
without it you are testing the wrong tree.

⚠️ **`--no-cache` is load-bearing and dropping it silently voids the gate.** Ruff's cache is
keyed on mtime, so a file nobody has touched keeps returning whatever verdict was written for
it. The failure direction is a false *clean*, and it is silent by construction because the
check's pass is empty output.

Frontend, from `frontend/`:

```bash
npx tsc -b
npx vitest run
npm run check:no-legacy-client
```

⚠️ **Not `npm run build`.** See §4.

Before the first hypothesis about anything that misbehaves, and before reporting any gate as
clean: **probe the shell with a side effect, not with `echo`.** A tool that accepts every call
and executes nothing returns exactly what a passing gate returns—empty output—and this repo
has had four review legs run with no instrument at all for that reason. Write a file and
`Test-Path` it.

---

## 9. Review routing

**Implementer effort, stated because the routing rule makes the planner flag it: `high` for
C1, C3-C7; `xhigh` for C2 and C8.** Those two change what the macro and specialist prompts
read on the live model path, which is the escalation rule's first surface, and the councils
below review them but do not implement them. No schema migration, concurrency change or
irreversible data operation is in this batch, so nothing else escalates.

- **C2 → `opus-reviewer` council** (Opus 5 max plus Codex, both legs launched concurrently by
  the caller so blindness is a property of the harness). It changes what the macro and
  specialist prompts read. That is the live signal path.
- **C4, C6 → `opus-phase-reviewer`** at xhigh. Additive wire fields and display.
- **C8 → council. The condition resolved to yes.** §11.2 asked whether the horizon can move for a
  real measured span. It can: the measured feed-lateness peaks of 1,440 to 2,791 seconds sit
  either side of `classify_horizon`'s 1800s boundary, so a measured window flips `SESSION` to
  `STRUCTURAL` under degradation that this repo has already recorded. §11.2 also found the value
  is rendered into the liquidity specialist's prompt. Both put C8 on the live model path.

**Write every gate report to a tracked file before the next action**—`docs/<subject>-<gate>.md`
plus the matching `!docs/…` line in `.gitignore`, because `docs/*` is ignored. A reviewer here
returns findings and not edits, so an unwritten report exists in one context window and a
compaction destroys it silently. A summary is not the artifact and a grep over it is not the
artifact.

**Log the dispatch in this file's STATUS `NEXT` in the same turn you launch it**, carrying the
four facts a resume cannot re-derive: the report path, the commit the agent is reading (its
findings cite lines against that revision, so a citation resolves with `git show <sha>:<path>`
and not against the working copy, which will have moved), the scope it was given, and the one
`ls` that shows whether it left anything behind.

---

## 10. Records to write

### 10.1 The `Dnnn` is **D490**, and it is already written

Allocated and committed by the planning session. The row is in `docs/work-inventory.md`, next to
D489. It carries the chip design ruling, the fact that both calls were recommendations of mine
that the operator ratified rather than decisions the operator took, the measured saturation that
justifies dropping the confidence from the chip, the honest limit of that measurement (transition
rows only), and the `classify_horizon` boundary that makes C8 the risky commit.

**The implementer allocates nothing.** Cite D490 and move on. The code comment in §6.1(e) already
does.

⚠️ **Worth knowing why this nearly went wrong, because the same trap is one grep away for anyone
here.** The first grep for the highest number used `^\*\*D\d+\*\*`, anchored at line start, and
returned exactly one hit—**D453**, at `docs/work-inventory.md:2402`, which is a *citation in
prose*, not a row. Rows are `| **Dnnn** | ...` and so never match a start-of-line anchor. The real
maximum was **D489**, thirty-six numbers higher. A second pass over all `**D\d+**` occurrences
caught it. `docs/work-inventory.md` is the only allocator—never allocate in a sprint file, and
re-grep immediately before the edit, because two sessions share this working tree with no branches
and a nine-number block was claimed by the other session inside a single turn on 2026-08-13.

### 10.2 Deferred, with a row: does the confidence decay mid-regime?

`liquidity_regimes` stores transitions only, which is precisely why §3.1's argument has the hole
it has. A periodic sample—one row per N evaluations, or a rolling in-memory min/max carried on
the transition row—would settle whether a live confidence decays toward the 0.60 floor before
a flip, which would make it a leading indicator rather than a restatement. **That is a new
capability, not a defect fix, and it is out of this task's scope.** The row is **DE-46** in
`docs/work-inventory.md`'s DEFERRED EVALUATIONS table, written at finalization; its gate is
the instrument itself.

### 10.3 Deferred, with a row: `title` is hover-only

No touch, no keyboard. The permanent caption in §3.4 is what makes this tolerable. If a real
tooltip primitive is ever built, this chip is a consumer. The row is **DE-47**, next to DE-46;
its gate is that primitive existing.

### 10.4 If C7/C8 are dropped

Leave a row saying the stored `window_seconds` is a nominal constant that under-reports a
degraded-feed window, and that `classify_horizon`'s 1800 s boundary sits above it, so the
stored `signal_horizon` reads SESSION where the true span would read STRUCTURAL.

### 10.5 The ledger

`docs/market-dynamics-ledger.md` §1.5 already carries the dwell distribution and the
confidence-saturation measurement from the investigation. **Add nothing there for C1-C6:**
those are code changes, not things learned about the tape. C8 adds one entry, because a measured
window span replacing a nominal one *is* a fact about the tape, and it carries the deploy
boundary per §4.

---

## 11. Open

**Nothing. Both items closed 2026-09-01, before implementation started.** The implementer waits
on no one. They are kept below rather than deleted because 11.2's answer changes what §6.4 is
worth, and because its second half is a hazard the naive reading of C4 gets backwards.

### 11.1 The caption wording: SIGNED OFF, unchanged

`book drift · not price` is my wording, and card copy is text a human reads as the product, so
it went to the operator. Signed off on 2026-09-01, no change requested. Apply §6.3(d) exactly as
written. Per D298 the wording stays **mine**: ratifying a recommendation is not authoring it, and
the attribution is what keeps the bar on the next one honest.

### 11.2 The hardcoded horizon: measured, and it is worse than carried-and-ignored

**Nothing branches on it. §6.4 stays a one-line correctness fix and stays inside this batch.**
But it is not inert either, and the second half below is the part that was not obvious.

The trace, end to end, by grep over `src/` rather than by the knowledge graph:

| Hop | Site | What it does with `signal_horizon` |
|---|---|---|
| 1 | `src/booksmart/indicators/liquidity/dynamics.py:790` | writes the constant `STRUCTURAL` |
| 2 | `src/booksmart/indicators/liquidity/heatmap.py:520-521` | `get_dynamics_summary` returns the dict whole |
| 3a | `src/booksmart/main.py:5611` into `serialize_cob_snapshot` | reads `regime` and `regime_confidence` only (`serializers.py:834-837`). **Never reaches the wire** |
| 3b | `src/booksmart/indicators/liquidity/heatmap.py:696-713` | `get_heatmap_summary` nests the dict under `"dynamics"` |
| 4 | `src/booksmart/ai/context_engine.py:154` | becomes `ctx["heatmap_dynamics"]` |
| 5 | `context_engine.py:201`, `mech_dimensions.py:595`, `prompt_builder.py:1540`, `signals/trigger.py:228`, `signals/bias_tracker.py:678` | all five read **named fields**. None names `signal_horizon`; a whole-`src/` grep returns no hit in any of the five |
| 6 | `ai/orchestrator.py:1273` -> `:2016` -> `signals/attempts.py:180` -> `:72-85` | the same `ctx` is handed to `record_attempt(context=ctx)` and **gzipped whole** into `signal_attempts` |

So no branch, anywhere. `prompt_builder._strip_horizon_label` is not even applied on this path,
because there is nothing on it that reads the label.

⚠️ **Hop 6 was missing from this table until the C8 council found it (opus M7), and hop 1 is now
a measured value rather than the constant it says.** Confirmed by reading rather than taken on
report: `ctx = await self.context.build_context(instrument)` at `orchestrator.py:1273` is the same
dict hop 4 names, `_record_attempt_safely` passes it as `context=ctx` at `:2016`, and
`_compress_context` gzips it whole. **Why it matters for §4 rather than for §6.4:** the prompt is
transient and the digest is per-cycle, so both forget the wrong value on the next tick. A gzipped
`context_gz` blob does not, and it **cannot be split by query afterwards**, so every attempt row
written before the deploy carries the constant and every row after carries a span, with nothing in
the row saying which. The deploy is the only boundary, which is what §4 already says for the
`liquidity_regimes` column and now has to say for this one too.
🔑 **Opus M6, the other half.** `_state_digest` (`runtime.py:654-657`) hashes every key of
`get_summary()`, so the horizon was a dead constant in the digest and is now a live term. A
rate-driven flip therefore buys one LLM call. That is the fix working rather than a regression -
it is the same argument §11.2's corollary already settles for the unlatched confidence - and the
frequency is bounded by how often a span crosses 60s or 1800s, which is rare on a healthy feed and
is exactly the case OPEN item 5 is about.

**The half that matters, and it strengthens §6.4 rather than excusing it.** `heatmap_dynamics` is
a member of `OWN_PAYLOAD_KEYS["liquidity"]` (`src/booksmart/ai/specialists/registry.py:272`), and
`src/booksmart/ai/specialists/runtime.py:633` takes the **whole dict** by field name. That payload
feeds two things, per its own docstring at `:621`: `_state_digest` (`:654-657`, which hashes
`f"{field}={value!r}"`, so every key of `get_summary()` is cache substrate), and
`_render_evolution_block` (`:686-696`), which puts the same payload **into the liquidity
specialist's prompt**. The wrong `STRUCTURAL` is therefore shown to the model on every cycle. It
decides nothing, and it is still a false statement in a prompt, which is the cheaper of the two
failures but not a non-failure.

🔑 **And the corollary that de-risks C4, which reads the other way from the obvious worry.** The
obvious worry is that `regime_shift_ticks` changes on every evaluation, so adding it to
`get_summary()` would blow the liquidity specialist's on-change cache. It cannot: the digest is
**already** unique per cycle, because `get_summary()` splats `**self._last_imbalance`
(`dynamics.py:791`) and that dict carries `bid_total`, `ask_total`, `near_bid`, and `near_ask` as
raw summed book volumes rewritten on every frame (`dynamics.py:612-623`). The three new fields
plus the unlatched confidence add no invalidation pressure that is not already saturated. **Do
not "protect" the cache by withholding a field from `get_summary()`**; there is nothing left to
protect, and the wire and the prompt both need the field.

⚠️ **Corrected by the C2 council, 2026-09-02: saturated is a RATE, and this paragraph asserted it
as an ABSOLUTE.** The Codex leg raised it as a blocker and demonstrated the mechanism with a probe
that pinned all four book sums by hand: `timestamp_only_digest_equal=True` but
`confidence_change_digest_equal=False`, so a confidence that moves alone **does** invalidate. The
Opus leg refuted the same question on frequency and was right about frequency. Both read the code
correctly; they answered different questions. The residual case is real and narrow—every one of the
four integer sums repeating exactly while the window's centres of mass move, which is volume
redistributed across levels at unchanged totals. **It is not a blocker, and Codex's own report is
what settles that:** *"the point of C2 is to give the model the current magnitude, and reusing a
finding computed from the old magnitude would undercut that."* The extra miss is the fix working,
and the alternative is the 56-minute latch D490 exists to remove. The invalidation is now pinned by
`test_regime_confidence_alone_invalidates_the_liquidity_digest` (C2b), so it is a recorded property
rather than a latent one. **The instruction above stands unchanged; only its justification narrows.**

### 11.3 OPEN, for the operator: `regime_since` reaches the model as a bare epoch

**Raised by the C4 phase review as its one MAJOR, before that agent died. Mechanism confirmed
independently rather than taken on report.** §11.2 above established that `heatmap_dynamics` is
rendered into the liquidity specialist's prompt. What it did not ask is what the three fields C4
adds *look like* once they are there.

They are rendered by `repr`, so the specialist is shown
`'regime_shift_ticks': 3.8, 'regime_shift_basis': 'avg', 'regime_since': 1756795200.0`.
The first two are fine; a tick count and a two-value enum need no unit. The third is a bare Unix
epoch float with no unit and no label, in a prompt whose every other number is in a trader unit.

**Why this is a real finding and not a nit: the same dict already solved this problem, and C4
broke the solution.** A stacking entry is built with **both** representations at
`dynamics.py:481-482`—`"timestamp": timestamp.isoformat()` beside `"timestamp_raw": timestamp`—and
`_filter_recent` strips the raw one at `:806` before the entry is published. So the settled
convention in this exact dict is that **time reaches the model as an ISO string and the machine
form does not travel**. `regime_since` is the first field to leave as a raw number.

**Why it is not fixed here.** §3.3 locks the epoch for the WIRE, and it is right to: the client
subtracts it from `Date.now()`. So the two consumers want different representations of one fact,
which is a design question, and §9 sends a change to what the specialist prompt reads to a council.
The plan is closed. This is the operator's to reopen.

**The recommendation, so the decision is one word rather than a sprint.** Follow the file's own
precedent: keep `regime_since` as the epoch for the serializer, and add `regime_since_iso` beside
it, exactly as the stacking entry does. One line in `get_summary()`, one arm asserting the two
agree, no wire change, no client change, no serializer change. The alternative—stripping the
field from what the specialist sees—costs the model the dwell entirely, which is the one number
D490 measured a 56-minute staleness in.

**Not urgent, and it does not block C1-C6.** Nothing branches on the value; the harm is a model
reading an uninterpretable number, which is a prompt-quality cost and not a correctness one.
