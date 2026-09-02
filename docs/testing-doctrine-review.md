# Testing-doctrine upgrade - adversarial review

```
STATUS: complete
LAST UPDATED: all seven axes closed. F1-F15 written below with the refuted list, the cull, the
              open questions and the verdict. Both gates run and pasted.
TOOLS: Bash WORKS (side-effect probe wrote scratchpad/bashprobe.txt, PowerShell read back
       "probe-tk7q2m"). PowerShell WORKS. Both live, so everything below is EXECUTED unless
       a claim says "analytic" at the claim. Nothing in this report is analytic-only.
CHECKED (clean):
  - pyproject.toml markers vs the suite's actual marker use: every pytest.mark.<name> in
    tests/ src/ scripts/ is asyncio(675) parametrize(221) skipif(23) timeout(3) medium(2).
    All are registered (plugin or ini or builtin), so --strict-markers breaks nothing today.
    pytest 9.0.2, pytest-timeout 2.5.0 installed and declared in the dev extra. CLEAN.
  - tests/conftest.py is the only conftest defining hooks or markers. CLEAN.
  - `-m large` on the command line DOES override addopts `-m "not large"`. VERIFIED by running
    both collections. CLEAN.
  - The size hook over ALL 7,393 collected items, both tiers, read after the hook ran:
    0 items with no timeout, 0 items with two sizes. Hand-written module- and class-level
    timeouts survive. CLEAN, and this is axis 1 settled comprehensively.
  - Hygiene gate staged-blob arithmetic: partial staging (staged-clean/worktree-dirty) and
    line-number shift under partial staging both behave correctly. Deleted files and files
    outside tests/ both correctly ignored. CLEAN.
  - Unparseable staged test file is refused, not skipped. CLEAN.
  - The pragma cannot exempt a whole function body. CLEAN (bounded to one statement + the
    line above it).
  - ac48fc24 (the bars clock pin) reviewed, and @freeze_time is NOT inert on the async class
    methods it converted (probed, then mutated: removing the class decorator killed 2). CLEAN.
  - The gate's own calibration claim ("1 of 30 commits trips, both findings true positives")
    re-run and exactly right. CLEAN.
  - The 30 s small budget: slowest genuinely-small test measured at 7.93 s. CLEAN.
  - pre-commit wiring, import path, fail-closed behaviour. CLEAN.
CONFIRMED: 15 findings. F8 BLOCKER; F1-F4 MAJOR; F5, F6, F7, F9-F15 MINOR.
CULL: 29 raw -> 15 verified -> 14 refuted. The refuted list is in the report, with reasons.
VERDICT: NEEDS-FIXES on F8 alone, then escalate to opus-reviewer at max (whole-plan close).
OUTSTANDING: nothing. Review closed.
```

Subject: six commits landed on `main` up to `ba7dbb60` (91b2d665, 7cff233e, 2234ba3a,
3edffc13, ac48fc24, ba7dbb60). Citations are against the sha named
in each finding; resolve with `git show <sha>:<path>`.

---

## Findings so far

### F1 [MAJOR] `scripts/test_hygiene.py:151` (ba7dbb60) - a renamed test file is invisible to the gate

`diff_args = ["diff", "--cached", "-U0", "--diff-filter=ACM"]`. `ACM` excludes `R`, and git
detects renames in `diff --cached` by default. So `git mv` plus an edit hides every added line
in that file.

Measured in a throwaway repo (`scratchpad/diffprobe.sh`, CASE 3):

```
== CASE 3: rename + modify (git mv, then add a sleep) ==
  --- git diff --cached --name-status: ---
R064    tests/test_a.py tests/test_b.py
  --- with --diff-filter=ACM: ---
  (nothing)
  exit=0 (0 == MISSED)
```

The staged change appended `def test_four(): time.sleep(7)`. The gate returned 0. Note the
similarity score: **R064**, so git called it a rename even though a third of the file changed.
This is not a corner case reachable only by a pure rename.

Why it matters here specifically: `tasks/testing-doctrine-2026-09-02.md:228` files "Fake
consolidation into `tests/fakes/`" as follow-up 2. That work is renames. The gate the same
document ships is blind to exactly the change it also schedules.

Fix: add `R` to the filter (`--diff-filter=ACMR`) - the `+++ b/<newpath>` header
`added_lines_by_file` already reads is the post-image path, so nothing else needs to change.
`scripts/check_encoding.py:123` has the same bug and inherits the same fix.

### F2 [MAJOR] `scripts/test_hygiene.py:148-161` (ba7dbb60) - a behaviour-preserving edit to a legacy test file is refused wholesale

`git diff` reports a moved or reindented line as added, so "forward-only over added lines" is
forward-only over *diff* lines, not over *new* lines. Any edit that rewrites a test file
re-presents its legacy sleeps and private asserts as new.

Measured, CASE 11 of the same probe - wrapping module-level tests in a class, which changes no
behaviour:

```
== CASE 11: whole-file reindent (wrap in a class) of a file with a legacy sleep ==
test_hygiene: refusing the commit.
test_hygiene: tests/test_a.py:13: a test sleeps for 3s
test_hygiene: tests/test_a.py:18: a test sleeps for 8s
  exit=1
```

Sized against the real suite. Running `findings_for_source` over every file in `tests/` with
every line marked added (`scratchpad/scan_hygiene.py`):

```
TOTALS: {'private-assert': 1016, 'sleep': 65}
files with >=1 finding: 136
TOP 15 FILES:
     65  tests/test_absorption_detector.py
     55  tests/test_svi.py
     48  tests/test_liquidity_indicator.py
     41  tests/test_delta_tracker.py
     35  tests/test_monitoring.py
```

So 136 of 391 test files are hostage: re-indent, re-order or move `test_absorption_detector.py`
and the hook demands 65 pragmas or `--no-verify`. That is the operator's stated failure mode -
"a gate that fires on good code teaches people to reach for `--no-verify`" - and it fires on the
one class of edit the doctrine most wants to encourage.

Fix: score a line only when it is absent from the pre-image blob as well as present in the
diff's added set. `_blob("HEAD", path)` is already imported next door in `check_encoding`, so
the pre-image is one call away; a set-difference on line CONTENT (not number) removes the
moved-line class at the cost of about six lines.

### F3 [MAJOR] `scripts/test_hygiene.py:107-115` (ba7dbb60) - the private-assert rule is defeated by one hoisted line, and the escape is cheaper than the pragma

The rule walks `node.test` of an `ast.Assert`. Nothing else. Measured
(`scratchpad/probe_rules.py`):

```
FN hoist the private read out of the assert          -> []
FN getattr()                                         -> []
FN vars()                                            -> []
sanity: plain private read is flagged                -> [('private-assert', 2)]
```

Input that passes:

```python
def test_x():
    got = detector._candidates
    assert got == []
```

That is the same change-detector test, in a shape most people would not even notice they were
writing. `getattr(d, "_candidates")` and `vars(d)["_candidates"]` pass too.

The design consequence is the one that matters. The gate advertises `# hygiene: <reason>` as the
escape, which is visible in review. The *actual* cheapest escape is a local variable, which is
invisible in review and reads as ordinary code. A gate whose undetectable bypass is easier than
its auditable one selects for the undetectable bypass.

Same shape on the sleep rule, and here it is documented as deliberate
(`tests/scripts/test_test_hygiene.py:68-73`, 2234ba3a):

```
FN sleep via a module constant                       -> []     # SETTLE = 0.5; time.sleep(SETTLE)
FN sleep via arithmetic                              -> []     # time.sleep(0.5 * 1)
FN sleep via asyncio.wait_for on a never-event       -> []     # a real 0.5s wall-clock wait
```

The docstring's reason for exempting a computed duration ("firing on `sleep(interval)` would
teach everyone to reach for the pragma") is sound for `sleep(interval)`; it does not extend to
`sleep(SETTLE)` where `SETTLE` is a literal one line up, and it does not cover
`asyncio.wait_for(..., 0.5)`, which is a timed wall-clock wait with no `sleep` in it at all.

Fix, cheap and proportionate: constant-fold a `BinOp` of constants, and resolve a module-level
`Name` bound to a numeric literal in the same file. Leave true `sleep(interval)` alone. For the
assert rule, extend the walk to a `Name` assigned from a private attribute inside the same
function - or accept the hole explicitly in the docstring and in `tasks/`, which it currently is
not.

### F4 [MAJOR] `scripts/test_hygiene.py:100-105` (ba7dbb60) - the rule fires on private METHOD calls, which the gate's own tests declare out of scope

`tests/scripts/test_test_hygiene.py:125-129` (2234ba3a):

```python
def test_a_private_module_function_is_not_scored(self):
    """The rule is about private STATE. Calling a private function by name
    is a different argument, and not one this gate settles."""
    source = _source("def test_x():", "    assert _floor_minute(60) == 60")
    assert _rules(source) == []
```

That arm passes only because a bare `Name` is not an `ast.Attribute`. The same practice written
through an object is refused:

```
FP private method call on a class                    -> [('private-assert', 2)]
   # assert Runtime._classify(healthy) is None
FP same thing imported as a bare name                -> []
   # assert _classify(healthy) is None
```

So identical intent gets opposite verdicts, decided by import style, and the one-token edit that
flips it is `from x import _classify`.

This is not hypothetical volume. Splitting the 1,016 real hits by node shape
(`scratchpad/classify_hits.py`):

```
kinds: {'read': 759, 'call': 257}
```

**257 of 1,016 (25%) are private method CALLS, not private state reads.** Real examples the gate
would refuse today:

```
tests/ai/test_context_engine_svi_clock.py:110: assert SpecialistRuntime._svi_defer_class(healthy) is None
tests/ai/test_hunt_directive.py:180:           assert o._maybe_build_hunt_directive(now=_T0) == ""
tests/ai/test_llm_slot_budget.py:452:          assert live._veto_reserve_seconds() == pytest.approx(120.0)
```

The docstring at `scripts/test_hygiene.py:88` says "reaches into the SUBJECT's internals" and the
finding text says "an assert reads private state `.X`", which is simply false for these three.

Fix: skip the `Attribute` when it is the `func` of an enclosing `Call` - or, if calling a private
method is meant to be refused, say so in the docstring, the finding text and the test, and delete
the misleading `test_a_private_module_function_is_not_scored` arm.

### F5 [MINOR] `scripts/test_hygiene.py:91-97` (ba7dbb60) - a private constant on the EXPECTED side is refused

`_is_private` looks at the attribute, never at which side of the comparison it sits on. So
expressing an expectation in terms of the named calibration constant is refused:

```
FP expected-side private module constant             -> [('private-assert', 2)]
   # assert engine.budget == 600 * mod._BUDGET_FRACTION
```

This one is already in the tree, at `tests/ai/test_llm_slot_budget.py:262-263`:

```python
assert ten_minute._llm_slot_budget_seconds == pytest.approx(
    600 * orchestrator_mod._LLM_SLOT_BUDGET_FRACTION
```

and the scan finds about 30 more module-level private constants used the same way
(`_VALUE_EXCURSION_FADE` x4, `_LLM_SLOT_DEADLINE` x2, `_HISTORY_TYPES` x2, `_TICK_SIZE`,
`_PRICE_TOLERANCE`, `_SIDES`, ...). Naming the constant rather than retyping its value is better
practice than the literal, and the gate pushes the other way.

Volume is small (~3% of hits) and the pragma is a legitimate answer here, so MINOR rather than
MAJOR. Worth one line in the docstring at minimum.

### F6 [MINOR] `scripts/test_hygiene.py:76-84` (ba7dbb60) - the sleep rule refuses an injected fake clock, which is the fix the gate itself recommends

`_duration` matches on the NAME `sleep` and nothing else, so a fake clock's `sleep` is
indistinguishable from the real one:

```
EDGE mock.sleep assertion                            -> [('sleep', 2)]
   # fake_clock.sleep(2)
```

`tests/test_telegram_rate_limiter.py:11-23` already defines exactly that double:

```python
class FakeClock:
    """Deterministic clock: ``time`` reads the fake now; ``sleep`` advances it."""
    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds
```

Scenario: `tasks/testing-doctrine-2026-09-02.md:226` files "Clock injection for the monitoring
service" as follow-up 1. Doing that work means writing `await clock.sleep(90)` in the new tests.
The gate refuses the line, and the gate's own failure banner tells the author to "inject the
clock rather than reading it" - which is what they just did. There is no call site today, so this
is a scenario rather than an observed instance, but it is the scenario the same document
schedules next.

Fix: exempt when the receiver is a locally-constructed double, or narrow the rule to
`time.sleep` / `asyncio.sleep` / a bare `sleep` imported from either.

### F7 [MINOR] `scripts/test_hygiene.py:57-65` (ba7dbb60) - the pragma does not fire where it is most natural to write it

`_guard` is the innermost enclosing STATEMENT plus one line. A pragma above the enclosing block
therefore does nothing:

```
pragma above a for-loop, 3 asserts in body -> [('private-assert', 4), (…5), (…6)]
```

```python
def test_x():
    # hygiene: no public accessor yet
    for c in cases:
        assert c.obj._a      # still refused
        assert c.obj._b      # still refused
        assert c.obj._c      # still refused
```

The author writes the pragma once, in the obvious place, the hook still refuses, and there is
nothing in the output that says where it should have gone. The banner says "on the line", which
is true but is not what the second pinned test
(`tests/scripts/test_test_hygiene.py:139-145`, "a pragma ABOVE the statement") advertises.

Good news, verified: it cannot be abused the other way. A pragma above a `def`, on a decorator,
or inside a docstring exempts nothing (a pragma on the `def` line itself exempts the first
statement of the body and no more). So there is no whole-function evasion.

Fix: either widen `_guard` to any enclosing statement's first line, or make the failure output
name the line the pragma has to sit on.

### F8 [BLOCKER] `pyproject.toml:71` (3edffc13) - `-m "not large"` removes 63 PASSING tests from the gate, on a premise measurement refutes

The ruling rests on one factual claim, stated three times:

- `3edffc13` commit message: "the e2e suite needs a WebSocket port compose does not publish, so
  those 89 tests only ever reached a skip, at about 4 s each."
- `tasks/testing-doctrine-2026-09-02.md:143`: "whose 30 tests each spend about 4.05 s failing to
  connect to `ws://localhost:8765` ... then skip".
- `~/.claude/skills/pin-the-defect/SKILL.md:43-44`: "tests that can only pass against
  infrastructure nobody has running ... paying for a guaranteed skip on every invocation."

Measured, no stack running, nothing published on 8765:

```
$env:PYTHONPATH="src"; python -m pytest tests/e2e -m large -q --timeout=1200 -rs
...
63 passed, 26 skipped, 2 warnings in 119.32s (0:01:59)
```

**63 of the 89 pass. 26 skip.** The claim is refuted. Per file:

```
tests/e2e/test_uoa_contract.py       9 passed             in  0.35s
tests/e2e/test_ws_auth_gate.py       9 passed             in  2.96s
tests/e2e/test_uoa_e2e.py           12 passed,  1 skipped in 11.75s
tests/e2e/test_websocket_contracts.py 33 passed, 9 skipped in 39.10s
```

`test_uoa_contract.py` and `test_ws_auth_gate.py` skip nothing at all and finish in **3.3 seconds
combined**. By the taxonomy this change introduces they are small tests that happen to live in a
directory called `e2e`. They are now outside `python -m pytest tests -q`, which AGENTS.md names as
the project's verification gate, so a regression in the UOA contract, the WS auth gate or 33 of
the WS contracts no longer fails the gate.

The inconsistency was visible in the document before any command was run. Its own baseline is
`7305 passed, 27 skipped` (`tasks/testing-doctrine-2026-09-02.md:108`). A suite with 27 skips in
total cannot contain 89 self-skipping e2e tests. The same line pair also carries the undercount
that caused it: the survey measured "about 30 tests" (`:123`) and the tier is 89, so the ruling
generalised a property of the ~26 skippers to a tier three times that size.

Fix, and the mechanism is already built and already pinned: an explicit marker beats the
directory (`tests/conftest.py:33-35`, and `tests/test_suite_sizes.py:58-62` pins exactly this
case with the docstring "The directory default is a default, not a ceiling"). Put
`pytestmark = pytest.mark.small` on `test_uoa_contract.py` and `test_ws_auth_gate.py`, and
`pytest.mark.medium` on the passing halves of the other two, or move the four hermetic files out
of `tests/e2e/`. Either restores 63 tests to the gate for about 55 s of the 119 s, and the actual
guaranteed-skip cost being removed is then honestly ~26 tests.

---

## Verified clean

### `91b2d665` (freezegun conversion) - CLEAN, and the conversion is load-bearing

`grep` finds no surviving `mark.freeze_time`, `freezer` fixture or `pytest_freezegun` reference in
`tests`, `src`, `scripts` or `pyproject.toml`.

The risk worth testing was that `@freeze_time` as a *class* decorator silently does nothing to
async methods under `pytest-asyncio` auto mode, which would leave `test_economic_calendar.py`'s
two classes green today and failing on a future date. Probed in a scratch project
(`scratchpad/frz/`), all three converted shapes:

```
4 passed in 2.90s
```

Mutation applied - remove the class-level `@freeze_time`:

```
FAILED test_frz.py::TestClassLevelOnAsync::test_async_method_sees_the_frozen_clock
FAILED test_frz.py::TestClassLevelOnAsync::test_sync_method_sees_the_frozen_clock
2 failed, 2 passed in 1.97s
```

Reverted, 4 passed. The decorator is what makes them pass, so the conversion preserved the guard.

The warning claim checks out too: the full suite now reports **242 warnings**, against the
document's 14,930 baseline.

### `ac48fc24` (bars clock pin) - CLEAN

`monkeypatch.setattr("booksmart.feeds.bars.feed.time.time", lambda: float(SSBOE2))` matches what
the heal test below it already does, the four assertions are unchanged, and the file is green in
the full run.

### `--strict-markers` - CLEAN

Every marker the tree uses is registered: `asyncio` 675, `parametrize` 221, `skipif` 23,
`timeout` 3, `medium` 2. `timeout` comes from `pytest-timeout` 2.5.0, which is declared at
`pyproject.toml:49`. `tests/conftest.py` is the only conftest defining hooks. Nothing breaks.

### The hand-written-timeout guard - CLEAN, and the test is honest about its own weakness

`tests/conftest.py:47` reads `item.get_closest_marker("timeout")` BEFORE adding, so a class-level
`@pytest.mark.timeout(11)` is found through `listchain()` and the hook stands off.
`tests/test_suite_sizes.py:96-105` puts the arm on the CLASS and its docstring says why the
function-level arm would pass vacuously ("Measured: that mutant survived"). That is the
positive-control trap named in this project's memory, caught by the author rather than by me.

## Gates run

```
$env:PYTHONPATH="src"; python -m pytest tests -q
7281 passed, 1 skipped, 89 deselected, 242 warnings in 386.78s (0:06:26)

python -m ruff check --no-cache src scripts tests
All checks passed!
```

Note the working tree is not `ba7dbb60`: `src/booksmart/indicators/liquidity/dynamics.py`,
`tests/test_liquidity_indicator.py` and `tasks/cob-regime-badge-2026-09-01.md` carry another
session's uncommitted edits, which is why the count is 7281 rather than the 7257 in the commit
message. Both gates are green either way.

### F8 addendum - the refuted premise has since been copied into AGENTS.md

`93cea60e` (after the reviewed sha) puts the claim in the file every session loads, in the
Commands block:

```
# The default run is `-m "not large"` (pyproject addopts), which deselects the
# 89 tests under tests/e2e. Those need a WebSocket port compose does not
# publish, so in the default run they only ever reached a skip at about 4 s
# each: 717 s became 385 s when they came out.
```

Both sentences are wrong. 63 of the 89 pass with nothing running, and the 332 s saving is not
theirs: `tests/e2e` costs 119 s, while `ac48fc24` alone returned 122 s and the freezegun removal
took 14,930 warnings down to 242. This is the more expensive half of F8, because AGENTS.md is the
durable record and a wrong mechanism stated there outlives the session that wrote it. Fix the
premise and the sentence together.

### F9 [MINOR] `~/.claude/skills/pin-the-defect/SKILL.md:84-89` - "answers yes to every mutation" is false, and it is the load-bearing step of the argument

The skill argues a second axis is needed because mutation cannot discriminate:

> A change-detector test - one that mirrors the implementation - answers yes to every mutation,
> and also fails on every rename, extraction and inlining that changes nothing a user can see.
> Maximum sensitivity, zero value.

A change detector is not maximally sensitive. It is sensitive to changes in the structure it
mirrors, which is neither necessary nor sufficient for sensitivity to behaviour: it can be
brittle AND blind at once. Demonstrated in `scratchpad/cd/`, two tests over one subject, one
asserting the internal collection and one asserting the returned value:

```
2 passed

=== MUTANT: invert the threshold comparison (a real behaviour change) ===
FAILED test_detector.py::test_seam_style_asserts_the_returned_value
1 failed, 1 passed
```

`assert len(d._candidates) == 0` survives a mutation that inverts the filter the detector exists
to apply. Mutation DOES discriminate here, provided the mutant is aimed at the behaviour rather
than at the structure the test names.

Why this is more than pedantry: the exaggeration is what motivates the entire second instrument.
The circularity is real, but it enters at step 1 of the mutation check itself (`SKILL.md:69`,
"Break the behaviour **the test claims to guard**"), which lets the test choose its own mutant.
One clause recovers most of the discrimination for free and needs no prefactor to exist: *mutate
at the seam the user observes, not at the line the test names*. The prefactor is still worth
having. It is not the only thing between the doctrine and a change detector.

Fix: replace "answers yes to every mutation" with "answers yes to every mutation of the structure
it mirrors, while being free to miss behaviour it does not observe", and add the seam clause to
step 1 of the mutation check. The same sentence is now in `AGENTS.md` (93cea60e) and needs the
same edit.

### F10 [MINOR] `~/.claude/skills/pin-the-defect/SKILL.md:96-98, 170-174` - the prefactor rule forbids the doctrine's own next task, and reads a rename as a change detector

> Do the behaviour-preserving change on its own, first, touching no test. If it forces a test
> edit, you have found a change detector, and the edit is the evidence.

Two cases where a legitimate prefactor MUST touch a test, neither involving a change detector:

1. **A rename or a module move.** `git mv src/booksmart/feeds/bars/series.py ...` is
   behaviour-preserving and forces an import edit in every test naming it. 331 test files import
   from `booksmart.*`; 31 name `booksmart.indicators.liquidity` alone. Under the rule as written
   every one of those edits reads as evidence of a change detector, and none is.
2. **Restructuring test support.** `tasks/testing-doctrine-2026-09-02.md:62` files "fake
   consolidation into a `tests/fakes/` that does not exist yet" as a bin-3 follow-up. That work
   is behaviour-preserving and is 100% test files, so under "Restructuring goes FIRST and alone
   ... it touches no test file" it has no legal commit shape at all. `SKILL.md:174` closes the
   last door - "Refactor the tests only while they are red" - which makes the only sanctioned
   route to restructuring a test breaking the production code first.

The instrument is real. `ef76e15e` on this branch is a clean worked example ("93 tests across the
three gate suites pass with no test file touched"). But the exclusion has to be stated or the
rule will be quietly dropped the first time somebody renames something.

Fix: qualify the reading - *a test edit beyond an import, a symbol name or a constructor call is
the evidence* - and give test-support refactors their own legal commit shape rather than leaving
them illegal.

### F11 [MINOR] `~/.claude/skills/pin-the-defect/SKILL.md:176-181` - the second axis got no completion criterion

The Completion criterion was edited in this change and still reads:

> The work is done when, for each behaviour you claimed to pin: the test failed before the fix,
> passes after it, and a mutation of that specific behaviour was applied, killed by that specific
> test, and reverted.

Sensitivity gets a procedure, a completion criterion and a repo gate. Resilience gets a paragraph
and an instrument that only fires when a restructuring happens to be needed, so most tests are
never measured on it and nothing in the close asks. Two axes enforced that unevenly decay back to
one, which is precisely the failure this change was written to correct.

Fix, cheap: one line in the criterion - *state whether this change had a prefactor and whether it
touched a test.* An explicit "no prefactor, resilience not measured" is a true statement that
keeps the axis visible.

### F12 [MINOR] `tasks/testing-doctrine-2026-09-02.md:116 and :127` - a measurement of one thing restated as a measurement of another, and the ruling is scaled off the restatement

Line 116, the table row, measures "Lines reaching into `_private` state from a test | 3,210".
Line 127 restates it as "**3,210 lines assert on private state**, which is the change-detector
surface", and row 4 repeats "3,210 lines assert on `_private` state, for example
`assert len(detector._candidates) == 0`".

Reaching in and asserting are different, and the whole ruling turns on the difference: the rule
that shipped is "private state may ARRANGE, never ASSERT". Measured at the survey commit
`e9b5685b`:

```
lines reaching into ._private:    4058
assert-lines touching ._private:   984
```

and the gate's own AST count over the current tree, after its exemptions, is **1,016** attribute
nodes across 136 files. So the change-detector surface is about 1,000 lines, not 3,210 -
overstated by about 3.3x.

The direction of the ruling is unaffected (forward-only either way), which is why this is MINOR.
What it changes is the size of the debt the project believes it carries, and that figure will be
quoted back later.

### F13 [MINOR] `tasks/testing-doctrine-2026-09-02.md:7 and :120` - the freeze_time site count is 9 in the plan and 7 in the work

`91b2d665`'s own message says "Seven `@pytest.mark.freeze_time` sites". Measured at the parent:

```
git grep -c "pytest.mark.freeze_time" 91b2d665^ -- tests
91b2d665^:tests/test_confirmed_contract.py:1
91b2d665^:tests/test_economic_calendar.py:2
91b2d665^:tests/test_historical_levels.py:2
91b2d665^:tests/test_news_store_readers.py:2
total: 7
```

Seven. The plan's DONE line and the survey table both still say 9. Trivial on its own; it is here
because the survey table is the document's evidence base and one of its cells is refuted by the
work it justified, uncorrected.

### F14 [MINOR] `scripts/test_hygiene.py:152` (ba7dbb60) - `--range` with a single rev silently under-reports instead of erroring

`rev = rev_range.rsplit("..", 1)[-1] or "HEAD"`. Given `--range HEAD~1`, `rev` becomes `HEAD~1`,
but `git diff HEAD~1` compares HEAD~1 to the WORKING TREE. Line numbers then come from the
working tree while the blob comes from HEAD~1, so findings are looked up on the wrong lines.

Measured, CASE 6 and CASE 7 of `scratchpad/diffprobe.sh`, same repo state, same sleep:

```
== CASE 6: --range on a two-commit range ==
test_hygiene: tests/test_a.py:14: a test sleeps for 8s
  exit=1

== CASE 7: --range with a single rev (no ..) ==
  exit=0
```

Exit 0 on a tree that has the defect. Not on the hook path, so MINOR - but `--range` is the
calibration instrument, and a calibration run that quietly returns clean is the false-clean shape
AGENTS.md keeps warning about.

Fix: refuse an argument without `..`.

### F15 [MINOR] `pyproject.toml:73-77` (3edffc13) and AGENTS.md - the `small` marker asserts a property nothing checks, and the wording reads as descriptive

The registered marker text is "small: no socket, no subprocess, no sleep, no disk beyond the
source tree", and AGENTS.md now states it the same way. Nothing verifies any of the four.
`pytest-socket` was explicitly deferred (`tasks/testing-doctrine-2026-09-02.md:218-221`), the
hygiene gate is forward-only, and a 30 s timeout does not see a 0.1 s sleep. Measured on the
current tree:

```
nonzero asyncio.sleep() calls in tests classified SMALL (outside integration/ and e2e/): 72
tests/test_monitoring.py:979:  time.sleep(0.1)  # block the event loop synchronously
```

and the slowest small test in the suite is
`tests/test_monitoring.py::TestMonitoringService::test_options_cold_reopen_never_alerts` at
**7.93 s**, which is not a test that touches only memory.

Nothing here is broken; the gap is honest forward-only scoping. The finding is about the wording:
a future session reading AGENTS.md will take "small is ... no sleep" as a statement about this
suite rather than about new tests, and will reason from it. One clause - "for tests written from
2026-09-02; the existing suite is not swept" - closes it.

Nit, same area: `scripts/hooks/pre-commit:2-3` still says "Two gates, in that order" and there
are now four. The lower comment was updated and the header was not.

---

## Verified clean, second batch

### Axis 1, the size hook - CLEAN, comprehensively

Audited over the whole collected suite with a `trylast` plugin (`scratchpad/sizeaudit.py`, loaded
with `-p sizeaudit`), reading each item AFTER the conftest hook ran:

```
default run:
SIZEAUDIT sizes: {'small': 6988, 'medium': 316}
SIZEAUDIT timeouts: {30: 6954, 60: 33, 300: 316, 11: 1}
SIZEAUDIT items with NO timeout: 0 []
SIZEAUDIT items with >1 size: 0 []

-m large:
SIZEAUDIT sizes: {'large': 89}
SIZEAUDIT timeouts: {900: 89}
SIZEAUDIT items with NO timeout: 0 []
SIZEAUDIT items with >1 size: 0 []
```

**No item anywhere lacks a timeout, and no item carries two sizes.** Parametrized items, class
methods and every other collected shape are covered, because the hook iterates `items` rather
than functions. The 33 at 60 s and the 1 at 11 s are hand-written markers surviving the hook
correctly: `tests/heatmap/test_store_wiring.py:45` (`pytestmark`, module level) and
`tests/test_suite_sizes.py:96` (class level). Both prove the guard at `tests/conftest.py:47`
reads through `listchain()` before adding.

### The `ValueError` branch - reachable, and it degrades to small silently

Probed by collecting a file outside the tree in the same session as `tests/`:

```
python -m pytest tests/test_suite_sizes.py <scratchpad>/test_outside_tree.py -q -s
OUTSIDE-PROBE size=['small'] timeout=30
16 passed in 9.08s
```

The branch works and yields 30 s. It is pinned by no test (`size_of((), frozenset())` appears
nowhere in `tests/test_suite_sizes.py`) and it fails toward the STRICTEST budget, so a
path-resolution failure on a genuinely medium test would surface as a spurious 30 s timeout with
nothing naming the cause. Low impact; worth one arm.

### The 30 s small budget - VERIFIED adequate

The document asserts "our slowest genuinely-small test is far under it" without a number.
Measured, `--durations=25` over the full suite:

```
13.21s call  tests/integration/test_monitoring_feed_age_warning.py::...   (medium, 300s budget)
 7.93s call  tests/test_monitoring.py::TestMonitoringService::test_options_cold_reopen_never_alerts
 5.06s call  tests/heatmap/test_store_wiring.py::test_shutdown_completes_promptly...
7290 passed, 1 skipped, 89 deselected in 435.84s
```

Slowest small test 7.93 s against 30 s, a 3.8x margin. Note the run-to-run spread on this host is
real - 386.78 s then 435.84 s on the same tree, 13% - so the margin is adequate rather than
generous, and it is the right call.

### The calibration claim - VERIFIED

`ba7dbb60`: "Calibrated over the 30 commits to `2234ba3a`: one trips, and both of its findings
are true positives in another session's file." Re-run:

```
python scripts/test_hygiene.py --range 2234ba3a~30..2234ba3a
test_hygiene: tests/test_liquidity_indicator.py:1340: an assert reads private state `._regime_confidence`
test_hygiene: tests/test_liquidity_indicator.py:1350: an assert reads private state `._regime_confidence`

per-commit walk of the same 30:
--- f2b36542 test(cob): regime confidence is latched at the transition
    (the same two findings; nothing at all in the other 29)
```

Exactly one commit, two findings, both genuine, both in another session's file. The claim holds.
Note what it also shows: F2's false-positive class needs a file-moving or reindenting commit and
none occurred in those 30, so the calibration is real but does not cover that class.

### `respx` - VERIFIED absent

`grep -rn respx src scripts tests` returns 0 occurrences. Leaving it undeclared is consistent
with the measurement.

### The pre-commit wiring - CLEAN

`scripts/hooks/pre-commit:80` sits after the Python-only early exit at `:56`, which is correct
here because the gate's scope is `tests/**/*.py`. It fails closed if the script is missing
(`python` exits nonzero, `|| exit 1`), so no silent pass. `from check_encoding import
added_lines_by_file` resolves because `python scripts/test_hygiene.py` puts `scripts/` first on
`sys.path`; confirmed by running the gate from the repo root.

### `scripts/test_hygiene.py` is unchanged since the reviewed sha

`git diff ba7dbb60..HEAD -- scripts/test_hygiene.py` is empty, so every finding above still
applies at `ef76e15e`. `check_encoding.py` took a behaviour-preserving extraction (`diff_rows`)
that does not alter `added_lines_by_file`.

---

## Refuted - things I went after and could not make stick

| # | Suspicion | Why it does not hold |
|---|---|---|
| R1 | `--strict-markers` breaks a third-party marker already in the suite | Every marker used is registered: `asyncio` 675, `parametrize` 221, `skipif` 23, `timeout` 3, `medium` 2 |
| R2 | `-m large` on the command line does not override the ini `-m "not large"` | It does. Ran both collections: `no tests collected (89 deselected)` vs `89 tests collected` |
| R3 | `pytest.mark.timeout` is unregistered under `--strict-markers` on a fresh install | `pytest-timeout>=2.3` is at `pyproject.toml:49` and registers the marker; 2.5.0 installed |
| R4 | Some path leaves a test with no timeout, or with two sizes | 0 and 0 over all 7,393 collected items, both tiers |
| R5 | The hook clobbers a hand-written class-level timeout | It stands off: `get_closest_marker` reads `listchain()` before the add. The test is deliberately written at class level and its docstring says why the function-level arm is vacuous |
| R6 | `@freeze_time` is silently inert on async methods under `pytest-asyncio` auto mode | Probed all three converted shapes: 4 passed; removing the class decorator killed 2; reverted, 4 passed |
| R7 | Partial staging gives the gate the wrong line numbers | Correct in both directions. CASE 4 passes on an unstaged sleep; CASE 5 reports the STAGED lineno 14 while the worktree has it at 54 |
| R8 | Code cites `D497` with no row in the allocator | The row landed at `b90ab6f8`, after the reviewed sha. Closed |
| R9 | The "1 commit trips, both true positives" calibration is unverified | Re-ran it; exactly right |
| R10 | "our slowest genuinely-small test is far under 30 s" is unmeasured | Measured: 7.93 s. The claim is true |
| R11 | One pragma can exempt a whole function body | It cannot. Bounded to the innermost statement plus the line above. A pragma on a `def` line reaches only the first statement of the body; on a decorator line, nothing; inside a docstring, nothing |
| R12 | An unparseable staged test file is silently skipped | It is refused: `tests/test_broken.py:1: does not parse, so it cannot be scored` |
| R13 | The hook cannot import `check_encoding` | It can; `python scripts/test_hygiene.py` puts `scripts/` on `sys.path[0]` |
| R14 | The gate misses a DELETED test file, or scores files outside `tests/` | Neither. CASE 8 and CASE 9 both exit 0, correctly |

**Cull: 29 raw suspicions -> 15 verified -> 14 refuted.**

---

## Open questions

1. **Is the `sleep` false-negative surface worth closing at all?** F3 shows `SETTLE = 0.5;
   time.sleep(SETTLE)` passes. Constant-folding is cheap, but every rule I can write here is
   still defeated by a helper function, so the honest answer may be that the sleep rule is a
   speed bump rather than a gate, and should say so. That is a design call, not a defect.
2. **Should `tests/e2e` keep its name?** Once F8's hermetic files are re-marked, four of the
   seven files there are not end-to-end tests. Moving them out is cleaner than marking them, and
   it is the operator's call because it changes the tree's shape.
3. **`tests/test_liquidity_indicator.py:1340,1350`** are the two live true positives the
   forward-only scope leaves alone, and they belong to the other session on this tree. Not mine
   to judge, and the plan already carries them as bin 3.

---

## Verdict

**NEEDS-FIXES**, on F8 alone. Everything else is a MAJOR or a MINOR that can follow.

F8 is a blocker because the default suite silently stopped running 63 tests that pass with
nothing running, including the whole of `tests/test_ws_auth_gate.py` (9 passed in 2.96 s), which
guards an authentication path. The premise that justified the deselection - "they only ever
reached a skip" - is refuted by running them, and it was already inconsistent with the plan's own
baseline line (`7305 passed, 27 skipped`; 27 total skips cannot contain 89 self-skipping tests).
The fix is small and the mechanism is already built and already pinned: `pytestmark =
pytest.mark.small` on the hermetic files, which `tests/test_suite_sizes.py:58-62` exists to allow
("The directory default is a default, not a ceiling").

F1, F2, F3 and F4 are MAJOR and are all one shape: the hygiene gate is weaker than its tests
claim in the directions that matter (renames invisible, moved lines refused, one-line hoist
defeats the rule, private METHOD CALLS refused against the gate's own stated scope). None of them
blocks the commit; all of them will be discovered by whoever hits them first, and F2 and F4 are
the false-positive direction the dispatch said it cared about most - a gate that refuses a
correct behaviour-preserving refactor is the one that teaches `--no-verify`.

F9 to F11 are the doctrine text, which is **text a human reads** and therefore the operator's
call rather than mine. I have argued them as strongly as I can; the decision is not a coding one.

**Escalation.** This change spans a whole plan rather than a phase: six commits of code, plus
`AGENTS.md`, `~/.claude/CLAUDE.md`, `docs/work-inventory.md` (D497), `tasks/operator-rulings.md`
and `tasks/lessons.md`, and it changes the standard every future test is judged against. Per my
own operating rules a whole-plan close belongs at `opus-reviewer` on `max`. I would send it there
after F8 is fixed, with the doctrine-text findings (F9-F11) as the specific thing for that gate
to arbitrate, since they are the part I am least able to settle mechanically.

**What the mechanical gates say, so the verdict is not read as a red suite:**

```
$env:PYTHONPATH="src"; python -m pytest tests -q
7281 passed, 1 skipped, 89 deselected, 242 warnings in 386.78s (0:06:26)

python -m ruff check --no-cache src scripts tests
All checks passed!
```

Both green. The suite count is 7281 rather than the commit message's 7257 because another
session has uncommitted work in `src/booksmart/indicators/liquidity/dynamics.py` and
`tests/test_liquidity_indicator.py` on this shared tree; that is also why a second run returned
7290. Neither difference touches anything reviewed here, and
`git diff ba7dbb60..HEAD -- scripts/test_hygiene.py` is empty.

**Credit where the work is good, because a review that only lists faults misrepresents it.** The
red-before-green discipline is real and visible in the history (`7cff233e` and `2234ba3a` are
test-only commits that fail, `3edffc13` and `ba7dbb60` make them pass). The positive-control trap
at `tests/test_suite_sizes.py:96` was found by mutation and documented in the test's own
docstring rather than quietly worked around, which is exactly what `pin-the-defect` asks for and
is rarer than it should be. The size hook itself is correct over all 7,393 collected items with
no gap I could find. `ef76e15e` is a textbook prefactor. And the gate's forward-only scoping,
staged-blob line numbering and fail-closed parse handling are all right on the first try.
