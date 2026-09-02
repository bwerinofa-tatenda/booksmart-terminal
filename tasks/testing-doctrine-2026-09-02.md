# Testing doctrine upgrade, 2026-09-02

**STATUS:** COMPLETE. All 15 review findings closed, both closing gates green, everything recorded.
**LAST UPDATED:** 2026-09-02, turn 23. Model line is Opus 5; the operator said "continue to the
end of the task".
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
**NEXT:**
1. Nothing. The task is closed.
2. Two pieces of the deliverable sit OUTSIDE this repository and no `git revert` reaches them:
   `~/.claude/CLAUDE.md` section 12 and `~/.claude/skills/pin-the-defect/SKILL.md`. They are the
   text for the operator to read and amend, and they are machine-local and unversioned.
3. **DE-49 is the operator's call**: escalate to `opus-reviewer` at max as a two-model council, or
   let the single phase review stand. Recorded rather than taken, with both sides of the case.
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

and the gate's own AST count over the current tree, after its exemptions, is **1,016** attribute
nodes across 136 files. **So the change-detector surface is about 1,000 lines, not 3,210, and the
project was carrying a debt figure roughly 3.3x too large.** The direction of the ruling does not
move, because it is forward-only either way; what moves is the number that gets quoted back later.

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

## Follow-ups for the operator (bin 3)

1. Clock injection for the monitoring service, which would return about 236 s of the 717 s run and
   move 28 tests from medium to small.
2. Fake consolidation into `tests/fakes/`, with a contract test each. Seven duplicated names.
3. An actionable failure message for the two byte-identity prompt gates: show the first differing
   line, not a hash mismatch.

## Completion criteria

- The synthesis table exists in this file and every row carries a ruling. **Done.**
- The skill, the global instructions and the AGENTS.md changes are committed, and the reviewer's
  findings are folded or answered in writing.
- Any code change here is red-before-green with the mutation pass reported.

Verification: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, output pasted below at close.
