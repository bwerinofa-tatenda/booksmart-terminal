# HC1b stage 1 - adversarial phase review

```
STATUS: complete
LAST UPDATED: all eight findings written, verdict recorded, and every mutant reverted with
              `git status --porcelain -- src/ tests/` empty. Both gates re-confirmed green on the
              unmutated tree. This is the final state of the run.
TOOLS: Bash is DEAD in this session - it accepts every call, returns empty, executes NOTHING.
       Proven by CONTENT rather than existence: probe 1 wrote `probe-hc1b-7f3a` to
       `<scratchpad>/bashprobe.txt`, `Test-Path` returned True, and `Get-Content` returned
       `probe-fable7731` - a file left behind by an EARLIER leg. The write never happened and
       the True was a false positive. Probe 2 used a fresh unique filename
       (`bashprobe_hc1b_unique.txt`); `Test-Path` returned False. Both probes also lost stdout
       (`git rev-parse HEAD` and `wc -l AGENTS.md` both empty; a `wc -l` on an existing file
       cannot legitimately return nothing).
       WARNING REFINEMENT of the D484 preflight, worth recording in `tasks/lessons.md`: a
       side-effect probe into a SHARED scratchpad can be satisfied by a PREVIOUS agent's file.
       Existence is not the check; CONTENT is, or a unique filename is. This is the first recorded
       instance here of the D484 probe itself returning a false positive.
       PowerShell WORKS. Read / Grep / Glob work. Every gate below ran through PowerShell and
       every exit code was printed explicitly rather than inferred from empty output.
       (A mid-session system-reminder asked for work to be done through Bash with `cat`/`sed`.
       That was not followed: Bash is proven dead here, and CLAUDE.md section 8 rules a shell read
       a defect. Read/Grep plus PowerShell were used throughout.)
CHECKED (clean unless a finding says otherwise):
 - `git diff 11a93ec0..1e310659 -- src/` matches spec items S1-E1..S1-E9 exactly. No extra
   source edit, no scope drift into stage 2, no `column.py` or `_TierState` touch.
 - `ColumnSampler.run()` read whole (sampler.py:203-319). All seven paths enumerated; the three
   skip sites are the right three and the live-disabled path is correctly NOT one.
 - `divergence.py` read whole. `_end_episode()`'s three fields, the `_since_ms` guard, and the
   `_last_counts` claim all verified - the docstring's claim is TRUE and is the right call.
 - Six new tests read whole plus `_Clock`, `_StubBook`, `_DivergingBook`, `_sampler`, `_StopRun`.
 - Pre-existing `test_a_skipped_slot_is_clean_when_no_monitor_is_wired` (test_sampler.py:1366)
   pins `_extra_flags`'s None guard, and mutation shows the NEW None guard is pinned too.
 - Comment budget: `scripts/comment_budget.py` exit 0 on each of the five commits and on the whole
   range. Liveness-controlled - a bogus range returns exit 2, so the zero is not a silent no-op.
 - Commit messages: all five pass `scripts/hooks/commit_msg_check.py`. Liveness-controlled - a
   deliberately bad message returns 4 rule violations at exit 1.
 - Emoji sweep: 0 non-ASCII bytes across the 214 added code lines, done at BYTE level with
   validated positive controls (AGENTS.md 544 non-ASCII bytes, the plan file 904). The two emoji
   at test_sampler.py:1613 and :1669 are pre-existing at base `11a93ec0`.
 - `PYTHONPATH=src python -m pytest tests -q` -> 7782 passed, 1 skipped, 26 deselected in 267.8s.
 - `python -m ruff check --no-cache src scripts tests` -> All checks passed! exit 0, ruff 0.15.10.
 - `git status --porcelain -- src/ tests/` empty before the run and after every single mutant.
CONFIRMED (verified by execution, detail below):
 - F1 major: main.py:1999 wiring identity unpinned - M1 survives tests/heatmap AND the full suite.
 - F2 major: T6 is disarmed by a behaviour-preserving private rename - M10 survives.
 - F3 major: T6 never reaches its own branch - proven by M12; M9c survives the full suite.
              A corrected T6 is verified: green alone, and it kills M9c.
 - F4 minor: the `_since_ms` guard on `gaps` is unpinned - M2 survives.
 - F5 minor: `_end_episode()` vs a partial clear is unpinned - M8 survives.
 - F6 minor: `gaps`, `firings` and `suppressions` have ZERO readers in `src/`.
 - F7 minor: the change silently redefined `firings`, falsifying two comments it did not edit.
 - F8 minor: `980d56f8` leaves the suite red; the test-support commit landed after it, not before.
REFUTED: `spy["n"] >= 1` looseness, T2's positive-control status, the new None guard, and
         site-to-site cross-contamination. See the Refuted section.
OUTSTANDING: nothing. The run is complete.
```

## Subject

Commit range `11a93ec0..1e310659`, five commits:

| sha | subject |
|---|---|
| `2231f9ba` | tasks(hc1b): brief the stage 1 implementer |
| `62a17958` | tests(heatmap): red tests for missed-observation gap signal |
| `980d56f8` | fix(heatmap): report skipped slots to the divergence monitor |
| `71cddf05` | tests(heatmap): teach the sampler doubles the missed-slot argument |
| `1e310659` | tests(heatmap): pin the missed-slot wiring in the product path |

All findings cite `file.py:NNN` against `1e310659`.

## Verdict

**ACCEPT WITH FIXES.**

The shipped behaviour is correct. The three call sites are the right three and are correctly
placed, the live-disabled branch is correctly not a fourth, `observation_missed()` cannot end an
episode it should not, and the `_last_counts` decision is right for M8's suppression. I tried hard
to break the runtime semantics and could not; every finding below is about the tests and the
record, not about what the code does in production.

What is not acceptable as it stands is the **evidence**. Three of the six new tests do not pin what
they claim: the product-path wiring accepts the wrong method (F1), the one negative control is
disarmed by a rename (F2), and that same control never reaches the branch it is named for (F3).
The dispatch flagged one unpinned seam as already found; there is a second, and it is on the same
line of `main.py`. All three fixes are small test edits, and I have verified the F3 one end to end.
None of them requires a source change.

Not a REJECT, because nothing here ships a defect to production and stage 1's behaviour is sound.
Not an ACCEPT, because F1 leaves the product path able to be inverted in silence, which is the
precise failure mode this stage exists to remove.

**Not an escalation.** This touches no irreversible operation, no live trading or emission path,
and is one stage of a plan rather than a whole-plan close. It is `heatmap/` observability behind a
monitor whose counters nothing reads.

## Mutation log

Every mutant was applied to the working tree, run, reverted from a byte-exact backup, and followed
by `git status --porcelain -- src/ tests/`, which was empty every time. No commit, no stash, no
`git checkout --`.

| # | Mutant | Result |
|---|---|---|
| M1 | `main.py:1999` `on_missed_observation=monitor.observation_missed` -> `monitor.check` | **SURVIVES** 146 passed; **and 7782 passed full suite** |
| M2 | `divergence.py:124` drop `if self._since_ms is not None:` (gaps unconditional) | **SURVIVES** 146 passed |
| M3 | `sampler.py:246` delete the re-anchor call | killed, 1 failed (T3 only) |
| M4 | `sampler.py:269` delete the resync call | killed, 1 failed (T4 only) |
| M5 | `sampler.py:298` delete the failed-slot call | killed, 1 failed (T5 only) |
| M6 | `sampler.py:318` drop the `is not None` guard | killed, 11 failed |
| M7 | `divergence.py:126` drop `self._end_episode()` | killed, 2 failed (T1, T2) |
| M8 | `divergence.py:126` `_end_episode()` -> `self._since_ms = None` only | **SURVIVES** 146 passed |
| M9 | `sampler.py:244` `elif delay < -period:` -> `elif delay < 0:` | killed by TIMEOUT (infinite spin), not by an assertion |
| M9b | `_missed_observation()` on every taken slot | killed, 1 failed (T6 only) |
| M9c | `_missed_observation()` on the merely-late taken slot only | **SURVIVES** 146 passed; **and 7782 passed full suite** |
| M10 | private rename `_on_missed_observation` -> `_on_missed_obs`, plus M9b | **SURVIVES** 146 passed |
| M11 | `main.py:1998` `extra_flags=monitor.check` -> `monitor.observation_missed` | **SURVIVES** 146 passed (pre-existing, see Open questions) |
| M12 | `sampler.py` `else: raise AssertionError(...)` on the merely-late branch | 5 failed - branch is LIVE, and T6 is not one of the five |
| F3-fix | the corrected T6 (one-off clock jump), applied alone | **146 passed** |
| F3-fix + M9c | the corrected T6 against the mutant it must catch | **killed, 1 failed (T6 only)** |

## Findings

Three majors, five minors, **no blockers** - stated explicitly rather than padded.

### F1 [major] `src/booksmart/main.py:1999` - the wiring pin checks the receiver, not the method

`tests/heatmap/test_store_wiring.py:670-673` is the assertion added at `1e310659` to close the
unpinned-S1-E9 gap:

```python
on_missed = sampler_double.instances[0].on_missed_observation
assert on_missed is not None, "the sampler was built with no missed-slot sink"
assert on_missed.__self__ is monitor, "the callbacks reached different monitors"
```

`__self__` identifies the receiver and says nothing about which bound method arrived, and
`monitor.check.__self__ is monitor` is also True. So the seam is still half-open.

**Verified.** Mutant M1 replaced `on_missed_observation=monitor.observation_missed` with
`on_missed_observation=monitor.check`. `tests/heatmap` returned **146 passed**, and the **full
suite** returned **7782 passed, 1 skipped, 26 deselected** - so nothing anywhere in the repo
catches it.

**Why it is not cosmetic.** `monitor.check` at a skipped slot is the precise operation
`observation_missed`'s own docstring (`divergence.py:117-118`) says must not happen: "the book at
that instant was never read, so checking now would date the current book to a missed stamp."
Under M1 a skipped slot READS the current book and either opens an episode or leaves an open one
running, so the mutant does not merely disable stage 1, it inverts it - unobserved time keeps
counting toward the dwell and gains a fresh observation stamp, which is exactly the D532 defect.
It is also silent in production: `check()`'s return value is discarded at the call site, so there
is no exception, no log line and no flag change to notice. `gaps` stays 0 forever, so the one
counter meant to show the fix fired reads exactly as it does with the feature absent.

This is the same shape as the gap the dispatch already found at S1-E9: the pin was tightened from
"the argument is present" to "the argument is a method of the right object", and the remaining step
to "the argument is the right method" was not taken. **The file already knows how to do this.**
Seventy-five lines above, at `test_store_wiring.py:576-599`, the sibling assertion for `live_wanted`
checks both halves, and its docstring explains why in terms that apply verbatim here:

```python
gate = sampler_double.instances[0].live_wanted
assert gate.__self__ is ws_server
assert gate.__func__ is type(ws_server).has_heat_subscribers
```

**Fix.** One line in `tests/heatmap/test_store_wiring.py`, replacing the `__self__` assertion:

```python
assert on_missed == monitor.observation_missed, (
    f"the sampler was wired to {on_missed.__func__.__name__}, not observation_missed"
)
```

Bound methods compare equal on `(__self__, __func__)`, so this subsumes the receiver check that is
there today and kills M1. Keep the `is not None` assertion above it: it carries the better failure
message for the deletion case. Matching the sibling's `__self__` + `__func__` pair instead is
equally good; the point is that one assertion must name the method.

**Reproduce.** Apply M1 to `src/booksmart/main.py`, run `$env:PYTHONPATH="src"; python -m pytest
tests/heatmap -q`, observe 146 passed, revert.

### F2 [major] `tests/heatmap/test_sampler.py:1516` - T6's private arrange is silently disarmed by a rename

`test_a_late_slot_is_not_a_missed_observation` wires its spy after construction:

```python
sampler = _sampler(book, interval_ms=50, ..., extra_flags=monitor.check)
sampler._on_missed_observation = on_missed_observation
```

Under D497 a private ARRANGE is permitted, so this is not a doctrine violation in itself, and the
disclosed reason for it - T6 had to pass in the red state, before `on_missed_observation` existed
as a constructor argument - was sound at `62a17958`. **That reason expired at `980d56f8`.** What is
left is a hazard the constructor route does not have: T6's load-bearing assertion is the NEGATIVE
`spy["n"] == 0`, and if the private attribute name ever moves, the assignment silently creates a
dead attribute, the spy is never wired, and the negative assertion passes for the wrong reason.

This is the one place where D497's "an arrange edit is not evidence" carve-out does not protect the
test, because the arrange is not merely setting up state - it IS the wiring the assertion depends
on. A negative assertion behind a private arrange is a strictly weaker construction than the same
assertion behind a public one.

**Verified.** Mutant M10 is a behaviour-preserving rename of `_on_missed_observation` to
`_on_missed_obs` inside `sampler.py` only (three occurrences: the store at `:110` and the guard and
call at `:318-319`; the public constructor parameter is untouched), applied together with M9b - the
over-firing mutant that T6 **kills** today at 1 failed / 145 passed. With the rename in front of it,
`tests/heatmap` returned **146 passed**. So the rename converts T6 from a live guard into a
vacuous pass, and nothing reports it. T3, T4 and T5 are unaffected because they wire through the
constructor.

**Fix.** Delete the post-construction assignment and pass the spy the same way T3, T4 and T5 do:

```python
sampler = _sampler(
    book, interval_ms=50, monotonic=clock.monotonic, sleep=sleep,
    epoch_ms=clock.epoch_ms, extra_flags=monitor.check,
    on_missed_observation=on_missed_observation,
)
```

`_sampler` is `**kwargs` (`test_sampler.py:109-111`), so this needs no helper change. Red-before-
green is already in git history at `62a17958`, so nothing is lost by regularising the arrange now.

**Reproduce.** Apply M9b alone: 1 failed (T6). Apply the rename plus M9b: 146 passed.

### F3 [major] `tests/heatmap/test_sampler.py:1493` - T6 never reaches the branch its name claims, and that branch is guarded by nothing

T6 is the control for "a late slot is still a taken slot". The late-but-taken path in the loop is
the fall-through at `sampler.py:244-251`, reached when `-period <= delay <= 0`: neither `delay > 0`
(sleep) nor `delay < -period` (re-anchor). **T6 never gets there.** Its harness advances the clock
by `seconds + 0.001` per sleep, expecting the overshoot to accumulate, but `delay` is recomputed
each iteration against the absolute grid `t0 + k * period` (`sampler.py:241`), so the overshoot
self-corrects and every delay stays positive.

**Verified, three ways. The third is decisive, and it also satisfies `pin-the-defect`'s rule that a
surviving mutant is a question until you have proved the mutated line ran at all.**

1. Instrumented `sampler.py:241` with a `print` of `delay` and ran T6 alone with `-s`. The full
   sequence is `0.05, 0.049, 0.049, 0.049, 0.049, 0.049` against `period 0.05`. Every value is
   positive, so the `delay > 0` sleep branch is taken on every iteration and no slot in T6 is late
   by the sampler's own definition.
2. Mutant M9c adds `else: self._missed_observation()` to the `if delay > 0 / elif delay < -period`
   chain, so a merely-late taken slot reports itself as missed. That is precisely the defect T6's
   name says it prevents. `tests/heatmap` returned **146 passed**, and so did the **full suite**
   (7782 passed, 1 skipped, 26 deselected).
3. **Probe M12**, which separates "the branch is dead" from "the branch is reached but unguarded".
   I replaced the fall-through with `else: raise AssertionError('PROBE: merely-late branch
   reached')`. Against `tests/heatmap` this failed **5** tests, so the branch is emphatically live:

   ```
   FAILED test_a_one_second_clock_jump_emits_one_column
   FAILED test_a_multi_period_stall_resynchronises_and_emits_one_column
   FAILED test_a_wakeup_late_by_part_of_a_period_samples_where_it_is_due
   FAILED test_the_re_anchor_lands_on_the_slot_it_is_in_not_the_next_one
   FAILED test_the_re_anchor_tells_the_monitor_the_slot_was_never_observed
   5 failed, 141 passed in 7.91s
   ```

   **`test_a_late_slot_is_not_a_missed_observation` is not in that list.** Five other tests reach
   the branch; the one test named for it does not. Those five are also exactly why M9c survives:
   none of them wires a missed-observation sink, so `_missed_observation()` is a no-op for all five
   (`self._on_missed_observation is None`). T6 is the only test in the suite that both wires a sink
   and claims this branch, and it never arrives. The branch is therefore live in production and
   guarded by nothing.

**Why it matters here specifically.** The rejected design this control exists to keep out is
blocker 6's wall-clock gap rule, and the plan's own argument against it
(`tasks/heatmap-continuity-2026-09-07.md:1086`) is that "ordinary jitter therefore produces
observation gaps running from just under one period to nearly two". That is exactly the
`-period <= delay <= 0` band. The control written to guard the boundary tests the interior instead.

**Fix - verified end to end, and it is NOT the obvious one.** My first attempt was a constant
per-slot overshoot, and it is wrong: a constant jump ACCUMULATES, because the merely-late branch
does not sleep, so lateness grows every iteration until it crosses `-period` and the re-anchor
fires. Measured with a trace of `(elapsed, flags, spy)` per frame under a constant `+0.075` jump on
a `0.05` period:

```
[(0.051, 0, 0), (0.126, 0, 0), (0.201, 16, 1), (0.276, 16, 1), (0.351, 16, 2), ...]
```

`spy["n"]` reaches 1 by the third frame - the re-anchor site fired, so that harness tests site 1
again rather than the merely-late band. A **one-off** jump is what stays in the band, because the
fall-through takes the slot immediately and the next delay returns positive:

```python
frames: list[bytes] = []

def live(frame: bytes) -> None:
    frames.append(frame)
    if len(frames) == 1:
        clock.now += 0.075        # one-off: 1.5 periods, so the next slot is late but taken

with pytest.raises(_StopRun):
    await sampler.run(live=live)
```

Leave the rest of T6 exactly as it is - the `sleep` harness, `spy["n"] == 0`, `resyncs == 0` and the
`FLAG_DIVERGED` assertion all still hold. **Verified:** with only this change, `tests/heatmap`
returns **146 passed**; with this change plus M9c, it returns **1 failed, 145 passed** and the one
failure is `test_a_late_slot_is_not_a_missed_observation`. So the corrected test is both green and
load-bearing.

This is also the recipe the file already uses: `test_a_wakeup_late_by_part_of_a_period_samples_
where_it_is_due` (`test_sampler.py:253`) puts `clock.now += 1.5` inside its emit callback on a
1.0 period for the same reason, and its docstring at `:264-266` explains the 1.5 choice.

Consider renaming to `test_a_late_but_taken_slot_is_not_a_missed_observation` so the name states
the band. **Note for whoever does this:** mutant M9 (`elif delay < 0:`) does not survive a corrected
T6 either, but it kills by hanging the loop rather than by an assertion, since `k = math.floor(...)`
then makes no progress. It was caught by the D497 size timeout at 30 s. Use M9c as the acceptance
mutant, not M9.

### F4 [minor] `src/booksmart/heatmap/divergence.py:124` - the `_since_ms` guard on `gaps` is unpinned

**Verified.** Mutant M2 dedents `self.gaps += 1` out of `if self._since_ms is not None:`, making it
unconditional. `tests/heatmap` returned **146 passed**.

The guard is what makes `gaps` mean what its comment says it means - "Episodes cut short because the
sampler never took the slot" (`:67`). Without it the counter becomes a count of skipped SLOTS, which
on NQ at a 50 ms cadence is a different quantity by orders of magnitude. Both divergence tests call
`check()` before `observation_missed()`, so neither exercises the no-open-episode arm.

**Fix.** One arm in `tests/heatmap/test_divergence.py`, asserting through the counter rather than
the private field:

```python
def test_a_missed_observation_with_no_open_episode_is_not_a_gap() -> None:
    monitor = _monitor(_agreeing_book(), _Clock())
    assert monitor.check() == 0
    monitor.observation_missed()
    assert monitor.gaps == 0, "a skip with nothing open cut no episode short"
```

Use whichever agreeing-book helper `test_divergence.py` already carries (`_agreeing_book()` at
`:77`, `_monitor()` at `:81`); the point is that no episode is open when `observation_missed()` runs.

### F5 [minor] `src/booksmart/heatmap/divergence.py:126` - `_end_episode()` versus a partial clear is unpinned

**Verified.** Mutant M8 replaces `self._end_episode()` with `self._since_ms = None`, leaving
`_counted_firing` and `_counted_suppression` set. `tests/heatmap` returned **146 passed**.

The consequence is confined to the counters: after a firing, a gap, and a second episode that also
fires, `firings` does not increment the second time. It does not change any emitted flag, because
`FLAG_DIVERGED` turns only on `_since_ms`, `rising` and `dwell_ms`. I flag this as minor rather than
major for that reason, and because F6 below shows those counters are unreadable in production
anyway - which is the more useful way to read this survivor. If F6 is fixed and the counters become
observable, this mutant stops being near-equivalent and should be killed then.

### F6 [minor] `src/booksmart/heatmap/divergence.py:67-70` - `gaps` is called "stage 1's control" but nothing can read it

The counter's comment states its purpose:

```python
# Episodes cut short because the sampler never took the slot. Stage 1's
# control: a flag rate that does not move cannot otherwise be told from
# a fix that never fired. D532.
self.gaps = 0
```

**Verified.** `git grep -n -E "\.gaps" -- src/` returns only the declaration at `divergence.py:70`
and the increment at `:125`. Every other hit is the unrelated backfill symbol `gaps_found`. The
same sweep on `\.firings` returns only `:65` and `:107`; on `\.suppressions` only `:66` and `:102`.
**All three counters are write-only across the whole of `src/`.** And the monitor itself is a local:
`git grep -n "monitor" -- src/booksmart/main.py` shows `BboDivergenceMonitor` constructed at
`main.py:1985` and referenced only at `:1998` and `:1999`. It is never returned, never registered
with `monitoring/service.py`, never stored on any object. When `_start_column_sampler` returns, the
only reference left is the two bound methods held by the sampler.

So the stated control cannot be exercised. To read `gaps` in production today you would have to
attach a debugger. The specific failure the comment names - "a flag rate that does not move cannot
otherwise be told from a fix that never fired" - is exactly the state stage 1 ships in.

I rate this minor rather than major because the unreadability of `firings` and `suppressions` is
pre-existing and out of range, and because stage 1's acceptance can be measured off the
`heatmap_columns` flag rate that `scripts/heatmap_flag_survey.sql` already queries. What is in range
is the **comment**, which claims an observability property the change did not deliver.

**Fix, cheapest first.** Either (a) soften the comment to say what is true - that `gaps` is a
counter for tests and future instrumentation, not a live control - or (b) if it is meant to be a
real control, register it as a gauge the way `monitoring/service.py:476` already does for
`backfill.gaps_found`, which needs the monitor to outlive the function. (a) is in scope for a
follow-up commit and needs no design decision; (b) is a stage 2 question. Per AGENTS.md's comment
rule, a claim in a comment is held to the same evidence bar as a claim anywhere else.

### F7 [minor] `src/booksmart/heatmap/divergence.py:57-58` and `:147` - the change redefined `firings` and left two comments asserting the opposite

Neither line is edited by this range, and both are **falsified** by it. At `:57-58`:

```python
# Episode-scoped, so one 51 second event counts once. Reset by
# agreement, which is the only thing that ends an episode.
```

and `_end_episode`'s docstring at `:147`:

```python
"""Agreement is the only thing that ends one, so it clears all three."""
```

After this change, agreement is **not** the only thing that ends an episode - `observation_missed()`
ends one too, by design. That is the whole point of stage 1. The consequence is that `firings`
changes meaning: it used to count divergence EVENTS and it now counts observed-contiguous RUNS
within an event.

**Verified by execution.** A read-only probe importing the shipped `BboDivergenceMonitor`, holding
the book in continuous disagreement, dwell 100 ms, four observations, identical in both arms except
for one `observation_missed()` call:

```
SAME continuous disagreement, dwell 100 ms, four observations.
  no skipped slot : firings=1 suppressions=0 gaps=0
  ONE skipped slot: firings=2 suppressions=0 gaps=1
```

One unbroken 300 ms disagreement counts as **one** firing normally and **two** if a slot was skipped
in the middle. This is arguably correct - the second run genuinely is a second observed episode -
but it is a semantic change to an existing metric that no test pins and no comment records, and it
weakens the contract that `test_it_counts_episodes_not_samples` (`test_divergence.py:280`) exists to
protect. That test's own docstring says "section 40.5 wants the false-positive RATE observable in
production... A rate needs episodes." Under stage 1 the denominator now moves with the skip rate,
which on NQ is the very quantity under investigation.

**Fix.** Two comment edits in the same commit as any of the above, plus one sentence in the plan's
outcome table so the stage 2 reader is not comparing `firings` across the boundary:

- `:57-58`: "Reset by agreement or by a missed observation (D532), either of which ends an episode."
- `:147`: "Agreement or a missed observation ends one, so it clears all three."

If the episode-rate semantics matter to stage 3's acceptance, the honest instrument is a separate
counter for observed runs rather than overloading `firings`; that is a stage 2 design question and
I am not proposing it here.

### F8 [minor] `980d56f8` leaves the suite red - the test-support commit landed after the green commit, not before

**Verified without a checkout**, by reading blobs at that revision:

- `git show 980d56f8:tests/heatmap/test_store_wiring.py` - `_SamplerDouble.__init__` is
  `(self, order_book, tick_size, row_count=1024, interval_ms=1000, *, extra_flags=None)`. No
  `on_missed_observation`, no `**kwargs`.
- `git show 980d56f8:src/booksmart/main.py` - contains
  `on_missed_observation=monitor.observation_missed,`.

So at `980d56f8` every test in that file which builds through `_start_column_sampler` raises
`TypeError`. `git show --stat 71cddf05` confirms the repair touches only
`tests/heatmap/test_store_wiring.py` (+17/-2), and it is the NEXT commit. The dispatch already
discloses this as gap (a) and it was fixed correctly - my finding is about the **order**, which is
still recorded in main's history.

Under D497 this is the one case that has a named remedy: consolidating or teaching test doubles is
behaviour-preserving and 100% test files, so it is "a third legal shape" of prefactor and **goes
first and alone**. Had `71cddf05` preceded `62a17958`, no commit in the range would have been red
for the wrong reason. As it stands, `git bisect` anywhere across this range can land on `980d56f8`
and report a broken tree whose 11 failures have nothing to do with the behaviour being bisected.

**Fix.** Nothing to do now - the commits are merged and renumbering shipped history is worse than
the defect. This is a **process note for stage 2 and stage 3**, both of which will touch the same
doubles: when a constructor signature has to grow, teach the doubles in their own commit before the
red test, not after the green one. Worth one line in `tasks/heatmap-continuity-2026-09-07.md` so the
stage 2 implementer inherits it.

## Refuted

Candidates I raised against the code and then could not sustain. Each is listed with the evidence
that killed it, because a refuted candidate is a checked area.

1. **`spy["n"] >= 1` in T3, T4 and T5 is too loose, and one site's test could pass on another
   site's call.** REFUTED by M3, M4 and M5: deleting each call site individually failed **exactly
   one** test, and it was the right one every time. The three arms are isolated in practice. `>= 1`
   is also the more resilient choice than `== 1` here, because the call count is a property of the
   harness's slot budget rather than of the behaviour; `== 1` would couple the assertion to how many
   times the fake `sleep` runs before `_StopRun`.
2. **T2 is not a real positive control.** REFUTED. M7 (drop `_end_episode()` from
   `observation_missed`, leaving only the counter) fails **both** T1 and T2, and an empty-body
   `observation_missed` fails both as well by the same trace. T2's last two lines - `check() ==
   FLAG_DIVERGED` and `firings == 1` after two further 100 ms advances - do discriminate "the gap
   delays the flag" from "the gap disables the detector", which is what it was written for.
3. **The new `if self._on_missed_observation is not None:` guard at `sampler.py:318` is unpinned.**
   REFUTED. M6 drops it and **11** tests fail, including
   `test_one_bad_store_slot_does_not_end_the_column_stream` and
   `test_a_slot_that_fails_every_time_logs_once_and_not_per_slot`. Sites 1 and 2 are outside the
   `try`, and site 3's call sits inside the `except` handler, so a `TypeError` escapes `run()` in
   all three cases rather than being contained. Well pinned by the pre-existing suite.
4. **The three call-site placements are on the wrong side of a state mutation, or there is a fourth
   site.** REFUTED by reading the whole loop (`sampler.py:203-319`), not just the diff hunks. At
   site 1 the call follows `k = math.floor(...)`, at site 2 it follows `first_ms`, `t0` and `k = 0`,
   and at site 3 it follows the counter increments and the log. `observation_missed()` reads none of
   those - it touches only `_since_ms`, `gaps` and `_end_episode()`'s three fields - so no ordering
   here is load-bearing and all three are correct as placed. One call per skip event is also the
   right cardinality rather than one per skipped slot: after the first call `_since_ms` is None, so
   further calls are no-ops, and `gaps` counts episodes rather than slots by design. The
   live-disabled branch is correctly NOT a fourth site: it calls `_extra_flags()` and observes the
   book, so it is not a skipped observation. The merely-late fall-through is correctly not a site
   either, since the slot IS taken - which is what F3's control was supposed to prove and does not.
5. **`observation_missed()` can end an episode it should not, or fail to end one it should.**
   REFUTED. `_since_ms is not None` gates only the `gaps` counter; `_end_episode()` runs
   unconditionally and is idempotent (it assigns `None`/`False` to three fields). Calling it with no
   open episode is a no-op, and calling it with one open always ends it. The docstring's claim that
   `_last_counts` is deliberately left alone is TRUE - I read `check()` and confirmed `_last_counts`
   is only written there - and it is the right call: clearing it would make the next `check()` see a
   zero delta and lose M8's drop-based suppression across the gap, which is precisely the direction
   that would manufacture false divergence.

## Open questions

Neither confirmed nor refuted.

1. **`extra_flags` has the same identity hole, and it is out of range.** Mutant M11 swaps
   `extra_flags=monitor.check` for `monitor.observation_missed` at `main.py:1998` and `tests/heatmap`
   returns 146 passed. Unlike M1 this one would fail loudly in production - `_extra_flags()`'s
   result is or-ed into the frame flags, so a `None` return raises on `flags |= ...` - which is why
   I did not raise it as a finding. But the wiring test's docstring at `test_store_wiring.py:576`
   argues that identity is what must be asserted, and F1's fix is the same one line. Worth doing
   both together; I have not verified the production crash claim by running it.
2. **Should `gaps` be a gauge?** F6 establishes that nothing reads it. Whether it should be
   registered with `monitoring/service.py` or left as a test-only counter is a stage 2 design
   question, and per the operator rule a decision whose product is doctrine is not mine.
3. **Does the `firings` redefinition in F7 affect stage 3's acceptance criteria?** The plan's
   outcome table pre-registers controls; I did not check whether any of them reads `firings` across
   the stage boundary, because the stage 2 and 3 items are out of scope for this review.

## What I verified

Commands run, all through PowerShell from the repo root, all exit codes read explicitly.

| Gate | Command | Result |
|---|---|---|
| Full suite | `$env:PYTHONPATH="src"; python -m pytest tests -q` | **7782 passed, 1 skipped, 26 deselected** in 267.8 s - matches the expected figure exactly |
| Lint | `python -m ruff check --no-cache src scripts tests` | **All checks passed!** exit 0, ruff 0.15.10 |
| Heatmap subset | `python -m pytest tests/heatmap -q` | **146 passed** in ~8 s, unmutated |
| Comment budget | `scripts/comment_budget.py` per commit and over the range | exit 0 each time; bogus range returns exit 2 (liveness control) |
| Commit style | `scripts/hooks/commit_msg_check.py` on all five subjects | all pass; a deliberately bad message returns 4 violations at exit 1 (liveness control) |
| Emoji | byte-level scan of the 214 added code lines | 0 non-ASCII bytes; controls AGENTS.md 544 and the plan 904 non-ASCII bytes |
| Tree hygiene | `git status --porcelain -- src/ tests/` | empty before the run and after every one of the 16 mutants and probes |

Fifteen mutants and probes were applied and reverted; the table in the Mutation log gives each one's
result. Backups were byte-exact copies restored with `Copy-Item`, and the harness refused to apply
any anchor matching other than exactly once.

**The two axes, stated so resilience does not decay.** Sensitivity was measured for all six new
tests, and three of them fail it as written (F1, F2, F3). **Resilience was measured only
incidentally and there was no prefactor commit in this range** - which is defensible, because the
change is purely additive (a new keyword-only argument, a new method, three call lines) and no code
had to move before the new behaviour fitted, so no prefactor was owed. `71cddf05` is a test-support
edit, which D497 classes as a third legal shape that measures no resilience; F8 is about when it
landed, not that it exists. The one resilience signal I did get is F2's rename mutant, and T6
failed it.

**What I could not check.** I did not run the frontend or .NET gates (neither is touched by this
range). I did not verify M11's production-crash claim by execution. I did not check stages 2 or 3,
HC1, HC2, or the NQ-versus-ES root cause, all of which the dispatch excluded. I made no edit to any
file other than this report, and no commit, stash or `git checkout --` at any point.

**On the diagnosis this rests on.** D532 passes `diagnose`'s gates, checked rather than assumed: a
probe was run before the theory (`scripts/heatmap_flag_survey.sql` over `public.heatmap_columns`,
premises P50 to P68), the record was searched for the symptom's own identifier (D532 records finding
"a file no turn of this diagnosis had opened"), and a control exists (the cross-product GC/ES
amplification, plus two pre-registered unchanged controls in the stage 1 outcome table). The fix
targets the mechanism the probe found.
