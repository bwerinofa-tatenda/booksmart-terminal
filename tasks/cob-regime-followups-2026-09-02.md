# Six follow-up items from the order book regime chip batch

**Owner of the design:** this file, under **D499**. **Predecessor:** `tasks/cob-regime-badge-2026-09-01.md`,
which is CLOSED and stays closed; nothing here reopens its §3.

**Where this came from.** D490's eight-commit batch closed green and handed the operator six OPEN
items. The operator handed all six back: *"fix the six items, Ill go with your recommendations where
decisions are needed. if a sprint is required plan and pause for a switch to high effort, you are now
on max"*. Per **D298** every call below is mine and stays mine if it proves wrong; the operator
ratified, and ratifying is not authoring.

**Why this file exists at all.** The adjudicating session was on `max`, and the model-routing rule
fires at the investigate-to-implement boundary: a `max` session must not edit `src/` or write a test,
it folds the code into the plan and hands the dispatch over. Five of the six items close on the
decision alone and needed no code. Items 1 and 6(a) need code, so that code is in §4 verbatim.

---

## STATUS

- **STATUS:** ✅ **CLOSED. The deploy landed 2026-09-04T17:48:38Z and C12 is written, so this plan
  has nothing left in it.** The three product processes started within 16.0 ms of each other and all
  three postdate the image at `17:47:43.466222831Z`, so no product carried on under the old code.
  The live GC render inside `booksmart-booksmart-1` is 37515 characters hashing to `50ec4907`, with
  no unresolved token and all four regime fields present, which is the mount, the repository, and
  the byte-identity pin agreeing. The per-product boundary and the single safe cut at
  `2026-09-04T17:48:38.367Z` are in `docs/market-dynamics-ledger.md` §1.5 at `2a81a086`, and the
  do-not-split instruction that section carried is lifted.
  **Everything below this line is the state before that, kept as history rather than struck.**
- **STATUS BEFORE THE DEPLOY:** ⛔ **DEPLOY HELD BY THE OPERATOR, and the C1 blocker is CLOSED.** 📌 **Operator ruling
  2026-09-04, third:** *"we'll hold the deployment until the other sessions are done"*, recorded by
  the peer session at `c1764a7a` in `tasks/operator-rulings.md`, citing this council as the reason.
  So the hold is now a ruling rather than a peer's judgement, and **the deploy pressure that WP1 was
  racing is gone**: the peer also measured that reviewing its heatmap work needs no deploy at all,
  because the Vite dev server serves the working tree and proxies `/ws` to the running stack.
  📌 **Operator ruling 2026-09-04, second:** *"continue switched to xhigh"*, the go-ahead on WP1,
  WP2 and WP5. The `high` tier (C8, WP4, WP3) and **WP1, WP2 and WP5 are all done and committed**,
  and **item 2's prose is re-drafted at §2.2.2** with all three of my recommended edits applied.
  **Everything left in this plan waits on a person**: the operator's edit of that wording, and the
  held deploy that has to run before it may be written to the skill file. The pre-deploy council
  returned REJECT on the C1 clock blocker; that blocker is fixed on `main` now, so the REJECT's
  stated cause no longer stands.
  The batch itself is code complete and gate-green on every gate the plan listed, but §7's list was
  transcribed rather than derived and dropped two checks, one of which refuses the range. Items 1
  and 6(a) shipped, and so did council F4 and leg 2's nine findings. Item 2's prose is drafted, its
  three factual errors are corrected, and it is deliberately NOT in the skill file.
- **LAST UPDATED:** 2026-09-04, after **the C12 boundary was written at `2a81a086`**. No agent is
  running and nothing is outstanding on either session.
  ✅ **ALL SIX ITEMS ARE CLOSED, the deploy has run, and the ledger boundary is written. This plan is
  finished.** The peer session that ran the deploy has confirmed it is idle on this thread.
  ⚠️ **Item 2 landed AHEAD of its image on an explicit operator instruction**, which reverses the
  ordering this plan sequenced it under. See §2.2.2 and `tasks/operator-rulings.md` for the ruling
  and for why the cost is bounded rather than the 2026-08-14 incident repeating.
- **DONE:**
  - `a29c2a36`: **D499** allocated and written in `docs/work-inventory.md`, carrying all six
    adjudications and the frame-rate measurement, plus **DE-50** in the DEFERRED EVALUATIONS table.
    Committed path-scoped and on its own, ahead of everything else, because two sessions share that
    counter and the race is only as long as the gap between the edit and the commit.
  - `fcefbfcd`: this plan, the badge plan's close and its §3.3 correction, and the ledger's fifth
    reading of the book update rate at §1.15.
  - **C-F1**, this commit: the four red arms of §4.2, alone. All four fail on `KeyError`, two on
    `regime_since_iso` and two on `window_seconds`, which is the stated reason. The 6(a) pair uses
    `TestRegimeWindowIsMeasuredNotNominal`'s own `_drive_one_transition()` rather than the
    `_detect_over_span` placeholder §4.2 names, per that section's own instruction to reuse the
    class's arrange.
  - `9ef9ef74`: **C-F2**, the green change, exactly §4.1 and nothing else. Full suite 7465 passed,
    1 skipped; `ruff --no-cache` clean.
  - **C-F3**, the §6 matrix: **all six mutants killed, no arm bought, so nothing to commit.** F1 to
    the ISO arm; F2 to nine arms including the new one; F3 to the reset arm alone, which is the one
    that mattered, since `""` is falsy and only an `is None` catches it; F4 to both 6(a) arms, the
    span arm first, so the equivalence risk §6 flagged did not materialise; F5 and F6 to both 6(a)
    arms. Restore verified byte-identical to HEAD (`git diff --numstat` empty, `git status
    --porcelain` empty) and green after it, per the line-ending case in the harness-defect memory.
    The "a new guard unpins the old guard" re-run does not fire, because no arm was added.
  - **C-COUNCIL**, item 3: **both legs RETURNED, both NEEDS-FIXES.** Leg B failed once on launch
    (PowerShell refuses `<` for stdin, a parser error before `codex` ran) and was **re-dispatched
    rather than resumed**. `e9d29229` tracks both raw legs and un-ignores the consolidated path,
    committed ahead of any fix, because leg A opened by naming its own report as gitignored and
    therefore unable to survive a clean. Consolidation and every disposition:
    `docs/cob-followups-council.md`.
  - **C-F4**, this commit: the red arms for the council's two design findings, alone. The two ISO
    arms are **deleted rather than adjusted**, because leg A's F1 removes the field they pin; the
    two 6(a) arms move to `regime_window_seconds`; and two new arms pin the dwell. All four fail on
    `KeyError`, which is the stated reason.
  - `c71a3cce`: **C-F5**, the backend green. `regime_since_iso` gone, `regime_dwell_seconds` and
    `regime_window_seconds` in. Full suite 7465 passed, 1 skipped; `ruff --no-cache` clean.
  - `6edf576b`: **C-F6**, the frontend red for council F4, alone.
  - `5ec76aaf`: **C-F7**, the F4 green across the wire, the guard and the chip. `since` becomes
    `dwell_s`; `CobRegime.since` becomes `dwellSeconds`; `fmtAge` on the epoch becomes `fmtDwell` on
    the duration. Two arms added for the deploy window, one each side, because an open tab holds the
    previous build and `1756000000` formats as a plausible `20324d` rather than as anything visibly
    wrong. `tests/integration/test_replay.py`'s D490 F10 docstring is corrected in the same commit:
    the naive-parse defect survives into `liquidity_regimes`, but the chip is no longer downstream of
    it, because both operands of the dwell now come off the same parse and a uniform shift cancels.
    Full suite **7466 passed, 1 skipped, 26 deselected**; `ruff --no-cache` clean; `npx tsc -b`
    clean.
  - `db67eae1`: **C-F8**, the one arm the F4 matrix bought. `M17` survived: swapping the chip's
    `!== null` gate for truthiness dropped a **zero** dwell, which is the ordinary first value of
    every new label, since the two stamps are the same instant on a transition frame. The boundary
    table starts at 59s and varies the formatting rather than the gate, so it could not see it.
  - **C-F9**, the matrices, both re-run whole rather than only on the new arms: **9/9** on the wire,
    the guard and the chip (M11 to M19), and **10/10** re-run on the summary (M1 to M10). Final
    restore byte-identical on both. The unpinning re-run did fire this time and cost one arm.
  - `f2c87b44`: the dead reviewer's **partial** report and its own `!docs/` negation, saved
    path-scoped ahead of any fix. It is not a close and does not read as one; its STATUS says
    `in progress` and its OUTSTANDING list is the scope of the re-dispatch below.
  - `e6400b3a`: **C-F10**, the two red arms for the agent's F2, alone. One at the source dict and one
    at the rendered specialist block, which is the seam the defect was reported against. The seam arm
    asserts the dwell is PRESENT as well as the epoch absent, because an empty or absent block would
    satisfy the absence assertion for the wrong reason. Red output printed the defect verbatim:
    `'regime_since': 1788500698.746016` beside `'regime_dwell_seconds': 90.0`.
  - `fb0c01ca`: **C-F11**, the green. `regime_since` leaves `get_summary()`; the attribute stays,
    because it is the dwell's first operand. Seven existing assertions migrate to the duration and
    each gets stronger in the move: the 1e-6 epoch tolerance goes, and the restart arm reads 30.0
    rather than 630.0, so carrying the old instant forward is an order of magnitude out instead of a
    tolerance question. Those edits are D497's SECOND cause, a test correctly objecting to a
    deliberate field removal, not a prefactor's change-detector evidence.
    `tests/integration/test_replay.py`'s F10 docstring is corrected a second time here, because the
    correction at `5ec76aaf` was itself wrong: `get_summary` is not the route to `liquidity_regimes`,
    and the two-hour figure it claimed was never measured. Full suite **7468 passed, 1 skipped, 26
    deselected**; `ruff --no-cache` clean.
  - **C-F12**, both matrices re-run WHOLE a second time, because this change added guards AND deleted
    a path and either can unpin a survivor: **11/11** on the summary (M1 to M10 plus **M20**, which
    re-adds the retired key and dies on exactly the two new arms) and **9/9** on the wire, the guard
    and the chip (M11 to M19). Restore byte-identical on both, `git status --porcelain` carrying no
    source or test path afterwards. No arm bought this time, so nothing to commit.
  - `3632a1c1`: **D502** for the removal, and D501 item 4's false clause corrected in place. One
    commit for two edits because they are in one file and separating them needs interactive staging.
  - `cd133086`: **leg 2 RETURNED**, verdict fix-first, 20 raw findings to 9 verified and 11 refuted,
    four of the nine major. Saved path-scoped with its `!docs/` line ahead of any fix. Bash was ALIVE
    for this run, so it carries real command output rather than a reading review.
  - `86932027`: **the PREFACTOR for V1, alone, touching no test file.** `_dwell_seconds()` is
    extracted out of `get_summary`; suite 7468 either side. Zero forced test edits, so the seam is
    resilient by D497's second axis before any behaviour moves.
  - `2178e507`: **V1 red, alone.** A frame stamped behind the transition. The arm opens with
    `== 50.0, "nothing to invert"` so an absent positive control cannot pass it silently.
  - `9c415382`: **V1 green.** A negative elapsed publishes `None`, not `0.0`, because this same file
    rejects zero for exactly this reason two arms away. The chip's `Math.max(0, …)` STAYS: it is
    still pinned, and an open tab across a deploy is the one reader that can still be handed a
    negative.
  - `d744db23`: **V3 and V6**. V3 is the coverage the migration lost; V6 is the mock fixture nobody
    asserted on; and the zero-boundary arm B16 bought rides the same commit. Suite **7,470 passed,
    1 skipped, 26 deselected**.
  - `64565c97`: **V7, V8, and V9**, three comments citing a record that has since retracted them.
    Zero behaviour; V8 is the one that ships.
  - `f6e6c128`: **V5**, §6.1's mutation register. Twenty mutants plus leg 2's seven, each with its
    site and its edit, so `11/11` and `9/9` stop being counts nobody can re-run.
  - `dde4806e`: **V2**, the council's frozen-dwell mitigation RETRACTED because it does not exist,
    and **DE-51** opened for the computed-freshness work with a tape gate.
  - `a997a088`: **D503**, leg 2's adjudication in full.
  - **Mutation after the fix, both directions, and four of seven survived a first pass:** V3, B10,
    B11, B15, and B16 on the backend (**5/5** after B16 and V3 bought arms); F9 and F11 on the mock
    (**2/2** after F9 bought one). Every restore byte-identical.
  - `e526a8c5` and `deef20db`: **item 2's draft prose** as §2.2.1, plus the sentence-case fix its own
    Vale run asked for. The draft is in this plan and NOT in `skills/specialists/liquidity.md`, which
    is the whole point: that path is a live bind mount and the image emitting four of the seven keys
    is not deployed.
  - **C8, this commit: the sprint's first step, and the gate stops refusing the range.**
    `tests/test_liquidity_indicator.py:1356` becomes a `get_summary()["regime_confidence"]` assert,
    and `:1366` is DELETED rather than converted, because converting it would have produced a line
    identical to the `:1367` that already sat under it. No coverage is lost either way: the summary
    reads the attribute. ⚠️ **Scope is the two ADDED lines and nothing else, deliberately.** The
    same file asserts the same private attribute at `:1342`, `:1343` and `:1379`, and the gate is
    silent on all three because it scores added lines only. Sweeping them would be a change nobody
    asked for against a forward-only gate that is working as designed; they are noted here rather
    than fixed. `122 passed` on the file.
  - **WP4, this commit: the record, and all five of its findings are closed.** Nothing here is code.
    - **C2**: §3's *"The wire is unaffected"* is struck through and corrected. The count of five was
      the only true part of it: `serializers.py:834-843` reads `regime`, `regime_confidence`,
      `regime_shift_ticks`, `regime_shift_basis` and `regime_dwell_seconds`, and **three of those
      five are new since the deployed image**, so the wire moved and the deploy is `deploy.ps1`
      rather than a bare rebuild. §7 already carried the correction; §3 did not, which is exactly
      the shape a reader following the plan front to back would have hit first.
    - **C11**, the key count. `dynamics.py:842-860` is the whole of `get_summary()` and
      **`regime_since` is not in it**, so the deployed-to-HEAD gap is FOUR keys and not five.
      Corrected at §2.2, §2.2.1 and the DONE line above, which each carried the wrong number.
    - **C12**, the ledger. `docs/market-dynamics-ledger.md` §1.5 dated the `window_seconds` meaning
      change at "the C8 deploy of 2026-09-02", which is the day it was WRITTEN; the deploy is held
      and has not run. Every stored row on both surfaces is still on the before side, so a query
      split by that date reads the whole table as post-deploy. The date is removed and the paragraph
      now says the boundary has to be stamped when the deploy runs.
    - **C13**, `replay_feed.py:159`. A **row, not an edit**, as the finding itself asked:
      **DE-56** in `docs/work-inventory.md`. The substitution puts host wall clock into
      `exchange_timestamp`, which this batch made worse by deriving durations from that field, but
      whether the right fix is to refuse the record depends on whether any live fixture reaches the
      branch, and nothing in the file says.
    - **C7** needed nothing: §7's gate list was derived rather than transcribed when the finding
      landed, several commits above.
    ⚠️ **DE-56, not DE-52.** The other session allocated DE-52 to DE-55 under D504 while this
    sprint was paused, so the number in §9.1's WP4 row was stale by four before it was used. Read
    the table, never the plan, for the next id.
  - **WP3, this commit: the small ones, and the `high` tier closes with it.**
    - **C3 code half.** `CobModule.tsx`'s `BASIS_SUBJECT` mapped `avg` to *"both sides"*, which is
      true of UPTREND and DOWNTREND, whose branches require both, and FALSE of TRANSITIONAL, whose
      branch tests the average alone. Both legs probed it, bid +4.9 with ask -1.5 giving a positive
      TRANSITIONAL. `avg` now reads *"the resting book, averaged across its two sides,"*. ⚠️ **The
      FACT is mine and is fixed; the WORDING is the operator's**, marked here rather than smoothed
      away, the same treatment §2.2.1's three corrections got. The map now holds complete subject
      phrases, so the derived `of` splice is an orphan my change created and is removed with it.
      Two asserts in `CobModule.test.tsx` probed on the old string and follow it; both pin the
      mechanism rather than the prose, so neither is a change detector paying out.
    - **C10.** `dynamics.py:648-650` said *"No shipped or tested look-back gets near it"*. The
      `tested` half is false: `test_a_single_frame_publishes_no_window_at_a_short_look_back` sets
      `trend_shift_lookback_frames=4`, so `4 // 4 = 1` and the `max(2, ...)` floor is exactly what
      binds there. The comment now names that test. 🔑 **This is not cosmetic**: leg A's MUT-E
      deletes that floor, it is killed by that one test, and a maintainer trusting the comment
      would have deleted the only guard standing between them and a TACTICAL call off one snapshot.
    - **C14.** §6.1 gains leg A's seven-mutant matrix, with the four at the shift and basis seam
      marked. The finding was that the register said those two fields were unpinned; leg A refuted
      its own hypothesis by mutating them and all four died, so **the defect was in the register,
      not in the suite.** All seven are recorded because §6.1's stated purpose is that the matrix
      can be rebuilt from it alone, and three are covered by nothing in M1 to M20.
  - `b5f96315`: **WP1 red, and it is committed alone.** `tests/test_liquidity_frame_clock.py`, three
    arms, all asserting at a seam a consumer reads. ⚠️ **The red is a `TypeError` rather than an
    assertion failure, and that is not a weak red, it is the defect stated exactly**: the current
    signature has no channel for the event clock at all, so no behavioural red was available to
    write. The assertions are behavioural from the green onward, and the falsification mutant proves
    it by failing on the number.
  - `0aaf011f`: **WP1 green.** `on_book_update(self, order_book, timestamp: datetime)`, required
    and NOT defaulted, because a default falling back to `bbo.timestamp` is the stopgap the design
    principles refuse and would let a new caller reintroduce the defect in silence.
    - ⚠️ **§9's NEXT said "exactly two callers", which was right about `src/` and wrong as a file
      set.** A repo-wide grep returns **eight** sites: `main.py:6493` and `:6504`,
      `scripts/replay_session.py:255`, and five test arranges. All five production-shaped callers
      already sit inside an `isinstance(event, OrderBookEvent | OrderBookSnapshot)` branch and both
      dataclasses carry `timestamp: datetime`, so every one passes `event.timestamp` and nothing
      needed a new source of time.
    - ✅ **The stop condition PASSED, and it is the whole justification for the package. MUT-H**,
      `timestamp = bbo.timestamp` restored while the parameter stays: **killed by both new window
      arms on the number** (`assert 20.0 == 0.0` and its mirror) and **survived by all 179 existing
      tests in the four touched files**. Nothing already written could see the frozen clock, which is
      what the council claimed and what nobody had measured.
    - 🔑 **Two more mutants, because the stamp reaches two independent consumers and one arm cannot
      pin both.** **MUT-J**, `DepthFrame(timestamp=bbo.timestamp)` with the marker left correct,
      **survived 890 tests on the first pass**, so the retained frame's own clock was unguarded; its
      consumer is `_recent_removed_reference_time`, and a frozen one reports a level pulled minutes
      ago as pulled just now. A third arm was written for it at the `recent_removed_levels[].age_s`
      seam and MUT-J then died on `[0.0] == [20.0]`. **MUT-K**, the mirror, kills arms 1 and 2 and
      leaves arm 3 passing. So the split is exact and no arm is redundant.
    - ⚠️ **MUT-L SURVIVES and is recorded rather than fixed: `_refresh_key_levels(mid_price,
      bbo.timestamp)`, 1,094 tests passed.** The code is correct on that path; what is missing is a
      guard. The realistic harm is `maybe_record_hourly_checkpoint(timestamp.hour)` freezing, so the
      clusterer's 8h checkpoint deque stops rotating on whatever hour the best quote last moved in.
      **It is left unpinned on a doctrine ground, not on cost**: the only accessor is the clusterer's
      own, so the arm would have to assert through `hm._clusterer`, which the hygiene gate refuses
      and D497 rates at negative value. `LiquidityKeyLevelEvent` on the bus is the seam that would
      work, and it needs a level to form and then be missed. **DE-57.**
  - `f232a39b`: **WP2 prefactor, alone and touching no test file**, per D497's resilience axis. It
    extracts `LiquidityMarker._reset_regime_state` out of `reset_session` (the deque plus the eight
    values derived from it) and `NatsFeed._announce_feed_gap` out of `_on_reconnected` (warm-up,
    publish, log; the NATS log line keeps its text through a reason prefix). ✅ **The resilience
    measurement is the point and it came back clean:** no test file was touched and none was forced
    to change, `git status -- tests/` returning only the other session's untracked file, with the
    suite at 7494. So neither seam was pinned by a change detector.
  - `6643acc2`: **WP2 red, committed alone.** `tests/test_feed_discontinuity_reset.py`. Arm 1 and
    arm 2 are behavioural; arm 3 is a `TypeError`, which is the same shape as WP1's red and for the
    same reason, that `ReplayFeed` had no channel to the bus at all. ⚠️ **Arm 1 carries its own
    control and it is load-bearing**: the regime is asserted settled BEFORE the rewind, because
    without that check every later assertion passes on a detector that never ran.
  - **WP2 green, this commit.** Three changes, one idea: a discontinuity announces itself on
    `FeedReconnected`, which already has a subscriber running the gap-preserving reset.
    - **C5 first half**, the rewind guard calls `_reset_regime_state()`. Measured before the fix,
      a rewind left `regime` RANGE at confidence 1.0 with a 20.0s window over an EMPTY deque, and
      the detector's own frame floor held it there until frames accumulated again.
    - **C5 second half**, a looping `ReplayFeed` announces its boundary. The guard cannot catch an
      exact-equality restart on its own, which is why the council forbade `<` becoming `<=`.
    - **C6**, the bridge restart announces through the same helper as the NATS reconnect, so no new
      wiring was needed. Unconditional, on the same argument as the `mark_unseeded()` three lines
      above it.
    - 🔑 **Chosen over a per-feed callback list deliberately.** `add_bridge_restart_callback` was
      the available precedent, but routing both through `FeedReconnected` means one notion of a
      gap, one subscriber and one already-tested path; `ReplayFeed` takes the bus by constructor
      injection and `main.py:2304` passes it at the REPLAY branch. Coding call, mine per the
      autonomy rule.
    - ✅ **Six mutants, six killed, and two of them found gaps rather than confirming the obvious.**
      **MUT-M** (rewind clears the deque alone) killed by the reset arm, **survived by 175** others
      including the existing `test_a_backwards_feed_clock_clears_the_window_rather_than_straddling_it`
      — the C1 shape again. **MUT-N** (announce conditioned on `sent`) killed. **MUT-O** (no loop
      announce) killed. **MUT-R** (`reset_session` clears the deque alone) killed by **five existing
      tests**, so that side was already guarded and the extraction is safe from both directions.
      **MUT-T** (announce moved above the not-looping break) killed by a **fourth arm added for it**;
      without that arm a one-shot replay would wipe runtime state at EOF where no clock ever moved,
      which is the missing-side-of-the-boundary failure. **MUT-U** (helper publishes nothing) killed
      twice, once by the new arm and once by the existing `test_on_reconnected_publishes_event_to_bus`.
    - **Gates:** 7526 passed, 1 skipped, 26 deselected; `ruff --no-cache` and `check_encoding` clean.
  - `cfc20788`: **the WP5 report saved path-scoped, ahead of any fix**, per the gate-report rule.
  - `262c68de`: **WP5's fixes.** The fourth arm in `tests/test_liquidity_frame_clock.py` that kills
    MUT-L, **DE-57 closed as refuted** and **DE-58 opened** in `docs/work-inventory.md`, and my four
    dispositions appended to `docs/cob-wp1-wp2-review.md`. The arm is not red-first: adding a guard
    to code that is already correct changes no behaviour, so the mutant IS its red, and it was
    applied, measured on both sides and reverted byte-exactly.
  - `e6450c20`: **item 2's re-draft at §2.2.2**, pushed with `262c68de..e6450c20`. All three of my
    recommended edits plus the measured third cause. Nothing written to the skill file.
  - `3de25a6c`: **the DE-57 lesson in `tasks/lessons.md`**, pushed with `e6450c20..3de25a6c`. It
    records the pattern MAJOR-1 exposed, which is that a deferral's stated REASON is a claim and
    takes the same evidence bar as a fix: the expensive half, proving MUT-L survived 1,094 tests,
    was paid for, and the cheap half was written from memory of the code rather than from the code.
    The memory `feedback-deferred-evaluations-get-a-row` carries the same entry as its third tell.
    **This closes the self-improvement obligation and is the last item of my own in this plan.**
  - `76b365b9`: the operator's approval of item 2's wording, as a ruling row and in §2.2.2.
  - `2006322e`: **ITEM 2 APPLIED.** The two edits of §2.2 to `skills/specialists/liquidity.md`, the
    byte-identity re-pin in `tests/ai/test_wp4_prompt_byte_identity.py`, and the provenance entry in
    `docs/prompt-hash-provenance.md`. Liquidity moves `e6874c14` 32989 chars to `50ec4907` 37515
    chars; the other five specialist renders were hashed BY HAND in one pass and all reproduce their
    pins, which is the split the gate asks for and which a failing assert would otherwise hide.
    Gates: 7541 passed, 1 skipped, 26 deselected; `ruff --no-cache` and `check_encoding` clean.
  - `9220e130`: the ordering ruling in `tasks/operator-rulings.md`, plus this file's §2.2.2 and its
    correction to my own §2.2 claim that the model "would read the gap as a fact about the book",
    which `skills/specialists/liquidity.md:394-396` refutes in its own words.
  - `87f06f90`: the ledger's deploy-START stamp, and deliberately not a boundary. A start is not a
    data boundary, and stamping one would have been the third wrong answer in the family this
    section exists to correct, after a calendar date, and then a commit sha. What it does carry is a
    bracket from below, so every row those processes had already written is on the before side.
  - `2a81a086`: **C12 CLOSED.** The per-product boundary in `docs/market-dynamics-ledger.md` §1.5,
    from the three `StartedAt` values re-measured here rather than transcribed from the deploying
    session and matching it to the nanosecond: NQ `.350151205Z`, ES `.360124997Z`, GC `.366143201Z`.
    A 16.0 ms mixed window and one safe cut at `2026-09-04T17:48:38.367Z`, and the do-not-split
    instruction is lifted. Two cautions ride with it because either would cost the follow-up query
    its answer: an empty 12 to 18 minute warm-up gap after the boundary is the classifier seeding,
    and the column is `public.liquidity_regimes.window_seconds` while the dict key is
    `regime_window_seconds`, with the schema confirmed against `information_schema` rather than
    inferred from the subject. `vale_changed` 0 on changed lines; the file is pure LF and stayed so.
  - **Not mine and not touched:** `frontend/src/features/heatmap/engine/engineBins.test.ts` fails in
    the working tree against the other session's mid-edit `HeatmapEngine.ts`. Dispositive rather than
    assumed: that test imports `bkh2`, `column`, `HeatmapEngine`, `reDerive` and `ring`, and reaches
    neither `types/events` nor the mock fixtures, so nothing in this batch can reach it. Every commit
    above is path-scoped away from it.
- **THE DISPATCHED AGENT IS DEAD, and this line replaces the one that said it was running.** The
  `opus-phase-reviewer` over the implementation half **died on a session rate limit** that resets
  06:10 Africa/Harare (`rate_limit`, HTTP 429, `req_011CehWqx8f3m283kkdyuy7t`, model
  `claude-opus-5`). **It is not a clean loss:** it wrote `docs/cob-followups-implementation-review.md`
  before it stopped, saved path-scoped at `f2c87b44` with its own `!docs/` line ahead of any fix,
  and its own STATUS block reads `in progress` and names what it never reached.
- ✅ **THE FRESH DISPATCH RETURNED, and this line replaces the one that recorded it as running.**
  Report at `docs/cob-followups-implementation-review-2.md`, saved at `cd133086` before any fix.
  Verdict **fix-first**: 20 raw findings triaged to **9 verified and 11 refuted**, four of the nine
  major. It read the original five commits plus this batch's three, and Bash executed for it, so its
  citations carry command output rather than a reading. All nine are closed above. Its F1 and F2 from
  the dead leg were already adjudicated and were not re-litigated; `engineBins` was left alone as
  instructed.
- ✅ **THE COUNCIL RETURNED, BOTH LEGS, and this line replaces the one that recorded them as
  running.** Leg A (Opus 5 max) APPROVE-WITH-FIXES over 24 hypotheses, 18 verified;
  `docs/cob-predeploy-council-opus.md`, written by the agent itself. Leg B (Codex `gpt-5.6-sol`
  xhigh) **REJECT**, 2 blockers, 3 majors, 2 minors; `docs/cob-predeploy-council-codex.md`, copied
  out of its stdout because it ran read-only, which is the fragile step the dispatch line named.
  Both saved path-scoped ahead of any fix, at `04495c7f` and `15125f94`. Consolidation, every
  disposition and the one place the legs disagree: `docs/cob-predeploy-council.md`, `be7109b2`.
  **Five findings were reached independently by both legs**, four with a probe on each side.
  Adjudicated as **D505** at `07d9f00d`, allocated and committed on its own ahead of everything
  else, because the counter is shared with the second session and the race is only as long as the
  gap between the edit and the commit. That row also carries the one correction neither leg reached:
  the cached BBO clock advances on any top-of-book price OR size change, so the failure condition is
  levels 2 and deeper migrating while level 1 holds both its price and its size.
- ⏳ **WP5 IS DISPATCHED AND RUNNING**, logged in the turn it happened per the workflow-log rule.
  One `opus-phase-reviewer` at `xhigh`. The four facts a resume cannot re-derive:
  - **Report path:** `docs/cob-wp1-wp2-review.md`. The `!docs/` negation is already committed, so
    the path is writable and committable. **The one command that says whether it got far enough to
    leave anything behind:** `ls docs/cob-wp1-wp2-review.md`.
  - **Commit it is reading:** `f108459a`, which was HEAD at dispatch. Its citations are line numbers
    against that revision, so resolve one with `git show f108459a:<path>` and NOT by opening the
    working copy, which two other sessions are moving.
  - **Scope it was given:** exactly the five commits `b5f96315`, `0aaf011f`, `f232a39b`, `6643acc2`
    and `f108459a`, checked against what **D505** ruled for C1, C5 and C6 rather than against its own
    taste. Six named questions, the sharpest being whether DE-57's deferral reasoning is sound,
    whether routing both new announcements through `FeedReconnected` resets more than it should, and
    whether arm 1's seven-key projection of `get_summary()` is the contract or a change detector.
    Explicitly out of scope: `frontend/`, and the other sessions' `score_directives` files.
  - **It carries the toolset preflight** (D484), because a silently no-opping `Bash` makes every
    gate report false-clean, and it was told to probe with a side effect rather than with `echo`.
- 📤 **`262c68de` is PUSHED** (`5781c715..262c68de`), so the whole batch through WP5's fixes is on
  `origin/main`. `origin/main` had moved to `5781c715` under a peer while this ran, which is the
  normal state on a shared tree and is why every commit here is path-scoped.
- ✅ **The `score_directives` failure I flagged is SOLVED, and it was neither mine nor a defect: my
  run straddled a third session's red-first sequence.** Measured, three commands, after two full
  suite runs had failed to settle it. The run ended `15:49:06.880Z` and took `251.81s`, so it began
  `17:44:55` local; inside that window the third session committed `90212a65` at **+51s**, a
  **37-insertion, 18-deletion rewrite of `scripts/score_directives.py`**, which is the module that
  test loads by path, then `970cd796` at +60s and `7c7de04a` at +131s adding 21 and 39 test lines.
  Collection runs first, so my process imported that rewrite **partway applied**. The test passes at
  `94cad346`, the last commit before the run started (`23 passed`, checked in a detached worktree
  since removed), and at every commit after. 🔑 **The failing state is in no revision, so no control
  run could ever have reproduced it and both green controls were guaranteed before launch.** The
  file stays the third session's and is untouched. Recorded in `tasks/lessons.md` with the free
  discriminator, which is a `git log --since/--until` over the run's own window rather than another
  suite run.
  ⚠️ **Three corrections to me, all sent to the peer rather than left standing.** My
  *"test-ordering dependency"* line was a hypothesis stated as a reading. My reachability argument
  ruled out my mutant corrupting the test directly and said nothing about residue from a broken
  sibling, which was the hypothesis actually on the table. And I reported **1 failed** from memory
  when the run said **6 failed**; the five were MUT-R's own kills, and dropping them is what made
  the sixth look isolated. ⚠️ **The traceback is gone**: the `Bash` result was truncated to its tail,
  so only `short test summary info` survived. On this tree a full-suite run goes to a file.
- ✅ **WP5 IS RETURNED AND FULLY DISPOSED.** `opus-phase-reviewer` at `xhigh`, verdict
  **APPROVE-WITH-FIXES**, no escalation to `opus-reviewer`. Seventeen raw findings culled to four
  verified and one open question, with eleven refuted. Report saved path-scoped at `cfc20788` ahead
  of any fix; my dispositions are appended to the same file under `# Dispositions` and are marked as
  mine. All four are coding calls under the autonomous-fix rule and none went back to the operator.
  - **MAJOR-1 FIXED.** The finding is against **my own DE-57 row**, not against the code, and it is
    correct: I deferred on the claim that the `LiquidityKeyLevelEvent` seam needs a level to form
    *and then be missed* across `level_removed_hysteresis` refreshes, and `heatmap.py:299` publishes
    `NEW_LEVEL` off `new_prices`, which is **formation alone**. A fourth arm in
    `tests/test_liquidity_frame_clock.py` reaches it with the fixtures that file already had: ten
    captures, a frozen BBO stamp, `get_resting_levels` returning `[]`, no hysteresis arrange and no
    private assert. Clean stamps `14:01:30`, **MUT-L stamps `14:00:00`**, and the three older arms
    stay green under MUT-L, so the new arm is what pins it. Mutant reverted, `git diff --stat` on
    `heatmap.py` empty. **DE-57 is CLOSED as refuted**, with the error named as mine per D298.
  - ✅ **The open question is SETTLED, and the answer is neither branch the reviewer offered.** It
    asked which outage produced C6's `window 2700.3 / STRUCTURAL` straddle, making C6's discharge
    turn on it. **No outage did.** The figure is PROBE 3 of leg A's own harness at
    `docs/cob-predeploy-council-opus.md:46-49`, headed *"forward jump inside the retained deque (no
    reset fired)"*: a constructed 45 minute jump, in the same fenced block as PROBE 1's frozen BBO
    and PROBE 5's looping replay. So C6 is discharged for the class it names, and MINOR-3 is not a
    blocker, because nothing was ever covered on the strength of that number.
  - **MINOR-3 is REAL and becomes DE-58.** C6's trigger is the uptime-derived bridge **process**
    restart only; a Rithmic socket reconnect with the process alive is replayed by the bridge's own
    registries and is invisible to Python (D495), and NATS stays up through it. Deferred because
    detecting the cause needs a C# bridge change on the Rithmic path and detecting the effect needs
    **DE-51's** blocked tape-silence measurement. One threshold closes both rows.
  - **MINOR-1 RECORDED, not fixed.** Measured on the running container: `FEED_MODE=nats`,
    `REPLAY_LOOP=false`, `REPLAY_FILE=` empty, so it is opt in twice and production carries neither.
    The INFO alert is a true statement; only the flapping WARNING is wrong, and it needs two loop
    boundaries inside 30 minutes. Not fixed because the fix's load-bearing half is a branch in
    `on_feed_reconnected`, a closure in `main.py` no test can call, and the one existing test of that
    handler AST-parses the source, which D497 rates at negative value.
  - **MINOR-2 ACCEPTED.** A recreate bouncing NATS and the bridge fires twice, and the alert's
    statement is true: two components did reconnect. Suppressing it means recalibrating a live alert
    threshold with no measurement behind it.
- ✅ **ITEM 2'S PROSE IS RE-DRAFTED at §2.2.2**, applying all three of my recommended edits, which is
  the last piece of work in this plan that did not need the operator. What it needed from WP2 was
  measured rather than assumed: `_reset_regime_state` restores the cold shape exactly, so the block
  now tells the model that "UNKNOWN at 0.0" has three causes it cannot tell apart.
- ▶ **NEXT: nothing. This plan is closed.** The three things this field waited on have all happened:
  the operator approved §2.2.2's wording as drafted, then overruled the sequencing so it was applied
  at `2006322e` ahead of its image, and the deploy that resolves that half-state ran at
  `17:48:38Z`. The C12 boundary is written at `2a81a086` and the split ban is lifted. **The one
  thing left anywhere is outside this plan and needs no work:** the follow-up query over
  `public.liquidity_regimes.window_seconds`, whose two cautions are recorded at the ledger entry
  rather than here, since whoever runs it will be reading that section and not this file.
  ✅ **The old NEXT is kept below as history of what was waiting, because the ordering it names was
  reversed rather than satisfied and that distinction is the ruling.**
- ▶ **NEXT AS IT STOOD BEFORE THE DEPLOY: the operator's edit of §2.2.2, and nothing else in this plan.** 📌 **Operator ruling
  2026-09-04, second:** *"continue switched to xhigh"*, the go-ahead on the three packages the
  `high` bound excluded. **WP1, WP2 and WP5 are all DONE, and so is the re-draft.** Two things wait
  on a person and neither is mine to take:
  - **The wording of §2.2.2**, per *"draft and ill edit"*. It is text a human reads as the product.
  - **Applying it to `skills/specialists/liquidity.md` AFTER the WP1 image is running.** That path
    is a live bind mount, so writing a payload description naming fields the deployed image does not
    emit is live the instant the `Edit` returns. This is D499's forward hazard and is why item 2 was
    sequenced last. Nothing has been written there.
  - ⚠️ **Still held:** the deploy. The operator ruled the hold and nothing here lifts it. C12's
    ledger stamp waits on the real deploy timestamp.
- ⚠️ **A PEER SESSION ASKED TO DEPLOY ON 2026-09-04 AND WAS TOLD TO HOLD.** The reason and the file
  paths went with it. It is the heatmap zoom-bins session, closed and pushed at `2cd312c4`, frontend
  only. **It took the hold and is not deploying; it has put the council's rejection to the operator,
  whose call it is.** What it needed and could not have derived: the council REJECTED this exact
  deploy on C1, which is on `main` now; and `deploy.ps1` builds the image and the SPA from the
  **working tree** and not from `HEAD`, so uncommitted files ship. Nothing under `config/`,
  `skills/`, `alembic/` or `deploy/` is ahead of `origin/main` from this batch, and this session has
  not touched `.env.prod`. **If the operator overrules the hold, §1.5 of the ledger needs the real
  deploy timestamp stamped in the same session**, per C12; the peer will say so before anything runs.
- ⚠️ **My one suspicion in that exchange was WRONG and is corrected here rather than left standing.**
  I flagged `1a7eb547` *"test(directive): pin the balance trend and wait probability"* as possibly a
  red-first test sitting on `main` with its green half uncommitted, which is the state where a
  working-tree build and a `HEAD` build differ. It is not. A **third** session owns it, finished the
  green half and committed `2190ce0b`. The peer verified that independently rather than taking their
  word: a clean detached worktree at `HEAD` runs `tests/ai/test_mech_evidence.py` at **38 passed in
  5.51 s**. I raised it as a question for them to answer rather than as a claim, which is the only
  reason it cost one command instead of a diagnosis.
- 📊 **Two host facts the peer measured, and both argue for the same hold on separate grounds.**
  Available memory is **1,424 MB** against a 32 GB commit limit, which is the starved condition that
  bounced the Docker engine mid-RTH on 2026-08-18, and a deploy build is what bounced it. And it was
  **14:36 UTC, inside the COMEX cash session**. Neither is about this batch, and either alone would
  defer a deploy.
- **F1 and F2 ARE FIXED, both verified independently before acting rather than taken on the agent's
  word.** F1 was a false premise in D501 item 4, corrected in place at the row with the old sentence
  quoted beside it; the disposition survives as a resolution trade. F2 was a live defect and is
  fixed under **D502**: `regime_since` leaves `get_summary()`, red alone at `e6400b3a`, green at
  `fb0c01ca`. Both are coding calls and neither went back to the operator.
- **DONE in the same turn as that dispatch, so a resume does not repeat them:** `a8f01641`
  **D501**, the council's four dispositions plus the corrections, including the one to my own pushed
  C-F2 commit message; `80a0566d` the ledger's §1.15 narrowing (retained unsaturated transition
  pairs, both bias mechanisms, direction not claimed) and the `regime_window_seconds` note on
  §1.5's boundary table; `a6d567e3` the banners on §2.1, §2.4, §2.5, §2.6, §4.1 and §6, and item 2's
  re-scoping. The F3 deploy boundary needed nothing written: `docs/market-dynamics-ledger.md` §1.5
  already carried it, checked rather than assumed. The specialist-cache observation is a line in
  D501's third column rather than a row of its own, because it is an out-of-scope observation and
  not a decision.
- ✅ **THAT TRIAGE IS DONE.** All nine verified findings are closed, seven commits above; five were
  coding calls taken under the autonomous-fix rule and none went back to the operator. **Pushed.**
- **DECIDED:** §2, all six, none of it reopenable by the implementer, as amended in place by the
  council banners. The dispositions live in `docs/cob-followups-council.md` and are recorded as
  **D501**; they supersede §4.1's code, §2.1's shape and §2.4's conclusion. Four design calls are
  mine under D298 and are taken: `regime_since_iso` is **dropped** for a same-clock
  `regime_dwell_seconds`; `window_seconds` is **renamed** `regime_window_seconds`; `regime_since`
  stops reaching the browser at all; and the chip reads a duration rather than subtracting an epoch
  from `Date.now()`. The one thing NOT decided here is item 2's prose, which is text a human reads
  as product.
- **OPEN: two things, and the operator has now answered both.**
  1. **Item 2's wording. Operator 2026-09-04: *"draft and ill edit"*.** So the draft is written and
     committed at `e526a8c5`, as §2.2.1, held in this plan rather than in the skill file for the
     ordering reason under item 2. Three judgement calls inside it are named under the block rather
     than left buried in it. **What is still open is the operator's edit**, and the wording stays
     theirs: this is a draft, not a decision. 🔀 **The operator asked for my recommendation on
     2026-09-04 and it is written at the foot of §2.2.1: re-draft AFTER WP2 rather than editing now,
     because WP2 adds a third cause to the cold-state bullet; promote the frozen-dwell warning to
     its own assertion; and cut the three horizon numbers to one approximate anchor, since they are
     bare literals in another module.**
     ✅ **ALL THREE ARE NOW APPLIED and the re-draft is §2.2.2**, which supersedes §2.2.1's fenced
     block. WP2 landed at `f108459a`, so the dependency recommendation 1 named is discharged. The
     re-draft goes further than that recommendation asked, because measuring what WP2 actually does
     (`dynamics.py:779-794`) showed a post-reset payload is **indistinguishable from a cold start**,
     so the block now says "UNKNOWN at 0.0" has three causes and the model cannot separate them.
     ⚠️ **What is STILL OPEN is unchanged and is the whole of what is open here: the operator's edit,
     and then applying it to `skills/specialists/liquidity.md` only after the WP1 image is running.**
     The wording is theirs. Nothing has been written to the skill file, which is a live bind mount.
  2. **The pre-deploy close belongs to `opus-reviewer` at max, not to this leg**, on leg 2's own
     escalation and my agreement. Two reasons, and they compound rather than repeat: the deploy
     changes what the model reads on the **signal path**, which is the blast radius `opus-reviewer`
     is defined for; and it pairs with a `skills/` edit on a **live bind mount**, where a payload
     naming fields the running image does not emit is live the instant the `Edit` returns and can
     crash-loop all three products at their next process start. `opus-phase-reviewer` covered the
     implementation and is the wrong instrument for an ordering hazard that spans an image boundary.
     ⚠️ **The one thing that must NOT happen is item 2 being edited before that image is running**,
     which is D499's own forward hazard and is why item 2 is sequenced last.
     ✅ **DONE. Both legs returned; the verdict is REJECT and the deploy is held.** The council was
     the right call and it paid: its two blockers are the deploy activation it was escalated for AND
     a live clock defect neither the plan nor three prior review legs had seen. What is open now is
     no longer this item but §9's sprint, which needs the operator's go-ahead and an effort switch.
  3. **§9's sprint, paused, and it is the ONLY thing blocking now.** Five work packages, one of them
     outside this batch's file set. The plan is written; nothing is started. 🔀 **My recommendation,
     given 2026-09-04: GO, at `xhigh` rather than max, with WP4 moved to the front** (§9.2). Two
     measurements taken that day make it safer than §9 as first written: `on_book_update` has exactly
     two callers, so WP1 is two files rather than an open question; and WP1 already carries a real
     stop condition in §9.2, since an existing test killing the reverted-clock mutant refutes the
     premise and stops the work. **One optional addition I would take: at the deploy gate run the
     CODEX leg alone, not a second council** - it is the leg that found the blocker on this exact
     surface after three prior review legs missed it, and one read-only leg over a diff is cheap.
     Declining it leaves `opus-phase-reviewer` over WP1 and WP2 as a defensible close.

---

## 1. The measurement that decides item 5, taken first

`liquidity_regimes.sample_count` is `len(self._regime_frames)`, so two consecutive transition rows
for one instrument where the deque had not yet saturated give the frame rate directly: the change in
`sample_count` over the change in time. Read over `public.liquidity_regimes` with `psql`, 2026-08-04
to 2026-09-02, on pairs where `sample_count` strictly increases, stays under 12000, and the gap is
20 to 3600 s.

GCZ6, 183 pairs:

| Bucket | pairs | median fps | p90 | max | median full-deque span |
|---|---|---|---|---|---|
| overnight | 118 | 2.99 | 4.46 | 6.58 | 4019 s (67 min) |
| RTH 13-18 UTC | 65 | 4.77 | 6.90 | 11.50 | 2516 s (42 min) |
| all | 183 | 3.39 | - | 11.50 | 3535 s (59 min) |

Pooled rate 2.90, p25 2.29, p75 4.53.

Cross-instrument, where the percentage is the share of pairs above the **6.67 fps** a full deque
needs in order to read SESSION rather than STRUCTURAL:

| Instrument | pairs | median fps | % would-be SESSION | median full-deque span |
|---|---|---|---|---|
| GCQ6 | 112 | 2.95 | 2.7% | 4072 s |
| GCZ6 | 183 | 3.39 | 4.4% | 3535 s |
| ESU6 | 345 | 3.12 | 9.9% | 3851 s |
| NQU6 | 320 | 5.32 | 28.1% | 2255 s |

**Two controls came free in the same query.** `min(sample_count)` is exactly **3000** on all four
instruments, which is the `12000 // 4` quarter-rule floor visible in production data rather than read
out of the source. And saturation is ordinary rather than exotic: GCZ6 1035 of 1331 rows sit at a
full deque (77.8%), NQU6 2762 of 3325, ESU6 1241 of 1951, GCQ6 1172 of 1376.

**This is a fourth independent walk at the predecessor's §1.15 rate conflict, and it agrees with the
warm-up family.** The four warm-up timings already in `docs/market-dynamics-ledger.md` §1.5 imply
2.79 to 3.99 fps; the direct median is 3.39. §1.15's instruction not to lift either number stands.

---

## 2. The six decisions

### 2.1 Item 1: the specialist is shown a bare epoch with no unit

🔀 **SUPERSEDED IN SHAPE by the council, D501. What shipped at `c71a3cce` and `5ec76aaf` is
`regime_dwell_seconds` and NO ISO field, and `regime_since` stops reaching the browser entirely.**
The decision below is kept as written rather than edited, because the reasoning it is wrong about is
the reusable part: it treated the epoch's missing UNIT as the defect, and the defect is which CLOCK
the epoch sits on. `_regime_since` is carried from `bbo.timestamp`, so it is the exchange clock, and
the model's block has no same-clock instant to subtract from. The paragraph below beginning "Why the
ISO is sufficient" is true and does not rescue it. Read §2.4's banner with this one; they are one
finding seen from two items.

**DECIDED: add `regime_since_iso` to `get_summary()` and KEEP `regime_since`.**

The epoch cannot be dropped. `websocket/serializers.py:841` reads `regime_since` for the wire, and
`CobModule`'s `fmtDwell` subtracts it from `Date.now()` client-side, which is the whole of §3.3.

- **REJECTED: strip the epoch at `context_engine.py:154` and send the ISO alone.** That creates a new
  divergence seam between what the wire carries and what the model reads, and there is nowhere to
  hang it: `ai/specialists/runtime.py:633` takes the WHOLE `get_summary()` dict through
  `_own_payload`, which is a comprehension over top-level `payload_keys` with no per-sub-field hook.
- **REJECTED: publish a precomputed `regime_age_seconds`.** A third representation of one fact, and
  it is the one that goes stale inside a cached prompt.

**Why the ISO is sufficient rather than merely conventional:** the model already has a "now" to
subtract it against. `_render_evolution_block` (`runtime.py:700`) opens the block with
`ts = ctx.get("timestamp") or ""`. The precedent is in the target file itself: `dynamics.py:490-508`
already publishes `timestamp` as ISO beside a `timestamp_raw` that `_filter_recent` strips at `:826`.

### 2.2 Item 2: the skill never enumerates the regime fields

**DECIDED: extend `skills/specialists/liquidity.md:385` to the predecessor's §3.2 table** - which
branch publishes `avg_shift` under basis `"avg"` signed, and which publishes `max_shift` under basis
`"max"` unsigned.

**This is a deploy-ordering item, not a wording one, and it is sequenced LAST for that reason.**
`skills/` is a live bind mount and `src/` is not, so a skill naming fields the running image does not
emit goes live the instant the `Edit` returns, while the code that emits them waits for a rebuild.
`liquidity.md:394-396` teaches that a field absent for a cycle means that event has NOT occurred, so
the model would read the gap as a fact about the book rather than as a missing deploy.

**The prose comes back to the operator.** It is text a human reads as product, so it is not mine to
take. What is mine, and is settled here, is that it must not land before the image does.

🔀 **RE-SCOPED by the council, D501, and the scope is FOUR keys rather than the two §3.2 names.
Measured from inside the running container on 2026-09-04, not inferred from the plan.** The deployed
image emits exactly `regime`, `regime_confidence` and `signal_horizon`; HEAD emits those plus
`regime_shift_ticks`, `regime_shift_basis`, `regime_dwell_seconds` and `regime_window_seconds`.
**So production carries none of D490's C4 fields at all**, which is a
larger gap than this section assumed and makes the ordering hazard concrete rather than theoretical.

⚠️ **This said FIVE, and listed `regime_since` among them, until 2026-09-04. C11, leg B.** There is
no such key: `dynamics.py:842-860` is the whole of `get_summary()` and it returns seven entries, of
which the regime ones are `regime`, `regime_confidence`, `regime_shift_ticks`,
`regime_shift_basis`, `regime_dwell_seconds`, `signal_horizon` and `regime_window_seconds`. The
detector holds a `_regime_since` internally and publishes the elapsed duration instead, which is
D501's own deliberate choice: a duration is read on the feed clock at both ends, where an epoch
would be read against the browser's. **So the gap is four keys and the total is seven, and the two
numbers are consistent for the first time.** The count mattered because the prose in §2.2.1 was
drafted to name what the model would see.
Command, and it needs `--env-file .env.prod` or compose fails on an unset token; it prints no
secrets, unlike `docker compose config`:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "..."
```

**Three ordering facts the council added, in the order they bite:**

1. **An unresolved `{{token}}` in a `skills/specialists/*.md` file CRASH-LOOPS all three products on
   their next process start**, because the prompt builder refuses a half-filled prompt by design.
   Item 2 adds prose rather than tokens, so this is a guard rail and not a prediction; it is here
   because `skills/` is a live bind mount and the blast radius of getting it wrong is the stack.
2. **Rollback runs the other way.** Reverting the image while leaving the skill edit in place
   recreates the exact defect, since the skill then names five fields the reverted code does not
   emit. A revert of this batch must revert the skill edit FIRST.
3. ⚠️ **~~A final container recreate is required, and a restart is not enough.~~ The second half is
   FALSE and the council caught it (C2, leg B).** `ai/specialists/registry.py:68` is
   `@lru_cache(maxsize=None)` on `load_specialist_prompt`, so a live process holds the old prompt
   text for its whole life; that half stands and is the cached-until-restart half of the `skills/`
   mount hazard. But the cache is **process-local**, so restarting the Python process clears it. A
   recreate is a stronger form of the same activation, not a different one. **What is actually
   required is a process start of all three products after the skill edit**, by whatever means.
   The old sentence is kept struck through because it was about to be executed as written, and a
   deployer who believed it would have reached for the more disruptive operation on a false premise.
4. **The frontend does NOT ship with the image, and §3 and §7 said the opposite** (C2, both legs).
   `serializers.py:837-841` and six frontend files changed, so the wire contract moved and the chip
   needs a built SPA. `scripts/deploy.ps1` builds into `frontend/dist.next`, swaps it onto the live
   caddy mount and force-recreates caddy; **that script is the deploy, and a bare image rebuild
   ships no chip at all.**

#### 2.2.1 Draft prose, for the operator to edit

**Operator instruction 2026-09-04: *"draft and ill edit"*.** So this is a draft and not a decision;
the wording stays the operator's and nothing here is applied. It is held in this file rather than
written to `skills/specialists/liquidity.md`, because that path is a live bind mount and the image
emitting four of these seven keys is not deployed. **Applying it before the image is the one thing
that must not happen** (§2.2, ordering fact 2).

⚠️ **THE COUNCIL FOUND THREE FACTUAL ERRORS IN THIS DRAFT AND ALL THREE ARE CORRECTED BELOW, in
place, with the wrong version struck through beside each.** C3 and C4 were reached by both legs
independently, each with its own probe; C9 by leg B. **The facts are mine and are fixed. The wording
is still the operator's, and the corrections are marked rather than smoothed away precisely so they
can be re-worded rather than merely accepted.** The lesson for the edit: every claim in this block is
a claim about code, and two of the three errors were invariants I asserted from reading the happy
branch rather than the fall-through.

**Two edits, both to `skills/specialists/liquidity.md`.** First, the clause at `:385` gains a
pointer, so the field list and the explanation do not drift apart:

```
`heatmap_dynamics` (active stacking vs pulling, plus the book-regime block below),
```

Second, a new block after the PAYLOAD REALITY paragraph that ends at `:396`. It is written in the
file's own register: capitalised assertion, then the explanation, no emoji, backticked field names.

```
BOOK REGIME INSIDE `heatmap_dynamics`: READ THE BASIS BEFORE YOU READ THE NUMBER
The same payload carries a regime read over recent book history: `regime` (UNKNOWN | RANGE |
UPTREND | DOWNTREND | BREAKOUT_IMMINENT | TRANSITIONAL), `regime_confidence`, `regime_shift_ticks`,
`regime_shift_basis`, `regime_dwell_seconds`, `regime_window_seconds` and `signal_horizon`.
- `regime_shift_ticks` IS ONLY SIGNED WHEN `regime_shift_basis` IS "avg". It measures how far the
  volume-weighted centre of mass of resting size has moved RELATIVE TO THE MID, in ticks, between
  the older and the more recent half of the sample. Under "avg" it is THE AVERAGE OF THE TWO SIDES
  and the sign is the direction OF THAT AVERAGE. Under "max" it is the LARGER OF THE TWO SIDES IN
  ABSOLUTE TERMS, so it is never negative and CARRIES NO DIRECTION AT ALL. A "max" of 3.1 does not
  say the book moved up; it says one side moved 3.1 ticks, and not which side or which way.
- A POSITIVE AVERAGE DOES NOT MEAN BOTH SIDES MOVED UP. Only UPTREND and DOWNTREND guarantee the two
  sides agree, because those are the labels defined on both sides clearing the threshold together.
  TRANSITIONAL is defined on the average alone, so it can publish a positive number while one side
  moved the other way. Do not read a TRANSITIONAL shift as bilateral corroboration.
- WHICH LABEL PUBLISHES WHICH BASIS IS FIXED, so let the label tell you what you are holding.
  UPTREND, DOWNTREND and TRANSITIONAL publish signed "avg"; RANGE and BREAKOUT_IMMINENT publish
  unsigned "max". `regime_confidence` is USUALLY computed from the statistic published beside it,
  BUT NOT ALWAYS: a RANGE reached as the fall-through, meaning the two sides moved too far to be
  quiet and disagreed too much to be a trend, carries a FLAT 0.4 whatever the shift is. So a RANGE
  at 0.4 says nothing about the size of the number next to it, and you cannot invert the confidence
  to recover the magnitude.
- NEVER COMPARE A "max" MAGNITUDE AGAINST AN "avg" MAGNITUDE. They are different statistics over
  the same frames, and "max" is by construction at least the absolute value of "avg". A RANGE at
  0.8 and an UPTREND at 0.8 are not equally strong reads, and the gap between them is not a matter
  of degree.
- `regime_dwell_seconds` IS HOW LONG THE CURRENT LABEL HAS BEEN HELD, in seconds of market time on
  the feed clock rather than wall clock. A long dwell on a read the book keeps confirming is
  corroboration; a dwell of a few seconds means the label has only just flipped and deserves less
  weight than its confidence alone suggests. It is absent until a first transition is detected.
  IT FREEZES WHEN THE FEED GOES QUIET, because it is measured to the last frame received and not
  to now, and nothing else in your payload will tell you that has happened. A dwell that is large
  AND unchanged across cycles may be stale rather than long-held.
- `regime_window_seconds` IS MEASURED, NOT NOMINAL. It is the market time the frames behind this
  read actually cover, which moves with how busy the book has been, so the same buffer spans a few
  minutes in fast trade and the better part of an hour in a quiet session. `signal_horizon` is
  classified straight off it: under 60s TACTICAL, 60s to 1800s SESSION, over 1800s STRUCTURAL. So
  STRUCTURAL says HOW MUCH HISTORY THIS READ IS BUILT ON, and promises nothing about how long the
  call stays good.
- THE COLD STATE IS TWO DIFFERENT SHAPES AND YOU HAVE TO READ BOTH. Before anything has been
  computed, `regime` is the string "UNKNOWN" and `regime_confidence` is 0.0: those two use a VALUE
  to say nothing is known, not absence. The other five are ABSENT instead, per the absence rule
  above, and absent means not yet computed rather than a fact about the book: no evaluation has run,
  or no transition has been detected. So "UNKNOWN at 0.0" is the ordinary look of a warm-up and is
  not a reading of a featureless book.
```

⚠️ **What the council changed in the block above, so the operator is editing the corrections and not
just the prose.** Three claims were measurably false, each is now marked in CAPS at the point of the
fix, and each was an invariant asserted from the happy branch rather than from the fall-through:

| Was | Is | Found by |
|---|---|---|
| "positive is both sides shifted up against the mid" | its own bullet, saying only UPTREND and DOWNTREND guarantee agreement and TRANSITIONAL does not | C3, **both legs**, probes at bid +4.9 / ask -1.5 and bid -0.5 / ask +4.0, both giving a positive TRANSITIONAL |
| "the number and the confidence can never disagree" | the fall-through RANGE's flat 0.4 named as the exception | C4, **both legs**, `dynamics.py:717-720` |
| "`regime_confidence` (0.1 to 1.0)" and one absence rule for all seven | the range dropped from the field list, and a bullet splitting the two value-sentinel fields from the five nullable ones | C9, leg B, cold summary `UNKNOWN / 0.0` |

**Three things in that draft that are calls rather than transcription**, flagged so the operator is
editing with them visible rather than under them:

1. **The basis trap leads**, ahead of the field list's other six keys, because it is the only one
   where a plausible misreading changes a direction. The rest are magnitude or context.
2. **The frozen dwell is disclosed to the model in the prose**, since DE-51 establishes that the
   freshness metadata beside it says `"live"` unconditionally and will not. That is a hedge
   reporting real uncertainty, so it is kept rather than shortened away.
3. **`signal_horizon` is described as a property of the SAMPLE and not of the call.** The name reads
   the other way, which is why the sentence is there at all.

⚠️ **THREE RECOMMENDED EDITS, mine, given to the operator on 2026-09-04 when they asked.** ✅ **ALL
THREE ARE NOW APPLIED, in §2.2.2, which supersedes the fenced block above as the draft.** The
wording still stays the operator's; applying them changes what the draft says about the code, not
whose sentences these are. The block above is kept because the council's three corrections are
marked inside it and re-drafting over them would erase the record.

1. 🔑 **The prose should be re-drafted AFTER WP2, not edited now, and that is a substantive
   dependency rather than a deferral.** The cold-state bullet gives two causes for an absent field
   (no evaluation has run, no transition detected). **WP2 adds a third: a reset happened**, on the
   replay loop boundary or a feed reconnect, since nulling those five derived fields on the clear is
   the whole of WP2's job. Editing that paragraph before WP2 means editing it twice. There is no
   clock on it either way: item 2 now waits on the **WP1** image, not the current head.
2. **Promote the staleness warning to its own CAPS assertion.** *"IT FREEZES WHEN THE FEED GOES
   QUIET"* is currently the tail of a bullet about what the dwell means, at position five. It is the
   only claim in the block the model cannot learn from anything else in its payload, because DE-51
   establishes the freshness metadata beside it reads `"live"` unconditionally, so it is the
   highest-earning sentence in the block and it is buried.
3. **Cut the three horizon numbers to one approximate anchor.** 📊 **Measured 2026-09-04:
   `classify_horizon` is `core/types.py:94-106` and its boundaries are BARE LITERALS `60` and
   `1800`**, in a different module, with nothing connecting them to the skill text. The draft
   transcribes all three correctly today, inclusive upper bound included (`<= 1800` is SESSION), and
   that is exactly the shape that goes stale silently: it is the same defect as the transcribed
   Dockerfile path list and the transcribed gate list this batch already tripped over twice. The
   model already receives `regime_window_seconds` AND `signal_horizon` in the same payload, so it
   does not need the table; it needs the anchor that stops STRUCTURAL being only a word. Say
   STRUCTURAL means more than about half an hour of book history and drop the boundaries. No test
   needed, nothing to drift, nothing lost.

**What I would NOT change: the length.** 45 lines against a prompt of tens of thousands of
characters, and the basis trap alone earns it, because it is the only misreading in the block that
flips a DIRECTION rather than a magnitude.

#### 2.2.2 Revised draft, after WP2, APPROVED AS WRITTEN and now APPLIED

✅ 📌 **OPERATOR RULING 2026-09-04, fifth, and it REVERSES this section's ordering:** *"if its one
file you can continue to make the edits"*, given immediately after they read the four-field table and
the four-step sequence that put the deploy first. **So the block is written to
`skills/specialists/liquidity.md` NOW, at `2006322e`, ahead of its image.** That is the 2026-08-14
shape and it is recorded as such rather than smoothed over, in `docs/prompt-hash-provenance.md` and
in `tasks/operator-rulings.md`, so nobody later reads it as a precedent for writing a mount ahead of
its image by default.

⚠️ **AND §2.2's characterisation of the hazard was OVERSTATED, which I found by re-reading my own
claim rather than from anyone catching it.** It says the model "would read the gap as a fact about
the book". `skills/specialists/liquidity.md:394-396` actually says to read absence as *"not yet"* and
to DEFER or hedge, and the approved block's own last two bullets go further: absence means *not yet
computed*, and `"UNKNOWN at 0.0"` means *no regime read is available*. **So the block defuses a good
part of its own ordering hazard**, and the residual cost is a misleading prompt on a process started
against the old image, not an outage. It carries no `{{token}}`, so the `svi.md` crash-loop is out of
reach: measured two ways, zero added lines containing `{{`, and the gate's own `"{{" not in rendered`
assertion passing on the GC render.

✅ 📌 **OPERATOR RULING 2026-09-04, fourth: the block below is APPROVED with no edits.** Their word
was *"approved"*, given after reading the block in full in the terminal, and it supersedes *"draft
and ill edit"* for this text. **The wording is now settled and is no longer the open item this plan
was waiting on.** What is still open is only the ORDERING, which is §2.2's three ordering facts and
is gated on the held deploy, because four of the seven fields this block describes are not emitted
by the running image: it was created `2026-09-01T21:14:34Z`, and `regime_shift_ticks` and
`regime_shift_basis` landed at `51e5f6ee` (`2026-09-02T06:48Z`) while `regime_dwell_seconds` and
`regime_window_seconds` landed at `c71a3cce` (`2026-09-04T00:28Z`). Recorded here rather than only
in the reply, per the rule that a short answer inside a long exchange is the shape that gets lost.



⚠️ **THIS SUPERSEDES §2.2.1's BLOCK AS THE DRAFT. §2.2.1 STAYS as written, because the three
corrections marked inside it are the record of what the council found and re-drafting over them
would erase it.** What is superseded is only the fenced block; the two edits to
`skills/specialists/liquidity.md`, the ordering rule and the three named judgement calls all still
hold, and **nothing here is applied**. The wording is still the operator's, per *"draft and ill
edit"*.

**All three of my recommended edits are applied here**, and the first of them is why this section
exists at all: it said re-draft AFTER WP2 rather than edit twice, and WP2 is now done at `f108459a`.

| # | Recommendation | What it did to the block |
|---|---|---|
| 1 | Re-draft after WP2 | The cold-state bullet gains a **third cause** and a new consequence, below |
| 2 | Promote the staleness warning | It is now its own CAPS assertion at position five, and it covers **both** frozen fields rather than only the dwell |
| 3 | Cut the horizon numbers | `60`, `1800` and the inclusive bound are gone; STRUCTURAL carries one approximate anchor |

📏 **What WP2 changed about the payload, measured rather than assumed.**
`dynamics.py:779-794` sets `regime` back to `"UNKNOWN"` and `regime_confidence` to `0.0` and nulls
the other five, so **a post-reset payload is indistinguishable from a cold start**. It is reached
from two places: the backwards-clock guard at `:173`, and `reset_session()` at `:814`, which
`heatmap.reset_session()` calls and which `reset_market_runtime_state` in turn calls on a feed gap
(`main.py:5916`) alongside the session and daily boundaries. So the model now has three causes for
one shape and no way to separate them, which is the single most useful thing this re-draft can tell
it.

```
BOOK REGIME INSIDE `heatmap_dynamics`: READ THE BASIS BEFORE YOU READ THE NUMBER
The same payload carries a regime read over recent book history: `regime` (UNKNOWN | RANGE |
UPTREND | DOWNTREND | BREAKOUT_IMMINENT | TRANSITIONAL), `regime_confidence`, `regime_shift_ticks`,
`regime_shift_basis`, `regime_dwell_seconds`, `regime_window_seconds` and `signal_horizon`.
- `regime_shift_ticks` IS ONLY SIGNED WHEN `regime_shift_basis` IS "avg". It measures how far the
  volume-weighted centre of mass of resting size has moved RELATIVE TO THE MID, in ticks, between
  the older and the more recent half of the sample. Under "avg" it is THE AVERAGE OF THE TWO SIDES
  and the sign is the direction OF THAT AVERAGE. Under "max" it is the LARGER OF THE TWO SIDES IN
  ABSOLUTE TERMS, so it is never negative and CARRIES NO DIRECTION AT ALL. A "max" of 3.1 does not
  say the book moved up; it says one side moved 3.1 ticks, and not which side or which way.
- A POSITIVE AVERAGE DOES NOT MEAN BOTH SIDES MOVED UP. Only UPTREND and DOWNTREND guarantee the two
  sides agree, because those are the labels defined on both sides clearing the threshold together.
  TRANSITIONAL is defined on the average alone, so it can publish a positive number while one side
  moved the other way. Do not read a TRANSITIONAL shift as bilateral corroboration.
- WHICH LABEL PUBLISHES WHICH BASIS IS FIXED, so let the label tell you what you are holding.
  UPTREND, DOWNTREND and TRANSITIONAL publish signed "avg"; RANGE and BREAKOUT_IMMINENT publish
  unsigned "max". `regime_confidence` is USUALLY computed from the statistic published beside it,
  BUT NOT ALWAYS: a RANGE reached as the fall-through, meaning the two sides moved too far to be
  quiet and disagreed too much to be a trend, carries a FLAT 0.4 whatever the shift is. So a RANGE
  at 0.4 says nothing about the size of the number next to it, and you cannot invert the confidence
  to recover the magnitude.
- NEVER COMPARE A "max" MAGNITUDE AGAINST AN "avg" MAGNITUDE. They are different statistics over
  the same frames, and "max" is by construction at least the absolute value of "avg". A RANGE at
  0.8 and an UPTREND at 0.8 are not equally strong reads, and the gap between them is not a matter
  of degree.
- THESE DURATIONS FREEZE WHEN THE FEED GOES QUIET, AND NOTHING ELSE IN YOUR PAYLOAD WILL TELL YOU.
  `regime_dwell_seconds` and `regime_window_seconds` are both measured to the LAST FRAME RECEIVED
  and not to now, so a feed that stops leaves them standing at whatever they last read while the
  clock you are reasoning on moves. A duration that is large AND UNCHANGED across cycles is stale
  before it is long. The freshness label beside this block does not separate the two cases.
- `regime_dwell_seconds` IS HOW LONG THE CURRENT LABEL HAS BEEN HELD, in seconds of market time on
  the feed clock rather than wall clock. A long dwell on a read the book keeps confirming is
  corroboration; a dwell of a few seconds means the label has only just flipped and deserves less
  weight than its confidence alone suggests. It is absent until a first transition is detected.
- `regime_window_seconds` IS MEASURED, NOT NOMINAL. It is the market time the frames behind this
  read actually cover, which moves with how busy the book has been, so the same buffer spans a few
  minutes in fast trade and the better part of an hour in a quiet session. `signal_horizon` is
  classified straight off it, and STRUCTURAL means roughly half an hour of book history or more. So
  the horizon says HOW MUCH HISTORY THIS READ IS BUILT ON, and promises nothing about how long the
  call stays good.
- THE COLD STATE IS TWO DIFFERENT SHAPES AND YOU HAVE TO READ BOTH. Before anything has been
  computed, `regime` is the string "UNKNOWN" and `regime_confidence` is 0.0: those two use a VALUE
  to say nothing is known, not absence. The other five are ABSENT instead, per the absence rule
  above, and absent means not yet computed rather than a fact about the book.
- A RESET LOOKS EXACTLY THE SAME, so "UNKNOWN at 0.0" has THREE causes and the payload cannot tell
  you which. No evaluation has run yet; or no transition has been detected yet; or the regime state
  was thrown away and is rebuilding, which happens when the feed breaks and resumes, at a session
  boundary, and when a recording restarts. Read it as NO REGIME READ IS AVAILABLE rather than as a
  reading of a featureless book, and do not carry a label forward from a previous cycle across it.
```

**Why the reset bullet is separate from the cold-state bullet rather than folded into it.** They
answer different questions. The first says what the shape IS, which the model needs to parse the
payload at all. The second says what the shape MEANS, and its content is that the shape is
ambiguous, which is a warning and not a schema note. Folding them puts the warning at the tail of a
bullet, which is the exact defect recommendation 2 exists to fix one bullet higher up.

**One thing deliberately NOT added.** The reset causes are named in the model's own terms, not in
ours: the block says "the feed breaks and resumes" rather than naming a NATS reconnect, a bridge
process restart or a replay loop boundary. Those distinctions are real and are recorded in DE-58,
and none of them changes what the model should do, which is the test for whether a mechanism belongs
in a prompt.

### 2.3 Item 3: C4 shipped without a review that had its fields in scope

**DECIDED: one council over this follow-up batch, scoped to include C4's fields**, rather than a
retro-review of C4 in isolation.

Items 1 and 2 are both prompt changes and need a council under the predecessor's §9 regardless, so
widening that council's scope discharges the retro concern in the same pass instead of paying for two
reviews of the same surface. Report to `docs/cob-followups-council.md`, with the matching `!docs/`
line in `.gitignore` because `docs/*` is ignored.

### 2.4 Item 4: §3.3's "ticks smoothly on the client" clause

**DECIDED: correct the claim, add no timer.**

§3.3 justifies the absolute epoch partly on the ground that a server-computed age "would visibly jump
in 10 s steps" against `cob_ws_loop`'s cadence. Read against `fmtDwell` as shipped, that clause is
false in the band it describes: `fmtDwell` renders whole seconds only below 60 s, so below 60 s the
client-computed dwell steps in exactly the same 10 s a server-computed one would, and at or above
60 s the resolution is a minute, so the cadence is invisible either way.

- **REJECTED: add a `setInterval` so the chip re-renders per second.** GCZ6 averages one transition
  per about 31 minutes, so the sub-60s band is roughly 3.2% of wall time; the price is a permanent
  per-second re-render on a live dashboard.

The epoch stays, on its other two reasons, which this does not touch. The correction is **appended**
under §3.3 rather than edited into the claim, the same way the C7 clock refutation was recorded.

🔀 **SUPERSEDED by the council, D501, and the last sentence above is where it goes wrong: those other
two reasons are VOID, so the epoch does not stay.** The whole family of justifications rests on the
client animating between broadcasts, and it does not. `setInterval` appears once in the flow feature,
at `RegimeModule.tsx:129`, and nowhere in `CobModule`, so the chip re-renders only on the ten-second
broadcast and D490's epoch never animated at all. 🔑 **That is why the rejection above is still
correct while its conclusion is not: adding a timer was the wrong fix, and so was keeping the
epoch.** Sending a server-measured duration costs zero resolution, because there was none to lose,
and it removes the clock mixing outright. Shipped at `5ec76aaf` as `dwell_s`.

### 2.5 Item 5: Opus B1, classify from the nominal look-back

**DECIDED: REJECTED. The measured span stays.**

§1 is the reason. The nominal 1200 s is wrong in **95.6%** of GCZ6 measurements and **97.3%** of
GCQ6, so classifying from it would publish a label that disagrees with the tape almost always in
order to be stable.

🔀 **NARROWED, not reversed, by the council, D501. Both legs attacked this figure and both concluded
the decision survives.** The percentage is over **retained unsaturated transition pairs**, not over
the tape, and it carries two selection mechanisms that push in opposite directions: the pairs are the
unsaturated minority by construction, and `sample_count` is a deque length a restart resets, so a
pair straddling one is filtered out while a pair whose reset left the count rising is kept with a
wrong rate. The net direction is **not established and is not claimed**. Quote the figure with its
population attached. Recorded in `docs/market-dynamics-ledger.md` §1.15; the instrument that would
settle it is DE-50's gate anyway.

**The instability B1 warns about is real, and it belongs to NQ.** 28.1% of NQU6 pairs would read
SESSION against 4.4% on GCZ6, so a global switch to the nominal buys a stable NQ label at the cost of
a wrong GC one.

**The honest cost of keeping the measurement is one flip per fill cycle, not chatter.** At the 3000-
frame floor and 3.39 fps the span is 885 s and reads SESSION; at 12000 frames it is 3540 s and reads
STRUCTURAL. That is one crossing as the deque fills, not oscillation.

The deeper question this exposes - that a count-bounded deque makes the horizon a function of
activity rather than of the market, and that widening the count does not fix it because the crossing
moves with it - is **DE-50**, deferred with a row rather than taken here.

### 2.6 Item 6(a): does the chip need the horizon at all

**DECIDED: keep it, and fix its sibling defect by adding `window_seconds` beside it.**

It never reached the wire, which is what the question turns on, and that is exactly why it is worth
keeping: it is the only queryable record of window scale in the summary, and it would have answered
6(b) directly. What is wrong today is not that it exists but that it is shown to the model as a bare
`STRUCTURAL` with no window, which is item 1's no-unit defect in a second place.

🔀 **AMENDED by the council, D501, on the KEY NAME. It ships as `regime_window_seconds`.** The bare
name collides inside the dict that carries it: `get_summary()` spreads the marker entries in and
those carry their own `window_seconds`, meaning the flush window, at roughly a 60x scale, so the
model would be handed two different quantities under one name. Verified rather than assumed safe:
`regime_window_seconds` has exactly one site in `src/`, so the prefix orphaned no reader, and the
`liquidity_regimes.window_seconds` COLUMN is a different surface and is untouched.

⚠️ **And one justification above is REFUTED while the decision stands. "It is the only queryable
record of window scale" is the real reason; a second reason offered during the council, that the
signal ladder acts on this field, is false.** The ladder acts on the EVENT's horizon, not on the
summary's. Kept visible rather than deleted, because a correct decision resting partly on a wrong
premise is worth exactly one line to anyone reopening it.

### 2.7 Item 6(b): GC's actual book-update rate

**MEASURED.** §1.

### 2.8 Item 6(c): the replay consequence, since `get_summary()` is not gated by `SEEDING_ACTIVE`

**DECIDED: the consequence does not exist on that path.** Four facts, each read rather than reasoned:

1. `set_seeding_active` is called only in `backfill/seeder.py` (`:138`, `:204`, `:397`, `:418`) and
   at startup (`main.py:6254`, `:6261`).
2. `_regime_frames` has exactly one feeder: `indicators/liquidity/heatmap.py:256`, which a grep over
   all of `src/` confirms is the only `.on_frame(` call site.
3. The seeder replays **trades**. Its only heatmap contact is `_seed_clusterer` (`seeder.py:462-464`),
   which restores a `ClustererCheckpointModel` and never calls `on_frame`.
4. There is no stored book stream to replay in the first place.

`FEED_MODE=replay` sets no flag, but it is a whole-process mode rather than a window inside a live
process, and C8's backwards-epoch guard already covers the looping case.

**This is a negative, so it was confirmed by grep and not by reading the seeder alone.** One call site
for `.on_frame(` is what makes "the seeder cannot reach `_regime_frames`" a measurement rather than an
argument from absence.

---

## 3. Blast radius

| Item | Files | Deploys? | Reversible |
|---|---|---|---|
| 1, 6(a) | `src/booksmart/indicators/liquidity/dynamics.py`, `tests/test_liquidity_indicator.py` | Needs a rebuild; `src/` is baked into the image | `git revert` on the green sha |
| 2 | `skills/specialists/liquidity.md` | **LIVE on the next process start**, bind mount, no gate | `git revert`, but the mount is live either way |
| 3 | `docs/cob-followups-council.md`, `.gitignore` | No | Delete |
| 4 | `tasks/cob-regime-badge-2026-09-01.md` §3.3 | No | `git revert` |
| 5, 6(b), 6(c) | Nothing. Decisions only, recorded in D499 | No | n/a |

Nothing under `config/`, `.env.prod`, `deploy/Caddyfile`, `scripts/docker_autoheal.ps1` or
`frontend/dist` is touched, so four of the six live-from-the-tree hazards do not apply. The fifth,
`skills/`, is item 2 and is the whole of the ordering constraint above.

⚠️ **~~The wire is unaffected. `serializers.py:834-841` reads five named keys off the dynamics
summary and neither new field is one of them, so no frontend change is implied and no
deploy-direction mismatch is possible.~~ FALSE ON THE SECOND CLAUSE AND THEREFORE ON BOTH THE
CONCLUSIONS. C2, found by both council legs.** Re-measured 2026-09-04 against
`serializers.py:834-843`, and the count of five was the only true thing in it. The five keys are
`regime`, `regime_confidence`, `regime_shift_ticks`, `regime_shift_basis` and
`regime_dwell_seconds`, reaching the browser as `state`, `confidence`, `shift_ticks`, `shift_basis`
and `dwell_s`.

🔑 **Three of those five are NEW since the deployed image, so the wire moved, a frontend change is
implied, and a deploy-direction mismatch is exactly what §2.2's ordering facts exist to prevent.**
The deployed image emits `regime`, `regime_confidence` and `signal_horizon` alone, so
`shift_ticks`, `shift_basis` and `dwell_s` are all additions. `npx tsc -b` and `npx vitest run` are
required, and the deploy is `scripts/deploy.ps1`, which builds the SPA; see §7.

**`regime_window_seconds` is the one summary key that stays server-side.** It reaches the specialist
prompt and no browser, which is why it is absent from the list above and why the chip cannot show a
window scale even though the model can read one.

---

## 4. The code, folded

### 4.1 `src/booksmart/indicators/liquidity/dynamics.py`, `get_summary()`

🔀 **SUPERSEDED by what shipped at `c71a3cce`. Read the file, not this block.** Three keys rather
than two: `regime_since_iso` is not one of them, `regime_dwell_seconds` replaces it, and
`window_seconds` ships prefixed as `regime_window_seconds`. The listing below is kept because §2.1's
and §2.6's banners cite it as the thing they corrected, and a plan whose code block has been quietly
brought into line no longer shows what the review changed.

Two keys added. Nothing else in the method moves.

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
            # The epoch is the wire's (serializers.py) and the ISO is the model's:
            # the prompt has no unit to read a float against (D499 item 1).
            "regime_since_iso": (
                self._regime_since.isoformat() if self._regime_since is not None else None
            ),
            "signal_horizon": (
                classify_horizon(self._last_window_seconds).value
                if self._last_window_seconds is not None
                else None
            ),
            "window_seconds": self._last_window_seconds,
            **self._last_imbalance,
            "active_stacking": self._filter_recent(self._recent_stacking),
            "active_pulling": self._filter_recent(self._recent_pulling),
        }
```

**Four things checked before writing it, because each one could have made it wrong:**

- `self._last_window_seconds` is **already** `round(last_ts - first_ts, 2)` at `:737-738`, so the
  summary publishes the identical value the `LiquidityRegimeEvent` publishes at `:766`. No second
  rounding, and therefore no way for the two surfaces to disagree by a rounding step.
- `_last_imbalance` carries `bid_total`, `ask_total`, `resting_depth_ratio`, `near_bid`, `near_ask`,
  `near_resting_depth_ratio` (`:630`, `:806`). **Neither new key collides**, so the `**` splat cannot
  silently overwrite either one.
- `_regime_since` is tz-aware, so `.isoformat()` renders an offset and matches the shape the same
  file already publishes for stacking and pulling entries at `:490-508`.
- Both backing fields reset to `None` at `:802` and `:805`, so both new keys collapse to `None` on
  `reset_session()` with no extra code. That is a mutation target, not an assumption.

### 4.2 `tests/test_liquidity_indicator.py`

Item 1's arms go in `TestRegimeShiftAndDwell` (`:1473`), beside the existing `regime_since` arms.
Item 6(a)'s go in `TestRegimeWindowIsMeasuredNotNominal` (`:1851`), which is C7/C8's class and
already owns every `window_seconds` question.

```python
    def test_dwell_is_published_as_iso_beside_the_epoch(self):
        """The prompt gets no unit with a bare float, and the wire cannot take
        the ISO: serializers.py reads regime_since. So both, or one consumer
        is served a value it cannot read.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._detect_regime(t0, "GC")

        summary = dyn.get_summary()
        assert summary["regime_since"] == pytest.approx(t0.timestamp(), abs=self.EPOCH_TOL)
        assert summary["regime_since_iso"] == t0.isoformat()

    def test_dwell_iso_is_none_before_any_detection_and_after_reset(self):
        """Absent must not read as the epoch, which is 1970 and renders as a
        56-year dwell.
        """
        assert self._make_dynamics().get_summary()["regime_since_iso"] is None

        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        dyn._detect_regime(_now(), "GC")
        assert dyn.get_summary()["regime_since_iso"] is not None

        dyn.reset_session()
        assert dyn.get_summary()["regime_since_iso"] is None
```

```python
    def test_window_seconds_is_published_beside_the_horizon(self):
        """A horizon with no window is the same no-unit defect as a bare epoch:
        STRUCTURAL says nothing about how long the deque covered.
        """
        dyn, span = self._detect_over_span(seconds=5.0, frames=19)

        summary = dyn.get_summary()
        assert summary["window_seconds"] == pytest.approx(span, abs=0.01)
        assert summary["signal_horizon"] == classify_horizon(span).value

    def test_window_seconds_is_none_before_any_detection_and_after_reset(self):
        dyn = self._make_dynamics()
        assert dyn.get_summary()["window_seconds"] is None

        dyn, _ = self._detect_over_span(seconds=5.0, frames=19)
        assert dyn.get_summary()["window_seconds"] is not None

        dyn.reset_session()
        assert dyn.get_summary()["window_seconds"] is None
```

⚠️ **`_detect_over_span` is a placeholder for whatever the class's existing helper is called.** The
implementer reads `TestRegimeWindowIsMeasuredNotNominal` and uses its own arrange rather than adding
a second one; the arms above are specified by their assertions, not by their setup. If no such helper
exists, drive the frames the way `test_the_span_is_the_feed_clock_not_the_host_clock` does.

---

## 5. Commit sequence

Red before green is binding: both items are behaviour changes on a published dict.

- **C-F1** - the four arms above, committed ALONE. Expected failure is `KeyError` on
  `regime_since_iso` and on `window_seconds`, which is the stated reason and is what goes in the
  message. The red state has to be in git history; a test committed with the code that passes it
  leaves nothing behind to show it ever failed.
- **C-F2** - §4.1, the two keys. C-F1 turns green and the suite count rises by four.
- **C-F3** - §6's mutation matrix, and any arm a surviving mutant buys.

Item 4's §3.3 amendment and this file's STATUS updates ride whichever commit they describe.
Item 2 is **not** in this sequence; it is after the deploy, and after the operator signs off the
prose.

---

## 6. Mutation matrix

Every mutant is applied through `Edit` and reverted through `Edit`, never `git checkout --`, because
at C-F1 HEAD holds the test and not the fix, so a checkout deletes the fix.

🔀 **This table is the C-F3 matrix and it RAN, 6 of 6 killed, before the council changed the shape.
It is superseded rather than wrong.** F1 to F3 pin a field that no longer exists; F4 to F6 survive
under the prefixed name. What actually gates the batch is §6.1 below.

⚠️ **§6.1 exists because leg 2's V5 was right: this section used to record two COUNTS and two RANGES,
naming only M17 and M20, so "11/11" and "9/9" could not be checked, re-run, or inspected for straw
men by anyone but their author.** That is exactly the property `pin-the-defect`'s *and reported*
clause exists to produce, and the mutation scripts themselves live in a session scratchpad that does
not survive the session. **The cost was not hypothetical**: leg 2 substituted its own 17-mutant
matrix rather than auditing mine, and that substitution is what found B10 and B11. A reviewer who
could read the list would have spent that budget on the gaps instead of on rebuilding the cover.

### 6.1 The mutation register

Every mutant below was applied, run, reverted, and the file confirmed byte-identical afterwards.
**Sites are named so the matrix can be rebuilt from this table alone**, which is the whole point of
writing it down. `dyn` is `src/booksmart/indicators/liquidity/dynamics.py`, `ser` is
`src/booksmart/websocket/serializers.py`, `grd` is `frontend/src/types/guards.ts`, `chip` is
`frontend/src/features/flow/modules/CobModule.tsx`, `mock` is
`frontend/src/services/mock/fixtures/events.ts`.

| # | Site | The edit | What it breaks | Verdict |
|---|---|---|---|---|
| **M1** | dyn | dwell measured from `datetime.now(timezone.utc)` | the wall clock returns, which is the whole defect | killed |
| **M2** | dyn | dwell is last frame minus itself | the source operand is wrong and the answer is always 0.0 | killed |
| **M3** | dyn | the two-operand `None` guard is dropped | a cold detector raises instead of answering | killed |
| **M4** | dyn | absent dwell falls back to `0.0` | absent reads as brand new | killed |
| **M5** | dyn | operands swapped | the dwell counts down | killed |
| **M6** | dyn | window reverts to the nominal look-back expression | a zero-frame detector announces the longest horizon | killed |
| **M7** | dyn | window key reverts to the bare `window_seconds` | collides with the marker entries at a 60x scale | killed |
| **M8** | dyn | absent window falls back to `0.0` | same collapse as M4, on the other field | killed |
| **M9** | dyn | horizon hardcoded `STRUCTURAL` | the ladder stops being read at all | killed |
| **M10** | dyn | `reset_session` stops clearing the measured window | a window points into the previous session | killed |
| **M11** | ser | wire reads `regime_since` into `dwell_s` | an epoch under a duration key | killed |
| **M12** | ser | wire key reverts to `since` | the guard finds nothing and the chip goes blank | killed |
| **M13** | ser | absent dwell becomes `0.0` on the wire | absent reads as brand new | killed |
| **M14** | grd | guard reads `v.since` | same as M11, one layer later | killed |
| **M15** | chip | `Math.max(0, …)` dropped | a negative counts down on screen | killed |
| **M16** | chip | `Date.now() / 1000 - dwellSeconds` | the browser clock returns | killed |
| **M17** | chip | `!== null` becomes truthiness | a zero dwell is dropped, and zero is every label's first value | **survived, bought an arm at `db67eae1`** |
| **M18** | chip | the hour boundary moves from `< 3600` to `<= 3600` | 3600s renders as `60m` rather than `1h` | killed |
| **M19** | chip | the hover clause stops being gated on the dwell | the help text promises a time the chip is not showing | killed |
| **M20** | dyn | the retired epoch is re-added beside the dwell | D502's own removal | killed |

**Leg 2's additions, run after the V1 fix and recorded here for the same reason:**

| # | Site | The edit | What it breaks | Verdict |
|---|---|---|---|---|
| **B10** | dyn | `.total_seconds()` becomes `.seconds` | drops days, and turns -35s into a confident `86365` past every clamp | killed by the V1 arm |
| **B11** | dyn | a backwards frame clamps to `0.0` rather than absent | the wrong half of the absent-versus-zero split | killed by the V1 arm |
| **B15** | dyn | the sign guard is dropped entirely | V1 returns | killed by the V1 arm |
| **B16** | dyn | the guard admits the boundary as `> 0` | every new label's first dwell of exactly 0.0 becomes absent | **survived, bought the zero-boundary arm** |
| **V3** | dyn | `_regime_since` seeded at construction | the first dwell runs from process start | **survived, bought two arms at `d744db23`** |
| **F9** | mock | the fixture emits an epoch under `dwell_s` | a third producer of the silent `20324d` | **survived, bought an arm at `d744db23`** |
| **F11** | mock | the fixture can draw a negative dwell | offline data the live producer can no longer emit | killed by the same arm |

**Four of the seven leg-2 mutants survived their first pass and bought four arms**, against one in
twenty on the batch's own matrices. That ratio is the argument for §6.1 rather than any principle:
the second matrix was written by someone who could not see the first, and it is where the yield was.

**The pre-deploy council's leg A ran a third matrix, and C14 is that it was missing from here.**
Leg A's finding was that every mutant above targets the dwell, the window key, the horizon, or the
reset, so **`regime_shift_ticks` and `regime_shift_basis` were unmutated and this table said they
were unpinned**. Leg A then refuted its own hypothesis by mutating them: four at that seam, marked
🎯 below, and all four died. So the seam IS pinned and the defect was in the register rather than in
the suite. All seven are recorded because §6.1's stated purpose is that the matrix can be rebuilt
from this table alone, and three of them are not covered by M1 to M20 either. Applied, run and
reverted by leg A; report at `docs/cob-predeploy-council-opus.md`.

| # | Site | The edit | What it breaks | Verdict |
|---|---|---|---|---|
| **MUT-A** | dyn `on_frame` | delete the backwards-feed-clock clear this batch added | a straddled window survives instead of clearing | killed by `test_a_backwards_feed_clock_clears_the_window_rather_than_straddling_it` |
| **MUT-B** | dyn `_detect_regime` | swap `frames[0]` and `frames[-1]` so the span negates | the measured window counts backwards | killed, 7 arms |
| 🎯 **MUT-C** | dyn `_detect_regime` | UPTREND publishes `max_shift, "max"` | a basis lie: the magnitude is one side's, labelled as the average | killed, 2 arms |
| 🎯 **MUT-D** | dyn `reset_session` | stop clearing `_regime_shift_ticks` and `_regime_shift_basis` | a shift points into the previous session | killed by `test_shift_and_dwell_cleared_on_reset` |
| **MUT-E** | dyn `_detect_regime` | drop the `max(2, ...)` floor | one frame's span against itself is 0.0 and the detector announces TACTICAL | killed by `test_a_single_frame_publishes_no_window_at_a_short_look_back` |
| 🎯 **MUT-F** | dyn `_detect_regime` | DOWNTREND publishes `abs(avg_shift)` | sign deletion, so a book migrating down reads as migrating up | killed by `test_downtrend_keeps_the_sign` |
| 🎯 **MUT-G** | dyn `_detect_regime` | drop `round(shift_ticks, 2)` | a full-precision float where the chip and the prompt expect two places | killed, 8 arms |

🔑 **MUT-E is why C10's comment mattered.** The floor it deletes is guarded by exactly one test, and
`dynamics.py:648-650` told a maintainer that no shipped or tested look-back reaches that floor. A
maintainer who believed the comment deletes the guard, and the only thing that would have stopped
them is the test the comment said did not exist. The comment is corrected in WP3.

| # | Mutant | Must be killed by |
|---|---|---|
| **F1** | `regime_since_iso` returns `.timestamp()` instead of `.isoformat()` | the ISO arm; a float is not an ISO string |
| **F2** | `regime_since_iso` drops the `None` guard and raises on a fresh detector | the before-any-detection arm |
| **F3** | `regime_since_iso` falls back to `""` rather than `None` when unset | the reset arm, and this is the one that matters: empty string is falsy and would read as absent while still being present in the dict |
| **F4** | `window_seconds` publishes `self.config.trend_shift_lookback_frames * 0.1` (the nominal) instead of the measured span | the span arm, which is item 5's decision made load-bearing |
| **F5** | `window_seconds` drops out of the dict entirely | both 6(a) arms |
| **F6** | `reset_session` stops clearing `_last_window_seconds` | the reset arm |

**Mutate at the seam the user observes, not at the line the test names.** The seam here is the
returned dict, which is what both the serializer and `_own_payload` read; every mutant above is
applied inside `get_summary()` or `reset_session()` and scored on the dict that comes out.

⚠️ **F4 is the one to watch for equivalence.** If the arm's span happens to land on the same
`classify_horizon` bucket as the nominal, the mutant survives while being a real defect. The arm
therefore asserts `window_seconds` itself, not only the derived `signal_horizon`; asserting the label
alone would let the mutant hide inside the bucket.

⚠️ **A new guard can unpin an old one**, so the whole set is re-run after any arm added in C-F3, not
only the mutant that bought it.

---

## 7. Gates

⚠️ **This list was TRANSCRIBED from `scripts/hooks/pre-commit` and dropped two of the four checks
that hook runs, one of them the check that FAILS on this range (C7, leg A).** The transcription
defect is the same one `AGENTS.md` records for the Dockerfile path list, and it fails in the same
silent direction: a gate you did not list is a gate that reports nothing. **Derive the list, do not
copy it.** Measured on this tree, the hook runs exactly four and the header comment says so:

```
grep -n '^python scripts/\|ruff check' scripts/hooks/pre-commit
  54: python scripts/check_encoding.py || exit 1
  68: if ! printf '%s\n' "$files" | xargs -d '\n' python -m ruff check; then
  78: python scripts/comment_budget.py || exit 1
  83: python scripts/test_hygiene.py || exit 1
```

The full gate is those four plus the three the hook deliberately does not run, because it is
staged-scoped and does not run tests:

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
python scripts/comment_budget.py
python scripts/check_encoding.py        # MISSING from the old list
python scripts/test_hygiene.py          # MISSING from the old list, and it is the one that FAILS
npx tsc -b                              # frontend, and it IS needed, see below
npx vitest run                          # frontend, and it IS needed, see below
```

⚠️ **`test_hygiene.py` currently REFUSES this range** at `tests/test_liquidity_indicator.py:1356`
and `:1366`, both asserts reading private `._regime_confidence`. That is C8 and it is a one-line
fix each, through `get_summary()`. It went unnoticed because the hook is staged-scoped and the gate
landed about 12 hours after the commit that introduced the two lines, so nothing ever ran it over
them.

`--no-cache` is load-bearing: the cache is mtime-keyed, so without it this gate reports clean on a
tree that is not.

⚠️ **~~No frontend gate is needed, because the wire contract does not move (§3).~~ FALSE, and §3 was
wrong too (C2, both legs).** `serializers.py:837-841` puts the four keys on the wire and six frontend
files changed to type, validate, and render them. **`npx tsc -b` and `npx vitest run` are required**,
and the deploy needs a built SPA, which is `scripts/deploy.ps1`'s job. `npm run build` must still
never be run here: `frontend/dist` is the live caddy bind mount.

⚠️ **`scripts/check_doc_paths.py` reports exactly TWO unresolved paths on this file and both are
EXPECTED. Do not "fix" them by deleting the reference.** Both are `docs/cob-followups-council.md` at
§2.3 and §8, which is the council's report and does not exist until the council runs. The checker
cannot tell a forward reference to a planned artifact from a broken link, and naming the destination
is the more valuable half: an empty destination is the alarm that the report was asked for and never
landed, which is the whole point of the rule that a gate report goes to a tracked file. **The number
is recorded so a later run can tell a new break from this known one: 2, and it drops to 0 the moment
the council writes its report** together with the `!docs/cob-followups-council.md` line in
`.gitignore`. `vale_changed.py` is 0 on changed lines across the three files this sprint touches.

⚠️ **Two sessions share this working tree with no branches.** Commit path-scoped with
`git commit --only -- <paths>`, never `git stash`, and read a red arm that is not in your own diff as
possibly the other session's before diagnosing it as yours.

---

## 8. Routing

| Step | Effort | Reviewer |
|---|---|---|
| This plan | `max` | n/a, it is the fold |
| C-F1 to C-F3 | `high` to `xhigh` | - |
| The close | `xhigh` | two-model council over items 1, 2 and C4's fields, per §2.3 |

The council is composed by the caller and both legs launch concurrently, so blindness is a property
of the harness rather than of either leg.

---

## 9. The pre-deploy sprint: planned and paused

**The council came back REJECT and this is what it costs.** Adjudication and evidence:
`docs/cob-predeploy-council.md`. **Paused here on the operator's standing instruction, *"if a sprint
is required plan and pause for a switch to high effort"*.** Nothing below is started.

**The deploy is HELD.** Not on the plan's ordering, which is what the council was called for, but on
a live clock defect that this batch would make visible to the model. Both legs found it
independently, each with its own probe.

### 9.1 The work, in dependency order

| WP | Closes | What | Files | Risk |
|---|---|---|---|---|
| **WP1** | C1 **blocker** | Thread the event timestamp through the depth-capture seam. `on_book_update(order_book)` gains the event's own `timestamp`; `heatmap.py:211` stops reading `bbo.timestamp`; the BBO keeps bid, ask, and mid only. | `heatmap.py`, `main.py:6493,6504`, and **that is the whole set: measured 2026-09-04, `on_book_update` has exactly TWO callers in `src/` and both are those two lines.** The "if any" this cell used to carry is resolved to none, so WP1's file set is two files rather than an open question. | **Highest.** Outside the batch's 18 files, and the same stamp already feeds `_clusterer.add_frame` and `_marker.on_frame`, so every heatmap consumer moves onto a different clock. This is a correction, not a change: they are all on the wrong one today. |
| **WP2** | C5, C6 majors | Reset completeness. Null the five derived fields on the rewind clear the way `reset_session` does; add an explicit replay loop-boundary reset; widen the reconnect reset past NATS-only. **Do not** change `<` to `<=`: duplicate timestamps are legitimate. | `dynamics.py`, `replay_feed.py`, the `FeedReconnected` publisher | Medium. Behaviour change on a path with tests. |
| ✅ **WP3** | C3 code half, C8, C10, C14 | **DONE 2026-09-04.** The small ones. `CobModule.tsx:33` stops saying "both sides"; the two private-state asserts moved to `get_summary()` under C8; the false comment at `dynamics.py:648-650` now names the test that binds instead of denying it exists; §6.1 gains all seven mutants leg A ran, with the four at the shift and basis seam marked. | `CobModule.tsx`, `test_liquidity_indicator.py`, `dynamics.py` comment, this file §6.1 | Low. C8 unblocks the hygiene gate, so it goes FIRST. |
| ✅ **WP4** | C2 blocker, C7, C11, C12, C13 | **DONE 2026-09-04.** The record. §7's gate list is derived rather than transcribed (done above); §2.2's ordering facts corrected (done above); §3's "wire is unaffected" corrected; §2.2 drops the removed `regime_since` and the key gap becomes four rather than five; the ledger stops dating the boundary at a deploy that has not happened; `replay_feed.py:159`'s host-clock substitution gets a row rather than an edit, as **DE-56** and not the DE-52 this cell said before the other session allocated four. | this file, `docs/market-dynamics-ledger.md`, `docs/work-inventory.md` | None. Text. |
| **WP5** | the close | Re-gate whole, re-run both mutation matrices whole (a new guard unpins an old mutant and WP1 and WP2 both add guards), then a single `opus-phase-reviewer` at `xhigh` over WP1 and WP2 only. **Not a second full council.** | - | - |

### 9.2 Ordering, and the one thing that must not move

**C8 first**, because `scripts/test_hygiene.py` refuses the current range and every commit after it
would have to be forced past a gate that is correctly firing.

Then **WP1**, alone, red first: an adapter-seam test with a stationary BBO stamp and advancing depth
stamps, which the current tests cannot express because
`tests/test_liquidity_indicator.py:1994-2003` feeds `LiquidityMarker.on_frame()` directly and never
crosses the adapter. Leg B's prediction is worth keeping honest: after the fix, mutating
`heatmap.py:211` back to `bbo.timestamp` **must** be killed by the new test and is predicted to
survive every existing one. If it is killed by an existing test, the premise was wrong and WP1 stops.

Then WP2, WP3, WP4 in any order. **WP5 last and whole.**

✅ **RECOMMENDED CHANGE, mine, offered to the operator on 2026-09-04 and taken with the `high`
go-ahead: WP4 moved to the FRONT, alongside C8, and both are now done.** It is zero-risk text, most
of it was already done, and what was left is statements the council PROVED FALSE that were still
sitting in this plan: §3's *"the wire is unaffected"*, §2.2's stale `regime_since`, the ledger's
boundary date, and the `replay_feed.py:159` row, which became **DE-56**. A resume reads those and
acts on them, which is the failure the progress-log rule exists to prevent. Doing it first cost
nothing and it was the only ordering change I would make.

⚠️ **Item 2 still goes after the image, and the council did not change that.** It is now further
back, because the image it waits on is the WP1 image, not the current head.

### 9.3 What the sprint does NOT do, deliberately

- **It does not change the confidence formula.** C4 is a text correction; making the fall-through
  RANGE's flat `0.4` into a computed value is a trading-behaviour decision, it is not needed to make
  the prose true, and it belongs to the operator.
- **It does not withhold the two duration keys** as a first-deploy hedge, which leg A offers under
  its F1. That hides a symptom of a defect that is already live in the marker and the clusterer, and
  it is a stopgap meant to be replaced later, which the design principles refuse as a default.
- **It does not run a second council.** Both legs' findings are adjudicated and the fixes are
  ordinary work; `opus-phase-reviewer` over WP1 and WP2 is the right instrument.

### 9.4 Routing

| Step | Effort | Reviewer |
|---|---|---|
| This sprint plan | `xhigh` | the council, done |
| C8, WP3, WP4 | `high` | - |
| **WP1, WP2** | **`xhigh`** | `opus-phase-reviewer` at `xhigh`, once, over both |
| The deploy itself | - | `scripts/deploy.ps1`, per §2.2 ordering facts 3 and 4 |
