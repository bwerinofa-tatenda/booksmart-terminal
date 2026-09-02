# Testing doctrine upgrade, 2026-09-02

**STATUS:** CLOSED. It was reopened at the operator's word, and the three follow-ups I wrongly binned
as out of scope became steps A to C, with the DE-49 council as step D.
**LAST UPDATED:** 2026-09-02, turn 61. Model line is Opus 5, effort at max. **Steps A, B, C, and D
are all closed and committed, the DE-49 council has reported, ALL 17 COUNCIL FINDINGS ARE
FIXED** in the order set in `docs/testing-doctrine-council-consolidated.md`, **both closing gates
are green on the post-council tree, and the work is pushed** through `7c466624`, which fast-forwarded
`origin/main` from `55388716` by five commits on the first attempt. **Nothing is outstanding**, and
this closing edit is the only commit that follows.
🧹 **One piece of housekeeping a resume should not mistake for work: the scratch drivers stay
untracked and are not part of the deliverable.** `scratchpad/mutate_fakes_c8c9.py` and
`scratchpad/hygiene_census.py` are the two instruments this task built. The first drives the C8 and C9
mutation pass, the second the C15 recount, and both are reproducible from the record here.
The other untracked paths in `git status` belong to the other session.
✅ **BOTH GATES GREEN after the council fixes, run at `b32d150d`.**
`$env:PYTHONPATH="src"; python -m pytest tests -q` gives
**`7461 passed, 1 skipped, 26 deselected, 242 warnings in 245.46s`, exit 0**, against the
`7424 passed, 2 skipped, 25 deselected in 276.79s` recorded at `337e7ff1`.
`python -m ruff check --no-cache src scripts tests` gives `All checks passed!`.
🔑 **The skip that left and the deselection that arrived are the same test, and that is C7 working.**
`test_uoa_live` was `skipif(True)` behind a `--run-live` flag registered nowhere, so it could never
run under any invocation; it is now large by the `tests/e2e` directory default, which is a gate that
exists. **The suite has no unconditional skips left in the default run.**
📏 **The prose gate was run too, though it is neither in the pre-commit hook nor among this task's
declared gates.** `python scripts/vale_changed.py --base a053d557~1` returns **7 alerts on changed
lines against 857 suppressed as pre-existing**, and exactly **one was mine and new**: an Oxford comma
in this block's own first line, now fixed, after which this file returns 0 on changed lines. Of the
other six, two are the other session's `cob-regime-badge` lines and four are pre-existing text inside
the D497 row. ⚠️ **That last group is a real limitation of a line-scoped forward-only gate and is
worth knowing before someone treats it as a finding: `docs/work-inventory.md` holds each decision as
a SINGLE 21,000-character table row**, so appending one sentence marks the whole row changed and
surfaces every legacy alert in it. Their columns say so plainly - 527, 12081, 15218, 16597, all far
ahead of the text this session appended.
✅ **The records are written and committed, so nothing from steps B, C and D is held only in this
file.** `36aee6c1` appends the step B, C and D outcomes to the D497 evidence column in
`docs/work-inventory.md`, which had stopped at step A and the phase review. `61d4de94` records the
`float(MagicMock())` lesson in `tasks/lessons.md`. The machine-local memory
`contained-seam-is-a-test-blindfold` is amended with the next layer down and its `MEMORY.md` index
line rewritten; that store is outside the repo, so no commit reaches it.
✅ **THE DE-49 COUNCIL RAN OUTSIDE THE TREE AND HAS REPORTED. Both reports are on disk and committed**
(`docs/testing-doctrine-council-opus.md`, `docs/testing-doctrine-council-codex.md`, consolidated into
`docs/testing-doctrine-council-consolidated.md`), and all 17 findings are fixed. ⚠️ **This bullet read
`IS RUNNING` until turn 61, which is exactly the way a dispatch line goes stale**: it is the one field
in a progress log that describes something the tree cannot confirm, so it keeps claiming a leg is in
flight long after the report landed. The dispatch facts below are kept because the citations still
need them, not because anything is pending. Both legs were launched concurrently in one turn, turn 47,
and **both read the tree at `337e7ff1`**, so every citation they return resolves with
`git show <sha>:<path>` and NOT against the working copy.
Scope for both: the 37 commits of this work, `91b2d665` to `337e7ff1`, listed in the shared brief at
`scratchpad/council_prompt.md`; the other session's COB, bridge and options commits interleaved in
that range are explicitly OUT of scope in the brief.
- **Opus leg**, `opus-reviewer` at max. Writes `docs/testing-doctrine-council-opus.md`.
- **Codex leg**, `gpt-5.6-sol` at `xhigh`, `--sandbox read-only`, stdout captured to
  `scratchpad/codex_council_output.txt`; I copy it to `docs/testing-doctrine-council-codex.md`,
  because a read-only sandbox cannot write the report itself.
- **The one command that shows whether either leg left anything behind:**
  `ls docs/testing-doctrine-council-*.md scratchpad/codex_council_output.txt`.
  An empty result for a leg that was launched is a LOSS to raise, not a schedule item.
✅ **BOTH STEP D GATES ARE GREEN**, run against the tree at `266891c2` and `337e7ff1` respectively.
`$env:PYTHONPATH="src"; python -m pytest tests -q --durations=25` gives
**`7424 passed, 2 skipped, 25 deselected, 242 warnings in 276.79s`, exit 0**, against the
`7377 passed, 2 skipped, 25 deselected in 423.15s` recorded at `62644d1d`: **146.4 s off the full
suite**, and the +47 passed is this work's one new arm plus the other session's commits in the same
window. `python -m ruff check --no-cache src scripts tests` gives `All checks passed!`.
📏 **The durations answer the open follow-up and it closes NEGATIVE, which is the useful answer.**
No file outside monitoring paid the rich-traceback tax. The slowest test in the suite is now
`test_feed_parity.py::test_synthetic_feed_all_indicators_fire` at **6.25 s**, where before the fix
the top 25 were dominated by monitoring tests summing about 172 s. The single monitoring entry left
in the top 25 is `test_tape_freshness_survives_a_poisoned_probe_session` at 3.88 s, which poisons a
session deliberately, so its rendering cost is the subject of the test rather than an accident.
⚠️ **Four of the new top 25 are this work's own `tests/test_suite_sizes.py`** (6.03, 4.15, 3.25,
3.24 s), because those arms shell out to a real pytest collection. Checked rather than assumed:
every subprocess site in both new gate suites sits inside a class declaring `@pytest.mark.medium`
(`test_suite_sizes.py:108`; `test_test_hygiene.py:282` and `:361`), so the taxonomy is not violated
by the files that enforce it.
⏰ A one-shot timer (`487d2bb6`) fires at 10:50 local to resume this if the window dies.
**DONE:**
- `91b2d665` swap `pytest-freezegun` for `freezegun` at the 7 marker sites and the one fixture.
- `7cff233e` red: `tests/test_suite_sizes.py` before `tests/conftest.py` had a size hook.
- `2234ba3a` red: `tests/scripts/test_test_hygiene.py` before `scripts/test_hygiene.py` existed.
- `3edffc13` green: the size taxonomy, registered markers, `--strict-markers`, per-size timeouts,
  `-m "not large"` in `addopts`. Suite `7257 passed, 1 skipped, 89 deselected in 385.25s`
  against the `7305 passed, 27 skipped, 14930 warnings in 717.24s` baseline. 7 mutants, 7 killed.
- `ac48fc24` fix: the 122.43s "small" test in `tests/feeds/bars/test_rithmic_bar_feed.py`, found
  by the new 30s budget on its first run. 122.43s to 0.01s.
- `ba7dbb60` green: `scripts/test_hygiene.py` plus the `scripts/hooks/pre-commit` line.
  13 mutants, 13 killed. Calibrated over the 30 commits to `2234ba3a`: 1 trips, both of its
  findings are true positives. It caught its own first false positive on this branch
  (`self._collected_e2e_ids`) and the RULE was narrowed, not the test.
- `~/.claude/skills/pin-the-defect/SKILL.md`: five new sections plus edits to "The loop" and
  "Completion criterion".
- Crawled the three shared pages, their nested links and the full TotT series (115 posts,
  3 external pages) into the session scratchpad under `tott/` (uncommitted, scratch only).
- Re-fetched the 15 seed-linked posts through the feed `path=` API; all 15 carry bodies.
- Read in full, in this session: the 14 seed-linked posts and 37 further TotT posts that
  bear on doubles, change detection, sizes, flakiness, naming, assertions and coverage.
- All six agent reports landed and are read: `digest-a.md`, `digest-b.md`, `digest-c.md`,
  `test-suite-survey.md`, `lessons-testing-digest-1.md`, `lessons-testing-digest-2.md`.
- Suite measured at the survey commit: `7305 passed, 27 skipped, 14930 warnings in 717.24s`.
- The synthesis table below, 16 rulings, every one citing a post and a measurement.
- `~/.claude/CLAUDE.md` section 12, "Tests Are Judged On Two Axes, Not One", a Ruling 2026-09-02
  entry ahead of the `# graphify` block. Machine-local and unversioned; flagged to the operator
  at the close as the one piece of text to read and amend.
- `93cea60e` AGENTS.md: the `pin-the-defect` bullet widened with the resilience axis and the
  prefactor, two new bullets under Test layout quirks (the size taxonomy, the hygiene gate), the
  Commands pytest block rewritten for `PYTHONPATH=src` and `-m "not large"`, and the fifth
  blocked-probe entry corrected because Bash executes on this host again.
- `b90ab6f8` D497 in `docs/work-inventory.md`, allocated against D496 as the highest at the time.
- `86f88941` the ruling in `tasks/operator-rulings.md`, with its destinations and the note that
  two of them sit outside this repository and are therefore unversioned.
- `89c720c0` the lesson in `tasks/lessons.md`: the one-axis blindness, the gate that fired on the
  change introducing it, and the killed-mutant-as-harness-artifact case.
- `python -m ruff check --no-cache src scripts tests` clean; `scripts/comment_budget.py` exit 0.
- **The review landed at `docs/testing-doctrine-review.md`: 15 findings verified, 14 refuted, one
  BLOCKER.** Verdict was fix-first on F8, then escalate to `opus-reviewer` at max. It read
  `ba7dbb60`, so resolve a citation with `git show ba7dbb60:<path>`, not the working copy.
- **F1 to F7 closed** in the doctrine's own three-commit shape, which is the first real exercise of
  it: `ef76e15e` prefactor (extracted `diff_rows`, no test file touched, 93 tests green either
  side), `c59d2bcf` red alone (10 arms), `ecb2d563` green. 13 mutants, 13 killed. One survivor on
  the way was an aiming error AND a real gap: set-versus-multiset on the moved side was unpinned,
  so an eleventh arm went in and the re-aimed mutant died.
- **F8, the blocker, closed the same way.** `1bbc95a4` red, `f8301df4` green. My own premise was
  refuted by measurement: `-m "not large"` was deselecting 63 PASSING tests, not 89 guaranteed
  skips. Marked per file where a file is uniform and per CLASS where it is not.
  `tests/e2e` default run is now `63 passed, 1 skipped, 25 deselected in 15.38s`; the large tier is
  exactly the 25 that cannot run, `102.75s` of skip. 4 mutants, 4 killed, and two of those only
  after the battery itself was fixed (a CRLF anchor, then a mark silently discarded by a later
  rebinding of `pytestmark`).
- **F14 closed**, `d024eeda` red and `bdd25a66` green. `--range` with a single rev exited 0 on a
  tree that has the defect, which is the false-clean shape on the calibration instrument itself.
  3 mutants, 3 killed.
- **F9 to F13 and F15 closed as text**, in `SKILL.md`, `AGENTS.md`, `pyproject.toml`, this file and
  the `pre-commit` header. The substantive one is F9: "a change detector answers yes to every
  mutation, maximum sensitivity" is FALSE and it was the load-bearing step of the argument for a
  second axis. Corrected, with the seam clause that recovers most of the discrimination for free.
- `5243c5da` the review report itself, tracked. `.gitignore:163` already carried `!docs/*-review.md`.
- `11a0ccdd` the review outcome appended to the D497 row, with the three amendments.
- `0cc36ed6` three entries in `tasks/lessons.md`.
- **Both closing gates GREEN, run against the tree at `62644d1d`.**
  `$env:PYTHONPATH="src"; python -m pytest tests -q` gives
  **`7377 passed, 2 skipped, 25 deselected, 242 warnings in 423.15s`, exit 0**, and
  `python -m ruff check --no-cache src scripts tests` gives `All checks passed!`.
  The deselected count falling 89 to 25 is F8 landing: the 64 hermetic `tests/e2e` tests are back in
  the gate and the large tier is exactly the 25 that cannot run without a stack. Of the +120 passed
  against `3edffc13`, 64 are those, 13 are this work's new arms, and the rest is the other session's
  COB work committed to this tree in the same window.
- Memory: `feedback-tests-that-pin-the-defect` and `booksmart-terminal-test-env` both amended, and
  both `MEMORY.md` index lines rewritten.
- **DE-48 and DE-49** opened in the `DEFERRED EVALUATIONS` table, and the three bin-3 follow-ups
  written into the D497 evidence column rather than carried in a message that a compaction eats.
- **STEP A CLOSED**, in the doctrine's own third legal commit shape, test support first and alone.
  `1da83e46` the move: `tests/fakes/{__init__,nats_client,ws_connection}.py` created, five consumers
  rewired, 8 files, +112/-147, **55 tests green at HEAD and 55 green after**, so no test was lost.
  `cf642c08` the contract test: 13 arms, **9 mutants applied and 9 killed**, baseline restored and
  re-run. Imported as `fakes.…` and not `tests.fakes.…`, because `import tests` resolves to
  `site-packages/tests/__init__.py` shipped by `async_rithmic` and `eventkit`; an arm pins that.
  The census re-run afterwards reads 80 distinct / 33 duplicated against 82 / 35 before, and the two
  that left are exactly the two moved.
  ⛔ **`1da83e46` IS NOT BEHAVIOUR-PRESERVING, its own commit message says both things, and the
  sentence above offered a proof that cannot see the difference. Council finding C14, and it is the
  package's first application of its own flagship rule.** The message declares *test-support
  restructuring, alone and behaviour-preserving* and *no arrange and no assert moved*, then four
  paragraphs later discloses that `FakeNatsClient.subscribe` took the real client's parameter order.
  `cb` moved from required-positional-second to optional-third and now raises when absent, and
  `publish` gained a default. Both statements cannot hold. **The change itself is correct and an
  improvement** - the real `nats.aio.client.Client.subscribe` does take `queue` second, and
  `cf642c08`'s contract arm proves it against the installed library. Three things are wrong with how
  it landed, and they are the record, not the tree:
  1. A behaviour change sits inside the commit the doctrine defines as having none, so the commit
     cannot be reverted to isolate either half.
  2. The test pinning the new behaviour,
     `test_a_positional_callback_is_refused_by_the_fake_as_it_would_be_by_a_broker`, arrives in
     `cf642c08`. Green before red, on the package whose binding rule is that the failing test is
     committed on its own, first.
  3. **The evidence offered is blind to the thing it certifies.** The census counts NAMES. It cannot
     notice that one of those names changed its signature and started raising, which is the same
     defect as the first census run two paragraphs above, one level down.
  🔑 **This is why C13 now requires a prefactor to be shown behaviour-preserving before any test edit
  is read as evidence about the test.** The instrument's one signal has two causes, and the first
  time it was used here, it was the other one.
- **Three recorded figures of mine corrected in the same pass**, each refuted by the first
  measurement taken against it: the fake census (16/8 from an instrument blind to `_`-prefixed
  names, truly 82/35), the monitoring estimate (236 s over 28 tests, truly 37.22 s over 106), and
  the claim that `from tests.e2e.conftest import …` "already resolves in five files" (all five are
  under `if TYPE_CHECKING:` and never execute). `FakeFeed`'s docstring in
  `tests/test_confirmed_contract.py` sharpened, since its conclusion was right and mine was wrong.
- **STEP C CLOSED**, in the doctrine's own three-commit shape plus one strengthening.
  `806ac040` prefactor: the session double extracted to `tests/fakes/monitoring_db.py` and six
  modules rewired, 7 files, +57/-166, `230 passed in 259.49s` against the `263.91s` baseline at
  `c2fd486d`, same selection and same count. `26275613` red alone: the arm failed naming five kinds
  of swallowed read, confirmed by running the committed state. `c01e4d47` green: an awaitable
  `execute` returning a result whose `scalar_one_or_none()` is `None`, and `_PGDATA_VOLUME_PATH`
  pointed at the temp directory.
  📏 **`230 passed in 16.72s`**, from 259.49 s at the prefactor and 263.91 s at the baseline. Same
  230 tests, all green. A 15.5x drop, about 243 s off this selection alone, and it is a consequence
  of fixing the double rather than the goal.
  🔑 **The mutation pass found a real gap and the fifth commit closes it.** Three of four killed;
  the survivor was deleting `return_value=None` from the result double. It survives because
  `float(MagicMock())` is **1.0**, so each loader's `float(value)` succeeds and every gauge is
  published carrying a fabricated number: nothing raises, nothing is logged, and the
  swallowed-read assertion is blind to it. **A double that stops erroring can start lying**, which
  is the same blindfold one layer down. `266891c2` adds a second assertion reading the registry:
  the twelve gauges the service sets only inside an `is not None` branch must be dark, with
  `db.healthy` as the control so the check cannot pass on an empty registry. **Five of five killed
  after that**, including a subtler `0.0` lie, and neither earlier mutant was revived by the new
  guard in front of them.
  ⚠️ **This read "the four gauges" until the council caught it, C16, and the arithmetic is worth
  keeping because it is what makes the guard wide rather than narrow.** `_row_derived` covers three
  named keys plus `db.hypertable_size.*`, and `_HYPERTABLE_SIZE_TABLES` currently holds **nine**
  tables, so the assertion sweeps **twelve concrete gauge keys**, not four:
  `python -c "from booksmart.monitoring.service import _HYPERTABLE_SIZE_TABLES as t; print(len(t))"`.
  The assertion was always right; the recorded measurement of it was not, and "four" is the count of
  *branches* in the predicate rather than of gauges.
  ⚠️ **No red commit precedes `266891c2` and that is correct**, because nothing was wrong with the
  code under test. The evidence is the mutation result, not a failing run, and manufacturing a red
  state to satisfy the shape would be theatre.
  ⚠️ **The restore check in the mutation driver fired on LINE ENDINGS, not on content**, which is
  the case `[[surviving-mutant-may-be-a-harness-defect]]` already names: `git checkout --` writes
  CRLF while the in-memory original is LF, so a byte comparison reports a difference on every
  restore that actually worked. The driver now asks `git status --porcelain` for that path, which
  is the authoritative check.
**REOPENED 2026-09-02 turn 24**, operator: *"ok I'll go with your recommendations do whats necessary
to complete this work"*, effort at max. **I had mis-binned the three follow-ups as bin 3.** The
original request was *"apply the useful concepts to our own projects, we want to have tests that are
useful"*, which is exactly what they are, so they were bin 1 and the close should not have carried
them. DE-49 is taken as well: `opus-reviewer`'s own definition names *a whole-plan/multi-commit
close* as its third trigger, and my earlier reasoning addressed only the live-trading-path trigger.
**NEXT:**
1. ~~**Step A, `tests/fakes/`.**~~ **DONE**, `1da83e46` and `cf642c08`. See DONE above for what
   landed and for the two figures in this entry that were wrong.
2. ~~**Step B, the two byte-identity prompt gates.**~~ **DONE**, `dc8d892e` red and `c2fd486d`
   green, 9 mutants and 9 killed. See DONE above.
3. ~~**Step C, the monitoring clock.**~~ **DONE**, `806ac040` prefactor, `26275613` red, `c01e4d47`
   green, `266891c2` the strengthening the mutation pass forced. See DONE above for the numbers.
   Everything below is kept as the record of a refuted premise, not as outstanding work.
   ⛔ **The premise is dead twice over and the follow-up
   as I wrote it must not be attempted: "injecting a clock is the single largest runtime win left
   and it is a `src/` change" is wrong on BOTH clauses.** The clock is *already* injected, by the
   tests themselves - `tests/integration/test_monitoring_feed_age_warning.py:121` and its four
   siblings all wrap their cycles in `patch("booksmart.monitoring.service.datetime")`. And no
   `src/` change is called for.
   📏 **Measured at `c2fd486d`: `230 passed in 263.91s`**, the 25 slowest summing
   to about 172 s and every one of them a monitoring test. Slowest is
   `TestNoFalseFire::test_the_status_cadence_baseline_stays_silent` at 17.22 s over 12 cycles, so a
   single `await svc._collect_cycle()` costs about 1.4 s against doubles. Reproduce with
   `git checkout c2fd486d` then `$env:PYTHONPATH="src"; python -m pytest tests/test_monitoring.py
   tests/integration -q --durations=25`.
   🔑 **ROOT CAUSE, profiled rather than reasoned:** cProfile over one cycle in the tests' own
   arrangement, which is `cProfile.run("asyncio.run(svc._collect_cycle())")` inside a
   `monitoring_db()` block with the service built as the tests build it. `_collect_db_metric` is
   3.217 s of a 3.221 s cycle, and
   inside it 13 `structlog` calls cost 3.215 s, all of it `rich` rendering tracebacks. The session
   double is a `MagicMock`, so **every** `await session.execute(text(...))` raises
   `TypeError: object MagicMock can't be used in 'await' expression` - 72 of them across the run.
   Each is swallowed by a per-loader `except Exception: logger.warning(..., exc_info=True)`, and
   nothing configures `structlog` in any conftest, so the suite runs on the dev `ConsoleRenderer`
   and pays about 0.25 s per traceback. Event counts per cycle: 9
   `monitoring.db_hypertable_size_failed`, 1 each of `db_pgdata_failed`, `db_tape_age_failed`,
   `db_bars_age_failed`, plus 2 `pgdata_volume_unreadable`.
   ⚠️ **This is a CORRECTNESS defect first and a runtime defect second, and it is the
   "contained seam is a test blindfold" memory made concrete.** Six test modules hand the service a
   double that satisfies nothing; production's defensive `try/except` makes that survivable, so the
   tests are green while every database gauge in them is dark. The cost is the only reason it was
   ever visible.
   ⚠️ **Second, independent seam: `_PGDATA_VOLUME_PATH` defaults to the container path `/app/data`**
   (`service.py:328`), which does not exist on this host, so `shutil.disk_usage` raises `OSError`
   and the headroom gauge is dark in every test run too. Production is unaffected: the path exists
   inside the container.
   ✅ **DECIDED, and the reasoning matters because the cheap fix is the wrong one:** do NOT mute
   `structlog` in the conftest. It would return the runtime suite-wide and leave both blindfolds in
   place, and the expensive renderer is the smoke detector that found them. Fix the doubles instead;
   the runtime falls out as a consequence.
   ✅ **Three commits, the doctrine's own shape, and all three landed as planned.** *Prefactor*
   `806ac040`: the session double, byte-identical in all six modules, extracted to
   `tests/fakes/monitoring_db.py`, behaviour-preserving. It measures NO resilience and is not
   reported as if it did - the subject did not move, and restructuring test support is the third
   legal standalone shape. *Red* `26275613`: an arm in `tests/fakes/test_contracts.py` driving a
   real `_collect_cycle` over the shared arrangement and asserting no read failed, via
   `structlog.testing.capture_logs`. *Green* `c01e4d47`: an awaitable `execute` returning a null
   result, and a readable pgdata path.
   ⚠️ **`tests/fakes/__init__.py` says the package is for types we do not own, and `AsyncSession`
   qualifies**, so this belongs there on the charter as written, not by stretching it.
   ⚠️ **My recorded figure of "28 tests pay about 236 s" is REFUTED**: 106 tests in 37.22 s,
   slowest 6.11 s. It came from a durations file, which is the same instrument that produced the
   blocker's false premise, and I quoted it a second time without re-measuring.
   📌 Step B's finding, kept because it is the reason step B closed the way it did:
   `tests/ai/test_prod_orchestrator_unchanged.py` asserted `_sha(s) == _GOLDEN_BRIEF_SYS` bare at
   six sites, so a failure printed two hex strings and named no surface. **No golden TEXT is stored
   anywhere**, only hashes, so a real diff would mean committing a derived duplicate of files the
   repo already tracks under `skills/` and `config/templates/`. Rejected on "replace, do not
   accumulate"; the fix was subject, expected, actual, size delta and re-pin pointer.
4. **Step D. IN FLIGHT, and only the council is left.** Both gates are GREEN and the durations
   follow-up is closed; the numbers are in the STATUS block above. The two council legs are
   dispatched and running, also logged above with their report paths and the `ls` that reveals a
   loss. **What remains:** read both reports when they land, write each one to its tracked path
   BEFORE acting on it or answering, consolidate them into
   `docs/testing-doctrine-council-consolidated.md`, then fix what they find in the doctrine's own
   red-then-green shape and re-run both gates.
   ⚠️ **A disagreement between the legs is the point of running two**, so record where they differ
   rather than merging it away, and say which one the evidence supports.
   ✅ **BOTH LEGS REPORTED AT TURN 49 AND ALL THREE REPORTS ARE COMMITTED**, each written to its
   tracked path before it was acted on: codex `406e66aa`, opus `7952c248`, consolidated `4597d823`.
   Codex says **REJECT** (1 blocker, 6 major, 4 minor); opus says **ACCEPT-WITH-FIXES** (19 raw
   candidates culled to 10 verified and 9 refuted, no blocker).
   🔑 **The verdicts disagree because the EVIDENCE barely overlaps, not because one leg was harsher.
   Three of 21 findings converge and eighteen were seen by exactly one leg**, so the union is the
   finding set. **Neither leg could have reached the other's headline finding with the tools it
   had**: codex ran no suite, because a read-only sandbox has no writable temp directory, and opus
   scoped itself to the repository while codex's blocker lives in two files outside it. That is the
   case for two legs, made by accident rather than by design, and it belongs in the DE-49 record.
   ⚠️ **The blocker GREW on verification, and the part that grew is mine rather than either leg's.**
   Codex checked two files for the refuted "answers yes to every mutation, maximum sensitivity"
   clause. A sweep of every markdown file under the user root found it has **already propagated to a
   second project**: `Projects/hedgemaster/AGENTS.md:201-202` and that repo's own
   `.claude/skills/pin-the-defect/SKILL.md:86-87`, plus `~/.claude/CLAUDE.md:273`. The global skill
   *was* corrected and `AGENTS.md:65` carries the full retraction, so the correction reached two of
   five live copies and missed three, and the three it missed are exactly the ones a future project
   loads.
   📋 **The adjudicated finding list and the fix order are in
   `docs/testing-doctrine-council-consolidated.md`**: 11 findings that change code, 6 that change
   text, one half refuted. Fixing in that order, each in the doctrine's own red-then-green shape.
   ⚠️ **Two of them are this package failing its own test, and they are the two worth naming:** the
   file that enforces the anti-change-detector rule contains a change detector (nothing pins
   30/300/900; every arm derives its expectation from `TIMEOUT_SECONDS` itself, so 29/299/899 stays
   green), and the doctrine that says to correct a refuted claim left the refuted claim standing in
   three places.
   **Council fixes, in the order the consolidated report sets. ALL SEVENTEEN ARE CLOSED. Remaining:
   both gates and the push.**
   - ✅ **C5 and C7 CLOSED**, `d4608aa0` red, `a1926924` green, `39a41a0e` the arm the mutation pass
     forced, `b6205468` the four callers and the move. **Root-caused one level below either leg:**
     the four tests hardcoded 18765 to 18768 *because* `WebSocketServer.port` returned the
     configured value, so `port=0` read back as 0 and no caller could build a URL. Fixing the
     accessor removed the reason for both workarounds in the tree, the hardcoded ports and
     `_server_url`'s reach into `_server.sockets`, which was also an assert on private state.
     🔑 **The survivor was NOT equivalent and the probe is why.** Dropping the `sockets` clause
     survived four arms. Measured on a live bind: `close()` leaves one socket, `wait_closed()`
     leaves none, and `stop()` (`server.py:574-577`) is suspended at that await while it happens,
     so anything else on the loop sees a server object with no sockets and the unguarded property
     raises `IndexError`. One arm arranges exactly that state. **4/4 after the whole set was
     re-run**, not the survivor alone.
     ⚠️ **C7's `--run-live` is registered NOWHERE**, so `skipif(True)` was unconditional and the
     test could never run under any flag. The size taxonomy is already that gate, so the test moved
     to `tests/e2e/test_uoa_live.py` and is large by the directory default. It had to move rather
     than take a marker: its old module declares `medium` at module level and `size_of` raises on
     two sizes. `tests/e2e` default run goes from `63 passed, 1 skipped, 25 deselected in 15.38s`
     to **`66 passed, 26 deselected in 6.81s`**, so the last skip in that tier is gone.
   - ✅ **C1, C2, C3 and C11 CLOSED together**, because they are one fix area rather than four:
     `c8ea2f0e` prefactor, `086ac575` the test-support move, `465e877e` red, `5ff82a69` green,
     `e849a9ed` the strengthening the mutation pass forced. **C11 is closed structurally, not
     patched three times:** the prefactor lifted `_git`, `_blob` and a third copy of the diff header
     walk into `scripts/check_encoding.py`, so there is now one place a fix can reach. Then
     `git_output` raises `GitFailed` instead of returning an empty stdout, and `parse_range` refuses
     a half-written range. Both gates exit 2 on either.
     🔑 **The two survivors were a defect in the ARM, not in the fix.** `except (ValueError,
     GitFailed)` narrowed to `except ValueError` survived, because `GitFailed` is a `RuntimeError`,
     so it propagates and Python exits 1; `assert returncode != 0` could not tell a refusal from a
     crash. The arms now assert `== 2` and no traceback. **7/7 after the whole set was re-run.**
     ⚠️ **Found a defect neither leg reported, in the package that added the taxonomy:**
     `TestEndToEnd` in `tests/scripts/test_comment_budget.py` shells out to git while classified
     small. Fixed in the red commit.
   - ✅ **C4 CLOSED**, `a053d557` red, `38cf2aac` green, `492437cd` the arms the mutation pass
     forced. Four spellings returned clean: a keyword duration (`asyncio.sleep(delay=1)`), an
     annotated hoist (`got: list = obj._x`), and a private read through `vars(obj)["_x"]` or
     `obj.__dict__["_x"]`. Three controls came with them, and the third is the one that shapes the
     rule: an underscore-prefixed key in an ordinary mapping is a key, so the receiver still has to
     be `vars()` or `__dict__`.
     🔑 **The survivor is the "new guard unpins the old guard" memory running in reverse, which is
     why the whole set had to run.** Removing the `self`/`cls` exemption in `_is_private` broke
     nothing: both arms that claim to cover it call the helper, and a private METHOD call is skipped
     a step earlier by a rule added *after* them, so neither reached the exemption. The later guard
     took over the only case the earlier one was measured on. One arm per name pins it now.
     **29/29 killed**, over every guard in the file plus the three shared ones, not the seven added.
   - ✅ **C6 CLOSED**, `daf9e7d3`, and it is this package failing its own test. **Reproduced before
     it was fixed**: setting `TIMEOUT_SECONDS` to 29/299/899 left all seventeen arms green, which is
     the council's claim exactly and is the change detector the file exists to forbid. The fix is one
     literal whole-object comparison, declared as the one such arm in the file because the table IS
     the contract. The same mutant now fails exactly that arm and nothing else.
     🔑 **`test_the_budgets_increase_with_the_size` was KEPT rather than replaced.** A swapped 30/300
     mutant kills it, so it is the arm that still objects when the numbers are recalibrated and
     inverted, which the literal pin cannot see once somebody edits both sides. 3 mutants, 3 killed.
   - ✅ **C10 CLOSED**, `090ccf38`. The `small` marker's help text had lost `no database` and
     `no wall clock` against the taxonomy in `AGENTS.md` and this file, so `pytest --markers` was
     printing a narrower rule than the one that binds. Text only, no behaviour, no red commit.
   - ✅ **C8 CLOSED**, `a8c7ed86` red and `31ccd6b2` green. The shared arrangement pointed
     `_PGDATA_VOLUME_PATH` at `tempfile.gettempdir()`, which EXISTS, so `shutil.disk_usage`
     succeeded and every module using the fake published **the developer's own free space** as a
     gauge. The red printed `25887318016`, this host's real 24.1 GiB. It is a small test reading the
     machine it runs on, and a wall-clock dependency on a second axis: the value differs between two
     runs of the same test.
     🔑 **Patched at the CALL, not by pointing the path somewhere real.** `shutil.disk_usage` is the
     only reader of `_PGDATA_VOLUME_PATH` in `service.py`, so patching the call makes the path
     irrelevant and the path patch was removed rather than kept beside it.
   - ✅ **C9 CLOSED**, `fe25ef98` red and `4763184b` green. `MagicMock(spec=AsyncSession)`, because
     an unconstrained double answers a name the real type lacks, so a test can assert on a path
     production could never reach. **The absent member was measured, not guessed**: `AsyncSession`
     lacks `query`, which is the SQLAlchemy 1.x sync-Session name and therefore the mistake this
     actually prevents. Both arms fail loudly if SQLAlchemy moves either way, since a double for a
     type we do not own has to refuse what the real type refuses.
     🔑 **10/10 killed on the whole `tests/fakes` set**, not the four added: the six pre-existing
     guards were re-run per [[new-guard-unpins-the-old-guard]] and none was revived. The C8 mutants
     include restoring the temp-directory patch, which is the exact defect the red commit caught.
   - ✅ **C12 and C13 CLOSED across all five live copies plus the memory**, which is more than either
     leg asked for, because the sweep found the refuted claim had already propagated to a second
     project. Text only, so no red commit: `b49fc347` here, `d2b83d9` in `Projects/hedgemaster`
     (a separate repository, separate history), and unversioned edits to `~/.claude/CLAUDE.md` §12,
     `~/.claude/skills/pin-the-defect/SKILL.md` and the `feedback-tests-that-pin-the-defect` memory
     with its `MEMORY.md` index line.
     🔑 **C13 is the substantive one and I DECLINED half of the opus leg's proposed wording.** It
     offered "an edit to an assert, or to an arrange that exists only to reach past the seam the test
     asserts through". The second clause is vague to the point of being unusable: *every* private
     arrange reaches past the seam, so it re-admits the contradiction it was meant to remove. **The
     rule shipped is an edit to an ASSERT, full stop**, with one exception that is a stronger signal
     rather than a hedge: an arrange that cannot be rewritten at all, because the state it forced no
     longer exists. The reasoning is that the doctrine already priced the arrange coupling in - it
     permits the shortcut and calls the loud break a benefit - so counting that same break as a
     defect makes the doctrine convict its own endorsed practice.
   - ✅ **C14 CLOSED**, in the STEP A entry above. Nothing in the tree: `1da83e46`'s signature change
     is correct and `cf642c08` pins it. What was wrong is the record calling the commit
     behaviour-preserving while its own message discloses otherwise, and offering a census of NAMES
     as the proof.
   - ✅ **C15 CLOSED**, and the corrected figure was itself about 35% high. Re-derived with the gate's
     own `findings_for_source` rather than a grep beside it: **750 findings over 87 files**, not
     1,016 over 136. The opus leg got 751/88 at `337e7ff1`; the one that left is the
     `server._server.sockets[0]` assert C5 removed, which is the two measurements agreeing. The
     command is now written out in full at the row, per C17.
   - ✅ **C16 CLOSED**, "four gauges" is **twelve concrete keys**: three named plus
     `db.hypertable_size.*` over the nine tables in `_HYPERTABLE_SIZE_TABLES`, counted with a command
     at the row. Four is the number of BRANCHES in `_row_derived`, not of gauges. Corrected in this
     file and in `tasks/lessons.md`, which had inherited it. The assertion was always right.
   - ✅ **C17 CLOSED.** The three headline measurements that cited untracked evidence now carry the
     command instead: the 230-test timing names its checkout and its exact pytest selection, the
     3.217 s profile names what was profiled and how, and the C15 census is written out as runnable
     code. No scratchpad path is load-bearing in the record any more.
5. Two pieces of the deliverable sit OUTSIDE this repository and no `git revert` reaches them:
   `~/.claude/CLAUDE.md` section 12 and `~/.claude/skills/pin-the-defect/SKILL.md`. They stay the
   text for the operator to read and amend, and they are machine-local and unversioned.
**DECIDED:**
- The corpus is the whole TotT series plus the two named posts and their outbound links,
  because the second link is the blog home page and the series is what it fronts.
- Extraction (post digests, suite measurements, lessons.md digest) went to Sonnet; synthesis,
  clash rulings and the doctrine text stayed with the main loop.
- The deliverable includes code, not doctrine alone. A size taxonomy nobody can run is a
  comment, and this repo's own history says an unenforced rule decays: the no-CI rule was in
  AGENTS.md while two files were committed with unsorted imports, which is why
  `scripts/hooks/pre-commit` exists at all.
- **Implementation runs in the main loop on Opus 5**, which is what the routing table in
  [[no-fable-at-implementation]] names for the implement role. The 2026-08-31 breach was a
  *Fable max* session implementing; the operator moved the model line to Opus 5 immediately
  before saying "continue to the end of the task", so the boundary that rule guards is cleared.
- Bash executes again on this host. A side-effect probe wrote
  `scratchpad/bashprobe2.txt` and PowerShell read it back. The 2026-08-31 silent-no-op
  measurement in AGENTS.md is stale and is corrected there.
**OPEN:**
- Nothing. The three bin-3 follow-ups are in the D497 evidence column and the two decisions that are
  the operator's are DE-48 and DE-49. Nothing is held only in this file or only in a message.

## Dispatches

Working tree at `e9b5685b` when the six agents ran; HEAD is `dc305748` now, moved by the other
session on this tree. All six read scratch files or the tree; none edited the tree. All six
reported and all six reports are read, so nothing is outstanding.

| Agent | Model | Scope | Report path (scratchpad) | Left anything behind? |
|---|---|---|---|---|
| tott-digest-a | sonnet | INDEX.md `[tott]` lines 21-54 (2007-2009) | `digest-a.md` | landed, read |
| tott-digest-b | sonnet | INDEX.md `[tott]` lines 55-88 (2009-2020) | `digest-b.md` | landed, read |
| tott-digest-c | sonnet | INDEX.md `[tott]` lines 89-120 (2020-2026), the 3 external pages, the home page | `digest-c.md` | landed, read |
| suite-survey | sonnet | measure the shape of `tests/`, `frontend/` tests and the bridge tests; run the full suite with durations | `test-suite-survey.md`, `pytest-durations.txt` | landed, read |
| lessons-digest-1 | sonnet | `tasks/lessons.md` lines 1-3232, testing entries only | `lessons-testing-digest-1.md` | landed, read |
| lessons-digest-2 | sonnet | `tasks/lessons.md` lines 3233-6464, testing entries only | `lessons-testing-digest-2.md` | landed, read |

Scratchpad: `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\d2f014d7-dcd4-46ca-953e-83014c9f10c9\scratchpad`

## Request

Operator, 2026-09-02: upgrade the engineering process for testing, in this project and future
ones. Explore the three shared resources thoroughly, including their nested links, and apply
the useful concepts so that the tests are useful. Where current practice and the resources
clash, take the sounder software-engineering decision. Token-efficient: Sonnet and Haiku for
the simpler work, never at the cost of quality.

## Sources

| Shared link | Resolves to |
|---|---|
| `t.co/UYbV97UZA6` | Testing on the Toilet: Change-Detector Tests Considered Harmful (2015-01-27) |
| `t.co/Lm5xBJU01o` | testing.googleblog.com home, which fronts the TotT series (113 posts) |
| `t.co/46KDqxIQpW` | Test Sizes, Simon Stewart (2010-12-13) |

## The measured starting point

Every figure below is from `test-suite-survey.md` and `pytest-durations.txt`, taken at
`e9b5685b`. They are the "what we do today" column of the table.

| Measurement | Value |
|---|---|
| Test files / test defs / collected | 391 / 6,299 / 7,332 |
| Full run | 7,305 passed, 27 skipped, 14,930 warnings, 717.24 s |
| Collection errors | 0 |
| `MagicMock` / `AsyncMock` / `patch(` / `patch.object` / `monkeypatch.setattr` | 233 / 259 / 110 / 33 / 167 |
| `create_autospec` | 0 |
| Interaction assertions (`assert_called*`, `assert_awaited*`, `assert_not_called`) | 93 |
| `call_args` / `call_count` | 107 / 37 |
| `Fake*` classes / files holding them / with a test of their own | 31 / 20 / 0 |
| Duplicated fake names | 7 (`FakeSVITracker` x3, `FakeBook` x3, `FakeWebSocket` x3, `FakeHeatmap` x2, `FakeFeed` x2, `FakeNatsClient` x2, `FakeAsyncClient` x4 in one file) |
| Lines reaching into `_private` state from a test | 3,210 (see the correction below: reaching is not asserting) |
| `asyncio.sleep` in tests / files | 233 / 48 |
| `time.sleep` in tests | 2 |
| `datetime.now(` in tests / files | 328 / 84 |
| `freeze_time` marker sites / `FakeClock` | 7 / 1 file (9 in the first pass, refuted by the work: `git grep -c` at `91b2d665^` totals 7 across four files) |
| Registered markers / `--strict-markers` / default timeout | none / no / none |
| Slowest tier | `tests/integration` monitoring, 5-23 s per test, 28 tests, about 236 s of wall clock |
| `tests/e2e` | 7 files, about 30 tests, each self-skipping after about 4.05 s |
| Frontend | 188 test files, 0 snapshots, `restoreMocks: true` |
| Bridge (xUnit) | 19 files, 236 `[Fact]`, 7 `[Theory]`, Moq referenced but unused |

Two of those numbers decide most of the table.

⚠️ **The first one was restated into a claim it does not support, corrected 2026-09-02 after the
phase review, and the restatement is the error worth naming: REACHING IN is not ASSERTING, and the
whole ruling turns on that difference.** The row measures lines that reach into `_private` state from
a test. It was then written up as "3,210 lines assert on private state", and the rule that shipped is
*private state may ARRANGE, never ASSERT*, so the number quoted as the size of the debt counts a
practice the rule explicitly allows. Re-measured at the survey commit `e9b5685b`, with each figure
labelled by what it counts:

```
lines reaching into ._private:    4058
assert-lines touching ._private:   984
```

⚠️ **The correction was itself about 35% high, in the very commit whose subject was correcting
figures, and it is corrected here for the second time. Council finding C15.** It said the gate's own
AST count was **1,016** nodes across 136 files, so "the change-detector surface is about 1,000
lines". Re-derived with the gate itself rather than a grep beside it, by running its
`findings_for_source` over every tracked test file with every line treated as added, which opens the
forward-only window to the whole tree. The command, in full, because a figure that cannot be
re-derived gets re-typed:

```python
# repo root, PYTHONPATH=src
import subprocess, sys
from pathlib import Path
sys.path.insert(0, "scripts")
import test_hygiene

files = subprocess.run(["git", "ls-files", "tests/*.py", "tests/**/*.py"],
                       capture_output=True, text=True, check=True).stdout.split()
hits = []
for rel in files:
    source = Path(rel).read_text(encoding="utf-8")
    hits += test_hygiene.findings_for_source(rel, source, set(range(1, source.count("\n") + 2)))
priv = [f for f in hits if "sleep" not in f.detail]
print(len(files), len(priv), len({f.path for f in priv}))
```

```
test .py files=402
private-assert findings=750 across 87 files
sleep findings=65 across 28 files
```

**So the surface is about 750 findings over 87 files, not 1,016 over 136.** The opus leg got 751/88
at `337e7ff1`; the one that left is the `server._server.sockets[0]` assert C5 removed. **The debt is
still roughly 4.3x smaller than the 3,210 first quoted**, so the ruling does not move and the error
ran in the safe direction both times. What moves is the number that gets quoted back later, which is
the whole reason this row exists. 🔑 **The tell, and it is the same one twice: neither figure came
from the gate.** The 3,210 came from a grep that counts reaching rather than asserting, and the 1,016
came from a variant count that dropped the private-method-call exemption the claim said was applied.
Name the command, so the figure is re-derived rather than re-typed.

The second: **14,930 warnings** looked like a mess of many causes and is not: a
three-file sample returned 498 warnings, and all 498 were
`pytest_freezegun.py:17: DeprecationWarning: distutils Version classes are deprecated`, about two
per test. One dependency produces essentially the whole number.

## Synthesis: the clash table

Sixteen rulings. "Clash" means the resource and current practice disagree on something that
matters; "gap" means the resource covers ground we have no rule for; "agrees" means we already do
it and the ruling is to write it down so it survives a session.

| # | Principle | Source | What we do today | Verdict | Ruling |
|---|---|---|---|---|---|
| 1 | Test sizes are a declared property with enforced limits: small = no network, no disk, no sleep, no threads, no other processes | Test Sizes (2010-12-13) | No markers registered at all, no `--strict-markers`, no default timeout, 233 `asyncio.sleep` calls across 48 files | Gap | **Adopt, with directory defaults.** Register `small`/`medium`/`large`, turn on `--strict-markers`, auto-mark `tests/integration` medium and `tests/e2e` large in `conftest.py`, everything else small. Size is declared, not inferred, and an unmarked test is small, which is Google's own default |
| 2 | Sizes get enforced timeouts (60 s / 300 s / 900 s) | Test Sizes | `pytest-timeout` installed, one `@pytest.mark.timeout` in the whole suite | Gap | **Adopt, at 30 / 300 / 900.** Small drops to 30 s because our slowest genuinely-small test is far under it and 60 s only delays the report. On Windows the plugin uses the thread method, which dumps every stack and kills the run: loud is correct for a hang |
| 3 | Large tests are run separately from the fast feedback loop | Test Sizes, SMURF | `python -m pytest tests -q` runs `tests/e2e`, whose 30 tests each spend about 4.05 s failing to connect to `ws://localhost:8765`, a port compose never publishes, then skip | Clash | **Exclude large from the default run** via `addopts = -m "not large"`. The gate command's text does not change. We were paying about 2 minutes per run for a guaranteed skip. `-m large` runs them when a stack is up |
| 4 | Change-detector tests are harmful: a test that must change whenever the implementation changes has negative value | Change-Detector Tests Considered Harmful (2015-01-27) | about 1,000 lines ASSERT on `_private` state, for example `assert len(detector._candidates) == 0` (4,058 reach in; the two are not the same and the first write-up conflated them) | Clash | **Two-sided criterion, forward-only.** A test must be *sensitive* (mutation kills it) and *resilient* (a behaviour-preserving refactor leaves it untouched). Assert through the public surface. Private state may ARRANGE, never ASSERT. The existing lines are not a work list |
| 5 | The refactor is the detector: if a behaviour-preserving change forces a test edit, that test was a change detector | Change-Detector Tests, Prefactoring (2026-07) | `pin-the-defect` covers sensitivity only, via mutation | Clash with our own doctrine | **Add the resilience axis to the skill.** Mutation measures one direction and cannot see the other. Commit shape becomes prefactor (behaviour-preserving, touches no test) then red then green. A prefactor commit that has to touch a test has found one |
| 6 | Prefer real implementations; then fakes; then stubs; mocks last | Increase Test Fidelity By Avoiding Mocks, Know Your Test Doubles, Testing Against Interfaces | 635 double constructions against 31 fakes, none of which has a test | Clash | **Real > fake > stub > mock, and a fake needs a contract test.** New fakes live once under `tests/fakes/<subject>.py` with a test that runs the same assertions against the real implementation. A fake with no contract test is a second implementation nobody checks |
| 7 | Do not mock types you do not own; wrap them | Don't Overuse Mocks, digest-b | 110 `patch(` sites, many on third-party surfaces. `respx` is installed and used **nowhere**: zero occurrences across `src`, `scripts` and `tests` | Clash | **Wrap and fake at our own seam.** Patching someone else's module means the test passes when their release breaks us. `respx` is the named pattern for hermetic HTTP against `httpx`; it stays undeclared until something imports it, because declaring an unused dependency is the same error in the other direction |
| 8 | Test state, not interactions. Verify only state-changing calls, and only the relevant arguments | Testing State vs Testing Interactions, Include Only Relevant Details | 93 interaction assertions plus 144 `call_args`/`call_count` reads; `test_monitoring.py` alone holds 60 | Clash, narrowly | **Interaction assertions are for calls that ARE the effect**: a Telegram send, a NATS publish, a DB write. Assert the call happened and the arguments that matter. Never assert call order or a full argument tuple unless order is the contract |
| 9 | Prefer narrow assertions; at most one full-equality golden per object | Prefer Narrow Assertions, Keep Tests Focused | Two sha256 byte-identity prompt gates; 43 assertions in the largest single test | Apparent clash, resolved | **Keep the byte-identity gates.** D23 re-pinned them deliberately: they gate drift on the live prompt, so the bytes ARE the contract, which is the documented exception. Everything else narrows. Follow-up: make their failure actionable with a readable diff instead of a bare hash |
| 10 | Test failures should be actionable: the message names the expectation, the actual value and the subject | Test Failures Should Be Actionable | 262 `caplog` uses in 31 files, 32 asserting on literal rendered strings | Clash, narrowly | **Assert on the structlog event key and the fields, never the rendered sentence.** We chose stable event keys for exactly this reason; asserting the prose re-couples the test to formatting |
| 11 | Choose values that are non-default, distinct per input, and on boundaries; test empty and null | Choosing Values For Robust Tests (2026-06), Data Driven Traps, The Invisible Branch | Already a strong habit here; several `tasks/lessons.md` entries say the same | Agrees | **Write it into the skill.** Parametrize only pure input-to-output functions, always with `ids=`. A parametrized test over a stateful object hides which arm actually exercised the branch |
| 12 | Do not sleep; inject the clock and wait on events with a timeout as a safety net | Avoiding Flakey Tests, Contain Your Environment | 233 `asyncio.sleep` calls, 328 `datetime.now(`, 28 monitoring tests burning about 236 s | Clash | **Small tests carry no wall-clock dependency.** `asyncio.sleep(0)` to yield is fine, a nonzero sleep is not. New time-dependent code takes its clock in the constructor. Enforced forward-only by `scripts/test_hygiene.py` |
| 13 | Coverage is a map, not a target | Code Coverage Best Practices, Coverage is Not Strongly Correlated With Quality | `pytest-cov` installed, no threshold gate anywhere | Agrees | **No coverage gate, ever.** Mutation stays the sufficiency instrument. A percentage gate rewards exactly the tests this whole document is trying to remove |
| 14 | Risk-driven QA design comes before the tests | QA Design, SMURF, A Matter of Black and White | Plans name what to build, rarely what could go wrong | Gap | **The plan names the risk before the code.** For a heuristic detector, name the must-have set (must fire) and the nice-to-have set (may fire) separately, so tuning cannot silently trade one for the other |
| 15 | DAMP over DRY; no logic in tests; the name carries the scenario and the expected outcome | Tests Too DRY, Don't Put Logic in Tests, Writing Descriptive Test Names | Already good: 6,285 of 6,299 test names are descriptive sentences, 14 are method-named | Agrees | **Keep the style and ban `test_<method>` for new tests.** The 14 stay; forward-only |
| 16 | Follow the user in UI tests; a functional core with an imperative shell makes most of the system small-testable | Testing UI Logic? Follow the User, Functional Core Imperative Shell | Frontend already uses testing-library with 0 snapshots and `restoreMocks: true` | Agrees | **Keep it, and make it the rule for new services too:** a detector takes its clock and its I/O ports in the constructor, so its logic is a small test and only the shell needs a medium one |

## The rulings that needed an argument, written out

**Why sizes rather than the test pyramid.** SMURF and the "one large test per use case" post both
argue the pyramid is the wrong shape to reason with, because it ranks tests by an implied scope
nobody defines. Sizes are mechanical: a property of the test, declared, enforced by the runner. On
this repo the pyramid was never the problem. The problem is that `tests/integration` and
`tests/e2e` are indistinguishable from unit tests at the command line, so the fast loop pays for
the slow ones on every run. Sizes fix that with three markers and one conftest hook.

**Why the default gate stops running e2e, and why that is a coding call and not the operator's.**
The AGENTS.md gate text stays `python -m pytest tests -q`. What changes is what that resolves to.
The e2e tier cannot pass on this host: `WS_PORT` is not published by compose, `WSTestClient.connect`
catches `OSError` and calls `pytest.skip`, and the survey timed about 30 of them at 4.05 s each. So
the default run pays about two minutes to reach a skip that is guaranteed by the network topology.
Removing that is a coding decision that pertains to the task, which the operating rules make mine.
It is reversible in one line, and `-m large` still runs them against a live stack.

**Why the byte-identity prompt tests survive a doctrine that attacks goldens.** Narrow assertions
and "at most one full-equality golden per object" would ordinarily condemn a sha256 over a rendered
prompt. They do not here, because the bytes are not an implementation detail that leaked into a
test: they are the product. D23 records the ruling directly, that leaving the gate red would file
the next unintended prompt drift under "known red" and make it invisible. `_load_skill` raising on
a missing file rather than degrading silently is the same instinct one layer down. The legitimate
complaint is the failure message, and that is a follow-up rather than a reason to delete the gate.

**Why mutation testing is not enough, which is a correction to our own skill.** `pin-the-defect`
asks one question: change the behaviour, does this test fail? That measures sensitivity. A change
detector is maximally sensitive; it fails for every mutation and also for every rename, extraction
and inlining. So mutation alone would rate our worst tests highest. The second axis is resilience,
and the cheapest instrument for it is a commit we already make: the prefactor. If a
behaviour-preserving change forces a test edit, that test is coupled to structure rather than to
behaviour, and the edit is the evidence. This is the single most useful thing the corpus adds to
what we already had.

**Why private state may arrange but never assert.** `assert len(detector._candidates) == 0` breaks
when the collection is renamed, when it becomes a deque, when the same information moves to a
counter, and in none of those cases has the product changed. Arranging with private state is
different: it puts the object into a state that would otherwise take a long setup, and if the
internals move, the ARRANGE fails loudly at the point of the change rather than silently asserting
the wrong thing. Forward-only, because about 1,000 lines is not a work list and the corpus is explicit
that a rewrite of working tests buys nothing.

**Why the fake consolidation is a backlog item and not part of this change.** Seven fake names are
duplicated across files, `FakeAsyncClient` four times inside one file. Consolidating them is
mechanical, it touches many files, and it is exactly the kind of adjacent tidy-up the blast-radius
rule forbids folding into a doctrine change. It goes to the operator as bin 3.

**Why `pytest-freezegun` goes.** It is a thin wrapper that adds a `freezer` fixture and a
`freeze_time` marker over `freezegun`, which we also have installed. It emits a `distutils`
deprecation twice per test, and that single source accounts for essentially all 14,930 warnings.
Nine marker sites and one `freezer` fixture use it. Dropping it removes a dependency, removes the
warnings, and makes a real warning visible again, which is the actual cost of the current state.

## What is deliberately NOT adopted

- **A coverage threshold.** Google's own post says coverage is a map. A gate on it manufactures
  tests that execute lines without asserting anything.
- **A sweep of the roughly 1,000 private-state assertion lines.** Forward-only, the same clause the Vale
  adoption and the comment budget both carry, and for the same reason: the corpus of existing work
  is large and rewriting working tests trades certain cost for speculative benefit.
- **`pytest-socket`, `pytest-randomly`, `pytest-xdist`, `hypothesis`, a mutation runner.** Each is
  defensible and none is free. They are measurements to take before adopting, not mandates. Order
  of expected value: random ordering first, because Google's sizes post assumes tests run in any
  order and we have never checked that ours do.
- **Renaming the 14 method-named tests.** Forward-only.

## Follow-ups (were bin 3, AUTHORIZED 2026-09-02 and now steps A to C)

⚠️ **All three figures in this list as first written were wrong, and each was wrong in the direction
that made the work look bigger or easier than it is.** They are struck through rather than deleted,
because the point of the section is now what the estimates cost.

1. ~~Clock injection for the monitoring service, which would return about 236 s of the 717 s run and
   move 28 tests from medium to small.~~ **Refuted.** `tests/test_monitoring.py` is 106 tests in
   37.22 s, and its slowest is 6.11 s. Neither "28 tests" nor "236 s" survives. Re-derived from
   suite-wide durations in step C below.
2. ~~Fake consolidation into `tests/fakes/`, with a contract test each. Seven duplicated names.~~
   **Refuted twice**: 8 by an instrument blind to underscore-prefixed names, then 35 once corrected.
   Delivered as step A over the 2 of those 35 that fake a type we do not own.
3. An actionable failure message for the two byte-identity prompt gates. ⚠️ **"Show the first
   differing line" is not available**, and the reason is a design property rather than an obstacle to
   route around: no golden TEXT is stored anywhere, only four hashes, so a line diff would mean
   committing a derived duplicate of files this repo already tracks under `skills/` and
   `config/templates/`. Rejected on "replace, do not accumulate". Step B delivers the achievable
   half instead: subject, expected, actual, size delta, and the command that re-pins.

## Completion criteria

- The synthesis table exists in this file and every row carries a ruling. **Done.**
- The skill, the global instructions and the AGENTS.md changes are committed, and the reviewer's
  findings are folded or answered in writing.
- Any code change here is red-before-green with the mutation pass reported.

Verification: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, output pasted below at close.

---

## Fake consolidation, measured 2026-09-02

`scratchpad/compare_fakes.py` walks every `test_*.py`, collects module-level classes named
`Fake*`/`Stub*`/`Dummy*`/`Recording*`/`Spy*`, and compares each duplicated name by normalised body
hash and by API set. **82 distinct double names, 35 duplicated across modules** (2026-09-02, before
step A moved two of them out).

⚠️ **That paragraph read "16 distinct, 8 duplicated" for one turn and the instrument was BLIND, which
is worth keeping visible because the defect is invisible from the output.** It matched
`node.name.startswith(("Fake", "Stub", ...))`, which is `False` for every underscore-prefixed name,
and this codebase writes its module-private doubles as `_FakeMsg`, `_StubContextEngine`,
`_StubProvider`. So the census silently dropped **five sixths of the field** and returned a plausible
small number with no warning. `compare_fakes2.py` adds `.lstrip("_")` to the key and finds
`_StubContextEngine` at 19 copies, `_StubPromptBuilder` at 16 and `_StubProvider` at 13, none of
which the first run could see. **The verdict table below did not move**, because the three big
newcomers are all doubles of our OWN interfaces and land on the same "leave" reason as
`FakeOptionsEngine`; the numbers were wrong and the ruling was not.

🔑 **The census is now its own before-and-after for step A.** Re-run after `1da83e46` it reads
**80 distinct, 33 duplicated**, and the two names that left are exactly `FakeNatsClient` and
`FakeWebSocket`. Nothing else moved, which is what a behaviour-preserving test-support prefactor
should look like from outside.

⚠️ **The mechanical answer, "consolidate all 8", is the wrong one, and this table is why.** Google's
own material argues both sides: doubles duplicated verbatim are a maintenance tax, but a shared
double that no test needs in full is the classic shared-fixture trap, and DAMP beats DRY in a test.
The discriminator used here is whether the copies are ONE thing duplicated or several things
sharing a name.

| Double | Copies | Verdict | Reason |
|---|---|---|---|
| `FakeNatsClient` | 2 | **MOVE** | 36 lines each, differing by one word of a docstring. Stands in for the `nats` client, a type we do not own, so drift is invisible until their next release |
| `FakeWebSocket` | 3 | **MOVE** | Two byte-identical at `9da1c640134e`; the third adds `send_blocker`/`send_started`, inert when unset, so the superset serves all three. Stands in for a `websockets` connection, also not ours |
| `FakeOptionsEngine` | 2 | leave | Verbatim apart from a docstring, but 10 lines of our OWN interface. An interface change breaks it loudly at the call site, so there is no hidden drift to buy off |
| `FakeSVITracker` | 3 | leave | Constructors genuinely differ, positional args against a state dict, and each documents the arm it isolates. One call convention would defeat that |
| `FakeBook` | 3 | leave | Name collision across two concepts. `test_book_reseed.py` fakes seeding (`is_seeded`/`mark_seeded`); the other two fake BBO and resting levels, and `test_value_reject.py`'s is deliberately degenerate because naked value edges are its arrangement |
| `FakeHeatmap` | 2 | leave | Overlap on `get_heatmap_summary()` only. Merging puts the 6-line sweeps double onto 27 lines of COB machinery its test never touches |
| `FakeVolumeProfile` | 2 | leave | Overlap on `get_state()` only, 22 lines against 37 |
| `FakeFeed` | 2 | **leave, recorded decision** | Its docstring says the copy is deliberate, citing D9. A decision put it there, so changing it means changing the decision first |

⚠️ **I wrote here that `FakeFeed`'s docstring was half false, and THAT was the false claim. Retracted
2026-09-02, in the same session, by the thing it predicted would not happen.** The docstring reads
*"`tests/` is not a package, and a cross-test import would couple two files that pin opposite halves
of D9"*. I refuted its first half on the grounds that eleven subdirectories carry `__init__.py`,
that `pythonpath = ["."]` puts the repo root on `sys.path`, and that
`from tests.e2e.conftest import WSTestClient` "already resolves in five files".

**All five sit under `if TYPE_CHECKING:` and never execute.** `test_stability.py:20`,
`test_rithmic.py:11`, `test_websocket_contracts.py:29`, `test_pipeline.py:11`,
`test_uoa_e2e.py:30`. A type-checking import is a claim about mypy's search path, not about the
interpreter's, and I read a static annotation as a runtime measurement.

🔑 **And the truth is worse than the docstring says, which is why the verdict never moved.** A real
`import tests` on this host resolves to
`site-packages/tests/__init__.py`, a top-level package shipped by `async_rithmic` and `eventkit`.
A regular package beats a namespace portion wherever it sits on `sys.path`, so a cross-test import
written `from tests.… import …` does not fail to find our tree; it silently finds **someone else's**.
The docstring's conclusion is correct and its reasoning is merely imprecise. Step A's package is
therefore imported as `fakes.…`, and `tests/fakes/test_contracts.py` pins that resolution so the
next reader gets a failing assertion rather than this paragraph.
